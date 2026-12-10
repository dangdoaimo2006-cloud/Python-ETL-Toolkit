from collections import Counter, defaultdict
from dataclasses import dataclass
from pandas import DataFrame
from src.etl_framework.domain.components import DataTransformer
from src.etl_framework.domain.enums import KeepPolicy
from .common import check_columns, records


@dataclass
class RemoveDuplicates(DataTransformer):
    subset: list[str] | None = None
    keep: KeepPolicy = KeepPolicy.FIRST

    def validate_config(self):
        if self.subset is not None:
            check_columns(self.subset)
        self.keep = KeepPolicy(self.keep)

    def transform(self, df, ctx):
        self.validate_config()
        columns = self.subset or list(df.columns)
        rows = records(df, columns)
        positions = defaultdict(list)
        for i, row in enumerate(rows):
            positions[tuple(row[c] for c in columns)].append(i)
        chosen = sorted(ids[-1 if self.keep == "LAST" else 0] for ids in positions.values()
                        if self.keep != "NONE" or len(ids) == 1)
        return DataFrame([rows[i] for i in chosen], columns=df.columns, dtype=object)
