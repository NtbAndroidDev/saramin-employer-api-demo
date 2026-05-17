from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.core.security import get_password_hash
from app.db.session import get_db
from app.deps.auth_deps import get_current_user
from app.models.employer_domain import (
    Company,
    EmployerOrder,
    EmployerPayment,
    EmployerProfile,
    JobApplication,
    JobPost,
    ServicePackage,
)
from app.models.user import User
from app.schemas.employer_schemas import (
    ApplicationRead,
    ApplicationUpdate,
    CandidateApplicationCreate,
    CompanyCreate,
    CompanyRead,
    CompanyUpdate,
    EmployerProfileRead,
    EmployerProfileUpdate,
    EmployerRegisterRequest,
    JobCreate,
    JobRead,
    JobStatusUpdate,
    JobUpdate,
    OrderCreate,
    OrderRead,
    PaymentUpdate,
    ServicePackageRead,
    VerificationRequest,
)

router = APIRouter(prefix="/employer", tags=["employer"])


ALLOWED_JOB_STATUS = {"draft", "pending", "active", "rejected", "hidden", "expired", "closed"}
ALLOWED_APP_STATUS = {"submitted", "viewed", "shortlisted", "interviewing", "offered", "hired", "rejected", "withdrawn"}
ALLOWED_VERIFY_STATUS = {"unverified", "pending", "verified", "rejected", "suspended"}
ALLOWED_ORDER_STATUS = {"pending", "paid", "failed", "cancelled", "refunded", "expired"}


def get_employer_profile_or_403(db: Session, user_id: int) -> EmployerProfile:
    profile = db.query(EmployerProfile).filter(EmployerProfile.user_id == user_id).first()
    if profile is None:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Employer profile not found")
    return profile


@router.post("/register", response_model=EmployerProfileRead, status_code=status.HTTP_201_CREATED)
def register_employer(payload: EmployerRegisterRequest, db: Session = Depends(get_db)):
    existing = db.query(User).filter(User.email == payload.email).first()
    if existing:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Email already registered")

    user = User(email=payload.email, hashed_password=get_password_hash(payload.password))
    db.add(user)
    db.commit()
    db.refresh(user)

    profile = EmployerProfile(user_id=user.id, full_name=payload.full_name, phone=payload.phone)
    db.add(profile)
    db.commit()
    db.refresh(profile)
    return profile


