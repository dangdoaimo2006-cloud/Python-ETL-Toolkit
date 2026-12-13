import csv
from dataclasses import dataclass
from pathlib import Path
from pandas import DataFrame
from src.etl_framework.domain.components import DataSource
from src.etl_framework.domain.exceptions import ConfigurationError
from src.etl_framework.domain.exceptions import SourceError


@dataclass(kw_only=True)
class CSVSource(DataSource):
    """Đọc tệp CSV thành bảng dữ liệu."""
    delimiter: str = ","
    has_header: bool = True
    encoding: str = "utf-8-sig"

    def validate_connection(self):
        """Kiểm tra tệp nguồn và tùy chọn định dạng CSV."""
        if not Path(self.location).is_file():
            raise SourceError(f"Không tìm thấy {self.location}")
        if len(self.delimiter) != 1 or not isinstance(self.has_header, bool):
            raise ConfigurationError("Kiểm tra delimiter và has_header")

    def _read_data(self):
        """Xác định tên cột rồi đọc những dòng có đúng số trường."""
        with Path(self.location).open(encoding=self.encoding, newline="") as stream:
            reader = csv.reader(stream, delimiter=self.delimiter, strict=True)
            first = next(reader, [])
            if self.has_header:
                columns = first
            elif self.schema:
                columns = [c.name for c in self.schema.columns]
            else:
                columns = [f"column_{i + 1}" for i in range(len(first))]
            if not columns or not all(columns) or len(set(columns)) != len(columns):
                raise SourceError("CSV thiếu tiêu đề hoặc có tên cột trùng, rỗng")
            rows = []
            # Khi không có tiêu đề, dòng đầu vẫn là dữ liệu.
            if first and not self.has_header:
                if len(first) != len(columns):
                    raise SourceError("CSV sai số cột tại dòng 1")
                rows.append(first)
            for values in reader:
                if not values:
                    continue
                if len(values) != len(columns):
                    raise SourceError(f"CSV sai số cột tại dòng {reader.line_num}")
                rows.append(values)
        return DataFrame([[v if v != "" else None for v in row] for row in rows],
                         columns=columns, dtype=object)
