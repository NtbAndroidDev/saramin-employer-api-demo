from datetime import datetime

from pydantic import BaseModel, Field


class EmployerRegisterRequest(BaseModel):
    email: str
    password: str = Field(min_length=6)
    full_name: str | None = None
    phone: str | None = None


class EmployerProfileRead(BaseModel):
    id: int
    user_id: int
    company_id: int | None
    full_name: str | None
    phone: str | None

    class Config:
        from_attributes = True


class EmployerProfileUpdate(BaseModel):
    full_name: str | None = None
    phone: str | None = None


class CompanyCreate(BaseModel):
    name: str = Field(min_length=2, max_length=255)
    description: str | None = None
    website: str | None = None
    industry: str | None = None
    company_size: str | None = None


class CompanyUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=2, max_length=255)
    description: str | None = None
    website: str | None = None
    industry: str | None = None
    company_size: str | None = None


class CompanyRead(BaseModel):
    id: int
    name: str
    description: str | None
    website: str | None
    industry: str | None
    company_size: str | None
    verification_status: str

    class Config:
        from_attributes = True


class VerificationRequest(BaseModel):
    legal_document_ref: str | None = None


class JobCreate(BaseModel):
    title: str = Field(min_length=3, max_length=255)
    description: str
    requirements: str
    benefits: str | None = None
    location: str
    salary_min: float | None = None
    salary_max: float | None = None
    experience_level: str | None = None
    working_type: str | None = None
    is_premium: bool = False
    is_hot: bool = False


class JobUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=3, max_length=255)
    description: str | None = None
    requirements: str | None = None
    benefits: str | None = None
    location: str | None = None
    salary_min: float | None = None
    salary_max: float | None = None
    experience_level: str | None = None
    working_type: str | None = None
    is_premium: bool | None = None
    is_hot: bool | None = None


class JobStatusUpdate(BaseModel):
    status: str


class JobRead(BaseModel):
    id: int
    company_id: int
    title: str
    description: str
    requirements: str
    benefits: str | None
    location: str
    salary_min: float | None
    salary_max: float | None
    experience_level: str | None
    working_type: str | None
    status: str
    is_premium: bool
    is_hot: bool
    created_at: datetime

    class Config:
        from_attributes = True


class CandidateApplicationCreate(BaseModel):
    candidate_name: str
    candidate_email: str
    cv_url: str | None = None
    skills: str | None = None
    experience_years: float | None = None


class ApplicationRead(BaseModel):
    id: int
    job_post_id: int
    candidate_name: str
    candidate_email: str
    cv_url: str | None
    skills: str | None
    experience_years: float | None
    status: str
    note: str | None
    created_at: datetime

    class Config:
        from_attributes = True


class ApplicationUpdate(BaseModel):
    status: str | None = None
    note: str | None = None


class ServicePackageRead(BaseModel):
    id: int
    name: str
    package_type: str
    job_quota: int
    duration_days: int
    price: float
    is_active: bool

    class Config:
        from_attributes = True


class OrderCreate(BaseModel):
    package_id: int


class OrderRead(BaseModel):
    id: int
    company_id: int
    package_id: int
    status: str
    total_amount: float
    created_at: datetime

    class Config:
        from_attributes = True


class PaymentUpdate(BaseModel):
    method: str = "manual"
    status: str
    reference_code: str | None = None
