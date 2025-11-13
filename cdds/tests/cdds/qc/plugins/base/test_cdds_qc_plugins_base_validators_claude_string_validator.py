# (C) British Crown Copyright 2023-2025, Met Office.
# Please see LICENSE.md for license details.

"""
Tests for cdds.qc.plugins.base.validators.ValidatorFactory.string_validator method.
"""

import pytest
from cdds.common.validation import ValidationError
from cdds.qc.plugins.base.validators import ValidatorFactory


def test_string_validator_without_regex_accepts_strings():
    """Test that validator without regex accepts any string value."""
    validator = ValidatorFactory.string_validator()

    # Should not raise any exception
    validator("hello")
    validator("world")
    validator("test string")
    validator("")
    validator("123")
    validator("special!@#$%^&*()")


def test_string_validator_without_regex_rejects_integer():
    """Test that validator without regex rejects integer values."""
    validator = ValidatorFactory.string_validator()

    with pytest.raises(ValidationError) as exc_info:
        validator(42)

    error_msg = str(exc_info.value)
    assert "'42' is not a string" in error_msg
    assert "int" in error_msg


def test_string_validator_without_regex_rejects_float():
    """Test that validator without regex rejects float values."""
    validator = ValidatorFactory.string_validator()

    with pytest.raises(ValidationError) as exc_info:
        validator(3.14)

    error_msg = str(exc_info.value)
    assert "'3.14' is not a string" in error_msg
    assert "float" in error_msg


def test_string_validator_without_regex_rejects_none():
    """Test that validator without regex rejects None."""
    validator = ValidatorFactory.string_validator()

    with pytest.raises(ValidationError) as exc_info:
        validator(None)

    error_msg = str(exc_info.value)
    assert "'None' is not a string" in error_msg
    assert "NoneType" in error_msg


def test_string_validator_without_regex_rejects_list():
    """Test that validator without regex rejects list values."""
    validator = ValidatorFactory.string_validator()

    with pytest.raises(ValidationError) as exc_info:
        validator(["hello", "world"])

    error_msg = str(exc_info.value)
    assert "is not a string" in error_msg
    assert "list" in error_msg


def test_string_validator_without_regex_rejects_dict():
    """Test that validator without regex rejects dict values."""
    validator = ValidatorFactory.string_validator()

    with pytest.raises(ValidationError) as exc_info:
        validator({"key": "value"})

    error_msg = str(exc_info.value)
    assert "is not a string" in error_msg
    assert "dict" in error_msg


def test_string_validator_without_regex_rejects_boolean():
    """Test that validator without regex rejects boolean values."""
    validator = ValidatorFactory.string_validator()

    with pytest.raises(ValidationError) as exc_info:
        validator(True)

    assert "is not a string" in str(exc_info.value)

    with pytest.raises(ValidationError) as exc_info:
        validator(False)

    assert "is not a string" in str(exc_info.value)


def test_string_validator_with_regex_accepts_matching_string():
    """Test that validator with regex accepts strings that match the pattern."""
    validator = ValidatorFactory.string_validator(r"^hello")

    # Should not raise exception for strings starting with "hello"
    validator("hello")
    validator("hello world")
    validator("helloworld")


def test_string_validator_with_regex_rejects_non_matching_string():
    """Test that validator with regex rejects strings that don't match the pattern."""
    validator = ValidatorFactory.string_validator(r"^hello")

    with pytest.raises(ValidationError) as exc_info:
        validator("goodbye")

    error_msg = str(exc_info.value)
    assert "'goodbye' does not match regular expression" in error_msg
    assert "^hello" in error_msg


def test_string_validator_with_regex_rejects_non_string():
    """Test that validator with regex first checks if value is a string."""
    validator = ValidatorFactory.string_validator(r"^\d+$")

    # Even though 123 matches the pattern \d+, it's not a string
    with pytest.raises(ValidationError) as exc_info:
        validator(123)

    error_msg = str(exc_info.value)
    assert "is not a string" in error_msg


def test_string_validator_with_digit_pattern():
    """Test that validator works with digit-matching regex."""
    validator = ValidatorFactory.string_validator(r"^\d+$")

    validator("123")
    validator("456789")
    validator("0")

    with pytest.raises(ValidationError):
        validator("abc")

    with pytest.raises(ValidationError):
        validator("12a34")


def test_string_validator_with_complex_pattern():
    """Test that validator works with complex regex patterns."""
    # Pattern for variant label like "r1i1p1f1"
    validator = ValidatorFactory.string_validator(r"^r\d+i\d+p\d+f\d+$")

    validator("r1i1p1f1")
    validator("r2i10p5f3")
    validator("r100i200p300f400")

    with pytest.raises(ValidationError):
        validator("r1i1p1")  # Missing f part

    with pytest.raises(ValidationError):
        validator("invalid")


