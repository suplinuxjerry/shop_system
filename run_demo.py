from decimal import Decimal

from shop.app import build_app
from shop.domain.exceptions import AppError


def print_title(title: str) -> None:
    print("\n" + "=" * 80)
    print(title)
    print("=" * 80)


def safe_call(description: str, func: callable) -> None:
    """
    这是程序边界处的异常处理。

    注意：
    - service 层负责抛异常
    - run_demo.py 作为最外层，负责把异常变成用户能理解的输出
    """
    print(f"\n>>> {description}")

    try:
        result = func()
        print("成功：")
        print(result)
    except AppError as error:
        print("业务失败：")
        print(f"{error.__class__.__name__}: {error}")
    except Exception as error:
        print("系统未知错误：")
        print(f"{error.__class__.__name__}: {error}")


def main() -> None:
    app = build_app()

    print_title("1. 查看商品列表")
    safe_call(
        "列出所有商品",
        lambda: app.catalog_service.list_products(),
    )

    print_title("2. 用户注册")
    safe_call(
        "注册用户 Alice",
        lambda: app.user_service.register_user(
            email="Alice@Example.COM",
            name="Alice",
        ),
    )

    safe_call(
        "重复注册同一个邮箱",
        lambda: app.user_service.register_user(
            email="alice@example.com",
            name="Another Alice",
        ),
    )

    user = app.user_service.get_user_by_email("alice@example.com")

    print_title("3. 加入购物车")
    safe_call(
        "加入 2 个键盘",
        lambda: app.cart_service.add_item(
            user_id=user.id,
            sku="keyboard",
            quantity=2,
        ),
    )

    safe_call(
        "加入 1 个鼠标",
        lambda: app.cart_service.add_item(
            user_id=user.id,
            sku="mouse",
            quantity=1,
        ),
    )

    safe_call(
        "加入不存在的商品",
        lambda: app.cart_service.add_item(
            user_id=user.id,
            sku="not-exists",
            quantity=1,
        ),
    )

    safe_call(
        "加入非法数量",
        lambda: app.cart_service.add_item(
            user_id=user.id,
            sku="mouse",
            quantity=0,
        ),
    )

    print_title("4. 查看购物车")
    safe_call(
        "获取购物车",
        lambda: app.cart_service.get_cart(user_id=user.id),
    )

    print_title("5. 下单")
    safe_call(
        "创建订单",
        lambda: app.order_service.create_order(user_id=user.id),
    )

    print_title("6. 支付订单")
    order = app.order_repository.list_by_user(user.id)[0]

    safe_call(
        "支付订单",
        lambda: app.order_service.pay_order(
            order_id=order.id,
            amount=order.total_amount,
        ),
    )

    safe_call(
        "重复支付同一订单",
        lambda: app.order_service.pay_order(
            order_id=order.id,
            amount=order.total_amount,
        ),
    )

    print_title("7. 库存变化")
    safe_call(
        "再次查看商品列表",
        lambda: app.catalog_service.list_products(),
    )

    print_title("8. 支付金额不一致")
    app.cart_service.add_item(user_id=user.id, sku="mouse", quantity=1)
    new_order = app.order_service.create_order(user_id=user.id)

    safe_call(
        "用错误金额支付",
        lambda: app.order_service.pay_order(
            order_id=new_order.id,
            amount=Decimal("1.00"),
        ),
    )


if __name__ == "__main__":
    main()
