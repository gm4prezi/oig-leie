"""Optional MCP server exposing LEIE exclusion screening.

This module is only importable when the optional ``mcp`` extra is
installed::

    pip install "oig-leie[mcp]"

It exposes a single tool, ``check_exclusion``, that surfaces POSSIBLE
matches against a locally loaded LEIE CSV. The path to that CSV is taken
from the ``OIG_LEIE_CSV`` environment variable.

CRITICAL HONESTY: results are POSSIBLE matches requiring human
verification with additional identifiers (SSN, DOB). The tool never
returns a definitive "excluded" verdict.
"""

from __future__ import annotations

import os
from dataclasses import asdict
from functools import lru_cache
from typing import Optional

try:
    from mcp.server.fastmcp import FastMCP
except ImportError as exc:  # pragma: no cover - exercised only without extra
    raise ImportError(
        "The MCP server requires the optional 'mcp' extra. "
        'Install it with: pip install "oig-leie[mcp]"'
    ) from exc

from .client import LeieClient

CSV_ENV_VAR = "OIG_LEIE_CSV"

mcp = FastMCP("oig-leie")


@lru_cache(maxsize=1)
def _load_client() -> LeieClient:
    """Load the LEIE client once from the configured CSV path."""
    path = os.environ.get(CSV_ENV_VAR)
    if not path:
        raise RuntimeError(
            f"Set the {CSV_ENV_VAR} environment variable to the path of a "
            "local LEIE CSV file before starting the server."
        )
    return LeieClient.from_csv(path)


@mcp.tool()
def check_exclusion(
    last_name: str = "",
    first_name: Optional[str] = None,
    npi: Optional[str] = None,
) -> dict:
    """Surface POSSIBLE LEIE matches for a person.

    Provide a last name (with optional first name) and/or an NPI. The
    response lists candidate records. A non-empty ``matches`` list does
    NOT mean the person is excluded: each candidate must be verified by a
    human using additional identifiers (SSN, date of birth). This mirrors
    a "sources surface candidates, humans decide" posture.
    """
    client = _load_client()

    matches = []
    seen = set()
    for record in (
        client.check_individual(last_name, first_name) if last_name else []
    ) + (client.check_npi(npi) if npi else []):
        key = id(record)
        if key in seen:
            continue
        seen.add(key)
        matches.append(asdict(record))

    return {
        "match_count": len(matches),
        "matches": matches,
        "requires_human_verification": True,
        "disclaimer": (
            "These are POSSIBLE matches only. OIG requires verifying any "
            "potential match with additional identifiers (SSN, date of "
            "birth) before taking adverse action. This tool does not "
            "confirm exclusion."
        ),
    }


def main() -> None:
    """Entry point that runs the MCP server over stdio."""
    mcp.run()


if __name__ == "__main__":  # pragma: no cover
    main()
