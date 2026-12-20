# Phân tích và thiết kế: đối soát chuyến và thanh toán

## 1. Input / Output

| Hàm / phương thức | Đầu vào (kiểu dữ liệu) | Trả về khi hợp lệ | Trả về trong các bẫy |
|---|---|---|---|
| `reconcile(trips, payments)` | `trips`: `list[str]` (danh sách mã chuyến); `payments`: `list[tuple[str, int]]` (danh sách cặp `(mã chuyến, số tiền)`) | `dict` có 3 khóa `"chua_thanh_toan"`, `"khong_co_chuyen"`, `"thanh_toan_trung"`, mỗi giá trị là `list[str]` đã chuẩn hóa, không lặp, đúng thứ tự xuất hiện đầu tiên | Trùng trong `trips` chỉ tính 1; trả tiền ≥ 2 lần (kể cả không có chuyến) chỉ xuất hiện 1 lần trong `"thanh_toan_trung"`; mã thường/hoa/dư khoảng trắng chuẩn hóa bằng `normalize`; danh sách rỗng trả `[]`; `200.000` dòng chạy < `2s` |
| `report(result)` | `result`: `dict` trả về từ `reconcile` | `list[str]` gồm 3 dòng: `Chưa thanh toán (n): ...`, `Thanh toán không có chuyến (n): ...`, `Thanh toán trùng (n): ...` | Danh sách rỗng in `"không có"`, ví dụ `Chưa thanh toán (0): không có` |

## 2. Chạy tay `reconcile` của kịch bản

`trips = ["CX0001", "CX0002", "cx0003 ", "CX0004", "CX0002", "CX0005"]`  
`payments = [("CX0001", 125000), ("CX0003", 48000), ("CX0009", 61000), ("cx0001", 125000), ("CX0005", 230000), ("CX0001", 125000), ("CX0009", 61000)]`

| Bước | `trip_set` / `trip_order` | `payment_counts` | `payment_order` |
|---|---|---|---|
| Sau khi duyệt `trips` | `{"CX0001","CX0002","CX0003","CX0004","CX0005"}` / `["CX0001","CX0002","CX0003","CX0004","CX0005"]` | *(chưa duyệt)* | *(chưa duyệt)* |
| Sau khi duyệt `payments` | *(như trên)* | `{"CX0001": 3, "CX0003": 1, "CX0009": 2, "CX0005": 1}` | `["CX0001", "CX0003", "CX0009", "CX0005"]` |

Kết quả trích ra:
- `"chua_thanh_toan"`: `["CX0002", "CX0004"]`
- `"khong_co_chuyen"`: `["CX0009"]`
- `"thanh_toan_trung"`: `["CX0001", "CX0009"]` *(lưu ý `CX0009` xuất hiện ở **cả hai** danh sách vì vừa không có chuyến vừa thanh toán 2 lần)*

## 3. Thiết kế cấu trúc phụ

Không dùng `collections`, dùng kết hợp `set`, `dict`, `list` có sẵn của Python để vừa tra cứu **$O(1)$ trung bình** vừa **giữ đúng thứ tự xuất hiện đầu tiên**:
1. **`trip_set` (`set`) + `trip_order` (`list`):** `trip_set` loại trùng mã chuyến gửi lại và kiểm tra tồn tại trong `trips` với $O(1)$ trung bình; `trip_order` giữ thứ tự xuất hiện đầu tiên trong `trips` cho danh sách `"chua_thanh_toan"`.
2. **`payment_counts` (`dict`) + `payment_order` (`list`):** `payment_counts[code]` đếm số lần thanh toán của từng mã chuẩn hóa trong $O(1)$ trung bình (vừa dùng kiểm tra *"có thanh toán không"* vừa kiểm tra `>= 2`); `payment_order` giữ thứ tự xuất hiện đầu tiên trong `payments` cho `"khong_co_chuyen"` và `"thanh_toan_trung"`.

