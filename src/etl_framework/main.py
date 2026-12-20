import json
import os
import sys
from pathlib import Path

from src.etl_framework.application.component_factory import ComponentFactory
from src.etl_framework.application.pipeline_mapper import PipelineMapper
from src.etl_framework.application.pipeline_session import PipelineSession
from src.etl_framework.application.etl_service import ETLService
from src.etl_framework.application.pipeline_execution_service import PipelineExecutionService
from src.etl_framework.application.pipeline_management_service import PipelineManagementService
from src.etl_framework.domain.transformers import (
    AggregateData, FillMissingValues, FilterRows, MergeData, NormalizeColumns, RemoveDuplicates,
)
from src.etl_framework.infrastructure.json_pipeline_repository import JSONPipelineRepository
from src.etl_framework.infrastructure.sinks import CSVSink, SQLiteSink
from src.etl_framework.infrastructure.sources import CSVSource, JSONSource
from src.etl_framework.ui.console_ui import ETLConsoleUI


def app_directory() -> Path:
    """Xác định thư mục gốc ứng dụng khi chạy mã nguồn hoặc bản đóng gói"""
    if getattr(sys, "frozen", False):
        return Path(sys.executable).resolve().parent
    return Path(__file__).resolve().parents[2]


def build_service(storage_path=None) -> ETLService:
    """Đăng ký các thành phần và lắp ráp dịch vụ ETL hoàn chỉnh"""
    if storage_path is None:
        storage_path = app_directory() / "data/pipelines"
    # Đăng ký toàn bộ source, transformer và sink hỗ trợ
    factory = ComponentFactory()
    for cls in (CSVSource, JSONSource):
        factory.register_source(cls.__name__, cls)
    for cls in (FillMissingValues, RemoveDuplicates, FilterRows, NormalizeColumns, AggregateData, MergeData):
        factory.register_transformer(cls.__name__, cls)
    for cls in (CSVSink, SQLiteSink):
        factory.register_sink(cls.__name__, cls)

    # Khởi tạo phiên, kho lưu trữ và nối các dịch vụ
    session = PipelineSession()
    repository = JSONPipelineRepository(storage_path)
    management = PipelineManagementService(repository, PipelineMapper(factory), session)
    return ETLService(management, PipelineExecutionService(session))


def main():
    """Đọc cấu hình khởi động và mở giao diện console"""
    # Windows máy khác có thể dùng code page cp1252/cp437, không mã hóa được
    # nhãn tiếng Việt của giao diện. UTF-8 giữ được nội dung và errors=replace
    # vẫn cho phép chương trình chạy trên terminal cũ.
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    # Tệp dữ liệu nằm cạnh chương trình, kể cả khi chạy từ shortcut.
    base = app_directory()
    os.chdir(base)
    try:
        settings = json.loads((base / "config/settings.json").read_text(encoding="utf-8-sig"))
        repository = base / settings["pipeline_dir"]
        repository.mkdir(parents=True, exist_ok=True)
        (base / settings["output_dir"]).mkdir(parents=True, exist_ok=True)
        preview = settings["preview_rows"]
        if type(preview) is not int or preview < 1:
            raise ValueError("preview_rows phải là số nguyên dương")
        ui = ETLConsoleUI(build_service(repository), preview_rows=preview)
    except (OSError, ValueError, TypeError, KeyError) as exc:
        raise SystemExit(f"Kiểm tra config/settings.json và thư mục dữ liệu: {exc}") from exc
    ui.run()


if __name__ == "__main__":
    main()
