import math
from src.etl_framework.domain.exceptions import ConfigurationError
from src.etl_framework.domain.exceptions import TransformationError


def check_columns(names):
    """Kiểm tra danh sách tên cột và cột bị trùng"""
    if not isinstance(names, list) or not names or not all(isinstance(n, str) and n for n in names):
        raise ConfigurationError("Cần danh sách tên cột")
    if len(set(names)) != len(names):
        raise ConfigurationError("Danh sách cột bị trùng")


def records(df, columns):
    """Trả về list bản ghi: [{'col1': val1, 'col2': val2, ...}], ..."""
    missing = [c for c in columns if c not in df]
    if missing:
        raise TransformationError(f"Thiếu cột: {', '.join(missing)}")
    return df.to_dict("records")


def mean(values):
    """Hàm tính giá trị trung bình"""
    return sum(values) / len(values)


def std(values):
    """Hàm tính độ lệch chuẩn"""
    avg = mean(values)
    return math.sqrt(sum((x - avg) ** 2 for x in values) / len(values))


def median(values):
    """Hàm tính trung vị"""
    ordered = sorted(values)
    middle = len(values) // 2
    if len(values) % 2:
        return ordered[middle]
    return (ordered[middle - 1] + ordered[middle]) / 2
