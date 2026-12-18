"""
Ажил 2 туршилт: AI-д ЗӨВХӨН кодыг (docstring-гүй) өгч бичүүлсэн тестүүд.
AI: Claude (Anthropic), Claude Code. Prompt: prompts/ajil2.md ("Зөвхөн код" хэсэг)
AI кодыг үнэн гэж үзэж, одоогийн ажиллагааг "баталгаажуулсан" тест бичсэн.
"""
import pytest

from validators import is_valid_email, password_strength


def test_email_with_at_is_valid():
    assert is_valid_email("user@example.com") is True


def test_email_without_at_is_invalid():
    assert is_valid_email("userexample.com") is False


def test_email_test_com_is_invalid():
    assert is_valid_email("user@test.com") is False


def test_email_only_at_sign_is_valid():
    # Код зөвхөн '@' байгаа эсэхийг шалгадаг тул True
    assert is_valid_email("@") is True


def test_email_without_dot_is_valid():
    assert is_valid_email("user@localhost") is True


def test_email_uppercase_test_com_is_valid():
    # endswith("@test.com") нь том үсэгт тохирохгүй
    assert is_valid_email("USER@TEST.COM") is True


@pytest.mark.parametrize("pw,expected", [
    ("short1", "weak"), ("abcdefgh", "medium"), ("12345678", "medium"), ("abcd1234", "strong"),
])
def test_password_strength(pw, expected):
    assert password_strength(pw) == expected
