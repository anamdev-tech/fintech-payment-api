from rest_framework import serializers
from django.contrib.auth.models import User
from .models import Wallet, Transaction

class UserRegistrationSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=6)

    class Meta:
        model = User
        fields = ['username', 'email', 'password']

    def create(self, validated_data):
        return User.objects.create_user(**validated_data)

class WalletSerializer(serializers.ModelSerializer):
    username = serializers.CharField(source='user.username', read_only=True)

    class Meta:
        model = Wallet
        fields = ['username', 'balance', 'currency', 'updated_at']

class TransferSerializer(serializers.Serializer):
    receiver_username = serializers.CharField(max_length=150)
    amount = serializers.DecimalField(max_digits=12, decimal_places=2)
    reference_id = serializers.CharField(max_length=100)

class TransactionSerializer(serializers.ModelSerializer):
    sender = serializers.CharField(source='sender.user.username', read_only=True)
    receiver = serializers.CharField(source='receiver.user.username', read_only=True)

    class Meta:
        model = Transaction
        fields = ['id', 'reference_id', 'sender', 'receiver', 'amount', 'transaction_type', 'status', 'timestamp']