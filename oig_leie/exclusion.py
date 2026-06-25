"""Data model for a single OIG LEIE exclusion record.

The List of Excluded Individuals/Entities (LEIE) is published by the
U.S. Department of Health and Human Services, Office of Inspector General
(OIG). Each row describes one individual or entity that has been excluded
from participation in federal healthcare programs.

CRITICAL HONESTY: a name (or even NPI) match against the LEIE is NOT a
confirmed exclusion. OIG explicitly requires that a potential match be
verified using additional identifiers (Social Security Number, date of
birth, or other identifying data) before any adverse action is taken.
This module surfaces possible matches for a human to verify. It never
asserts that a given person is definitively excluded.
"""

from __future__ import annotations

from dataclasses import dataclass, fields

# Column names as they appear in the official OIG LEIE CSV header.
# OIG publishes the file with these exact (upper-cased) field names.
CSV_FIELDNAMES = (
    "LASTNAME",
    "FIRSTNAME",
    "MIDNAME",
    "BUSNAME",
    "GENERAL",
    "SPECIALTY",
    "UPIN",
    "NPI",
    "DOB",
    "ADDRESS",
    "CITY",
    "STATE",
    "ZIP",
    "EXCLTYPE",
    "EXCLDATE",
    "REINDATE",
    "WAIVERDATE",
    "WVRSTATE",
)


@dataclass(frozen=True)
class Exclusion:
    """One LEIE exclusion record.

    Every field is stored as a plain string exactly as it appeared in the
    source CSV (empty string when the column was blank). Storing the raw
    value keeps the record auditable. Callers that need typed values
    (for example a parsed exclusion date) should convert explicitly.

    A populated ``Exclusion`` returned from a search is a POSSIBLE match,
    not a confirmed exclusion. See the module docstring.
    """

    lastname: str = ""
    firstname: str = ""
    midname: str = ""
    busname: str = ""
    general: str = ""
    specialty: str = ""
    upin: str = ""
    npi: str = ""
    dob: str = ""
    address: str = ""
    city: str = ""
    state: str = ""
    zip: str = ""
    excltype: str = ""
    excldate: str = ""
    reindate: str = ""
    waiverdate: str = ""
    wvrstate: str = ""

    @property
    def is_individual(self) -> bool:
        """True when this record describes a person rather than a business."""
        return bool(self.lastname) and not self.busname

    @property
    def is_business(self) -> bool:
        """True when this record describes an entity rather than a person."""
        return bool(self.busname)

    @property
    def display_name(self) -> str:
        """A human-readable name for the record (person or business)."""
        if self.is_business:
            return self.busname
        parts = [self.firstname, self.midname, self.lastname]
        return " ".join(p for p in parts if p).strip()

    @classmethod
    def from_row(cls, row: dict[str, str]) -> "Exclusion":
        """Build an ``Exclusion`` from a CSV ``DictReader`` row.

        Unknown columns are ignored and missing columns default to "".
        Matching of the row keys to dataclass fields is case-insensitive
        so that minor header-casing differences do not break parsing.
        """
        normalized = {
            (key or "").strip().lower(): (value or "").strip()
            for key, value in row.items()
        }
        field_names = {f.name for f in fields(cls)}
        kwargs = {
            name: normalized[name]
            for name in field_names
            if name in normalized
        }
        return cls(**kwargs)
