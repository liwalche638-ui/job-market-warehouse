"""
normalizer.py — data cleaning and normalization.

Pure functions — no database calls, no side effects.
Easily testable in isolation.
"""

import re


# ── Title cleaning ─────────────────────────────────────────────

_TITLE_NOISE = [
    r'\(H/F\)', r'\(F/H\)', r'\(M/F\)',   # parenthesized forms first
    r'\bH/F\b', r'\bF/H\b', r'\bH\.F\b', r'\bF\.H\b',
    r'\bM/F\b', r'\bM\.F\b',
    r'\(\s*\)',                             # empty parentheses left after removal
    r'\s{2,}',                             # multiple spaces
]

_TITLE_MAP = {
    r'data\s+engineer':                         'Data Engineer',
    r'data\s+scientist':                        'Data Scientist',
    r'data\s+analyst':                          'Data Analyst',
    r'analytics\s+engineer':                    'Analytics Engineer',
    r'ml\s+engineer|machine\s+learning\s+engineer': 'ML Engineer',
    r'mlops':                                   'MLOps Engineer',
    r'data\s+architect':                        'Data Architect',
    r'bi\s+developer|business\s+intelligence':  'BI Developer',
    r'data\s+platform':                         'Data Platform Engineer',
    r'big\s+data':                              'Big Data Engineer',
    r'lead\s+data':                             'Lead Data Engineer',
    r'chief\s+data\s+officer':                  'Chief Data Officer',
}


def clean_title(raw: str) -> str | None:
    """
    Remove noise (H/F, etc.) from a raw job title.

    Examples:
        "Data Engineer H/F"        → "Data Engineer"
        "Senior Data Engineer H/F" → "Senior Data Engineer"
        "Data Engineer (H/F)"      → "Data Engineer"
    """
    if not raw:
        return None

    title = raw
    for pattern in _TITLE_NOISE:
        title = re.sub(pattern, ' ', title, flags=re.IGNORECASE)

    return title.strip()


def normalize_title(raw: str) -> str:
    """
    Map a raw title to a standardized job family.

    Examples:
        "Senior Data Engineer H/F" → "Data Engineer"
        "GCP Lead Data Engineer"   → "Data Engineer"
        "Chef de projet"           → "Other"
    """
    if not raw:
        return "Other"

    for pattern, normalized in _TITLE_MAP.items():
        if re.search(pattern, raw, re.IGNORECASE):
            return normalized

    return "Other"


# ── Company ────────────────────────────────────────────────────

def slugify(name: str) -> str:
    """
    Convert a company name to a URL-safe slug.

    Examples:
        "Sopra Steria" → "sopra-steria"
        "Mistral AI"   → "mistral-ai"
        "MC2I"         → "mc2i"
    """
    if not name:
        return ""

    slug = name.lower()
    slug = re.sub(r'[^a-z0-9]+', '-', slug)
    slug = slug.strip('-')
    return slug


# ── Location ───────────────────────────────────────────────────

_LOCATION_PATTERN = re.compile(r'^(?P<city>.+?)\s*-\s*(?P<dept>\d{2,3})$')


def parse_location(raw: str) -> dict:
    """
    Extract city and department from a raw location string.

    Examples:
        "Paris - 75"     → {"city": "Paris", "department": "75"}
        "Paris 10e - 75" → {"city": "Paris", "department": "75"}
        "France"         → {"city": None,    "department": None}
    """
    if not raw:
        return {"city": None, "department": None}

    match = _LOCATION_PATTERN.match(raw.strip())
    if match:
        city_raw = match.group("city")
        dept     = match.group("dept")

        # Strip arrondissement : "Paris 10e" → "Paris"
        city = re.sub(r'\s+\d+e?r?$', '', city_raw, flags=re.IGNORECASE).strip()

        return {"city": city, "department": dept}

    return {"city": None, "department": None}


# ── Contract ───────────────────────────────────────────────────

_CONTRACT_MAP = {
    'cdi':        'CDI',
    'cdd':        'CDD',
    'freelance':  'Freelance',
    'stage':      'Stage',
    'alternance': 'Alternance',
    'interim':    'Intérim',
}


def normalize_contract(raw: str | None) -> str | None:
    """
    Normalize contract type to a standard value.

    Examples:
        "CDI"       → "CDI"
        "cdi"       → "CDI"
        "freelance" → "Freelance"
    """
    if not raw:
        return None
    return _CONTRACT_MAP.get(raw.lower().strip(), raw.strip())