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
    def setUp(self):
        self.ctx = PipelineContext("test")
        self.params = {"transformer_id": "step", "name": "step"}
        self.df = DataFrame({"x": [1, None, 3, 3]}, dtype=object)

    def test_fill(self):
        cases = {"MEAN": 7 / 3, "MEDIAN": 3, "MODE": 3, "FORWARD_FILL": 1,
                 "BACKWARD_FILL": 3, "CONSTANT": 0}
        for strategy, expected in cases.items():
            with self.subTest(strategy=strategy):
                step = FillMissingValues(["x"], strategy, 0, **self.params)
                self.assertEqual(step.transform(self.df, self.ctx).at[1, "x"], expected)
        self.assertIsNone(self.df.at[1, "x"])

    def test_duplicate_policies(self):
        df = DataFrame({"x": [1, 2, 1], "id": [1, 2, 3]}, dtype=object)
        for keep, ids in {"FIRST": [1, 2], "LAST": [2, 3], "NONE": [2]}.items():
            step = RemoveDuplicates(["x"], keep, **self.params)
            self.assertEqual(list(step.transform(df, self.ctx)["id"]), ids)

    def test_filter(self):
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
        df = DataFrame({"x": [1, 3]}, dtype=object)
        for method, expected in [("MIN_MAX", [0, 1]), ("Z_SCORE", [-1, 1])]:
            step = NormalizeColumns(["x"], method, **self.params)
            self.assertEqual(list(step.transform(df, self.ctx)["x"]), expected)

    def test_log_domain(self):
        step = NormalizeColumns(["x"], "LOG", **self.params)
        with self.assertRaises(TransformationError):
            step.transform(DataFrame({"x": [0]}), self.ctx)

    def test_aggregations(self):
        df = DataFrame({"key": ["a"] * 3, "x": [1, 3, None]}, dtype=object)
        for op, expected in {"SUM": 4, "MEAN": 2, "STD": 1, "MIN": 1, "MAX": 3, "COUNT": 2}.items():
            step = AggregateData(["key"], {"x": op}, **self.params)
            self.assertEqual(step.transform(df, self.ctx).at[0, "x"], expected)

    def test_many_to_many(self):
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
        with self.assertRaises(TransformationError):
            FilterRows("y", "IS_NULL", **self.params).transform(DataFrame(columns=["x"]), self.ctx)


if __name__ == "__main__":
    unittest.main()
