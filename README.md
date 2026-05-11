# Python 小型商城系统示例

这个项目不是为了做一个真实可上线的商城，而是为了演示：

- 什么时候用函数
- 什么时候用类
- 什么时候用接口 `Protocol`
- 如何划分文件
- 函数和类之间如何交互
- 如何定义异常
- 异常应该在哪一层抛出、在哪一层处理
- 如何避免业务逻辑和技术细节混在一起

## 运行方式

```bash
cd shop_system
python run_demo.py
```

## 项目结构

```text
shop_system/
├── run_demo.py
└── shop/
    ├── app.py
    ├── domain/
    │   ├── exceptions.py
    │   ├── interfaces.py
    │   ├── models.py
    │   └── rules.py
    ├── infrastructure/
    │   ├── memory_repositories.py
    │   └── payment_gateway.py
    └── services/
        ├── cart_service.py
        ├── catalog_service.py
        ├── order_service.py
        └── user_service.py
```

## 分层说明

```text
run_demo.py
  ↓
app.py                  负责组装对象，类似程序入口
  ↓
services/               业务服务层，负责业务流程
  ↓
domain/                 核心模型、业务规则、接口、异常
  ↑
infrastructure/         具体技术实现：内存仓库、支付网关
```

## 核心思想

### 函数

没有状态、只是输入到输出的逻辑，用函数。

例如：

```python
def calculate_order_total(lines: list[OrderLine]) -> Decimal:
    return sum((line.subtotal for line in lines), Decimal("0.00"))
```

### 类

有状态、有生命周期、有一组行为围绕同一份数据展开时，用类。

例如：

```python
@dataclass
class Cart:
    user_id: str
    items: dict[str, CartItem] = field(default_factory=dict)
```

### 接口

当业务层不想关心具体实现时，用接口。

例如业务层只知道：

```python
class ProductRepository(Protocol):
    def get_by_sku(self, sku: str) -> Product:
        ...
```

它不需要知道产品来自内存、MySQL、Redis 还是 HTTP。

### 异常

函数或方法无法完成自己的承诺时，抛异常。

例如：

```python
if product.stock < quantity:
    raise InsufficientStockError(...)
```

异常一般在靠近程序边界的地方统一处理，例如 `run_demo.py` 中的 `safe_call()`。

## 你应该重点看哪些文件？

1. `shop/domain/models.py`：哪些东西应该建模成类
2. `shop/domain/rules.py`：哪些东西适合写成函数
3. `shop/domain/interfaces.py`：接口如何隔离依赖
4. `shop/services/order_service.py`：业务流程如何组织
5. `shop/domain/exceptions.py`：异常如何分类
6. `run_demo.py`：异常如何在边界统一处理
