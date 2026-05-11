from shop.domain.exceptions import ConflictError, NotFoundError
from shop.domain.interfaces import IdGenerator, UserRepository
from shop.domain.models import User
from shop.domain.rules import normalize_email, validate_email


class UserService:
    """
    用户服务。

    这里体现：
    - 函数负责无状态规则：normalize_email、validate_email
    - 类负责组织业务流程
    - 仓库接口负责隔离存储实现
    """

    def __init__(
        self,
        user_repository: UserRepository,
        id_generator: IdGenerator,
    ) -> None:
        self.user_repository = user_repository
        self.id_generator = id_generator

    def register_user(self, email: str, name: str) -> User:
        normalized_email = normalize_email(email)
        validate_email(normalized_email)

        existing_user = self.user_repository.find_by_email(normalized_email)
        if existing_user is not None:
            raise ConflictError(f"邮箱已经注册: {normalized_email}")

        user = User(
            id=self.id_generator.new_id(),
            email=normalized_email,
            name=name,
        )

        self.user_repository.save(user)
        return user

    def get_user_by_email(self, email: str) -> User:
        normalized_email = normalize_email(email)
        user = self.user_repository.find_by_email(normalized_email)

        if user is None:
            raise NotFoundError(f"用户不存在: {normalized_email}")

        return user
