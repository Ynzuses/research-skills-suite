"""Offline tests for the bibliographic existence checker. No network is used."""

from __future__ import annotations

import importlib.util
import io
import json
import shutil
import sys
import unittest
import uuid
from contextlib import contextmanager, redirect_stdout
from pathlib import Path
from typing import Iterator

SKILL = Path(__file__).resolve().parents[1] / "evidence-traceable-literature-review"
SCRIPT = SKILL / "scripts" / "check_citations.py"
SPEC = importlib.util.spec_from_file_location("check_citations", SCRIPT)
cc = importlib.util.module_from_spec(SPEC)
sys.modules["check_citations"] = cc
SPEC.loader.exec_module(cc)


def crossref(doi: str, title: str, year: int, kind: str = "journal-article", relation: dict | None = None) -> dict:
    return {"message": {"DOI": doi, "title": [title], "issued": {"date-parts": [[year]]}, "type": kind,
                        "relation": relation or {}}}


def search(*items: tuple[str, str, int]) -> dict:
    return {"message": {"items": [crossref(d, t, y)["message"] for d, t, y in items]}}


class FakeFetch:
    """Answer by URL substring; record every URL; raise for configured failures."""

    def __init__(self, routes: dict[str, object]):
        self.routes, self.urls = routes, []

    def __call__(self, url: str):
        self.urls.append(url)
        for needle, answer in self.routes.items():
            if needle in url:
                if isinstance(answer, Exception):
                    raise answer
                return answer
        return None


@contextmanager
def temp_dir() -> Iterator[Path]:
    root = Path.cwd() / f".check-citations-test-{uuid.uuid4().hex}"
    root.mkdir()
    try:
        yield root
    finally:
        shutil.rmtree(root)


def run(path: Path, fetch: FakeFetch, *extra: str) -> tuple[int, list[dict]]:
    out = io.StringIO()
    with redirect_stdout(out):
        code = cc.main(["--references", str(path), "--format", "json", *extra], fetch=fetch)
    return code, json.loads(out.getvalue())["results"]


TSV_HEADER = "ref_id\tdoi\ttitle\tyear\tprivate\n"


class NormalizeTests(unittest.TestCase):
    def test_dashes_braces_entities_and_case_do_not_lower_similarity(self) -> None:
        self.assertGreaterEqual(cc.similarity("Fast and accurate short read alignment with {Burrows--Wheeler} transform",
                                              "Fast and accurate short read alignment with Burrows–Wheeler transform"), 0.98)
        self.assertGreaterEqual(cc.similarity("The {Genome Analysis Toolkit}: a {MapReduce} framework",
                                              "The Genome Analysis Toolkit: A MapReduce framework"), 0.98)
        self.assertGreaterEqual(cc.similarity("Salmon &amp; trout <i>in vitro</i>", "Salmon & trout in vitro"), 0.98)

    def test_clean_doi_strips_prefixes_and_trailing_punctuation(self) -> None:
        self.assertEqual(cc.clean_doi("https://doi.org/10.1093/Bioinformatics/BTP324."), "10.1093/bioinformatics/btp324")
        self.assertEqual(cc.clean_doi("doi:10.1038/ng.3594"), "10.1038/ng.3594")
        self.assertEqual(cc.clean_doi("no identifier"), "")


