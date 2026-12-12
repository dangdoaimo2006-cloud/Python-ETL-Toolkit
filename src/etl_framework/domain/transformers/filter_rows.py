import operator
from dataclasses import dataclass
from typing import Any
from pandas import DataFrame
from src.etl_framework.domain.components import DataTransformer
from src.etl_framework.domain.enums import FilterOperator
from src.etl_framework.domain.exceptions import ConfigurationError
from .common import check_columns, records


COMPARISONS = {
    "EQUALS": operator.eq, "NOT_EQUALS": operator.ne,
    "GREATER_THAN": operator.gt, "GREATER_EQUAL": operator.ge,
    "LESS_THAN": operator.lt, "LESS_EQUAL": operator.le,
    "CONTAINS": operator.contains, "IN_LIST": lambda x, items: x in items,
}


@dataclass
class FilterRows(DataTransformer):
    column: str
    operator: FilterOperator
    value: Any = None

    def validate_config(self):
        check_columns([self.column])
        self.operator = FilterOperator(self.operator)
        if self.operator not in ("IS_NULL", "NOT_NULL") and self.value is None:
            raise ConfigurationError("Thiếu giá trị lọc")
        if self.operator == "IN_LIST" and not isinstance(self.value, list):
            raise ConfigurationError("IN_LIST cần một danh sách")

    def _matches(self, value):
        if self.operator == "IS_NULL":
            return value is None
        if self.operator == "NOT_NULL":
            return value is not None
        return value is not None and COMPARISONS[self.operator](value, self.value)

    def transform(self, df, ctx):
        self.validate_config()
        rows = records(df, [self.column])
        return DataFrame([r for r in rows if self._matches(r[self.column])],
                         columns=df.columns, dtype=object)
