# Python-ETL-Toolkit

Framework ETL chạy trên console, hỗ trợ nhiều nguồn, chuỗi biến đổi có thứ tự và nhiều đích. Python tự xử lý các bản ghi. pandas chỉ giữ bảng DataFrame và phục vụ truy cập, hiển thị dữ liệu.

## Chạy trên Windows

Dùng Python 3.11 trở lên. Mở PowerShell tại thư mục gốc dự án.

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe main.py
```

## Bản Windows và dữ liệu mẫu

Giải nén toàn bộ ETL_Framework_Windows.zip vào thư mục có quyền ghi. Giữ config và data cạnh ETLFramework.exe. Mở EXE, chọn 4, nhập demo, chọn 7 rồi nhập demo. Không cần cài Python khi dùng bản đã đóng gói.

## Chạy ví dụ

1. Chọn **1**, nhập tên pipeline và ghi lại mã được cấp, ví dụ `PIPE0001`.
2. Chọn **2**, nhập mã. Nhấn Enter để dùng [cấu hình mẫu](data/pipelines/demo.json). Hoặc nhập `+` để thêm từng thành phần bằng số thứ tự và đối tượng JSON chứa tham số.
3. Chọn **7**, nhập mã. Chương trình loại đơn trùng, điền số tiền thiếu bằng 0, loại số tiền âm, nối khách hàng theo mã và cộng theo thành phố.
4. Kiểm tra `data/output/result.csv` và bảng `totals` trong `data/output/result.db`. Kết quả gồm Hà Nội 120 và Huế 80. Mỗi lần chạy mẫu sẽ thay nội dung CSV và thay bảng totals.
5. Chọn **8** để xem nhật ký. Chọn **3** để lưu cấu hình. Sau khi khởi động lại, chọn **5** để xem kho, **4** để tải vào phiên rồi **7** để chạy. Chọn **6** để xóa có xác nhận.

Đường dẫn tương đối được tính từ thư mục gốc dự án hoặc thư mục chứa tệp EXE. Có thể nhập đường dẫn tuyệt đối. Thư mục chứa tệp đầu ra phải tồn tại. Trong JSON trên Windows, dùng dấu / hoặc dấu gạch chéo ngược kép.

## Cấu hình

Tệp nhập từ console dùng mã và tên của bản nháp đang chọn. Console cấp mã tự động theo từng pipeline, ví dụ `SRC0001`, `TRANS0001`, `SINK0001`. Khi nhập JSON, có thể bỏ trường `id` để chương trình tự điền. Mã đã khai báo được giữ lại. Mỗi lần chạy có mã dạng `RUN0001` trong phiên. Mỗi thành phần có `id`, `type`, `params`. Mã phải duy nhất trong từng nhóm. Một nguồn tự trở thành nguồn chính. Nếu có nhiều nguồn, chỉ định `primary_source_id`. Các nguồn còn lại nằm trong `PipelineContext.extra_dfs` của lần chạy.

| Thành phần | Tham số |
| --- | --- |
| CSVSource | location, delimiter, has_header, encoding |
| JSONSource | location, orient (records, index, columns dạng mảng hoặc split), lines chỉ với records, encoding |
| FillMissingValues | columns, strategy (MEAN, MEDIAN, MODE, CONSTANT, FORWARD_FILL, BACKWARD_FILL), fill_value cho CONSTANT |
| RemoveDuplicates | subset tùy chọn, keep (FIRST, LAST, NONE) |
| FilterRows | column, operator, value. Xem [các toán tử](src/etl_framework/domain/enums.py) |
| NormalizeColumns | columns, method (MIN_MAX, Z_SCORE, LOG) |
| AggregateData | group_by, aggregations ánh xạ cột tới SUM, MEAN, COUNT, MIN, MAX hoặc STD |
| MergeData | right_source_id, left_on, right_on, how (INNER, LEFT, RIGHT, OUTER), suffixes |
| CSVSink | location, delimiter, encoding, include_index |
| SQLiteSink | location, table_name, if_exists (FAIL mặc định, APPEND, REPLACE) |

Hai nguồn nhận thêm `schema.columns`. Mỗi cột có name, data_type (STRING, INTEGER, FLOAT, BOOLEAN, DATETIME), nullable (mặc định true) và unique (mặc định false). Nguồn ép kiểu trước khi kiểm tra ràng buộc. DATETIME dùng ISO 8601. CSV không có tiêu đề dùng thứ tự tên cột trong schema hoặc column_1, column_2… CSV không khai báo kiểu giữ chuỗi để bảo toàn số 0 đầu mã.

- Ô CSV rỗng và JSON null được xử lý như None. COUNT bỏ qua None. Khóa null không khớp khi nối.
- STD và Z_SCORE dùng độ lệch chuẩn tổng thể. Cột hằng được chuẩn hóa về 0. LOG dùng logarit tự nhiên với số dương.
- Pipeline xử lý toàn bộ bảng trong RAM. Các đích ghi tuần tự. Nếu đích sau thất bại, đích trước đã ghi vẫn giữ kết quả.
- Mỗi cấu hình lưu trong một tệp `data/pipelines/<id>.json`. Bản nháp, thay đổi chưa lưu và nhật ký chỉ tồn tại trong phiên. Tải lại cùng mã sẽ thay bản đang chỉnh sửa. Xóa cấu hình không xóa dữ liệu đã xuất.

## Kiến trúc và quy ước

| Tầng | Trách nhiệm |
| --- | --- |
| UI | ETLConsoleUI nhận lựa chọn, hiển thị kết quả và lỗi |
| Application | ETLService, quản lý phiên, điều phối chạy, hai interface, mapper, factory, registry |
| Domain | ETLPipeline, context, cấu hình, schema, log, lớp trừu tượng và 6 transformer |
| Infrastructure | CSVSource, JSONSource, CSVSink, SQLiteSink, JSONPipelineRepository |

`src/etl_framework/main.py` khởi tạo và nối các đối tượng. Domain định nghĩa lỗi ETL dùng chung. PipelineNotFoundError cũng thuộc Domain. Để thêm transformer, tạo dataclass kế thừa DataTransformer, triển khai validate_config và transform, đăng ký trong build_service và thêm lựa chọn ở console.

Theo PEP 8, dùng PascalCase cho lớp, tiền tố I cho interface, snake_case cho hàm và biến, UPPER_CASE cho hằng và giá trị enum. Chú thích giải thích quyết định khó thấy. Không dùng hàm đọc, ghi, nối, tổng hợp hay làm sạch của pandas.

## Kiểm thử

```powershell
.\.venv\Scripts\python.exe -m unittest discover -v
```

Các kiểm thử tạo thư mục tạm riêng, không ghi vào kho hoặc đầu ra ví dụ của người dùng.

## Thư mục và thiết lập

- src/etl_framework chứa mã nguồn bốn tầng. main.py ở thư mục gốc khởi động chương trình.
- config/settings.json đặt pipeline_dir (kho), output_dir (thư mục tạo khi mở chương trình), default_config (mẫu khi nhấn Enter) và preview_rows (số dòng xem trước). Mỗi sink vẫn ghi theo location của chính nó.
- data/input chứa nguồn mẫu. data/pipelines chứa cấu hình lưu. data/output nhận kết quả. Giữ demo.json nếu dùng làm mẫu mặc định.
- tests/unit và tests/integration sử dụng dữ liệu cố định ở tests/fixtures. Xem [kịch bản demo](docs/demo.md).

## Tạo bản phát hành trên Windows

Chạy từ thư mục gốc với môi trường ảo đã tạo ở trên.

~~~powershell
.\.venv\Scripts\python.exe -m pip install -r packaging/requirements.txt
.\.venv\Scripts\python.exe packaging/build.py
~~~

PyInstaller tạo dist/ETLFramework.exe. Script tạo dist/ETL_Framework_Windows.zip kèm README, settings, hai tệp nguồn mẫu, demo.json và thư mục output trống. Kiểm tra nội dung các tệp mẫu trước khi phát hành. Các pipeline khác và kết quả chạy không được đưa vào ZIP.
