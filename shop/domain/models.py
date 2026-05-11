from dataclasses import dataclass, field
from decimal import Decimal
from enum import Enum


class OrderStatus(str, Enum):
    CREATED = "created"
    PAID = "paid"
    CANCELLED = "cancelled"


@dataclass
class Product:
    """
    商品是一个有状态的业务对象。

    它有：
    - sku
    - name
    - price
    - stock

    这里用类是因为商品不仅是一组数据，它还可以维护自己的业务不变量。
    """

    sku: str
    name: str
    price: Decimal
    stock: int

    def decrease_stock(self, quantity: int) -> None:
        """
        商品自己负责维护库存变化。

        但库存是否足够的异常判断，可以放在 service 层。
        这里假设调用者已经检查过。
        """
        self.stock -= quantity


@dataclass(frozen=True)
class User:
    """
    用户模型。

    frozen=True 表示用户对象创建后不希望随便修改。
    这是一种减少副作用的方式。
    """

    id: str
    email: str
    name: str


@dataclass
class CartItem:
    product_sku: str
    quantity: int

    def increase(self, quantity: int) -> None:
        self.quantity += quantity


@dataclass
class Cart:
    """
    购物车是一个有内部状态的对象，所以适合用类。

    购物车状态：
    - 属于哪个用户
    - 包含哪些商品
    """

    user_id: str
    items: dict[str, CartItem] = field(default_factory=dict)

    def add_item(self, product_sku: str, quantity: int) -> None:
        if product_sku not in self.items:
            self.items[product_sku] = CartItem(
                product_sku=product_sku,
                quantity=quantity,
            )
            return

        self.items[product_sku].increase(quantity)

    def clear(self) -> None:
        self.items.clear()

    def is_empty(self) -> bool:
        return len(self.items) == 0


@dataclass(frozen=True)
class OrderLine:
    product_sku: str
    product_name: str
    unit_price: Decimal
    quantity: int

    @property
    def subtotal(self) -> Decimal:
        return self.unit_price * self.quantity


@dataclass
class Order:
    """
    订单是一个典型的业务实体。

    它有状态流转：
    created -> paid
    """

    id: str
    user_id: str
    lines: list[OrderLine]
    total_amount: Decimal
    status: OrderStatus = OrderStatus.CREATED

    def mark_paid(self) -> None:
        self.status = OrderStatus.PAID
