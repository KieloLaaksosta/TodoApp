from dataclasses import dataclass
from typing import Mapping
from utils import current_year

MAX_TEXT_LEN = 255
MIN_YEAR = 1
SLIDER_MIN_YEAR = 1800

REF_TYPES = ["book", "article"]
FIELDS = ["bibtex key", "author", "title", "publisher", "journal", "volume", "pages", "description"]

ALLOWED_REF_TYPES = {"all", *REF_TYPES}
ALLOWED_SEARCH_FIELDS = {"all", *FIELDS}

class SearchValidationError(ValueError):
    pass

def _parse_optional_year(
    raw_value: str | int | None,
    *,
    field_label: str,
    default: int,
    max_year: int,
) -> int:
    if raw_value is None:
        return default
    if isinstance(raw_value, str):
        raw_value = raw_value.strip()
        if not raw_value:
            return default
    try:
        year = int(raw_value)
    except (TypeError, ValueError) as exc:
        raise SearchValidationError(f"Invalid {field_label}. Must be an integer.") from exc

    if year < MIN_YEAR or year > max_year:
        raise SearchValidationError(
            f"The {field_label} must be at most {max_year} and at least {MIN_YEAR}."
        )
    return year


@dataclass
class Search:
    search: str = ""
    reference_type: str = "all"
    searched_field: str = "all"
    year_min: int = MIN_YEAR
    year_max: int | None = None

    def __post_init__(self) -> None:
        max_year = current_year()

        self.search = (self.search or "").strip()
        if len(self.search) > MAX_TEXT_LEN:
            raise SearchValidationError(
                f"Search query too long. Maximum: {MAX_TEXT_LEN} characters"
            )

        if self.reference_type not in ALLOWED_REF_TYPES:
            raise SearchValidationError(
                f"Invalid reference type: {self.reference_type}. "
                f"Allowed types: {['all', *REF_TYPES]}"
            )

        if self.searched_field not in ALLOWED_SEARCH_FIELDS:
            raise SearchValidationError(
                f"Invalid searched field: {self.searched_field}. "
                f"Allowed fields: {['all', *FIELDS]}"
            )

        if self.year_min < MIN_YEAR or self.year_min > max_year:
            raise SearchValidationError(
                f"The minimum year must be at most {max_year} and at least {MIN_YEAR}."
            )

        resolved_max = max_year if self.year_max is None else self.year_max
        if resolved_max < MIN_YEAR or resolved_max > max_year:
            raise SearchValidationError(
                f"The maximum year must be at most {max_year} and at least {MIN_YEAR}."
            )

        if self.year_min > resolved_max:
            raise SearchValidationError(
                "Minimum year cannot be greater than maximum year."
            )

        self.year_max = resolved_max

    @property
    def has_advanced(self) -> bool:
        return (
            self.reference_type != "all"
            or self.searched_field != "all"
            or self.year_min > MIN_YEAR
            or (self.year_max is not None and self.year_max < current_year())
        )

    @classmethod
    def from_form(cls, form: Mapping[str, str]) -> "Search":
        max_year = current_year()

        raw_search = form.get("search", "")
        raw_ref_type = (form.get("reference_type") or "all").strip()
        raw_field = (form.get("searched_field") or "all").strip()

        raw_min = form.get("year_min")
        raw_max = form.get("year_max")

        default_min = MIN_YEAR
        if raw_min is not None and str(raw_min).strip() != "":
            try:
                parsed_min = int(str(raw_min).strip())
                if parsed_min == SLIDER_MIN_YEAR and raw_max is None:
                    default_min = MIN_YEAR
            except ValueError:
                pass

        year_min = _parse_optional_year(
            raw_min,
            field_label="minimum year",
            default=default_min,
            max_year=max_year,
        )
        year_max = _parse_optional_year(
            raw_max,
            field_label="maximum year",
            default=max_year,
            max_year=max_year,
        )

        return cls(
            search=raw_search,
            reference_type=raw_ref_type,
            searched_field=raw_field,
            year_min=year_min,
            year_max=year_max,
        )