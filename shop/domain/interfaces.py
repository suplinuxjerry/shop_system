from decimal import Decimal
from typing import Optional, Protocol

from shop.domain.models import Cart, Order, Product, User


class IdGenerator(Protocol):
    """
    ID 生成器接口。

    service 不关心你用 uuid、雪花算法还是数据库自增。
    """

    def new_id(self) -> str:
        ...


class ProductRepository(Protocol):
    """
    商品仓库接口。

    service 只依赖这个接口，不依赖具体数据库。
    """

    def list_all(self) -> list[Product]:
        ...

    def get_by_sku(self, sku: str) -> Product:
        ...

    def save(self, product: Product) -> None:
        ...


class UserRepository(Protocol):
    def get_by_id(self, user_id: str) -> User:
        ...

    def find_by_email(self, email: str) -> Optional[User]:
        ...

    def save(self, user: User) -> None:
        ...


class CartRepository(Protocol):
    def get_by_user_id(self, user_id: str) -> Cart:
        ...

    def save(self, cart: Cart) -> None:
        ...


class OrderRepository(Protocol):
    def get_by_id(self, order_id: str) -> Order:
        ...

    def save(self, order: Order) -> None:
        ...

    def list_by_user(self, user_id: str) -> list[Order]:
        ...


class PaymentGateway(Protocol):
    """
    支付接口。

    真实项目里可能是 Stripe、支付宝、微信支付。
    业务层不应该直接依赖某个具体支付 SDK。
    """

    def pay(self, order_id: str, amount: Decimal) -> None:
        ...
