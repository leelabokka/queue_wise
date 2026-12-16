from django.db import models
from django.contrib.auth.models import AbstractUser
from django.conf import settings

class User(AbstractUser):
    USER_TYPES = [("citizen", "Citizen"), ("staff", "Staff")]
    user_type = models.CharField(max_length=10, choices=USER_TYPES, default="citizen")
    counter_name = models.CharField(max_length=80, blank=True)

    @property
    def is_staff_member(self):
        return self.user_type == "staff"

class Service(models.Model):
    MODES = [("In Person", "In Person"), ("Online", "Online")]
    name = models.CharField(max_length=180)
    department = models.CharField(max_length=80)
    category = models.CharField(max_length=80)
    description = models.TextField(blank=True)
    fee = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    duration_minutes = models.PositiveIntegerField(default=15)
    capacity_per_slot = models.PositiveIntegerField(default=8)
    rating = models.DecimalField(max_digits=2, decimal_places=1, default=4.0)
    imageUrl = models.CharField(max_length=300, blank=True)
    mode = models.CharField(max_length=20, choices=MODES, default="In Person")
    is_priority = models.BooleanField(default=False)
    counter = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL, related_name="services")

    def __str__(self):
        return self.name

class Booking(models.Model):
    STATUSES = [
        ("booked", "Booked"), ("checked_in", "Checked in"), ("serving", "Serving"),
        ("served", "Served"), ("no_show", "No show"), ("cancelled", "Cancelled"),
    ]
    service = models.ForeignKey(Service, null=True, blank=True, on_delete=models.SET_NULL, related_name="bookings")
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="bookings")
    booking_date = models.DateField()
    slot_time = models.CharField(max_length=5)
    token_number = models.PositiveIntegerField()
    status = models.CharField(max_length=15, choices=STATUSES, default="booked")
    fee_charged = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    service_name = models.CharField(max_length=180)
    service_department = models.CharField(max_length=80)
    visitor_name = models.CharField(max_length=120)
    visitor_phone = models.CharField(max_length=20)
    notes = models.TextField(blank=True)
    booked_at = models.DateTimeField(auto_now_add=True)
    served_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["service", "booking_date", "token_number"], name="unique_service_day_token")
        ]
        ordering = ["token_number"]

    def __str__(self):
        return f"{self.service_name} #{self.token_number}"
