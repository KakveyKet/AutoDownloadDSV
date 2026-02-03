from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import ForwarderViewSet, ForwarderCargoReceiptViewSet, UserViewSet, InvoiceFcrViewSet
from .auth_views import LoginView, LogoutView, MeView, ChangePasswordView , CsrfView
from .views_dashboard import DashboardSummaryAPIView

router = DefaultRouter()
router.register(r"forwarders", ForwarderViewSet, basename="forwarder")
router.register(r"fcr", ForwarderCargoReceiptViewSet, basename="fcr")
router.register(r"users", UserViewSet, basename="users")
router.register(r"invoice-fcr", InvoiceFcrViewSet, basename="invoice-fcr")


urlpatterns = [
    path("auth/csrf/", CsrfView.as_view()),
    path("auth/login/", LoginView.as_view()),
    path("auth/logout/", LogoutView.as_view()),
    path("auth/me/", MeView.as_view()),
    path("auth/change-password/", ChangePasswordView.as_view()),
    path("dashboard/summary/", DashboardSummaryAPIView.as_view(), name="dashboard-summary"),
    path("", include(router.urls)),
]
