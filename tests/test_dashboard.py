"""Ensure the dashboard snapshot matches the published benchmark evidence."""
import json
from pathlib import Path
from html.parser import HTMLParser

ROOT = Path(__file__).resolve().parents[1]

class EvidenceParser(HTMLParser):
    def __init__(self, evidence_id="evidence"):
        super().__init__()
        self.evidence_id = evidence_id
        self.active = False
        self.parts = []
    def handle_starttag(self, tag, attrs):
        if tag == "script" and dict(attrs).get("id") == self.evidence_id:
            self.active = True
    def handle_endtag(self, tag):
        if tag == "script":
            self.active = False
    def handle_data(self, data):
        if self.active:
            self.parts.append(data)

def test_dashboard_evidence_matches_report():
    parser = EvidenceParser()
    parser.feed((ROOT / "docs/dashboard.html").read_text(encoding="utf-8"))
    actual = json.loads("".join(parser.parts))
    expected = json.loads((ROOT / "reports/benchmark-results.json").read_text(encoding="utf-8"))
    assert actual == expected

def test_dashboard_declares_development_scope():
    html = (ROOT / "docs/dashboard.html").read_text(encoding="utf-8")
    assert "Not a held-out benchmark" in html
    assert "prefers-reduced-motion" in html


def test_challenge_dashboard_matches_report():
    parser = EvidenceParser("challenge")
    parser.feed((ROOT / "docs/dashboard.html").read_text(encoding="utf-8"))
    actual = json.loads("".join(parser.parts))
    expected = json.loads((ROOT / "reports/challenge-relations-results.json").read_text(encoding="utf-8"))
    assert actual == expected
    assert len(actual["results"]) == 7
