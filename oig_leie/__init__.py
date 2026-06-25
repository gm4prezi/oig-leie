"""oig-leie: a Python client for the OIG LEIE healthcare exclusion list.

The List of Excluded Individuals/Entities (LEIE) is the federal database of
individuals and entities excluded from participation in Medicare, Medicaid,
and all other federal healthcare programs. It is published monthly by the
HHS Office of Inspector General as a downloadable CSV.

Screening against the LEIE is a mandatory part of healthcare credentialing
and enrollment. This package loads the published CSV and offers simple
name, business, and NPI lookups.

CRITICAL HONESTY: a match returned by this library is a POSSIBLE match that
requires human verification. OIG requires confirming a potential match with
additional identifiers (SSN, date of birth, or other identifying data)
before any adverse action is taken. This library surfaces candidates. A
human makes the exclusion decision. It never returns a definitive verdict.
"""

from .client import LEIE_DOWNLOAD_PAGE, LeieClient, download
from .exclusion import CSV_FIELDNAMES, Exclusion

__all__ = [
    "LeieClient",
    "Exclusion",
    "download",
    "CSV_FIELDNAMES",
    "LEIE_DOWNLOAD_PAGE",
    "__version__",
]

__version__ = "0.1.0"
