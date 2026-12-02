import unittest
from unittest.mock import Mock
from repositories.doi_repository import generate_request_url, get_metadata

class TestDOIrepository(unittest.TestCase):
    def setUp(self):
        self.article_doi= "10.1207/s15430421tip4102_2"
        self.article_url="https://api.crossref.org/works/10.1207/s15430421tip4102_2"

        # DOI= 10.1207/s15430421tip4102_2
        self.article_json= Mock(
            {"type":"article",
            "title": "Becoming a Self-Regulated Learner",
            "author": "Zimmerman, Barry J.",
            "year": 2002,
            "journal": "Theory Into Practice",
            "volume": "41",
            "pages": "64-70"}
        )

        # DOI= 10.1007/978-3-030-59706-1
        self.book_doi="10.1007/978-3-030-59706-1"
        self.book_url="https://api.crossref.org/works/10.1007/978-3-030-59706-1"
        self.book_json= Mock({
            "type": "book",
            "title": "Linking Sensitive Data",
            "author": "Christen, Peter and Ranbaduge, Thilina and Schnell, Rainer",
            "year": 2020,
            "publisher": "Springer International Publishing"
        })

    def test_generate_request_url(self):
        result=generate_request_url(self.article_doi)
        self.assertEqual(result,  "https://api.crossref.org/works/10.1207/s15430421tip4102_2")

    def test_get_article_metadata(self):
        result= get_metadata(self.article_url)

        metadata= {
            "type":"article",
            "title": "Becoming a Self-Regulated Learner",
            "author": "Zimmerman, Barry J.",
            "year": 2002,
            "journal": "Theory Into Practice",
            "volume": "41",
            "pages": "64-70"
            }

        self.assertEqual(result, metadata)

    def test_get_book_metadata(self):
        result= get_metadata(self.book_url)

        metadata={
            "type": "book",
            "title": "Linking Sensitive Data",
            "author": "Christen, Peter and Ranbaduge, Thilina and Schnell, Rainer",
            "year": 2020,
            "publisher": "Springer International Publishing"
        }

        self.assertEqual(result, metadata)

        

