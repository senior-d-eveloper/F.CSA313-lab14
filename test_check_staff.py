"""
Дүрэм бол КОД — тиймээс дүрмийг ч тестлэнэ (Лекц 8).
Хэмжүүр бүрд дор хаяж: нэг "зөрчил олох ёстой" тест, нэг "цэвэр мөрийг
зөрчил гэж тоолохгүй" тест бич (false positive-оос сэргийлнэ).

Ажиллуулах:  pytest -v
"""
import pytest

from check_staff import (check_accuracy, check_completeness, check_consistency,
                         check_timeliness, check_uniqueness, check_validity,
                         k_anonymity)

UNITS = {"U01": "Компьютерийн ухааны тэнхим", "U02": "Программ хангамжийн тэнхим"}


def row(**kw):
    """Толины бүх дүрмийг хангасан ЦЭВЭР мөр. Шаардлагатай талбараа kw-ээр дар."""
    base = {
        "staff_id": "S10001", "lastname": "Бат", "firstname": "Болд",
        "unit_id": "U01", "unit_name": "Компьютерийн ухааны тэнхим",
        "job_title": "Багш", "education": "Магистр",
        "email": "bold.b@example.edu", "ext_phone": "1234", "room": "304",
        "hire_date": "2015-09-01", "updated_at": "2026-03-01",
    }
    base.update(kw)
    return base


def rows_of(*dicts):
    return [(n, d) for n, d in enumerate(dicts, start=2)]


def test_u1_exact_duplicate_is_found():
    rows = rows_of(row(), row())
    assert [n for n, _ in check_uniqueness(rows)] == [3]


def test_u1_clean_rows_have_no_duplicates():
    rows = rows_of(row(), row(staff_id="S10002", firstname="Сүх", email="sukh.b@example.edu"))
    assert check_uniqueness(rows) == []



def codes(found):
    """[(n, "U2 ...")] -> [(n, "U2")]"""
    return [(n, why.split()[0]) for n, why in found]


# ------------------------------------------------------------------ Uniqueness U2
def test_u2_same_id_different_person_lower_row_is_found():
    rows = rows_of(row(), row(lastname="Дорж", firstname="Сараа", email="saraa.d@example.edu"))
    assert codes(check_uniqueness(rows)) == [(3, "U2")]


def test_u2_different_ids_are_not_flagged():
    rows = rows_of(row(), row(staff_id="S10002", lastname="Дорж", firstname="Сараа"))
    assert check_uniqueness(rows) == []


def test_u2_exact_duplicate_counted_only_as_u1():
    rows = rows_of(row(), row())
    assert codes(check_uniqueness(rows)) == [(3, "U1")]


# ------------------------------------------------------------------ Completeness
@pytest.mark.parametrize("value", ["", "   ", "-", "0", "мэдээлэл байхгүй", "мэдээлэл байхгvй"])
def test_c1_required_field_placeholder_is_found(value):
    assert codes(check_completeness(rows_of(row(email=value)))) == [(2, "C1")]


@pytest.mark.parametrize("value", ["-", "0", " ", "мэдээлэл байхгvй"])
def test_c2_optional_field_placeholder_is_found(value):
    assert codes(check_completeness(rows_of(row(room=value)))) == [(2, "C2")]


def test_completeness_clean_row_and_empty_optional_are_not_flagged():
    # Заавал биш талбар (ext_phone, room) жинхэнэ хоосон байж болно
    assert check_completeness(rows_of(row(), row(ext_phone="", room=""))) == []


# ------------------------------------------------------------------ Validity
@pytest.mark.parametrize("kw,code", [
    ({"staff_id": "S1001"}, "V1"),
    ({"email": "bold.b@example"}, "V2"),
    ({"email": "bold.b@@example.edu"}, "V2"),
    ({"email": "bold.bexample.edu"}, "V2"),
    ({"email": "bold.b@example.edu."}, "V2"),
    ({"email": "a@example.edu; b@example.edu"}, "V3"),
    ({"email": "a@example.edu b@example.edu"}, "V3"),
    ({"ext_phone": "123"}, "V4"),
    ({"ext_phone": "12345"}, "V4"),
    ({"room": "30"}, "V5"),
    ({"room": "304a"}, "V5"),          # латин 'a' — кирилл биш
    ({"hire_date": "2019/03/15"}, "V6"),
    ({"hire_date": "2026-13-01"}, "V6"),
    ({"updated_at": "15.03.2025"}, "V6"),
    ({"hire_date": "2026-09-02"}, "V7"),
])
def test_validity_violation_is_found(kw, code):
    assert codes(check_validity(rows_of(row(**kw)))) == [(2, code)]


