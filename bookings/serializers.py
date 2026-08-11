from rest_framework import serializers

from .models import Parent, LSAProfile, Booking, Payment


class LSAProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = LSAProfile
        fields = [
            "id",
            "name",
            "email",
            "bio",
            "skills",
            "hourly_rate",
            "is_available",
        ]


class ParentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Parent
        fields = [
            "id",
            "name",
            "email",
            "phone",
            "created_at",
        ]
        read_only_fields = ["id", "created_at"]


class BookingSerializer(serializers.ModelSerializer):
    parent_name = serializers.CharField(
        source="parent.name",
        read_only=True,
    )
    lsa_name = serializers.CharField(
        source="lsa.name",
        read_only=True,
    )

    class Meta:
        model = Booking
        fields = [
            "id",
            "parent",
            "parent_name",
            "lsa",
            "lsa_name",
            "start_time",
            "end_time",
            "status",
            "amount",
            "created_at",
            "updated_at",
        ]
        read_only_fields = [
            "id",
            "status",
            "amount",
            "created_at",
            "updated_at",
        ]

    def validate(self, attrs):
        start_time = attrs["start_time"]
        end_time = attrs["end_time"]
        lsa = attrs["lsa"]

        if end_time <= start_time:
            raise serializers.ValidationError(
                "End time must be after start time."
            )

        if not lsa.is_available:
            raise serializers.ValidationError(
                "This LSA is currently unavailable."
            )

        overlapping_booking = Booking.objects.filter(
            lsa=lsa,
            status__in=["PENDING", "CONFIRMED"],
            start_time__lt=end_time,
            end_time__gt=start_time,
        ).exists()

        if overlapping_booking:
            raise serializers.ValidationError(
                "This LSA is already booked for the selected time."
            )

        return attrs


class PaymentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Payment
        fields = [
            "id",
            "booking",
            "transaction_id",
            "amount",
            "status",
            "created_at",
            "updated_at",
        ]
        read_only_fields = [
            "id",
            "created_at",
            "updated_at",
        ]
