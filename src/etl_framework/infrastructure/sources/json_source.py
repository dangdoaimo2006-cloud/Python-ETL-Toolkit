import json
from dataclasses import dataclass
from pathlib import Path
from pandas import DataFrame
from src.etl_framework.domain.components import DataSource
from src.etl_framework.domain.exceptions import ConfigurationError
from src.etl_framework.domain.exceptions import SourceError


@dataclass(kw_only=True)
class JSONSource(DataSource):
    """Đọc dữ liệu từ tệp JSON hoặc JSON Lines."""
    orient: str = "records"
    lines: bool = False
    encoding: str = "utf-8-sig"

    def validate_connection(self):
        """Kiểm tra tệp nguồn và cách tổ chức dữ liệu JSON."""
        if not Path(self.location).is_file():
            raise SourceError(f"Không tìm thấy {self.location}")
        if self.orient not in ("records", "columns", "index", "split"):
            raise ConfigurationError("orient JSON không hợp lệ")
        if not isinstance(self.lines, bool) or self.lines and self.orient != "records":
            raise ConfigurationError("JSON Lines yêu cầu orient=records")

    def _read_data(self):
        """Đưa cấu trúc JSON đã chọn về DataFrame."""
        with Path(self.location).open(encoding=self.encoding) as stream:
            data = [json.loads(s) for s in stream if s.strip()] if self.lines else json.load(stream)
        if self.orient == "index":
            data = list(data.values())
        elif self.orient == "columns":
            if not isinstance(data, dict) or not all(isinstance(v, list) for v in data.values()):
                raise SourceError("Mỗi cột JSON phải là một mảng")
            if len({len(v) for v in data.values()}) > 1:
                raise SourceError("Các cột JSON khác độ dài")
            return DataFrame(data, dtype=object)
        elif self.orient == "split":
            return DataFrame(data["data"], columns=data["columns"], dtype=object)
        if not isinstance(data, list) or not all(isinstance(r, dict) for r in data):
            raise SourceError("JSON cần một mảng các đối tượng")
        columns = list(dict.fromkeys(k for row in data for k in row))
        if not data and self.schema:
            columns = [c.name for c in self.schema.columns]
        return DataFrame([[r.get(c) for c in columns] for r in data], columns=columns, dtype=object)
