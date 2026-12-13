import sys
import unittest
from pathlib import Path

from pandas import DataFrame

# Khi chạy riêng file test, Python chỉ thêm thư mục chứa file vào đường dẫn import.
PROJECT_ROOT = Path(__file__).resolve().parents[2]
if not __package__:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.etl_framework.domain.pipeline_context import PipelineContext
from src.etl_framework.domain.exceptions import TransformationError
from src.etl_framework.domain.transformers import AggregateData
from src.etl_framework.domain.transformers import FillMissingValues
from src.etl_framework.domain.transformers import FilterRows
from src.etl_framework.domain.transformers import MergeData
from src.etl_framework.domain.transformers import NormalizeColumns
from src.etl_framework.domain.transformers import RemoveDuplicates


class TransformerTests(unittest.TestCase):
    """Kiểm thử kết quả và các trường hợp lỗi của sáu bộ biến đổi."""

    def setUp(self):
        """Tạo ngữ cảnh và bảng mẫu mới cho mỗi ca kiểm thử."""
        self.ctx = PipelineContext("test")
        self.params = {"transformer_id": "step", "name": "step"}
        self.df = DataFrame({"x": [1, None, 3, 3]}, dtype=object)

    def test_fill(self):
        """Kiểm tra sáu cách điền ô trống và xác nhận bảng gốc giữ nguyên."""
        cases = {"MEAN": 7 / 3, "MEDIAN": 3, "MODE": 3, "FORWARD_FILL": 1,
                 "BACKWARD_FILL": 3, "CONSTANT": 0}
        for strategy, expected in cases.items():
            with self.subTest(strategy=strategy):
                step = FillMissingValues(["x"], strategy, 0, **self.params)
                self.assertEqual(step.transform(self.df, self.ctx).at[1, "x"], expected)
        self.assertIsNone(self.df.at[1, "x"])

    def test_duplicate_policies(self):
        """Kiểm tra các chế độ giữ dòng đầu, giữ dòng cuối và bỏ nhóm trùng."""
        # Cột x xác định nhóm trùng, cột id cho biết dòng nào còn lại.
        df = DataFrame({"x": [1, 2, 1], "id": [1, 2, 3]}, dtype=object)
        for keep, ids in {"FIRST": [1, 2], "LAST": [2, 3], "NONE": [2]}.items():
            step = RemoveDuplicates(["x"], keep, **self.params)
            self.assertEqual(list(step.transform(df, self.ctx)["id"]), ids)

    def test_filter(self):
        """Đối chiếu số dòng khớp với từng toán tử lọc."""
        for op, target, size in [
            ("EQUALS", 3, 2), ("NOT_EQUALS", 3, 1), ("GREATER_THAN", 1, 2),
            ("GREATER_EQUAL", 1, 3), ("LESS_THAN", 3, 1), ("LESS_EQUAL", 3, 3),
            ("IN_LIST", [1], 1), ("IS_NULL", None, 1), ("NOT_NULL", None, 3),
        ]:
            step = FilterRows("x", op, target, **self.params)
            self.assertEqual(len(step.transform(self.df, self.ctx)), size, op)
        step = FilterRows("x", "CONTAINS", "à", **self.params)
        self.assertEqual(len(step.transform(DataFrame({"x": ["Hà", "An"]}), self.ctx)), 1)

    def test_normalization(self):
        """So sánh kết quả Min-Max và Z-score với giá trị tính trước."""
        df = DataFrame({"x": [1, 3]}, dtype=object)
        for method, expected in [("MIN_MAX", [0, 1]), ("Z_SCORE", [-1, 1])]:
            step = NormalizeColumns(["x"], method, **self.params)
            self.assertEqual(list(step.transform(df, self.ctx)["x"]), expected)

    def test_log_domain(self):
        """Báo lỗi khi áp dụng logarit cho giá trị 0."""
        step = NormalizeColumns(["x"], "LOG", **self.params)
        with self.assertRaises(TransformationError):
            step.transform(DataFrame({"x": [0]}), self.ctx)

    def test_aggregations(self):
        """Kiểm tra các phép tổng hợp trong một nhóm có ô trống."""
        # COUNT chỉ đếm hai giá trị có dữ liệu trong cột x.
        df = DataFrame({"key": ["a"] * 3, "x": [1, 3, None]}, dtype=object)
        for op, expected in {"SUM": 4, "MEAN": 2, "STD": 1, "MIN": 1, "MAX": 3, "COUNT": 2}.items():
            step = AggregateData(["key"], {"x": op}, **self.params)
            self.assertEqual(step.transform(df, self.ctx).at[0, "x"], expected)

    def test_many_to_many(self):
        """Kiểm tra số dòng, hậu tố cột và khóa khi nối nhiều-nhiều."""
        # Mỗi bảng có hai dòng mang khóa 1, tạo bốn cặp khớp.
        left = DataFrame({"k": [1, 1, 2], "v": ["a", "b", "c"]})
        self.ctx.extra_dfs["r"] = DataFrame({"k": [1, 1, 3], "v": ["d", "e", "f"]})
        for how, count in {"INNER": 4, "LEFT": 5, "RIGHT": 5, "OUTER": 6}.items():
            step = MergeData("r", ["k"], ["k"], how, **self.params)
            result = step.transform(left, self.ctx)
            self.assertEqual(len(result), count)
            self.assertEqual(list(result.columns), ["k", "v_x", "v_y"])
            if how in ("RIGHT", "OUTER"):
                self.assertEqual(result.at[count - 1, "k"], 3)

    def test_missing_column_on_empty_frame(self):
        """Báo lỗi thiếu cột kể cả khi bảng không có dòng nào."""
        with self.assertRaises(TransformationError):
            FilterRows("y", "IS_NULL", **self.params).transform(DataFrame(columns=["x"]), self.ctx)


if __name__ == "__main__":
    unittest.main()
