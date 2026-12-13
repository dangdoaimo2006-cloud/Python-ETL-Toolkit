from dataclasses import dataclass, field
from pandas import DataFrame


@dataclass
class PipelineContext:
    """Dữ liệu dùng chung khi transform trong 1 Pipeline"""
    pipeline_id: str
    extra_dfs: dict[str, DataFrame] = field(default_factory=dict) # Đảm bảo mỗi object 1 instance
