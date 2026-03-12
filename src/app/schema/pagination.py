from typing import Generic, TypeVar, Annotated

from fastapi import Depends
from pydantic import BaseModel, Field

T = TypeVar("T")

MAX_RESULTS_PER_PAGE = 50


class PaginationInput(BaseModel):
    page: int = Field(default=1, ge=1, description="Requested page number")
    page_size: int = Field(
        default=10,
        ge=1,
        le=MAX_RESULTS_PER_PAGE,
        description="Requested number of items per page",
    )


class Page(BaseModel, Generic[T]):
    items: list[T] = Field(description="List of items on this Page")
    total_items: int = Field(ge=0, description="Number of total items")
    start_index: int = Field(ge=0, description="Starting item index")
    end_index: int = Field(ge=0, description="Ending item index")
    total_pages: int = Field(ge=0, description="Total number of pages")
    current_page: int = Field(ge=0, description="Page number")
    current_page_size: int = Field(ge=0, description="Number of items per page")


PaginationDependency = Annotated[PaginationInput, Depends()]
