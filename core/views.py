from rest_framework import viewsets, permissions
from .models import Forwarder, ForwarderCargoReceipt, InvoiceFcr
from .serializers import ForwarderSerializer, ForwarderCargoReceiptSerializer, UserSerializer, DsvForwarderList, InvoiceFcrSerializer
from .pagination import LargePagination, StandardPagination
from .utils.pdf_extract import extract_invoice_numbers
from django.contrib.auth import get_user_model
from rest_framework import viewsets, permissions, filters

from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from django.db.models import Q




class ForwarderViewSet(viewsets.ModelViewSet):
    queryset = Forwarder.objects.all().order_by("-id")
    serializer_class = ForwarderSerializer
    permission_classes = [permissions.IsAuthenticated]
    pagination_class = LargePagination 

   
    filter_backends = [filters.OrderingFilter, filters.SearchFilter]

    ordering_fields = ["id", "name", "created_at", "updated_at"]

    ordering = ["-id"]

    search_fields = ["name"]

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user, updated_by=self.request.user)

    def perform_update(self, serializer):
        serializer.save(updated_by=self.request.user)


class ForwarderCargoReceiptViewSet(viewsets.ModelViewSet):
    queryset = ForwarderCargoReceipt.objects.all().order_by("-id")
    serializer_class = ForwarderCargoReceiptSerializer
    permission_classes = [IsAuthenticated]
    pagination_class = StandardPagination

    # ✅ ordering + search
    filter_backends = [filters.OrderingFilter, filters.SearchFilter]
    ordering_fields = ["id", "created_at"]
    ordering = ["-id"]

    # ✅ SearchFilter works only on "normal" text-like fields
    # Add fields that exist on your model / serializer
    search_fields = [
        "file_name",                 # if you have file_name field
        "file",                      # file path (FileField)
        "uploaded_by__username",
        "uploaded_by__email",
    ]

    def get_queryset(self):
        qs = super().get_queryset()

     
        date_from = self.request.query_params.get("from")
        date_to = self.request.query_params.get("to")

        if date_from:
            qs = qs.filter(created_at__date__gte=date_from)
        if date_to:
            qs = qs.filter(created_at__date__lte=date_to)

        inv = (self.request.query_params.get("inv") or "").strip()
        if inv:
            # Works great on PostgreSQL JSONField:
            # inv_numbers = ["INV1","INV2"]  -> contains "INV1"
            try:
                qs = qs.filter(inv_numbers__contains=[inv])
            except Exception:
                # Fallback (less perfect) for DBs that don't support contains well
                # This checks JSON text representation.
                qs = qs.filter(Q(inv_numbers__icontains=inv))

        return qs

    def perform_create(self, serializer):
        obj = serializer.save(uploaded_by=self.request.user)

        if obj.file:
            inv_list = extract_invoice_numbers(obj.file.path)
            obj.inv_numbers = inv_list
            obj.save(update_fields=["inv_numbers"])

    @action(detail=True, methods=["get"], url_path="extract-inv")
    def extract_inv(self, request, pk=None):
        obj = self.get_object()

        if not obj.file:
            return Response({"error": "No file found"}, status=status.HTTP_400_BAD_REQUEST)

        inv_list = extract_invoice_numbers(obj.file.path)
        obj.inv_numbers = inv_list
        obj.save(update_fields=["inv_numbers"])

        return Response({"inv_numbers": inv_list, "count": len(inv_list)})
User = get_user_model()

class UserViewSet(viewsets.ModelViewSet):
    queryset = User.objects.all().order_by("-id")
    serializer_class = UserSerializer
    permission_classes = [permissions.IsAdminUser]  # ✅ admin only
    pagination_class = StandardPagination
    filter_backends = [filters.SearchFilter]
    search_fields = ["username", "email"]
    
class DsvForwarderListViewSet(viewsets.ModelViewSet):
    queryset = DsvForwarderList.objects.all().order_by("-id")
    serializer_class = DsvForwarderList
    permission_classes = [permissions.IsAuthenticated]
    pagination_class = StandardPagination
    filter_backends = [filters.SearchFilter]
    search_fields = ["invoice_no", "forwarder__name"]
    
    
class InvoiceFcrViewSet(viewsets.ModelViewSet):
    queryset = InvoiceFcr.objects.all().order_by("-id")
    serializer_class = InvoiceFcrSerializer
    permission_classes = [IsAuthenticated]
    pagination_class = StandardPagination

    # ✅ search support: ?search=abc
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ["file_name", "invoice_no", "fcr_number", "forwarder", "uploaded_by__username"]
    ordering_fields = ["id", "created_at", "updated_at", "file_name"]
    ordering = ["-id"]

    def get_queryset(self):
        qs = super().get_queryset()

        # ✅ date filter: ?from=2026-02-01&to=2026-02-02
        date_from = self.request.query_params.get("from")
        date_to = self.request.query_params.get("to")

        if date_from:
            qs = qs.filter(created_at__date__gte=date_from)
        if date_to:
            qs = qs.filter(created_at__date__lte=date_to)

        return qs

    def perform_create(self, serializer):
        # ✅ attach uploader automatically
        serializer.save(uploaded_by=self.request.user)