import os

from dotenv import load_dotenv
from email.message import EmailMessage
from aiosmtplib import send

load_dotenv()


async def send_otp_email(to_email: str, otp: str):

    message = EmailMessage()

    message["From"] = os.getenv("MAIL_FROM")
    message["To"] = to_email
    message["Subject"] = "Your Email Verification OTP"

    message.set_content(
        f"""
Hello!

Your OTP for email verification is: {otp}

This OTP is valid for 5 minutes.

Please do not share this OTP with anyone.

Thank you!
"""
    )

    await send(
        message,
        hostname=os.getenv("MAIL_SERVER"),
        port=int(os.getenv("MAIL_PORT", "587")),
        start_tls=True,
        username=os.getenv("MAIL_USERNAME"),
        password=os.getenv("MAIL_PASSWORD")
    )

    return True