from django.contrib.auth import get_user_model
from rest_framework import serializers
from .models import Forwarder, ForwarderCargoReceipt, DsvForwarderList, InvoiceFcr

User = get_user_model()

class UserSerializer(serializers.ModelSerializer):
    role = serializers.SerializerMethodField(read_only=True)

    # allow admin to set role when creating/updating
    set_role = serializers.ChoiceField(
        choices=["admin", "user"],
        write_only=True,
        required=False
    )

    password = serializers.CharField(write_only=True, required=False, min_length=6)

    class Meta:
        model = User
        fields = ["id", "username", "email", "role", "set_role", "password", "date_joined"]
        read_only_fields = ["id", "role", "date_joined"]

    def get_role(self, obj):
        return "admin" if obj.is_staff else "user"

    def _apply_role(self, user, set_role):
        if set_role == "admin":
            user.is_staff = True
        elif set_role == "user":
            user.is_staff = False

    def create(self, validated_data):
        password = validated_data.pop("password", None)
        set_role = validated_data.pop("set_role", "user")

        user = User(**validated_data)
        user.set_password(password or "12345678")  # optional default

        self._apply_role(user, set_role)

        user.save()
        return user

    def update(self, instance, validated_data):
        password = validated_data.pop("password", None)
        set_role = validated_data.pop("set_role", None)

        for attr, value in validated_data.items():
            setattr(instance, attr, value)

        if password:
            instance.set_password(password)

        if set_role is not None:
            self._apply_role(instance, set_role)

        instance.save()
        return instance
    
class ForwarderSerializer(serializers.ModelSerializer):
    created_by = UserSerializer(read_only=True)
    updated_by = UserSerializer(read_only=True)
    created_by_username = serializers.CharField(
        source="created_by.username",
        read_only=True
    )

    updated_by_username = serializers.CharField(
        source="updated_by.username",
        read_only=True
    )
    class Meta:
        model = Forwarder
        fields = [
            "id",
            "name",

            "created_by",
            "updated_by",

            "created_by_username",  
            "updated_by_username",   

            "created_at",
            "updated_at",
        ]
        read_only_fields = [
            "created_by",
            "updated_by",
            "created_at",
            "updated_at",
        ]

class ForwarderCargoReceiptSerializer(serializers.ModelSerializer):
    uploaded_by_username = serializers.CharField(
        source="uploaded_by.username",
        read_only=True
    )
    file_name = serializers.SerializerMethodField(read_only=True)

    class Meta:
        model = ForwarderCargoReceipt
        fields = [
            "id",
            "file",
            "file_name",
            "uploaded_by",
            "uploaded_by_username",
            "created_at",
            "inv_numbers",
        ]
        read_only_fields = ["uploaded_by", "created_at"]

    def get_file_name(self, obj):
        return obj.file.name.split("/")[-1] if obj.file else ""
    
    
class DsvForwarderListSerializer(serializers.ModelSerializer):
    uploaded_by_username = serializers.CharField(
        source="uploaded_by.username",
        read_only=True
    )

    class Meta:
        model = DsvForwarderList
        fields = "__all__"


class InvoiceFcrSerializer(serializers.ModelSerializer):
    uploaded_by_username = serializers.SerializerMethodField()

    class Meta:
        model = InvoiceFcr
        fields = [
            "id",
            "file",
            "file_name",
            "invoice_no",
            "country",
            "forwarder",
            "fcr_number",
            "uploaded_by",
            "uploaded_by_username",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "uploaded_by", "uploaded_by_username", "created_at", "updated_at"]

    def get_uploaded_by_username(self, obj):
        return getattr(obj.uploaded_by, "username", None) if obj.uploaded_by else None
    
