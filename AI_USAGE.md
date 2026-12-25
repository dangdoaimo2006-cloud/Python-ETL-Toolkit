# AI_USAGE

Nhật ký chọn các prompt trọng tâm của dự án Python-ETL-Toolkit và trình bày thành một dòng trao đổi liên tục. Mỗi mục tóm tắt một yêu cầu riêng. Mỗi prompt được gán cho một người theo nội dung trọng tâm và bảng phân công của nhóm: Đăng phụ trách quản lý, cấu hình Pipeline và giao diện; Vinh phụ trách thực thi, xử lý dữ liệu ETL và kiểm thử đơn vị. Với công việc liên quan cả hai phân hệ, tên được chọn theo phần việc chính của prompt. Cách phân này thể hiện trách nhiệm nội dung, không xác minh ai đã gửi từng tin nhắn. Thời gian chỉ được ghi ở những lượt có ngày cụ thể trong bản ghi. Số ca kiểm thử là kết quả AI báo cáo tại từng thời điểm.

## Lịch sử

### 1. Xác định phạm vi framework ETL

- Thời gian: 10/11/2026
- Người sử dụng: Vinh
- Công cụ/mô hình: ChatGPT
- Mục đích: Xác định phạm vi framework ETL.
- Prompt hoặc tóm tắt prompt: Thiết kế framework ETL theo OOP, tự xử lý chuỗi đọc, biến đổi và ghi dữ liệu; làm rõ Pipeline, Source, Transformer, Sink.
- Kết quả: AI đề xuất kiến trúc lõi và trách nhiệm các lớp.
- Phần đã sử dụng: Định hướng kiến trúc ETL.
- Chỉnh sửa của nhóm: Nhóm yêu cầu tự thiết kế engine và giới hạn phạm vi phù hợp đồ án.

### 2. Thiết kế cấu hình Pipeline

- Thời gian: 10/11/2026
- Người sử dụng: Đăng
- Công cụ/mô hình: ChatGPT
- Mục đích: Thiết kế cấu hình Pipeline.
- Prompt hoặc tóm tắt prompt: Phân biệt PipelineConfig, ComponentConfig, Repository và Factory; giải thích cách phối hợp khi tạo, lưu và tải Pipeline.
- Kết quả: AI đề xuất cấu trúc JSON, kho lưu trữ và ví dụ mã.
- Phần đã sử dụng: Mô hình cấu hình và lưu/tải Pipeline.
- Chỉnh sửa của nhóm: Nhóm cân nhắc sự cần thiết của DefaultComponentFactory.

### 3. Thiết kế bước lọc dữ liệu

- Thời gian: 10/11/2026
- Người sử dụng: Vinh
- Công cụ/mô hình: ChatGPT
- Mục đích: Thiết kế bước lọc dữ liệu.
- Prompt hoặc tóm tắt prompt: Minh họa FilterRowTransformer, tham số điều kiện lọc và cách Pipeline gọi các Transformer đa hình.
- Kết quả: AI đưa ví dụ cấu hình và cách triển khai bước lọc.
- Phần đã sử dụng: Tham khảo thiết kế Transformer.
- Chỉnh sửa của nhóm: Nhóm yêu cầu tham số có thể được cấu hình khi sử dụng.

### 4. Thiết kế Schema

- Thời gian: 10/11/2026
- Người sử dụng: Vinh
- Công cụ/mô hình: ChatGPT
- Mục đích: Thiết kế Schema.
- Prompt hoặc tóm tắt prompt: Giải thích Schema, ColumnSchema, kiểu dữ liệu, cách kiểm tra cột khi đọc Source và vai trò của đối tượng chứa dữ liệu.
- Kết quả: AI đề xuất mô hình schema và cơ chế suy luận hoặc kiểm tra dữ liệu.
- Phần đã sử dụng: Tham khảo cấu trúc Schema và ColumnSchema.
- Chỉnh sửa của nhóm: Nhóm yêu cầu tinh giản các lớp không cần thiết.

### 5. Tinh giản Class Diagram

