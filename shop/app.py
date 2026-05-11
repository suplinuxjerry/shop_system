from dataclasses import dataclass
from decimal import Decimal

from shop.domain.models import Product
from shop.infrastructure.memory_repositories import (
    InMemoryCartRepository,
    InMemoryOrderRepository,
    InMemoryProductRepository,
    InMemoryUserRepository,
    UUIDGenerator,
)
from shop.infrastructure.payment_gateway import FakePaymentGateway
from shop.services.cart_service import CartService
from shop.services.catalog_service import CatalogService
from shop.services.order_service import OrderService
from shop.services.user_service import UserService


@dataclass
class App:
    """
    App 是应用对象集合。

    注意：
    这里不写业务逻辑，只负责把所有对象组装起来。

    这类文件有时也叫：
    - composition root
    - dependency injection container
    - application factory
    """

    catalog_service: CatalogService
    user_service: UserService
    cart_service: CartService
    order_service: OrderService

    product_repository: InMemoryProductRepository
    user_repository: InMemoryUserRepository
    cart_repository: InMemoryCartRepository
    order_repository: InMemoryOrderRepository


def build_app() -> App:
    """
    程序装配入口。

    这里决定：
    - ProductRepository 使用内存实现
    - UserRepository 使用内存实现
    - PaymentGateway 使用假的支付实现

    以后你要换成 MySQL，只需要在这里替换实现。
    """

    product_repository = InMemoryProductRepository()
    user_repository = InMemoryUserRepository()
    cart_repository = InMemoryCartRepository()
    order_repository = InMemoryOrderRepository()
    id_generator = UUIDGenerator()
    payment_gateway = FakePaymentGateway()

    seed_products(product_repository)

    catalog_service = CatalogService(product_repository=product_repository)

    user_service = UserService(
        user_repository=user_repository,
        id_generator=id_generator,
    )

    cart_service = CartService(
        product_repository=product_repository,
        cart_repository=cart_repository,
    )

    order_service = OrderService(
        product_repository=product_repository,
        cart_repository=cart_repository,
        order_repository=order_repository,
        payment_gateway=payment_gateway,
        id_generator=id_generator,
    )

    return App(
        catalog_service=catalog_service,
        user_service=user_service,
        cart_service=cart_service,
        order_service=order_service,
        product_repository=product_repository,
        user_repository=user_repository,
        cart_repository=cart_repository,
        order_repository=order_repository,
    )


def seed_products(product_repository: InMemoryProductRepository) -> None:
    """
    初始化测试商品。

    这个函数不是业务规则，只是 demo 数据初始化。
    """

    product_repository.save(
        Product(
            sku="keyboard",
            name="机械键盘",
            price=Decimal("399.00"),
            stock=5,
        )
    )

    product_repository.save(
        Product(
            sku="mouse",
            name="无线鼠标",
            price=Decimal("129.00"),
            stock=10,
        )
    )

    product_repository.save(
        Product(
            sku="monitor",
            name="显示器",
            price=Decimal("1299.00"),
            stock=3,
        )
    )
