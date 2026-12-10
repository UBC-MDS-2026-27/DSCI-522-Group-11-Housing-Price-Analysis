
""" testing for check_file_format function """

import pytest

from src.check_file_format import check_file_format

# Normal cases


def test_txt_file_returns_tab(tmp_path):
    file = tmp_path / "data.txt"
    file.write_text("a\tb\tc\n1\t2\t3\n", encoding="utf-8")

    assert check_file_format(file) == "\t"


def test_csv_file_returns_comma(tmp_path):
    file = tmp_path / "data.csv"
    file.write_text("a,b,c\n1,2,3\n", encoding="utf-8")

    assert check_file_format(file) == ","


# Edge cases


def test_uppercase_extension_is_accepted(tmp_path):
    file = tmp_path / "DATA.CSV"
    file.write_text("a,b\n1,2\n", encoding="utf-8")

    assert check_file_format(file) == ","


# Errors


def test_unsupported_extension_raises(tmp_path):
    file = tmp_path / "data.xlsx"
    file.write_text("a,b\n1,2\n", encoding="utf-8")

    with pytest.raises(ValueError, match="extension"):
        check_file_format(file)


def test_empty_file_raises(tmp_path):
    file = tmp_path / "data.csv"
    file.write_text("", encoding="utf-8")

    with pytest.raises(ValueError, match="delimiter"):
        check_file_format(file)
