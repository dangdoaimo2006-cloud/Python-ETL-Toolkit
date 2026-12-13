"""Màn hình console hướng dẫn tạo cấu hình pipeline."""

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


class _Cancelled(Exception):
    """Người dùng hủy nhập cấu hình."""


def ask(label, convert=str, *, default=None, error="Giá trị không hợp lệ."):
    """Hỏi lại đến khi nhập đúng hoặc chọn giá trị mặc định."""
    while True:
        hint = f" [{default}]" if default is not None else ""
        text = input(f"{label}{hint}: ").strip()
        if text.casefold() == "/huy":
            raise _Cancelled
        if not text and default is not None:
            return default
        if text:
            try:
                return convert(text)
            except (ValueError, LookupError, OSError):
                pass
        print(error)


def pick(label, options, *, labels=None, allow_empty=False):
    """Hiển thị danh sách và trả về mục được chọn theo số thứ tự."""
    for number, name in enumerate(options if labels is None else labels, 1):
        print(f"  {number}. {name}")
    if allow_empty:
        print("  Enter để kết thúc.")

    def select(text):
        """Đổi số thứ tự thành mục tương ứng trong danh sách."""
        number = int(text)
        if not 1 <= number <= len(options):
            raise ValueError
        return options[number - 1]

    return ask(label, select, default="" if allow_empty else None,
               error="Hãy chọn một số trong danh sách.")


def yes_no(label, default):
    """Nhận lựa chọn y/n và trả về giá trị boolean."""
    def parse(text):
        """Đổi ký tự y hoặc n thành giá trị boolean."""
        return {"y": True, "n": False}[text.lower()]

    answer = ask(f"{label} ({'Y/n' if default else 'y/N'})", parse,
                 error="Nhập y hoặc n.", default="y" if default else "n")
    return parse(answer) if isinstance(answer, str) else answer


def column(label, options):
    """Chọn một cột gợi ý hoặc nhập tên cột."""
    if options:
        selected = pick(label, [*options, None], labels=[*options, "Nhập tên cột khác"])
        if selected is not None:
            return selected
    return ask(label)


def columns(label, options, *, optional=False):
    """Nhận danh sách cột theo tên hoặc số thứ tự."""
    print(f"{label} (cách nhau bằng dấu phẩy)")
    for number, name in enumerate(options, 1):
        print(f"  {number}. {name}")

    def parse(text):
        """Tách danh sách và kiểm tra tên cột trùng nhau."""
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
    """Kiểm tra đường dẫn theo yêu cầu của nguồn hoặc đích."""
    path = Path(text.strip('"'))
    valid = path.is_file() if source else path.parent.is_dir() and not path.is_dir()
    if not valid:
        raise ValueError
    return str(path) if path.is_absolute() else path.as_posix()


def delimiter(text):
    """Nhận dấu phân cách một ký tự, kể cả tab."""
    if len(text) == 1:
        return text
    if text == r"\t":
        return "\t"
    raise ValueError


def encoding(text):
    """Kiểm tra và trả về tên chuẩn của bảng mã."""
    return codecs.lookup(text).name


def csv_columns(params):
    """Đọc hàng đầu để lấy hoặc gợi ý tên cột CSV."""
    with Path(params["location"]).open(encoding=params["encoding"], newline="") as file:
        row = next(csv.reader(file, delimiter=params["delimiter"]), [])
    return row if params["has_header"] else [f"column_{i}" for i in range(1, len(row) + 1)]


OPTION_LABELS = {
    FilterOperator: FILTER_LABELS,
    FillStrategy: ("Trung bình", "Trung vị", "Phổ biến nhất",
                   "Giá trị cố định", "Lấy từ dòng trước", "Lấy từ dòng sau"),
    KeepPolicy: ("Giữ dòng đầu", "Giữ dòng cuối", "Bỏ mọi dòng trùng"),
    AggregationType: ("Tổng", "Trung bình", "Đếm", "Nhỏ nhất", "Lớn nhất", "Độ lệch chuẩn"),
    NormalizeMethod: ("Min-Max", "Z-score", "Logarit"),
    MergeHow: ("Chỉ dòng khớp", "Giữ bảng trái", "Giữ bảng phải", "Giữ cả hai bảng"),
    IfExistsStrategy: ("Báo lỗi", "Thay thế bảng", "Ghi thêm"),
}


def option_label(value):
    """Dùng lại tên hiển thị trong menu khi xem lại cấu hình."""
    kind = type(value)
    if kind in OPTION_LABELS:
        return OPTION_LABELS[kind][list(kind).index(value)]
    return value


