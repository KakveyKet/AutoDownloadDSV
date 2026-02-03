from django.contrib.auth import authenticate, login, logout
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework import status
from django.middleware.csrf import get_token

class LoginView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        username = request.data.get("username")
        password = request.data.get("password")

        if not username or not password:
            return Response({"error": "Username and password required"}, status=400)

        user = authenticate(username=username, password=password)
        if not user:
            return Response({"error": "Invalid credentials"}, status=401)

        login(request, user)

        return Response({
            "message": "Login successful",
            "user": {"id": user.id, "username": user.username, "email": user.email},
        })


class LogoutView(APIView):
    def post(self, request):
        logout(request)
        return Response({"message": "Logged out successfully"})


class MeView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        u = request.user
        return Response({
        "id": u.id,
        "username": u.username,
        "email": u.email,
        "role": "admin" if u.is_staff else "user"
    })


    def put(self, request):
        u = request.user
        username = request.data.get("username", "").strip()
        email = request.data.get("email", "").strip()

        if not username:
            return Response({"error": "Username is required"}, status=400)

        # Check duplicate username (exclude self)
        if u.__class__.objects.exclude(id=u.id).filter(username=username).exists():
            return Response({"error": "Username already exists"}, status=400)

        # Optional: validate email uniqueness if you want
        # if email and u.__class__.objects.exclude(id=u.id).filter(email=email).exists():
        #     return Response({"error": "Email already exists"}, status=400)

        u.username = username
        u.email = email
        u.save(update_fields=["username", "email"])

        return Response({"message": "Profile updated", "user": {"id": u.id, "username": u.username, "email": u.email}})


class ChangePasswordView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        u = request.user
        old_password = request.data.get("old_password")
        new_password = request.data.get("new_password")

        if not old_password or not new_password:
            return Response({"error": "Old password and new password are required"}, status=400)

        if not u.check_password(old_password):
            return Response({"error": "Old password is incorrect"}, status=400)

        if len(new_password) < 6:
            return Response({"error": "New password must be at least 6 characters"}, status=400)

        u.set_password(new_password)
        u.save()

        # Keep session logged in after password change
        login(request, u)

        return Response({"message": "Password changed successfully"})


class CsrfView(APIView):
    permission_classes = [AllowAny]

    def get(self, request):
        return Response({"csrftoken": get_token(request)})