from dataclasses import dataclass, field
from typing import Mapping
from entities.field import Field, RefType, get_field, get_type, iter_fields, REF_TYPES
from utils import current_year

MAX_TEXT_LEN = 255
MIN_YEAR = 1
SLIDER_MIN_YEAR = 1900

class SearchValidationError(ValueError):
    pass

def _validate_search_length(search_text: str) -> str:
    cleaned = search_text.strip()
    if len(cleaned) > MAX_TEXT_LEN:
        raise SearchValidationError(
            f"Search query too long. Maximum: {MAX_TEXT_LEN} characters."
        )
    return cleaned

def _parse_seached_type(raw_type: str | None) -> list[RefType]:
    value = (raw_type or "all").strip()
    if not value or value == "all":
        return REF_TYPES.values()

    ref_type = get_type(value)
    if ref_type is None:
        raise SearchValidationError(f"Unknown reference type: {value}")
    return [ref_type]

def _is_field_allowed(checked_field: Field, allowed_type_keys: set[str]) -> bool:
    return any(checked_field.is_allowed(key) for key in allowed_type_keys)

def _parse_searched_field(raw_field: str, searched_types: list[RefType]) -> list[Field]:
    value = (raw_field or "").strip()
    allowed_type_keys = {t.key for t in searched_types}

    if not value or value == "all":
        return [f for f in iter_fields() if _is_field_allowed(f, allowed_type_keys)]

    try:
        parsed_field = get_field(value)
    except KeyError as e:
        raise SearchValidationError(f"Unknown searched field: {value}") from e

    return [parsed_field] if _is_field_allowed(parsed_field, allowed_type_keys) else []

def _parse_year_range(raw_min: str, raw_max: str):
    if raw_min is None:
        min_year = MIN_YEAR
    else:
        try:
            min_year = int(raw_min.strip())
        except ValueError as e:
            raise SearchValidationError("Invalid year. Must be an integer.") from e

    if min_year == SLIDER_MIN_YEAR:
        min_year = MIN_YEAR

    if min_year < MIN_YEAR:
        raise SearchValidationError(f"Minimum year must be at least {MIN_YEAR}.")

    if raw_max is None:
        max_year = current_year()
    else:
        try:
            max_year = int(raw_max.strip())
        except ValueError as e:
            raise SearchValidationError("Invalid year. Must be an integer.") from e

    if max_year > current_year():
        raise SearchValidationError(f"Maxumum year can be at most {current_year()}.")

    if min_year > max_year:
        raise SearchValidationError(
            "Minimum year cannot be greater than maximum year."
        )

    return min_year, max_year

@dataclass
class Search:
    search: str = ""
    searched_fields: list[Field] = field(default_factory=list)
    searched_types: list[RefType] = field(default_factory=list)
    year_min: int = MIN_YEAR
    year_max: int = current_year()

    @classmethod
    def from_form(cls, form: Mapping[str, str]) -> "Search":
        search_text = _validate_search_length(form.get("search") or "")
        searched_types = _parse_seached_type(form.get("reference_type"))
        searched_fields = _parse_searched_field(form.get("searched_field"), searched_types)
        year_min, year_max = _parse_year_range(form.get("year_min"), form.get("year_max"))

        return cls(
            search=search_text,
            searched_fields=searched_fields,
            searched_types=searched_types,
            year_min=year_min,
            year_max=year_max,
        )
