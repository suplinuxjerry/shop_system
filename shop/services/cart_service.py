from shop.domain.exceptions import InsufficientStockError
from shop.domain.interfaces import CartRepository, ProductRepository
from shop.domain.models import Cart
from shop.domain.rules import validate_positive_quantity


class CartService:
    """
    购物车服务。

    它组织业务流程：
    1. 校验数量
    2. 查找商品
    3. 校验库存
    4. 修改购物车
    5. 保存购物车
    """

    def __init__(
        self,
        product_repository: ProductRepository,
        cart_repository: CartRepository,
    ) -> None:
        self.product_repository = product_repository
        self.cart_repository = cart_repository

    def get_cart(self, user_id: str) -> Cart:
        return self.cart_repository.get_by_user_id(user_id)

    def add_item(self, user_id: str, sku: str, quantity: int) -> Cart:
        validate_positive_quantity(quantity)

        product = self.product_repository.get_by_sku(sku)
        cart = self.cart_repository.get_by_user_id(user_id)

        current_quantity = 0
        if sku in cart.items:
            current_quantity = cart.items[sku].quantity

        if current_quantity + quantity > product.stock:
            raise InsufficientStockError(
                f"库存不足: {product.name}, "
                f"当前库存 {product.stock}, "
                f"购物车已有 {current_quantity}, "
                f"本次想加 {quantity}"
            )

        cart.add_item(product_sku=sku, quantity=quantity)
        self.cart_repository.save(cart)
        return cart