FIELD_NAMES = {
    "column": "Cột", "operator": "Điều kiện", "value": "Giá trị",
    "columns": "Các cột", "strategy": "Cách điền", "fill_value": "Giá trị điền",
    "subset": "Cột xét trùng", "keep": "Dòng giữ lại", "method": "Phương pháp",
    "group_by": "Cột nhóm", "aggregations": "Tổng hợp", "right_source_id": "Nguồn phụ",
    "left_on": "Khóa trái", "right_on": "Khóa phải", "how": "Kiểu nối",
}


def source_params(kind):
    """Thu thập tham số và tên cột gợi ý cho nguồn."""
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
        # CSV không có tiêu đề dùng tên trong schema theo vị trí cột.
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
    """Thu thập tham số ghi dữ liệu cho đích."""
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
        params["if_exists"] = pick("Nếu bảng đã tồn tại", list(IfExistsStrategy), labels=OPTION_LABELS[IfExistsStrategy])
    return params


def value_for(data_type, *, multiple=False):
    """Nhập một giá trị hoặc danh sách theo kiểu dữ liệu."""
    if data_type is None:
        data_type = pick("Kiểu giá trị nhập", list(DataType)[:-1], labels=TYPE_LABELS[:-1])

    def parse_one(text):
        """Ép kiểu một giá trị và kiểm tra số thực hữu hạn."""
        converters = {DataType.INTEGER: int, DataType.FLOAT: float, DataType.BOOLEAN: parse_bool}
        result = converters.get(data_type, str)(text)
        if isinstance(result, float) and not math.isfinite(result):
            raise ValueError
        return result

    def parse(text):
        """Đọc một giá trị hoặc tách danh sách trước khi ép kiểu."""
        if multiple:
            return [parse_one(value.strip()) for value in next(csv.reader([text], skipinitialspace=True))]
        return parse_one(text)

    return ask("Giá trị (cách nhau bằng dấu phẩy)" if multiple else "Giá trị",
               parse, error=f"Hãy nhập giá trị hợp lệ theo kiểu {data_type}.")


