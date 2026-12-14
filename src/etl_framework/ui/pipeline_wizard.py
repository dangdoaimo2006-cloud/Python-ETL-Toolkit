import codecs
import csv
import math
from pathlib import Path

from src.etl_framework.domain.config import ComponentConfig, PipelineConfig
from src.etl_framework.domain.conversion import parse_bool
from src.etl_framework.domain.enums import (
    AggregationType, DataType, FillStrategy, FilterOperator, IfExistsStrategy,
    KeepPolicy, MergeHow, NormalizeMethod,
)


TYPE_LABELS = ("Chuỗi", "Số nguyên", "Số thực", "Boolean", "Ngày giờ ISO 8601")
FILTER_LABELS = (
    "Bằng (=)", "Khác (!=)", "Lớn hơn (>)", "Lớn hơn hoặc bằng (>=)",
    "Nhỏ hơn (<)", "Nhỏ hơn hoặc bằng (<=)", "Chứa", "Thuộc danh sách",
    "Ô trống", "Ô có giá trị",
)


def ask(label, convert=str, *, default=None, error="Giá trị không hợp lệ."):
    while True:
        hint = f" [{default}]" if default is not None else ""
        text = input(f"{label}{hint}: ").strip()
        if not text and default is not None:
            return default
        if text:
            try:
                return convert(text)
            except (ValueError, LookupError, OSError):
                pass
        print(error)


def pick(label, options, *, labels=None, allow_empty=False):
    for number, name in enumerate(options if labels is None else labels, 1):
        print(f"  {number}. {name}")
    if allow_empty:
        print("  Enter để kết thúc.")

    def select(text):
        number = int(text)
        if not 1 <= number <= len(options):
            raise ValueError
        return options[number - 1]

    return ask(label, select, default="" if allow_empty else None,
               error="Hãy chọn một số trong danh sách.")


def yes_no(label, default):
    def parse(text):
        return {"y": True, "n": False}[text.lower()]

    answer = ask(f"{label} ({'Y/n' if default else 'y/N'})", parse,
                 error="Nhập y hoặc n.", default="y" if default else "n")
    return parse(answer) if isinstance(answer, str) else answer


def column(label, options):
    if options:
        selected = pick(label, [*options, None], labels=[*options, "Nhập tên cột khác"])
        if selected is not None:
            return selected
    return ask(label)


def columns(label, options, *, optional=False):
    print(f"{label} (cách nhau bằng dấu phẩy)")
    for number, name in enumerate(options, 1):
        print(f"  {number}. {name}")

    def parse(text):
        names = []
        for part in text.split(","):
            value = part.strip()
            if value.isdecimal() and options:
                if not 1 <= int(value) <= len(options):
                    raise ValueError
                value = options[int(value) - 1]
            if not value or value in names:
                raise ValueError
            names.append(value)
        return names

    return ask("Nhập số thứ tự hoặc tên cột", parse, default="" if optional else None,
               error="Hãy nhập các cột khác nhau và số thứ tự hợp lệ.") or []


def location(text, *, source):
    path = Path(text.strip('"'))
    valid = path.is_file() if source else path.parent.is_dir() and not path.is_dir()
    if not valid:
        raise ValueError
    return str(path) if path.is_absolute() else path.as_posix()


def delimiter(text):
    if len(text) == 1:
        return text
    if text == r"\t":
        return "\t"
    raise ValueError


def encoding(text):
    return codecs.lookup(text).name


def csv_columns(params):
    with Path(params["location"]).open(encoding=params["encoding"], newline="") as file:
        row = next(csv.reader(file, delimiter=params["delimiter"]), [])
    return row if params["has_header"] else [f"column_{i}" for i in range(1, len(row) + 1)]


