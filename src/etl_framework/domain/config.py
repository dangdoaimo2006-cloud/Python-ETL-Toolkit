from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from typing import Any
from src.etl_framework.domain.exceptions import ConfigurationError


def now() -> datetime:
    """Trả về thời điểm hiện tại theo chuẩn UTC"""
    return datetime.now(timezone.utc)


@dataclass
class ComponentConfig:
    """Cấu hình của một thành phần nguồn, biến đổi hoặc đích"""
    id: str
    type: str
    params: dict[str, Any] = field(default_factory=dict)


@dataclass
class PipelineConfig:
    """Cấu hình đầy đủ của một pipeline"""
    pipeline_id: str
    name: str
    description: str | None = None
    created_at: datetime = field(default_factory=now)
    updated_at: datetime = field(default_factory=now)
    source_configs: list[ComponentConfig] = field(default_factory=list)
    primary_source_id: str | None = None
    transformer_configs: list[ComponentConfig] = field(default_factory=list)
    sink_configs: list[ComponentConfig] = field(default_factory=list)

    def validate(self) -> None:
        """Kiểm tra tính hợp lệ của thông tin pipeline và từng nhóm thành phần"""
        # Kiểm tra mã và tên pipeline
        if not all(isinstance(s, str) and s.strip() for s in (self.pipeline_id, self.name)):
            raise ConfigurationError("Thiếu mã hoặc tên pipeline")
        # Bắt buộc phải có ít nhất một nguồn và một đích
        if not self.source_configs or not self.sink_configs:
            raise ConfigurationError("Cần ít nhất một nguồn và một đích")
        # Kiểm tra cấu trúc và tính duy nhất của mã trong từng nhóm thành phần
        for group in (self.source_configs, self.transformer_configs, self.sink_configs):
            seen = set()
            if not isinstance(group, list):
                raise ConfigurationError("Danh sách thành phần không hợp lệ")
            for item in group:
                if not isinstance(item, ComponentConfig) or not isinstance(item.params, dict):
                    raise ConfigurationError("Cấu hình thành phần không hợp lệ")
                if not all(isinstance(s, str) and s.strip() for s in (item.id, item.type)):
                    raise ConfigurationError("Thiếu id hoặc type của thành phần")
                if item.id in seen:
                    raise ConfigurationError(f"Trùng mã thành phần {item.id}")
                seen.add(item.id)
        # Tự chọn nguồn duy nhất làm nguồn chính nếu chưa chỉ định
        if self.primary_source_id is None and len(self.source_configs) == 1:
            self.primary_source_id = self.source_configs[0].id
        if self.primary_source_id not in [s.id for s in self.source_configs]:
            raise ConfigurationError("Cần chọn nguồn chính hợp lệ")

    def to_dict(self) -> dict:
        """Chuyển cấu hình pipeline sang dict để tuần tự hóa ra JSON"""
        data = asdict(self)
        # Đổi datetime sang chuỗi ISO 8601
        for key in ("created_at", "updated_at"):
            data[key] = data[key].isoformat()
        return data

    @classmethod
    def from_dict(cls, data: dict) -> "PipelineConfig":
        """Khởi tạo và kiểm tra PipelineConfig từ dữ liệu dict"""
        try:
            fields = dict(data)
            # Khôi phục mốc thời gian từ chuỗi ISO 8601
            for key in ("created_at", "updated_at"):
                if key in fields:
                    fields[key] = datetime.fromisoformat(fields[key])
            # Chuyển danh sách dict sang ComponentConfig và tự cấp mã nếu thiếu
            prefixes = {"source_configs": "SRC", "transformer_configs": "TRANS", "sink_configs": "SINK"}
            for key, prefix in prefixes.items():
                items = fields.get(key, [])
                if not isinstance(items, list) or not all(isinstance(i, dict) for i in items):
                    raise ConfigurationError(f"{key} phải là danh sách đối tượng")
                used = {item.get("id") for item in items}
                components = []
                number = 1
                for item in items:
                    if not item.get("id"):
                        while f"{prefix}{number:04d}" in used:
                            number += 1
                        item = dict(item, id=f"{prefix}{number:04d}")
                        number += 1
                    components.append(ComponentConfig(**item))
                fields[key] = components
            config = cls(**fields)
            config.validate()
            return config
        except (TypeError, ValueError) as exc:
            raise ConfigurationError(f"Sai cấu trúc cấu hình: {exc}", cause=exc) from exc
