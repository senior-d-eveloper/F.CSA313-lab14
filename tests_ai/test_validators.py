"""
Ажил 2: AI-ийн бичсэн тестүүд — validators.py-ийн СПЕЦИФИКАЦИ (docstring)-ийн дагуу.
AI: Claude (Anthropic), Claude Code. Prompt: prompts/ajil2.md
Дүрэм: код спецификациас зөрвөл тестийг СПЕЦИФИКАЦИЙН дагуу бичнэ.
"""
import pytest

from validators import is_valid_email, password_strength


# ---------------------------------------------------------------- is_valid_email
def test_email_valid_basic():
    assert is_valid_email("user@example.com") is True


def test_email_valid_short_domain():
    # Спецификацийн жишээ домэйн: b.co
    assert is_valid_email("a@b.co") is True


def test_email_missing_at_rejected():
    # Дүрэм 1: '@' яг нэг
    assert is_valid_email("user.example.com") is False


def test_email_two_at_signs_rejected():
    # Дүрэм 1: '@' яг НЭГ байх ёстой
    assert is_valid_email("a@b@example.com") is False


def test_email_no_dot_in_domain_rejected():
    # Дүрэм 2: '@'-ийн дараа дор хаяж нэг '.'
    assert is_valid_email("user@localhost") is False


def test_email_dot_only_before_at_rejected():
    # Дүрэм 2: '.' нь '@'-ийн ДАРААХ хэсэгт байх ёстой, өмнөх хэсэгт биш
    assert is_valid_email("first.last@examplecom") is False


def test_email_empty_local_part_rejected():
    # Дүрэм 3: '@'-ийн өмнөх хэсэг хоосон биш
    assert is_valid_email("@example.com") is False


def test_email_test_domain_rejected():
    # Дүрэм 4
    assert is_valid_email("user@test.com") is False


def test_email_test_domain_uppercase_rejected():
    # Дүрэм 4: домэйн том/жижиг үсэг ялгахгүй тул TEST.COM ч мөн test.com
    assert is_valid_email("A@TEST.COM") is False


def test_email_domain_starting_with_dot_follows_literal_spec():
    # ЗАСВАР (оюутны шийдвэр): спецификаци тодорхойгүй. Дүрэм 2 зөвхөн "'@'-ийн дараа
    # дор хаяж нэг '.'" гэдэг — 'a@.com' үүнийг хангана. Толинд байхгүй дүрэм
    # (домэйний шошго хоосон биш) зохиохгүйн тулд спецификацийн ҮСГЭН тайлбарыг сонгов.
    # Тодруулах асуулт README-д.
    assert is_valid_email("a@.com") is True


def test_email_other_domain_containing_test_accepted():
    # mytest.com нь test.com биш — хүлээн авна
    assert is_valid_email("user@mytest.com") is True


# ---------------------------------------------------------------- password_strength
@pytest.mark.parametrize("pw", ["", "a", "abc1234", "1234567"])
def test_password_shorter_than_8_is_weak(pw):
    assert password_strength(pw) == "weak"


@pytest.mark.parametrize("pw", ["abcdefgh", "12345678", "!!!!!!!!", "abcdefgh!"])
def test_password_8plus_missing_digit_or_letter_is_medium(pw):
    assert password_strength(pw) == "medium"


@pytest.mark.parametrize("pw", ["abcdefg1", "abcd1234", "1234567a", "пароль12"])
def test_password_8plus_with_digit_and_letter_is_strong(pw):
    assert password_strength(pw) == "strong"


def test_password_boundary_7_vs_8():
    assert password_strength("abc1234") == "weak"     # 7 тэмдэгт
    assert password_strength("abc12345") == "strong"  # 8 тэмдэгт
