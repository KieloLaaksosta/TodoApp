from dataclasses import dataclass, field

@dataclass(frozen=True)
class RefType:
    key: str
    display_name: str

BASE_TABLE = "latex_references"

BOOK = RefType(key="book", display_name="Book")
ARTICLE = RefType(key="article", display_name="Article")

REF_TYPES: dict[str, RefType] = {
    BOOK.key: BOOK,
    ARTICLE.key: ARTICLE,
}

@dataclass(frozen=True)
class Field:
    name: str
    display_name: str
    table_name: str
    max_len: int | None = None
    required_for: frozenset[str] = field(default_factory=frozenset)
    allowed_for: frozenset[str] = field(default_factory=frozenset)

    def is_required(self, ref_type_key: str) -> bool:
        return ref_type_key in self.required_for

    def is_allowed(self, ref_type_key: str) -> bool:
        return not self.allowed_for or ref_type_key in self.allowed_for

ALL_TYPES = frozenset(REF_TYPES.keys())
BOOK_ONLY = frozenset({BOOK.key})
ARTICLE_ONLY = frozenset({ARTICLE.key})

FIELDS: dict[str, Field] = {
    "bibtex_key": Field(
        name="bibtex_key",
        display_name="Bibtex key",
        table_name=BASE_TABLE,
        max_len=100,
        required_for=ALL_TYPES,
        allowed_for=ALL_TYPES,
    ),
    "reference_type": Field(
        name="reference_type",
        display_name="Reference type",
        table_name=BASE_TABLE,
        max_len=None,
        required_for=ALL_TYPES,
        allowed_for=ALL_TYPES,
    ),
    "title": Field(
        name="title",
        display_name="Title",
        table_name=BASE_TABLE,
        max_len=255,
        required_for=ALL_TYPES,
        allowed_for=ALL_TYPES,
    ),
    "author": Field(
        name="author",
        display_name="Author name",
        table_name=BASE_TABLE,
        max_len=255,
        required_for=ALL_TYPES,
        allowed_for=ALL_TYPES,
    ),
    "year": Field(
        name="year",
        display_name="Year",
        table_name=BASE_TABLE,
        max_len=None,
        required_for=ALL_TYPES,
        allowed_for=ALL_TYPES,
    ),
    "description": Field(
        name="description",
        display_name="Description",
        table_name=BASE_TABLE,
        max_len=255,
        required_for=frozenset(),
        allowed_for=ALL_TYPES,
    ),
    "publisher": Field(
        name="publisher",
        display_name="Publisher name",
        table_name="books",
        max_len=255,
        required_for=BOOK_ONLY,
        allowed_for=BOOK_ONLY,
    ),
    "journal": Field(
        name="journal",
        display_name="Journal name",
        table_name="articles",
        max_len=255,
        required_for=ARTICLE_ONLY,
        allowed_for=ARTICLE_ONLY,
    ),
    "volume": Field(
        name="volume",
        display_name="Volume",
        table_name="articles",
        max_len=255,
        required_for=ARTICLE_ONLY,
        allowed_for=ARTICLE_ONLY,
    ),
    "pages": Field(
        name="pages",
        display_name="Pages",
        table_name="articles",
        max_len=255,
        required_for=ARTICLE_ONLY,
        allowed_for=ARTICLE_ONLY,
    ),
}

def get_type(key: str | None) -> RefType | None:
    if key is None:
        return None
    return REF_TYPES.get(key)

def get_field(name: str) -> Field:
    return FIELDS[name]

def get_type_names():
    return [t.display_name for t in REF_TYPES.values()]

def get_field_names():
    return [f.display_name for f in iter_fields()]

def iter_fields() -> list[Field]:
    return list(FIELDS.values())
