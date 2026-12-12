from src.etl_framework.domain.exceptions import PipelineNotFoundError
from src.etl_framework.application.interfaces import IPipelineLookUp
from src.etl_framework.domain.pipeline import ETLPipeline


class PipelineSession(IPipelineLookUp):
    """Lưu giữ các pipeline đang hoạt động trong phiên làm việc"""
    def __init__(self):
        self.active: dict[str, ETLPipeline] = {}

    def get(self, pipeline_id):
        """Lấy pipeline đang có trong phiên theo mã"""
        if pipeline_id not in self.active:
            raise PipelineNotFoundError(f"Pipeline chưa có trong phiên: {pipeline_id}")
        return self.active[pipeline_id]

    def put(self, pipeline):
        """Thêm mới hoặc cập nhật pipeline vào phiên"""
        self.active[pipeline.pipeline_id] = pipeline

    def remove(self, pipeline_id):
        """Xóa pipeline khỏi phiên nếu đang tồn tại"""
        self.active.pop(pipeline_id, None)
