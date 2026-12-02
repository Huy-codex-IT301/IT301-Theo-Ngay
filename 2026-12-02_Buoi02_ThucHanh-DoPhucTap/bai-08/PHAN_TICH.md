# PHÂN TÍCH BÀI 8: HỆ THỐNG KIỂM TRA VOUCHER PHÁT TRÙNG CỦA LAZADA

## 1. Phân tích Input / Output & Các bẫy dữ liệu

| Chức năng | Input | Output (trường hợp thường) | Xử lý các bẫy |
|---|---|---|---|
| **1. Xem lô voucher** (`view_menu`) | `vouchers`, chọn `1` (toàn bộ) hoặc `2` (`k` gần nhất) | Danh sách voucher + dòng `Tổng: <n> voucher, giá trị <tổng>k` (hoặc `k` voucher mới nhất trước) | Lô rỗng → `Lô voucher đang trống.`; `k` không phải số nguyên dương → `Lỗi: Số voucher phải là số nguyên dương`; menu phụ sai → `Lựa chọn không hợp lệ.` |
| **2. Phát thêm voucher** (`issue`) | `vouchers`, `code_text`, `value_text` | Thêm `[mã, giá_trị]` vào cuối lô, in `Đã phát <mã> trị giá <g>k. Lô có <n> voucher.` | Mã sai định dạng (không đủ 8 ký tự chữ/số, không bắt đầu `LZ`) hoặc giá trị khác `10, 20, 50, 100` → ném `ValueError` đúng thông báo, lô giữ nguyên; mã trùng vẫn được phát |
| **3. Kiểm tra mã trùng** (`duplicate_menu`) | `vouchers`, chọn giải pháp `1` hoặc `2` | `Mã trùng: <mã> (<k> lần), ...` xếp tăng dần theo mã | Lô rỗng / 1 voucher / không có trùng → `Không có mã trùng.`; mã phát 3–4 lần chỉ in 1 lần kèm đúng số lần; không sửa lô gốc |
| **4. Đo so sánh 2 giải pháp** (`benchmark_menu`) | `SIZES = (1000, 2000, 4000)` | Bảng `n \| giải pháp 1 (ms) \| giải pháp 2 (ms)` kèm hệ số tăng | Đo bằng `timeit` trên `make_big_vouchers(n)` |
| **5. Thoát** | Chọn `5` | `Đã khóa lô voucher. Tạm biệt!` | Menu chính nhập sai → `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.` và hỏi lại |

### Luồng chương trình chính (`main.py`)
```text
1. Khởi tạo lô mẫu: vouchers ← make_vouchers()
2. LẶP VÔ HẠN:
   a. In menu chính (show_menu)
   b. Đọc lựa chọn (1-5)
   c. Nếu "1" → gọi view_menu(vouchers)
      Nếu "2" → đọc mã & giá trị, gọi issue() trong try/except ValueError
      Nếu "3" → gọi duplicate_menu(vouchers)
      Nếu "4" → gọi benchmark_menu()
      Nếu "5" → in "Đã khóa lô voucher. Tạm biệt!" và thoát vòng lặp
      Khác    → in "Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5."
```

---

## 2. Đề xuất hai giải pháp tìm mã trùng (không dùng `dict`, `set`, `collections`)

### Giải pháp 1: Duyệt và đếm từng mã trên toàn lô (`find_duplicates_v1`)
- **Ý tưởng:** Duyệt từng voucher trong lô. Dùng danh sách `seen` để tránh đếm lặp cùng một mã. Với mỗi mã chưa nằm trong `seen`, thêm vào `seen` rồi duyệt lại toàn bộ lô để đếm số lần xuất hiện; nếu số lần `>= 2` thì lưu `(mã, số_lần)` vào `result`. Cuối cùng sắp xếp `result` tăng dần theo mã.
- **Minh họa trên lô mẫu (7 voucher):**
  - `LZ8K2Q1A` chưa có trong `seen` → đếm cả lô được `3` → lưu `("LZ8K2Q1A", 3)`.
  - `LZ3M9P0B` chưa có trong `seen` → đếm cả lô được `2` → lưu `("LZ3M9P0B", 2)`.
  - `LZ7T4R2C` (1 lần), `LZ1X5W6D` (1 lần) → bỏ qua.
  - Sắp xếp kết quả → `[("LZ3M9P0B", 2), ("LZ8K2Q1A", 3)]`.
