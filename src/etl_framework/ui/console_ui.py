import json
from pathlib import Path
from src.etl_framework.application.etl_service import ETLService
from src.etl_framework.domain.config import PipelineConfig
from src.etl_framework.domain.exceptions import ETLError

from .pipeline_wizard import PipelineWizard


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
        print("\n=== QUẢN LÝ PIPELINE ETL ===")
        print("1. Tạo pipeline mới       2. Cấu hình pipeline")
        print("3. Lưu cấu hình           4. Tải pipeline đã lưu")
        print("5. Xem kho cấu hình       6. Xóa pipeline đã lưu")
        print("7. Chạy pipeline          8. Xem nhật ký")
        print("0. Thoát")

    def choose_pipeline_id(self, saved=False):
        """Chọn pipeline theo số thứ tự hoặc mã."""
        if saved:
            items = [(item.pipeline_id, item.name) for item in self.service.list_pipelines()]
        else:
            items = list(self.active.items())
        if not items:
            print("Kho chưa có pipeline đã lưu." if saved else
                  "Phiên chưa có pipeline. Chọn 1 để tạo hoặc 4 để tải.")
            return None
        print("Pipeline đã lưu" if saved else "Pipeline trong phiên")
        for number, (key, name) in enumerate(items, 1):
            print(f"  {number}. {name} [{key}]")
        by_code = {key.casefold(): key for key, _ in items}
        while True:
            choice = input("Chọn số thứ tự hoặc nhập mã (Enter để quay lại): ").strip()
            if not choice:
                return None
            if choice.casefold() in by_code:
                return by_code[choice.casefold()]
            if choice.isascii() and choice.isdecimal() and len(choice) <= len(str(len(items))):
                number = int(choice)
                if 1 <= number <= len(items):
                    return items[number - 1][0]
            self.show_error("Hãy chọn pipeline có trong danh sách.")

    def read_pipeline_config(self, pipeline_id):
        """Đọc cấu hình pipeline từ tệp JSON hoặc nhập từng thành phần"""
        print("Nhập + để cấu hình từng bước hoặc nhập đường dẫn tệp JSON.")
        print(f"Enter dùng cấu hình mẫu ({self.default_config}). Nhập 0 để quay lại.")
        path = input("Cách cấu hình: ").strip().strip('"')
        if path == "0":
            return None
        if path == "+":
            return PipelineWizard(pipeline_id, self.active[pipeline_id]).run()
        # Đọc tệp JSON và gắn lại mã, tên theo bản nháp đang chọn
        data = json.loads(Path(path or self.default_config).read_text(encoding="utf-8-sig"))
        if not isinstance(data, dict):
            raise ValueError("Cấu hình phải là đối tượng JSON")
        data.update(pipeline_id=pipeline_id, name=self.active[pipeline_id])
        return PipelineConfig.from_dict(data)

    def show_pipelines(self, items):
        """In danh sách pipeline trong kho"""
        if not items:
            print("Kho chưa có pipeline.")
        for item in items:
            print(f"  {item.name} [{item.pipeline_id}] · Cập nhật {item.updated_at.isoformat(timespec='seconds')}")

    def show_logs(self, logs):
        """In nhật ký các lần thực thi của pipeline"""
        if not logs:
            print("Chưa có lần chạy nào.")
        for log in logs:
            status = {"SUCCESS": "Thành công", "FAILED": "Thất bại", "RUNNING": "Đang chạy"}
            print(f"  {log.execution_id} · {status.get(log.status, log.status)}")
            print(f"    Bắt đầu {log.start_time.isoformat(timespec='seconds')}")
            if log.end_time:
                print(f"    Kết thúc {log.end_time.isoformat(timespec='seconds')}")
            if log.error_message:
                print(f"    Lỗi: {log.error_message}")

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
                    name = input("Tên pipeline (Enter để quay lại): ").strip()
                    if not name:
                        continue
                    key = self.service.create_pipeline(name)
                    self.active[key] = name
                    print(f"Đã tạo {name} [{key}]. Chọn 2 để cấu hình.")
                elif choice == "5":
                    self.show_pipelines(self.service.list_pipelines())
                elif choice in ("2", "3", "4", "6", "7", "8"):
                    key = self.choose_pipeline_id(saved=choice in ("4", "6"))
                    if key is not None:
                        self._handle(choice, key)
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
            config = self.read_pipeline_config(key)
            if config is None:
                print("Đã hủy cấu hình.")
                return
            self.service.configure_pipeline(key, config)
            print("Đã áp dụng cấu hình.")
        elif choice == "3":
            self.service.save_pipeline(key)
            print(f"Đã lưu pipeline [{key}].")
        elif choice == "4":
            pipeline = self.service.load_pipeline(key)
            self.active[key] = pipeline.name
            print(f"Đã tải {pipeline.name} [{key}] vào phiên. Chọn 7 để chạy.")
        elif choice == "6":
            if input(f"Xóa cấu hình pipeline [{key}] khỏi kho? [y/N] ").strip().lower() == "y":
                self.service.delete_pipeline(key)
                self.active.pop(key, None)
                print(f"Đã xóa pipeline [{key}].")
                self.show_pipelines(self.service.list_pipelines())
            else:
                print("Đã hủy xóa.")
        elif choice == "7":
            df = self.service.execute_pipeline(key)
            print(f"Đã ghi {len(df)} dòng.")
            if len(df):
                print(f"Xem trước {min(len(df), self.preview_rows)} dòng")
                print(df.head(self.preview_rows).to_string(index=False))
        elif choice == "8":
            self.show_logs(self.service.get_execution_logs(key))
