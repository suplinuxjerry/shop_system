from decimal import Decimal

from shop.domain.exceptions import PaymentError


class FakePaymentGateway:
    """
    假支付网关。

    真实项目中，这里会调用第三方支付 API。
    """

    def pay(self, order_id: str, amount: Decimal) -> None:
        if amount <= Decimal("0.00"):
            raise PaymentError("支付金额必须大于 0")

        # demo 中默认支付成功
        return None
