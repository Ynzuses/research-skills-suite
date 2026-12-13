#!/usr/bin/env python3
"""Check that cited works exist and that their bibliographic details agree.

Looks each reference up in Crossref and, optionally, OpenAlex. Only the DOI,
or the title with its year as a filter, is sent; authors, journals, notes,
abstracts, full text and private entries are never sent. DOI, title and year
decide whether the record matches. The first author, journal, volume and
pages, when the reference gives them, are then compared on this machine with
the record that came back. The result is a bibliographic check. It does not
show that a source supports any claim.

Input is a TSV with a header containing ``ref_id`` and at least one of
``doi`` or ``title`` (optional: ``year``, ``private``, ``first_author``,
``journal``, ``volume``, ``pages``), or a BibTeX file. BibTeX
``@unpublished`` entries and TSV rows with ``private`` = true are reported as
skipped and never looked up.
"""

from __future__ import annotations

import argparse
import csv
import difflib
import html
import json
import re
import sys
import time
import unicodedata
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Callable, Iterable, Sequence

VERSION = "1.2.0"
USER_AGENT = f"evidence-traceable-literature-review/{VERSION} (bibliographic existence check)"
CROSSREF = "https://api.crossref.org/works"
OPENALEX = "https://api.openalex.org/works"
MATCH = 0.90
ELSEWHERE = 0.60
DOI_RE = re.compile(r"10\.\d{4,9}/\S+", re.IGNORECASE)
TRUE_VALUES = {"1", "true", "yes", "y", "private"}

# Statuses. Only "verified" and "found_by_title" mean the record was matched.
CLEAN = {"verified", "found_by_title"}
STATUS_TEXT = {
    "verified": "DOI resolves to a record whose title and year match; supplied author, journal, volume and pages agree",
    "found_by_title": "title matched a record; DOI taken from that record; supplied details agree",
    "metadata_mismatch": "record matched, but its first author, journal, volume or pages differ from the reference",
    "year_mismatch": "record found, but its year differs from the reference",
    "published_version_exists": "DOI is a preprint and a published version has its own DOI; cite the version you used",
    "title_mismatch": "DOI resolves, but the title only partly matches; check by hand",
    "doi_points_elsewhere": "DOI resolves to a different work",
    "doi_not_found": "DOI not registered in the queried sources",
    "no_match": "no record with a matching title in the queried sources",
    "skipped_private": "not looked up: marked private or unpublished",
    "skipped_no_identifier": "not looked up: no DOI and no title",
    "lookup_failed": "lookup did not complete; this is not evidence of absence",
}


class LookupError_(Exception):
    """A request that did not complete (network, timeout, 429 or 5xx)."""


@dataclass
class Reference:
    ref_id: str
    doi: str = ""
    title: str = ""
    year: str = ""
    private: bool = False
    first_author: str = ""
    journal: str = ""
    volume: str = ""
    pages: str = ""


@dataclass
class Result:
    ref_id: str
    status: str
    source: str = ""
    queried_with: str = ""
    record_doi: str = ""
    record_title: str = ""
    record_year: str = ""
    record_type: str = ""
    title_similarity: str = ""
    related_doi: str = ""
    compared: str = ""
    mismatches: str = ""
    note: str = ""
    requests: list[str] = field(default_factory=list)


# ---------------------------------------------------------------- normalising

LATEX_LETTERS = {r"\o": "o", r"\O": "O", r"\ae": "ae", r"\AE": "AE", r"\ss": "ss", r"\aa": "a", r"\AA": "A", r"\l": "l", r"\L": "L"}


def normalize_title(text: str) -> str:
    for command, letter in LATEX_LETTERS.items():
        text = re.sub(re.escape(command) + r"(?![A-Za-z])", letter, text)
    text = re.sub(r"\\[A-Za-z]+\s*", "", text)
    text = re.sub(r"<[^>]+>", " ", html.unescape(text))
    text = unicodedata.normalize("NFKD", text)
    text = "".join(ch for ch in text if not unicodedata.combining(ch))
    text = re.sub(r"[\u2010-\u2015-]+", " ", text)
    text = re.sub(r"[^0-9a-z ]+", " ", text.casefold())
    return " ".join(text.split())


