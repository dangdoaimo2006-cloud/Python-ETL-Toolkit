import math
from dataclasses import dataclass
from pandas import DataFrame
from src.etl_framework.domain.components import DataTransformer
from src.etl_framework.domain.enums import NormalizeMethod
from src.etl_framework.domain.exceptions import TransformationError
from .common import check_columns, records, mean, std


@dataclass
class NormalizeColumns(DataTransformer):
    """Chuẩn hóa dữ liệu trên các cột được chọn"""
    columns: list[str]
    method: NormalizeMethod

    def validate_config(self):
        """Kiểm tra cột và phương pháp chuẩn hóa."""
        check_columns(self.columns)
        self.method = NormalizeMethod(self.method)

    def transform(self, df, ctx):
        """Chuẩn hóa các giá trị có dữ liệu trong những cột đã chọn."""
        self.validate_config()
        rows = records(df, self.columns)

        for col in self.columns:
            values = [r[col] for r in rows if r[col] is not None]
            if not values:
                continue
            if self.method == "MIN_MAX":
                offset, scale = min(values), max(values) - min(values)
            elif self.method == "Z_SCORE":
                offset, scale = mean(values), std(values)
            elif min(values) <= 0:
                raise TransformationError(f"LOG yêu cầu {col} > 0")
            for row in rows:
                x = row[col]
                if x is not None:
                    if self.method == "LOG":
                        row[col] = math.log(x)
                    else:
                        row[col] = (x - offset) / scale if scale else 0.0   # Nếu scale = 0 thì giá trị chuẩn hóa bằng 0
        return DataFrame(rows, columns=df.columns, dtype=object)
