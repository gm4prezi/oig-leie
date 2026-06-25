"""Tests for the Exclusion dataclass and row parsing."""

from __future__ import annotations

from oig_leie import CSV_FIELDNAMES, Exclusion


def test_from_row_maps_known_columns() -> None:
    row = {
        "LASTNAME": "TESTERSON",
        "FIRSTNAME": "ALICE",
        "NPI": "1234567893",
        "EXCLTYPE": "1128a1",
        "UNKNOWNCOL": "ignored",
    }
    exc = Exclusion.from_row(row)
    assert exc.lastname == "TESTERSON"
    assert exc.firstname == "ALICE"
    assert exc.npi == "1234567893"
    assert exc.excltype == "1128a1"


def test_from_row_strips_whitespace_and_defaults_blanks() -> None:
    exc = Exclusion.from_row({"LASTNAME": "  TESTERSON  ", "FIRSTNAME": None})
    assert exc.lastname == "TESTERSON"
    assert exc.firstname == ""
    assert exc.busname == ""


def test_is_individual_and_is_business() -> None:
    person = Exclusion(lastname="TESTERSON", firstname="ALICE")
    business = Exclusion(busname="SAMPLE CLINIC INC")
    assert person.is_individual and not person.is_business
    assert business.is_business and not business.is_individual


def test_display_name_for_person_and_business() -> None:
    person = Exclusion(lastname="TESTERSON", firstname="ALICE", midname="B")
    assert person.display_name == "ALICE B TESTERSON"
    business = Exclusion(busname="SAMPLE CLINIC INC")
    assert business.display_name == "SAMPLE CLINIC INC"


def test_csv_fieldnames_cover_dataclass_fields() -> None:
    # Every published column should be a recognized lowercase field name.
    lowercased = {name.lower() for name in CSV_FIELDNAMES}
    field_names = {f for f in vars(Exclusion()).keys()}
    assert lowercased == field_names
