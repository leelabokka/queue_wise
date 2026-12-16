
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User, Service, Booking


@admin.register(User)
class CustomUserAdmin(UserAdmin):
    list_display = ("username", "email", "user_type", "is_staff", "is_active")
    list_filter = ("user_type", "is_staff", "is_active")
    search_fields = ("username", "email")


@admin.register(Service)
class ServiceAdmin(admin.ModelAdmin):
    list_display = (
        "name", "department", "category", "fee",
        "duration_minutes", "is_priority", "mode"
    )
    list_filter = ("category", "is_priority", "mode")
    search_fields = ("name", "department")


@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = (
        "id", "service_name", "user", "booking_date",
        "slot_time", "token_number", "status", "fee_charged"
    )
    list_filter = ("status", "booking_date", "service")
    search_fields = (
        "service_name", "user__username",
        "visitor_name", "visitor_phone"
    )
    list_editable = ("status",)
    ordering = ("-booked_at",)
