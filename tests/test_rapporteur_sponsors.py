"""Run with: python tests/test_rapporteur_sponsors.py  (or pytest). Uses saved copies of real event pages."""
import sys
from pathlib import Path

from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.dont_write_bytecode = True
import scraper  # noqa: E402

BASE = "https://events.rapporteur.com/event/info/"


def names(fixture: str, slug: str) -> list[str]:
    soup = BeautifulSoup((ROOT / "tests/fixtures" / fixture).read_text(encoding="utf-8"), "lxml")
    return [s.name for s in scraper.dedupe_sponsors(scraper.extract_sponsors_from_soup(soup, BASE + slug + "/"))]


def test_standardisation_page():
    assert "CEN-CENELEC" in names("rapporteur-standardisation.html", "standardisation")


def test_civil_justice_page():
    got = names("rapporteur-civil-justice.html", "civil-justice")
    for expected in ["European Justice Forum", "CMS", "Kennedys", "Jones Day", "MedTech Europe"]:
        assert expected in got, got
    assert not any("rapporteur" in n.lower() for n in got)


def test_name_list_splitting():
    split = scraper.split_organisation_list
    assert split("CMS, Kennedys and Jones Day") == ["CMS", "Kennedys", "Jones Day"]
    assert split("Chamber of Commerce and Industry") == ["Chamber of Commerce and Industry"]


def test_coverage_guard_stops_a_collapse():
    import json
    import tempfile
    from types import SimpleNamespace

    old = {"events": [{"organization": "Rapporteur", "sponsors": [{"name": "X"}]} for _ in range(10)]}
    with tempfile.TemporaryDirectory() as d:
        scraper.OUTPUT_FILE = Path(d) / "events.json"
        scraper.OUTPUT_FILE.write_text(json.dumps(old))
        broken = [SimpleNamespace(organization="Rapporteur", sponsors=[]) for _ in range(10)]
        try:
            scraper.check_coverage(broken)
        except SystemExit:
            pass
        else:
            raise AssertionError("guard did not stop a collapse")
        healthy = [SimpleNamespace(organization="Rapporteur", sponsors=[1]) for _ in range(10)]
        scraper.check_coverage(healthy)


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            fn()
            print("ok", name)
