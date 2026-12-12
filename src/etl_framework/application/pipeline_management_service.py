from dataclasses import replace
from itertools import count
from src.etl_framework.application.pipeline_mapper import PipelineMapper
from src.etl_framework.application.interfaces import IPipelineRepository
from src.etl_framework.application.pipeline_session import PipelineSession
from src.etl_framework.domain.config import now
from src.etl_framework.domain.config import PipelineConfig
from src.etl_framework.domain.exceptions import ConfigurationError
from src.etl_framework.domain.pipeline import ETLPipeline


class PipelineManagementService:
    """Quản lý vòng đời cấu hình pipeline trong phiên và kho lưu trữ"""
    def __init__(self, repository: IPipelineRepository, mapper: PipelineMapper, session: PipelineSession):
        self.repository = repository
        self.mapper = mapper
        self.session = session
        self._numbers = count(1)
        self._used_ids = set()

    def create_pipeline(self, name: str) -> str:
        """Tạo bản nháp pipeline mới với mã tự sinh duy nhất"""
        if not name.strip():
            raise ConfigurationError("Tên pipeline không được trống")
        # Tìm mã PIPE chưa từng dùng trong phiên và chưa có trong kho
        for number in self._numbers:
            key = f"PIPE{number:04d}"
            if key not in self._used_ids and key not in self.session.active and not self.repository.exists(key):
                break
        self._used_ids.add(key)
        pipeline = ETLPipeline(key, name.strip())
        self.session.put(pipeline)
        return pipeline.pipeline_id

    def configure_pipeline(self, pipeline_id: str, config: PipelineConfig):
        """Cập nhật cấu hình cho pipeline đang có trong phiên"""
        current = self.session.get(pipeline_id)
        if pipeline_id != config.pipeline_id:
            raise ConfigurationError("Mã cấu hình không khớp pipeline")
        # Giữ nguyên thời điểm tạo ban đầu và cập nhật mốc chỉnh sửa mới
        updated = replace(config, created_at=current.created_at, updated_at=now())
        self.session.put(self.mapper.from_config(updated))

    def save_pipeline(self, pipeline_id: str):
        """Lưu cấu hình pipeline từ phiên hiện tại xuống kho"""
        config = self.mapper.to_config(self.session.get(pipeline_id))
        config.validate()
        self.repository.save(config)

    def load_pipeline(self, pipeline_id: str) -> ETLPipeline:
        """Tải cấu hình từ kho và nạp pipeline vào phiên"""
        pipeline = self.mapper.from_config(self.repository.get_by_id(pipeline_id))
        self.session.put(pipeline)
        return pipeline

    def list_pipelines(self) -> list[PipelineConfig]:
        """Lấy danh sách toàn bộ pipeline đã lưu trong kho"""
        return self.repository.list_all()

    def delete_pipeline(self, pipeline_id: str):
        """Xóa pipeline khỏi kho lưu trữ và phiên làm việc"""
        # Xóa trong kho trước để giữ nguyên phiên nếu thao tác xóa lỗi
        self.repository.delete(pipeline_id)
        self._used_ids.add(pipeline_id)
        self.session.remove(pipeline_id)
