from rest_framework import serializers
from .models import User, Service, Booking

class ServiceSerializer(serializers.ModelSerializer):
    class Meta:
        model = Service
        fields = "__all__"

class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=6)
    class Meta:
        model = User
        fields = ["username", "email", "password"]
    def create(self, validated_data):
        return User.objects.create_user(**validated_data)

class ProfileSerializer(serializers.ModelSerializer):
    is_staff_member = serializers.BooleanField(read_only=True)
    class Meta:
        model = User
        fields = ["id", "username", "email", "user_type", "counter_name", "is_staff_member"]

class BookingSerializer(serializers.ModelSerializer):
    service_id = serializers.IntegerField(write_only=True)
    position_in_queue = serializers.SerializerMethodField()
    now_serving = serializers.SerializerMethodField()
    can_cancel = serializers.SerializerMethodField()
    service = serializers.IntegerField(source="service_id", read_only=True)
    class Meta:
        model = Booking
        fields = ["id", "service", "service_id", "token_number", "booking_date", "slot_time", "status",
                  "fee_charged", "service_name", "service_department", "visitor_name", "visitor_phone",
                  "notes", "position_in_queue", "now_serving", "can_cancel", "booked_at", "served_at"]
        read_only_fields = ["token_number", "status", "fee_charged", "service_name", "service_department",
                            "position_in_queue", "now_serving", "can_cancel", "booked_at", "served_at"]
    def get_position_in_queue(self, obj):
        return Booking.objects.filter(service=obj.service, booking_date=obj.booking_date,
            token_number__lt=obj.token_number).exclude(status__in=["cancelled", "no_show", "served"]).count() + 1
    def get_now_serving(self, obj):
        current = Booking.objects.filter(service=obj.service, booking_date=obj.booking_date, status="serving").first()
        return current.token_number if current else None
    def get_can_cancel(self, obj):
        return obj.status == "booked"
