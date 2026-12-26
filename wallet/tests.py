from decimal import Decimal
from django.urls import reverse
from django.contrib.auth.models import User
from rest_framework import status
from rest_framework.test import APITestCase
from .models import Wallet, Transaction

class FintechAPITests(APITestCase):

    def setUp(self):
        # টেস্টের জন্য দুটি ইউজার তৈরি (সিগন্যাল দিয়ে অটো ওয়ালেট তৈরি হবে)
        self.user1 = User.objects.create_user(username='alice', password='password123')
        self.user2 = User.objects.create_user(username='bob', password='password123')

        # user1 (alice)-এর ওয়ালেটে প্রাথমিক ব্যালেন্স 500.00 যোগ করা হলো
        self.user1.wallet.balance = Decimal('500.00')
        self.user1.wallet.save()

        # API এন্ডপয়েন্ট URL গুলো নেওয়া হলো
        self.login_url = reverse('token_obtain_pair')
        self.wallet_url = reverse('wallet-detail')
        self.transfer_url = reverse('transfer')
        self.history_url = reverse('transaction-history')

    def authenticate_user(self, username, password='password123'):
        # JWT টোকেন নিয়ে হেডারে সেট করার হেল্পার ফাংশন
        response = self.client.post(self.login_url, {'username': username, 'password': password})
        token = response.data['access']
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {token}')

    def test_auto_wallet_creation_on_registration(self):
        # ১. নতুন ইউজার রেজিস্ট্রেশন করলে অটোমেটিক ওয়ালেট তৈরি হয় কি না
        url = reverse('register')
        data = {'username': 'charlie', 'email': 'charlie@example.com', 'password': 'password123'}
        response = self.client.post(url, data)
        
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertTrue(Wallet.objects.filter(user__username='charlie').exists())

    def test_successful_p2p_fund_transfer(self):
        # ২. সফলভাবে টাকা ট্রান্সফার হলে দুজনের ব্যালেন্স সঠিকভাবে আপডেট হয় কি না
        self.authenticate_user('alice')
        data = {
            'receiver_username': 'bob',
            'amount': '150.00',
            'reference_id': 'tx_unique_001'
        }
        response = self.client.post(self.transfer_url, data)
        
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        
        # ডাটাবেস রিফ্রেশ করে ব্যালেন্স যাচাই
        self.user1.wallet.refresh_from_db()
        self.user2.wallet.refresh_from_db()
        
        self.assertEqual(self.user1.wallet.balance, Decimal('350.00'))
        self.assertEqual(self.user2.wallet.balance, Decimal('150.00'))
        self.assertEqual(Transaction.objects.count(), 1)

    def test_insufficient_balance_transfer_fails(self):
        # ৩. ব্যালেন্সের চেয়ে বেশি টাকা পাঠাতে চাইলে আটকে দেয় কি না
        self.authenticate_user('alice')
        data = {
            'receiver_username': 'bob',
            'amount': '999.00',
            'reference_id': 'tx_unique_002'
        }
        response = self.client.post(self.transfer_url, data)
        
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.user1.wallet.refresh_from_db()
        self.assertEqual(self.user1.wallet.balance, Decimal('500.00'))

    def test_idempotency_prevents_duplicate_transaction(self):
        # ৪. একই reference_id দিয়ে দ্বিতীয়বার রিকোয়েস্ট করলে ডুপ্লিকেট ট্রানজেকশন আটকায় কি না
        self.authenticate_user('alice')
        data = {
            'receiver_username': 'bob',
            'amount': '100.00',
            'reference_id': 'tx_duplicate_key'
        }
        # প্রথমবার সফল হবে
        res1 = self.client.post(self.transfer_url, data)
        self.assertEqual(res1.status_code, status.HTTP_201_CREATED)

        # দ্বিতীয়বার ফেইল হবে
        res2 = self.client.post(self.transfer_url, data)
        self.assertEqual(res2.status_code, status.HTTP_400_BAD_REQUEST)

        # ব্যালেন্স একবারই কাটা হয়েছে কি না তা নিশ্চিত করা
        self.user1.wallet.refresh_from_db()
        self.assertEqual(self.user1.wallet.balance, Decimal('400.00'))

    def test_self_transfer_not_allowed(self):
        # ৫. নিজের অ্যাকাউন্টে নিজে টাকা পাঠানো বন্ধ আছে কি না
        self.authenticate_user('alice')
        data = {
            'receiver_username': 'alice',
            'amount': '50.00',
            'reference_id': 'tx_self_001'
        }
        response = self.client.post(self.transfer_url, data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_unauthenticated_access_rejected(self):
        # ৬. লগইন টোকেন ছাড়া ওয়ালেট ব্যালেন্স দেখা বন্ধ আছে কি না
        response = self.client.get(self.wallet_url)
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)