def test_string_validator_with_prefix_pattern():
    """Test that validator works with prefix-matching patterns."""
    validator = ValidatorFactory.string_validator(r"^days since")

    validator("days since 1850-01-01")
    validator("days since 2000-01-01 00:00:00")
    validator("days since")

    with pytest.raises(ValidationError):
        validator("hours since 1850-01-01")

    with pytest.raises(ValidationError):
        validator("Days since 1850-01-01")  # Case sensitive


def test_string_validator_returns_callable():
    """Test that string_validator returns a callable function."""
    validator = ValidatorFactory.string_validator()
    assert callable(validator)

    validator_with_regex = ValidatorFactory.string_validator(r"^\d+$")
    assert callable(validator_with_regex)


def test_string_validator_with_empty_string():
    """Test that validator handles empty strings correctly."""
    validator = ValidatorFactory.string_validator()

    # Empty string should pass type check
    validator("")

    # Empty string should fail pattern that requires content
    validator_with_pattern = ValidatorFactory.string_validator(r"^\d+$")
    with pytest.raises(ValidationError):
        validator_with_pattern("")


def test_string_validator_with_whitespace_strings():
    """Test that validator handles whitespace strings."""
    validator = ValidatorFactory.string_validator()

    validator(" ")
    validator("  ")
    validator("\t")
    validator("\n")
    validator("   \t\n   ")


def test_string_validator_with_multiline_string():
    """Test that validator accepts multiline strings."""
    validator = ValidatorFactory.string_validator()

    multiline = """This is
a multiline
string"""
    validator(multiline)


def test_string_validator_regex_uses_match_not_search():
    """Test that validator uses re.match (matches from start) not re.search."""
    validator = ValidatorFactory.string_validator(r"test")

    # Should match strings starting with "test"
    validator("test")
    validator("testing")
    validator("test123")

    # Should NOT match strings with "test" in the middle
    with pytest.raises(ValidationError):
        validator("my test string")

    with pytest.raises(ValidationError):
        validator("atest")


def test_string_validator_with_special_characters_in_string():
    """Test that validator accepts strings with special characters."""
    validator = ValidatorFactory.string_validator()

    validator("hello@world.com")
    validator("path/to/file")
    validator("data_set_name")
    validator("item-with-dashes")
    validator("value$with#symbols!")


def test_string_validator_with_unicode_strings():
    """Test that validator accepts unicode strings."""
    validator = ValidatorFactory.string_validator()

    validator("hello 世界")
    validator("café")
    validator("Москва")
    validator("🎉🎊")


def test_string_validator_case_sensitive_regex():
    """Test that regex matching is case-sensitive by default."""
    validator = ValidatorFactory.string_validator(r"^Hello")

    validator("Hello")
    validator("Hello World")

    with pytest.raises(ValidationError):
        validator("hello")

    with pytest.raises(ValidationError):
        validator("HELLO")


def test_string_validator_with_case_insensitive_regex():
    """Test that validator can use case-insensitive regex patterns."""
    validator = ValidatorFactory.string_validator(r"(?i)^hello")

    # With (?i) flag, should match any case
    validator("hello")
    validator("Hello")
    validator("HELLO")
    validator("HeLLo World")


def test_string_validator_multiple_instances_independent():
    """Test that multiple validator instances are independent."""
    validator_no_regex = ValidatorFactory.string_validator()
    validator_digits = ValidatorFactory.string_validator(r"^\d+$")
    validator_letters = ValidatorFactory.string_validator(r"^[a-z]+$")

    # No regex validator accepts any string
    validator_no_regex("anything")
    validator_no_regex("123")
    validator_no_regex("abc")

    # Digit validator only accepts digits
    validator_digits("123")
    with pytest.raises(ValidationError):
        validator_digits("abc")

    # Letter validator only accepts lowercase letters
    validator_letters("abc")
    with pytest.raises(ValidationError):
        validator_letters("123")


def test_string_validator_returns_none_on_success():
    """Test that validator returns None when validation succeeds."""
    validator = ValidatorFactory.string_validator()

    result = validator("test")
    assert result is None

    validator_with_regex = ValidatorFactory.string_validator(r"^\d+$")
    result = validator_with_regex("123")
    assert result is None


def test_string_validator_with_dot_star_pattern():
    """Test that validator works with .* (match anything) pattern."""
    validator = ValidatorFactory.string_validator(r"^.*$")

    # Should match any string
    validator("anything")
    validator("")
    validator("123")
    validator("!@#$%")


