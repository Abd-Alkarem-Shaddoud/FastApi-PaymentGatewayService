# Payment Gateway Service

A robust, clean-architecture payment orchestration service built with FastAPI, SQLAlchemy, and Stripe, with built-in extensibility for SyriatelCash and ShamCash. It unifies global card processing (Stripe Connect) with Syrian local wallets under a single Strategy Pattern interface, handling payment creation, idempotency, webhook processing, and active verification—making it ideal for platforms operating in Syria and internationally.

---

## 🚀 Features

- ✅ Multiple Payment Providers – Stripe, SyriatelCash, ShamCash (easily extendable).
- ✅ Idempotency – Prevents duplicate payment processing using idempotency keys.
- ✅ Webhook Handling – Stripe webhook for automatic status updates (`payment_intent.succeeded`).
- ✅ Active Verification – Manual verification for SyriatelCash transactions.
- ✅ Clean Architecture – Separated domain, application, infrastructure, and API layers.
- ✅ Strategy Design Pattern – Each payment method encapsulates its own logic.
- ✅ Dependency Injection – FastAPI's `Depends` for loose coupling.
- ✅ PostgreSQL JSON Fields – Stores dynamic sender/beneficiary data.
- ✅ Pydantic v2 – Request/response validation and serialization.
- ✅ UTC Timestamps – All times stored in UTC.

---

## 🛠️ Tech Stack

| Layer             | Technology                                                 |
| ----------------- | ---------------------------------------------------------- |
| API Framework     | FastAPI                                                    |
| Database          | PostgreSQL + SQLAlchemy (ORM)                              |
| Payment Providers | Stripe, SyriatelCash (custom API), ShamCash (mock)         |
| Background Tasks  | Celery + Redis (config ready, not fully used in core flow) |
| Containerization  | Docker (optional)                                          |
| HTTP Client       | Requests                                                   |
| Environment       | Pydantic Settings                                          |

---

## 🧱 Architecture Overview

The project follows Clean Architecture principles with clear separation of concerns:

```text
┌─────────────────┐
│ API Layer       │ Routers, Dependencies, Schemas (FastAPI)
└────────┬────────┘
         ▼
┌─────────────────┐
│ Application     │ PaymentService, Strategy Interfaces & Implementations
│ Layer           │ (PaymentStrategy, StripeStrategy, etc.)
└────────┬────────┘
         ▼
┌─────────────────┐
│ Domain Layer    │ Payment Entity, PaymentStatus Constants
└────────┬────────┘
         ▼
┌─────────────────┐
│ Infrastructure  │ PaymentRepository, Database Session, Stripe SDK
│ Layer           │ Webhook Handler
└─────────────────┘
```

---

## 📁 Project Structure

```text
.
├── api/
│   ├── dependency/        # Dependency injection (get_payment_service)
│   ├── routers/           # FastAPI routers (payment, webhook)
│   └── schemas/           # Pydantic models (PaymentCreate, PaymentResponse)
├── src/
│   ├── Domain/            # Domain entities (Payment, PaymentStatus)
│   ├── application/
│   │   ├── interfaces/    # Abstract base classes (PaymentStrategy)
│   │   └── services/      # PaymentService, strategies (Stripe, Syriatel, Sham)
│   ├── infrastructure/    # DB connection, Settings, Stripe config
│   └── repository/        # PaymentRepository (CRUD)
├── scripts/               # Utility scripts (e.g., create_stripe_account.py)
├── .env.example
├── requirements.txt
└── README.md
```

---

## 🎯 Design Patterns in Use

### 🔀 Strategy Pattern

All payment providers implement the `PaymentStrategy` interface:

```python
from abc import ABC, abstractmethod
from typing import Dict

class PaymentStrategy(ABC):
    @abstractmethod
    def create_payment(self, data: Dict) -> Dict: ...

    @abstractmethod
    def verify_payment(self, reference: str, **kwargs) -> Dict: ...

    @abstractmethod
    def transfer_to_beneficiary(self, amount, destination, source_tx) -> Dict: ...
```

The `PaymentStrategyFactory` returns the appropriate strategy based on the `method` field.

### 🏭 Factory Pattern

```python
factory = PaymentStrategyFactory()
strategy = factory.get("stripe")  # returns StripeStrategy instance
```

### 💉 Dependency Injection

FastAPI's `Depends` is used to inject `PaymentService` into routers, making testing and maintenance easier.

---

## 🔄 Payment Flows

### 💳 Stripe (with Webhook)

1. Client sends `POST /payments/pay` with `method: stripe`.
2. Backend creates a PaymentIntent via Stripe API and stores the payment with `status = pending`.
3. Backend returns `client_secret` and `id`.
4. Frontend confirms payment using Stripe.js.
5. Stripe sends `payment_intent.succeeded` webhook to `/webhooks/stripe`.
6. Backend updates payment status to `paid`.

### 📱 SyriatelCash (Manual Verification)

1. Client sends `POST /payments/pay` with `method: syriatelcash`.
2. Backend calls Syriatel API to initiate transfer and stores payment with `status = requires_action`.
3. A `billcode` is returned.
4. User completes the transfer manually and obtains a `transaction_no`.
5. Client sends `POST /payments/{id}/verify`.
6. Backend verifies the transaction and updates the status to `paid`.

---

## ⚙️ Environment Variables

Create a `.env` file with the following keys:

