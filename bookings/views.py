from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from django.contrib.auth.models import User
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework.permissions import AllowAny, IsAuthenticated

from .auth_serializers import RegisterSerializer
from django.db import transaction


from .models import Parent, LSAProfile, Booking, Payment
from .services.payment_service import process_payment
from .serializers import (
    LSAProfileSerializer,
    ParentSerializer,
    BookingSerializer,
    PaymentSerializer,
)


class LSASearchView(APIView):
    def get(self, request):
        skill = request.query_params.get("skill")

        lsas = LSAProfile.objects.filter(is_available=True)

        if skill:
            lsas = lsas.filter(skills__icontains=skill)

        serializer = LSAProfileSerializer(lsas, many=True)

        return Response(serializer.data)


class ParentCreateView(APIView):
    def post(self, request):
        serializer = ParentSerializer(data=request.data)

        if serializer.is_valid():
            parent = serializer.save()
            return Response(
                ParentSerializer(parent).data,
                status=status.HTTP_201_CREATED,
            )

        return Response(
            serializer.errors,
            status=status.HTTP_400_BAD_REQUEST,
        )


class BookingCreateView(APIView):
    def post(self, request):
        serializer = BookingSerializer(data=request.data)

        if serializer.is_valid():
            booking = serializer.save()

            return Response(
                BookingSerializer(booking).data,
                status=status.HTTP_201_CREATED,
            )

        return Response(
            serializer.errors,
            status=status.HTTP_400_BAD_REQUEST,
        )


class BookingListView(APIView):
    def get(self, request):
        bookings = Booking.objects.select_related(
            "parent",
            "lsa",
        ).all()

        serializer = BookingSerializer(bookings, many=True)

        return Response(serializer.data)


class BookingDetailView(APIView):
    def get(self, request, pk):
        try:
            booking = Booking.objects.select_related(
                "parent",
                "lsa",
            ).get(pk=pk)
        except Booking.DoesNotExist:
            return Response(
                {"detail": "Booking not found."},
                status=status.HTTP_404_NOT_FOUND,
            )

        serializer = BookingSerializer(booking)

        return Response(serializer.data)


class PaymentCreateView(APIView):
    def post(self, request):
        booking_id = request.data.get("booking")

        try:
            booking = Booking.objects.get(id=booking_id)
        except Booking.DoesNotExist:
            return Response(
                {"detail": "Booking not found."},
                status=status.HTTP_404_NOT_FOUND,
            )

        if Payment.objects.filter(booking=booking).exists():
            return Response(
                {"detail": "A payment already exists for this booking."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        amount = booking.amount

        payment_result = process_payment(amount)

        if payment_result.get("status") != "SUCCESS":
            return Response(
                {
                    "detail": "Payment failed.",
                    "error": payment_result.get("error"),
                },
                status=status.HTTP_502_BAD_GATEWAY,
            )

        with transaction.atomic():
            payment = Payment.objects.create(
                booking=booking,
                transaction_id=payment_result["transaction_id"],
                amount=payment_result["amount"],
                status=payment_result["status"],
            )

            booking.status = "CONFIRMED"
            booking.save(update_fields=["status", "updated_at"])

        return Response(
            PaymentSerializer(payment).data,
            status=status.HTTP_201_CREATED,
        )


class RegisterView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = RegisterSerializer(data=request.data)

        if serializer.is_valid():
            user = serializer.save()

            refresh = RefreshToken.for_user(user)

            return Response(
                {
                    "user": {
                        "id": user.id,
                        "username": user.username,
                        "email": user.email,
                    },
                    "refresh": str(refresh),
                    "access": str(refresh.access_token),
                },
                status=status.HTTP_201_CREATED,
            )

        return Response(
            serializer.errors,
            status=status.HTTP_400_BAD_REQUEST,
        )


class MeView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        return Response(
            {
                "id": request.user.id,
                "username": request.user.username,
                "email": request.user.email,
            }
        )

class MockPaymentView(APIView):
    def post(self, request):
        amount = request.data.get("amount")

        return Response(
            {
                "status": "SUCCESS",
                "transaction_id": "MOCK-TXN-001",
                "amount": amount,
            },
            status=status.HTTP_200_OK,
        )

class PaymentWebhookView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        payment_id = request.data.get("payment_id")
        payment_status = request.data.get("status")

        try:
            payment = Payment.objects.select_related("booking").get(
                id=payment_id
            )
        except Payment.DoesNotExist:
            return Response(
                {"detail": "Payment not found."},
                status=status.HTTP_404_NOT_FOUND,
            )

        if payment_status not in ["SUCCESS", "FAILED"]:
            return Response(
                {"detail": "Invalid payment status."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        with transaction.atomic():
            payment.status = payment_status
            payment.save(update_fields=["status", "updated_at"])

            booking = payment.booking
            booking.status = (
                "CONFIRMED"
                if payment_status == "SUCCESS"
                else "FAILED"
            )
            booking.save(update_fields=["status", "updated_at"])

        return Response(
            {
                "payment_id": payment.id,
                "payment_status": payment.status,
                "booking_id": booking.id,
                "booking_status": booking.status,
            },
            status=status.HTTP_200_OK,
        )