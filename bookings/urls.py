from django.urls import path

from .views import (
    LSASearchView,
    ParentCreateView,
    BookingCreateView,
    BookingListView,
    BookingDetailView,
    PaymentCreateView,
    MockPaymentView,
    PaymentWebhookView,
    RegisterView,
    MeView,
)


urlpatterns = [
    path(
        "lsas/search/",
        LSASearchView.as_view(),
        name="lsa-search",
    ),
    path(
        "parents/",
        ParentCreateView.as_view(),
        name="parent-create",
    ),
    path(
        "bookings/",
        BookingCreateView.as_view(),
        name="booking-create",
    ),
    path(
        "bookings/list/",
        BookingListView.as_view(),
        name="booking-list",
    ),
    path(
        "bookings/<int:pk>/",
        BookingDetailView.as_view(),
        name="booking-detail",
    ),
    path(
        "payments/",
        PaymentCreateView.as_view(),
        name="payment-create",
    ),
    path(
        "payments/mock/",
        MockPaymentView.as_view(),
        name="mock-payment",
    ),
    path(
        "payments/webhook/",
        PaymentWebhookView.as_view(),
        name="payment-webhook",
    ),
    path(
        "auth/register/",
        RegisterView.as_view(),
        name="register",
    ),
    path(
        "auth/me/",
        MeView.as_view(),
        name="me",
    ),
]
