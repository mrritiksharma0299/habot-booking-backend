from django.test import TestCase
from rest_framework.test import APIClient
from unittest.mock import patch
from .models import Parent, LSAProfile, Booking, Payment


class BookingAPITestCase(TestCase):

    def setUp(self):
        self.client = APIClient()

        self.parent = Parent.objects.create(
            name="Test Parent",
            email="testparent@example.com",
            phone="9876543210",
        )

        self.lsa = LSAProfile.objects.create(
            name="Test LSA",
            email="testlsa@example.com",
            skills=["autism", "speech"],
            hourly_rate=500,
            is_available=True,
        )

    def test_successful_booking(self):
        response = self.client.post(
            "/api/v1/bookings/",
            {
                "parent": self.parent.id,
                "lsa": self.lsa.id,
                "start_time": "2026-08-15T10:00:00Z",
                "end_time": "2026-08-15T12:00:00Z",
            },
            format="json",
        )

        self.assertEqual(response.status_code, 201)
        self.assertEqual(Booking.objects.count(), 1)

    def test_invalid_booking_time(self):
        response = self.client.post(
            "/api/v1/bookings/",
            {
                "parent": self.parent.id,
                "lsa": self.lsa.id,
                "start_time": "2026-08-15T12:00:00Z",
                "end_time": "2026-08-15T10:00:00Z",
            },
            format="json",
        )

        self.assertEqual(response.status_code, 400)
        self.assertEqual(Booking.objects.count(), 0)


    def test_overlapping_booking(self):
        first_response = self.client.post(
            "/api/v1/bookings/",
            {
                "parent": self.parent.id,
                "lsa": self.lsa.id,
                "start_time": "2026-08-15T10:00:00Z",
                "end_time": "2026-08-15T12:00:00Z",
            },
            format="json",
        )

        self.assertEqual(first_response.status_code, 201)

        second_response = self.client.post(
            "/api/v1/bookings/",
            {
                "parent": self.parent.id,
                "lsa": self.lsa.id,
                "start_time": "2026-08-15T11:00:00Z",
                "end_time": "2026-08-15T13:00:00Z",
            },
            format="json",
        )

        self.assertEqual(second_response.status_code, 400)
        self.assertEqual(Booking.objects.count(), 1)


    def test_unavailable_lsa(self):
        self.lsa.is_available = False
        self.lsa.save()

        response = self.client.post(
            "/api/v1/bookings/",
            {
                "parent": self.parent.id,
                "lsa": self.lsa.id,
                "start_time": "2026-08-15T10:00:00Z",
                "end_time": "2026-08-15T12:00:00Z",
            },
            format="json",
        )

        self.assertEqual(response.status_code, 400)
        self.assertEqual(Booking.objects.count(), 0)


    def test_lsa_search_by_skill(self):
        response = self.client.get(
            "/api/v1/lsas/search/?skill=autism"
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]["name"], "Test LSA")


    @patch("bookings.services.payment_service.requests.post")
    def test_successful_payment_confirms_booking(self, mock_post):
        mock_post.return_value.status_code = 200
        mock_post.return_value.json.return_value = {
            "status": "SUCCESS",
            "transaction_id": "MOCK-TXN-TEST",
            "amount": 500,
        }

        booking = Booking.objects.create(
            parent=self.parent,
            lsa=self.lsa,
            start_time="2026-08-20T10:00:00Z",
            end_time="2026-08-20T12:00:00Z",
            amount=500,
        )

        response = self.client.post(
            "/api/v1/payments/",
            {
                "booking": booking.id,
            },
            format="json",
        )

        self.assertEqual(response.status_code, 201)

        booking.refresh_from_db()

        self.assertEqual(booking.status, "CONFIRMED")
        self.assertEqual(response.data["status"], "SUCCESS")


    @patch("bookings.services.payment_service.requests.post")
    def test_duplicate_payment(self, mock_post):
        mock_post.return_value.status_code = 200
        mock_post.return_value.json.return_value = {
            "status": "SUCCESS",
            "transaction_id": "MOCK-TXN-DUPLICATE",
            "amount": 500,
        }

        booking = Booking.objects.create(
            parent=self.parent,
            lsa=self.lsa,
            start_time="2026-08-21T10:00:00Z",
            end_time="2026-08-21T12:00:00Z",
            amount=500,
        )

        first_response = self.client.post(
            "/api/v1/payments/",
            {
                "booking": booking.id,
            },
            format="json",
        )

        self.assertEqual(first_response.status_code, 201)

        second_response = self.client.post(
            "/api/v1/payments/",
            {
                "booking": booking.id,
            },
            format="json",
        )

        self.assertEqual(second_response.status_code, 400)
        self.assertEqual(
            second_response.data["detail"],
            "A payment already exists for this booking.",
        )

        self.assertEqual(Payment.objects.filter(booking=booking).count(), 1)