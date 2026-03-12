from typing import TypeVar, Type, List, Any

from pydantic import BaseModel
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.sql import Select

from app.schema.pagination import Page, PaginationInput

T = TypeVar("T", bound=BaseModel)


async def paginate(
        query: Select[Any],
        session: AsyncSession,
        dto_class: Type[T],
        pagination_input: PaginationInput
) -> Page[T]:
    count_query = select(func.count()).select_from(query.subquery())
    total_items = await session.scalar(count_query) or 0

    total_pages = (total_items + pagination_input.page_size - 1) // pagination_input.page_size
    current_page = pagination_input.page

    offset = (current_page - 1) * pagination_input.page_size

    result = await session.execute(query.offset(offset).limit(pagination_input.page_size))
    items_raw = result.scalars().all()

    items: List[T] = [dto_class.model_validate(item) for item in items_raw]

    start_index = offset + 1 if total_items > 0 else 0
    end_index = min(offset + pagination_input.page_size, total_items)

    return Page(
        items=items,
        total_items=total_items,
        start_index=start_index,
        end_index=end_index,
        total_pages=total_pages,
        current_page=current_page,
        current_page_size=len(items)
    )
