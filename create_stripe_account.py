import stripe
import time
from src.infrastructure.general.settings import settings

stripe.api_key = settings.STRIPE_SECRET_KEY

current_time = int(time.time())



account = stripe.Account.create(
    type="custom",
    country="US",
    email="complete.seller@example.com",
    capabilities={
        "transfers": {"requested": True},
        "card_payments": {"requested": True},
    },
    business_type="individual",
    individual={
        "first_name": "Jane",
        "last_name": "Doe",
        "dob": {"day": 1, "month": 1, "year": 1901},
        "id_number": "000000000",
        "address": {
            "line1": "address_full_match",
            "city": "Lincoln",
            "state": "NE",
            "postal_code": "68508",
            "country": "US"
        },
        "email": "jane.doe@example.com",
        "phone": "5555555555",
        "verification": {
            "document": {
                "front": "file_identity_document_success"
            }
        }
    },
    business_profile={
        "mcc": "5734",
        "url": "https://example-shop.com",
    },
    tos_acceptance={
        "date": current_time,
        "ip": "127.0.0.1",
    },
)

print(f"✅ تم إنشاء الحساب. المعرف: {account.id}")

# إضافة حساب بنكي خارجي (أمريكي)
print("🏦 جاري إضافة حساب بنكي خارجي...")
bank_account = stripe.Account.create_external_account(
    account.id,
    external_account={
        "object": "bank_account",
        "country": "US",
        "currency": "usd",
        "routing_number": "110000000",
        "account_number": "000123456789",
    },
)
print(f"✅ تم إضافة الحساب البنكي. المعرف: {bank_account.id}")

# التحقق من حالة القدرات
account = stripe.Account.retrieve(account.id)
print(f"\n📊 حالة التحويلات النهائية: {account.capabilities.get('transfers')}")
print(f"📋 المتطلبات المعلقة: {account.requirements.currently_due}")


#acct_1TKBJfE7l38aCbA8