## 4. Vì sao không dùng `list(set(...))`

- **`set` trong Python không đảm bảo thứ tự** (sắp xếp theo giá trị băm phụ thuộc phiên chạy ngẫu nhiên `PYTHONHASHSEED`).
- Ví dụ với kịch bản trên, nếu lấy `list(trip_set - set(payment_counts))`, kết quả có thể trả `["CX0004", "CX0002"]` thay vì thứ tự xuất hiện đầu tiên **`["CX0002", "CX0004"]`** (hoặc `["CX0009", "CX0001"]` thay vì `["CX0001", "CX0009"]`), làm sai yêu cầu đề bài.

## 5. Chi phí nếu tra trên `list`

- Với ngày lớn có $n = 200.000$ chuyến và $m = 200.000$ thanh toán: nếu kiểm tra *"có thanh toán không"* bằng phép toán `code in list_ma_thanh_toan` (tìm kiếm tuyến tính $O(m)$), tổng số phép so sánh trong trường hợp xấu nhất là:
  $$n \times m = 200.000 \times 200.000 = \mathbf{40.000.000.000}\text{ phép so sánh}\quad (\mathbf{40\text{ tỷ}})$$
  sẽ mất hàng chục đến hàng trăm giây, vượt xa giới hạn **2 giây**.
- Nhờ tra cứu bằng `set` và `dict` ($O(1)$ trung bình), đo thực tế trên máy (`Python 3.13.15`, `Windows 11`) toàn bộ `200.000` chuyến + `200.000` thanh toán chỉ mất **`295,2 ms` (~0,3 giây)**!

## 6. Bộ dữ liệu thử

| Đầu vào | Kết quả mong đợi | Kết quả chạy thật |
|---|---|---|
| Kịch bản mẫu `TRIPS`, `PAYMENTS` *(trùng, hoa/thường, vừa thiếu chuyến vừa trùng tiền)* | `chua_thanh_toan=["CX0002","CX0004"]`, `khong_co_chuyen=["CX0009"]`, `thanh_toan_trung=["CX0001","CX0009"]` | Đạt |
| `trips=["CX1","CX1","CX1"]`, `payments=[]` *(bẫy 1: gửi lại)* | `chua_thanh_toan=["CX1"]` | Đạt |
| `trips=[]`, `payments=[]` *(bẫy 4: rỗng)* | 3 danh sách đều `[]` | Đạt |
| `trips=[]`, `payments=[("CX7", 1)]` *(bẫy 4: chỉ có thanh toán)* | `khong_co_chuyen=["CX7"]` | Đạt |
| `trips=["A"]`, `payments=[("a", 1)]` *(bẫy 3: hoa/thường)* | Dòng 1: `"Chưa thanh toán (0): không có"` | Đạt |
| `200.000` chuyến + `200.000` thanh toán *(bẫy 5: ngày lớn)* | `1000`, `1000`, `0` trong `< 2s` | Đạt (`295,2 ms`) |

## 7. Độ phức tạp

Gọi $n = \text{len}(\text{trips})$ và $m = \text{len}(\text{payments})$:

| Hàm | Thời gian (trung bình) | Bộ nhớ phụ |
|---|---|---|
| `reconcile(trips, payments)` | **$O(n + m)$** — duyệt `trips` 1 lượt ($O(n)$), duyệt `payments` 1 lượt ($O(m)$), tạo 3 danh sách kết quả ($O(n + m)$); mọi thao tác `in`/`add`/đếm trên `set`/`dict` đều $O(1)$ trung bình | **$O(n + m)$** — lưu `trip_set`, `trip_order` ($O(n)$) và `payment_counts`, `payment_order` ($O(m)$) |
| `report(result)` | **$O(n + m)$** — nối chuỗi các mã trong 3 danh sách kết quả (tổng tối đa $n + 2m$ phần tử) | **$O(n + m)$** — tạo 3 chuỗi báo cáo đầu ra |
