"""Data contracts. Anything an extractor returns must pass these before it is saved."""
from datetime import date, time
from enum import Enum

from pydantic import BaseModel, ConfigDict, Field


class Category(str, Enum):
    ACADEMICS = "academics"
    INTERNSHIPS = "internships"
    SCHOLARSHIPS = "scholarships"
    EXAMINATIONS = "examinations"
    CLUBS = "clubs"
    EVENTS = "events"


class VerificationStatus(str, Enum):
    UNVERIFIED = "unverified"          # extracted, not yet checked by the student
    CONFIRMED = "confirmed"
    CORRECTED = "corrected"


class Deadline(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    title: str = Field(min_length=1, max_length=200)
    due_date: date
    due_time: time | None = None       # None means the notice gave no time
    source_sentence: str = Field(min_length=1)  # no evidence, no deadline
    page: int | None = Field(default=None, ge=1)
    confidence: float | None = Field(default=None, ge=0, le=1)
    status: VerificationStatus = VerificationStatus.UNVERIFIED
    id: str = ""
    year_inferred: bool = False        # the notice did not state the year
    done: bool = False
    extracted_date: date | None = None  # kept when the student corrects the date


class Notice(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    title: str = Field(min_length=1, max_length=200)
    category: Category
    summary: str = ""
    eligibility: list[str] = Field(default_factory=list)
    required_documents: list[str] = Field(default_factory=list)
    actions: list[str] = Field(default_factory=list)
    department: str | None = None
    deadlines: list[Deadline] = Field(default_factory=list)
