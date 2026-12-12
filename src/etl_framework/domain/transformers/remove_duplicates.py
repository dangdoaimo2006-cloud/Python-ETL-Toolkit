from collections import Counter, defaultdict
from dataclasses import dataclass
from pandas import DataFrame
from src.etl_framework.domain.components import DataTransformer
from src.etl_framework.domain.enums import KeepPolicy
from .common import check_columns, records


@dataclass
class RemoveDuplicates(DataTransformer):
    """Loại bỏ các bản ghi trùng lặp trên danh sách cột đã chọn"""
    subset: list[str] | None = None
    keep: KeepPolicy = KeepPolicy.FIRST

    def validate_config(self):
        """Kiểm tra các cột dùng để xét trùng và cách giữ dòng."""
        if self.subset is not None:
            check_columns(self.subset)
        self.keep = KeepPolicy(self.keep)

    def transform(self, df, ctx):
        """Xét trùng theo khóa cột và giữ thứ tự gốc của các dòng còn lại."""
        self.validate_config()
        columns = self.subset or list(df.columns)
        rows = records(df, columns)
        positions = defaultdict(list)
        for i, row in enumerate(rows):
            # Tìm index các bản ghi giống nhau tại các hàng dựa trên subset đang xét
            positions[tuple(row[c] for c in columns)].append(i)

        chosen = [] # Mảng lưu index các bản ghi giữ lại
        for ids in positions.values():
            # Nếu chọn chế độ "NONE" và nhóm này có từ 2 dòng trùng nhau trở lên -> Bỏ qua
            if self.keep == "NONE" and len(ids) > 1:
                continue
            # Chọn vị trí dòng cần giữ lại trong nhóm
            if self.keep == "LAST":
                selected_index = ids[-1]  # Lấy dòng xuất hiện cuối cùng
            else:
                selected_index = ids[0]   # Lấy dòng xuất hiện đầu tiên
            chosen.append(selected_index)
        # Sắp xếp lại các vị trí theo thứ tự tăng dần để giữ đúng thứ tự gốc của bảng
        chosen.sort()
        return DataFrame([rows[i] for i in chosen], columns=df.columns, dtype=object)
