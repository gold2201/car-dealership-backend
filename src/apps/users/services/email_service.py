from django.core.mail import send_mail
from django.core.signing import BadSignature, SignatureExpired, TimestampSigner

from src.config import settings

signer = TimestampSigner()

def generate_email_token(user):
    return signer.sign(user.pk)

def send_verification_email(user):
    token = generate_email_token(user)

    verification_link = f"http://localhost:8000/api/v1/auth/users/verify?token={token}"

    send_mail(
        subject="Verify your Email",
        message=f"Click here to verify your email {verification_link}",
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=[user.email],
    )

def verify_email_token(token, max_age=3600):
    try:
        user_id = signer.unsign(token, max_age=max_age)
        return user_id
    except SignatureExpired as e:
        raise ValueError("Token expired") from e
    except BadSignature as e:
        raise ValueError("Token failed") from e
