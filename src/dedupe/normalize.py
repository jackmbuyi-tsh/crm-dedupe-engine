"""Normalization: turn messy user input into comparable forms."""

from __future__ import annotations

import re
import unicodedata

LEGAL_SUFFIXES = {
    "inc", "incorporated", "corp", "corporation", "co", "company", "ltd", "limited", "llc", "llp",
    "ltee", "limitee", "enr", "senc", "sa", "sarl", "gmbh", "plc",
}
ABBREVIATIONS = {
    "intl": "international", "int'l": "international", "mfg": "manufacturing", "svcs": "services",
    "svc": "service", "tech": "technologies", "assoc": "associates", "bros": "brothers", "&": "and",
    "st": "saint", "ste": "sainte",
}
STREET_TYPES = {"street": "st", "avenue": "ave", "av": "ave", "boulevard": "blvd", "road": "rd", "rue": "rue",
                "chemin": "ch", "drive": "dr"}


def strip_accents(text: str) -> str:
    return "".join(c for c in unicodedata.normalize("NFKD", text) if not unicodedata.combining(c))


def tokens(text: str) -> list[str]:
    text = strip_accents(text).lower().replace("&", " & ")
    return [t for t in re.split(r"[^a-z0-9&']+", text) if t]


def company_name(name: str) -> str:
    """'ACME Int'l Inc.' -> 'acme international'"""
    out = []
    for t in tokens(name):
        t = ABBREVIATIONS.get(t, t).replace("'", "")
        if t in LEGAL_SUFFIXES:
            continue
        out.append(t)
    return " ".join(out)


def phone(raw: str | None) -> str | None:
    """North American numbers to 10 digits; anything else -> None."""
    if not raw:
        return None
    digits = re.sub(r"\D", "", raw.split("x")[0].split("ext")[0])
    if len(digits) == 11 and digits.startswith("1"):
        digits = digits[1:]
    return digits if len(digits) == 10 else None


# Webmail providers that ignore dots in the local part.
DOTLESS_DOMAINS = {"gmail.com": "gmail.com", "googlemail.com": "gmail.com"}


def email(raw: str | None) -> str | None:
    if not raw or "@" not in raw:
        return None
    local, _, domain = raw.strip().lower().rpartition("@")
    local = local.split("+")[0]
    if domain in DOTLESS_DOMAINS:
        local, domain = local.replace(".", ""), DOTLESS_DOMAINS[domain]
    return f"{local}@{domain}" if local and "." in domain else None


def website_domain(raw: str | None) -> str | None:
    if not raw:
        return None
    host = re.sub(r"^[a-z]+://", "", raw.strip().lower()).split("/")[0].split(":")[0]
    return host.removeprefix("www.") or None


def postal_code(raw: str | None) -> str | None:
    if not raw:
        return None
    s = re.sub(r"\s", "", raw.upper())
    return s or None
