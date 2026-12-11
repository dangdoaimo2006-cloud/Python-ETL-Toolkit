def parse_bool(value: object) -> bool:
    """Chuyển giá trị sang kiểu bool của Python"""
    token = str(value).strip().lower()
    if token in ("true", "1"):
        return True
    if token in ("false", "0"):
        return False
    raise ValueError("Giá trị boolean phải là true, false, 1 hoặc 0")


def parse_int(value: object) -> int:
    """Chuyển giá trị sang kiểu int của Python"""
    if isinstance(value, bool) or isinstance(value, float) and not value.is_integer():
        raise ValueError("Giá trị không phải số nguyên")
    return int(value)
