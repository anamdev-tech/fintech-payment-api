from django.db import transaction
from django.core.exceptions import ValidationError
from .models import Wallet, Transaction
from decimal import Decimal

def transfer_funds(sender_user, receiver_username, amount, reference_id):
    # ১. Idempotency চেক: এই রেফারেন্স আইডি দিয়ে আগে ট্রানজেকশন হয়েছে কি না
    if Transaction.objects.filter(reference_id=reference_id).exists():
        raise ValidationError("Duplicate transaction detected.")

    amount = Decimal(str(amount))
    if amount <= 0:
        raise ValidationError("Transfer amount must be greater than zero.")

    # ২. Atomic Transaction শুরু (হয় পুরোটা সফল হবে, নাহয় পুরোটাই বাতিল হবে)
    with transaction.atomic():
        # ডেটাবেস রো লক করা হচ্ছে যাতে একই সাথে অন্য রিকোয়েস্ট ব্যালেন্স পরিবর্তন করতে না পারে
        sender_wallet = Wallet.objects.select_for_update().get(user=sender_user)
        
        try:
            receiver_wallet = Wallet.objects.select_for_update().get(user__username=receiver_username)
        except Wallet.DoesNotExist:
            raise ValidationError("Receiver wallet does not exist.")

        if sender_wallet == receiver_wallet:
            raise ValidationError("Cannot transfer money to your own wallet.")

        if sender_wallet.balance < amount:
            raise ValidationError("Insufficient balance.")

        # ৩. ব্যালেন্স আপডেট
        sender_wallet.balance -= amount
        receiver_wallet.balance += amount
        sender_wallet.save()
        receiver_wallet.save()

        # ৪. ট্রানজেকশন রেকর্ড তৈরি
        tx = Transaction.objects.create(
            reference_id=reference_id,
            sender=sender_wallet,
            receiver=receiver_wallet,
            amount=amount,
            transaction_type='TRANSFER',
            status='COMPLETED'
        )