class CheckTests(unittest.TestCase):
    def test_doi_outcomes(self) -> None:
        fetch = FakeFetch({
            "works/10.1234/good": crossref("10.1234/good", "Rapid genotype imputation from sequence", 2016),
            "works/10.1234/elsewhere": crossref("10.1234/elsewhere", "Economic optimization of test group size", 2019),
            "works/10.1234/year": crossref("10.1234/year", "The variant call format and VCFtools", 2011),
            "works/10.1234/pre": crossref("10.1234/pre", "Imputation of low-coverage sequencing data", 2022, "posted-content",
                                       {"is-preprint-of": [{"id-type": "doi", "id": "10.1234/final"}]}),
        })
        with temp_dir() as root:
            path = root / "refs.tsv"
            path.write_text(TSV_HEADER
                            + "a\t10.1234/good\tRapid genotype imputation from sequence\t2016\t\n"
                            + "b\t10.1234/elsewhere\tAccuracy of imputation in farmed salmon\t2019\t\n"
                            + "c\t10.1234/year\tThe variant call format and VCFtools\t2013\t\n"
                            + "d\t10.1234/pre\tImputation of low-coverage sequencing data\t2023\t\n"
                            + "e\t10.1234/missing\tHaplotype-aware imputation\t2021\t\n", encoding="utf-8")
            code, results = run(path, fetch)
        status = {r["ref_id"]: r["status"] for r in results}
        self.assertEqual(status, {"a": "verified", "b": "doi_points_elsewhere", "c": "year_mismatch",
                                  "d": "published_version_exists", "e": "doi_not_found"})
        self.assertEqual(results[3]["related_doi"], "10.1234/final")
        self.assertEqual(code, 1)

    def test_title_search_match_and_no_match(self) -> None:
        fetch = FakeFetch({
            "Fast+two-stage": search(("10.1234/phase", "Fast two-stage phasing of large-scale sequence data", 2021)),
            "aquaculture": search(("10.1234/other", "Accuracy of genotype imputation to whole genome level", 2022)),
        })
        with temp_dir() as root:
            path = root / "refs.tsv"
            path.write_text(TSV_HEADER
                            + "1\t\tFast two-stage phasing of large-scale sequence data\t2021\t\n"
                            + "2\t\tGenotype imputation accuracy in aquaculture breeding populations\t2019\t\n", encoding="utf-8")
            _, results = run(path, fetch)
        self.assertEqual(results[0]["status"], "found_by_title")
        self.assertEqual(results[0]["record_doi"], "10.1234/phase")
        self.assertEqual(results[1]["status"], "no_match")
        self.assertIn("reference only", results[1]["note"])

    def test_private_entries_are_never_sent(self) -> None:
        fetch = FakeFetch({})
        with temp_dir() as root:
            path = root / "refs.bib"
            path.write_text("@unpublished{ours, title={Secret working title}, year={2026}}\n"
                            "@article{x, title={Public}, doi={10.1234/x}, keywords={private, draft}}\n", encoding="utf-8")
            code, results = run(path, fetch)
        self.assertEqual([r["status"] for r in results], ["skipped_private", "skipped_private"])
        self.assertEqual(fetch.urls, [])
        self.assertEqual(code, 1)

    def test_only_doi_or_title_and_year_are_sent(self) -> None:
        fetch = FakeFetch({})
        with temp_dir() as root:
            path = root / "refs.tsv"
            path.write_text("ref_id\tdoi\ttitle\tyear\tauthors\tnote\n"
                            "1\t\tSome title\t2020\tDoe J\tconfidential remark\n", encoding="utf-8")
            run(path, fetch)
        self.assertEqual(len(fetch.urls), 2)  # with the year filter, then once without it
        for url in fetch.urls:
            self.assertNotIn("Doe", url)
            self.assertNotIn("confidential", url)
            self.assertNotIn("mailto", url)

    def test_wrong_year_does_not_hide_a_real_record(self) -> None:
        fetch = FakeFetch({
            "until-pub-date": search(("10.1234/near", "Something else entirely", 2016)),
            "query.bibliographic=A+one-penny": search(("10.1234/penny", "A One-Penny Imputed Genome from Next-Generation Reference Panels", 2018)),
        })
        with temp_dir() as root:
            path = root / "refs.tsv"
            path.write_text(TSV_HEADER + "4\t\tA one-penny imputed genome from next-generation reference panels\t2016\t\n", encoding="utf-8")
            _, results = run(path, fetch)
        self.assertEqual(results[0]["status"], "year_mismatch")
        self.assertEqual(results[0]["record_doi"], "10.1234/penny")

    def test_author_journal_volume_and_pages_are_compared_locally(self) -> None:
        def record(doi: str, family: str) -> dict:
            data = crossref(doi, "A one-penny imputed genome from next-generation reference panels", 2018)
            data["message"].update({"author": [{"given": "Brian L.", "family": family, "sequence": "first"}],
                                    "container-title": ["The American Journal of Human Genetics"],
                                    "short-container-title": ["Am J Hum Genet"], "volume": "103", "page": "338-348"})
            return data
        fetch = FakeFetch({"works/10.1234/penny-ok": record("10.1234/penny-ok", "Browning"),
                           "works/10.1234/penny-bad": record("10.1234/penny-bad", "Browning")})
        with temp_dir() as root:
            path = root / "refs.tsv"
            path.write_text("ref_id\tdoi\ttitle\tyear\tfirst_author\tjournal\tvolume\tpages\n"
                            "ok\t10.1234/penny-ok\tA one-penny imputed genome from next-generation reference panels\t2018\t"
                            "Browning BL\tAm. J. Hum. Genet.\t103\t338-348\n"
                            "bad\t10.1234/penny-bad\tA one-penny imputed genome from next-generation reference panels\t2018\t"
                            "Davies RW\tNature Genetics\t104\t1-10\n", encoding="utf-8")
            code, results = run(path, fetch)
        ok, bad = results
        self.assertEqual(ok["status"], "verified")
        self.assertEqual(ok["compared"], "first_author,journal,volume,pages")
        self.assertEqual(ok["mismatches"], "")
        self.assertEqual(bad["status"], "metadata_mismatch")
        for name in ("first_author", "journal", "volume", "pages"):
            self.assertIn(f"{name}: cited", bad["mismatches"])
        self.assertEqual(code, 1)
        for url in fetch.urls:
            for private_detail in ("Davies", "Browning", "Nature", "Genet", "338", "104"):
                self.assertNotIn(private_detail, url)

    def test_bibtex_details_and_year_mismatch_keep_the_detail_report(self) -> None:
        data = crossref("10.1234/salmon", "The Atlantic salmon genome provides insights into rediploidization", 2016)
        data["message"].update({"author": [{"given": "Sigbjørn", "family": "Lien", "sequence": "first"}],
                                "container-title": ["Nature"], "volume": "533", "page": "200-205"})
        fetch = FakeFetch({"works/10.1234/salmon": data})
        with temp_dir() as root:
            path = root / "refs.bib"
            path.write_text("@article{lien, title={The {Atlantic} salmon genome provides insights into rediploidization},\n"
                            "  author={Lien, Sigbj{\\o}rn and Koop, Ben F.}, journal={Nature}, volume={533},\n"
                            "  pages={200--205}, year={2015}, doi={10.1234/salmon}}\n", encoding="utf-8")
            _, results = run(path, fetch)
        self.assertEqual(results[0]["status"], "year_mismatch")
        self.assertEqual(results[0]["compared"], "first_author,journal,volume,pages")
        self.assertEqual(results[0]["mismatches"], "")

    def test_openalex_author_name_order_and_missing_details(self) -> None:
        record = cc.openalex_record({"doi": "https://doi.org/10.1234/bwa", "display_name": "Fast and accurate short read alignment",
                                     "publication_year": 2009, "authorships": [{"author": {"display_name": "Heng Li"}}],
                                     "primary_location": {"source": {"display_name": "Bioinformatics"}},
                                     "biblio": {"volume": "25", "first_page": "1754"}})
        ref = cc.Reference("x", title="Fast and accurate short read alignment", first_author="Li H", journal="Bioinformatics",
                           volume="25", pages="1754-1760")
        self.assertEqual(cc.compare_details(ref, record), (["first_author", "journal", "volume", "pages"], []))
        bare = cc.Reference("y", title="Fast and accurate short read alignment")
        self.assertEqual(cc.compare_details(bare, record), ([], []))

    def test_lookup_failure_is_not_absence(self) -> None:
        fetch = FakeFetch({"api.crossref.org": cc.LookupError_("HTTP 503")})
        with temp_dir() as root:
            path = root / "refs.tsv"
            path.write_text(TSV_HEADER + "1\t10.1234/x\tA title\t2020\t\n2\t\tAnother title\t2020\t\n", encoding="utf-8")
            _, results = run(path, fetch)
        self.assertEqual([r["status"] for r in results], ["lookup_failed", "lookup_failed"])

    def test_partial_failure_does_not_establish_absence(self) -> None:
        fetch = FakeFetch({"api.openalex.org": cc.LookupError_("URLError")})
        with temp_dir() as root:
            path = root / "refs.tsv"
            path.write_text(TSV_HEADER + "1\t10.1234/missing\tA title\t2020\t\n", encoding="utf-8")
            _, results = run(path, fetch, "--sources", "crossref,openalex")
        self.assertEqual(results[0]["status"], "doi_not_found")
        self.assertIn("absence is not established", results[0]["note"])

    def test_mailto_only_when_supplied(self) -> None:
        fetch = FakeFetch({})
        with temp_dir() as root:
            path = root / "refs.tsv"
            path.write_text(TSV_HEADER + "1\t10.1234/x\t\t\t\n", encoding="utf-8")
            run(path, fetch, "--mailto", "lab@invalid.test")
        self.assertIn("mailto=lab%40invalid.test", fetch.urls[0])

    def test_dry_run_sends_nothing(self) -> None:
        with temp_dir() as root:
            path = root / "refs.tsv"
            path.write_text(TSV_HEADER + "1\t10.1234/x\t\t\t\n2\t\tT\t\ttrue\n", encoding="utf-8")
            out = io.StringIO()
            with redirect_stdout(out):
                code = cc.main(["--references", str(path), "--dry-run"], fetch=FakeFetch({"": AssertionError("sent")}))
        self.assertEqual(code, 0)
        self.assertIn("works/10.1234/x", out.getvalue())
        self.assertIn("not sent", out.getvalue())

    def test_bad_input_exits_2(self) -> None:
        with temp_dir() as root:
            path = root / "refs.tsv"
            path.write_text("id\tname\n1\tx\n", encoding="utf-8")
            code = cc.main(["--references", str(path)], fetch=FakeFetch({}))
        self.assertEqual(code, 2)

    def test_fetcher_retries_then_raises(self) -> None:
        calls = []

        def boom(*args, **kwargs):
            calls.append(1)
            raise cc.urllib.error.URLError("down")

        original = cc.urllib.request.urlopen
        cc.urllib.request.urlopen = boom
        try:
            fetch = cc.make_fetcher(timeout=1, delay=0, retries=2, log=[], sleep=lambda s: None)
            with self.assertRaises(cc.LookupError_):
                fetch("https://api.crossref.org/works/10.1234/x")
        finally:
            cc.urllib.request.urlopen = original
        self.assertEqual(len(calls), 3)


if __name__ == "__main__":
    unittest.main()
