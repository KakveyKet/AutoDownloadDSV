from django.db import models
from django.contrib.auth.models import AbstractUser
from django.conf import settings
from django.utils import timezone
import os

class User(AbstractUser):
    # AbstractUser already has: username, email, password, etc.
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)


class Forwarder(models.Model):
    name = models.CharField(max_length=255, unique=True)

    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name="forwarders_created",
    )
    updated_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name="forwarders_updated",
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.name


def fcr_upload_path(instance, filename):
    # created_at is None before first save, so use timezone.now()
    dt = timezone.localtime(timezone.now())
    safe_name = os.path.basename(filename)

    return f"fcr/{dt:%Y-%m-%d}/{safe_name}"


uploaded_by = models.ForeignKey(
    settings.AUTH_USER_MODEL,
    on_delete=models.CASCADE,
    related_name="fcr_uploads"
)


class ForwarderCargoReceipt(models.Model):
    forwarder = models.ForeignKey(
    "Forwarder",
    null=True,
    blank=True,
    on_delete=models.SET_NULL,
    related_name="fcrs",
    )


    file = models.FileField(upload_to=fcr_upload_path)

    uploaded_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name="fcr_uploaded",
    )

    inv_numbers = models.JSONField(null=True, blank=True, default=list)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"FCR #{self.id} - {self.forwarder.name}"


class DsvForwarderList(models.Model):
    invoice_no = models.CharField(
        max_length=50,
        verbose_name="Invoice Number"
    )

    country = models.CharField(
        max_length=100,
        verbose_name="Destination Country"
    )

    forwarder = models.CharField(
        max_length=100,
        verbose_name="Forwarder"
    )

    fcr_number = models.CharField(
        max_length=100,
        verbose_name="FCR Number"
    )

    # ✅ Who uploaded this record
    uploaded_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="dsv_forwarder_uploads"
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    updated_at = models.DateTimeField(
        auto_now=True
    )

    class Meta:
        db_table = "dsv_forwarder_list"
        ordering = ["-id"]

    def __str__(self):
        return f"{self.invoice_no} - {self.fcr_number}"
    
    
class InvoiceFcr(models.Model):
    # upload file
    file = models.FileField(upload_to="invoice_fcr/", null=True, blank=True)
    file_name = models.CharField(max_length=255, blank=True, default="")

    # optional extra fields (add if you want)
    invoice_no = models.CharField(max_length=50, blank=True, default="")
    country = models.CharField(max_length=100, blank=True, default="")
    forwarder = models.CharField(max_length=100, blank=True, default="")
    fcr_number = models.CharField(max_length=100, blank=True, default="")

    uploaded_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="invoice_fcr_uploads",
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "invoice_fcr"
        ordering = ["-id"]

    def save(self, *args, **kwargs):
        # auto store file_name
        if self.file and not self.file_name:
            try:
                self.file_name = self.file.name.split("/")[-1]
            except Exception:
                pass
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.invoice_no or self.file_name or self.id}"