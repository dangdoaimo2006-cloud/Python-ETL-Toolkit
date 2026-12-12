from pandas import DataFrame
from src.etl_framework.application.pipeline_management_service import PipelineManagementService
from src.etl_framework.application.pipeline_execution_service import PipelineExecutionService
from src.etl_framework.domain.config import PipelineConfig
from src.etl_framework.domain.execution_log import ExecutionLog
from src.etl_framework.domain.pipeline import ETLPipeline


class ETLService:
    """Facade điều phối các thao tác quản lý và thực thi pipeline"""
    def __init__(self, management: PipelineManagementService, execution: PipelineExecutionService):
        self.management = management
        self.execution = execution

    def create_pipeline(self, name: str) -> str:
        """Tạo bản nháp pipeline mới"""
        return self.management.create_pipeline(name)

    def configure_pipeline(self, pipeline_id: str, config: PipelineConfig):
        """Áp dụng cấu hình cho pipeline"""
        self.management.configure_pipeline(pipeline_id, config)

    def save_pipeline(self, pipeline_id: str):
        """Lưu pipeline xuống kho"""
        self.management.save_pipeline(pipeline_id)

    def load_pipeline(self, pipeline_id: str) -> ETLPipeline:
        """Tải pipeline từ kho vào phiên"""
        return self.management.load_pipeline(pipeline_id)

    def list_pipelines(self) -> list[PipelineConfig]:
        """Liệt kê các pipeline đã lưu"""
        return self.management.list_pipelines()

    def delete_pipeline(self, pipeline_id: str):
        """Xóa pipeline khỏi kho và phiên"""
        self.management.delete_pipeline(pipeline_id)

    def execute_pipeline(self, pipeline_id: str) -> DataFrame:
        """Thực thi pipeline và trả về bảng kết quả"""
        return self.execution.execute_pipeline(pipeline_id)

    def get_execution_logs(self, pipeline_id: str) -> list[ExecutionLog]:
        """Lấy lịch sử các lần chạy của pipeline trong phiên"""
        return self.execution.get_execution_logs(pipeline_id)
