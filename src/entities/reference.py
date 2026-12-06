from dataclasses import dataclass
from entities.field import RefType, get_type, iter_fields
from utils import current_year

MIN_YEAR = 1
KEY_ALLOWED_CHARS = set(
    "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789.:_-"
)

class ReferenceValidationError(ValueError):
    pass

def _extract_raw(form) -> dict[str, str]:
    return {f.key: form.get(f.key) for f in iter_fields()}

def _clean_raw(raw: dict[str, str], ref_type: RefType) -> dict[str, str]:
    cleaned: dict[str, str | None] = {}
    type_key = ref_type.key if ref_type else ""

    for f in iter_fields():
        value = raw.get(f.key)
        if value is None:
            cleaned[f.key] = None
            continue

        stripped = value.strip()
        if not stripped:
            cleaned[f.key] = None
        elif ref_type is not None and not f.is_allowed(type_key):
            cleaned[f.key] = None
        else:
            cleaned[f.key] = stripped

    return cleaned

def _parse_year(year_value: str) -> int:
    if year_value is None:
        raise ReferenceValidationError("Empty year.")
    try:
        year = int(year_value)
    except ValueError as exc:
        raise ReferenceValidationError("Invalid year. Must be an integer.") from exc

    max_year = current_year()
    if year < MIN_YEAR or year > max_year:
        raise ReferenceValidationError(
            f"The year must be at most {max_year} and at least {MIN_YEAR}."
        )
    return year

def _validate_cleaned(cleaned: dict[str, str], ref_type: RefType):
    for f in iter_fields():
        value = cleaned.get(f.key)

        if f.is_required(ref_type.key) and value is None:
            raise ReferenceValidationError(f"Empty {f.display_name.lower()}.")

        if f.max_len is not None and value is not None and len(value) > f.max_len:
            raise ReferenceValidationError(
                f"{f.display_name} too long. Maximum: {f.max_len} characters"
            )

    bibtex_key = cleaned.get("bibtex_key") or ""
    if not set(bibtex_key) <= KEY_ALLOWED_CHARS:
        raise ReferenceValidationError(
            "Invalid key: use only A-Z, a-z, 0-9, and _ . : -"
        )


@dataclass
class Reference:  # pylint: disable=too-many-instance-attributes
    type: RefType
    key: str
    author: str
    title: str
    year: int
    publisher: str | None = None
    journal: str | None = None
    volume: str | None = None
    pages: str | None = None
    description: str | None = None

    def __str__(self) -> str:
        return f"{self.key}: {self.title} by {self.author}"

    @classmethod
    def from_form(cls, form) -> "Reference":
        raw = _extract_raw(form)

        raw_type = (raw.get("reference_type") or "").strip()
        if not raw_type:
            raise ReferenceValidationError("Empty reference type.")

        ref_type = get_type(raw_type)
        if ref_type is None:
            raise ReferenceValidationError(f"Unknown reference type: {raw_type}")

        cleaned = _clean_raw(raw, ref_type)
        _validate_cleaned(cleaned, ref_type)
        year = _parse_year(cleaned["year"])

        return cls(
            type=ref_type,
            key=cleaned["bibtex_key"],
            author=cleaned["author"],
            title=cleaned["title"],
            year=year,
            publisher=cleaned["publisher"],
            journal=cleaned["journal"],
            volume=cleaned["volume"],
            pages=cleaned["pages"],
            description=cleaned["description"],
        )

    @classmethod
    def from_db_row(cls, row) -> "Reference":
        return Reference(
            type=get_type(row.get("reference_type")),
            key=row.get("bibtex_key"),
            author=row.get("author"),
            title=row.get("title"),
            year=int(row.get("year")),
            description=row.get("description"),
            publisher=row.get("publisher"),
            journal=row.get("journal"),
            volume=row.get("volume"),
            pages=row.get("pages"),
        )