def similarity(a: str, b: str) -> float:
    left, right = normalize_title(a), normalize_title(b)
    if not left or not right:
        return 0.0
    return difflib.SequenceMatcher(None, left, right).ratio()


def clean_doi(value: str) -> str:
    match = DOI_RE.search(value.strip())
    return match.group(0).rstrip(".,;)").lower() if match else ""


def year_of(value: str) -> str:
    match = re.search(r"(1[5-9]\d\d|20\d\d)", value or "")
    return match.group(1) if match else ""


# ---------------------------------------------------------------------- input

def read_tsv(path: Path) -> list[Reference]:
    with path.open(encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle, delimiter="\t")
        fields = {name.strip() for name in (reader.fieldnames or [])}
        if "ref_id" not in fields or not fields & {"doi", "title"}:
            raise ValueError("TSV needs a ref_id column and a doi or title column")
        refs = []
        for row in reader:
            row = {k.strip(): (v or "").strip() for k, v in row.items() if k}
            refs.append(Reference(
                ref_id=row.get("ref_id", ""),
                doi=clean_doi(row.get("doi", "")),
                title=row.get("title", ""),
                year=year_of(row.get("year", "")),
                private=row.get("private", "").casefold() in TRUE_VALUES,
                first_author=row.get("first_author", ""),
                journal=row.get("journal", ""),
                volume=row.get("volume", ""),
                pages=row.get("pages", ""),
            ))
    return refs


def _bib_value(text: str, start: int) -> tuple[str, int]:
    while start < len(text) and text[start] in " \t\r\n":
        start += 1
    if start >= len(text):
        return "", start
    if text[start] == "{":
        depth, end = 0, start
        while end < len(text):
            if text[end] == "{":
                depth += 1
            elif text[end] == "}":
                depth -= 1
                if depth == 0:
                    return text[start + 1:end], end + 1
            end += 1
        raise ValueError("unbalanced braces in BibTeX")
    if text[start] == '"':
        end = start + 1
        while end < len(text) and not (text[end] == '"' and text[end - 1] != "\\"):
            end += 1
        return text[start + 1:end], end + 1
    match = re.match(r"[^,}\s]+", text[start:])
    value = match.group(0) if match else ""
    return value, start + len(value)


def read_bibtex(path: Path) -> list[Reference]:
    text = path.read_text(encoding="utf-8")
    refs = []
    for match in re.finditer(r"@(\w+)\s*\{\s*([^,\s]+)\s*,", text):
        kind, key = match.group(1).casefold(), match.group(2)
        if kind in {"comment", "string", "preamble"}:
            continue
        pos, fields = match.end(), {}
        while pos < len(text):
            field_match = re.compile(r"\s*([A-Za-z][\w-]*)\s*=\s*").match(text, pos)
            if not field_match:
                break
            value, pos = _bib_value(text, field_match.end())
            fields[field_match.group(1).casefold()] = value
            sep = re.compile(r"\s*,?").match(text, pos)
            pos = sep.end()
            if pos < len(text) and text[pos] == "}":
                break
        title = re.sub(r"[{}]", "", fields.get("title", ""))
        authors = re.split(r"\s+and\s+", fields.get("author", "").strip(), maxsplit=1)
        refs.append(Reference(
            ref_id=key,
            doi=clean_doi(fields.get("doi", "")),
            title=" ".join(title.replace("--", "-").split()),
            year=year_of(fields.get("year", "")),
            private=kind == "unpublished" or "private" in fields.get("keywords", "").casefold(),
            first_author=authors[0] if authors else "",
            journal=re.sub(r"[{}]", "", fields.get("journal", "") or fields.get("journaltitle", "")),
            volume=fields.get("volume", ""),
            pages=fields.get("pages", ""),
        ))
    if not refs:
        raise ValueError("no BibTeX entries found")
    return refs


def read_references(path: Path) -> list[Reference]:
    refs = read_bibtex(path) if path.suffix.casefold() == ".bib" else read_tsv(path)
    seen = set()
    for ref in refs:
        if not ref.ref_id:
            raise ValueError("every reference needs a ref_id")
        if ref.ref_id in seen:
            raise ValueError(f"duplicate ref_id: {ref.ref_id}")
        seen.add(ref.ref_id)
    return refs