def source_params(kind):
    params = {
        "location": ask("Đường dẫn tệp nguồn", lambda text: location(text, source=True),
                        error="Không tìm thấy tệp nguồn. Hãy nhập lại đường dẫn."),
        "encoding": ask("Mã hóa", encoding, default="utf-8-sig", error="Mã hóa không hợp lệ."),
    }
    names = []
    if kind == "CSVSource":
        params["has_header"] = yes_no("Dòng đầu là tiêu đề?", True)
        params["delimiter"] = ask("Dấu phân cách (dùng \\t cho tab)", delimiter, default=",",
                                  error="Nhập một ký tự hoặc \\t.")
        try:
            names = csv_columns(params)
        except (OSError, UnicodeError, csv.Error) as exc:
            print(f"Không đọc được danh sách cột. {exc}")
    else:
        params["orient"] = pick("Dạng JSON", ("records", "columns", "index", "split"),
                                labels=("Mảng bản ghi", "Theo cột", "Theo khóa", "Cột và dữ liệu"))
        if params["orient"] == "records":
            params["lines"] = yes_no("Mỗi dòng là một bản ghi JSON?", False)

    if yes_no("Khai báo kiểu và ràng buộc cột?", False):
        schema = []
        selected = columns("Cột cần khai báo", names)
        if kind == "CSVSource" and not params["has_header"] and names:
            while len(selected) != len(names):
                print(f"CSV không có tiêu đề cần khai báo đủ {len(names)} cột theo thứ tự.")
                selected = columns("Cột cần khai báo", names)
        for name in selected:
            print(f"Cột {name}")
            schema.append({
                "name": name,
                "data_type": pick("Kiểu dữ liệu", list(DataType), labels=TYPE_LABELS),
                "nullable": yes_no("Cho phép ô trống?", True),
                "unique": yes_no("Yêu cầu giá trị duy nhất?", False),
            })
        params["schema"] = {"columns": schema}
        if kind == "CSVSource" and not params["has_header"]:
            names = [entry["name"] for entry in schema]
    return params, names


def sink_params(kind):
    params = {
        "location": ask("Đường dẫn tệp đầu ra", lambda text: location(text, source=False),
                        error="Hãy nhập tên tệp trong thư mục đã tồn tại."),
    }
    if kind == "CSVSink":
        params["delimiter"] = ask("Dấu phân cách (dùng \\t cho tab)", delimiter, default=",",
                                  error="Nhập một ký tự hoặc \\t.")
        params["encoding"] = ask("Mã hóa", encoding, default="utf-8")
        params["include_index"] = yes_no("Ghi chỉ số dòng?", False)
    else:
        params["table_name"] = ask("Tên bảng")
        params["if_exists"] = pick("Nếu bảng đã tồn tại", list(IfExistsStrategy),
                                   labels=("Báo lỗi", "Thay thế bảng", "Ghi thêm"))
    return params


def value_for(data_type, *, multiple=False):
    if data_type is None:
        data_type = pick("Kiểu giá trị nhập", list(DataType)[:-1], labels=TYPE_LABELS[:-1])

    def parse_one(text):
        converters = {DataType.INTEGER: int, DataType.FLOAT: float, DataType.BOOLEAN: parse_bool}
        result = converters.get(data_type, str)(text)
        if isinstance(result, float) and not math.isfinite(result):
            raise ValueError
        return result

    def parse(text):
        if multiple:
            return [parse_one(value.strip()) for value in next(csv.reader([text], skipinitialspace=True))]
        return parse_one(text)

    return ask("Giá trị (cách nhau bằng dấu phẩy)" if multiple else "Giá trị",
               parse, error=f"Hãy nhập giá trị hợp lệ theo kiểu {data_type}.")


