class AppError(Exception):
    """
    所有业务可预期异常的基类。

    在程序边界处，可以统一捕获 AppError。
    """

    pass


class ValidationError(AppError):
    """
    输入参数不合法。
    比如数量小于等于 0，邮箱格式错误。
    """

    pass


class NotFoundError(AppError):
    """
    资源不存在。
    比如用户不存在、商品不存在、订单不存在。
    """

    pass


class ConflictError(AppError):
    """
    资源冲突。
    比如邮箱已经注册。
    """

    pass


class BusinessRuleError(AppError):
    """
    违反业务规则。
    比如订单已经支付，不能重复支付。
    """

    pass


class InsufficientStockError(BusinessRuleError):
    """
    库存不足。
    """

    pass


class PaymentError(AppError):
    """
    支付失败。
    """

    pass