- Thời gian: 10/11/2026
- Người sử dụng: Vinh
- Công cụ/mô hình: ChatGPT
- Mục đích: Tinh giản Class Diagram.
- Prompt hoặc tóm tắt prompt: Giữ các nhóm Source, Transformer, Sink, Pipeline, Factory, Config, Repository và Service; bỏ lớp không cần cho bản đầu.
- Kết quả: AI tạo một phương án sơ đồ lớp Draw.io tinh giản.
- Phần đã sử dụng: Bản UML tham khảo để tiếp tục thiết kế.
- Chỉnh sửa của nhóm: Nhóm chọn nhóm lớp cần giữ và điều chỉnh quy mô sơ đồ.

### 6. Soạn README ban đầu

- Thời gian: 11/11/2026
- Người sử dụng: Đăng
- Công cụ/mô hình: ChatGPT
- Mục đích: Soạn README ban đầu.
- Prompt hoặc tóm tắt prompt: Đề xuất README tiếng Việt giới thiệu đồ án ETL OOP, cách chạy và cấu trúc dự án.
- Kết quả: AI soạn nội dung README tham khảo.
- Phần đã sử dụng: Cấu trúc tài liệu giới thiệu dự án.
- Chỉnh sửa của nhóm: Nhóm yêu cầu diễn đạt tiếng Việt và đối chiếu hướng dẫn với cách chạy thực tế.

### 7. Phân tầng kiến trúc

- Thời gian: 17/11/2026
- Người sử dụng: Đăng
- Công cụ/mô hình: ChatGPT
- Mục đích: Phân tầng kiến trúc.
- Prompt hoặc tóm tắt prompt: Xác định lớp và module thuộc UI/Presentation, Application, Domain và Infrastructure; mô tả chiều phụ thuộc và luồng gọi.
- Kết quả: AI đề xuất phân tầng, quan hệ lớp và sơ đồ hỗ trợ.
- Phần đã sử dụng: Định hướng kiến trúc bốn tầng.
- Chỉnh sửa của nhóm: Nhóm cân nhắc CLI, GUI và phạm vi chức năng.

### 8. Đánh giá SOLID

- Người sử dụng: Đăng
- Công cụ/mô hình: ChatGPT
- Mục đích: Đánh giá SOLID.
- Prompt hoặc tóm tắt prompt: Phân tích Class Diagram theo SRP, OCP, LSP, ISP, DIP; xác định nguy cơ ở ETLService, ComponentFactory, MergeData.
- Kết quả: AI chỉ ra các điểm cần xem xét và mức độ cần sửa với quy mô đồ án.
- Phần đã sử dụng: Lập luận về trách nhiệm và khả năng mở rộng.
- Chỉnh sửa của nhóm: Nhóm phản biện việc tách lớp quá mức và yêu cầu đánh giá theo thực tế dự án.

### 9. Đối chiếu 20 tiêu chí đồ án

- Người sử dụng: Đăng
- Công cụ/mô hình: ChatGPT
- Mục đích: Đối chiếu 20 tiêu chí đồ án.
- Prompt hoặc tóm tắt prompt: Dựa trên checklist nhóm hai người, xác định tiêu chí còn thiếu và bằng chứng cần chuẩn bị cho use case, UML, mẫu thiết kế, kiểm thử, Git, đóng gói.
- Kết quả: AI lập bảng đối chiếu và gợi ý nội dung cần hoàn thiện.
- Phần đã sử dụng: Danh sách mục cần kiểm tra khi thiết kế và viết báo cáo.
- Chỉnh sửa của nhóm: Nhóm cung cấp checklist, phân biệt yêu cầu có thể thấy trên sơ đồ với yêu cầu phải kiểm chứng bằng code.

### 10. Rà soát quan hệ sở hữu trong UML

- Người sử dụng: Vinh
- Công cụ/mô hình: ChatGPT
- Mục đích: Rà soát quan hệ sở hữu trong UML.
- Prompt hoặc tóm tắt prompt: Kiểm tra Association và Composition giữa Pipeline với Source, Transformer, Sink dựa trên bản phản biện của nhóm.
- Kết quả: AI giải thích cần xem Pipeline có sở hữu riêng instance và quản lý vòng đời của nó hay không.
- Phần đã sử dụng: Lập luận để rà soát quan hệ trong Class Diagram.
- Chỉnh sửa của nhóm: Nhóm đưa phản biện và yêu cầu AI kiểm tra lại nhận xét chưa nhất quán.

