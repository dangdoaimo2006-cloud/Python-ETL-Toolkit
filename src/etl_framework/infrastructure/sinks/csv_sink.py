import csv
from dataclasses import dataclass
from pathlib import Path
from tempfile import NamedTemporaryFile
from src.etl_framework.domain.components import DataSink
from src.etl_framework.domain.exceptions import ConfigurationError
from src.etl_framework.domain.exceptions import SinkError
from .common import check_path


@dataclass(kw_only=True)
class CSVSink(DataSink):
    """Xuất dữ liệu pipeline ra tệp CSV."""
    delimiter: str = ","
    encoding: str = "utf-8"
    include_index: bool = False

    def validate_destination(self):
        """Kiểm tra đường dẫn và tùy chọn ghi CSV."""
        check_path(self.location)
        if len(self.delimiter) != 1 or not isinstance(self.include_index, bool):
            raise ConfigurationError("Kiểm tra delimiter và include_index")

    def write(self, df):
        """Ghi tiêu đề và dữ liệu, kèm chỉ số dòng nếu được yêu cầu."""
        self.validate_destination()
        path = Path(self.location)
        temp = None
        try:
            # Ghi xong tệp tạm rồi mới thay tệp đích để tránh ghi dở.
            with NamedTemporaryFile("w", dir=path.parent, encoding=self.encoding,
                                    newline="", delete=False) as stream:
                temp = Path(stream.name)
                writer = csv.writer(stream, delimiter=self.delimiter)
                writer.writerow((["index"] if self.include_index else []) + list(df.columns))
                writer.writerows(df.itertuples(index=self.include_index, name=None))
            temp.replace(path)
        except Exception as exc:
            if temp:
                temp.unlink(missing_ok=True)
            raise SinkError(f"{path}: {exc}", cause=exc) from exc
