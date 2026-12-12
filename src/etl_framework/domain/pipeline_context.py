from dataclasses import dataclass, field
from pandas import DataFrame


@dataclass
class PipelineContext:
    pipeline_id: str
    extra_dfs: dict[str, DataFrame] = field(default_factory=dict) # Đảm bảo mỗi object 1 instance
