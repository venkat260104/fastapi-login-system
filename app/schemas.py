
from pydantic import BaseModel, EmailStr, Field


# 1. User Registration
class UserRegister(BaseModel):
    username: str
    email: EmailStr
    password: str


# 2. User Login
class UserLogin(BaseModel):
    email: EmailStr
    password: str


# 3. Change Password
class ChangePassword(BaseModel):
    current_password: str
    new_password: str = Field(min_length=8)


# 4. Forgot Password
class ForgotPassword(BaseModel):
    email: EmailStr


# 5. Reset Password
class ResetPassword(BaseModel):
    reset_token: str
    new_password: str = Field(min_length=8)


# 6. Send Email OTP
class SendOTP(BaseModel):
    email: EmailStr


# 7. Verify Email OTP
class VerifyOTP(BaseModel):
    email: EmailStr
    otp: str = Field(min_length=6, max_length=6)