### 11. Làm rõ điều kiện chạy Pipeline

- Người sử dụng: Vinh
- Công cụ/mô hình: ChatGPT
- Mục đích: Làm rõ điều kiện chạy Pipeline.
- Prompt hoặc tóm tắt prompt: Phân biệt khả năng tạo Pipeline rỗng với điều kiện được phép thực thi; xác định chỗ kiểm tra nguồn chính, cách xử lý tác vụ nền và yêu cầu dừng.
- Kết quả: AI đề xuất validate trước khi chạy và phân công Controller, Worker, ETL Core.
- Phần đã sử dụng: Tham khảo quy tắc hợp lệ của cấu hình và luồng chạy/dừng.
- Chỉnh sửa của nhóm: Nhóm tiếp tục chất vấn các trường hợp biên.

### 12. Tách quản lý và thực thi Pipeline

- Người sử dụng: Đăng
- Công cụ/mô hình: ChatGPT
- Mục đích: Tách quản lý và thực thi Pipeline.
- Prompt hoặc tóm tắt prompt: Làm rõ ranh giới giữa PipelineManagementService và PipelineExecutionService; giải thích ETLService dạng Facade, PipelineMapper, PipelineSession và giao diện tra cứu Pipeline.
- Kết quả: AI đề xuất hai service cùng cơ chế chia sẻ Pipeline trong phiên.
- Phần đã sử dụng: Thiết kế hai phân hệ và luồng dùng chung Pipeline.
- Chỉnh sửa của nhóm: Nhóm hỏi vai trò từng lớp, yêu cầu giữ thiết kế vừa đủ và thống nhất tên interface.

### 13. Chọn Factory và Registry

- Người sử dụng: Đăng
- Công cụ/mô hình: ChatGPT
- Mục đích: Chọn Factory và Registry.
- Prompt hoặc tóm tắt prompt: So sánh ComponentFactory kết hợp Registry, dùng Registry trực tiếp và tách ba Factory cho Source, Transformer, Sink; phân biệt với Abstract Factory.
- Kết quả: AI đề xuất giữ Factory/Registry và giải thích trách nhiệm của từng lớp.
- Phần đã sử dụng: Cách tạo thành phần từ cấu hình và phần giải thích mẫu thiết kế.
- Chỉnh sửa của nhóm: Nhóm đưa các phương án để so sánh, kiểm tra tính phù hợp với SRP.

### 14. Định danh dữ liệu trung gian

- Người sử dụng: Vinh
- Công cụ/mô hình: ChatGPT
- Mục đích: Định danh dữ liệu trung gian.
- Prompt hoặc tóm tắt prompt: Rà soát ID ổn định khi thay đổi thứ tự Transformer; xác định Source, Transformer và dataset trung gian của MergeData được tham chiếu thế nào.
- Kết quả: AI phân tích hai phương án đặt ID đầu ra và cách bước sau tra dữ liệu trong Context.
- Phần đã sử dụng: Ví dụ để đối chiếu sơ đồ với cấu hình.
- Chỉnh sửa của nhóm: Nhóm tiếp tục phản biện các phương án.

### 15. Cập nhật Class Diagram

- Người sử dụng: Đăng
- Công cụ/mô hình: ChatGPT
- Mục đích: Cập nhật Class Diagram.
- Prompt hoặc tóm tắt prompt: Giữ sơ đồ gốc để so sánh, thêm các lớp/giao diện đã thảo luận và phân loại chúng theo bốn tầng; thống nhất màu và tiền tố I của interface.
- Kết quả: AI chỉnh một phương án sơ đồ và cập nhật sơ đồ chính theo yêu cầu.
- Phần đã sử dụng: Class Diagram phục vụ báo cáo thiết kế.
- Chỉnh sửa của nhóm: Nhóm yêu cầu giữ bản gốc lúc so sánh, chuyển Factory sang Application và giữ màu riêng cho enum, exception.

### 16. Thiết kế nhật ký thực thi

