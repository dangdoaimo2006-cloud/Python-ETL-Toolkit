import sqlite3
from contextlib import closing
from dataclasses import dataclass
from datetime import datetime
from src.etl_framework.domain.components import DataSink
from src.etl_framework.domain.enums import IfExistsStrategy
from src.etl_framework.domain.exceptions import ConfigurationError
from src.etl_framework.domain.exceptions import SinkError
from .common import check_path


def quote(identifier: str) -> str:
    """Đặt dấu nháy cho tên bảng hoặc tên cột SQLite."""
    return '"' + identifier.replace('"', '""') + '"'


@dataclass(kw_only=True)
class SQLiteSink(DataSink):
    """Ghi kết quả pipeline vào bảng SQLite."""
    table_name: str
    if_exists: IfExistsStrategy = IfExistsStrategy.FAIL

    def validate_destination(self):
        """Kiểm tra đường dẫn, tên bảng và chế độ ghi."""
        check_path(self.location)
        self.if_exists = IfExistsStrategy(self.if_exists)
        if not self.table_name.strip():
            raise ConfigurationError("Thiếu tên bảng SQLite")

    def write(self, df):
        """Tạo, thay thế hoặc ghi thêm dữ liệu theo chế độ đã chọn."""
        self.validate_destination()
        table = quote(self.table_name)
        columns = ", ".join(quote(c) for c in df.columns)
        markers = ", ".join("?" for _ in df.columns)
        rows = (tuple(v.isoformat() if isinstance(v, datetime) else v for v in row)
                for row in df.itertuples(index=False, name=None))
        try:
            with closing(sqlite3.connect(self.location)) as db, db:
                # Gộp việc tạo bảng và chèn dữ liệu trong cùng giao dịch.
                db.execute("BEGIN")
                if self.if_exists == IfExistsStrategy.REPLACE:
                    db.execute(f"DROP TABLE IF EXISTS {table}")
                guard = "IF NOT EXISTS" if self.if_exists == IfExistsStrategy.APPEND else ""
                db.execute(f"CREATE TABLE {guard} {table} ({columns})")
                db.executemany(f"INSERT INTO {table} ({columns}) VALUES ({markers})", rows)
        except sqlite3.Error as exc:
            raise SinkError(f"{self.table_name}: {exc}", cause=exc) from exc
