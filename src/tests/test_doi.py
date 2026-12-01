import unittest
from repositories.doi_repository import generate_request_url, get_metadata

class TestDOIrepository(unittest.TestCase):
    def setUp(self):
        pass

    def test_generate_request_url(self):
        doi= "10.1145/2380552.2380613"
        result=generate_request_url(doi)
        self.assertEqual(result,  "https://api.crossref.org/works/10.1145/2380552.2380613")

    def test_get_metadata(self):
        request_url="https://api.crossref.org/10.1145/works/2380552.2380613"