- Người sử dụng: Vinh
- Công cụ/mô hình: ChatGPT
- Mục đích: Thiết kế nhật ký thực thi.
- Prompt hoặc tóm tắt prompt: Phân định PipelineContext, ExecutionLog, ETLPipeline và ExecutionService; mô tả log khi chạy thành công hoặc thất bại, thời gian và số dòng xử lý.
- Kết quả: AI minh họa log và đề xuất bỏ việc đo thời lượng từng bước trùng lặp.
- Phần đã sử dụng: Log theo từng lần chạy với trạng thái và lỗi.
- Chỉnh sửa của nhóm: Nhóm phản biện trách nhiệm của Context, quyết định bỏ đo hiệu năng chi tiết.

### 17. Dựng sáu Sequence Diagram

- Người sử dụng: Đăng
- Công cụ/mô hình: ChatGPT
- Mục đích: Dựng sáu Sequence Diagram.
- Prompt hoặc tóm tắt prompt: Thiết kế SD01–SD06 cho tạo/cấu hình, lưu, tải, liệt kê/xóa, thực thi và xem log; thêm activation, alt, opt, loop, break và nhánh lỗi.
- Kết quả: AI dựng sáu sơ đồ, mô tả đọc, kiểm tra schema, biến đổi, ghi đích và ghi log.
- Phần đã sử dụng: Các luồng tương tác chính trên UML.
- Chỉnh sửa của nhóm: Nhóm xác định nội dung từng sơ đồ, yêu cầu thông báo lỗi tiếng Việt và dừng khi dữ liệu không hợp lệ.

### 18. Triển khai mã nguồn ETL

- Người sử dụng: Vinh
- Công cụ/mô hình: ChatGPT
- Mục đích: Triển khai mã nguồn ETL.
- Prompt hoặc tóm tắt prompt: Dựa trên Class Diagram và Sequence Diagram để hiện thực Source CSV/JSON, sáu Transformer, Sink CSV/SQLite, Pipeline, Schema, Context và dịch vụ thực thi; chỉ dùng DataFrame làm cấu trúc bảng.
- Kết quả: AI trực tiếp sinh khung mã và test; AI báo cáo 27/27 test đạt tại mốc này.
- Phần đã sử dụng: Lõi ETL, cấu hình mẫu và kiểm thử ban đầu.
- Chỉnh sửa của nhóm: Nhóm cung cấp thiết kế, ràng buộc thư viện và yêu cầu sửa những điểm không khớp.

### 19. Triển khai quản lý Pipeline

- Người sử dụng: Đăng
- Công cụ/mô hình: ChatGPT
- Mục đích: Hiện thực các chức năng quản lý cấu hình và phiên làm việc.
- Prompt hoặc tóm tắt prompt: Từ sơ đồ thiết kế, triển khai PipelineManagementService, PipelineConfig, ComponentConfig, PipelineMapper, PipelineSession, Factory/Registry và JSONPipelineRepository để tạo, cấu hình, lưu, tải, xem danh sách và xóa Pipeline.
- Kết quả: AI hỗ trợ sinh mã cho tầng quản lý, ánh xạ cấu hình và kho JSON trong đợt triển khai ban đầu.
- Phần đã sử dụng: Phân hệ quản lý/cấu hình Pipeline và các cấu hình mẫu.
- Chỉnh sửa của nhóm: Nhóm đối chiếu các lớp với sơ đồ và ranh giới hai phân hệ.

### 20. Tổ chức repository và đóng gói

- Người sử dụng: Đăng
- Công cụ/mô hình: ChatGPT
- Mục đích: Tổ chức repository và đóng gói.
- Prompt hoặc tóm tắt prompt: Đối chiếu code với tài liệu tổ chức dự án, chuyển mã vào `src/etl_framework/`, thêm `config/`, `data/`, `tests/`, `docs/`, `packaging/`; chuẩn bị gói Windows.
- Kết quả: AI chỉnh cấu trúc, README, script đóng gói; lúc đó ZIP mới được kiểm tra bằng tệp giả lập, EXE chưa dựng được.
- Phần đã sử dụng: Cây thư mục và hướng dẫn phát hành.
- Chỉnh sửa của nhóm: Nhóm yêu cầu giữ lệnh `python main.py` và đối chiếu bản phát hành cuối.

### 21. Đổi quy ước mã định danh

