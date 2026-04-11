from abc import ABC, abstractmethod
from typing import List, Optional
from src.Domain.models.payment import Payment

class BasePaymentWorker(ABC):
    """
    كلاس مجرد لجميع العمال الخلفيين الذين يتعاملون مع المدفوعات.
    أي Worker (مثل PollingWorker， WebhookHandler) يجب أن يرث من هذا الكلاس.
    """

    @abstractmethod
    def get_pending_payments(self) -> List[Payment]:
        """
        يجلب الدفعات التي تحتاج إلى معالجة (مثل الدفعات ذات الحالة 'pending').
        """
        pass

    @abstractmethod
    def process_payment(self, payment: Payment) -> bool:
        """
        يعالج دفعة واحدة (يتحقق من حالتها، يحدثها، إلخ).
        يعيد True إذا تمت المعالجة بنجاح، False إذا فشلت.
        """
        pass

    def run(self):
        """
        ينفذ المعالجة على جميع الدفعات المعلقة (دورة واحدة).
        يمكن استدعاؤها مرة واحدة أو في حلقة تكرارية.
        """
        payments = self.get_pending_payments()
        for payment in payments:
            if self.process_payment(payment):
                self.on_success(payment)
            else:
                self.on_failure(payment)

    def on_success(self, payment: Payment):
        """
        يتم استدعاؤها عندما تنجح معالجة الدفعة.
        يمكن تخصيصها في المشروع (مثل تحديث حالة الطلب، إرسال إشعار).
        """
        pass

    def on_failure(self, payment: Payment):
        """
        يتم استدعاؤها عندما تفشل معالجة الدفعة.
        يمكن تخصيصها (مثل تسجيل خطأ، إعادة محاولة لاحقاً).
        """
        pass