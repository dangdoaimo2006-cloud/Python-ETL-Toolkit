from collections import Counter, defaultdict
from dataclasses import dataclass
from pandas import DataFrame
from src.etl_framework.domain.components import DataTransformer
from src.etl_framework.domain.enums import AggregationType
from src.etl_framework.domain.exceptions import ConfigurationError
from .common import check_columns, records, mean, std


@dataclass
class AggregateData(DataTransformer):
    """Tổng hợp dữ liệu dựa trên nhóm đã chọn"""
    group_by: list[str]
    aggregations: dict[str, AggregationType]

    def validate_config(self):
        """Kiểm tra cột nhóm và phép tổng hợp đã chọn."""
        check_columns(self.group_by)
        if not isinstance(self.aggregations, dict) or not self.aggregations:
            raise ConfigurationError("Thiếu phép tổng hợp")
        if set(self.group_by).intersection(self.aggregations):
            raise ConfigurationError("Cột nhóm trùng cột tổng hợp")
        self.aggregations = {k: AggregationType(v) for k, v in self.aggregations.items()}

    def transform(self, df, ctx):
        """Gom các dòng theo khóa rồi tính giá trị tổng hợp cho từng nhóm."""
        self.validate_config()

        columns = self.group_by + list(self.aggregations)
        groups = defaultdict(list)

        for row in records(df, columns):
            groups[tuple(row[c] for c in self.group_by)].append(row)

        functions = {"SUM": sum, "MEAN": mean, "MIN": min, "MAX": max, "STD": std}
        
        result = []
        for key, group in groups.items():
            item = dict(zip(self.group_by, key))
            for col, op in self.aggregations.items():
                values = [r[col] for r in group if r[col] is not None]
                if op == "COUNT":
                    item[col] = len(values)
                else:
                    item[col] = functions[op](values) if values else None
            result.append(item)
        return DataFrame(result, columns=columns, dtype=object)
