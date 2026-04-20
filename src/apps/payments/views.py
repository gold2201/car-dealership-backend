from drf_spectacular.utils import OpenApiResponse, extend_schema
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from src.apps.core.permissions import HasRole
from src.apps.payments.serializers import DepositSerializerWrite
from src.apps.payments.services.deposit_service import deposit


class DepositView(APIView):
    permission_classes = (IsAuthenticated, HasRole)

    @extend_schema(
        description="Имитация пополнения баланса пользователя",
        request=DepositSerializerWrite,
        responses={
            200: OpenApiResponse(
                description="Баланс успешно пополнен",
                response={
                    "type": "object",
                    "properties": {
                        "message": {"type": "string", "example": "Balance topped up"},
                        "balance": {"type": "string", "example": "150.00"},
                    }
                }
            ),
        },
        tags=["payments"],
    )
    def post(self, request):
        serializer = DepositSerializerWrite(data=request.data, context={"request": request})
        serializer.is_valid(raise_exception=True)
        amount = serializer.validated_data["amount"]

        try:
            profile = deposit(request.user, amount)
        except ValueError as e:
            return Response({"error": str(e)}, status=status.HTTP_403_FORBIDDEN)

        return Response({
            "message": "Balance topped up",
            "balance": profile.balance,
        })
