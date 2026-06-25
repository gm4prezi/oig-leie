"""Client for screening against the OIG LEIE exclusion list.

The List of Excluded Individuals/Entities (LEIE) is published monthly by
the HHS Office of Inspector General as a downloadable CSV. This module
loads that CSV from a local path or a caller-provided file object and
offers simple lookups by individual name, business name, or NPI.

CRITICAL HONESTY: a returned match is a POSSIBLE match that requires human
verification. OIG requires confirming a potential match using additional
identifiers (SSN, date of birth, or other identifying data) before taking
any adverse action. This client never returns a definitive "excluded=true"
verdict. It surfaces candidates; a human makes the decision.
"""

from __future__ import annotations

import csv
import io
from pathlib import Path
from typing import IO, Iterable, Iterator, List, Optional, Union

from .exclusion import Exclusion

# The official LEIE downloadable database location, for reference only.
# This is documented so users know where the data comes from. The client
# does NOT fetch it during normal use, and tests never touch the network.
LEIE_DOWNLOAD_PAGE = "https://oig.hhs.gov/exclusions/exclusions_list.asp"

PathLike = Union[str, Path]


def _normalize(value: Optional[str]) -> str:
    """Lower-case and strip a value for case-insensitive comparison."""
    return (value or "").strip().lower()


def _digits(value: Optional[str]) -> str:
    """Keep only digits from a value (used to compare NPIs robustly)."""
    return "".join(ch for ch in (value or "") if ch.isdigit())


class LeieClient:
    """In-memory client over a parsed LEIE dataset.

    Construct it with :meth:`from_csv` (local path) or :meth:`from_fileobj`
    (an open text file object). The whole dataset is held in memory, which
    is appropriate for the LEIE file size and keeps lookups simple and fast.
    """

    def __init__(self, exclusions: Iterable[Exclusion]):
        self._exclusions: List[Exclusion] = list(exclusions)

    def __len__(self) -> int:
        return len(self._exclusions)

    def __iter__(self) -> Iterator[Exclusion]:
        return iter(self._exclusions)

    @property
    def exclusions(self) -> List[Exclusion]:
        """A copy of the loaded exclusion records."""
        return list(self._exclusions)

    # ------------------------------------------------------------------
    # Construction
    # ------------------------------------------------------------------
    @classmethod
    def from_fileobj(cls, fileobj: IO[str]) -> "LeieClient":
        """Build a client from an open text file object of LEIE CSV data."""
        reader = csv.DictReader(fileobj)
        return cls(Exclusion.from_row(row) for row in reader)

    @classmethod
    def from_csv(
        cls, path: PathLike, encoding: str = "utf-8-sig"
    ) -> "LeieClient":
        """Build a client by reading a LEIE CSV from a local path.

        ``utf-8-sig`` is the default encoding so a byte-order mark, if
        present in the downloaded file, is stripped transparently.
        """
        with open(path, "r", encoding=encoding, newline="") as handle:
            return cls.from_fileobj(handle)

    @classmethod
    def from_string(cls, data: str) -> "LeieClient":
        """Build a client from CSV text held in a string (handy for tests)."""
        return cls.from_fileobj(io.StringIO(data))

    # ------------------------------------------------------------------
    # Lookups (all return POSSIBLE matches requiring human verification)
    # ------------------------------------------------------------------
    def check_individual(
        self, last_name: str, first_name: Optional[str] = None
    ) -> List[Exclusion]:
        """Return POSSIBLE individual matches for a last name.

        Matching is case-insensitive. When ``first_name`` is provided it
        is matched as a prefix of the record's first name so that, for
        example, "Rob" matches "Robert". An empty ``last_name`` returns no
        matches rather than the entire dataset.

        The returned records are candidates that a human must verify with
        additional identifiers (SSN, DOB). They are not confirmed
        exclusions.
        """
        last = _normalize(last_name)
        if not last:
            return []
        first = _normalize(first_name)

        results: List[Exclusion] = []
        for exc in self._exclusions:
            if not exc.is_individual:
                continue
            if _normalize(exc.lastname) != last:
                continue
            if first and not _normalize(exc.firstname).startswith(first):
                continue
            results.append(exc)
        return results

    def check_business(self, name: str) -> List[Exclusion]:
        """Return POSSIBLE business matches for an entity name.

        Matching is case-insensitive and substring-based so partial names
        ("acme" matches "Acme Home Health LLC") surface candidates. An
        empty name returns no matches.

        The returned records require human verification and are not
        confirmed exclusions.
        """
        needle = _normalize(name)
        if not needle:
            return []
        return [
            exc
            for exc in self._exclusions
            if exc.is_business and needle in _normalize(exc.busname)
        ]

    def check_npi(self, npi: str) -> List[Exclusion]:
        """Return POSSIBLE matches whose NPI equals the supplied NPI.

        Only digits are compared, so formatting differences do not matter.
        An empty or all-blank NPI returns no matches. Note that many LEIE
        rows have no NPI on file, so the absence of an NPI match does not
        mean a person is clear.

        The returned records require human verification and are not
        confirmed exclusions.
        """
        target = _digits(npi)
        if not target:
            return []
        return [
            exc for exc in self._exclusions if _digits(exc.npi) == target
        ]


def download(url: str, dest: PathLike) -> Path:
    """Optionally download the LEIE CSV to ``dest``.

    This is a convenience helper for callers who want to refresh their
    local copy of the monthly file. It performs a real network request and
    is therefore NEVER called by the test suite or during normal library
    use. Provide the official monthly CSV URL from the LEIE download page
    (:data:`LEIE_DOWNLOAD_PAGE`).

    Returns the path the file was written to.
    """
    import urllib.request  # imported lazily so the dependency stays optional

    dest_path = Path(dest)
    dest_path.parent.mkdir(parents=True, exist_ok=True)
    with urllib.request.urlopen(url) as response:  # noqa: S310 (caller-supplied URL)
        dest_path.write_bytes(response.read())
    return dest_path
