import sqlite3
import sys
import unittest
from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory

from pandas import DataFrame

# Khi chạy riêng file test, Python chỉ thêm thư mục chứa file vào đường dẫn import.
PROJECT_ROOT = Path(__file__).resolve().parents[2]
if not __package__:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.etl_framework.domain.exceptions import SinkError, SourceError, ValidationError
from src.etl_framework.infrastructure.sources import CSVSource, JSONSource
from src.etl_framework.infrastructure.sinks import CSVSink, SQLiteSink


class FileTests(unittest.TestCase):
    """Kiểm thử đọc CSV, JSON, ghi CSV và kiểm tra schema."""

    def setUp(self):
        """Tạo tệp riêng cho mỗi ca và dọn thư mục sau khi chạy."""
        folder = TemporaryDirectory(dir=".")
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name) / "data"
        self.params = dict(source_id="src", name="input", location=str(self.path))

    def test_csv_quotes_and_unicode(self):
        """Giữ chữ tiếng Việt, dấu phẩy trong tên và số 0 đầu mã khi đọc lại CSV."""
        self.path.write_text('id,name\n001,"Hà, An"', encoding="utf-8")
        source = CSVSource(**self.params)
        CSVSink(sink_id="out", name="out", location=str(self.path)).write(source.read())
        self.assertEqual(source.read().to_dict("records"), [{"id": "001", "name": "Hà, An"}])

    def test_duplicate_headers(self):
        """Báo lỗi nếu CSV có hai cột cùng tên."""
        self.path.write_text("id,id\n1,2")
        with self.assertRaises(SourceError):
            CSVSource(**self.params).read()

    def test_wrong_width(self):
        """Báo số dòng khi bản ghi có ít trường hơn tiêu đề."""
        self.path.write_text("id,name\n1")
        with self.assertRaisesRegex(SourceError, "2"):
            CSVSource(**self.params).read()

    def test_json_lines(self):
        """Đọc từng bản ghi JSON Lines và điền None cho trường vắng mặt."""
        self.path.write_text('{"x":1}\n{"y":false}')
        df = JSONSource(**self.params, lines=True).read()
        self.assertEqual(df.to_dict("records"), [{"x": 1, "y": None}, {"x": None, "y": False}])

    def test_json_rejects_scalar_rows(self):
        """Từ chối mảng JSON chứa số thay cho các đối tượng bản ghi."""
        self.path.write_text("[1, 2]")
        with self.assertRaises(SourceError):
            JSONSource(**self.params).read()

    def test_headerless_cast(self):
        """Dùng tên cột trong schema và ép kiểu khi đọc CSV không có tiêu đề."""
        self.path.write_text("001;false")
        schema = {"columns": [{"name": "id", "data_type": "INTEGER"},
                              {"name": "active", "data_type": "BOOLEAN"}]}
        df = CSVSource(**self.params, has_header=False, delimiter=";", schema=schema).read()
        self.assertEqual(df.to_dict("records"), [{"id": 1, "active": False}])

    def test_unique_after_cast(self):
        """Kiểm tra ràng buộc duy nhất sau khi ép kiểu."""
        # Hai chuỗi 01 và 1 đều thành số nguyên 1.
        self.path.write_text("id\n01\n1")
        schema = {"columns": [{"name": "id", "data_type": "INTEGER", "unique": True}]}
        with self.assertRaises(ValidationError):
            CSVSource(**self.params, schema=schema).read()

    def test_required_value(self):
        """Báo lỗi khi cột bắt buộc nhận giá trị null."""
        self.path.write_text('[{"id": null}]')
        schema = {"columns": [{"name": "id", "data_type": "INTEGER", "nullable": False}]}
        with self.assertRaises(ValidationError):
            JSONSource(**self.params, schema=schema).read()


class SQLiteSinkTests(unittest.TestCase):
    """Kiểm thử ghi trực tiếp bằng SQLiteSink."""

    def setUp(self):
        """Tạo đường dẫn cơ sở dữ liệu riêng cho mỗi ca."""
        folder = TemporaryDirectory(dir=".")
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name) / "result.db"

    def _write(self, rows, policy="FAIL"):
        sink = SQLiteSink(sink_id="out", name="SQLite", location=str(self.path),
                          table_name="items", if_exists=policy)
        sink.write(DataFrame(rows, columns=["id", "name"]))

    def _read(self):
        # Mở lại tệp để kiểm tra dữ liệu thực sự đã được lưu.
        with closing(sqlite3.connect(self.path)) as db:
            return db.execute("SELECT id, name FROM items ORDER BY id").fetchall()

    def test_creates_table_and_writes_rows(self):
        """Tạo bảng mới và giữ nguyên chuỗi tiếng Việt cùng giá trị NULL."""
        self._write([(1, "Hà Nội"), (2, None)])
        self.assertEqual(self._read(), [(1, "Hà Nội"), (2, None)])

    def test_append_keeps_existing_rows(self):
        """Ghi thêm dòng và giữ dữ liệu đã có."""
        self._write([(1, "Cũ")])
        self._write([(2, "Mới")], "APPEND")
        self.assertEqual(self._read(), [(1, "Cũ"), (2, "Mới")])

    def test_replace_removes_existing_rows(self):
        """Thay bảng cũ bằng dữ liệu của lần ghi mới."""
        self._write([(1, "Cũ")])
        self._write([(2, "Mới")], "REPLACE")
        self.assertEqual(self._read(), [(2, "Mới")])

    def test_fail_preserves_existing_table(self):
        """Báo lỗi và giữ dữ liệu cũ khi ghi vào bảng đã tồn tại ở chế độ FAIL."""
        self._write([(1, "Cũ")])
        with self.assertRaises(SinkError):
            self._write([(2, "Mới")], "FAIL")
        self.assertEqual(self._read(), [(1, "Cũ")])


if __name__ == "__main__":
    unittest.main()
