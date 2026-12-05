import unittest
from entities.reference import Reference
from entities.field import BOOK, ARTICLE
from repositories.bibtex_repository import generate_bibtex, bibtex_proof


class Test_bibtex(unittest.TestCase):
    def setUp(self):
        self.book_ref = Reference(
            BOOK,
            "ilkimys",
            """Itse "pahis" Ilkimys""",
            "näin olet pahis",
            1950,
            publisher="Paha Publishing",
        )

    def test_bibtex_proof(self):
        text = bibtex_proof(self.book_ref.author)
        correct = """Itse {"}pahis{"} Ilkimys"""
        self.assertEqual(text, correct)

    def test_generate_bibtex_book(self):
        generated = generate_bibtex([self.book_ref])
        correct = (
            '@book{ilkimys,\n'
            '    author = "Itse {"}pahis{"} Ilkimys",\n'
            '    title = "näin olet pahis",\n'
            '    year = "1950",\n'
            '    publisher = "Paha Publishing"\n'
            '}\n\n'
        )
        self.assertEqual(generated, correct)

    def test_generate_bibtex_empty(self):
        self.assertEqual(generate_bibtex([]), "")