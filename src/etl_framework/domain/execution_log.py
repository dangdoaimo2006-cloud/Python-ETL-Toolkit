from dataclasses import dataclass, field
from datetime import datetime
from itertools import count
from src.etl_framework.domain.config import now
from src.etl_framework.domain.enums import ExecutionStatus


_run_numbers = count(1) # Biến đếm mã định danh


@dataclass
class ExecutionLog:
    """Lưu trạng thái, thời gian và lỗi của một lần chạy."""
    pipeline_id: str
    execution_id: str = field(default_factory=lambda: f"RUN{next(_run_numbers):04d}")
    status: ExecutionStatus = ExecutionStatus.RUNNING
    start_time: datetime = field(default_factory=now)
    end_time: datetime | None = None
    error_message: str | None = None

    def start(self):
        """Bắt đầu ghi log"""
        self.start_time = now()
        self.status = ExecutionStatus.RUNNING
        self.end_time = self.error_message = None

    def succeed(self):
        """Kết thúc ghi log và báo thành công"""
        self.end_time = now()
        self.status = ExecutionStatus.SUCCESS

    def fail(self, message: str):
        """Kết thúc ghi log và báo lỗi"""
        self.end_time = now()
        self.status = ExecutionStatus.FAILED
        self.error_message = message

    def to_dict(self):
        """Chuyển kết quả ghi log sang dict"""
        return {
            "pipeline_id": self.pipeline_id, "execution_id": self.execution_id,
            "status": self.status.value, "start_time": self.start_time.isoformat(),
            "end_time": self.end_time.isoformat() if self.end_time else None,
            "error_message": self.error_message,
        }
