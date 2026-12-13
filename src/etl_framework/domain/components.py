from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from pandas import DataFrame
from src.etl_framework.domain.pipeline_context import PipelineContext
from src.etl_framework.domain.exceptions import ETLError
from src.etl_framework.domain.exceptions import ConfigurationError
from src.etl_framework.domain.exceptions import ValidationError
from src.etl_framework.domain.exceptions import SourceError
from src.etl_framework.domain.schema import CONVERTERS
from src.etl_framework.domain.schema import SchemaDefinition


@dataclass(kw_only=True)
class DataSource(ABC):
    """Đọc dữ liệu đầu vào và áp dụng schema nếu có."""
    source_id: str
    name: str
    location: str
    schema: SchemaDefinition | None = None

    # Nếu có khai báo schema, kiểm tra sự hợp lệ
    def __post_init__(self):
        if isinstance(self.schema, dict):
            self.schema = SchemaDefinition(**self.schema)
        if self.schema is not None and not isinstance(self.schema, SchemaDefinition):
            raise ConfigurationError("Schema phải có danh sách columns")

    def read(self) -> DataFrame:
        """Đọc file và chuyển kiểu theo schema (nếu có)"""
        self.validate_connection()
        try:
            df = self._read_data()
            if self.schema:
                df = self._convert_types(df)
                self.schema.validate(df)
            return df
        except ETLError:
            raise
        except Exception as exc:
            raise SourceError(f"{self.source_id}: {exc}", cause=exc) from exc

    # Chuyển kiểu theo schema
    def _convert_types(self, df: DataFrame) -> DataFrame:
        """Chuyển kiểu theo schema đã khai báo"""
        rows = df.to_dict("records")
        for col in self.schema.columns:
            if col.name not in df:
                raise ValidationError(f"Thiếu cột {col.name}")
            convert = CONVERTERS[col.data_type]
            for i, row in enumerate(rows, 1):
                value = row[col.name]
                try:
                    row[col.name] = None if value in (None, "") else convert(value)
                except (ValueError, TypeError, OverflowError) as exc:
                    raise ValidationError(
                        f"{self.source_id}, bản ghi {i}, cột {col.name}: cần {col.data_type}",
                        cause=exc,
                    ) from exc
        return DataFrame(rows, columns=df.columns, dtype=object)

    @abstractmethod
    def _read_data(self) -> DataFrame:
        """Chuyển dữ liệu đọc từ file sang DataFrame"""
        ...

    @abstractmethod
    def validate_connection(self) -> None:
        """Kiểm tra đường dẫn và cấu trúc file"""
        ...


@dataclass(kw_only=True)
class DataTransformer(ABC):
    """Định nghĩa cách kiểm tra và biến đổi dữ liệu."""
    transformer_id: str
    name: str

    @abstractmethod
    def validate_config(self) -> None:
        """Kiểm tra cấu hình transformer"""
        ...

    @abstractmethod
    def transform(self, df: DataFrame, ctx: PipelineContext) -> DataFrame:
        """Biến đổi data"""
        ...

@dataclass(kw_only=True)
class DataSink(ABC):
    """Định nghĩa cách kiểm tra và ghi dữ liệu ra đích."""
    sink_id: str
    name: str
    location: str

    @abstractmethod
    def validate_destination(self) -> None:
        """Kiểm tra đường dẫn và cấu trúc đích"""
        ...

    @abstractmethod
    def write(self, df: DataFrame) -> None:
        """Chuyển DataFrame cuối cùng thành data ghi theo cấu trúc file"""
        ...
