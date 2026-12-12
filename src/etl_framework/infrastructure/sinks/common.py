from pathlib import Path
from src.etl_framework.domain.exceptions import SinkError


def check_path(location: str):
    """Kiểm tra đường dẫn đích trỏ tới một tệp có thư mục cha tồn tại."""
    path = Path(location)
    if not path.parent.is_dir() or path.is_dir():
        raise SinkError(f"Đường dẫn đích không hợp lệ: {path}")