class PipelineWizard:
    """Hướng dẫn nhập cấu hình pipeline."""
    def __init__(self, pipeline_id, name):
        """Khởi tạo bản nháp và danh sách cột gợi ý theo nguồn."""
        self.config = PipelineConfig(pipeline_id, name)
        self.headers = {}

    def run(self) -> PipelineConfig | None:
        """Nhập từ đầu và chỉ trả về cấu hình khi người dùng xác nhận."""
        print(f"Cấu hình mới cho {self.config.name} [{self.config.pipeline_id}]")
        print("Gõ /huy ở bất kỳ câu hỏi nào để quay lại menu chính.")
        try:
            print("Bước 1/3 · Nguồn dữ liệu")
            self.read_sources()
            print("Bước 2/3 · Biến đổi dữ liệu (Enter để bỏ qua)")
            self.read_steps()
            print("Bước 3/3 · Đích ghi kết quả")
            self.read_sinks()
            self.review()
            print("Áp dụng sẽ thay toàn bộ cấu hình của pipeline trong phiên.")
            if pick("Chọn", ["Áp dụng", "Hủy"]) == "Áp dụng":
                return self.config
        except _Cancelled:
            return None
        return None

    def read_sources(self):
        """Nhập danh sách nguồn và chọn nguồn chính."""
        self.headers = {}
        sources = []
        while True:
            kind = pick("Loại nguồn", ("CSVSource", "JSONSource"), allow_empty=bool(sources))
            if not kind:
                break
            key = f"SRC{len(sources) + 1:04d}"
            params, self.headers[key] = source_params(kind)
            sources.append(ComponentConfig(key, kind, params))
            print(f"Đã thêm {key} ({kind}).")
        self.config.source_configs = sources
        self.config.primary_source_id = sources[0].id
        if len(sources) > 1:
            self.config.primary_source_id = self.choose_source("Nguồn chính", sources).id

    def read_steps(self):
        """Nhập các bước biến đổi theo thứ tự thực hiện."""
        kinds = ["FillMissingValues", "RemoveDuplicates", "FilterRows",
                 "NormalizeColumns", "AggregateData"]
        if len(self.config.source_configs) > 1:
            kinds.append("MergeData")
        steps = []
        while kind := pick("Loại biến đổi", kinds, allow_empty=True):
            key = f"TRANS{len(steps) + 1:04d}"
            steps.append(ComponentConfig(key, kind, self.step_params(kind, steps)))
            print(f"Đã thêm {key} ({kind}).")
        self.config.transformer_configs = steps

    def read_sinks(self):
        """Nhập danh sách đích ghi kết quả."""
        sinks = []
        while True:
            kind = pick("Loại đích", ("CSVSink", "SQLiteSink"), allow_empty=bool(sinks))
            if not kind:
                break
            key = f"SINK{len(sinks) + 1:04d}"
            sinks.append(ComponentConfig(key, kind, sink_params(kind)))
            print(f"Đã thêm {key} ({kind}).")
        self.config.sink_configs = sinks

    @staticmethod
    def choose_source(label, sources):
        """Chọn nguồn theo mã và đường dẫn hiển thị."""
        return pick(label, sources, labels=[f'{s.id} {s.type} ({s.params["location"]})' for s in sources])

    def step_params(self, kind, steps):
        """Thu thập tham số cho bước biến đổi dựa trên các cột gợi ý."""
        primary = self.config.primary_source_id
        source = next(s for s in self.config.source_configs if s.id == primary)
        types = {c["name"]: c["data_type"] for c in (source.params.get("schema") or {}).get("columns", [])}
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
            strategy = pick("Cách điền", list(FillStrategy), labels=OPTION_LABELS[FillStrategy])
            params = {"columns": selected, "strategy": strategy}
            if strategy == FillStrategy.CONSTANT:
                known_types = {types.get(name) for name in selected}
                params["fill_value"] = value_for(known_types.pop() if len(known_types) == 1 else None)
            return params
        if kind == "RemoveDuplicates":
            return {"subset": columns("Cột xét trùng (Enter để xét tất cả)", names, optional=True) or None,
                    "keep": pick("Dòng cần giữ", list(KeepPolicy), labels=OPTION_LABELS[KeepPolicy])}
        if kind == "NormalizeColumns":
            return {"columns": columns("Cột cần chuẩn hóa", names),
                    "method": pick("Phương pháp", list(NormalizeMethod), labels=OPTION_LABELS[NormalizeMethod])}
        if kind == "AggregateData":
            group = columns("Cột dùng để nhóm", names)
            selected = columns("Cột cần tổng hợp", [n for n in names if n not in group])
            while set(group).intersection(selected):
                print("Cột tổng hợp phải khác cột dùng để nhóm.")
                selected = columns("Cột cần tổng hợp", [n for n in names if n not in group])
            return {"group_by": group, "aggregations": {
                name: pick(f"Phép tổng hợp cho {name}", list(AggregationType), labels=OPTION_LABELS[AggregationType]) for name in selected
            }}
        right = self.choose_source("Nguồn phụ", [s for s in self.config.source_configs if s.id != primary])
        left_keys = columns("Cột nối bên trái", names)
        right_keys = columns("Cột nối bên phải", self.headers[right.id])
        while len(left_keys) != len(right_keys):
            print(f"Hãy chọn đúng {len(left_keys)} cột bên phải.")
            right_keys = columns("Cột nối bên phải", self.headers[right.id])
        return {"right_source_id": right.id, "left_on": left_keys, "right_on": right_keys,
                "how": pick("Kiểu nối", list(MergeHow), labels=OPTION_LABELS[MergeHow])}

    def review(self) -> None:
        """Tóm tắt các lựa chọn theo thứ tự chạy."""
        print(f"Xem lại cấu hình {self.config.pipeline_id}")
        types = dict(zip(DataType, TYPE_LABELS))
        for source in self.config.source_configs:
            main = " (chính)" if source.id == self.config.primary_source_id else ""
            print(f"Nguồn {source.id} {source.type}{main} · {source.params['location']}")
            for col in source.params.get("schema", {}).get("columns", []):
                required = "cho phép trống" if col["nullable"] else "bắt buộc"
                unique = ", duy nhất" if col["unique"] else ""
                print(f"  {col['name']} · {types[col['data_type']]} · {required}{unique}")
        for step in self.config.transformer_configs:
            print(f"{step.id} · {step.type}")
            for key, value in step.params.items():
                if isinstance(value, dict):
                    value = ", ".join(f"{k} ({option_label(v)})" for k, v in value.items())
                elif isinstance(value, list):
                    value = ", ".join(map(str, value))
                print(f"  {FIELD_NAMES[key]}: {option_label(value) if value is not None else 'Tất cả'}")
        for sink in self.config.sink_configs:
            print(f"Đích {sink.id} {sink.type} · {sink.params['location']}")
            if sink.type == "SQLiteSink":
                print(f"  Bảng {sink.params['table_name']} · {option_label(sink.params['if_exists'])}")
