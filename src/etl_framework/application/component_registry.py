from copy import deepcopy
from dataclasses import asdict
from typing import Generic, TypeVar
from src.etl_framework.domain.config import ComponentConfig
from src.etl_framework.domain.exceptions import ConfigurationError


T = TypeVar("T")


class ComponentRegistry(Generic[T]):
    """Lưu ánh xạ tên loại thành phần sang lớp tương ứng"""
    def __init__(self, base: type[T], id_field: str):
        self.base = base
        self.id_field = id_field
        self.registry: dict[str, type[T]] = {}

    def register(self, type_name: str, cls: type[T]):
        """Đăng ký một loại thành phần mới vào bảng ánh xạ"""
        # Chỉ cho phép lớp con hợp lệ và chưa trùng tên loại
        if not issubclass(cls, self.base) or type_name in self.registry:
            raise ConfigurationError(f"Không thể đăng ký {type_name}")
        self.registry[type_name] = cls

    def available_types(self) -> list[str]:
        """Trả về danh sách tên các loại thành phần đã đăng ký"""
        return list(self.registry)

    def create(self, config: ComponentConfig) -> T:
        """Tạo thực thể thành phần từ cấu hình"""
        if config.type not in self.registry:
            raise ConfigurationError(f"Loại chưa đăng ký: {config.type}")
        # Sao chép sâu tham số để không làm thay đổi cấu hình gốc
        params = deepcopy(config.params)
        params.setdefault("name", config.type)
        try:
            return self.registry[config.type](**{self.id_field: config.id}, **params)
        except (TypeError, ValueError, AttributeError) as exc:
            raise ConfigurationError(f"{config.id}: {exc}", cause=exc) from exc

    def describe(self, component: T) -> ComponentConfig:
        """Trích xuất lại ComponentConfig từ đối tượng thành phần"""
        params = asdict(component)
        type_name = next(k for k, cls in self.registry.items() if cls is type(component))
        return ComponentConfig(params.pop(self.id_field), type_name, params)
