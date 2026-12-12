from dataclasses import dataclass
from datetime import datetime
from pandas import DataFrame
from src.etl_framework.domain.conversion import parse_bool
from src.etl_framework.domain.conversion import parse_int
from src.etl_framework.domain.enums import DataType
from src.etl_framework.domain.exceptions import ConfigurationError
from src.etl_framework.domain.exceptions import ValidationError


CONVERTERS = {
    DataType.STRING: str,
    DataType.INTEGER: parse_int,
    DataType.FLOAT: float,
    DataType.BOOLEAN: parse_bool,
    DataType.DATETIME: datetime.fromisoformat,
}


@dataclass
class ColumnSchema:
    """Ràng buộc theo 1 cột"""
    name: str
    data_type: DataType
    nullable: bool = True
    unique: bool = False

    # Chuẩn hóa và kiểm tra đầu vào
    def __post_init__(self):
        self.data_type = DataType(self.data_type)
        if not isinstance(self.name, str) or not self.name.strip():
            raise ConfigurationError("Thiếu tên cột")
        if not isinstance(self.nullable, bool) or not isinstance(self.unique, bool):
            raise ConfigurationError("nullable và unique phải là boolean")


@dataclass
class SchemaDefinition:
    """Ràng buộc của cả bảng"""
    columns: list[ColumnSchema]

    def __post_init__(self):
        # Chuyển sang ColumnSchema từ dict
        """Chuẩn hóa cấu hình các cột và kiểm tra tên trùng."""
        self.columns = [ColumnSchema(**c) if isinstance(c, dict) else c for c in self.columns]
        # Mọi cột phải khai báo Schema
        if not all(isinstance(c, ColumnSchema) for c in self.columns):
            raise ConfigurationError("Mỗi cột cần name và data_type")
        # Không cho phép schema rỗng hoặc có cột trùng tên
        if not self.columns or len({c.name for c in self.columns}) != len(self.columns):
            raise ConfigurationError("Schema rỗng hoặc có cột trùng tên")

    def validate(self, df: DataFrame) -> None:
        """Kiểm tra các cột theo ràng buộc schema đã khai báo"""
        for col in self.columns:
            if col.name not in df:
                raise ValidationError(f"Thiếu cột {col.name}")
            seen = set()

            # Tìm kiểu dữ liệu trong Python tương ứng với kiểu đã khai báo trong schema
            expected = {
                DataType.STRING: str, DataType.INTEGER: int, DataType.FLOAT: float,
                DataType.BOOLEAN: bool, DataType.DATETIME: datetime,
            }[col.data_type]    # expected nhận kiểu dữ liệu của col.data_type

            for i, value in enumerate(df[col.name], 1):
                # Kiểm tra null tại cột Not null
                if value is None:
                    if not col.nullable:
                        raise ValidationError(f"{col.name} trống ở bản ghi {i}")
                # Kiểm tra kiểu dũ liệu có khớp với schema không
                elif type(value) is not expected:
                    raise ValidationError(f"{col.name} sai kiểu ở bản ghi {i}")
                # Kiểm tra bản ghi trùng tại cột yêu cầu giá trị unique
                elif col.unique:
                    if value in seen:
                        raise ValidationError(f"{col.name} trùng ở bản ghi {i}")
                    seen.add(value)