class PipelineWizard:
    def __init__(self, pipeline_id, name):
        self.config = PipelineConfig(pipeline_id, name)
        self.headers = {}

    def run(self):
        self.read_sources()
        self.read_steps()
        self.read_sinks()
        while True:
            self.review()
            action = pick("Chọn thao tác", ("apply", "sources", "steps", "sinks", "cancel"),
                          labels=("Áp dụng", "Sửa nguồn", "Sửa biến đổi", "Sửa đích", "Hủy"))
            if action == "apply":
                return self.config
            if action == "cancel":
                return None
            if action == "sources":
                self.read_sources()
                if self.config.transformer_configs:
                    print("Chọn lại các bước biến đổi để cập nhật cột và mã nguồn tham chiếu.")
                    self.read_steps()
            elif action == "steps":
                self.read_steps()
            else:
                self.read_sinks()

    def read_sources(self):
        self.headers = {}
        sources = []
        while True:
            kind = pick("Loại nguồn", ("CSVSource", "JSONSource"), allow_empty=bool(sources))
            if not kind:
                break
            key = f"SRC{len(sources) + 1:04d}"
            params, self.headers[key] = source_params(kind)
            sources.append(ComponentConfig(key, kind, params))
            print(f"Đã thêm {key}.")
        self.config.source_configs = sources
        self.config.primary_source_id = sources[0].id
        if len(sources) > 1:
            self.config.primary_source_id = self.choose_source("Nguồn chính", sources).id

    def read_steps(self):
        kinds = ["FillMissingValues", "RemoveDuplicates", "FilterRows",
                 "NormalizeColumns", "AggregateData"]
        if len(self.config.source_configs) > 1:
            kinds.append("MergeData")
        steps = []
        while kind := pick("Loại biến đổi", kinds, allow_empty=True):
            key = f"TRANS{len(steps) + 1:04d}"
            steps.append(ComponentConfig(key, kind, self.step_params(kind, steps)))
            print(f"Đã thêm {key}.")
        self.config.transformer_configs = steps

    def read_sinks(self):
        sinks = []
        while True:
            kind = pick("Loại đích", ("CSVSink", "SQLiteSink"), allow_empty=bool(sinks))
            if not kind:
                break
            key = f"SINK{len(sinks) + 1:04d}"
            sinks.append(ComponentConfig(key, kind, sink_params(kind)))
            print(f"Đã thêm {key}.")
        self.config.sink_configs = sinks

    @staticmethod
    def choose_source(label, sources):
        return pick(label, sources, labels=[f'{s.id} ({s.params["location"]})' for s in sources])

    def step_params(self, kind, steps):
        primary = self.config.primary_source_id
        source = next(s for s in self.config.source_configs if s.id == primary)
        types = {c["name"]: c["data_type"] for c in source.params.get("schema", {}).get("columns", [])}
        names = self.headers[primary] or list(types)
        if source.type == "CSVSource":
            types = {**dict.fromkeys(names, DataType.STRING), **types}
        # Một số phép biến đổi đổi tên, số lượng hoặc kiểu cột.
        if any(step.type in ("MergeData", "AggregateData") for step in steps):
            names = []
            types = {}
        for step in steps:
            if step.type in ("NormalizeColumns", "FillMissingValues"):
                types = {k: v for k, v in types.items() if k not in step.params["columns"]}
        if kind == "FilterRows":
            name = column("Cột cần lọc", names)
            operator = pick("Toán tử", list(FilterOperator), labels=FILTER_LABELS)
            params = {"column": name, "operator": operator}
            if operator not in (FilterOperator.IS_NULL, FilterOperator.NOT_NULL):
                params["value"] = value_for(types.get(name), multiple=operator == FilterOperator.IN_LIST)
            return params
        if kind == "FillMissingValues":
            selected = columns("Các cột cần điền", names)
            strategy = pick("Cách điền", list(FillStrategy), labels=(
                "Trung bình", "Trung vị", "Phổ biến nhất", "Giá trị cố định",
                "Lấy từ dòng trước", "Lấy từ dòng sau",
            ))
            params = {"columns": selected, "strategy": strategy}
            if strategy == FillStrategy.CONSTANT:
                known_types = {types.get(name) for name in selected}
                params["fill_value"] = value_for(known_types.pop() if len(known_types) == 1 else None)
            return params
        if kind == "RemoveDuplicates":
            return {"subset": columns("Cột xét trùng (Enter để xét tất cả)", names, optional=True) or None,
                    "keep": pick("Dòng cần giữ", list(KeepPolicy),
                                 labels=("Giữ dòng đầu", "Giữ dòng cuối", "Bỏ mọi dòng trùng"))}
        if kind == "NormalizeColumns":
            return {"columns": columns("Cột cần chuẩn hóa", names),
                    "method": pick("Phương pháp", list(NormalizeMethod))}
        if kind == "AggregateData":
            group = columns("Cột dùng để nhóm", names)
            selected = columns("Cột cần tổng hợp", [n for n in names if n not in group])
            while set(group).intersection(selected):
                print("Cột tổng hợp phải khác cột dùng để nhóm.")
                selected = columns("Cột cần tổng hợp", [n for n in names if n not in group])
            return {"group_by": group, "aggregations": {
                name: pick(f"Phép tổng hợp cho {name}", list(AggregationType)) for name in selected
            }}
        right = self.choose_source("Nguồn phụ", [s for s in self.config.source_configs if s.id != primary])
        left_keys = columns("Cột nối bên trái", names)
        right_keys = columns("Cột nối bên phải", self.headers[right.id])
        while len(left_keys) != len(right_keys):
            print(f"Hãy chọn đúng {len(left_keys)} cột bên phải.")
            right_keys = columns("Cột nối bên phải", self.headers[right.id])
        return {"right_source_id": right.id, "left_on": left_keys, "right_on": right_keys,
                "how": pick("Kiểu nối", list(MergeHow))}

    def review(self):
        print(f"\nXem lại cấu hình {self.config.pipeline_id} ({self.config.name})")
        print(f"Nguồn chính {self.config.primary_source_id}")
        for label, items in (("Nguồn", self.config.source_configs),
                             ("Biến đổi", self.config.transformer_configs),
                             ("Đích", self.config.sink_configs)):
            print(label)
            for item in items:
                print(f"  {item.id} {item.type}")
                for key, value in item.params.items():
                    print(f"    {key} = {value}")
