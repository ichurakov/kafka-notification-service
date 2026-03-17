import unittest

from app.exception.error import NotFoundError
from app.util.entity_helper import ensure_exists


class TestEntityHelper(unittest.TestCase):

    def test_ensure_exists_returns_entity(self):
        entity = {"id": 1, "name": "Test Entity"}
        result = ensure_exists(entity)
        self.assertEqual(entity, result)

    def test_ensure_exists_raises_error_with_default_message(self):
        with self.assertRaises(NotFoundError) as context:
            ensure_exists(None)
        self.assertEqual(str(context.exception), "Entity not found")

    def test_ensure_exists_raises_error_with_custom_message(self):
        custom_message = "Custom error: Entity does not exist"
        with self.assertRaises(NotFoundError) as context:
            ensure_exists(None, custom_message)
        self.assertEqual(str(context.exception), custom_message)