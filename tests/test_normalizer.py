"""
tests/test_normalizer.py — unit tests for normalizer.py.
No database required — pure functions only.
"""

from app.loader.normalizer import (
    clean_title,
    normalize_title,
    normalize_contract,
    parse_location,
    slugify,
)


# ── clean_title ────────────────────────────────────────────────

class TestCleanTitle:

    def test_removes_hf(self):
        assert clean_title("Data Engineer H/F") == "Data Engineer"

    def test_removes_fh(self):
        assert clean_title("Data Scientist F/H") == "Data Scientist"

    def test_removes_parentheses_hf(self):
        assert clean_title("Data Engineer (H/F)") == "Data Engineer"

    def test_preserves_seniority(self):
        assert clean_title("Senior Data Engineer H/F") == "Senior Data Engineer"

    def test_none_returns_none(self):
        assert clean_title(None) is None


# ── normalize_title ────────────────────────────────────────────

class TestNormalizeTitle:

    def test_data_engineer(self):
        assert normalize_title("Data Engineer H/F") == "Data Engineer"

    def test_senior_data_engineer(self):
        assert normalize_title("Senior Data Engineer H/F") == "Data Engineer"

    def test_data_scientist(self):
        assert normalize_title("Data Scientist H/F") == "Data Scientist"

    def test_analytics_engineer(self):
        assert normalize_title("Analytics Engineer H/F") == "Analytics Engineer"

    def test_unknown_returns_other(self):
        assert normalize_title("Chef de projet") == "Other"

    def test_none_returns_other(self):
        assert normalize_title(None) == "Other"


# ── slugify ────────────────────────────────────────────────────

class TestSlugify:

    def test_simple(self):
        assert slugify("Datadog") == "datadog"

    def test_spaces(self):
        assert slugify("Sopra Steria") == "sopra-steria"

    def test_special_chars(self):
        assert slugify("Mistral AI") == "mistral-ai"

    def test_uppercase(self):
        assert slugify("KARAVEL GROUPE") == "karavel-groupe"

    def test_empty(self):
        assert slugify("") == ""


# ── parse_location ─────────────────────────────────────────────

class TestParseLocation:

    def test_simple_paris(self):
        result = parse_location("Paris - 75")
        assert result["city"] == "Paris"
        assert result["department"] == "75"

    def test_paris_arrondissement(self):
        result = parse_location("Paris 10e - 75")
        assert result["city"] == "Paris"
        assert result["department"] == "75"

    def test_lyon(self):
        result = parse_location("Lyon - 69")
        assert result["city"] == "Lyon"
        assert result["department"] == "69"

    def test_france_no_dept(self):
        result = parse_location("France")
        assert result["city"] is None
        assert result["department"] is None

    def test_none(self):
        result = parse_location(None)
        assert result["city"] is None
        assert result["department"] is None


# ── normalize_contract ─────────────────────────────────────────

class TestNormalizeContract:

    def test_cdi(self):
        assert normalize_contract("CDI") == "CDI"

    def test_cdi_lowercase(self):
        assert normalize_contract("cdi") == "CDI"

    def test_freelance(self):
        assert normalize_contract("freelance") == "Freelance"

    def test_none(self):
        assert normalize_contract(None) is None