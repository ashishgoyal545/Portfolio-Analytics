from pydantic import BaseModel
from datetime import datetime
from typing import Optional, List, Dict, Any

class UserBase(BaseModel):
    email: str

class UserCreate(UserBase):
    password: str
    role: str

class User(UserBase):
    id: int
    role: str
    created_at: datetime

    class Config:
        from_attributes = True

class ProviderBase(BaseModel):
    name: str

class ProviderCreate(ProviderBase):
    pass

class Provider(ProviderBase):
    id: int

    class Config:
        from_attributes = True

class AccountBase(BaseModel):
    provider_id: int
    external_id: str
    name: str

class AccountCreate(AccountBase):
    pass

class Account(AccountBase):
    id: int
    provider: Provider

    class Config:
        from_attributes = True

class ServiceBase(BaseModel):
    provider_id: int
    name: str

class ServiceCreate(ServiceBase):
    pass

class Service(ServiceBase):
    id: int
    provider: Provider

    class Config:
        from_attributes = True

class ResourceBase(BaseModel):
    account_id: int
    service_id: int
    resource_id: str
    tags: Dict[str, Any] = {}

class ResourceCreate(ResourceBase):
    pass

class Resource(ResourceBase):
    id: int
    account: Account
    service: Service

    class Config:
        from_attributes = True

class CostLineBase(BaseModel):
    date: datetime
    provider_id: int
    account_id: int
    service_id: int
    resource_id: Optional[int] = None
    usage_type: str
    quantity: float
    unit: str
    cost: float
    currency: str
    tags: Dict[str, Any] = {}

class CostLineCreate(CostLineBase):
    pass

class CostLine(CostLineBase):
    id: int
    provider: Provider
    account: Account
    service: Service
    resource: Optional[Resource] = None

    class Config:
        from_attributes = True

class BudgetBase(BaseModel):
    period_start: datetime
    period_end: datetime
    amount: float
    scope: Dict[str, Any] = {}

class BudgetCreate(BudgetBase):
    pass

class Budget(BudgetBase):
    id: int

    class Config:
        from_attributes = True

class ForecastBase(BaseModel):
    period_start: datetime
    period_end: datetime
    scope: Dict[str, Any] = {}
    method: str
    amount: float
    ci_low: float
    ci_high: float

class ForecastCreate(ForecastBase):
    pass

class Forecast(ForecastBase):
    id: int
    created_at: datetime

    class Config:
        from_attributes = True

class RecommendationBase(BaseModel):
    kind: str
    scope: Dict[str, Any] = {}
    est_monthly_saving: float
    rationale: str
    status: str

class RecommendationCreate(RecommendationBase):
    pass

class Recommendation(RecommendationBase):
    id: int

    class Config:
        from_attributes = True

class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    email: Optional[str] = None
