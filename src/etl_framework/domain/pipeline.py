from dataclasses import dataclass, field
from datetime import datetime
from pandas import DataFrame
from src.etl_framework.domain.pipeline_context import PipelineContext
from src.etl_framework.domain.components import DataSource
from src.etl_framework.domain.components import DataTransformer
from src.etl_framework.domain.components import DataSink
from src.etl_framework.domain.config import now
from src.etl_framework.domain.exceptions import ConfigurationError
from src.etl_framework.domain.exceptions import TransformationError
from src.etl_framework.domain.transformers import MergeData


@dataclass
class ETLPipeline:
    """Pipeline tự động hóa quy trình ETL"""
    pipeline_id: str
    name: str
    description: str | None = None
    created_at: datetime = field(default_factory=now)
    updated_at: datetime = field(default_factory=now)
    sources: dict[str, DataSource] = field(default_factory=dict)
    primary_source_id: str | None = None
    transformers: list[DataTransformer] = field(default_factory=list)
    sinks: list[DataSink] = field(default_factory=list)

    def _validate_structure(self):
        """Kiểm tra cấu trúc của source, transformer, sink và kiểm tra logic"""
        if self.primary_source_id not in self.sources or not self.sinks:
            raise ConfigurationError("Pipeline cần nguồn chính và đích")
        
        for step in self.transformers:
            step.validate_config()
            if isinstance(step, MergeData):
                if step.right_source_id not in self.sources or step.right_source_id == self.primary_source_id:
                    raise ConfigurationError(f"Nguồn phụ không hợp lệ: {step.right_source_id}")

    def validate(self):
        """Kiểm tra sự hợp lệ của Pipeline"""
        self._validate_structure()
        for source in self.sources.values():
            source.validate_connection()
        for sink in self.sinks:
            sink.validate_destination()

    def execute(self, ctx: PipelineContext) -> DataFrame:
        """Đọc các nguồn, biến đổi dữ liệu chính rồi ghi ra các đích."""
        self.validate()

        frames = {key: source.read() for key, source in self.sources.items()}   # Chuyển các nguồn thành các DataFrame
        df = frames.pop(self.primary_source_id)
        # Giữ các nguồn phụ trong context để bước nối bảng có thể dùng.
        ctx.extra_dfs = frames
        
        for step in self.transformers:
            try:
                df = step.transform(df, ctx)
            except Exception as exc:
                raise TransformationError(f"{step.transformer_id}: {exc}", cause=exc) from exc
        for sink in self.sinks:
            sink.write(df)
        return df
