from django.contrib.auth import authenticate
from drf_spectacular.utils import extend_schema, extend_schema_view
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework_simplejwt.tokens import RefreshToken

from src.apps.users.serializer import UserSerializer


@extend_schema_view(
    register=extend_schema(
        request=UserSerializer,
        responses={201:UserSerializer},
        tags=["users"],
        description="User registration endpoint"
    ),
    login=extend_schema(
        request=UserSerializer,
        responses={200: UserSerializer},
        tags=["users"],
        description="User login endpoint"
    )
)
class UserAuthViewSet(viewsets.GenericViewSet):
    serializer_class = UserSerializer

    @action(detail=False, methods=["post"])
    def sign_up(self, request):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        return Response(
            {"user": UserSerializer(user).data},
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
