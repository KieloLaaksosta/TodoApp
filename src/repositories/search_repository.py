from typing import Any
from sqlalchemy import text
from config import db
from entities.field import Field, RefType, BASE_TABLE
from entities.search import Search
from entities.reference import Reference

def _format_like_pattern(search: str) -> str:
    cleaned = " ".join(search.strip().split())
    return f"%{cleaned.replace(' ', '%')}%"

def _get_additional_tables(searched_fields: list[Field]) -> str:
    tables = {
        field.table_name
        for field in searched_fields
        if field.table_name != BASE_TABLE
    }

    return "".join(
        f"\n            LEFT JOIN {table}"
        f"\n                ON {table}.reference_id = {BASE_TABLE}.id"
        for table in sorted(tables)
    )

def _get_searched_types(searched_types: list[RefType]) -> str:
    if not searched_types:
        return "(NULL)"

    return "(" + ", ".join(
        f"'{ref_type.key}'"
        for ref_type in searched_types
    ) + ")"

def _get_pattern_filter(searched_fields: list[Field]) -> str:
    if not searched_fields:
        return "1 = 0"

    return " OR ".join(
        f"{field.table_name}.{field.key} LIKE :search"
        for field in searched_fields
    )

def _generate_query(search: Search):
    additional_tables = _get_additional_tables(search.searched_fields)
    searched_types = _get_searched_types(search.searched_types)
    pattern_filter = _get_pattern_filter(search.searched_fields)

    return text(f"""
        SELECT DISTINCT
            {BASE_TABLE}.reference_type,
            {BASE_TABLE}.bibtex_key,
            {BASE_TABLE}.author,
            {BASE_TABLE}.title,
            {BASE_TABLE}.year
        FROM
            {BASE_TABLE}
            {additional_tables}
        WHERE
            {BASE_TABLE}.year >= :year_min
            AND {BASE_TABLE}.year <= :year_max
            AND {BASE_TABLE}.reference_type IN {searched_types}
            AND (
                {pattern_filter}
            )
        ORDER BY
            {BASE_TABLE}.id
    """)

def _generate_params(search: Search) -> dict[str, Any]:
    params = {
        "year_min": search.year_min,
        "year_max": search.year_max,
        "search": _format_like_pattern(search.search)
    }

    return params

def search_references(search: Search):
    sql = _generate_query(search)
    params = _generate_params(search)

    result = db.session.execute(sql, params).mappings().all()
    return [Reference.from_db_row(row) for row in result]
