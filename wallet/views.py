from rest_framework import generics, status, views
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, AllowAny
from django.core.exceptions import ValidationError
from .models import Wallet, Transaction
from .serializers import (
    UserRegistrationSerializer, 
    WalletSerializer, 
    TransferSerializer, 
    TransactionSerializer
)
from .services import transfer_funds

# ১. ইউজার রেজিস্ট্রেশন API
class RegisterView(generics.CreateAPIView):
    serializer_class = UserRegistrationSerializer
    permission_classes = [AllowAny]

# ২. নিজের ওয়ালেট ব্যালেন্স দেখার API
class WalletDetailView(generics.RetrieveAPIView):
    serializer_class = WalletSerializer
    permission_classes = [IsAuthenticated]

    def get_object(self):
        return self.request.user.wallet

# ৩. টাকা পাঠানোর (P2P Transfer) API
class TransferView(views.APIView):
    permission_classes = [IsAuthenticated]
    serializer_class = TransferSerializer

    def post(self, request):
        serializer = TransferSerializer(data=request.data)
        if serializer.is_valid():
            try:
                tx = transfer_funds(
                    sender_user=request.user,
                    receiver_username=serializer.validated_data['receiver_username'],
                    amount=serializer.validated_data['amount'],
                    reference_id=serializer.validated_data['reference_id']
                )
                return Response(TransactionSerializer(tx).data, status=status.HTTP_201_CREATED)
            except ValidationError as e:
                return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

# ৪. ট্রানজেকশন হিস্ট্রি দেখার API
class TransactionHistoryView(generics.ListAPIView):
    serializer_class = TransactionSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        user_wallet = self.request.user.wallet
        return (Transaction.objects.filter(sender=user_wallet) | 
                Transaction.objects.filter(receiver=user_wallet)).order_by('-timestamp')