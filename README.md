# 💳 Fintech Payment & Wallet REST API

A production-ready **Fintech Wallet & P2P Payment API** built with **Django REST Framework (DRF)** and **PostgreSQL**. Engineered with strict financial data integrity, atomic transactions, database row-level locking, and idempotency protection.

🔗 **Live API Documentation (Swagger UI):** https://fintech-payment-api.onrender.com

---

## 🚀 Key Features & Financial Architecture

* **Secure JWT Authentication:** Token-based authentication using `djangorestframework-simplejwt` with access and refresh token rotation.
* **Automated Wallet Provisioning:** Automatically initializes a user wallet upon registration using Django Signals (`post_save`).
* **Atomic Transactions (`transaction.atomic`):** Ensures all-or-nothing execution during fund transfers so funds are never lost or duplicated during unexpected failures.
* **Concurrency & Race Condition Prevention:** Implements database row-level locking (`select_for_update()`) to safely handle simultaneous transfer requests.
* **Idempotency Protection:** Enforces a unique `reference_id` per transaction to prevent duplicate charges caused by network retries.
* **Precision Financial Math:** Uses `DecimalField` instead of floating-point numbers to eliminate rounding errors.
* **Interactive API Docs:** Full OpenAPI 3.0 schema & interactive Swagger UI powered by `drf-spectacular`.

---

## 🛠️ Tech Stack

* **Backend:** Python, Django, Django REST Framework (DRF)
* **Database:** PostgreSQL (Production), SQLite (Local Development)
* **Authentication:** JSON Web Tokens (JWT)
* **Documentation:** Swagger / OpenAPI (`drf-spectacular`)
* **Deployment & Server:** Render, Gunicorn, WhiteNoise

---

## 📡 API Endpoints

| Method | Endpoint | Description | Auth Required |
| :--- | :--- | :--- | :---: |
| `POST` | `/api/v1/register/` | Register a new user & auto-create wallet | ❌ |
| `POST` | `/api/v1/login/` | Obtain JWT access & refresh tokens | ❌ |
| `POST` | `/api/v1/token/refresh/` | Refresh expired access token | ❌ |
| `GET` | `/api/v1/wallet/` | Retrieve authenticated user's wallet balance | ✅ |
| `POST` | `/api/v1/transfer/` | Execute an atomic P2P fund transfer | ✅ |
| `GET` | `/api/v1/transactions/` | View sent and received transaction history | ✅ |
| `GET` | `/api/docs/` | Interactive Swagger UI documentation | ❌ |

---

## 💻 Local Setup & Installation

1. **Clone the repository:**
   ```bash
   git clone https://github.com/anamdev-tech/fintech-payment-api
   cd fintech-payment-api
   ```

2. **Create and activate a virtual environment:**
   ```bash
   python -m venv venv
   # Windows:
   venv\Scripts\activate
   # Mac/Linux:
   source venv/bin/activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Apply database migrations and run the server:**
   ```bash
   python manage.py migrate
   python manage.py runserver
   ```

5. **Explore the API:**
   Open `http://127.0.0` in your browser.

---

## 👨‍💻 Author
**Anam** — Backend & Python/Django Developer  
GitHub: https://github.com/anamdev-tech