from decimal import Decimal

from shop.domain.exceptions import ValidationError
from shop.domain.models import OrderLine


def normalize_email(email: str) -> str:
    """
    无状态的纯函数。

    输入 email，输出规范化后的 email。
    不依赖数据库，不修改外部状态。
    """

    return email.strip().lower()


def validate_email(email: str) -> None:
    """
    参数校验函数。

    如果参数不满足函数前提，就抛 ValidationError。
    """

    if "@" not in email:
        raise ValidationError(f"邮箱格式不正确: {email}")


def validate_positive_quantity(quantity: int) -> None:
    """
    数量必须为正数。

    这种逻辑不属于某个具体类的长期状态，所以适合做函数。
    """

    if quantity <= 0:
        raise ValidationError("商品数量必须大于 0")


def calculate_order_total(lines: list[OrderLine]) -> Decimal:
    """
    订单总价计算。

    这是典型的函数：
    - 输入订单行
    - 输出总价
    - 不修改外部世界
    """

    return sum((line.subtotal for line in lines), Decimal("0.00"))
