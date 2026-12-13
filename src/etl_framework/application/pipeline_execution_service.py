from copy import deepcopy
from pandas import DataFrame
from src.etl_framework.application.interfaces import IPipelineLookUp
from src.etl_framework.domain.pipeline_context import PipelineContext
from src.etl_framework.domain.exceptions import ETLError
from src.etl_framework.domain.exceptions import PipelineExecutionError
from src.etl_framework.domain.execution_log import ExecutionLog


class PipelineExecutionService:
    """Chạy pipeline trong phiên và lưu nhật ký vào bộ nhớ."""
    def __init__(self, catalog: IPipelineLookUp):
        self.catalog = catalog
        self.history: list[ExecutionLog] = []

    def execute_pipeline(self, pipeline_id: str) -> DataFrame:
        """Thực thi pipeline theo mã và ghi lại trạng thái lần chạy."""
        log = ExecutionLog(pipeline_id)
        self.history.append(log)
        try:
            pipeline = self.catalog.get(pipeline_id)
            result = pipeline.execute(PipelineContext(pipeline_id))
        except ETLError as exc:
            log.fail(str(exc))
            raise
        except Exception as exc:
            log.fail(str(exc))
            raise PipelineExecutionError(str(exc), cause=exc) from exc
        log.succeed()
        return result

    def get_execution_logs(self, pipeline_id: str) -> list[ExecutionLog]:
        """Trả về bản sao nhật ký của pipeline được chọn."""
        return deepcopy([log for log in self.history if log.pipeline_id == pipeline_id])
