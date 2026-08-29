from datetime import datetime
from typing import Literal
from pydantic import BaseModel, ConfigDict


class Source(BaseModel):
    name: str
    url: str


class BaseRecord(BaseModel):
    model_config = ConfigDict(extra="forbid")
    schemaVersion: str = "1.0"
    source: Source
    collectedAt: datetime


class StartupRecord(BaseRecord):
    recordType: Literal["STARTUP"] = "STARTUP"
    entityName: str
    employeeCount: int | None = None


class ProductRecord(BaseRecord):
    recordType: Literal["PRODUCT"] = "PRODUCT"
    startupName: str
    pricingModel: Literal["FREE", "FREEMIUM", "PAID", "ENTERPRISE"] | None = None


class ResearchPaperRecord(BaseModel):
    model_config = ConfigDict(extra="forbid")
    schemaVersion: str = "1.0"
    recordType: Literal["RESEARCH_PAPER"] = "RESEARCH_PAPER"
    title: str
    authors: list[str]
    paper_url: str
    github_url: str | None = None
    github_stars: int | None = None
    published_date: datetime
    collectedAt: datetime


class JobRecord(BaseModel):
    model_config = ConfigDict(extra="forbid")
    schemaVersion: str = "1.0"
    recordType: Literal["JOB"] = "JOB"
    company: str
    date: datetime
    is_remote: bool
    role_family: str
    source: Source
    collectedAt: datetime


class SignalRecord(BaseModel):
    model_config = ConfigDict(extra="allow")
    schemaVersion: str = "1.0"
    recordType: Literal["NEWS"] = "NEWS"
    title: str
    url: str
    published_date: datetime
    source: Source
    content: str
    collectedAt: datetime
