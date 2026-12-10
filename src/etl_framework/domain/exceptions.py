class ETLError(Exception):
    def __init__(self, message: str, *, code=None, details=None, cause=None):
        super().__init__(message)
        self.message = message
        self.code = code or type(self).__name__
        self.details = details or {}
        self.cause = cause


class ConfigurationError(ETLError):
    """Cấu hình thiếu hoặc sai tham số."""


class ValidationError(ETLError):
    """Dữ liệu vi phạm schema."""


class PipelineExecutionError(ETLError):
    """Lỗi khi chạy pipeline."""


class SourceError(PipelineExecutionError):
    """Không đọc được dữ liệu nguồn."""


class TransformationError(PipelineExecutionError):
    """Không thực hiện được bước biến đổi."""


class SinkError(PipelineExecutionError):
    """Không ghi được kết quả."""


class PipelineNotFoundError(ETLError):
    """Mã pipeline không tồn tại trong phiên hoặc kho."""
