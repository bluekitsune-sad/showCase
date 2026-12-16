"""Request and response models for targets, verification and scans."""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field, field_validator

from app.services.verification import normalize_domain

VerificationMethod = Literal["dns_txt", "http_file"]
VerificationState = Literal["pending", "verified", "failed"]


class TargetCreate(BaseModel):
    domain: str = Field(min_length=1, max_length=300)
    method: VerificationMethod = "dns_txt"

    @field_validator("domain")
    @classmethod
    def _normalise_domain(cls, value: str) -> str:
        return normalize_domain(value)


class Challenge(BaseModel):
    method: VerificationMethod
    record_name: str | None
    record_type: str | None
    record_value: str | None
    file_url: str | None
    file_content: str | None
    instructions: str


class Target(BaseModel):
    id: str
    domain: str
    method: VerificationMethod
    state: VerificationState
    token: str
    created_at: str
    updated_at: str
    verified_at: str | None
    last_checked_at: str | None
    verification_attempts: int
    verification_error: str | None
    challenge: Challenge
    scan_blocked: bool


class VerificationResult(BaseModel):
    target: Target
    verified: bool
    message: str


class Scan(BaseModel):
    id: str
    target_id: str
    status: str
    score: int | None
    grade: str | None
    risk_band: str | None
    started_at: str
    finished_at: str | None
    error: str | None


class Check(BaseModel):
    id: str
    scan_id: str
    category: str
    name: str
    status: str
    summary: str
    detail: str
    created_at: str


class Finding(BaseModel):
    id: str
    scan_id: str
    check_id: str | None
    title: str
    severity: str
    category: str
    evidence: str
    remediation: str
    created_at: str
    explanation: str | None = None


class RemediationStep(BaseModel):
    priority: int
    title: str
    severity: str
    category: str
    remediation: str


class ScanDetail(Scan):
    domain: str
    checks: list[Check]
    findings: list[Finding]
    remediation_plan: list[RemediationStep] = Field(default_factory=list)


class ScanHistoryEntry(BaseModel):
    id: str
    status: str
    score: int | None
    grade: str | None
    risk_band: str | None
    started_at: str
    finished_at: str | None
    previous_scan_id: str | None
    new_findings_count: int
    resolved_findings_count: int
    score_change: int | None


class ScanDiff(BaseModel):
    scan_id: str
    previous_scan_id: str | None
    current_score: int | None
    previous_score: int | None
    score_change: int | None
    new_findings: list[Finding]
    resolved_findings: list[Finding]
    persisting_count: int


class DependencyFinding(BaseModel):
    package: str
    ecosystem: str
    installed_version: str
    declared: str
    advisory_id: str
    severity: str
    title: str
    detail: str
    fixed_version: str
    remediation: str


class DependencyReport(BaseModel):
    id: str
    scan_id: str | None
    filename: str
    ecosystem: str
    created_at: str
    package_count: int
    skipped: list[str]
    findings: list[DependencyFinding]
