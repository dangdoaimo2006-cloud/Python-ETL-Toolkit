import json
import re
from pathlib import Path
from tempfile import NamedTemporaryFile
from src.etl_framework.domain.exceptions import PipelineNotFoundError
from src.etl_framework.application.interfaces import IPipelineRepository
from src.etl_framework.domain.config import PipelineConfig
from src.etl_framework.domain.exceptions import ConfigurationError


class JSONPipelineRepository(IPipelineRepository):
    """Kho lưu trữ mỗi cấu hình pipeline thành một tệp JSON riêng"""
    def __init__(self, storage_path):
        self.storage_path = Path(storage_path)

    def _path(self, pipeline_id):
        """Tạo đường dẫn tệp JSON theo mã pipeline hợp lệ"""
        # Chỉ cho phép ký tự an toàn trong tên tệp
        if not re.fullmatch(r"[a-zA-Z0-9_-]+", pipeline_id):
            raise ConfigurationError("Mã pipeline không hợp lệ")
        return self.storage_path / f"{pipeline_id}.json"

    def save(self, config: PipelineConfig):
        """Kiểm tra và lưu cấu hình pipeline xuống tệp JSON"""
        config.validate()
        path = self._path(config.pipeline_id)
        temp = None
        try:
            self.storage_path.mkdir(parents=True, exist_ok=True)
            # Ghi ra tệp tạm rồi mới thay thế để tránh hỏng dữ liệu khi có lỗi
            with NamedTemporaryFile("w", encoding="utf-8", dir=self.storage_path,
                                    delete=False) as stream:
                temp = Path(stream.name)
                json.dump(config.to_dict(), stream, ensure_ascii=False, indent=2, allow_nan=False)
            temp.replace(path)
        except (OSError, TypeError, ValueError) as exc:
            if temp:
                temp.unlink(missing_ok=True)
            raise ConfigurationError(f"Không thể lưu {path}: {exc}", cause=exc) from exc

    def get_by_id(self, pipeline_id):
        """Đọc và dựng lại cấu hình pipeline theo mã"""
        path = self._path(pipeline_id)
        try:
            config = PipelineConfig.from_dict(json.loads(path.read_text(encoding="utf-8-sig")))
        except FileNotFoundError as exc:
            raise PipelineNotFoundError(f"Không tìm thấy {pipeline_id}", cause=exc) from exc
        except (OSError, ValueError) as exc:
            raise ConfigurationError(f"Không đọc được {path}: {exc}", cause=exc) from exc
        # Đảm bảo mã trong nội dung khớp với tên tệp
        if config.pipeline_id != pipeline_id:
            raise ConfigurationError(f"Mã pipeline không khớp tên tệp {path}")
        return config

    def list_all(self):
        """Liệt kê toàn bộ cấu hình pipeline hiện có trong kho"""
        return [self.get_by_id(p.stem) for p in sorted(self.storage_path.glob("*.json"))]

    def exists(self, pipeline_id):
        """Kiểm tra tệp cấu hình của pipeline đã tồn tại hay chưa"""
        return self._path(pipeline_id).is_file()

    def delete(self, pipeline_id):
        """Xóa tệp cấu hình pipeline khỏi kho"""
        try:
            self._path(pipeline_id).unlink()
        except FileNotFoundError as exc:
            raise PipelineNotFoundError(f"Không tìm thấy {pipeline_id}", cause=exc) from exc
        except OSError as exc:
            raise ConfigurationError(f"Không xóa được {pipeline_id}: {exc}", cause=exc) from exc
