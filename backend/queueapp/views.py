from datetime import date, datetime, timedelta
from django.db import transaction, IntegrityError
from django.db.models import Count, Sum
from django.utils import timezone
from rest_framework import viewsets, status, generics
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.decorators import action
from rest_framework_simplejwt.tokens import RefreshToken
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import SearchFilter, OrderingFilter
from .models import User, Service, Booking
from .serializers import ServiceSerializer, RegisterSerializer, ProfileSerializer, BookingSerializer
from .permissions import IsStaffMember

SLOT_TIMES = ["09:00", "10:00", "11:00", "12:00", "14:00", "15:00", "16:00", "17:00"]
ACTIVE_CAPACITY_STATUSES = ["booked", "checked_in", "serving", "served", "no_show"]

class ServiceViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = ServiceSerializer
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ["category", "department", "mode", "is_priority"]
    search_fields = ["name", "department"]
    ordering_fields = ["fee", "rating", "name"]
    pagination_class = __import__("rest_framework.pagination", fromlist=["PageNumberPagination"]).PageNumberPagination
    def get_queryset(self):
        qs = Service.objects.all().order_by("id")
        if self.request.user.is_authenticated:
            return qs
        return qs.filter(is_priority=False)
    def retrieve(self, request, *args, **kwargs):
        obj = self.get_object()
        if obj.is_priority and not request.user.is_authenticated:
            return Response({"detail": "Not found."}, status=404)
        return Response(self.get_serializer(obj).data)

class DepartmentListView(APIView):
    permission_classes = [AllowAny]
    def get(self, request):
        return Response(list(Service.objects.values_list("department", flat=True).distinct().order_by("department")))

class RegisterView(generics.CreateAPIView):
    permission_classes = [AllowAny]
    serializer_class = RegisterSerializer
    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response({"message": "Account created!"}, status=201)

class LoginView(APIView):
    permission_classes = [AllowAny]
    def post(self, request):
        from django.contrib.auth import authenticate
        user = authenticate(username=request.data.get("username"), password=request.data.get("password"))
        if not user:
            return Response({"detail": "No active account found with the given credentials"}, status=401)
        refresh = RefreshToken.for_user(user)
        return Response({"access": str(refresh.access_token), "refresh": str(refresh), "user": ProfileSerializer(user).data})

class LogoutView(APIView):
    permission_classes = [IsAuthenticated]
    def post(self, request):
        token = request.data.get("refresh")
        if token:
            try: RefreshToken(token).blacklist()
            except Exception: pass
        return Response(status=205)