- Người sử dụng: Vinh
- Công cụ/mô hình: ChatGPT
- Mục đích: Đổi quy ước mã định danh.
- Prompt hoặc tóm tắt prompt: Thay UUID bằng mã PIPE, SRC, TRANS, SINK, RUN có số thứ tự; tránh trùng trong Pipeline, phiên và kho lưu trữ.
- Kết quả: AI sửa cơ chế sinh mã và giao diện hiển thị; AI báo cáo 29/29 test đạt.
- Phần đã sử dụng: ID dễ đọc trong code, console, demo và README.
- Chỉnh sửa của nhóm: Nhóm nêu bất tiện của UUID và đưa mẫu mã mong muốn.

### 22. Phân công hai phân hệ

- Người sử dụng: Đăng
- Công cụ/mô hình: ChatGPT
- Mục đích: Phân công hai phân hệ.
- Prompt hoặc tóm tắt prompt: Chia việc nhóm thành quản lý/cấu hình Pipeline và thực thi ETL; xác định phạm vi lớp, test và cách dùng nhánh Git.
- Kết quả: AI đề xuất phân chia trách nhiệm và hai gói mã phụ thuộc nhau.
- Phần đã sử dụng: Bảng phân công và phương án làm việc trên Git.
- Chỉnh sửa của nhóm: Nhóm xác định yêu cầu chia việc cho hai thành viên, kiểm tra lại đóng góp thực tế.

### 23. Tạo Wizard cấu hình

- Người sử dụng: Đăng
- Công cụ/mô hình: ChatGPT
- Mục đích: Tạo Wizard cấu hình.
- Prompt hoặc tóm tắt prompt: Thay nhập JSON thủ công bằng câu hỏi từng trường, lựa chọn đánh số, mặc định, gợi ý cột và màn hình xem lại trước khi áp dụng.
- Kết quả: AI tạo `pipeline_wizard.py`, chỉnh console, README và integration test.
- Phần đã sử dụng: Luồng cấu hình thân thiện và test tương ứng.
- Chỉnh sửa của nhóm: Nhóm chỉ ra việc nhập JSON khó hiểu và yêu cầu giao diện theo từng bước.

### 24. Tinh giản Wizard sau thử nghiệm

- Người sử dụng: Đăng
- Công cụ/mô hình: ChatGPT
- Mục đích: Tinh giản Wizard sau thử nghiệm.
- Prompt hoặc tóm tắt prompt: So sánh việc giữ hoặc bỏ menu sửa riêng Source, Transformer, Sink; chốt giữ Wizard nhập lại từ đầu, hỗ trợ hủy và giữ cấu hình cũ nếu cấu hình mới lỗi.
- Kết quả: AI bỏ menu chỉnh sửa sâu, đồng bộ code, README, test và UML; AI báo cáo 36/36 test đạt.
- Phần đã sử dụng: Phiên bản Wizard được chốt trong trao đổi.
- Chỉnh sửa của nhóm: Nhóm cân nhắc độ phức tạp, quyết định không bắt người dùng nhập cấu trúc JSON lồng nhau.

### 25. Kiểm thử SQLite và xử lý lỗi môi trường

- Người sử dụng: Vinh
- Công cụ/mô hình: ChatGPT
- Mục đích: Kiểm thử SQLite và xử lý lỗi môi trường.
- Prompt hoặc tóm tắt prompt: Sửa lỗi import, thiếu pandas và khác biệt môi trường Python; bổ sung unit test SQLiteSink cho tạo bảng, APPEND, REPLACE, FAIL.
- Kết quả: AI chỉnh hướng dẫn chạy và bổ sung kiểm thử SQLiteSink; AI báo cáo số test tăng đến 34 ở một mốc trung gian.
- Phần đã sử dụng: Cách chạy chương trình và unit test SQLite.
- Chỉnh sửa của nhóm: Nhóm tự chạy, cung cấp lỗi thực tế và yêu cầu test trực tiếp phần ghi SQLite.

### 26. Cải tiến console và integration test

