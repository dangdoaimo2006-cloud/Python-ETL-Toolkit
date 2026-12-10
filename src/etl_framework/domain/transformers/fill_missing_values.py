from collections import Counter, defaultdict
from dataclasses import dataclass
from typing import Any
from pandas import DataFrame
from src.etl_framework.domain.components import DataTransformer
from src.etl_framework.domain.enums import FillStrategy
from src.etl_framework.domain.exceptions import ConfigurationError
from src.etl_framework.domain.exceptions import TransformationError
from .common import check_columns, records, mean, median


@dataclass
class FillMissingValues(DataTransformer):
    columns: list[str]
    strategy: FillStrategy
    fill_value: Any = None

    def validate_config(self):
        check_columns(self.columns)
        self.strategy = FillStrategy(self.strategy)
        if self.strategy == FillStrategy.CONSTANT and self.fill_value is None:
            raise ConfigurationError("CONSTANT cần fill_value")

    def transform(self, df, ctx):
        self.validate_config()
        rows = records(df, self.columns)
        for col in self.columns:
            values = [r[col] for r in rows if r[col] is not None]
            if len(values) == len(rows):
                continue
            fill = self.fill_value if self.strategy == FillStrategy.CONSTANT else None
            if self.strategy in ("MEAN", "MEDIAN", "MODE"):
                if not values:
                    raise TransformationError(f"Cột {col} không có giá trị để tính")
                if self.strategy == "MEAN":
                    fill = mean(values)
                elif self.strategy == "MEDIAN":
                    fill = median(values)
                else:
                    fill = Counter(values).most_common(1)[0][0]
            sequence = reversed(rows) if self.strategy == "BACKWARD_FILL" else rows
            for row in sequence:
                if row[col] is None:
                    row[col] = fill
                elif self.strategy in ("FORWARD_FILL", "BACKWARD_FILL"):
                    fill = row[col]
        return DataFrame(rows, columns=df.columns, dtype=object)
