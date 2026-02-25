from rest_framework.throttling import UserRateThrottle


class ResendEmailThrottle(UserRateThrottle):
    scope = "resend_email_verify"