# -------------------------------------------------------------------- network

Fetch = Callable[[str], "dict | None"]


def make_fetcher(timeout: float, delay: float, retries: int, log: list[str], sleep=time.sleep) -> Fetch:
    state = {"last": 0.0}

    def fetch(url: str) -> dict | None:
        """Return parsed JSON, None for 404, or raise LookupError_."""
        for attempt in range(retries + 1):
            wait = state["last"] + delay - time.monotonic()
            if wait > 0:
                sleep(wait)
            state["last"] = time.monotonic()
            log.append(url)
            request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, "Accept": "application/json"})
            try:
                with urllib.request.urlopen(request, timeout=timeout) as response:
                    return json.loads(response.read().decode("utf-8"))
            except urllib.error.HTTPError as exc:
                if exc.code == 404:
                    return None
                if exc.code not in {429, 500, 502, 503, 504} or attempt == retries:
                    raise LookupError_(f"HTTP {exc.code}") from exc
            except (urllib.error.URLError, TimeoutError, OSError, ValueError) as exc:
                if attempt == retries:
                    raise LookupError_(type(exc).__name__) from exc
            sleep(2.0 * (attempt + 1))
        raise LookupError_("retries exhausted")

    return fetch


def _with_mailto(params: dict, mailto: str) -> dict:
    return {**params, "mailto": mailto} if mailto else params


def crossref_doi_url(doi: str, mailto: str) -> str:
    query = urllib.parse.urlencode(_with_mailto({}, mailto))
    return f"{CROSSREF}/{urllib.parse.quote(doi, safe='/')}" + (f"?{query}" if query else "")


def crossref_title_url(title: str, year: str, mailto: str) -> str:
    params = {"query.bibliographic": title, "rows": "5", "select": "DOI,title,subtitle,issued,published-print,published-online,type,relation,"
              "author,container-title,short-container-title,volume,page,article-number"}
    if year:
        params["filter"] = f"from-pub-date:{int(year) - 1},until-pub-date:{int(year) + 1}"
    return f"{CROSSREF}?{urllib.parse.urlencode(_with_mailto(params, mailto))}"


def openalex_doi_url(doi: str, mailto: str) -> str:
    query = urllib.parse.urlencode(_with_mailto({}, mailto))
    return f"{OPENALEX}/doi:{urllib.parse.quote(doi, safe='/')}" + (f"?{query}" if query else "")


def openalex_title_url(title: str, year: str, mailto: str) -> str:
    params = {"search": title, "per-page": "5"}
    if year:
        params["filter"] = f"publication_year:{int(year) - 1}-{int(year) + 1}"
    return f"{OPENALEX}?{urllib.parse.urlencode(_with_mailto(params, mailto))}"


# -------------------------------------------------------------------- records

@dataclass
class Record:
    doi: str
    titles: list[str]
    years: set[str]
    kind: str
    preprint_of: str = ""
    has_preprint: str = ""
    first_family: str = ""
    first_full: str = ""
    journals: list[str] = field(default_factory=list)
    volume: str = ""
    first_pages: set[str] = field(default_factory=set)


def first_page(value: str) -> str:
    return re.sub(r"[^0-9a-z]", "", re.split(r"\s*(?:-+|\u2013|\u2014)\s*", str(value or "").strip())[0].casefold())


def crossref_record(item: dict) -> Record:
    titles = [t for t in item.get("title") or [] if t]
    for subtitle in item.get("subtitle") or []:
        titles += [f"{t}: {subtitle}" for t in titles[:1]]
    years = set()
    for key in ("issued", "published-print", "published-online"):
        parts = (item.get(key) or {}).get("date-parts") or [[None]]
        if parts and parts[0] and parts[0][0]:
            years.add(str(parts[0][0]))
    relation = item.get("relation") or {}

    def related(name: str) -> str:
        values = relation.get(name) or []
        return clean_doi(values[0].get("id", "")) if values else ""

    authors = item.get("author") or []
    first = next((a for a in authors if a.get("sequence") == "first"), authors[0] if authors else {})
    pages = {first_page(item.get("page", "")), first_page(item.get("article-number", ""))} - {""}
    return Record(clean_doi(item.get("DOI", "")), titles, years, item.get("type", ""),
                  related("is-preprint-of"), related("has-preprint"),
                  first_family=first.get("family") or first.get("name") or "",
                  first_full=" ".join(filter(None, [first.get("given"), first.get("family")])) or first.get("name") or "",
                  journals=[j for j in (item.get("container-title") or []) + (item.get("short-container-title") or []) if j],
                  volume=str(item.get("volume") or ""), first_pages=pages)


