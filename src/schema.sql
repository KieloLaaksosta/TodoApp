CREATE TABLE latex_references (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  bibtex_key TEXT UNIQUE NOT NULL,
  reference_type TEXT NOT NULL,
  title TEXT NOT NULL,
  author TEXT,
  year INTEGER,
  description TEXT
);

CREATE TABLE books  (
  reference_id INTEGER PRIMARY KEY,
  publisher TEXT,

  FOREIGN KEY (reference_id)
        REFERENCES latex_references(id)
        ON DELETE CASCADE
);

CREATE TABLE articles (
    reference_id INTEGER PRIMARY KEY,
    journal TEXT,
    volume TEXT,
    pages TEXT,

    FOREIGN KEY (reference_id)
        REFERENCES latex_references(id)
        ON DELETE CASCADE
);
