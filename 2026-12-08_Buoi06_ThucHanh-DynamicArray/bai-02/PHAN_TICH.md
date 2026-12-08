# PHÂN TÍCH BÀI 2: HỆ THỐNG SƠ ĐỒ GHẾ PHÒNG CHIẾU CỦA CGV

## 1. Phân tích Input / Output & Các bẫy dữ liệu

| Chức năng | Input | Output (trường hợp thường) | Xử lý các bẫy |
|---|---|---|---|
| **1. Xem sơ đồ ghế** (`render`, `free_count`) | `hall` | Vẽ sơ đồ từng hàng `A..E`, dòng màn hình và `Còn trống <a>/<n> ghế` | Bẫy 1: đặt ghế hàng A không làm đổi hàng khác vì mỗi hàng là một `list` riêng |
| **2. Đặt ghế** (`book`, `parse_seat`) | `hall`, chuỗi tên ghế (vd `"a5"`) | `Đã đặt ghế A5.` | Bẫy 2: sai dạng (`5B`, `CC5`, `""`) → `Lỗi: Ghế không hợp lệ`; ngoài phòng (`F1`, `A11`, `A0`) → `Lỗi: Ghế ngoài phòng chiếu`; Bẫy 3: đã đặt → `Lỗi: Ghế <GHẾ> đã có người đặt` |
| **3. Hủy ghế** (`cancel`) | `hall`, chuỗi tên ghế | `Đã hủy ghế C6.` | Ghế đang trống → `Lỗi: Ghế <GHẾ> chưa được đặt` |
| **4. Tìm ghế liền nhau** (`find_block`) | `hall`, `k` (`1–10`) | `Gợi ý: <đầu> đến <cuối>` hoặc `Không còn đủ ghế liền nhau` | Bẫy 4: `k = 10` (nguyên hàng `B1` đến `B10`), khối ở cuối hàng (`A7` đến `A10`), `k > 10` hoặc không đủ → `Lỗi: Số người phải là số nguyên từ 1 đến 10` / `Không còn đủ ghế liền nhau` |
| **5. Thoát** | Chọn `5` | `Chúc quý khách xem phim vui vẻ!` | Menu chính sai → `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.` |

### Luồng chương trình (`main.py`)
```text
1. Khởi tạo phòng mẫu: hall ← make_sample_hall() (5x10, đã đặt 6 ghế)
2. LẶP VÔ HẠN:
   a. In menu chính (show_menu) và đọc choice
   b. "1" → in render(hall) và free_count(hall)
      "2" → đọc ghế, gọi book(hall, seat) trong try/except ValueError
      "3" → đọc ghế, gọi cancel(hall, seat) trong try/except ValueError
      "4" → đọc k (1-10), gọi find_block(hall, k)
      "5" → in lời chào và thoát
      Khác → in thông báo lựa chọn không hợp lệ
```

---

## 2. Sơ đồ tham chiếu `[["."] * 3] * 2` vs. `make_hall(2, 3)`

### Cách sai: `hall_bad = [["."] * 3] * 2`
```text
hall_bad ──► [ ô 0 | ô 1 ]
                │     │
                ▼     ▼
          [".", ".", "."]  (CÙNG MỘT ĐỐI TƯỢNG LIST!)
```
- Kiểm chứng: `hall_bad[0] is hall_bad[1]` trả về **`True`** → đặt ghế `hall_bad[0][1] = "X"` làm cả hàng `B` cũng thành `"X"`.

### Cách đúng: `[["." for _ in range(cols)] for _ in range(rows)]`
```text
hall ──► [ ô 0 ] ──► [".", ".", "."] (list hàng A)
         [ ô 1 ] ──► [".", ".", "."] (list hàng B riêng biệt)
```
- Kiểm chứng: `hall[0] is hall[1]` trả về **`False`** (`hall[0] is not hall[1]` là `True`).

---

## 3. Công thức đổi `"C5"` sang chỉ số & Độ phức tạp Big-O

- **Công thức đổi tên ghế `<Chữ><Số>` sang `(row_idx, col_idx)` (tính từ 0):**
  - `row_idx = ord(chữ_hoa) - 65` *(vì `ord('A') == 65`)*
  - `col_idx = int(phần_số) - 1`
  - Ví dụ `"C5"`: `row_idx = ord('C') - 65 = 67 - 65 = 2`, `col_idx = 5 - 1 = 4` → **`(2, 4)`**.

- **Độ phức tạp Big-O (theo `R` hàng và `C` ghế mỗi hàng):**

| Thao tác | Thời gian (Big-O) | Bộ nhớ phụ (Big-O) |
|---|---|---|
| Đặt ghế (`book`) / Hủy ghế (`cancel`) | **`O(1)`** (tính chỉ số trực tiếp `hall[r][c]`) | `O(1)` |
| Đếm ghế trống (`free_count`) | **`O(R × C)`** (duyệt hết mọi ghế) | `O(1)` |
| Tìm khối `k` ghế liền nhau (`find_block`) | Tốt nhất `O(k)`, xấu nhất **`O(R × C)`** (mỗi hàng duyệt đúng 1 lượt dùng biến đếm `streak`) | `O(1)` |
