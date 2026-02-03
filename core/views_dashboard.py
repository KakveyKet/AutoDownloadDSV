from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.contrib.auth import get_user_model

from .models import Forwarder, ForwarderCargoReceipt


class DashboardSummaryAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        User = get_user_model()

        total_users = User.objects.count()
        total_forwarders = Forwarder.objects.count()
        total_fcr = ForwarderCargoReceipt.objects.count()

        # inv_numbers is JSONField(list) => sum len(list)
        total_inv_numbers = 0
        for inv_list in ForwarderCargoReceipt.objects.values_list("inv_numbers", flat=True):
            if isinstance(inv_list, list):
                total_inv_numbers += len(inv_list)

        avg_inv_per_fcr = round((total_inv_numbers / total_fcr), 2) if total_fcr else 0

        return Response({
            "total_users": total_users,
            "total_forwarders": total_forwarders,
            "total_fcr": total_fcr,
            "avg_inv_per_fcr": avg_inv_per_fcr,         
            "total_inv_numbers": total_inv_numbers,     # (optional, useful)
        })
