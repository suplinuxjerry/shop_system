from decimal import Decimal

from shop.domain.exceptions import (
    BusinessRuleError,
    InsufficientStockError,
    ValidationError,
)
from shop.domain.interfaces import (
    CartRepository,
    IdGenerator,
    OrderRepository,
    PaymentGateway,
    ProductRepository,
)
from shop.domain.models import Order, OrderLine, OrderStatus
from shop.domain.rules import calculate_order_total


class OrderService:
    """
    订单服务。

    这是最能体现代码组织的地方：
    - 它不关心 API 请求从哪里来
    - 它不关心商品存在内存还是数据库
    - 它不关心支付网关具体是哪一家
    - 它只负责编排业务流程
    """

    def __init__(
        self,
        product_repository: ProductRepository,
        cart_repository: CartRepository,
        order_repository: OrderRepository,
        payment_gateway: PaymentGateway,
        id_generator: IdGenerator,
    ) -> None:
        self.product_repository = product_repository
        self.cart_repository = cart_repository
        self.order_repository = order_repository
        self.payment_gateway = payment_gateway
        self.id_generator = id_generator

    def create_order(self, user_id: str) -> Order:
        cart = self.cart_repository.get_by_user_id(user_id)

        if cart.is_empty():
            raise BusinessRuleError("购物车为空，不能创建订单")

        lines: list[OrderLine] = []

        for item in cart.items.values():
            product = self.product_repository.get_by_sku(item.product_sku)

            if item.quantity > product.stock:
                raise InsufficientStockError(
                    f"库存不足: {product.name}, "
                    f"当前库存 {product.stock}, "
                    f"需要 {item.quantity}"
                )

            lines.append(
                OrderLine(
                    product_sku=product.sku,
                    product_name=product.name,
                    unit_price=product.price,
                    quantity=item.quantity,
                )
            )

        order = Order(
            id=self.id_generator.new_id(),
            user_id=user_id,
            lines=lines,
            total_amount=calculate_order_total(lines),
        )

        self.order_repository.save(order)
        cart.clear()
        self.cart_repository.save(cart)

        return order

    def pay_order(self, order_id: str, amount: Decimal) -> Order:
        order = self.order_repository.get_by_id(order_id)

        if order.status != OrderStatus.CREATED:
            raise BusinessRuleError(f"订单当前状态不允许支付: {order.status}")

        if amount != order.total_amount:
            raise ValidationError(
                f"支付金额不一致: 应付 {order.total_amount}, 实付 {amount}"
            )

        # 先调用支付网关。
        # 如果支付失败，payment_gateway 会抛 PaymentError。
        self.payment_gateway.pay(order_id=order.id, amount=amount)

        # 支付成功后，再扣库存。
        # 真实系统里这里需要事务，demo 中先简化。
        for line in order.lines:
            product = self.product_repository.get_by_sku(line.product_sku)

            if line.quantity > product.stock:
                raise InsufficientStockError(
                    f"库存不足: {product.name}, "
                    f"当前库存 {product.stock}, "
                    f"需要 {line.quantity}"
                )

            product.decrease_stock(line.quantity)
            self.product_repository.save(product)

        order.mark_paid()
        self.order_repository.save(order)

        return order