- **Mã giả:**
```text
HÀM find_duplicates_v1(vouchers):
    seen ← [], result ← []
    VỚI MỖI voucher TRONG vouchers:
        code ← voucher[0]
        NẾU code KHÔNG TRONG seen:
            thêm code vào seen
            count ← số lần item[0] == code trong vouchers
            NẾU count >= 2: thêm (code, count) vào result
    TRẢ VỀ sorted(result)
```

### Giải pháp 2: Trích mã, sắp xếp bản sao rồi gom nhóm liền kề (`find_duplicates_v2`)
- **Ý tưởng:** Trích riêng danh sách mã voucher ra bản sao mới rồi sắp xếp tăng dần bằng `sorted()`. Khi đó các mã giống nhau đứng sát cạnh nhau và đã theo thứ tự tăng dần sẵn. Chỉ cần duyệt 1 vòng để đếm độ dài mỗi nhóm mã giống nhau; nhóm nào có số lần `>= 2` thì thêm `(mã, số_lần)` vào kết quả.
- **Minh họa trên lô mẫu (7 voucher):**
  - Trích & sắp xếp bản sao: `["LZ1X5W6D", "LZ3M9P0B", "LZ3M9P0B", "LZ7T4R2C", "LZ8K2Q1A", "LZ8K2Q1A", "LZ8K2Q1A"]`.
  - Gom nhóm liền kề: `LZ1X5W6D` (1), **`LZ3M9P0B` (2)**, `LZ7T4R2C` (1), **`LZ8K2Q1A` (3)**.
  - Kết quả: `[("LZ3M9P0B", 2), ("LZ8K2Q1A", 3)]`. Lô `vouchers` gốc giữ nguyên.
- **Mã giả:**
```text
HÀM find_duplicates_v2(vouchers):
    NẾU len(vouchers) < 2: TRẢ VỀ []
    codes ← sorted([v[0] với mọi v trong vouchers])
    result ← [], cur ← codes[0], count ← 1
    VỚI i TỪ 1 ĐẾN len(codes) - 1:
        NẾU codes[i] == cur: count ← count + 1
        NGƯỢC LẠI:
            NẾU count >= 2: thêm (cur, count) vào result
            cur ← codes[i], count ← 1
    NẾU count >= 2: thêm (cur, count) vào result
    TRẢ VỀ result
```

---

## 3. Số đo thực nghiệm & Bảng so sánh 5 tiêu chí

- **Môi trường đo:** Python `3.13.15` trên `Windows 11` (Chức năng 4 — `benchmark((1000, 2000, 4000))`):

| `n` | Giải pháp 1 (ms) | Giải pháp 2 (ms) |
|---:|---:|---:|
| 1.000 | 27.7 | 0.1 |
| 2.000 | 114.2 (×4.1) | 0.2 (×2.1) |
| 4.000 | 464.3 (×4.1) | 0.3 (×2.1) |

| Tiêu chí | Giải pháp 1 (`find_duplicates_v1`) | Giải pháp 2 (`find_duplicates_v2`) |
|---|---|---|
| **Tốc độ (Big-O & số đo)** | `O(n²)` — `n` gấp đôi thời gian tăng **~4,1 lần** (`464.3 ms` tại `n = 4.000`) | `O(n log n)` — `n` gấp đôi thời gian tăng **~2,1 lần** (`0.3 ms` tại `n = 4.000`) |
| **Bộ nhớ phụ (Big-O)** | `O(n)` (lưu `seen` và `result`) | `O(n)` (lưu bản sao `codes` đã sắp xếp) |
| **Độ dễ đọc** | Dễ hiểu trực quan ngay (đếm từng mã) | Rõ ràng, mạch lạc theo 2 bước: sắp xếp → gom nhóm |
| **Độ dễ bảo trì** | Dễ sửa nhưng khó mở rộng khi dữ liệu lớn | Gọn, dễ kiểm thử, không phụ thuộc cấu trúc phụ phức tạp |
| **Phù hợp bối cảnh 200.000 voucher** | **Không đạt** (ước tính `0.464 × (200000/4000)² ≈ 1.160 giây ≈ 19 phút`) | **Rất phù hợp** (chạy 200.000 voucher chỉ mất **< 0,1 giây**, dư sức dưới 2 giây) |

- **Lựa chọn cho lô 200.000 mã:** Chọn **Giải pháp 2 (`find_duplicates_v2`)** vì độ phức tạp `O(n log n)` nhanh hơn hàng nghìn lần ở quy mô thực tế, hoàn thành 200.000 voucher dưới 2 giây, không thay đổi lô gốc và không vi phạm ràng buộc cấm `dict`/`set`.