- Người sử dụng: Đăng
- Công cụ/mô hình: ChatGPT
- Mục đích: Đồng bộ giao diện quản lý Pipeline với các luồng sử dụng thực tế.
- Prompt hoặc tóm tắt prompt: Dựa trên luồng console, cho phép chọn Pipeline bằng số hoặc mã, nhập lại khi chọn sai và hủy thao tác; bổ sung integration test cho tạo, cấu hình, lưu, tải, xóa và trường hợp hủy Wizard.
- Kết quả: AI chỉnh `console_ui.py`, các ca integration test và luồng kiểm tra đầu vào.
- Phần đã sử dụng: Điều hướng menu và kiểm thử tích hợp phân hệ quản lý.
- Chỉnh sửa của nhóm: Nhóm yêu cầu giao diện dễ thao tác và các ca test phản ánh đúng hành vi người dùng.

### 27. Đồng bộ sơ đồ với code

- Người sử dụng: Vinh
- Công cụ/mô hình: ChatGPT
- Mục đích: Đồng bộ sơ đồ với code.
- Prompt hoặc tóm tắt prompt: Đối chiếu Use Case, Class Diagram, Sequence Diagram với mã nguồn và UI; bổ sung nhánh lỗi, hủy, xác nhận; dùng đúng tên lớp, phương thức và luồng dựng Pipeline.
- Kết quả: AI chỉnh các sơ đồ mức phân tích và thiết kế, sửa bố cục các nhánh để dễ đọc.
- Phần đã sử dụng: Bộ UML phục vụ báo cáo và thuyết trình.
- Chỉnh sửa của nhóm: Nhóm yêu cầu kiểm tra tên phương thức theo code và chỉ ra những vị trí sơ đồ khó đọc.

### 28. Rà soát báo cáo theo mã nguồn

- Thời gian: 20/12/2026
- Người sử dụng: Vinh
- Công cụ/mô hình: ChatGPT
- Mục đích: Rà soát báo cáo theo mã nguồn.
- Prompt hoặc tóm tắt prompt: Kiểm tra yêu cầu, quy tắc nghiệp vụ, UML và kiểm thử theo code hiện có; thống nhất mã UC01–UC08; chỉ sửa báo cáo, không đổi code ở lượt này.
- Kết quả: AI chỉnh báo cáo và sơ đồ; AI báo cáo 33 ca tại mốc đó: 20 unit đạt, 11 integration đạt, 1/2 UI đạt.
- Phần đã sử dụng: Nội dung báo cáo và UML cập nhật.
- Chỉnh sửa của nhóm: Nhóm yêu cầu bám sát hành vi chương trình, kiểm tra lại số liệu của bản cuối.

### 29. Trình bày minh chứng và phụ lục

- Thời gian: 20/12/2026–21/12/2026
- Người sử dụng: Vinh
- Công cụ/mô hình: ChatGPT
- Mục đích: Trình bày minh chứng và phụ lục.
- Prompt hoặc tóm tắt prompt: Tách bảng kiểm thử, mô tả mục tiêu thao tác, sắp ảnh minh chứng; trình bày cấu hình mẫu và nội dung gói Windows ZIP.
- Kết quả: AI đề xuất câu chữ và bố cục phụ lục, bảng kiểm thử.
- Phần đã sử dụng: Minh chứng kiểm thử và phụ lục báo cáo.
- Chỉnh sửa của nhóm: Nhóm cung cấp ảnh, yêu cầu chỉnh tỷ lệ và thứ tự trình bày.

### 30. Chỉnh slide thuyết trình

- Thời gian: 25/12/2026
- Người sử dụng: Vinh
- Công cụ/mô hình: ChatGPT
- Mục đích: Chỉnh slide thuyết trình.
- Prompt hoặc tóm tắt prompt: Sửa chữ tràn, vẽ cây thư mục bằng LaTeX/TikZ, bổ sung ví dụ cho bốn nguyên lý OOP và Factory, viết lại kết luận và mục lục.
- Kết quả: AI chỉnh nội dung, bố cục và báo cáo đã biên dịch slide.
- Phần đã sử dụng: Slide về tổ chức mã nguồn, OOP, Design Pattern và kết luận.
- Chỉnh sửa của nhóm: Nhóm chỉ rõ lỗi trình bày, yêu cầu ví dụ ngắn và giữ cách biểu diễn dạng cây.

## Tuyên bố

Nhóm chịu trách nhiệm về tính đúng đắn, bản quyền, số liệu thực nghiệm và mọi nội dung đã nộp.

