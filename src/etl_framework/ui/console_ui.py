import json
from pathlib import Path
from src.etl_framework.application.etl_service import ETLService
from src.etl_framework.domain.config import ComponentConfig
from src.etl_framework.domain.config import PipelineConfig
from src.etl_framework.domain.exceptions import ETLError


class ETLConsoleUI:
    """Giao diện dòng lệnh tương tác với hệ thống ETL"""
    def __init__(self, service: ETLService, default_config="data/pipelines/demo.json", preview_rows=10):
        self.default_config = default_config
        self.preview_rows = preview_rows
        self.service = service
        # Lưu danh sách mã và tên pipeline đang mở để hiển thị gợi ý cho người dùng
        self.active = {}

    def show_menu(self):
        """Hiển thị menu chức năng chính"""
        print("\n1. Tạo   2. Cấu hình   3. Lưu   4. Tải   5. Xem kho")
        print("6. Xóa   7. Chạy       8. Nhật ký       0. Thoát")

    def choose_pipeline_id(self, saved=False):
        """Hiển thị danh sách gợi ý và nhận mã pipeline từ người dùng"""
        if saved:
            self.show_pipelines(self.service.list_pipelines())
        else:
            for key, name in self.active.items():
                print(key, name)
        return input("Mã pipeline: ").strip()

    def read_pipeline_config(self, pipeline_id):
        """Đọc cấu hình pipeline từ tệp JSON hoặc nhập từng thành phần"""
        path = input(f"Tệp JSON [{self.default_config}] hoặc + để nhập từng bước: ").strip().strip('"')
        # Nhập thủ công từng bước khi người dùng chọn +
        if path == "+":
            sources = self._read_components("nguồn", "SRC", ("CSVSource", "JSONSource"))
            primary = input("Mã nguồn chính: ").strip() if len(sources) > 1 else None
            steps = self._read_components("biến đổi", "TRANS", (
                "FillMissingValues", "RemoveDuplicates", "FilterRows",
                "NormalizeColumns", "AggregateData", "MergeData",
            ))
            sinks = self._read_components("đích", "SINK", ("CSVSink", "SQLiteSink"))
            return PipelineConfig(
                pipeline_id, self.active[pipeline_id], source_configs=sources,
                primary_source_id=primary, transformer_configs=steps, sink_configs=sinks,
            )
        # Đọc tệp JSON và gắn lại mã, tên theo bản nháp đang chọn
        data = json.loads(Path(path or self.default_config).read_text(encoding="utf-8-sig"))
        if not isinstance(data, dict):
            raise ValueError("Cấu hình phải là đối tượng JSON")
        data.update(pipeline_id=pipeline_id, name=self.active[pipeline_id])
        return PipelineConfig.from_dict(data)

    def _read_components(self, group, prefix, choices):
        """Đọc lần lượt cấu hình của từng thành phần theo nhóm"""
        items = []
        print(f"Chọn {group} theo thứ tự, Enter để kết thúc.")
        for i, name in enumerate(choices, 1):
            print(i, name)
        while True:
            choice = input(f"Số thứ tự {group}: ").strip()
            if not choice:
                return items
            index = int(choice) - 1
            if not 0 <= index < len(choices):
                raise ValueError("Số thứ tự không hợp lệ")
            key = f"{prefix}{len(items) + 1:04d}"
            print(key, choices[index])
            params = json.loads(input("Tham số JSON [{}]: ") or "{}")
            items.append(ComponentConfig(key, choices[index], params))

    def show_pipelines(self, items):
        """In danh sách pipeline trong kho"""
        if not items:
            print("Kho chưa có pipeline.")
        for item in items:
            print(item.pipeline_id, item.name, item.updated_at.isoformat())

    def show_logs(self, logs):
        """In nhật ký các lần thực thi của pipeline"""
        if not logs:
            print("Chưa có lần chạy nào.")
        for log in logs:
            print(log.execution_id, log.start_time, log.end_time, log.status, log.error_message or "")

    def show_error(self, message):
        """Hiển thị thông báo lỗi ra màn hình"""
        print(f"Lỗi: {message}")

    def run(self):
        """Chạy vòng lặp menu chính của giao diện console"""
        while True:
            try:
                self.show_menu()
                choice = input("Chọn: ").strip()
                if choice == "0":
                    return
                if choice == "1":
                    name = input("Tên pipeline: ").strip()
                    key = self.service.create_pipeline(name)
                    self.active[key] = name
                    print("Đã tạo bản nháp:", key)
                elif choice == "5":
                    self.show_pipelines(self.service.list_pipelines())
                elif choice in ("2", "3", "4", "6", "7", "8"):
                    self._handle(choice, self.choose_pipeline_id(choice in ("4", "6")))
                else:
                    self.show_error("Lựa chọn không hợp lệ")
            except (EOFError, KeyboardInterrupt):
                return
            except (ETLError, OSError, ValueError) as exc:
                self.show_error(str(exc))

    def _handle(self, choice, key):
        """Xử lý từng thao tác theo lựa chọn menu"""
        if choice == "2":
            if key not in self.active:
                raise ValueError("Cần tạo hoặc tải pipeline trước")
            self.service.configure_pipeline(key, self.read_pipeline_config(key))
            print("Đã áp dụng cấu hình.")
        elif choice == "3":
            self.service.save_pipeline(key)
            print("Đã lưu.")
        elif choice == "4":
            pipeline = self.service.load_pipeline(key)
            self.active[key] = pipeline.name
            print("Đã tải", pipeline.name, list(pipeline.sources), "→", [s.name for s in pipeline.sinks])
        elif choice == "6":
            if input("Xác nhận xóa? [y/N] ").strip().lower() == "y":
                self.service.delete_pipeline(key)
                self.active.pop(key, None)
                self.show_pipelines(self.service.list_pipelines())
        elif choice == "7":
            df = self.service.execute_pipeline(key)
            print(f"Đã ghi {len(df)} dòng.")
            print(df.head(self.preview_rows))
        elif choice == "8":
            self.show_logs(self.service.get_execution_logs(key))
