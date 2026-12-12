from enum import StrEnum


class ExecutionStatus(StrEnum):
    """Trạng thái khi ghi log"""
    RUNNING = "RUNNING"
    SUCCESS = "SUCCESS"
    FAILED = "FAILED"


class DataType(StrEnum):
    """Kiểu dữ liệu khi khai báo Schema"""
    STRING = "STRING"
    INTEGER = "INTEGER"
    FLOAT = "FLOAT"
    BOOLEAN = "BOOLEAN"
    DATETIME = "DATETIME"


class FillStrategy(StrEnum):
    """Chiến lược khi dùng FillMissingValues"""
    MEAN = "MEAN"
    MEDIAN = "MEDIAN"
    MODE = "MODE"
    CONSTANT = "CONSTANT"
    FORWARD_FILL = "FORWARD_FILL"
    BACKWARD_FILL = "BACKWARD_FILL"


class KeepPolicy(StrEnum):
    """Chiến lược khi dùng RemoveDuplicates"""
    FIRST = "FIRST"
    LAST = "LAST"
    NONE = "NONE"


class FilterOperator(StrEnum):
    """Chiến lược khi dùng FilterRows"""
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
    """Chiến lược khi dùng NormalizeColumns"""
    MIN_MAX = "MIN_MAX"
    Z_SCORE = "Z_SCORE"
    LOG = "LOG"


class AggregationType(StrEnum):
    """Chiến lược khi dùng AggregateData"""
    SUM = "SUM"
    MEAN = "MEAN"
    COUNT = "COUNT"
    MIN = "MIN"
    MAX = "MAX"
    STD = "STD"


class MergeHow(StrEnum):
    """Chiến lược khi dùng MergeData"""
    INNER = "INNER"
    LEFT = "LEFT"
    RIGHT = "RIGHT"
    OUTER = "OUTER"


class IfExistsStrategy(StrEnum):
    """Chiến lược khi ghi kết quả vào bảng trong SQLite"""
    FAIL = "FAIL"   # Báo lỗi và hủy thao tác ghi nếu bảng đã tồn tại
    REPLACE = "REPLACE" # Drop bảng, tạo lại và ghi data mới
    APPEND = "APPEND"   # Thêm data mới nối tiếp data đã có
