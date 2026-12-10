from __future__ import annotations
from enum import Enum
from pydantic import BaseModel, Field

class Verdict(str, Enum): PASS='PASS'; FAIL='FAIL'; UNKNOWN='UNKNOWN'
class Severity(str, Enum): HIGH='HIGH'; MEDIUM='MEDIUM'; LOW='LOW'
class Candidate(BaseModel):
    id: str; name: str; degree: str; graduation_year: int; skills: list[str]
    roles: list[str]; location: str; remote_required: bool = False; min_compensation: int = 0
    availability: str = 'full-time'; work_authorization: list[str] = []; dealbreakers: list[str] = []
    projects: list[str] = []
class Job(BaseModel):
    id: str; company: str; title: str; required_skills: list[str]; preferred_skills: list[str] = []
    accepted_degrees: list[str] | None = None; graduation_years: list[int] | None = None
    min_experience: int = 0; arrangement: str = 'remote'; countries: list[str] | None = None
    compensation: int | None = None; employment_type: str = 'full-time'; hours: str = 'full-time'
    responsibilities: list[str] = []
class Label(BaseModel):
    candidate_id: str; job_id: str; eligibility: Verdict; relevance: int = Field(ge=0, le=3)
    note: str = ''
class Recommendation(BaseModel):
    candidate_id: str; job_id: str; match_score: float; rank: int = 0; matched_skills: list[str] = []
    missing_skills: list[str] = []; explanation: str; evidence: list[str] = []; strategy_version: str
    model_version: str = 'offline-v1'; prompt_version: str = 'fixture-v1'; latency_ms: float = 0; token_usage: int | None = None
class Finding(BaseModel):
    category: str; verdict: Verdict; severity: Severity; explanation: str; violated_constraints: list[str] = []; evidence: list[str] = []
class RunRequest(BaseModel):
    strategy: str = Field(pattern='^(baseline|constraint-aware)$'); candidate_id: str | None = None; top_k: int = Field(default=5, ge=1, le=30)
    model_version: str = 'offline-v1'; prompt_version: str = 'fixture-v1'
class RunSummary(BaseModel):
    id: str; strategy: str; created_at: str; status: str; metrics: dict; regression_verdict: str | None = None
