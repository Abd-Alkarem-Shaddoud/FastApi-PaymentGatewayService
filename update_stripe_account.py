import stripe
from src.infrastructure.general.settings import settings

stripe.api_key = settings.STRIPE_SECRET_KEY
account_id = "acct_1TKBJfE7l38aCbA8" # استخدم معرف الحساب الأخير

# قائمة بأرقام الهواتف الاختبارية المقترحة
test_phone_numbers = [
    "2015550123",
    "8888675309"
]

for number in test_phone_numbers:
    try:
        updated = stripe.Account.modify(
            account_id,
            individual={"phone": number}
        )
        print(f"✅ تم تحديث رقم الهاتف بنجاح إلى: {number}")
        print(f"   حالة التحويلات: {updated.capabilities.get('transfers')}")
        print(f"   المتطلبات المعلقة: {updated.requirements.currently_due}")
        break # نتوقف عند أول رقم ينجح
    except Exception as e:
        print(f"❌ فشل تحديث الرقم إلى {number}: {e}")