"""
Tests for is_isbn and the ISBN-vs-UPC routing in lookup_metadata.

A 13-digit code is an ISBN only with the Bookland prefix 978/979. EAN-13 codes
starting with 0 or 1 are retail barcodes (a UPC-A with a leading zero is the
common case for US movies and games) and must go to the UPC lookup.
"""
import pytest

import main


@pytest.mark.parametrize("code", [
    "9780134685991",  # ISBN-13, 978
    "9791032305690",  # ISBN-13, 979
    "0134685997",     # ISBN-10
    "080442957X",     # ISBN-10 with X check digit
    "3161484100",     # ISBN-10 not starting with 0/1
])
def test_is_isbn_accepts_isbns(code):
    assert main.is_isbn(code)


@pytest.mark.parametrize("code", [
    "0012569828708",  # EAN-13 of a UPC-A, leading 0
    "1234567890128",  # EAN-13 starting with 1
    "5051892002974",  # EAN-13, other prefix
    "012569828708",   # UPC-A
    "12345678",       # too short
    "",
])
def test_is_isbn_rejects_retail_barcodes(code):
    assert not main.is_isbn(code)


@pytest.fixture
def lookups(mocker):
    return {
        "google": mocker.patch.object(
            main, "lookup_isbn_google", return_value=("A Book", "An Author", {})
        ),
        "openlibrary": mocker.patch.object(
            main, "lookup_isbn_openlibrary", return_value=(None, None, {})
        ),
        "upc": mocker.patch.object(
            main, "lookup_upc_upcdatabase", return_value=("A Movie", "movie", None, {})
        ),
    }


@pytest.mark.parametrize("code", ["0012569828708", "1234567890128"])
def test_ean13_starting_with_0_or_1_goes_to_upc_lookup(lookups, code):
    title, media_type, *_ = main.lookup_metadata(code)

    assert (title, media_type) == ("A Movie", "movie")
    lookups["upc"].assert_called_once_with(code)
    lookups["google"].assert_not_called()


@pytest.mark.parametrize("code", ["9780134685991", "0-8044-2957-X"])
def test_isbns_go_to_book_lookup(lookups, code):
    title, media_type, *_ = main.lookup_metadata(code)

    assert (title, media_type) == ("A Book", "book")
    lookups["google"].assert_called_once_with(main.normalize_barcode(code))
    lookups["upc"].assert_not_called()


def test_scan_keeps_isbn10_x_end_to_end(client, lookups):
    r = client.post("/scan", json={"barcode": "0-8044-2957-x"})

    assert r.status_code == 200
    body = r.json()
    assert body["normalized_barcode"] == "080442957X"
    assert body["item"]["barcode"] == "080442957X"
    assert body["item"]["media_type"] == "book"
    lookups["google"].assert_called_once_with("080442957X")
