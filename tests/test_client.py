"""Tests for the LeieClient lookups against a synthetic fixture.

All names in the fixture are made up. None refer to real individuals or
entities. The tests never make network calls.
"""

from __future__ import annotations

import io

import pytest

from oig_leie import Exclusion, LeieClient


def test_loads_all_rows(client: LeieClient) -> None:
    assert len(client) == 6
    assert all(isinstance(exc, Exclusion) for exc in client)


def test_exact_individual_match(client: LeieClient) -> None:
    results = client.check_individual("Sampleton", "Roberta")
    assert len(results) == 1
    assert results[0].firstname == "ROBERTA"
    assert results[0].npi == "1234567893"


def test_last_name_only_returns_all_with_that_surname(client: LeieClient) -> None:
    results = client.check_individual("Sampleton")
    assert len(results) == 2
    first_names = {r.firstname for r in results}
    assert first_names == {"ROBERTA", "ROBERT"}


def test_case_insensitive_matching(client: LeieClient) -> None:
    lower = client.check_individual("sampleton", "roberta")
    upper = client.check_individual("SAMPLETON", "ROBERTA")
    mixed = client.check_individual("SaMpLeToN", "RoBeRtA")
    assert lower == upper == mixed
    assert len(lower) == 1


def test_first_name_prefix_match(client: LeieClient) -> None:
    # "Rob" should surface both ROBERTA and ROBERT (prefix match).
    results = client.check_individual("Sampleton", "Rob")
    assert len(results) == 2


def test_no_match_returns_empty_list(client: LeieClient) -> None:
    assert client.check_individual("Nonexistent") == []
    assert client.check_individual("Sampleton", "Zelda") == []


def test_empty_last_name_returns_empty(client: LeieClient) -> None:
    assert client.check_individual("") == []
    assert client.check_individual("   ") == []


def test_npi_match(client: LeieClient) -> None:
    results = client.check_npi("9876543210")
    assert len(results) == 1
    assert results[0].lastname == "SAMPLETON"
    assert results[0].firstname == "ROBERT"


def test_npi_match_ignores_formatting(client: LeieClient) -> None:
    results = client.check_npi("123-456-7893")
    assert len(results) == 1
    assert results[0].firstname == "ROBERTA"


def test_npi_no_match_and_empty(client: LeieClient) -> None:
    assert client.check_npi("0000000000") == []
    assert client.check_npi("") == []
    assert client.check_npi("   ") == []


def test_business_exact_and_partial(client: LeieClient) -> None:
    exact = client.check_business("PLACEHOLDER HOME HEALTH LLC")
    assert len(exact) == 1
    assert exact[0].busname == "PLACEHOLDER HOME HEALTH LLC"

    partial = client.check_business("placeholder")
    assert len(partial) == 1
    assert partial[0].is_business


def test_business_case_insensitive(client: LeieClient) -> None:
    results = client.check_business("zztop sample clinic")
    assert len(results) == 1
    assert results[0].busname == "ZZTOP SAMPLE CLINIC INC"


def test_business_empty_returns_empty(client: LeieClient) -> None:
    assert client.check_business("") == []


def test_individual_search_excludes_businesses(client: LeieClient) -> None:
    # A business row has no last name, so individual search must not hit it.
    assert client.check_individual("PLACEHOLDER HOME HEALTH LLC") == []


def test_business_search_excludes_individuals(client: LeieClient) -> None:
    assert client.check_business("Sampleton") == []


def test_from_string_and_from_fileobj_round_trip() -> None:
    data = (
        "LASTNAME,FIRSTNAME,BUSNAME,NPI\n"
        "DOEFAKE,JANE,,1112223334\n"
    )
    from_string = LeieClient.from_string(data)
    from_fileobj = LeieClient.from_fileobj(io.StringIO(data))
    assert len(from_string) == len(from_fileobj) == 1
    assert from_string.check_individual("Doefake")[0].npi == "1112223334"


def test_returned_records_are_immutable(client: LeieClient) -> None:
    record = client.check_individual("Sampleton", "Roberta")[0]
    with pytest.raises(Exception):
        record.firstname = "CHANGED"  # type: ignore[misc]
