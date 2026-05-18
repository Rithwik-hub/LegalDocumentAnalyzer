"""Named Entity Recognition for legal documents - extracts parties, dates, amounts."""
import re
from typing import List, Dict


def extract_entities(text: str) -> Dict:
    """Extract legal entities from document text."""
    entities = {
        "parties": _extract_parties(text),
        "dates": _extract_dates(text),
        "monetary_values": _extract_monetary(text),
        "durations": _extract_durations(text),
    }
    return entities


def _extract_parties(text: str) -> List[Dict]:
    """Extract party names and roles from contract."""
    parties = []

    # Common patterns: "PARTY A" / "PARTY B", "hereinafter referred to as"
    patterns = [
        r'(?:between|by and between)\s+(.+?)\s*(?:\(.*?(?:hereinafter|referred to as)\s*["\']?(\w+)["\']?\))',
        r'(\w[\w\s&.,]+?)\s*\((?:hereinafter|referred to as)\s*["\']?(\w+)["\']?\)',
        r'"((?:Client|Contractor|Vendor|Employer|Employee|Licensor|Licensee|Company|Consultant|Service Provider|Disclosing Party|Receiving Party|Party [AB]))"',
        r'(?:the\s+)?(Client|Contractor|Vendor|Employer|Employee|Licensor|Licensee|Company|Consultant|Service Provider|Disclosing Party|Receiving Party)',
    ]

    found_roles = set()
    for pattern in patterns:
        matches = re.finditer(pattern, text, re.IGNORECASE)
        for match in matches:
            groups = match.groups()
            if len(groups) >= 2:
                name = groups[0].strip()
                role = groups[1].strip()
            else:
                name = groups[0].strip()
                role = groups[0].strip()

            if role.lower() not in found_roles and len(name) < 100:
                found_roles.add(role.lower())
                parties.append({"name": name, "role": role})

    # If no parties found, use generic
    if not parties:
        parties = [
            {"name": "Party A", "role": "First Party"},
            {"name": "Party B", "role": "Second Party"},
        ]

    return parties[:2]  # Max 2 parties for asymmetric analysis


def _extract_dates(text: str) -> List[Dict]:
    """Extract dates from contract."""
    dates = []
    date_patterns = [
        r'(\d{1,2}(?:st|nd|rd|th)?\s+(?:January|February|March|April|May|June|July|August|September|October|November|December),?\s+\d{4})',
        r'((?:January|February|March|April|May|June|July|August|September|October|November|December)\s+\d{1,2},?\s+\d{4})',
        r'(\d{1,2}[/-]\d{1,2}[/-]\d{2,4})',
        r'(\d{4}[/-]\d{1,2}[/-]\d{1,2})',
    ]

    for pattern in date_patterns:
        matches = re.finditer(pattern, text, re.IGNORECASE)
        for match in matches:
            # Get surrounding context to determine date purpose
            start = max(0, match.start() - 50)
            end = min(len(text), match.end() + 50)
            context = text[start:end].lower()

            purpose = "general"
            if "effective" in context or "commence" in context:
                purpose = "effective_date"
            elif "expir" in context or "terminat" in context:
                purpose = "expiration"
            elif "renew" in context:
                purpose = "renewal"
            elif "notice" in context:
                purpose = "notice_deadline"

            dates.append({"date": match.group(1), "purpose": purpose, "context": context.strip()})

    return dates[:10]


def _extract_monetary(text: str) -> List[Dict]:
    """Extract monetary values."""
    amounts = []
    pattern = r'[\$£€]\s*[\d,]+(?:\.\d{2})?(?:\s*(?:million|billion|thousand|USD|GBP|EUR))?'
    matches = re.finditer(pattern, text, re.IGNORECASE)

    for match in matches:
        start = max(0, match.start() - 40)
        context = text[start:match.end() + 40].strip()
        amounts.append({"amount": match.group(), "context": context})

    return amounts[:10]


def _extract_durations(text: str) -> List[Dict]:
    """Extract time durations (notice periods, term lengths)."""
    durations = []
    pattern = r'(\d+)\s*(days?|months?|years?|weeks?)\s*(?:written\s+)?(?:notice|period|term|prior)'
    matches = re.finditer(pattern, text, re.IGNORECASE)

    for match in matches:
        start = max(0, match.start() - 30)
        context = text[start:match.end() + 30].strip()
        durations.append({
            "value": int(match.group(1)),
            "unit": match.group(2).rstrip("s"),
            "context": context
        })

    return durations[:10]