def openalex_record(item: dict) -> Record:
    year = item.get("publication_year")
    authorships = item.get("authorships") or []
    first = (authorships[0].get("author") or {}).get("display_name", "") if authorships else ""
    source = ((item.get("primary_location") or {}).get("source") or {}).get("display_name") or ""
    biblio = item.get("biblio") or {}
    return Record(clean_doi(item.get("doi") or ""), [item.get("display_name") or item.get("title") or ""],
                  {str(year)} if year else set(), item.get("type", ""),
                  first_full=first, journals=[source] if source else [],
                  volume=str(biblio.get("volume") or ""), first_pages={first_page(biblio.get("first_page", ""))} - {""})


# ----------------------------------------------------------- detail comparison

STOPWORDS = {"the", "of", "and", "for", "in", "on", "a", "an", "de", "des", "der", "und", "la", "le", "et"}
INITIALS = re.compile(r"(?:[A-Z]\.?-?){1,3}")


def _contains(phrase: str, text: str) -> bool:
    return bool(phrase) and f" {phrase} " in f" {text} "


def cited_surnames(text: str) -> list[str]:
    """Candidate surnames from 'Li H', 'Lien, Sigbjorn', 'Heng Li' or a group name."""
    text = re.sub(r"[{}]", "", text).strip()
    if "," in text:
        return [normalize_title(text.split(",", 1)[0])]
    words = [w for w in text.split() if not INITIALS.fullmatch(w)] or text.split()
    phrase = normalize_title(" ".join(words))
    return [phrase] + [w for w in phrase.split() if len(w) > 1 and w != phrase]


def author_agrees(cited: str, record: Record) -> bool | None:
    if not cited or not (record.first_family or record.first_full):
        return None
    candidates = [c for c in cited_surnames(cited) if c]
    if record.first_family:
        family = normalize_title(record.first_family)
        return any(c == family or _contains(family, c) or _contains(c, family) for c in candidates)
    full = normalize_title(record.first_full)
    return any(_contains(c, full) for c in candidates)


def _journal_words(text: str) -> list[str]:
    return [w for w in normalize_title(text.replace("&", " and ")).split() if w not in STOPWORDS]


def journal_agrees(cited: str, record: Record) -> bool | None:
    if not cited or not record.journals:
        return None
    mine = _journal_words(cited)
    for name in record.journals:
        theirs = _journal_words(name)
        if mine == theirs or difflib.SequenceMatcher(None, " ".join(mine), " ".join(theirs)).ratio() >= 0.9:
            return True
        for short, long in ((mine, theirs), (theirs, mine)):
            if short and len(short) == len(long) and all(b.startswith(a) for a, b in zip(short, long)):
                return True
    return False


def compare_details(ref: Reference, record: Record) -> tuple[list[str], list[str]]:
    compared, mismatches = [], []
    checks = [
        ("first_author", ref.first_author, author_agrees(ref.first_author, record), record.first_family or record.first_full),
        ("journal", ref.journal, journal_agrees(ref.journal, record), record.journals[0] if record.journals else ""),
    ]
    if ref.volume.strip() and record.volume:
        same = re.sub(r"\W", "", ref.volume).casefold() == re.sub(r"\W", "", record.volume).casefold()
        checks.append(("volume", ref.volume, same, record.volume))
    if first_page(ref.pages) and record.first_pages:
        checks.append(("pages", ref.pages, first_page(ref.pages) in record.first_pages, "/".join(sorted(record.first_pages))))
    for name, cited, agrees, theirs in checks:
        if agrees is None:
            continue
        compared.append(name)
        if not agrees:
            mismatches.append(f"{name}: cited '{cited.strip()}', record '{theirs}'")
    return compared, mismatches