class ProfileView(generics.RetrieveAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = ProfileSerializer
    def get_object(self): return self.request.user

class AvailabilityView(APIView):
    permission_classes = [AllowAny]
    def get(self, request, service_id):
        try: day = date.fromisoformat(request.query_params.get("date", ""))
        except ValueError: return Response({"detail": "A valid date is required."}, status=400)
        service = Service.objects.filter(pk=service_id).first()
        if not service: return Response({"detail": "Not found."}, status=404)
        if service.is_priority and not request.user.is_authenticated:
            return Response({"detail": "Not found."}, status=404)
        rows = []
        for slot in SLOT_TIMES:
            used = Booking.objects.filter(service=service, booking_date=day, slot_time=slot).exclude(status__in=["cancelled"]).count()
            rows.append({"slot_time": slot, "booked": used, "capacity": service.capacity_per_slot,
                         "remaining": max(0, service.capacity_per_slot-used), "is_full": used >= service.capacity_per_slot})
        return Response(rows)

class BookingViewSet(viewsets.ModelViewSet):
    serializer_class = BookingSerializer
    permission_classes = [IsAuthenticated]
    http_method_names = ["get", "post", "delete", "head", "options"]
    def get_queryset(self): return Booking.objects.filter(user=self.request.user).select_related("service")
    def create(self, request, *args, **kwargs):
        service_id = request.data.get("service_id")
        try:
            day = date.fromisoformat(request.data.get("booking_date", ""))
            slot = request.data.get("slot_time")
            if day < date.today(): return Response({"booking_date": ["Past dates are not allowed."]}, status=400)
            if slot not in SLOT_TIMES: return Response({"slot_time": ["Choose a valid time slot."]}, status=400)
            service = Service.objects.get(pk=service_id)
            if service.is_priority and not request.user.is_authenticated: return Response({"detail": "Not found."}, status=404)
            with transaction.atomic():
                # PostgreSQL enforces this row lock. SQLite is suitable for local single-user development only.
                service = Service.objects.select_for_update().get(pk=service_id)
                existing = Booking.objects.filter(service=service, user=request.user, booking_date=day, slot_time=slot).exclude(status="cancelled")
                if existing.exists(): return Response({"detail": "You already booked this slot."}, status=400)
                used = Booking.objects.filter(service=service, booking_date=day, slot_time=slot).exclude(status="cancelled").count()
                if used >= service.capacity_per_slot:
                    return Response({"detail": "This slot just became full. Please choose another slot."}, status=409)
                max_token = Booking.objects.filter(service=service, booking_date=day).order_by("-token_number").values_list("token_number", flat=True).first() or 0
                booking = Booking.objects.create(service=service, user=request.user, booking_date=day, slot_time=slot,
                    token_number=max_token+1, fee_charged=service.fee, service_name=service.name,
                    service_department=service.department, visitor_name=request.data.get("visitor_name", request.user.username),
                    visitor_phone=request.data.get("visitor_phone", ""), notes=request.data.get("notes", ""))
            return Response(self.get_serializer(booking).data, status=201)
        except Service.DoesNotExist: return Response({"service_id": ["Service not found."]}, status=400)
        except (ValueError, TypeError): return Response({"detail": "Invalid booking data."}, status=400)
        except IntegrityError: return Response({"detail": "Booking conflict. Please retry."}, status=409)
    def destroy(self, request, *args, **kwargs):
        booking = self.get_object()
        if booking.status != "booked": return Response({"detail": "Only bookings not yet called can be cancelled."}, status=400)
        booking.status = "cancelled"; booking.save(update_fields=["status"])
        return Response(status=204)

class CounterServicesView(APIView):
    permission_classes = [IsAuthenticated, IsStaffMember]
    def get(self, request):
        qs = Service.objects.filter(counter=request.user)
        data = ServiceSerializer(qs, many=True).data
        for row in data: row["image_url"] = row.pop("imageUrl")
        return Response(data)

class CounterQueueView(APIView):
    permission_classes = [IsAuthenticated, IsStaffMember]
    def get(self, request):
        day = request.query_params.get("date", date.today().isoformat())
        qs = Booking.objects.filter(service__counter=request.user, booking_date=day).exclude(status__in=["cancelled","no_show"]).order_by("token_number")
        return Response(BookingSerializer(qs, many=True).data)

class AdvanceBookingView(APIView):
    permission_classes = [IsAuthenticated, IsStaffMember]
    def post(self, request, booking_id):
        booking = Booking.objects.filter(pk=booking_id, service__counter=request.user).first()
        if not booking: return Response({"detail":"Not found."}, status=404)
        if booking.status == "booked": booking.status = "checked_in"
        elif booking.status == "checked_in":
            if Booking.objects.filter(service=booking.service, booking_date=booking.booking_date, status="serving").exists():
                return Response({"detail":"Finish the current token before calling another."}, status=400)
            booking.status = "serving"
        elif booking.status == "serving":
            booking.status = "served"; booking.served_at = timezone.now()
        else: return Response({"detail":"This booking cannot move forward."}, status=400)
        booking.save()
        return Response(BookingSerializer(booking).data)

class NoShowView(APIView):
    permission_classes = [IsAuthenticated, IsStaffMember]
    def post(self, request, booking_id):
        booking = Booking.objects.filter(pk=booking_id, service__counter=request.user).first()
        if not booking: return Response({"detail":"Not found."}, status=404)
        if booking.status not in ["booked", "checked_in"]:
            return Response({"detail":"This booking cannot be marked no-show."}, status=400)
        booking.status = "no_show"; booking.save(update_fields=["status"])
        return Response(BookingSerializer(booking).data)

class DashboardView(APIView):
    permission_classes = [IsAuthenticated, IsStaffMember]
    def get(self, request):
        day = request.query_params.get("date", date.today().isoformat())
        qs = Booking.objects.filter(service__counter=request.user, booking_date=day)
        counts = {key: qs.filter(status=key).count() for key, _ in Booking.STATUSES}
        last7 = []
        for i in range(6, -1, -1):
            d = date.fromisoformat(day) - timedelta(days=i)
            day_qs = Booking.objects.filter(service__counter=request.user, booking_date=d)
            last7.append({"date": d.isoformat(), "booked": day_qs.count(), "served": day_qs.filter(status="served").count()})
        revenue = qs.filter(status="served").aggregate(total=Sum("fee_charged"))["total"] or 0
        return Response({"total_bookings": qs.count(), "served": counts["served"], "waiting": counts["booked"]+counts["checked_in"],
            "serving": counts["serving"], "no_show": counts["no_show"], "cancelled": counts["cancelled"],
            "revenue_today": str(revenue), "status_breakdown": counts, "last_seven_days": last7})
