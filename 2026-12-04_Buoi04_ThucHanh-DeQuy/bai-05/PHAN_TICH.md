# PHÂN TÍCH BÀI 5: HỆ THỐNG LỊCH SỬ GIAO DỊCH VÍ ZALOPAY

## 1. Phân tích Input / Output & Luồng chương trình

| Chức năng | Input | Output (trường hợp thường) | Xử lý các bẫy |
|---|---|---|---|
| **1. Xem số dư & khoản chi lớn nhất** (`summary`, `balance`, `largest_spend`) | `txs` | `Số dư: <tiền> (tính bằng <đệ quy/vòng lặp>, <n> giao dịch)` + `Khoản chi lớn nhất: <mã> <tiền>` (khi `n <= 500`) | Bẫy 1 (`n > 500` như `20.006` / `100.000` giao dịch tự chuyển sang `net_loop`, không gọi đệ quy); Bẫy 3 (không có khoản chi → `None`; bằng nhau lấy khoản đứng trước) |
| **2. Nạp hoặc chi** (`add_tx`) | `txs`, `kind_text`, `amount_text` | `Đã ghi <mã>. Số dư: <tiền>` | Bẫy 4: sai loại (`Loại phải là NAP hoặc CHI`), số tiền `<= 0` hoặc không nguyên (`Số tiền phải là số nguyên dương`), chi vượt số dư (`Số dư không đủ: còn <tiền>`); chi đúng bằng số dư vẫn hợp lệ |
| **3. Nạp lịch sử dài** | Chọn `3` | `Đã nạp lịch sử 20006 giao dịch.` | Gán `txs = make_txs() + make_big_txs(20000)` |
| **4. Đo đệ quy & vòng lặp** (`benchmark_menu`) | `SIZES = (200, 400, 800)` và `n = 5.000` | Bảng `n \| đệ quy (ms) \| vòng lặp (ms)` + `Đệ quy với 5000 giao dịch: gặp RecursionError` | `recursion_fails(5000)` bắt `RecursionError` và trả `True` |
| **5. Thoát** | Chọn `5` | `Đã đăng xuất ví. Tạm biệt!` | Menu chính sai → `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.` |

### Luồng chương trình (`main.py`)
```text
1. Khởi tạo txs ← make_txs()
2. LẶP VÔ HẠN:
   a. In menu chính (show_menu) và đọc choice
   b. "1" → summary(txs) | "2" → đọc loại & tiền, gọi add_tx() trong try/except
      "3" → txs ← make_txs() + make_big_txs(20000) | "4" → benchmark_menu()
      "5" → in "Đã đăng xuất ví. Tạm biệt!" và dừng
      Khác → in thông báo lựa chọn không hợp lệ
```

---

## 2. Call Stack của `net_rec` & Nguyên nhân `RecursionError` với 5.000 giao dịch

- **Call Stack của `net_rec(txs, i=0)` tại lúc sâu nhất với 3 giao dịch (`txs[0..2]`):**
```text
[Đỉnh] net_rec(txs, i=3)  -> i >= len(txs), trả về 0
       net_rec(txs, i=2)  -> chờ net_rec(txs, 3), cộng delta_2
       net_rec(txs, i=1)  -> chờ net_rec(txs, 2), cộng delta_1
[Đáy]  net_rec(txs, i=0)  -> chờ net_rec(txs, 1), cộng delta_0
```
- **Số khung đồng thời trên stack với `n` giao dịch:** **`n + 1` khung** (`i = 0, 1, ..., n`) → **bộ nhớ phụ của `net_rec` là `O(n)`** (dù không cắt list).
- **Vì sao `5.000` giao dịch gây `RecursionError`?**
  - Giới hạn đệ quy mặc định trên máy đo (`sys.getrecursionlimit()`, Python `3.13.15` Windows 11) là **`1000`**.
  - `net_rec` trên `5.000` giao dịch cần xếp chồng **`5.001` khung hàm** liên tiếp, vượt xa mức `1.000` nên Python ngắt ngay bằng `RecursionError: maximum recursion depth exceeded`.

---

## 3. Kết quả đo Chức năng 4 & So sánh Đệ quy vs Vòng lặp

- **Môi trường đo:** Python `3.13.15`, `Windows 11`, `sys.getrecursionlimit() = 1000`:

| `n` (số giao dịch) | Đệ quy `net_rec` (ms) | Vòng lặp `net_loop` (ms) | Nhận xét |
|---:|---:|---:|---|
| 200 | 0.019 | 0.007 | Vòng lặp nhanh hơn ~2,7 lần |
| 400 | 0.052 | 0.012 | Cả hai đều tăng tuyến tính `O(n)` |
| 800 | 0.114 | 0.026 | Vòng lặp nhanh hơn ~4,4 lần |
| 5.000 | **Gặp `RecursionError`** | Chạy tức thì (`< 0.2 ms`) | Đệ quy vượt giới hạn stack |

### So sánh Đệ quy (`net_rec`) và Vòng lặp (`net_loop`)

| Tiêu chí | Đệ quy theo chỉ số (`net_rec`) | Vòng lặp (`net_loop`) |
|---|---|---|
| **Thời gian (Big-O)** | `O(n)` (nhưng hằng số chậm hơn 3–4 lần do chi phí tạo/huỷ khung hàm) | `O(n)` (rất nhanh, không tốn chi phí gọi hàm lặp lại) |
| **Bộ nhớ phụ (Big-O)** | `O(n)` (lưu `n + 1` khung trên Call Stack) | **`O(1)`** (chỉ dùng đúng 1 biến `total`) |
| **Độ an toàn với dữ liệu lớn** | Kém — văng `RecursionError` khi `n >= 1.000` | Rất cao — xử lý `100.000` giao dịch an toàn trong `< 0,02` giây |

- **Vì sao KHÔNG nên sửa bằng cách tăng `sys.setrecursionlimit(...)`?**
  Giới hạn `1.000` của Python tồn tại để bảo vệ **ngăn xếp bộ nhớ (C stack)** của hệ điều hành. Nếu tăng lên quá lớn (vd `50.000` hay `100.000`), khi lịch sử thực tế phình to sẽ gây **tràn C stack (Stack Overflow / Segmentation Fault)** làm sập đột ngột toàn bộ tiến trình ứng dụng mà không kịp bắt lỗi. Do đó cách xử lý đúng kỹ thuật là tự động chuyển sang vòng lặp (`O(1)` bộ nhớ) khi dữ liệu lớn (`len(txs) > RECURSION_SAFE`).
