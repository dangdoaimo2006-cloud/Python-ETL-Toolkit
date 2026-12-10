import math
from src.etl_framework.domain.exceptions import ConfigurationError
from src.etl_framework.domain.exceptions import TransformationError


def check_columns(names):
    if not isinstance(names, list) or not names or not all(isinstance(n, str) and n for n in names):
        raise ConfigurationError("Cần danh sách tên cột")
    if len(set(names)) != len(names):
        raise ConfigurationError("Danh sách cột bị trùng")


def records(df, columns):
    missing = [c for c in columns if c not in df]
    if missing:
        raise TransformationError(f"Thiếu cột: {', '.join(missing)}")
    return df.to_dict("records")


def mean(values):
    return sum(values) / len(values)


def std(values):
    avg = mean(values)
    return math.sqrt(sum((x - avg) ** 2 for x in values) / len(values))


def median(values):
    ordered = sorted(values)
    middle = len(values) // 2
    if len(values) % 2:
        return ordered[middle]
    return (ordered[middle - 1] + ordered[middle]) / 2
