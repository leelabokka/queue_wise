from django.contrib import admin
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from queueapp.views import ServiceViewSet, DepartmentListView, RegisterView, LoginView, LogoutView, ProfileView, BookingViewSet, AvailabilityView, CounterServicesView, CounterQueueView, AdvanceBookingView, NoShowView, DashboardView

router = DefaultRouter()
router.register("services", ServiceViewSet, basename="service")
router.register("bookings", BookingViewSet, basename="booking")

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/", include(router.urls)),
    path("api/departments/", DepartmentListView.as_view()),
    path("api/users/register/", RegisterView.as_view()),
    path("api/users/login/", LoginView.as_view()),
    path("api/users/logout/", LogoutView.as_view()),
    path("api/users/profile/", ProfileView.as_view()),
    path("api/services/<int:service_id>/availability/", AvailabilityView.as_view()),
    path("api/counter/services/", CounterServicesView.as_view()),
    path("api/counter/queue/", CounterQueueView.as_view()),
    path("api/counter/bookings/<int:booking_id>/advance/", AdvanceBookingView.as_view()),
    path("api/counter/bookings/<int:booking_id>/no-show/", NoShowView.as_view()),
    path("api/counter/dashboard/", DashboardView.as_view()),
]
