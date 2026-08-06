from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, Field, field_validator


class NameCreate(BaseModel):
    name: str = Field(min_length=1, max_length=120)

    @field_validator("name")
    @classmethod
    def clean_name(cls, value: str) -> str:
        cleaned = " ".join(value.strip().split())
        if not cleaned:
            raise ValueError("Name is required.")
        return cleaned


class UserCreate(NameCreate):
    pass


class CategoryCreate(NameCreate):
    pass


class PaymentMethodCreate(NameCreate):
    pass


class GroupCreate(NameCreate):
    type: str | None = Field(default=None, max_length=80)

    @field_validator("type")
    @classmethod
    def clean_type(cls, value: str | None) -> str | None:
        if value is None:
            return None
        cleaned = " ".join(value.strip().split())
        return cleaned or None


class ExpenseCreate(BaseModel):
    date: date
    amount: Decimal = Field(gt=0, max_digits=10, decimal_places=2)
    paid_by: int = Field(gt=0)
    category_id: int = Field(gt=0)
    subcategory_id: int | None = Field(default=None, gt=0)
    group_id: int | None = Field(default=None, gt=0)
    payment_method_id: int = Field(gt=0)
    description: str | None = Field(default=None, max_length=500)
    expense_type: Literal["expense", "income"]

    @field_validator("description")
    @classmethod
    def clean_description(cls, value: str | None) -> str | None:
        if value is None:
            return None
        cleaned = value.strip()
        return cleaned or None
