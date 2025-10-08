from sqlalchemy import Column, Integer, String, DateTime, Float, ForeignKey, JSON
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from .database import Base

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True)
    password_hash = Column(String)
    role = Column(String)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

class Provider(Base):
    __tablename__ = "providers"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, index=True) # e.g., aws, azure, gcp

class Account(Base):
    __tablename__ = "accounts"
    id = Column(Integer, primary_key=True, index=True)
    provider_id = Column(Integer, ForeignKey("providers.id"))
    external_id = Column(String, index=True) # AWS Account ID, Azure Subscription ID, GCP Project ID
    name = Column(String)
    provider = relationship("Provider")

class Service(Base):
    __tablename__ = "services"
    id = Column(Integer, primary_key=True, index=True)
    provider_id = Column(Integer, ForeignKey("providers.id"))
    name = Column(String, index=True)
    provider = relationship("Provider")

class Resource(Base):
    __tablename__ = "resources"
    id = Column(Integer, primary_key=True, index=True)
    account_id = Column(Integer, ForeignKey("accounts.id"))
    service_id = Column(Integer, ForeignKey("services.id"))
    resource_id = Column(String, index=True) # Unique ID for the resource within its service/account
    tags = Column(JSON) # JSONB for PostgreSQL, JSON for SQLite
    account = relationship("Account")
    service = relationship("Service")

class CostLine(Base):
    __tablename__ = "cost_lines"
    id = Column(Integer, primary_key=True, index=True)
    date = Column(DateTime)
    provider_id = Column(Integer, ForeignKey("providers.id"))
    account_id = Column(Integer, ForeignKey("accounts.id"))
    service_id = Column(Integer, ForeignKey("services.id"))
    resource_id = Column(Integer, ForeignKey("resources.id"), nullable=True) # Can be null if cost is not resource-specific
    usage_type = Column(String)
    quantity = Column(Float)
    unit = Column(String)
    cost = Column(Float)
    currency = Column(String)
    tags = Column(JSON)
    provider = relationship("Provider")
    account = relationship("Account")
    service = relationship("Service")
    resource = relationship("Resource")

class Budget(Base):
    __tablename__ = "budgets"
    id = Column(Integer, primary_key=True, index=True)
    period_start = Column(DateTime)
    period_end = Column(DateTime)
    amount = Column(Float)
    scope = Column(JSON) # e.g., {"provider": "aws", "tag_env": "prod"}

class Forecast(Base):
    __tablename__ = "forecasts"
    id = Column(Integer, primary_key=True, index=True)
    period_start = Column(DateTime)
    period_end = Column(DateTime)
    scope = Column(JSON)
    method = Column(String)
    amount = Column(Float)
    ci_low = Column(Float)
    ci_high = Column(Float)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

class Recommendation(Base):
    __tablename__ = "recommendations"
    id = Column(Integer, primary_key=True, index=True)
    kind = Column(String) # e.g., rightsizing, ri_sp_coverage, storage_tiering
    scope = Column(JSON) # e.g., {"resource_id": "i-12345", "account_id": 1}
    est_monthly_saving = Column(Float)
    rationale = Column(String)
    status = Column(String) # e.g., new, acknowledged, implemented
