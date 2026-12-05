import unittest
from unittest.mock import patch

from entities.search import (
    MAX_TEXT_LEN,
    MIN_YEAR,
    SLIDER_MIN_YEAR,
    Search,
    SearchValidationError,
    _parse_seached_type,
    _parse_searched_field,
    _parse_year_range,
    _validate_search_length,
)

def _create_search_form(
    search="  distributed systems  ",
    reference_type="all",
    searched_field="all",
    year_min="1950",
    year_max="2020",
):
    return {
        "search": search,
        "reference_type": reference_type,
        "searched_field": searched_field,
        "year_min": year_min,
        "year_max": year_max,
    }

class TestSearchValidation(unittest.TestCase):
    @patch("entities.search.current_year", return_value=2026)
    def test_from_form_valid(self, _mock_year):
        result = Search.from_form(_create_search_form())

        self.assertEqual(result.search, "distributed systems")
        self.assertEqual(result.year_min, 1950)
        self.assertEqual(result.year_max, 2020)
        self.assertTrue(len(result.searched_types) > 0)
        self.assertTrue(len(result.searched_fields) > 0)

    @patch("entities.search.current_year", return_value=2026)
    def test_from_form_empty_search_produces_default(self, _mock_year):
        result = Search.from_form({})

        self.assertEqual(result.search, "")
        self.assertEqual(result.year_min, MIN_YEAR)
        self.assertEqual(result.year_max, 2026)
        self.assertEqual(list(result.searched_types), list(_parse_seached_type(None)))
        self.assertEqual(
            result.searched_fields,
            _parse_searched_field("", list(_parse_seached_type(None))),
        )

    def test_validate_search_length_max_and_over_max(self):
        exact_max = "a" * MAX_TEXT_LEN
        self.assertEqual(_validate_search_length(f"  {exact_max}  "), exact_max)

        with self.assertRaises(SearchValidationError):
            _validate_search_length("a" * (MAX_TEXT_LEN + 1))

    def test_from_form_search_too_long(self):
        form = _create_search_form(search="x" * (MAX_TEXT_LEN + 1))
        with self.assertRaises(SearchValidationError):
            Search.from_form(form)

    def test_parse_searched_type_valid_and_invalid(self):
        for raw in (None, "", "  ", "all"):
            with self.subTest(raw_type=raw):
                types = list(_parse_seached_type(raw))
                self.assertGreater(len(types), 0)

        single = list(_parse_seached_type("book"))
        self.assertEqual([t.key for t in single], ["book"])

        for bad_type in ("unknown_type", "Book", "DROP TABLE references"):
            with self.subTest(raw_type=bad_type):
                with self.assertRaises(SearchValidationError):
                    _parse_seached_type(bad_type)

    def test_parse_searched_field_filtered_by_type(self):
        book_types = list(_parse_seached_type("book"))
        all_book_fields = _parse_searched_field("all", book_types)
        self.assertGreater(len(all_book_fields), 0)
        for f in all_book_fields:
            self.assertTrue(f.is_allowed("book"))

        disallowed_for_book = _parse_searched_field("journal", book_types)
        self.assertEqual(disallowed_for_book, [])

    def test_parse_searched_field_unknown_raises(self):
        all_types = list(_parse_seached_type("all"))
        with self.assertRaises(SearchValidationError):
            _parse_searched_field("nonexistent_field_xyz", all_types)

    @patch("entities.search.current_year", return_value=2026)
    def test_parse_year_range_valid_and_slider_min(self, _mock_year):
        self.assertEqual(_parse_year_range(None, None), (MIN_YEAR, 2026))
        self.assertEqual(_parse_year_range(" 2000 ", " 2026 "), (2000, 2026))
        self.assertEqual(_parse_year_range("2020", "2020"), (2020, 2020))

        self.assertEqual(
            _parse_year_range(str(SLIDER_MIN_YEAR), "2025"),
            (MIN_YEAR, 2025),
        )

    @patch("entities.search.current_year", return_value=2026)
    def test_parse_year_range_invalid(self, _mock_year):
        invalid_pairs = [
            ("abc", "2020"),
            ("2000", "xyz"),
            ("", "2020"),
            ("2000", ""),
            ("0", "2020"),
            ("-10", "2020"),
            ("2000", "2027"),
            ("2025", "2020"),
        ]
        for raw_min, raw_max in invalid_pairs:
            with self.subTest(raw_min=raw_min, raw_max=raw_max):
                with self.assertRaises(SearchValidationError):
                    _parse_year_range(raw_min, raw_max)

    @patch("entities.search.current_year", return_value=2026)
    def test_from_form_propagates_validation_errors(self, _mock_year):
        bad_forms = [
            _create_search_form(reference_type="invalid_type"),
            _create_search_form(searched_field="invalid_field"),
            _create_search_form(year_min="2025", year_max="2020"),
            _create_search_form(year_max="2027"),
        ]
        for form in bad_forms:
            with self.subTest(form=form):
                with self.assertRaises(SearchValidationError):
                    Search.from_form(form)
