import unittest
from unittest.mock import AsyncMock, MagicMock

from app.schema.pagination import PaginationInput, Page
from app.util.pagination_util import paginate
from sqlalchemy.future import select


class TestPaginationUtil(unittest.IsolatedAsyncioTestCase):

    def setUp(self):
        self.mock_session = AsyncMock()
        self.mock_query = select(1)
        self.mock_dto_class = MagicMock()

    async def test_paginate_returns_correct_page(self):
        mock_items_raw = [{"id": x, "name": f"item{x}"} for x in range(10)]
        self.mock_dto_class.model_validate.side_effect = lambda x: x
        self.mock_session.scalar.return_value = 25
        result_mock = MagicMock()
        result_mock.scalars.return_value.all.return_value = mock_items_raw
        self.mock_session.execute.return_value = result_mock

        pagination_input = PaginationInput(page=1, page_size=10)

        result = await paginate(
            self.mock_query,
            self.mock_session,
            self.mock_dto_class,
            pagination_input,
        )

        self.assertIsInstance(result, Page)
        self.assertEqual(result.total_items, 25)
        self.assertEqual(result.total_pages, 3)
        self.assertEqual(result.current_page, 1)
        self.assertEqual(result.current_page_size, 10)
        self.assertEqual(result.start_index, 1)
        self.assertEqual(result.end_index, 10)
        self.assertEqual(result.items, mock_items_raw)

    async def test_paginate_handles_empty_result_set(self):
        mock_items_raw = []
        self.mock_dto_class.model_validate.side_effect = lambda x: x
        self.mock_session.scalar.return_value = 0
        result_mock = MagicMock()
        result_mock.scalars.return_value.all.return_value = mock_items_raw
        self.mock_session.execute.return_value = result_mock

        pagination_input = PaginationInput(page=1, page_size=10)

        result = await paginate(
            self.mock_query,
            self.mock_session,
            self.mock_dto_class,
            pagination_input,
        )

        self.assertIsInstance(result, Page)
        self.assertEqual(result.total_items, 0)
        self.assertEqual(result.total_pages, 0)
        self.assertEqual(result.current_page, 1)
        self.assertEqual(result.current_page_size, 0)
        self.assertEqual(result.start_index, 0)
        self.assertEqual(result.end_index, 0)
        self.assertEqual(result.items, [])
