import json
import sqlite3
import unittest
from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from src.etl_framework.main import build_service
from src.etl_framework.domain.exceptions import ConfigurationError, PipelineNotFoundError, SinkError, ValidationError
from src.etl_framework.domain.config import PipelineConfig
from src.etl_framework.ui.console_ui import ETLConsoleUI


class PipelineTests(unittest.TestCase):
    """Kiểm thử tích hợp toàn bộ luồng quản lý, thực thi và console"""
    def setUp(self):
        # Dùng thư mục tạm riêng để không ảnh hưởng dữ liệu mẫu của dự án
        folder = TemporaryDirectory(dir=".")
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.service = build_service(self.root / "repo")
        self.key = self.service.create_pipeline("Demo")
        # Trỏ nguồn sang tests/fixtures và đích sang thư mục tạm
        data = json.loads(Path("data/pipelines/demo.json").read_text(encoding="utf-8-sig"))
        for source in data["source_configs"]:
            params = source["params"]
            params["location"] = str(Path("tests/fixtures") / Path(params["location"]).name)
        data.update(name="Demo", pipeline_id=self.key)
        self.config = PipelineConfig.from_dict(data)
        self.csv = self.root / "result.csv"
        self.db = self.root / "result.db"
        self.config.sink_configs[0].params["location"] = str(self.csv)
        self.config.sink_configs[1].params["location"] = str(self.db)
        self.service.configure_pipeline(self.key, self.config)

    def test_cancel_at_review(self):
        """Hủy sau khi xem lại vẫn dùng được cấu hình cũ."""
        self.check_wizard(str(self.csv), "5", "Đã hủy cấu hình.")

    def test_invalid_wizard_destination(self):
        """Đích trùng nguồn phải bị từ chối trước khi thay pipeline."""
        self.check_wizard("tests/fixtures/orders.csv", "1", "Đích ghi trùng")

    def check_wizard(self, target, choice, expected):
        """Chạy từ menu chính và kiểm tra pipeline trong phiên sau khi quay lại."""
        ui = ETLConsoleUI(self.service)
        ui.active[self.key] = "Demo"
        answers = ["2", "1", "+", "1", "tests/fixtures/orders.csv", "", "", "", "",
                   "", "", "1", target, "", "", "", "", choice, "0"]
        with patch("builtins.input", side_effect=answers), patch("builtins.print") as output:
            ui.run()
        self.assertTrue(any(expected in str(call) for call in output.call_args_list))
        self.assertEqual(len(self.service.execute_pipeline(self.key)), 2)

    def test_end_to_end(self):
        """Kiểm tra chạy pipeline hoàn chỉnh từ đầu tới cuối"""
        df = self.service.execute_pipeline(self.key)
        self.assertEqual(list(df["amount"]), [120, 80])
        self.assertEqual(self.csv.read_text(encoding="utf-8"),
                         Path("tests/fixtures/expected.csv").read_text(encoding="utf-8"))
        with closing(sqlite3.connect(self.db)) as db:
            self.assertEqual(db.execute("SELECT sum(amount) FROM totals").fetchone(), (200,))
        self.assertEqual(self.service.get_execution_logs(self.key)[0].status, "SUCCESS")

    def test_restore_in_new_session(self):
        """Kiểm tra lưu rồi tải lại pipeline trong phiên mới"""
        self.service.save_pipeline(self.key)
        fresh = build_service(self.root / "repo")
        self.assertEqual(fresh.list_pipelines()[0].pipeline_id, self.key)
        with self.assertRaises(PipelineNotFoundError):
            fresh.execute_pipeline(self.key)
        fresh.load_pipeline(self.key)
        self.assertEqual(len(fresh.execute_pipeline(self.key)), 2)

    def test_bad_config_keeps_session(self):
        """Cấu hình lỗi không được làm hỏng pipeline đang hợp lệ trong phiên"""
        self.config.transformer_configs[0].type = "Unknown"
        with self.assertRaises(ConfigurationError):
            self.service.configure_pipeline(self.key, self.config)
        self.assertEqual(len(self.service.execute_pipeline(self.key)), 2)

    def test_failed_delete_keeps_session(self):
        """Xóa thất bại không được xóa mất pipeline đang có trong phiên"""
        with self.assertRaises(PipelineNotFoundError):
            self.service.delete_pipeline(self.key)
        self.assertEqual(len(self.service.execute_pipeline(self.key)), 2)

    def test_delete_removes_session(self):
        """Xóa thành công phải gỡ pipeline khỏi cả kho và phiên"""
        self.service.save_pipeline(self.key)
        self.service.delete_pipeline(self.key)
        self.assertEqual(self.service.list_pipelines(), [])
        with self.assertRaises(PipelineNotFoundError):
            self.service.execute_pipeline(self.key)

    def test_failure_logged_before_write(self):
        """Lỗi kiểm tra dữ liệu đầu vào phải ghi log FAILED và không tạo tệp đích"""
        bad = self.root / "bad.csv"
        bad.write_text("order_id,customer_id,amount\nx,01,2")
        self.config.source_configs[0].params["location"] = str(bad)
        self.service.configure_pipeline(self.key, self.config)
        with self.assertRaises(ValidationError):
            self.service.execute_pipeline(self.key)
        log = self.service.get_execution_logs(self.key)[0]
        self.assertEqual(log.status, "FAILED")
        self.assertIn("order_id", log.error_message)
        self.assertFalse(self.csv.exists())

    def test_draft_cannot_run(self):
        """Bản nháp chưa cấu hình không thể chạy và phải ghi log thất bại"""
        key = self.service.create_pipeline("draft")
        with self.assertRaises(ConfigurationError):
            self.service.execute_pipeline(key)
        self.assertEqual(self.service.get_execution_logs(key)[0].status, "FAILED")
        self.assertFalse(self.service.get_execution_logs(self.key))

    def test_sqlite_policies(self):
        """Kiểm tra chính sách FAIL và APPEND khi ghi vào bảng SQLite"""
        for policy in ("FAIL", "APPEND"):
            self.config.sink_configs[1].params["if_exists"] = policy
            self.service.configure_pipeline(self.key, self.config)
            self.service.execute_pipeline(self.key)
            if policy == "FAIL":
                with self.assertRaises(SinkError):
                    self.service.execute_pipeline(self.key)
        with closing(sqlite3.connect(self.db)) as db:
            self.assertEqual(db.execute("SELECT count(*) FROM totals").fetchone(), (4,))

    def test_console(self):
        """Kiểm tra luồng tải, chạy và xem nhật ký qua console"""
        self.service.save_pipeline(self.key)
        answers = ["7", "4", "99", "1", "7", self.key.lower(), "8", "1", "6", "", "0"]
        with patch("builtins.input", side_effect=answers), patch("builtins.print"):
            ETLConsoleUI(build_service(self.root / "repo")).run()
        self.assertTrue(self.csv.exists())
        self.assertEqual(self.service.list_pipelines()[0].pipeline_id, self.key)

    def test_console_manual_setup(self):
        """Kiểm tra nhập cấu hình từng bước trên console"""
        answers = [
            "+", "1", "tests/fixtures/orders.csv", "", "", "", "y",
            "3", "3", "", "", "",
            "3", "3", "3", "100", "",
            "1", str(self.csv), "", "", "", "", "1",
        ]
        ui = ETLConsoleUI(self.service)
        ui.active[self.key] = "Demo"
        with patch("builtins.input", side_effect=answers), patch("builtins.print"):
            config = ui.read_pipeline_config(self.key)
        self.service.configure_pipeline(self.key, config)
        self.assertEqual(config.source_configs[0].id, "SRC0001")
        self.assertEqual(config.sink_configs[0].id, "SINK0001")
        self.assertEqual(list(self.service.execute_pipeline(self.key)["amount"]), [120])

    def test_console_cancel_configuration(self):
        """Quay lại từ màn hình cấu hình và giữ pipeline đang dùng."""
        ui = ETLConsoleUI(self.service)
        ui.active[self.key] = "Demo"
        with patch("builtins.input", side_effect=["0"]), patch("builtins.print"):
            ui._handle("2", self.key)
        self.assertEqual(len(self.service.execute_pipeline(self.key)), 2)

    def test_short_ids_after_restart(self):
        """Kiểm tra cấp mã ngắn PIPE/RUN không bị trùng sau khi khởi động lại"""
        self.assertEqual(self.key, "PIPE0001")
        self.service.save_pipeline(self.key)
        fresh = build_service(self.root / "repo")
        self.assertEqual(fresh.create_pipeline("New"), "PIPE0002")
        fresh.load_pipeline(self.key)
        fresh.execute_pipeline(self.key)
        log = fresh.get_execution_logs(self.key)[0]
        self.assertRegex(log.execution_id, r"^RUN[0-9]{4,}$")
        fresh.delete_pipeline(self.key)
        self.assertEqual(fresh.create_pipeline("Next"), "PIPE0003")

    def test_mixed_component_ids(self):
        """Kiểm tra tự cấp mã thành phần còn thiếu khi trộn lẫn với mã có sẵn"""
        data = self.config.to_dict()
        data["transformer_configs"][0].pop("id")
        data["transformer_configs"][1]["id"] = "TRANS0001"
        data["sink_configs"][0]["id"] = "legacy"
        config = PipelineConfig.from_dict(data)
        self.assertEqual(config.transformer_configs[0].id, "TRANS0002")
        self.assertEqual(config.sink_configs[0].id, "legacy")

    def test_reject_overwriting_source(self):
        """Từ chối cấu hình nếu đường dẫn đích trùng với tệp nguồn"""
        self.config.sink_configs[0].params["location"] = self.config.source_configs[0].params["location"]
        with self.assertRaises(ConfigurationError):
            self.service.configure_pipeline(self.key, self.config)
