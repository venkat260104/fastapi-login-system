
from fastapi import (
    FastAPI,
    Depends,
    HTTPException,
    Request
)
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from sqlalchemy.orm import Session
from sqlalchemy import text

from datetime import datetime, timedelta, timezone

import secrets
import jwt

from app.database import engine, get_db
from app.models import User, TokenBlacklist, PasswordReset, EmailOTP

from app.schemas import (
    UserRegister,
    UserLogin,
    ChangePassword,
    ForgotPassword,
    ResetPassword,
    SendOTP,
    VerifyOTP
)

from app.security import hash_password, verify_password
from app.auth import create_access_token, decode_access_token
from app.email_utils import send_otp_email

from app.otp_utils import (
    generate_otp,
    hash_otp,
    verify_otp,
    get_otp_expiry
)


# Create FastAPI application
app = FastAPI(title="Login System")

security = HTTPBearer(auto_error=False)


# FRONTEND CONFIGURATION

app.mount(
    "/static",
    StaticFiles(directory="app/static"),
    name="static"
)

templates = Jinja2Templates(directory="app/templates")


# 1. Home API
@app.get("/")
def home():
    return {"message": "Welcome to Login System"}


# FRONTEND ROUTES

# Display Login Page
@app.get("/login")
def login_page(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="login.html"
    )


# Display Dashboard Page
@app.get("/dashboard-page")
def dashboard_page(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="dashboard.html"
    )


# 2. Test MySQL connection
@app.get("/db-test")
def database_test():
    with engine.connect() as connection:
        result = connection.execute(text("SELECT VERSION()"))
        version = result.scalar()

    return {
        "status": "success",
        "message": "MySQL connected successfully!",
        "mysql_version": version
    }


# 3. Get all users
@app.get("/users")
def get_users(db: Session = Depends(get_db)):
    users = db.query(User).all()

    return [
        {
            "id": user.id,
            "username": user.username,
            "email": user.email,
            "is_verified": user.is_verified
        }
        for user in users
    ]


# 4. User Registration
@app.post("/register")
def register_user(user: UserRegister, db: Session = Depends(get_db)):

    existing_user = db.query(User).filter(
        User.email == user.email
    ).first()

    if existing_user:
        raise HTTPException(
            status_code=400,
            detail="Email already registered"
        )

    hashed_password = hash_password(user.password)

    new_user = User(
        username=user.username,
        email=user.email,
        password=hashed_password,
        is_verified=False
    )

    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    return {
        "message": "User registered successfully! Please verify your email.",
        "user_id": new_user.id,
        "username": new_user.username,
        "email": new_user.email,
        "is_verified": new_user.is_verified
    }


# 5. User Login with JWT
@app.post("/login")
def login_user(user_data: UserLogin, db: Session = Depends(get_db)):

    user = db.query(User).filter(
        User.email == user_data.email
    ).first()

    if not user or not verify_password(
        user_data.password,
        user.password
    ):
        raise HTTPException(
            status_code=401,
            detail="Invalid email or password"
        )

    if not user.is_verified:
        raise HTTPException(
            status_code=403,
            detail="Please verify your email before logging in"
        )

    access_token = create_access_token(
        data={"sub": str(user.id)}
    )

    return {
        "message": "Login successful!",
        "access_token": access_token,
        "token_type": "bearer",
        "user_id": user.id,
        "username": user.username,
        "email": user.email
    }


# 6. Get current logged-in user
def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
):

    if credentials is None:
        raise HTTPException(
            status_code=401,
            detail="Authentication token is missing"
        )

    token = credentials.credentials

    try:
        payload = decode_access_token(token)
        user_id = payload.get("sub")

        if user_id is None:
            raise HTTPException(
                status_code=401,
                detail="Invalid authentication token"
            )

        user_id = int(user_id)

    except (jwt.InvalidTokenError, ValueError, TypeError):
        raise HTTPException(
            status_code=401,
            detail="Invalid or expired authentication token"
        )

    blacklisted_token = db.query(TokenBlacklist).filter(
        TokenBlacklist.token == token
    ).first()

    if blacklisted_token:
        raise HTTPException(
            status_code=401,
            detail="You have logged out. Token is no longer valid."
        )

    current_user = db.query(User).filter(
        User.id == user_id
    ).first()

    if current_user is None:
        raise HTTPException(
            status_code=401,
            detail="User not found"
        )

    return current_user


# 7. Protected Dashboard
@app.get("/dashboard")
def dashboard(current_user: User = Depends(get_current_user)):

    return {
        "message": "Welcome to your dashboard!",
        "user_id": current_user.id,
        "username": current_user.username,
        "email": current_user.email
    }


# 8. User Logout
@app.post("/logout")
def logout_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
):

    if credentials is None:
        raise HTTPException(
            status_code=401,
            detail="Authentication token is missing"
        )

    token = credentials.credentials

    try:
        decode_access_token(token)
    except jwt.InvalidTokenError:
        raise HTTPException(
            status_code=401,
            detail="Invalid or expired authentication token"
        )

    existing_token = db.query(TokenBlacklist).filter(
        TokenBlacklist.token == token
    ).first()

    if existing_token:
        return {"message": "You are already logged out!"}

    blacklisted_token = TokenBlacklist(token=token)

    db.add(blacklisted_token)
    db.commit()

    return {
        "message": "Logout successful!",
        "detail": "Your token is now invalid."
    }


