from sqlalchemy.exc import IntegrityError

from sqlalchemy import text
from config import db
from entities.reference import Reference

SELECT = """
    SELECT 
        lr.reference_type, 
        lr.bibtex_key, 
        lr.author, 
        lr.title, 
        lr.year, 
        lr.description,
        b.publisher,
        a.journal,
        a.volume,
        a.pages
    FROM latex_references as lr
    LEFT JOIN books AS b ON b.reference_id = lr.id
    LEFT JOIN articles AS a ON a.reference_id = lr.id
"""

def _row_to_reference(row) -> Reference:
    return Reference(
        type=row["reference_type"],
        key=row["bibtex_key"],
        author=row["author"],
        title=row["title"],
        year=row["year"],
        description=row["description"],
        publisher=row["publisher"],
        journal=row["journal"],
        volume=row["volume"],
        pages=row["pages"],
    )

def get_references():
    result = db.session.execute(text(SELECT)).mappings().all()
    return [_row_to_reference(row) for row in result]

def add_reference(reference: Reference):
    sql = text("""
        INSERT INTO latex_references (bibtex_key, reference_type, title, author, year, description)
        VALUES (:bibtex_key, :reference_type, :title, :author, :year, :description)
    """)
    try:
        result = db.session.execute(
            sql,
            {
                "bibtex_key": reference.key,
                "reference_type": reference.type,
                "title": reference.title,
                "author": reference.author,
                "year": reference.year,
                "description": reference.description
            },
        )
        if reference.type == "book":
            db.session.execute(
                text("""
                    INSERT INTO books (reference_id, publisher)
                    VALUES (:reference_id, :publisher)
                """),
                {
                    "reference_id": result.lastrowid,
                    "publisher": reference.publisher,
                },
            )
        elif reference.type == "article":
            db.session.execute(
                text("""
                    INSERT INTO articles (reference_id, journal, volume, pages)
                    VALUES (:reference_id, :journal, :volume, :pages)
                """),
                {
                    "reference_id": result.lastrowid,
                    "journal": reference.journal,
                    "volume": reference.volume,
                    "pages": reference.pages,
                },
            )

        db.session.commit()
    except IntegrityError as e:
        db.session.rollback()
        raise ValueError(f"Reference with Bibtex key {reference.key} already exists.") from e

def add_description(bibtex_key: str, description: str):
    sql = text("""
        UPDATE latex_references 
        SET description = :description 
        WHERE bibtex_key = :bibtex_key
    """)
    db.session.execute(sql, {"description": description, "bibtex_key": bibtex_key})
    db.session.commit()

def delete_reference(bibtex_key: str):
    sql = text("DELETE FROM latex_references WHERE bibtex_key = :bibtex_key")
    db.session.execute(sql, {"bibtex_key": bibtex_key})
    db.session.commit()

def multi_delete_references(bibtex_keys: list):
    for key in bibtex_keys:
        sql = text("DELETE FROM latex_references WHERE bibtex_key = :bibtex_key")
        db.session.execute(sql, {"bibtex_key": key})
    db.session.commit()

def delete_all_references():
    sql = text("DELETE FROM latex_references")
    db.session.execute(sql)
    db.session.commit()

def format_like_pattern(search: str) -> str:
    cleaned = " ".join(search.strip().split())
    return f"%{cleaned.replace(' ', '%')}%"

def search_references(search : str):
    sql = text(f"""
        {SELECT}
        WHERE lr.reference_type LIKE :search
        OR lr.bibtex_key LIKE :search
        OR lr.author LIKE :search
        OR lr.title LIKE :search
        OR b.publisher LIKE :search
        OR a.journal LIKE :search
        OR a.volume LIKE :search
        OR a.pages LIKE :search
        OR CAST(lr.year AS TEXT) LIKE :search
    """)

    formated_search = format_like_pattern(search)
    result = db.session.execute(sql, {"search": formated_search}).mappings().all()

    return [_row_to_reference(row) for row in result]

def get_reference(ref_key: str):
    sql = text(f"{SELECT} WHERE lr.bibtex_key = :ref_key")
    row = db.session.execute(sql, {"ref_key": ref_key}).mappings().fetchone()
    if row is None:
        return None
    return _row_to_reference(row)

def multi_get_references(bibtex_keys: list):
    references = []
    for key in bibtex_keys:
        sql = text(f"{SELECT} WHERE lr.bibtex_key = :ref_key")
        row = db.session.execute(sql, {"ref_key": key}).mappings().fetchone()
        if row is not None:
            references.append(_row_to_reference(row))
    return references

def update_reference(reference: Reference, old_key):
    sql = text("""
        UPDATE latex_references
        SET bibtex_key = :bibtex_key,
            reference_type = :reference_type,
            title = :title,
            author = :author,
            year = :year,
            description = :description
        WHERE bibtex_key = :old_key
    """)
    try:
        db.session.execute(
            sql,
            {
                "bibtex_key": reference.key,
                "reference_type": reference.type,
                "title": reference.title,
                "author": reference.author,
                "year": reference.year,
                "description": reference.description,
                "old_key": old_key,
            },
        )

        if reference.type == "book":
            db.session.execute(
                text("""
                    UPDATE books
                    SET publisher = :publisher
                    WHERE reference_id = (
                        SELECT id FROM latex_references
                        WHERE bibtex_key = :bibtex_key
                    )
                """),
                {
                    "bibtex_key": reference.key,
                    "publisher": reference.publisher,
                },
            )
        elif reference.type == "article":
            db.session.execute(
                text("""
                    UPDATE articles
                    SET journal = :journal,
                        volume = :volume,
                        pages = :pages
                    WHERE reference_id = (
                        SELECT id FROM latex_references
                        WHERE bibtex_key = :bibtex_key
                    )
                """),
                {
                    "bibtex_key": reference.key,
                    "journal": reference.journal,
                    "volume": reference.volume,
                    "pages": reference.pages,
                },
            )


        db.session.commit()
    except IntegrityError as e:
        db.session.rollback()
        raise ValueError(f"Reference with Bibtex key {reference.key} already exists.") from e
