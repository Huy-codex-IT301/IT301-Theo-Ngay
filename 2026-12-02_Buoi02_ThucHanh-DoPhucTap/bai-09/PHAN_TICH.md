# PHÂN TÍCH BÀI 9: TỐI ƯU BÁO CÁO CUỐI CA CỦA THE COFFEE HOUSE

## 1. Phân tích Input / Output & Luồng chương trình

| Chức năng | Input | Output (trường hợp thường) | Xử lý bẫy |
|---|---|---|---|
| **1. Ghi đơn mới** (`add_menu` / `add_order`) | `orders`, số thứ tự món (`1-5`), số ly (`1-20`) | Tự sinh mã `TCHxxxx`, thêm vào cuối sổ, in `Đã ghi <mã>: <ly> ly <món>.` | Món ngoài `1-5` → `Lỗi: Món phải là số từ 1 đến 5`; số ly ngoài `1-20` hoặc không phải số nguyên → `Lỗi: Số ly phải là số nguyên từ 1 đến 20` (sổ giữ nguyên) |
| **2. Báo cáo cuối ca** (`report_menu` / `report_fast`) | `orders`, `top = 3` | In `Tổng: <a> ly, <b> món.`, `Bán chạy nhất: <món> (<k> ly).`, `3 đơn gần nhất: <mã>, ...` | Sổ rỗng → `(0, 0, None, 0, [])` và in `Ca này chưa có đơn nào.`; `top = 0` hoặc `top > len(orders)`; món bằng ly lấy món xuất hiện trước; không sửa `orders` |
| **3. Tra cứu đơn** (`find_order`) | `orders`, mã đơn | `<mã>: <ly> ly <món>.` | Không phân biệt hoa/thường & khoảng trắng; không có → `Không tìm thấy đơn.` |
| **4. Đo so sánh** (`benchmark_menu` / `benchmark`) | `SIZES = (5000, 10000, 20000)` | Bảng `n \| bản cũ (ms) \| bản mới (ms)` kèm hệ số tăng | Đo bằng `timeit` trên `make_big_orders(n)` |
| **5. Thoát** | Chọn `5` | `Đã chốt ca. Hẹn gặp lại!` | Menu chính sai → `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.` |

### Luồng chương trình (`main.py`)
```text
1. Khởi tạo sổ mẫu: orders ← make_orders()
2. LẶP VÔ HẠN:
   a. In menu chính (show_menu)
   b. Đọc lựa chọn (1-5)
   c. "1" → add_menu(orders) | "2" → report_menu(orders)
      "3" → đọc mã & gọi find_order(orders, code) | "4" → benchmark_menu()
      "5" → in "Đã chốt ca. Hẹn gặp lại!" và thoát
      Khác → in thông báo lựa chọn không hợp lệ
```

---

## 2. Phân tích các đoạn của `report_slow` (bản cũ)

Gọi `n = len(orders)` là số đơn hàng và `d` là số món khác nhau (`d ≤ n`):

| Đoạn trong `report_slow` | Việc làm | Thao tác list chính | Số bước theo `n`, `d` | Big-O |
|---|---|---|---|---|
| **Đoạn 1** (dòng 27–30) | Thu thập danh sách `drinks` không trùng | `order[1] not in drinks` (`O(d)`) và `drinks = drinks + [order[1]]` (sao chép toàn bộ list mỗi lần thêm mới, `O(d)`) | `~n × d + d²/2` | `O(n·d + d²)` |
| **Đoạn 2** (dòng 31–38) | Tính tổng ly từng món & tìm món bán chạy nhất | 2 vòng lặp lồng: duyệt `d` món × `n` đơn | `~d × n` | `O(n·d)` |
| **Đoạn 3** (dòng 39–41) | Tính tổng số ly toàn ca | Duyệt 1 vòng `orders` | `~n` | `O(n)` |
| **Đoạn 4** (dòng 42–46) | Lấy `top` đơn gần nhất (mới nhất trước) | **`recent.insert(0, order[0])`** lặp `n` lần (mỗi lần dịch toàn bộ phần tử sang phải!) + `pop()` | `1 + 2 + ... + (n - 1) = n(n - 1)/2` | **`O(n²)`** |

- **Đoạn chậm nhất khi `n` lớn:** **Đoạn 4 (`recent.insert(0, order[0])` trong vòng lặp `n` lần)** có độ phức tạp **`O(n²)`**. Vì list Python lưu liên tiếp trong bộ nhớ, mỗi lần `insert(0, ...)` phải đẩy toàn bộ các phần tử hiện có sang phải 1 ô; với `n = 200.000` đơn sẽ phải dịch tới ~`2 × 10¹⁰` phần tử, làm chương trình chậm khủng khiếp.

---

## 3. Thiết kế `report_fast` & So sánh thực nghiệm

