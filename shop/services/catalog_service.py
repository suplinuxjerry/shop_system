from shop.domain.interfaces import ProductRepository
from shop.domain.models import Product


class CatalogService:
    """
    商品目录服务。

    负责商品浏览相关业务。
    """

    def __init__(self, product_repository: ProductRepository) -> None:
        self.product_repository = product_repository

    def list_products(self) -> list[Product]:
        return self.product_repository.list_all()

    def get_product(self, sku: str) -> Product:
        return self.product_repository.get_by_sku(sku)