# 9. Get My Profile
@app.get("/me")
def get_my_profile(current_user: User = Depends(get_current_user)):

    return {
        "message": "Profile fetched successfully!",
        "id": current_user.id,
        "username": current_user.username,
        "email": current_user.email
    }


# 10. Change Password
@app.put("/change-password")
def change_password(
    password_data: ChangePassword,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):

    if not verify_password(
        password_data.current_password,
        current_user.password
    ):
        raise HTTPException(
            status_code=400,
            detail="Current password is incorrect"
        )

    if password_data.current_password == password_data.new_password:
        raise HTTPException(
            status_code=400,
            detail="New password must be different"
        )

    current_user.password = hash_password(
        password_data.new_password
    )

    db.commit()

    return {"message": "Password changed successfully!"}


# 11. Forgot Password
@app.post("/forgot-password")
def forgot_password(
    request: ForgotPassword,
    db: Session = Depends(get_db)
):

    user = db.query(User).filter(
        User.email == request.email
    ).first()

    if user is None:
        return {
            "message": "If the account exists, a reset request has been created."
        }

    db.query(PasswordReset).filter(
        PasswordReset.user_id == user.id,
        PasswordReset.is_used == False
    ).delete(synchronize_session=False)

    reset_token = secrets.token_urlsafe(32)

    expires_at = (
        datetime.now(timezone.utc) + timedelta(minutes=15)
    ).replace(tzinfo=None)

    reset_record = PasswordReset(
        user_id=user.id,
        reset_token=reset_token,
        expires_at=expires_at,
        is_used=False
    )

    db.add(reset_record)
    db.commit()

    return {
        "message": "Password reset token generated successfully!",
        "reset_token": reset_token,
        "expires_in": "15 minutes"
    }


# 12. Reset Password
@app.post("/reset-password")
def reset_password(
    request: ResetPassword,
    db: Session = Depends(get_db)
):

    reset_record = db.query(PasswordReset).filter(
        PasswordReset.reset_token == request.reset_token
    ).first()

    if reset_record is None:
        raise HTTPException(
            status_code=400,
            detail="Invalid password reset token"
        )

    if reset_record.is_used:
        raise HTTPException(
            status_code=400,
            detail="Password reset token has already been used"
        )

    current_time = datetime.now(timezone.utc).replace(tzinfo=None)

    if current_time > reset_record.expires_at:
        raise HTTPException(
            status_code=400,
            detail="Password reset token has expired"
        )

    user = db.query(User).filter(
        User.id == reset_record.user_id
    ).first()

    if user is None:
        raise HTTPException(
            status_code=404,
            detail="User not found"
        )

    user.password = hash_password(request.new_password)
    reset_record.is_used = True

    db.commit()

    return {"message": "Password reset successfully!"}


# 13. Send Email OTP
@app.post("/send-otp")
async def send_email_otp(
    request: SendOTP,
    db: Session = Depends(get_db)
):

    user = db.query(User).filter(
        User.email == request.email
    ).first()

    if user is None:
        return {
            "message": "If the account exists, an OTP request has been processed."
        }

    if user.is_verified:
        raise HTTPException(
            status_code=400,
            detail="Email is already verified"
        )

    otp = generate_otp()
    hashed_otp = hash_otp(otp)
    expires_at = get_otp_expiry()

    db.query(EmailOTP).filter(
        EmailOTP.user_id == user.id
    ).delete(synchronize_session=False)

    otp_record = EmailOTP(
        user_id=user.id,
        otp_hash=hashed_otp,
        expires_at=expires_at,
        is_used=False
    )

    db.add(otp_record)
    db.commit()

    try:
        await send_otp_email(user.email, otp)

    except Exception:
        db.delete(otp_record)
        db.commit()

        raise HTTPException(
            status_code=500,
            detail="Unable to send OTP email. Please try again."
        )

    return {
        "message": "OTP sent successfully to your registered email!",
        "expires_in": "5 minutes"
    }


# 14. Verify Email OTP
@app.post("/verify-otp")
def verify_email_otp(
    request: VerifyOTP,
    db: Session = Depends(get_db)
):

    user = db.query(User).filter(
        User.email == request.email
    ).first()

    if user is None:
        raise HTTPException(
            status_code=404,
            detail="User not found"
        )

    if user.is_verified:
        raise HTTPException(
            status_code=400,
            detail="Email is already verified"
        )

    otp_record = db.query(EmailOTP).filter(
        EmailOTP.user_id == user.id,
        EmailOTP.is_used == False
    ).order_by(EmailOTP.id.desc()).first()

    if otp_record is None:
        raise HTTPException(
            status_code=400,
            detail="OTP not found. Please request a new OTP."
        )

    current_time = datetime.now(timezone.utc).replace(tzinfo=None)

    if current_time > otp_record.expires_at:
        raise HTTPException(
            status_code=400,
            detail="OTP has expired. Please request a new OTP."
        )

    if not verify_otp(request.otp, otp_record.otp_hash):
        raise HTTPException(
            status_code=400,
            detail="Incorrect OTP"
        )

    otp_record.is_used = True
    user.is_verified = True

    db.commit()

    return {
        "message": "Email verified successfully!",
        "email": user.email,
        "is_verified": user.is_verified
    }
# Display Registration Page
@app.get("/register-page")
def register_page(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="register.html"
    )
@app.get("/verify-otp-page")
def verify_otp_page(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="verify_otp.html"
    ) 
    
@app.get("/forgot-password-page")
def forgot_password_page(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="forgot_password.html"
    )
    
@app.get("/reset-password-page")
def reset_password_page(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="reset_password.html"
    )