def test_string_validator_with_alternation_pattern():
    """Test that validator works with alternation (|) in regex."""
    validator = ValidatorFactory.string_validator(r"^(option1|option2|option3)$")

    validator("option1")
    validator("option2")
    validator("option3")

    with pytest.raises(ValidationError):
        validator("option4")

    with pytest.raises(ValidationError):
        validator("option1extra")


def test_string_validator_with_character_class():
    """Test that validator works with character classes in regex."""
    validator = ValidatorFactory.string_validator(r"^[A-Z][a-z]+$")

    validator("Hello")
    validator("World")
    validator("Test")

    with pytest.raises(ValidationError):
        validator("hello")  # Doesn't start with uppercase

    with pytest.raises(ValidationError):
        validator("HELLO")  # All uppercase


def test_string_validator_with_quantifiers():
    """Test that validator works with regex quantifiers."""
    validator = ValidatorFactory.string_validator(r"^a{3}$")

    validator("aaa")

    with pytest.raises(ValidationError):
        validator("aa")

    with pytest.raises(ValidationError):
        validator("aaaa")


def test_string_validator_error_message_format_without_regex():
    """Test that error message format is correct when no regex is provided."""
    validator = ValidatorFactory.string_validator()

    with pytest.raises(ValidationError) as exc_info:
        validator(123)

    error_msg = str(exc_info.value)
    assert "'123' is not a string, but" in error_msg
    assert "<class 'int'>" in error_msg


def test_string_validator_error_message_format_with_regex():
    """Test that error message format is correct when regex doesn't match."""
    validator = ValidatorFactory.string_validator(r"^test\d+$")

    with pytest.raises(ValidationError) as exc_info:
        validator("invalid")

    error_msg = str(exc_info.value)
    assert "'invalid' does not match regular expression" in error_msg
    assert "^test\\d+$" in error_msg


def test_string_validator_with_escape_sequences_in_regex():
    """Test that validator works with escape sequences in regex."""
    validator = ValidatorFactory.string_validator(r"^\d{4}-\d{2}-\d{2}$")

    validator("2023-12-31")
    validator("1850-01-01")

    with pytest.raises(ValidationError):
        validator("2023/12/31")

    with pytest.raises(ValidationError):
        validator("2023-1-1")


def test_string_validator_with_optional_parts():
    """Test that validator works with optional parts in regex."""
    validator = ValidatorFactory.string_validator(r"^test\d*$")

    validator("test")
    validator("test1")
    validator("test123")

    with pytest.raises(ValidationError):
        validator("testing")


def test_string_validator_partial_match_behavior():
    """Test that re.match allows partial matches (doesn't require full string match)."""
    validator = ValidatorFactory.string_validator(r"^\d+")

    # re.match matches from the start but doesn't require matching the whole string
    validator("123")
    validator("123abc")  # Matches because starts with digits
    validator("123 xyz")

    with pytest.raises(ValidationError):
        validator("abc123")  # Doesn't start with digits


def test_string_validator_with_anchored_pattern():
    """Test that validator with both ^ and $ anchors requires full string match."""
    validator = ValidatorFactory.string_validator(r"^\d+$")

    validator("123")
    validator("456789")

    # Should fail because $ requires end of string
    with pytest.raises(ValidationError):
        validator("123abc")

    with pytest.raises(ValidationError):
        validator("123 ")


def test_string_validator_with_word_boundary():
    """Test that validator works with word boundary assertions."""
    validator = ValidatorFactory.string_validator(r"^\btest\b")

    validator("test")
    validator("test ")  # \b matches between 't' and ' '
    validator("test!")  # \b matches between 't' and '!'

    # "test123" should fail because '3' is a word character, no boundary
    with pytest.raises(ValidationError):
        validator("test123")

    # Note: re.match starts from beginning, so \b at start is redundant with ^
    with pytest.raises(ValidationError):
        validator("atest")


def test_string_validator_with_lookahead():
    """Test that validator works with lookahead assertions."""
    validator = ValidatorFactory.string_validator(r"^(?=.*\d)(?=.*[a-z]).+$")

    # Must contain at least one digit and one lowercase letter
    validator("test123")
    validator("abc1")

    with pytest.raises(ValidationError):
        validator("testonly")  # No digit

    with pytest.raises(ValidationError):
        validator("123456")  # No lowercase letter


def test_string_validator_with_bytes_raises():
    """Test that validator rejects bytes objects."""
    validator = ValidatorFactory.string_validator()

    with pytest.raises(ValidationError) as exc_info:
        validator(b"hello")

    error_msg = str(exc_info.value)
    assert "is not a string" in error_msg
    assert "bytes" in error_msg
