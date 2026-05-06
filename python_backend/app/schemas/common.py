from datetime import datetime, timezone
from typing import Generic, TypeVar

from pydantic import BaseModel, ConfigDict
from pydantic.alias_generators import to_camel

T = TypeVar("T")


class CamelModel(BaseModel):
    model_config = ConfigDict(
        alias_generator=to_camel,
        populate_by_name=True,
        from_attributes=True,
    )


class ApiResponse(CamelModel, Generic[T]):
    status: str
    data: T | None
    message: str | None = None
    timestamp: str

    @classmethod
    def ok(cls, data: T) -> "ApiResponse[T]":
        return cls(
            status="success",
            data=data,
            message=None,
            timestamp=datetime.now(timezone.utc).isoformat(),
        )

    @classmethod
    def error(cls, message: str) -> "ApiResponse[None]":
        return cls(
            status="error",
            data=None,
            message=message,
            timestamp=datetime.now(timezone.utc).isoformat(),
        )


class PagedResponse(CamelModel, Generic[T]):
    content: list[T]
    page: int
    size: int
    total_elements: int
    total_pages: int
