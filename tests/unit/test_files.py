import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

# Khi chạy riêng file test, Python chỉ thêm thư mục chứa file vào đường dẫn import.
PROJECT_ROOT = Path(__file__).resolve().parents[2]
if not __package__:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.etl_framework.domain.exceptions import SourceError, ValidationError
from src.etl_framework.infrastructure.sources import CSVSource, JSONSource
from src.etl_framework.infrastructure.sinks import CSVSink


class FileTests(unittest.TestCase):
    def setUp(self):
        folder = TemporaryDirectory(dir=".")
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name) / "data"
        self.params = dict(source_id="src", name="input", location=str(self.path))

    def test_csv_quotes_and_unicode(self):
        self.path.write_text('id,name\n001,"Hà, An"', encoding="utf-8")
        source = CSVSource(**self.params)
        CSVSink(sink_id="out", name="out", location=str(self.path)).write(source.read())
        self.assertEqual(source.read().to_dict("records"), [{"id": "001", "name": "Hà, An"}])

    def test_duplicate_headers(self):
        self.path.write_text("id,id\n1,2")
        with self.assertRaises(SourceError):
            CSVSource(**self.params).read()

    def test_wrong_width(self):
        self.path.write_text("id,name\n1")
        with self.assertRaisesRegex(SourceError, "2"):
            CSVSource(**self.params).read()

    def test_json_lines(self):
        self.path.write_text('{"x":1}\n{"y":false}')
        df = JSONSource(**self.params, lines=True).read()
        self.assertEqual(df.to_dict("records"), [{"x": 1, "y": None}, {"x": None, "y": False}])

    def test_json_rejects_scalar_rows(self):
        self.path.write_text("[1, 2]")
        with self.assertRaises(SourceError):
            JSONSource(**self.params).read()

    def test_headerless_cast(self):
        self.path.write_text("001;false")
        schema = {"columns": [{"name": "id", "data_type": "INTEGER"},
                              {"name": "active", "data_type": "BOOLEAN"}]}
        df = CSVSource(**self.params, has_header=False, delimiter=";", schema=schema).read()
        self.assertEqual(df.to_dict("records"), [{"id": 1, "active": False}])

    def test_unique_after_cast(self):
        self.path.write_text("id\n01\n1")
        schema = {"columns": [{"name": "id", "data_type": "INTEGER", "unique": True}]}
        with self.assertRaises(ValidationError):
            CSVSource(**self.params, schema=schema).read()

    def test_required_value(self):
        self.path.write_text('[{"id": null}]')
        schema = {"columns": [{"name": "id", "data_type": "INTEGER", "nullable": False}]}
        with self.assertRaises(ValidationError):
            JSONSource(**self.params, schema=schema).read()


if __name__ == "__main__":
    unittest.main()