```env
# Database
POSTGRES_USER=postgres
POSTGRES_PASS=password
POSTGRES_HOST=localhost
POSTGRES_PORT=5432
POSTGRES_DB=payment_db

# Stripe
STRIPE_SECRET_KEY=sk_test_...
STRIPE_WEBHOOK_SECRET=whsec_...
STRIPE_PLATFORM_ACCOUNT_ID=acct_...

# API Syria (for Syriatel & ShamCash)
API_SYRIA_BASE_URL=https://api.example.com
API_SYRIA_KEY=your_api_key

# Platform accounts
PLATFORM_SHAMCASH_ADDRESS=shamcash_wallet_address
PLATFORM_SYRIATEL_GSM=0999999999
PLATFORM_SYRIATEL_PIN=1234

# Celery (optional)
CELERY_BROKER_URL=redis://localhost:6379/0
CELERY_RESULT_BACKEND=redis://localhost:6379/0
POLLING_INTERVAL=5
```

---

## 🔧 Installation & Setup

### Clone the Repository

```bash
git clone https://github.com/yourusername/payment-gateway.git
cd payment-gateway
```

### Create Virtual Environment & Install Dependencies

```bash
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

### Set Up Environment Variables

```bash
cp .env.example .env
# Edit .env with your actual values
```

### Run Database Migrations

```bash
alembic upgrade head
```

### Start the FastAPI Server

```bash
uvicorn main:app --reload
```

### Run Stripe Webhook Listener (Optional)

```bash
stripe listen --forward-to localhost:8000/webhooks/stripe
```

---

## 📡 API Endpoints

| Method | Endpoint                              | Description                              |
| ------ | ------------------------------------- | ---------------------------------------- |
| POST   | `/payments/pay`                       | Create a new payment                     |
| GET    | `/payments/{id}/status`               | Get current payment status               |
| GET    | `/payments/by-reference/{ref}/status` | Get status by external reference         |
| POST   | `/payments/{id}/verify`               | Verify SyriatelCash transaction manually |
| POST   | `/webhooks/stripe`                    | Stripe webhook endpoint                  |

---

## 📄 Example Request – Create Stripe Payment

```json
POST /payments/pay
{
  "amount": 50.00,
  "currency": "usd",
  "method": "stripe",
  "sender": {
    "type": "user",
    "user_id": 101,
    "identifier": "customer@example.com"
  },
  "beneficiary": {
    "type": "user",
    "user_id": 202,
    "identifier": "acct_1TKBJfE7l38aCbA8"
  },
  "metadata": {
    "order_id": "ORD-123"
  }
}
```

### Example Response

```json
{
  "id": 6,
  "status": "pending",
  "external_reference": "stripe:pi_3TKiwqCrAJQFKP6d0vv7aT1v",
  "method": "stripe",
  "client_secret": "pi_3TKiwqCrAJQFKP6d0vv7aT1v_secret_6c9xCS7QBWWSSJKnIZ0U6viKV"
}
```

---

## 🗄️ Database Schema

### Table: `payments`

| Column             | Type     | Description                                |
| ------------------ | -------- | ------------------------------------------ |
| id                 | Integer  | Primary key                                |
| sender             | JSON     | Sender details (type, user_id, identifier) |
| beneficiary        | JSON     | Beneficiary details                        |
| amount             | Float    | Payment amount                             |
| currency           | String   | Currency code (e.g., USD, SYP)             |
| method             | String   | stripe, syriatelcash, shamcash             |
| status             | String   | pending, paid, requires_action, etc.       |
| external_reference | String   | Provider reference (e.g., stripe:pi_xxx)   |
| idempotency_key    | String   | Prevents duplicate processing              |
| retry_count        | Integer  | Number of retry attempts                   |
| created_at         | DateTime | UTC timestamp                              |

---

## 🧪 Testing & Development Tools

### Stripe CLI Commands

```powershell
# Login to Stripe CLI (first time only)
stripe login

# Forward Stripe webhooks to local server
stripe listen --forward-to localhost:8000/webhooks/stripe

# Trigger a test webhook event manually
stripe trigger payment_intent.succeeded

# Confirm a PaymentIntent
stripe payment_intents confirm pi_3TKiHSCrAJQFKP6d0Toi0Jpw `
  --payment-method pm_card_visa `
  --return-url "https://example.com/return"
```

### Creating a Test Stripe Connected Account

A script is included at `scripts/create_stripe_account.py` that creates a fully verified test connected account ready for transfers.

```python
# Example account ID returned:
acct_1TKBJfE7l38aCbA8
```

---

## 📈 Roadmap

- Add Celery tasks for background polling of Syriatel transactions
- Implement ShamCash full verification flow
- Add more payment providers (e.g., PayPal, Crypto)
- WebSocket support for real-time status updates
- Full test coverage
- Docker Compose for easy local setup

---

## 🤝 Contributing

Contributions are welcome! Please open an issue first to discuss what you would like to change.

1. Fork the Project
2. Create your Feature Branch (`git checkout -b feature/AmazingFeature`)
3. Commit your Changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the Branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

---

## 📄 License

Distributed under the MIT License. See `LICENSE` for more information.

---

## 📧 Author

**Abd-Alkarem_Shaddoud.dev**
📩 [abdalkaremshaddoud@gmail.com](mailto:abdalkaremshaddoud@gmail.com)

🔗 Project Link:
https://github.com/Abd-Alkarem-Shaddoud/FastApi-PaymentGatewayService.git