def best_title(ref_title: str, record: Record) -> tuple[float, str]:
    scored = [(similarity(ref_title, title), title) for title in record.titles if title]
    return max(scored) if scored else (0.0, "")


def judge(ref: Reference, record: Record, source: str, by_title: bool) -> Result:
    score, title = best_title(ref.title, record) if ref.title else (1.0, record.titles[0] if record.titles else "")
    result = Result(ref.ref_id, "verified", source=source, record_doi=record.doi, record_title=title,
                    record_year=",".join(sorted(record.years)), record_type=record.kind,
                    title_similarity=f"{score:.2f}" if ref.title else "")
    related = record.preprint_of or record.has_preprint
    if ref.title and score < ELSEWHERE:
        result.status = "doi_points_elsewhere"
    elif ref.title and score < MATCH:
        result.status = "title_mismatch"
    elif record.preprint_of:
        result.status, result.related_doi = "published_version_exists", record.preprint_of
        if ref.year and record.years and ref.year not in record.years:
            result.note = "cited year differs from the preprint year; the year may belong to the published version"
    elif ref.year and record.years and ref.year not in record.years:
        result.status = "year_mismatch"
        if related:
            result.related_doi = related
            result.note = "the other version of this work may carry the cited year"
    elif by_title:
        result.status = "found_by_title"
    if not ref.title and not by_title:
        result.note = (result.note + "; " if result.note else "") + "no title given, only DOI existence checked"
    if result.status != "doi_points_elsewhere":
        compared, mismatches = compare_details(ref, record)
        result.compared, result.mismatches = ",".join(compared), "; ".join(mismatches)
        if mismatches and result.status in CLEAN:
            result.status = "metadata_mismatch"
    return result


def check_one(ref: Reference, fetch: Fetch, sources: Sequence[str], mailto: str) -> Result:
    if ref.private:
        return Result(ref.ref_id, "skipped_private")
    if not ref.doi and not ref.title:
        return Result(ref.ref_id, "skipped_no_identifier")
    failures, not_found = [], []
    for source in sources:
        try:
            if ref.doi:
                url = crossref_doi_url(ref.doi, mailto) if source == "crossref" else openalex_doi_url(ref.doi, mailto)
                data = fetch(url)
                if data is None:
                    not_found.append(source)
                    continue
                item = data.get("message", data) if source == "crossref" else data
                record = crossref_record(item) if source == "crossref" else openalex_record(item)
                result = judge(ref, record, source, by_title=False)
            else:
                # A wrong cited year must not hide a real record, so retry once without the year filter.
                for year in dict.fromkeys([ref.year, ""]):
                    url = crossref_title_url(ref.title, year, mailto) if source == "crossref" else openalex_title_url(ref.title, year, mailto)
                    data = fetch(url) or {}
                    items = (data.get("message") or {}).get("items", []) if source == "crossref" else data.get("results", [])
                    records = [crossref_record(i) if source == "crossref" else openalex_record(i) for i in items]
                    scored = sorted(((best_title(ref.title, r)[0], i, r) for i, r in enumerate(records)), key=lambda x: (-x[0], x[1]))
                    if scored and scored[0][0] >= MATCH:
                        break
                if not scored or scored[0][0] < MATCH:
                    best = scored[0] if scored else None
                    not_found.append(source)
                    if best and source == sources[-1]:
                        return Result(ref.ref_id, "no_match", source=",".join(not_found), queried_with="title+year" if ref.year else "title",
                                      record_doi=best[2].doi, record_title=best_title(ref.title, best[2])[1],
                                      record_year=",".join(sorted(best[2].years)), title_similarity=f"{best[0]:.2f}",
                                      note="closest record shown for reference only")
                    continue
                result = judge(ref, scored[0][2], source, by_title=True)
            result.queried_with = "doi" if ref.doi else ("title+year" if ref.year else "title")
            return result
        except LookupError_ as exc:
            failures.append(f"{source}: {exc}")
    if failures and not not_found:
        return Result(ref.ref_id, "lookup_failed", note="; ".join(failures))
    status = "doi_not_found" if ref.doi else "no_match"
    note = "; ".join(failures + ([f"not found in {', '.join(not_found)}"] if not_found else []))
    if failures:
        note += "; some sources failed, so absence is not established"
    return Result(ref.ref_id, status, source=",".join(not_found), queried_with="doi" if ref.doi else "title", note=note)


