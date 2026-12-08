# PHÂN TÍCH BÀI 5: HỆ THỐNG SAO KÊ TÀI KHOẢN TRÊN ỨNG DỤNG MB BANK

## 1. Phân tích Input / Output & Luồng chương trình

| Chức năng | Input | Output (trường hợp thường) | Xử lý các bẫy |
|---|---|---|---|
| **1. Xem sao kê gần nhất** (`latest_first`) | `txs`, `k` (nguyên dương) | `k` dòng `<mã> \| <nội dung> \| <+/-tiền>` (mới nhất trước) | Bẫy 1 (`k > len(txs)` in tất cả, lịch sử rỗng không in dòng nào); Bẫy 4 (300.000 giao dịch < 1 giây); `k` sai → `Lỗi: Số giao dịch phải là số nguyên dương` |
| **2. Ghi giao dịch** (`add_tx`) | `txs`, nội dung, số tiền (`+/-`, khác 0) | `Đã ghi <MÃ>: <+/-tiền>.` | Bẫy 2: nội dung rỗng → `Lỗi: Nội dung không được để trống`; số tiền `0`, `-0`, `1.5`, chữ → `Lỗi: Số tiền phải là số nguyên khác 0 (âm là tiền ra)` |
| **3. Quan sát dung lượng list** (`capacity_steps`) | `n` (`1–100`) | Bảng `số phần tử \| getsizeof (byte)` tại mốc `0` và mỗi khi `getsizeof` đổi | Bẫy 3: đo trực tiếp bằng `sys.getsizeof` trên máy chạy; `n` ngoài `1–100` → `Lỗi: Số phần tử phải là số nguyên từ 1 đến 100` |
| **4. Đo bản cũ và bản mới** (`benchmark`) | `SIZES = (20000, 40000, 80000)` | Bảng `n \| insert(0) (ms) \| đọc từ cuối (ms)` | Đo bằng `timeit` trên `make_big_txs(n)` |
| **5. Thoát** | Chọn `5` | `Cảm ơn quý khách đã sử dụng MB Bank!` | Menu chính sai → `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.` |

### Luồng chương trình (`main.py`)
```text
1. Khởi tạo txs ← make_txs() (5 giao dịch mẫu)
2. LẶP VÔ HẠN:
   a. In menu chính (show_menu) và đọc choice
   b. "1" → đọc k, gọi latest_first(txs, k) và in từng giao dịch
      "2" → đọc nội dung & số tiền, gọi add_tx() trong try/except
      "3" → đọc n (1-100), gọi capacity_steps(n) và in bảng
      "4" → gọi benchmark(SIZES, number=1) và in bảng so sánh
      "5" → in lời chào và dừng
      Khác → in thông báo lựa chọn không hợp lệ
```

---

## 2. Phân tích `statement_slow` vs. `latest_first` & Số đo thực tế

- **Số phần tử bị dịch trong `statement_slow` (`insert(0, tx)` lặp `n` lần):**
  - Ở bước `0, 1, 2, ..., n - 1`, mỗi lần `insert(0, tx)` phải đẩy toàn bộ `i` phần tử đang có sang phải `1` ô.
  - Tổng số phần tử bị dịch = $0 + 1 + 2 + \dots + (n - 1) = \frac{n(n - 1)}{2}$ → thời gian **`O(n²)`**, bộ nhớ phụ `O(n)`.
- **Bản mới `latest_first(txs, k)` (đọc từ cuối + `append`):**
  - Không dịch phần tử nào; duyệt ngược từ `n - 1` lùi về `max(0, n - k)` và `append` (`O(1)` khấu hao).
  - Độ phức tạp thời gian: **`O(min(k, n))`** (khi `k = n` là **`O(n)`**); bộ nhớ phụ: `O(min(k, n))`.

### Bảng đo thực tế Chức năng 4 (Python `3.13.15`, `Windows 11`)

| `n` (số giao dịch) | `insert(0)` — `statement_slow` (ms) | Đọc từ cuối — `latest_first` (ms) | Hệ số tăng khi `n` gấp đôi |
|---:|---:|---:|---|
| 20.000 | 150.93 | 1.59 | Bản mới nhanh hơn ~95 lần |
| 40.000 | 700.88 | 3.61 | `insert(0)` tăng **×4,64** (`O(n²)`); bản mới tăng **×2,27** (`O(n)`) |
| 80.000 | 2734.94 | 6.18 | `insert(0)` tăng **×3,90** (`O(n²)`); bản mới tăng **×1,71** (`O(n)`) |

*(Tại `n = 300.000`, `latest_first` chạy dưới 0,05 giây trong khi `statement_slow` sẽ tốn ~40 giây!)*

---

## 3. Bảng mốc đổi dung lượng `capacity_steps(40)` (CPython 64-bit, Python `3.13.15`)

| Số phần tử (`len`) | `sys.getsizeof` (byte) | Mức tăng (byte) | Số ô tăng thêm (`÷ 8 byte`) | Sức chứa (`capacity`) |
|---:|---:|---:|---:|---:|
| 0 | 56 | *(rỗng)* | — | 0 |
| 1 | 88 | +32 | +4 ô | 4 |
| 5 | 120 | +32 | +4 ô | 8 |
| 9 | 184 | +64 | +8 ô | 16 |
| 17 | 248 | +64 | +8 ô | 24 |
| 25 | 312 | +64 | +8 ô | 32 |
| 33 | 376 | +64 | +8 ô | 40 |

- **Vì sao `append` vẫn rất nhanh trung bình (`O(1)` khấu hao) dù thỉnh thoảng phải cấp phát lại?**
  Vì CPython không chỉ thêm 1 ô mỗi khi đầy mà cấp phát dư theo tỉ lệ tăng trưởng (khoảng `~12,5%` + hằng số nhỏ, ban đầu `+4, +4, +8, +8...`). Phần lớn các lần `append` chỉ ghi thẳng vào ô trống có sẵn mất **`O(1)`**; chi phí sao chép ở các mốc hiếm hoi khi đầy được **khấu hao (chia đều)** cho toàn bộ `n` lần `append`, nên trung bình mỗi lần vẫn là **`O(1)`** và tổng `n` lần là **`O(n)`**.
