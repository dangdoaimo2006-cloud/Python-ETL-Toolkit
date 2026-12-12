from pathlib import Path
from src.etl_framework.application.component_factory import ComponentFactory
from src.etl_framework.domain.config import PipelineConfig
from src.etl_framework.domain.exceptions import ConfigurationError
from src.etl_framework.domain.pipeline import ETLPipeline


class PipelineMapper:
    """Chuyển đổi qua lại giữa PipelineConfig và ETLPipeline"""
    def __init__(self, factory: ComponentFactory):
        self.factory = factory

    def from_config(self, config: PipelineConfig) -> ETLPipeline:
        """Dựng đối tượng ETLPipeline từ cấu hình đã kiểm tra"""
        config.validate()
        # Khởi tạo từng nguồn, bước biến đổi và đích qua factory
        pipeline = ETLPipeline(
            pipeline_id=config.pipeline_id, name=config.name, description=config.description,
            created_at=config.created_at, updated_at=config.updated_at,
            sources={c.id: self.factory.create_source(c) for c in config.source_configs},
            primary_source_id=config.primary_source_id,
            transformers=[self.factory.create_transformer(c) for c in config.transformer_configs],
            sinks=[self.factory.create_sink(c) for c in config.sink_configs],
        )
        try:
            pipeline.validate()
            # Chặn đích ghi đè lên chính tệp nguồn đầu vào
            inputs = {Path(s.location).resolve() for s in pipeline.sources.values()}
            for sink in pipeline.sinks:
                if Path(sink.location).resolve() in inputs:
                    raise ConfigurationError("Đích ghi trùng với tệp nguồn")
        except (ValueError, TypeError, AttributeError) as exc:
            raise ConfigurationError(str(exc), cause=exc) from exc
        return pipeline

    def to_config(self, pipeline: ETLPipeline) -> PipelineConfig:
        """Chuyển đối tượng ETLPipeline về PipelineConfig để lưu trữ"""
        return PipelineConfig(
            pipeline_id=pipeline.pipeline_id, name=pipeline.name, description=pipeline.description,
            created_at=pipeline.created_at, updated_at=pipeline.updated_at,
            source_configs=[self.factory.source_registry.describe(s) for s in pipeline.sources.values()],
            primary_source_id=pipeline.primary_source_id,
            transformer_configs=[self.factory.transformer_registry.describe(t) for t in pipeline.transformers],
            sink_configs=[self.factory.sink_registry.describe(s) for s in pipeline.sinks],
        )
