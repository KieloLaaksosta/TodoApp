import unittest
from unittest.mock import Mock
from repositories.doi_repository import generate_request_url, get_metadata, extract_doi

class TestDOIrepository(unittest.TestCase):
    def setUp(self):
        self.article_doi= "10.1207/s15430421tip4102_2"
        self.book_doi="10.1007/978-3-030-59706-1"

    def test_extract_doi_from_acm(self):
        url="https://dl.acm.org/doi/10.1145/2380552.2380613"
        result=extract_doi(url)
        self.assertEqual(result,'10.1145/2380552.2380613')

    def test_extract_doi_from_doi_org(self):
        url='https://doi.org/10.5334/dsj-2017-040'
        result=extract_doi(url)
        self.assertEqual(result,'10.5334/dsj-2017-040')

    def test_extract_doi_invalid_acm_url(self):
        url='https://dl.acm.org/doi/'

        with self.assertRaises(ValueError) as error:
            extract_doi(url)

        self.assertEqual(str(error.exception),'Invalid ACM URL')

    def test_extract_doi_invalid_doi_url(self):
        url='https://doi.org/'

        with self.assertRaises(ValueError) as error:
            extract_doi(url)

        self.assertEqual(str(error.exception), 'Invalid DOI URL')

    def test_extract_doi_undefined_url(self):
        url='https://www.sciencedirect.com/science/article/abs/pii/S0965997815000113'

        with self.assertRaises(ValueError) as error:
            extract_doi(url)

        self.assertEqual(str(error.exception), 'Undefined URL')
    
    def test_generate_request_url(self):
        result=generate_request_url(self.article_doi)
        self.assertEqual(result,  "https://api.crossref.org/works/10.1207/s15430421tip4102_2")
    
    def test_get_article_metadata(self):
        result= get_metadata(self.article_doi)

        metadata= {
            "type":"article",
            "title": "Becoming a Self-Regulated Learner: An Overview",
            "author": "Zimmerman, Barry J.",
            "year": 2002,
            "journal": "Theory Into Practice",
            "volume": "41",
            "pages": "64-70"
            }

        self.assertEqual(result, metadata)

    def test_get_book_metadata(self):
        result= get_metadata(self.book_doi)

        metadata={
            "type": "book",
            "title": "Linking Sensitive Data",
            "author": "Christen, Peter and Ranbaduge, Thilina and Schnell, Rainer",
            "year": 2020,
            "publisher": "Springer International Publishing"
        }

        self.assertEqual(result, metadata)

    def test_get_metadata_no_result(self):
        doi='10.5555/217826'

        with self.assertRaises(ValueError) as error:
            get_metadata(doi)

        self.assertEqual(str(error.exception), 'No result')

    def test_get_metadata_invalid_doi(self):
        doi='11.234'

        with self.assertRaises(ValueError) as error:
            get_metadata(doi)

        self.assertEqual(str(error.exception), 'Invalid DOI')

