from pydantic import BaseModel, Field

class Asset(BaseModel):
    asset_id: str
    name: str
    type: str
    criticality: str = Field(pattern="^(High|Medium|Low)$")
    os: str

class UserProfile(BaseModel):
    user_id: str
    name: str
    role: str
    mfa_enabled: bool
    password_age_days: int
    failed_phishing_test: bool

class Vulnerability(BaseModel):
    cve_id: str
    cvss_score: float
    description: str

class SecurityControls(BaseModel):
    antivirus_coverage_percent: float = Field(ge=0.0, le=100.0)
    data_backup_enabled: bool
    incident_response_plan_exists: bool
    remote_work_policy_exists: bool
