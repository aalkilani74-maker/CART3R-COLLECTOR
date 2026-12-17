import os
import secrets
from datetime import datetime
from typing import Annotated

from fastapi import FastAPI, Depends, Form, Request, HTTPException, status
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.security import HTTPBasic, HTTPBasicCredentials
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
from sqlalchemy.orm import Session
from sqlalchemy import select
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from slowapi.util import get_remote_address
from pydantic import EmailStr, TypeAdapter, ValidationError
from dotenv import load_dotenv

load_dotenv()

from .database import Base, engine, get_db
from .models import Submission

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="CART3R COLLECTOR",
    description="نموذج اختياري لجمع معلومات يرسلها المستخدم بموافقته.",
    version="1.0.0",
)
templates = Jinja2Templates(directory="app/templates")
app.mount("/static", StaticFiles(directory="app/static"), name="static")
security = HTTPBasic()
limiter = Limiter(key_func=get_remote_address, default_limits=["60/hour"])
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

email_adapter = TypeAdapter(EmailStr)

def require_admin(credentials: Annotated[HTTPBasicCredentials, Depends(security)]):
    expected_user = os.getenv("ADMIN_USERNAME")
    expected_password = os.getenv("ADMIN_PASSWORD")
    if not expected_user or not expected_password:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="إعدادات المسؤول غير مكتملة على الخادم."
        )
    valid_user = secrets.compare_digest(credentials.username, expected_user)
    valid_password = secrets.compare_digest(credentials.password, expected_password)
    if not (valid_user and valid_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="بيانات الدخول غير صحيحة.",
            headers={"WWW-Authenticate": "Basic"},
        )
    return credentials.username

@app.get("/", response_class=HTMLResponse)
def public_form(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="form.html",
        context={"request": request, "success": False, "error": None},
    )

@app.post("/submit", response_class=HTMLResponse)
@limiter.limit("5/minute")
def submit(
    request: Request,
    name: Annotated[str, Form(min_length=2, max_length=100)],
    email: Annotated[str, Form(max_length=254)],
    phone: Annotated[str, Form(max_length=30)] = "",
    username: Annotated[str, Form(max_length=100)] = "",
    message: Annotated[str, Form(max_length=2000)] = "",
    consent: Annotated[str, Form()] = "",
    db: Session = Depends(get_db),
):
    if consent != "yes":
        return templates.TemplateResponse(
            request=request, name="form.html",
            context={"request": request, "success": False,
                     "error": "يجب الموافقة على إرسال البيانات قبل المتابعة."},
            status_code=400,
        )
    try:
        clean_email = str(email_adapter.validate_python(email.strip()))
    except ValidationError:
        return templates.TemplateResponse(
            request=request, name="form.html",
            context={"request": request, "success": False,
                     "error": "يرجى إدخال بريد إلكتروني صحيح."},
            status_code=400,
        )

    entry = Submission(
        name=name.strip(),
        email=clean_email,
        phone=phone.strip() or None,
        username=username.strip() or None,
        message=message.strip() or None,
    )
    db.add(entry)
    db.commit()

    return templates.TemplateResponse(
        request=request, name="form.html",
        context={"request": request, "success": True, "error": None},
    )

@app.get("/admin", response_class=HTMLResponse)
def admin_dashboard(
    request: Request,
    _: str = Depends(require_admin),
    db: Session = Depends(get_db),
):
    submissions = db.scalars(
        select(Submission).order_by(Submission.created_at.desc())
    ).all()
    return templates.TemplateResponse(
        request=request,
        name="dashboard.html",
        context={"request": request, "submissions": submissions},
    )

@app.post("/admin/delete/{submission_id}")
def delete_submission(
    submission_id: int,
    _: str = Depends(require_admin),
    db: Session = Depends(get_db),
):
    item = db.get(Submission, submission_id)
    if item is not None:
        db.delete(item)
        db.commit()
    return RedirectResponse(url="/admin", status_code=303)

@app.get("/health")
def health():
    return {"status": "ok", "service": "CART3R COLLECTOR"}