@pytest.mark.parametrize("kw", [
    {}, {"room": "321а"}, {"room": ""}, {"ext_phone": ""},
    {"hire_date": "2026-09-01"},       # зааг: as-of өдөр — зөвшөөрнө
    {"email": ""}, {"ext_phone": "0"}, # орлуулагч — Completeness, Validity-д давхар тоолохгүй
])
def test_validity_clean_or_placeholder_is_not_flagged(kw):
    assert check_validity(rows_of(row(**kw))) == []


# ------------------------------------------------------------------ Consistency
@pytest.mark.parametrize("kw,code", [
    ({"firstname": "Tэмүүлэн"}, "CS1"),   # латин T
    ({"lastname": "Эpдэнэ"}, "CS1"),      # латин p
    ({"firstname": "Бат "}, "CS2"),
    ({"lastname": " Сүх"}, "CS2"),
    ({"firstname": "Нямдорж  "}, "CS2"),
    ({"education": "MSc"}, "CS3"),
    ({"education": "магистр"}, "CS3"),
    ({"education": "Магистр "}, "CS3"),
    ({"job_title": "Багш нар"}, "CS4"),
])
def test_consistency_violation_is_found(kw, code):
    assert codes(check_consistency(rows_of(row(**kw)))) == [(2, code)]


@pytest.mark.parametrize("kw", [
    {}, {"lastname": "Бат-Эрдэнэ"}, {"firstname": "Өлзий"}, {"firstname": "Үүрцайх"},
    {"education": "Доктор"}, {"job_title": "Ахлах мэргэжилтэн"},
])
def test_consistency_clean_row_is_not_flagged(kw):
    assert check_consistency(rows_of(row(**kw))) == []


# ------------------------------------------------------------------ Accuracy
def test_a1_unknown_unit_id_is_found():
    assert codes(check_accuracy(rows_of(row(unit_id="U99")), UNITS)) == [(2, "A1")]


def test_a2_unit_name_mismatch_is_found():
    rows = rows_of(row(unit_name="Программ хангамжийн тэнхим"),
                   row(unit_name="Компьютерийн ухааны тэнхим "))   # илүү зай — яг таарахгүй
    assert codes(check_accuracy(rows, UNITS)) == [(2, "A2"), (3, "A2")]


def test_accuracy_matching_unit_is_not_flagged():
    rows = rows_of(row(), row(unit_id="U02", unit_name="Программ хангамжийн тэнхим"))
    assert check_accuracy(rows, UNITS) == []


# ------------------------------------------------------------------ Timeliness
def test_t1_stale_record_is_found():
    rows = rows_of(row(updated_at="2024-08-31"), row(updated_at="2019-11-06"))
    assert codes(check_timeliness(rows)) == [(2, "T1"), (3, "T1")]


def test_timeliness_boundary_2024_09_01_is_not_stale():
    assert check_timeliness(rows_of(row(updated_at="2024-09-01"), row())) == []


def test_timeliness_invalid_date_is_not_double_counted():
    # Формат буруу огноо — V6 (Validity), Timeliness-д тоолохгүй
    assert check_timeliness(rows_of(row(updated_at="2019/01/01"))) == []


# ------------------------------------------------------------------ k-anonymity
def test_k_anonymity_unique_combination_is_found():
    rows = rows_of(row(), row(staff_id="S10002"), row(staff_id="S10003", education="Доктор"))
    assert k_anonymity(rows) == [4]


def test_k_anonymity_shared_combination_is_not_flagged():
    assert k_anonymity(rows_of(row(), row(staff_id="S10002"))) == []