@router.get("/profile", response_model=EmployerProfileRead)
def get_employer_profile(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return get_employer_profile_or_403(db, current_user.id)


@router.put("/profile", response_model=EmployerProfileRead)
def update_employer_profile(payload: EmployerProfileUpdate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    profile = get_employer_profile_or_403(db, current_user.id)
    for key, value in payload.model_dump(exclude_unset=True).items():
        setattr(profile, key, value)
    db.commit()
    db.refresh(profile)
    return profile


@router.post("/company", response_model=CompanyRead, status_code=status.HTTP_201_CREATED)
def create_company(payload: CompanyCreate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    profile = get_employer_profile_or_403(db, current_user.id)

    company = Company(
        name=payload.name,
        description=payload.description,
        website=payload.website,
        industry=payload.industry,
        company_size=payload.company_size,
        verification_status="unverified",
    )
    db.add(company)
    db.commit()
    db.refresh(company)

    profile.company_id = company.id
    db.commit()

    return company


@router.get("/company", response_model=CompanyRead)
def get_company(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    profile = get_employer_profile_or_403(db, current_user.id)
    if profile.company_id is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Company not set")
    company = db.query(Company).filter(Company.id == profile.company_id).first()
    if company is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Company not found")
    return company


@router.put("/company", response_model=CompanyRead)
def update_company(payload: CompanyUpdate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    company = get_company(current_user, db)
    for key, value in payload.model_dump(exclude_unset=True).items():
        setattr(company, key, value)
    db.commit()
    db.refresh(company)
    return company


@router.post("/company/verification", response_model=CompanyRead)
def request_verification(payload: VerificationRequest, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    _ = payload
    company = get_company(current_user, db)
    if company.verification_status == "suspended":
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Suspended company cannot request verification")
    company.verification_status = "pending"
    db.commit()
    db.refresh(company)
    return company


@router.post("/jobs", response_model=JobRead, status_code=status.HTTP_201_CREATED)
def create_job(payload: JobCreate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    company = get_company(current_user, db)
    if company.verification_status == "suspended":
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Suspended company cannot create jobs")

    job = JobPost(
        company_id=company.id,
        title=payload.title,
        description=payload.description,
        requirements=payload.requirements,
        benefits=payload.benefits,
        location=payload.location,
        salary_min=payload.salary_min,
        salary_max=payload.salary_max,
        experience_level=payload.experience_level,
        working_type=payload.working_type,
        is_premium=payload.is_premium,
        is_hot=payload.is_hot,
        status="pending",
    )
    db.add(job)
    db.commit()
    db.refresh(job)
    return job


@router.get("/jobs", response_model=list[JobRead])
def list_jobs(status_filter: str | None = Query(default=None, alias="status"), current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    company = get_company(current_user, db)
    query = db.query(JobPost).filter(JobPost.company_id == company.id)
    if status_filter is not None:
        query = query.filter(JobPost.status == status_filter)
    return query.order_by(JobPost.id.desc()).all()


@router.put("/jobs/{job_id}", response_model=JobRead)
def update_job(job_id: int, payload: JobUpdate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    company = get_company(current_user, db)
    job = db.query(JobPost).filter(JobPost.id == job_id, JobPost.company_id == company.id).first()
    if job is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Job not found")

    for key, value in payload.model_dump(exclude_unset=True).items():
        setattr(job, key, value)

    if job.status in {"active", "rejected", "closed", "expired"}:
        job.status = "pending"

    db.commit()
    db.refresh(job)
    return job


@router.patch("/jobs/{job_id}/status", response_model=JobRead)
def update_job_status(job_id: int, payload: JobStatusUpdate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    company = get_company(current_user, db)
    if payload.status not in ALLOWED_JOB_STATUS:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid job status")

    job = db.query(JobPost).filter(JobPost.id == job_id, JobPost.company_id == company.id).first()
    if job is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Job not found")

    job.status = payload.status
    db.commit()
    db.refresh(job)
    return job


@router.post("/jobs/{job_id}/extend", response_model=JobRead)
def extend_job(job_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    company = get_company(current_user, db)
    job = db.query(JobPost).filter(JobPost.id == job_id, JobPost.company_id == company.id).first()
    if job is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Job not found")
    if job.status == "closed":
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Closed job cannot be extended")
    job.status = "pending"
    db.commit()
    db.refresh(job)
    return job


@router.delete("/jobs/{job_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_job(job_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    company = get_company(current_user, db)
    job = db.query(JobPost).filter(JobPost.id == job_id, JobPost.company_id == company.id).first()
    if job is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Job not found")

    db.delete(job)
    db.commit()
    return None


@router.post("/jobs/{job_id}/applications", response_model=ApplicationRead, status_code=status.HTTP_201_CREATED)
def create_application(job_id: int, payload: CandidateApplicationCreate, db: Session = Depends(get_db)):
    job = db.query(JobPost).filter(JobPost.id == job_id, JobPost.status == "active").first()
    if job is None:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Job is not open for application")

    application = JobApplication(job_post_id=job_id, **payload.model_dump())
    db.add(application)
    db.commit()
    db.refresh(application)
    return application


@router.get("/jobs/{job_id}/applications", response_model=list[ApplicationRead])
def list_applications(
    job_id: int,
    status_filter: str | None = Query(default=None, alias="status"),
    skill_keyword: str | None = None,
    min_experience: float | None = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    company = get_company(current_user, db)
    job = db.query(JobPost).filter(JobPost.id == job_id, JobPost.company_id == company.id).first()
    if job is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Job not found")

    query = db.query(JobApplication).filter(JobApplication.job_post_id == job_id)
    if status_filter is not None:
        query = query.filter(JobApplication.status == status_filter)
    if skill_keyword:
        query = query.filter(JobApplication.skills.ilike(f"%{skill_keyword}%"))
    if min_experience is not None:
        query = query.filter(JobApplication.experience_years >= min_experience)

    return query.order_by(JobApplication.id.desc()).all()


@router.patch("/applications/{application_id}", response_model=ApplicationRead)
def update_application(application_id: int, payload: ApplicationUpdate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    company = get_company(current_user, db)
    application = (
        db.query(JobApplication)
        .join(JobPost, JobPost.id == JobApplication.job_post_id)
        .filter(JobApplication.id == application_id, JobPost.company_id == company.id)
        .first()
    )
    if application is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Application not found")

    data = payload.model_dump(exclude_unset=True)
    if "status" in data and data["status"] not in ALLOWED_APP_STATUS:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid application status")

    for key, value in data.items():
        setattr(application, key, value)

    db.commit()
    db.refresh(application)
    return application


@router.get("/packages", response_model=list[ServicePackageRead])
def list_packages(db: Session = Depends(get_db)):
    packages = db.query(ServicePackage).order_by(ServicePackage.id.asc()).all()
    if packages:
        return packages

    defaults = [
        ServicePackage(name="Standard Job", package_type="post", job_quota=5, duration_days=30, price=99),
        ServicePackage(name="Premium Job", package_type="premium", job_quota=10, duration_days=45, price=299),
        ServicePackage(name="Branding Banner", package_type="branding", job_quota=0, duration_days=30, price=499),
    ]
    db.add_all(defaults)
    db.commit()
    return db.query(ServicePackage).order_by(ServicePackage.id.asc()).all()


@router.post("/orders", response_model=OrderRead, status_code=status.HTTP_201_CREATED)
def create_order(payload: OrderCreate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    company = get_company(current_user, db)
    service = db.query(ServicePackage).filter(ServicePackage.id == payload.package_id, ServicePackage.is_active.is_(True)).first()
    if service is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Package not found")

    order = EmployerOrder(company_id=company.id, package_id=service.id, total_amount=service.price)
    db.add(order)
    db.commit()
    db.refresh(order)
    return order


@router.get("/orders", response_model=list[OrderRead])
def list_orders(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    company = get_company(current_user, db)
    return db.query(EmployerOrder).filter(EmployerOrder.company_id == company.id).order_by(EmployerOrder.id.desc()).all()


@router.patch("/orders/{order_id}/payment", response_model=OrderRead)
def update_order_payment(order_id: int, payload: PaymentUpdate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    company = get_company(current_user, db)
    if payload.status not in ALLOWED_ORDER_STATUS:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid payment status")

    order = db.query(EmployerOrder).filter(EmployerOrder.id == order_id, EmployerOrder.company_id == company.id).first()
    if order is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Order not found")

    payment = db.query(EmployerPayment).filter(EmployerPayment.order_id == order.id).first()
    if payment is None:
        payment = EmployerPayment(order_id=order.id)
        db.add(payment)

    payment.method = payload.method
    payment.status = payload.status
    payment.reference_code = payload.reference_code
    payment.paid_at = datetime.utcnow() if payload.status == "paid" else None

    order.status = payload.status
    db.commit()
    db.refresh(order)
    return order


@router.get("/analytics")
def employer_analytics(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    company = get_company(current_user, db)

    jobs = db.query(JobPost).filter(JobPost.company_id == company.id).all()
    job_ids = [j.id for j in jobs]

    total_jobs = len(jobs)
    active_jobs = sum(1 for j in jobs if j.status == "active")

    if not job_ids:
        return {
            "total_jobs": 0,
            "active_jobs": 0,
            "total_applications": 0,
            "total_views": 0,
            "conversion_rate": 0,
        }

    total_applications = db.query(func.count(JobApplication.id)).filter(JobApplication.job_post_id.in_(job_ids)).scalar() or 0
    total_views = total_jobs * 100
    conversion_rate = round((total_applications / total_views) * 100, 2) if total_views else 0

    return {
        "total_jobs": total_jobs,
        "active_jobs": active_jobs,
        "total_applications": int(total_applications),
        "total_views": total_views,
        "conversion_rate": conversion_rate,
    }