### Cách thay thế từng đoạn (không dùng `dict`, `set`, `insert(0)`, `pop(0)`, nối `+`)
1. **Gộp Đoạn 3 + chuẩn bị dữ liệu (1 vòng `O(n)`):** Duyệt `orders` đúng một lần để cộng dồn `total` và trích list `items` gồm bộ `(tên_món, chỉ_số_đơn, số_ly)`.
2. **Thay Đoạn 1 + Đoạn 2 (`O(n log n)`):** Gọi `items.sort()` để các đơn cùng tên món đứng liền kề nhau và thứ tự bên trong mỗi món xếp theo `chỉ_số_đơn` tăng dần (phần tử đầu tiên của mỗi nhóm chính là vị trí xuất hiện đầu tiên trong sổ!). Sau đó duyệt 1 vòng `items` để đếm `num_drinks`, cộng dồn số ly từng món và chọn món bán chạy nhất (nếu bằng ly thì ưu tiên `first_idx` nhỏ hơn — khớp 100% `report_slow`).
3. **Thay Đoạn 4 (`O(min(top, n))`):** Thay vì `insert(0)` cả `n` đơn rồi `pop()` bỏ bớt, chỉ duyệt ngược đúng `top` đơn cuối cùng của `orders` từ `n - 1` lùi về `max(0, n - top)` và dùng `recent.append(...)` (`O(1)` mỗi bước).

### So sánh Big-O và số đo Chức năng 4
- **Big-O:** `report_slow` là **`O(n²)`** thời gian, `O(n)` bộ nhớ phụ; `report_fast` là **`O(n log n)`** thời gian, `O(n)` bộ nhớ phụ.
- **Số đo thực tế** (Python `3.13.15`, `Windows 11`, Chức năng 4):

| `n` | Bản cũ `report_slow` (ms) | Bản mới `report_fast` (ms) | Nhận xét |
|---:|---:|---:|---|
| 5.000 | 7.2 | 1.6 | Bản mới nhanh hơn ~4,5 lần |
| 10.000 | 20.2 (×2.8) | 3.4 (×2.2) | Bản cũ tăng gần bậc 2 do `insert(0)` |
| 20.000 | 64.1 (×3.2) | 9.3 (×2.7) | Bản mới nhanh hơn ~6,9 lần; chạy 200.000 đơn < 0,2 giây |

---

## 4. Nghiên cứu mở rộng: Đo thời gian đáng tin trong Python (`nghien_cuu.py`)

### 4.1. `time.perf_counter()` và `timeit.repeat()`
- **`time.perf_counter()`:** Trả về thời gian từ bộ đếm hiệu năng cao nhất của hệ điều hành (độ phân giải nano-giây, đơn điệu tăng — không bị nhảy ngược khi hệ thống đổi giờ đồng hồ), rất phù hợp để đo thời gian thực thi của một đoạn code.
- **`timeit.repeat(stmt, repeat=5, number=10)`:** Chạy lặp lại `repeat` nhóm độc lập (mỗi nhóm chạy `number` lần và tạm tắt Garbage Collector mặc định để giảm nhiễu), trả về danh sách `repeat` tổng thời gian để phân tích độ ổn định.
- **Vì sao lấy giá trị nhỏ nhất (`min`) hoặc trung vị (`median`) thay vì chỉ đo 1 lần?**
  - Một lần đo đơn lẻ rất dễ bị nhiễu bởi các tiến trình nền của hệ điều hành, chuyển ngữ cảnh CPU (context switch), hoặc trạng thái cache chưa nóng (cold cache).
  - Giá trị **nhỏ nhất (`min`)** phản ánh sát nhất tốc độ thực của thuật toán khi ít bị hệ điều hành chen ngang nhất (theo khuyến nghị chính thức của tài liệu `timeit` Python), còn **trung vị (`median`)** giúp loại bỏ các giá trị ngoại lai (outlier) tăng vọt bất thường tốt hơn trung bình cộng.

### 4.2. Kết quả đo thực tế (`python nghien_cuu.py` trên 50.000 đơn)
- **Môi trường:** Python `3.13.15` trên `Windows 11`.

| Phương pháp đo | Nhỏ nhất (min) | Trung vị (median) | Lớn nhất (max) |
|---|---:|---:|---:|
| 20 lần đo `time.perf_counter()` | 23.75 ms | 26.49 ms | 31.31 ms |
| `timeit.repeat(repeat=5, number=10)` (ms/lần) | 24.63 ms | 25.74 ms | 27.60 ms |

- **Giải thích vì sao các lần đo chênh nhau (từ `23.75 ms` tới `31.31 ms`):**
  1. Hệ điều hành Windows chia sẻ CPU cho nhiều tiến trình nền cùng lúc (trình duyệt, antivirus, dịch vụ hệ thống), nên có lần chạy bị ngắt quãng vài mili-giây.
  2. Tần số turbo của CPU và mức độ nóng của bộ nhớ đệm (CPU cache) thay đổi giữa các lần chạy.
  3. Với `perf_counter()` riêng lẻ, bộ dọn rác (Garbage Collector) của Python vẫn bật và có thể kích hoạt bất chợt giữa một lần đo, gây tăng vọt thời gian (`31.31 ms`); còn `timeit.repeat` chạy gộp 10 lần/nhóm và tắt GC nên biên độ dao động hẹp và ổn định hơn nhiều (`24.63 – 27.60 ms`).

### 4.3. Nguồn tham khảo
- Tài liệu chính thức Python — `time.perf_counter`: https://docs.python.org/3/library/time.html#time.perf_counter
- Tài liệu chính thức Python — `timeit.repeat`: https://docs.python.org/3/library/timeit.html#timeit.Timer.repeat
- *Ghi chú AI (AI-1):* Có tham khảo giải thích về `perf_counter`, `timeit.repeat` và lý do chọn `min`/`median`; tự viết `nghien_cuu.py` chạy trực tiếp trên máy để thu số liệu và kiểm chứng.
