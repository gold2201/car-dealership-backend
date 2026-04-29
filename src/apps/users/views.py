from django.contrib.auth import authenticate, get_user_model
from drf_spectacular.types import OpenApiTypes
from drf_spectacular.utils import OpenApiParameter, OpenApiResponse, extend_schema, extend_schema_view
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework_simplejwt.tokens import RefreshToken

from src.apps.users.serializer import UserSerializer
from src.apps.users.services.email_service import send_verification_email, verify_email_token
from src.apps.users.throttling import ResendEmailThrottle

User = get_user_model()

@extend_schema_view(
    verify=extend_schema(
        description="Verify user email using token sent to email",
        parameters=[
            OpenApiParameter(
                name="token",
                type=OpenApiTypes.STR,
                location=OpenApiParameter.QUERY,
                required=True,
                description="Email verification token",
            ),
        ],
        responses={
            200: OpenApiResponse(
                response=OpenApiTypes.OBJECT,
                description="Email verified successfully"
            ),
        },
        tags = ["users"],
    ),
    resend_email_verify=extend_schema(
        responses={
            201: OpenApiResponse(description="Verification email sent"),
            400: OpenApiResponse(description="Email already verified"),
        },
        tags=["users"],
        description="Resend verification email"
    ),
    sign_up=extend_schema(
        request=UserSerializer,
        responses={201:UserSerializer},
        description="User registration endpoint",
        tags=["users"]
    ),
    sign_in=extend_schema(
        request=UserSerializer,
        responses={200: UserSerializer},
        description="User login endpoint",
        tags=["users"]
    )
)
class UserAuthViewSet(viewsets.GenericViewSet):
    serializer_class = UserSerializer

    @action(detail=False, methods=["get"])
    def verify(self, request):
        token = request.query_params.get("token")

        if not token:
            return Response({"error": "Token required"}, status=status.HTTP_400_BAD_REQUEST)

        try:
            user_id = verify_email_token(token)
            user = User.objects.get(pk=user_id)

            user.email_verified = True
            user.save(update_fields=["email_verified"])

            refresh_token = RefreshToken.for_user(user)

            return Response({
                "message": "Email verified successfully",
                "access": str(refresh_token.access_token),
                "refresh": str(refresh_token),
            }, status=status.HTTP_200_OK)
        except User.DoesNotExist:
            return Response({"error": "User not found"}, status=status.HTTP_404_NOT_FOUND)
        except ValueError as e:
            return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)

    @action(
        detail=False,
        methods=["post"],
        permission_classes=[IsAuthenticated],
        throttle_classes=[ResendEmailThrottle],
    )
    def resend_email_verify(self, request):
        user = request.user
        if user.email_verified:
            return Response({"message": "Email already verified"}, status=status.HTTP_400_BAD_REQUEST)

        send_verification_email(user)

        return Response(
            {
                "message": "Check your email to verify account"
            },
            status=status.HTTP_201_CREATED
        )



    @action(detail=False, methods=["post"])
    def sign_up(self, request):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()

        user.email_verified = False
        user.save(update_fields=["email_verified"])

        send_verification_email(user)

        return Response(
            {
                "user": UserSerializer(user).data,
                "message": "Check your email to verify account"
            },
            status=status.HTTP_201_CREATED
        )

    @action(detail=False, methods=["post"])
    def sign_in(self, request):
        email = request.data.get("email")
        password = request.data.get("password")
        user = authenticate(request, email=email, password=password)

        if not user:
            return Response({"detail": "Invalid credentials"}, status=status.HTTP_401_UNAUTHORIZED)

        has_profile = any(
            hasattr(user, attr) for attr in ("customer_profile", "supplier_profile", "dealership_profile")
        )

        refresh_token = RefreshToken.for_user(user)
        return Response({
            "access": str(refresh_token.access_token),
            "refresh": str(refresh_token),
            "has_profile": has_profile,
        })
