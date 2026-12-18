"""Tests for normalize_barcode — the first test, mainly proving the harness works."""
import main


def test_strips_non_digits():
    assert main.normalize_barcode("978-0-13-468599-1") == "9780134685991"


def test_handles_spaces_and_letters():
    assert main.normalize_barcode(" abc 123 def 456 ") == "123456"


def test_empty_string():
    assert main.normalize_barcode("") == ""


def test_already_clean():
    assert main.normalize_barcode("012345678905") == "012345678905"


def test_only_non_digits():
    assert main.normalize_barcode("no-digits-here") == ""


# --- ISBN-10 check digit X ---------------------------------------------------

def test_keeps_isbn10_trailing_x():
    assert main.normalize_barcode("0-8044-2957-X") == "080442957X"


def test_uppercases_isbn10_trailing_x():
    assert main.normalize_barcode("080442957x") == "080442957X"


def test_drops_x_that_is_not_an_isbn10_check_digit():
    # Too many digits for an ISBN-10, so the X is noise.
    assert main.normalize_barcode("0123456789X") == "0123456789"
    # X in the middle is never a check digit.
    assert main.normalize_barcode("12345X6789") == "123456789"
    # Letters such as the X in "Xbox" are stripped like any other.
    assert main.normalize_barcode("Xbox 012345678905") == "012345678905"
