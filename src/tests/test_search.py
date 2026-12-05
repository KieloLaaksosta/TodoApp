from types import SimpleNamespace
from sqlalchemy.sql.elements import TextClause

from repositories.search_repository import (
    BASE_TABLE,
    _format_like_pattern,
    _generate_params,
    _generate_query,
    _get_additional_tables,
    _get_pattern_filter,
    _get_searched_types,
)

def make_field(key: str, table_name: str = BASE_TABLE):
    return SimpleNamespace(key=key, table_name=table_name)

def make_ref_type(key: str):
    return SimpleNamespace(key=key)

def make_search(
    search: str = "distributed systems",
    year_min: int = 2000,
    year_max: int = 2026,
    searched_fields: list | None = None,
    searched_types: list | None = None,
):
    return SimpleNamespace(
        search=search,
        year_min=year_min,
        year_max=year_max,
        searched_fields=searched_fields if searched_fields is not None else [],
        searched_types=searched_types if searched_types is not None else [],
    )

def normalize_sql(sql: str) -> str:
    return " ".join(sql.split())

class TestGetAdditionalTables:
    def test_empty_fields_returns_empty_string(self):
        assert _get_additional_tables([]) == ""

    def test_only_base_table_fields_returns_empty_string(self):
        fields = [make_field("title", BASE_TABLE), make_field("author", BASE_TABLE)]
        assert _get_additional_tables(fields) == ""

    def test_deduplicates_and_sorts_extra_tables(self):
        fields = [
            make_field("venue", "article_details"),
            make_field("title", BASE_TABLE),
            make_field("note", "extra_notes"),
            make_field("pages", "article_details"),
        ]
        sql = _get_additional_tables(fields)
        expected = (
            f"\n            LEFT JOIN article_details"
            f"\n                ON article_details.reference_id = {BASE_TABLE}.id"
            f"\n            LEFT JOIN extra_notes"
            f"\n                ON extra_notes.reference_id = {BASE_TABLE}.id"
        )
        assert sql == expected

class TestGetSearchedTypes:
    def test_empty_types_returns_null_tuple(self):
        assert _get_searched_types([]) == "(NULL)"

    def test_single_type(self):
        assert _get_searched_types([make_ref_type("article")]) == "('article')"

    def test_multiple_types_preserves_order(self):
        types = [make_ref_type("book"), make_ref_type("inproceedings")]
        assert _get_searched_types(types) == "('book', 'inproceedings')"

class TestGetPatternFilter:
    def test_empty_fields_returns_always_false(self):
        assert _get_pattern_filter([]) == "1 = 0"

    def test_single_field(self):
        fields = [make_field("title", BASE_TABLE)]
        assert _get_pattern_filter(fields) == f"{BASE_TABLE}.title LIKE :search"

    def test_multiple_fields_joined_with_or(self):
        fields = [
            make_field("title", BASE_TABLE),
            make_field("abstract", "abstracts"),
        ]
        assert (
            _get_pattern_filter(fields)
            == f"{BASE_TABLE}.title LIKE :search OR abstracts.abstract LIKE :search"
        )

class TestGenerateQuery:
    def test_returns_text_clause_with_expected_structure(self):
        search_obj = make_search(
            searched_fields=[
                make_field("title", BASE_TABLE),
                make_field("abstract", "abstracts"),
            ],
            searched_types=[make_ref_type("article"), make_ref_type("book")],
        )

        clause = _generate_query(search_obj)
        assert isinstance(clause, TextClause)

        sql = normalize_sql(clause.text)
        assert f"SELECT DISTINCT {BASE_TABLE}.reference_type, {BASE_TABLE}.bibtex_key, {BASE_TABLE}.author, {BASE_TABLE}.title, {BASE_TABLE}.year" in sql
        assert f"FROM {BASE_TABLE} LEFT JOIN abstracts ON abstracts.reference_id = {BASE_TABLE}.id" in sql
        assert f"WHERE {BASE_TABLE}.year >= :year_min AND {BASE_TABLE}.year <= :year_max" in sql
        assert f"AND {BASE_TABLE}.reference_type IN ('article', 'book')" in sql
        assert f"AND ( {BASE_TABLE}.title LIKE :search OR abstracts.abstract LIKE :search )" in sql

    def test_no_fields_and_no_types_still_produces_valid_sql_shape(self):
        search_obj = make_search(searched_fields=[], searched_types=[])
        sql = normalize_sql(_generate_query(search_obj).text)

        assert "LEFT JOIN" not in sql
        assert f"AND {BASE_TABLE}.reference_type IN (NULL)" in sql
        assert "AND ( 1 = 0 )" in sql

class TestGenerateParams:
    def test_builds_expected_parameter_dict(self):
        search_obj = make_search(
            search="  neural   networks  ",
            year_min=2015,
            year_max=2025,
        )

        params = _generate_params(search_obj)
        assert params == {
            "year_min": 2015,
            "year_max": 2025,
            "search": "%neural%networks%",
        }
        
class TestFormatLikePattern():
    def test_single_word(self):
        self.assertEqual(_format_like_pattern("Knuth"), "%Knuth%")

    def test_strips_outer_whitespace(self):
        self.assertEqual(_format_like_pattern("    \t\n Knuth  \t\r\n "), "%Knuth%")

    def test_multiple_words(self):
        self.assertEqual(
            _format_like_pattern("Donald Knuth 1968"),
            "%Donald%Knuth%1968%",
        )

    def test_collapses_mixed_inner_whitespace(self):
        self.assertEqual(
            _format_like_pattern("Donald   Knuth\t\n1968"),
            "%Donald%Knuth%1968%",
        )

    def test_empty_string(self):
        self.assertEqual(_format_like_pattern(""), "%%")

    def test_whitespace_only_string(self):
        self.assertEqual(_format_like_pattern("    "), "%%")
