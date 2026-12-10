from enum import StrEnum


class ExecutionStatus(StrEnum):
    RUNNING = "RUNNING"
    SUCCESS = "SUCCESS"
    FAILED = "FAILED"


class DataType(StrEnum):
    STRING = "STRING"
    INTEGER = "INTEGER"
    FLOAT = "FLOAT"
    BOOLEAN = "BOOLEAN"
    DATETIME = "DATETIME"


class FillStrategy(StrEnum):
    MEAN = "MEAN"
    MEDIAN = "MEDIAN"
    MODE = "MODE"
    CONSTANT = "CONSTANT"
    FORWARD_FILL = "FORWARD_FILL"
    BACKWARD_FILL = "BACKWARD_FILL"


class KeepPolicy(StrEnum):
    FIRST = "FIRST"
    LAST = "LAST"
    NONE = "NONE"


class FilterOperator(StrEnum):
    EQUALS = "EQUALS"
    NOT_EQUALS = "NOT_EQUALS"
    GREATER_THAN = "GREATER_THAN"
    GREATER_EQUAL = "GREATER_EQUAL"
    LESS_THAN = "LESS_THAN"
    LESS_EQUAL = "LESS_EQUAL"
    CONTAINS = "CONTAINS"
    IN_LIST = "IN_LIST"
    IS_NULL = "IS_NULL"
    NOT_NULL = "NOT_NULL"


class NormalizeMethod(StrEnum):
    MIN_MAX = "MIN_MAX"
    Z_SCORE = "Z_SCORE"
    LOG = "LOG"


class AggregationType(StrEnum):
    SUM = "SUM"
    MEAN = "MEAN"
    COUNT = "COUNT"
    MIN = "MIN"
    MAX = "MAX"
    STD = "STD"


class MergeHow(StrEnum):
    INNER = "INNER"
    LEFT = "LEFT"
    RIGHT = "RIGHT"
    OUTER = "OUTER"


class IfExistsStrategy(StrEnum):
    FAIL = "FAIL"
    REPLACE = "REPLACE"
    APPEND = "APPEND"
