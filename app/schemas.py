from datetime import date
from enum import Enum
from typing import Optional, Dict, List
from pydantic import BaseModel, Field, validator


class Role(str, Enum):
    admin = "admin"
    analyst = "analyst"
    viewer = "viewer"


class UserBase(BaseModel):
    name: str = Field(..., min_length=2, max_length=50)
    role: Role = Role.viewer
    is_active: bool = True


class UserCreate(UserBase):
    pass


class UserUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=2, max_length=50)
    role: Optional[Role] = None
    is_active: Optional[bool] = None


class UserOut(UserBase):
    id: int

    class Config:
        orm_mode = True


class FinancialRecordBase(BaseModel):
    amount: float
    type: str
    category: str = Field(..., min_length=1, max_length=50)
    date: date
    note: Optional[str] = None

    @validator("amount")
    def amount_must_be_number(cls, v):
        if v is None:
            raise ValueError("amount is required")
        if not isinstance(v, (int, float)):
            raise ValueError("amount must be a number")
        return v

    @validator("type")
    def type_must_be_valid(cls, v):
        if v not in ("income", "expense"):
            raise ValueError("type must be 'income' or 'expense'")
        return v


class RecordCreate(FinancialRecordBase):
    pass


class RecordUpdate(BaseModel):
    amount: Optional[float] = None
    type: Optional[str] = None
    category: Optional[str] = None
    date: Optional[date] = None
    note: Optional[str] = None

    @validator("type")
    def type_must_be_valid(cls, v):
        if v is not None and v not in ("income", "expense"):
            raise ValueError("type must be 'income' or 'expense'")
        return v


class RecordOut(FinancialRecordBase):
    id: int
    owner_id: Optional[int] = None

    class Config:
        orm_mode = True


class DashboardSummary(BaseModel):
    total_income: float
    total_expenses: float
    net_balance: float
    category_totals: Dict[str, float]
    recent_transactions: List[RecordOut]


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


class TokenData(BaseModel):
    username: str | None = None
    role: str | None = None
