from typing import Optional
from uuid import uuid4

from shop.domain.interfaces import IdGenerator
from shop.domain.exceptions import NotFoundError
from shop.domain.models import Cart, Order, Product, User


class UUIDGenerator(IdGenerator):
    def new_id(self) -> str:
        return str(uuid4())


class InMemoryProductRepository:
    """
    商品仓库的内存实现。

    注意：
    这是技术细节，不是业务规则。
    以后可以替换成 MySQLProductRepository。
    """

    def __init__(self) -> None:
        self._products: dict[str, Product] = {}

    def list_all(self) -> list[Product]:
        return list(self._products.values())

    def get_by_sku(self, sku: str) -> Product:
        try:
            return self._products[sku]
        except KeyError:
            raise NotFoundError(f"商品不存在: {sku}")

    def save(self, product: Product) -> None:
        self._products[product.sku] = product


class InMemoryUserRepository:
    def __init__(self) -> None:
        self._users: dict[str, User] = {}
        self._email_index: dict[str, str] = {}

    def get_by_id(self, user_id: str) -> User:
        try:
            return self._users[user_id]
        except KeyError:
            raise NotFoundError(f"用户不存在: {user_id}")

    def find_by_email(self, email: str) -> Optional[User]:
        user_id = self._email_index.get(email)

        if user_id is None:
            return None

        return self._users[user_id]

    def save(self, user: User) -> None:
        self._users[user.id] = user
        self._email_index[user.email] = user.id


class InMemoryCartRepository:
    def __init__(self) -> None:
        self._carts: dict[str, Cart] = {}

    def get_by_user_id(self, user_id: str) -> Cart:
        """
        购物车不存在时，自动创建一个空购物车。

        这是一种设计选择：
        - 查询订单不存在：异常
        - 查询购物车不存在：返回空购物车

        因为“用户还没有购物车”在商城里是正常情况。
        """
        if user_id not in self._carts:
            self._carts[user_id] = Cart(user_id=user_id)

        return self._carts[user_id]

    def save(self, cart: Cart) -> None:
        self._carts[cart.user_id] = cart


class InMemoryOrderRepository:
    def __init__(self) -> None:
        self._orders: dict[str, Order] = {}

    def get_by_id(self, order_id: str) -> Order:
        try:
            return self._orders[order_id]
        except KeyError:
            raise NotFoundError(f"订单不存在: {order_id}")

    def save(self, order: Order) -> None:
        self._orders[order.id] = order

    def list_by_user(self, user_id: str) -> list[Order]:
        return [
            order
            for order in self._orders.values()
            if order.user_id == user_id
        ]