def planned_requests(ref: Reference, sources: Sequence[str], mailto: str) -> list[str]:
    if ref.private or (not ref.doi and not ref.title):
        return []
    urls = []
    for source in sources:
        if ref.doi:
            urls.append(crossref_doi_url(ref.doi, mailto) if source == "crossref" else openalex_doi_url(ref.doi, mailto))
        else:
            urls.append(crossref_title_url(ref.title, ref.year, mailto) if source == "crossref" else openalex_title_url(ref.title, ref.year, mailto))
    return urls


# --------------------------------------------------------------------- output

COLUMNS = ["ref_id", "status", "source", "queried_with", "record_doi", "record_title", "record_year",
           "record_type", "title_similarity", "related_doi", "compared", "mismatches", "note"]


def render(results: Iterable[Result], fmt: str, sources: Sequence[str]) -> str:
    results = list(results)
    if fmt == "json":
        payload = {"tool": "check_citations.py", "version": VERSION, "sources": list(sources),
                   "statuses": STATUS_TEXT, "results": [asdict(r) for r in results]}
        return json.dumps(payload, ensure_ascii=False, indent=2)
    lines = ["\t".join(COLUMNS)]
    for r in results:
        row = asdict(r)
        lines.append("\t".join(str(row[c]).replace("\t", " ").replace("\n", " ") for c in COLUMNS))
    return "\n".join(lines)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--references", type=Path, required=True, help="TSV (ref_id, doi, title, year, private; optional first_author, journal, volume, pages) or .bib")
    parser.add_argument("--sources", default="crossref", help="comma list from crossref,openalex (default: crossref)")
    parser.add_argument("--format", choices=["tsv", "json"], default="tsv")
    parser.add_argument("--output", type=Path, help="write the report here instead of standard output")
    parser.add_argument("--request-log", type=Path, help="append every request URL to this file")
    parser.add_argument("--mailto", default="", help="contact address for API polite pools; only if the user supplies one")
    parser.add_argument("--delay", type=float, default=1.0, help="seconds between requests (default 1.0)")
    parser.add_argument("--timeout", type=float, default=20.0)
    parser.add_argument("--retries", type=int, default=2)
    parser.add_argument("--dry-run", action="store_true", help="print the requests that would be sent, send nothing")
    parser.add_argument("--version", action="version", version=VERSION)
    return parser


def main(argv: Sequence[str] | None = None, fetch: Fetch | None = None) -> int:
    for stream in (sys.stdout, sys.stderr):
        if callable(getattr(stream, "reconfigure", None)):
            stream.reconfigure(encoding="utf-8")
    args = build_parser().parse_args(argv)
    sources = [s.strip() for s in args.sources.split(",") if s.strip()]
    if not sources or set(sources) - {"crossref", "openalex"}:
        print("error: --sources must list crossref and/or openalex", file=sys.stderr)
        return 2
    try:
        refs = read_references(args.references)
    except (OSError, UnicodeDecodeError, ValueError) as exc:
        print(f"error: cannot read references: {exc}", file=sys.stderr)
        return 2
    if args.dry_run:
        for ref in refs:
            urls = planned_requests(ref, sources, args.mailto)
            print(f"{ref.ref_id}\t" + (" | ".join(urls) if urls else "(not sent: private or no identifier)"))
        return 0
    log: list[str] = []
    fetch = fetch or make_fetcher(args.timeout, args.delay, args.retries, log)
    results = []
    for ref in refs:
        start = len(log)
        result = check_one(ref, fetch, sources, args.mailto)
        result.requests = log[start:]
        results.append(result)
    report = render(results, args.format, sources)
    if args.output:
        args.output.write_text(report + "\n", encoding="utf-8", newline="\n")
    else:
        print(report)
    if args.request_log:
        with args.request_log.open("a", encoding="utf-8", newline="\n") as handle:
            for r in results:
                for url in r.requests:
                    handle.write(f"{r.ref_id}\t{url}\n")
    return 0 if all(r.status in CLEAN for r in results) else 1


if __name__ == "__main__":
    raise SystemExit(main())
