from collections import Counter, defaultdict
from dataclasses import dataclass
from pandas import DataFrame
from src.etl_framework.domain.components import DataTransformer
from src.etl_framework.domain.enums import MergeHow
from src.etl_framework.domain.exceptions import ConfigurationError
from src.etl_framework.domain.exceptions import TransformationError
from .common import check_columns, records


@dataclass
class MergeData(DataTransformer):
    """Phép ghép bảng"""
    right_source_id: str
    left_on: list[str]
    right_on: list[str]
    how: MergeHow = MergeHow.INNER
    suffixes: tuple[str, str] = ("_x", "_y")

    def validate_config(self):
        """Kiểm tra khóa nối, nguồn phụ và hậu tố tên cột."""
        check_columns(self.left_on)
        check_columns(self.right_on)
        self.how = MergeHow(self.how)

        if not self.right_source_id or len(self.left_on) != len(self.right_on):
            raise ConfigurationError("Sai nguồn phụ hoặc số khóa nối")
        if not isinstance(self.suffixes, (tuple, list)) or len(self.suffixes) != 2:
            raise ConfigurationError("Cần hai hậu tố")
        if not all(isinstance(s, str) for s in self.suffixes):
            raise ConfigurationError("Hậu tố phải là chuỗi")

    def transform(self, df, ctx):
        """Nối bảng đang xử lý với bảng của nguồn phụ."""
        self.validate_config()

        if self.right_source_id not in ctx.extra_dfs:
            raise TransformationError(f"Không có nguồn phụ {self.right_source_id}")
        
        right = ctx.extra_dfs[self.right_source_id]
        left_rows = records(df, self.left_on)
        right_rows = records(right, self.right_on)

        # Tìm các tên cột trùng nhau giữa 2 bảng
        shared = {a for a, b in zip(self.left_on, self.right_on) if a == b}
        overlap = (set(df.columns) & set(right.columns)) - shared
        lhs = {c: c + self.suffixes[0] if c in overlap else c for c in df.columns}
        rhs = {c: c + self.suffixes[1] if c in overlap else c for c in right.columns if c not in shared}
        columns = list(lhs.values()) + list(rhs.values())
        if len(set(columns)) != len(columns):
            raise TransformationError("Trùng tên cột sau khi nối")

        def combine(a, b):
            row = {name: a.get(c, b.get(c) if c in shared else None) for c, name in lhs.items()}
            row.update({name: b.get(c) for c, name in rhs.items()})
            return row

        # Mỗi khóa giữ mọi dòng khớp để bảo toàn quan hệ nhiều-nhiều.
        index = defaultdict(list)
        for i, row in enumerate(right_rows):
            key = tuple(row[c] for c in self.right_on)
            if None not in key:
                index[key].append(i)
        result, matched = [], set()
        for row in left_rows:
            matches = index.get(tuple(row[c] for c in self.left_on), [])
            if not matches and self.how in ("LEFT", "OUTER"):
                result.append(combine(row, {}))
            for i in matches:
                matched.add(i)
                result.append(combine(row, right_rows[i]))
        if self.how in ("RIGHT", "OUTER"):
            result.extend(combine({}, r) for i, r in enumerate(right_rows) if i not in matched)
        return DataFrame(result, columns=columns, dtype=object)
