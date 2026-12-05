import unittest
from unittest.mock import Mock, patch
from sqlalchemy.exc import IntegrityError
from entities.field import BOOK, ARTICLE
from repositories.reference_repository import (
    add_description,
    add_reference,
    update_reference,
)

class TestAddReferenceBook(unittest.TestCase):
    def setUp(self):
        self.fake_reference = Mock(
            key="jdsfjijff3842",
            type=BOOK,
            title="The Heidelberg of Bringing",
            author="Bill Wat",
            year=1405,
            description="A book description",
            publisher="Otava",
        )

    @patch("repositories.reference_repository.db.session")
    def test_add_reference_success(self, fake_session):
        result = add_reference(self.fake_reference)

        self.assertEqual(fake_session.execute.call_count, 2)
        reference_params = fake_session.execute.call_args_list[0].args[1]
        self.assertEqual(reference_params["description"], "A book description")
        fake_session.commit.assert_called_once()
        fake_session.rollback.assert_not_called()
        self.assertIsNone(result)

    @patch("repositories.reference_repository.db.session")
    def test_add_reference_with_integrity_error(self, fake_session):
        fake_session.execute.side_effect = IntegrityError(None, None, None)

        with self.assertRaises(ValueError):
            add_reference(self.fake_reference)

        fake_session.rollback.assert_called_once()
        fake_session.commit.assert_not_called()


class TestAddReferenceArticle(unittest.TestCase):
    def setUp(self):
        self.fake_reference = Mock(
            key="jdsfjijff3842",
            type=ARTICLE,
            title="Testing Software",
            author="Ada Lovelace",
            year=2024,
            description="An article description",
            journal="Journal of Testing",
            volume="12",
            pages="20-30",
        )

    @patch("repositories.reference_repository.db.session")
    def test_add_reference_success(self, fake_session):
        result = add_reference(self.fake_reference)

        self.assertEqual(fake_session.execute.call_count, 2)
        reference_params = fake_session.execute.call_args_list[0].args[1]
        self.assertEqual(reference_params["description"], "An article description")
        fake_session.commit.assert_called_once()
        fake_session.rollback.assert_not_called()
        self.assertIsNone(result)

    @patch("repositories.reference_repository.db.session")
    def test_add_reference_with_integrity_error(self, fake_session):
        fake_session.execute.side_effect = IntegrityError(None, None, None)

        with self.assertRaises(ValueError):
            add_reference(self.fake_reference)

        fake_session.rollback.assert_called_once()
        fake_session.commit.assert_not_called()

class TestUpdateReference(unittest.TestCase):
    def setUp(self):
        self.fake_reference = Mock(
            key="jdsfjijff3842",
            type=BOOK,
            title="The Heidelberg of Bringing",
            author="Bill Wat",
            year=1405,
            description="An updated description",
            publisher="Otava",
        )

    @patch("repositories.reference_repository.db.session")
    def test_update_reference_success(self, fake_session):
        update_reference(self.fake_reference, "oldkey")

        reference_params = fake_session.execute.call_args_list[0].args[1]
        self.assertEqual(reference_params["old_key"], "oldkey")
        self.assertEqual(reference_params["description"], "An updated description")

        fake_session.execute.assert_called()
        self.assertEqual(fake_session.execute.call_count, 2)
        fake_session.commit.assert_called_once()
        fake_session.rollback.assert_not_called()

    @patch("repositories.reference_repository.db.session")
    def test_update_reference_with_integrity_error(self, fake_session):
        fake_session.execute.side_effect= IntegrityError(None, None, None)

        with self.assertRaises(ValueError):
            update_reference(self.fake_reference, "oldkey")

        fake_session.rollback.assert_called_once()
        fake_session.commit.assert_not_called()

class TestUpdateReferenceArticle(unittest.TestCase):
    def setUp(self):
        self.fake_reference = Mock(
            key="jdsfjijff3842",
            type=ARTICLE,
            title="Testing Software",
            author="Ada Lovelace",
            year=2024,
            description="An updated article description",
            journal="Journal of Testing",
            volume="12",
            pages="20-30",
        )

    @patch("repositories.reference_repository.db.session")
    def test_update_article_success(self, fake_session):
        update_reference(self.fake_reference, "oldkey")

        self.assertEqual(fake_session.execute.call_count, 2)
        reference_params = fake_session.execute.call_args_list[0].args[1]
        self.assertEqual(
            reference_params["description"], "An updated article description"
        )
        article_params = fake_session.execute.call_args_list[1].args[1]
        self.assertEqual(article_params["journal"], "Journal of Testing")
        self.assertEqual(article_params["volume"], "12")
        self.assertEqual(article_params["pages"], "20-30")
        fake_session.commit.assert_called_once()
        fake_session.rollback.assert_not_called()

    @patch("repositories.reference_repository.db.session")
    def test_update_reference_article_with_integrity_error(self, fake_session):
        fake_session.execute.side_effect= IntegrityError(None, None, None)

        with self.assertRaises(ValueError):
            update_reference(self.fake_reference, "oldkey")

        fake_session.rollback.assert_called_once()
        fake_session.commit.assert_not_called()


class TestAddDescription(unittest.TestCase):
    @patch("repositories.reference_repository.db.session")
    def test_add_description_success(self, fake_session):
        add_description("testkey", "A test description")

        params = fake_session.execute.call_args.args[1]
        self.assertEqual(params["bibtex_key"], "testkey")
        self.assertEqual(params["description"], "A test description")
        fake_session.commit.assert_called_once()
