
import secrets
from datetime import datetime, timedelta, timezone

from pwdlib import PasswordHash

password_hash = PasswordHash.recommended()


# Generate a secure 6-digit OTP
def generate_otp():
    return f"{secrets.randbelow(1000000):06d}"


# Hash the OTP before storing it
def hash_otp(otp: str):
    return password_hash.hash(otp)


# Verify entered OTP against stored hash
def verify_otp(plain_otp: str, hashed_otp: str):
    return password_hash.verify(plain_otp, hashed_otp)


# Set OTP expiration to 5 minutes
def get_otp_expiry():
    return (
        datetime.now(timezone.utc) + timedelta(minutes=5)
    ).replace(tzinfo=None)
