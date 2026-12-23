# Phân tích và thiết kế: lịch suất chiếu Galaxy

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| 1. Xem suất chiếu (Menu phụ) | Chọn `"1"` (Theo giờ chiếu) hoặc `"2"` (Theo ghế trống) (`str`) | In danh sách đã xếp trên bản chép (mỗi dòng `MÃ \| HH:MM \| Tên phim \| <k> ghế trống` hoặc `Hết vé` nếu 0 ghế), cuối danh sách in `(xếp xong sau <k> lượt)` | Nhập ngoài `1`, `2`: `Lựa chọn không hợp lệ, vui lòng nhập 1 hoặc 2.` |
| 2. Thêm suất chiếu | Mã suất (`str`), Tên phim (`str`), Giờ chiếu `HH:MM` (`str`), Số ghế trống (`str` nguyên `0–200`) | Chuẩn hóa mã viết hoa, thêm vào cuối danh sách và in `Đã thêm suất <MÃ>` | Mã trống hoặc trùng: `Lỗi: Mã suất trống hoặc đã có: <MÃ>`; Tên phim trống: `Lỗi: Tên phim không được để trống`; Giờ sai (`07:59`, `24:00`, `9:15`, `09:60`, `09-15`, chữ): `Lỗi: Giờ chiếu phải có dạng HH:MM từ 08:00 đến 23:59`; Ghế không phải số nguyên `0–200`: `Lỗi: Số ghế phải là số nguyên từ 0 đến 200` |
| 3. Đặt vé | Mã suất (`str`), Số vé (`str` nguyên `1–10`) | Trừ số ghế trống của suất tương ứng và in `Đặt vé thành công. Còn <k> ghế` | Mã không tồn tại: `Lỗi: Không có suất <MÃ>`; Số vé ngoài `1–10` hoặc không phải số nguyên: `Lỗi: Số vé phải từ 1 đến 10`; Số vé lớn hơn số ghế còn lại (kể cả khi hết vé): `Lỗi: Suất <MÃ> chỉ còn <k> ghế`. Lỗi không làm thay đổi số ghế |
| 4. Thoát | Lựa chọn `"4"` (`str`) | In `Tạm biệt!` và kết thúc chương trình | Lựa chọn ngoài `1–4`: `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 4.` |

## 2. Luồng chương trình (cả menu phụ)

```text
Bắt đầu
  shows <- make_shows()
  Lặp vô hạn:
    Hiển thị menu chính (1-4)
    Đọc choice = input().strip()
    Trong khối try:
      Nếu choice == "1":
        Hiển thị menu phụ:
          1. Theo giờ chiếu
          2. Theo ghế trống
        Đọc sub_choice = input().strip()
        Nếu sub_choice == "1":
          ordered, passes <- sort_shows(shows, "gio")
          In danh sách và "(xếp xong sau <passes> lượt)"
        Ngược lại nếu sub_choice == "2":
          ordered, passes <- sort_shows(shows, "ghe")
          In danh sách và "(xếp xong sau <passes> lượt)"
        Ngược lại:
          In "Lựa chọn không hợp lệ, vui lòng nhập 1 hoặc 2."
      Ngược lại nếu choice == "2":
        Đọc code, film, time_text, seats_text
        added_code <- add_show(shows, code, film, time_text, seats_text)
        In "Đã thêm suất <added_code>"
      Ngược lại nếu choice == "3":
        Đọc code, qty_text
        remaining <- book(shows, code, qty_text)
        In "Đặt vé thành công. Còn <remaining> ghế"
      Ngược lại nếu choice == "4":
        In "Tạm biệt!"
        Thoát vòng lặp
      Ngược lại:
        In "Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 4."
    Bắt ValueError as err:
      In "Lỗi: <err>"
Kết thúc
```

## 3. Hàm so sánh cho hai cách xếp

Ta định nghĩa hàm `_comes_before(show_a, show_b, mode)` trả về `True` nếu `show_a` phải đứng trước `show_b`:

- **Theo giờ chiếu (`mode == "gio"`):** giờ chiếu `HH:MM` tăng dần; nếu trùng giờ thì mã suất tăng dần:
  ```python
  (show_a[2], show_a[0]) < (show_b[2], show_b[0])
  ```
- **Theo ghế trống (`mode == "ghe"`):** số ghế trống giảm dần; nếu cùng số ghế thì mã suất tăng dần (ví dụ `S1` và `S5` cùng `42` ghế thì `S1` đứng trước `S5`):
  ```python
  (-show_a[3], show_a[0]) < (-show_b[3], show_b[0])
  ```

## 4. Bubble sort có cờ: giải thuật, lưu đồ, chạy tay

### Giải thuật từng bước
1. Tạo bản chép `result = [show[:] for show in shows]` để không sửa lịch gốc.
2. Nếu `len(result) == 0` trả về `([], 0)`; nếu `len(result) == 1` trả về `(result, 1)`.
3. Khởi tạo `passes = 0`.
4. Với `i` từ `0` đến `n - 2`:
   - Đặt cờ `swapped = False`, tăng `passes += 1`.
   - Với `j` từ `0` đến `n - 2 - i`:
     - Nếu `_comes_before(result[j + 1], result[j], mode)` là `True`: đổi chỗ `result[j]` và `result[j + 1]`, đặt `swapped = True`.
   - Nếu `swapped == False` thì thoát vòng lặp ngay (dừng sớm).
5. Trả về `(result, passes)`.

### Lưu đồ

```mermaid
flowchart TD
    A[Bắt đầu: result = bản chép shows, passes = 0] --> B{n <= 1?}
    B -- Có --> Z[Trả về result, 0 nếu rỗng else 1]
    B -- Không --> C[i = 0]
    C --> D{i < n - 1?}
    D -- Không --> K[Trả về result, passes]
    D -- Có --> E[swapped = False; passes += 1; j = 0]
    E --> F{j < n - 1 - i?}
    F -- Có --> G{result j+1 đứng trước result j?}
    G -- Có --> H[Hoán đổi j và j+1; swapped = True]
    H --> I[j = j + 1]
    G -- Không --> I
    I --> F
    F -- Không --> J{swapped == False?}
    J -- Có --> K
    J -- Không --> L[i = i + 1]
    L --> D
```

### Chạy tay xếp theo giờ (`mode = "gio"`) trên 5 suất mẫu

Dữ liệu ban đầu:
`[S1(19:30), S2(09:15), S3(14:00), S4(10:45), S5(21:50)]`

- **Lượt 1 (`i = 0`, duyệt `j = 0..3`):**
  - So `(S1 19:30, S2 09:15)` → đổi → `[S2, S1, S3, S4, S5]`
  - So `(S1 19:30, S3 14:00)` → đổi → `[S2, S3, S1, S4, S5]`
  - So `(S1 19:30, S4 10:45)` → đổi → `[S2, S3, S4, S1, S5]`
  - So `(S1 19:30, S5 21:50)` → giữ nguyên
  - Kết quả sau lượt 1: `[S2(09:15), S3(14:00), S4(10:45), S1(19:30), S5(21:50)]`, `swapped = True`.

- **Lượt 2 (`i = 1`, duyệt `j = 0..2`):**
  - So `(S2 09:15, S3 14:00)` → giữ nguyên
  - So `(S3 14:00, S4 10:45)` → đổi → `[S2, S4, S3, S1, S5]`
  - So `(S3 14:00, S1 19:30)` → giữ nguyên
  - Kết quả sau lượt 2: `[S2(09:15), S4(10:45), S3(14:00), S1(19:30), S5(21:50)]`, `swapped = True`.

- **Lượt 3 (`i = 2`, duyệt `j = 0..1`):**
  - So `(S2 09:15, S4 10:45)` → giữ nguyên
  - So `(S4 10:45, S3 14:00)` → giữ nguyên
  - Kết quả sau lượt 3: `[S2(09:15), S4(10:45), S3(14:00), S1(19:30), S5(21:50)]`, `swapped = False` → **Dừng sớm** sau `3` lượt.

**Vì sao lượt cuối không đổi chỗ cặp nào mà vẫn phải chạy?**
Sau lượt 2, danh sách thực tế đã đúng thứ tự nhưng thuật toán vẫn thấy `swapped == True` ở lượt 2 nên chưa có bằng chứng chắc chắn rằng không còn cặp nghịch thế nào phía trước. Lượt 3 đóng vai trò **lượt kiểm chứng**: khi quét qua mọi cặp kề nhau mà không có lần đổi chỗ nào (`swapped == False`), thuật toán mới khẳng định được danh sách đã được sắp xếp hoàn chỉnh và dừng sớm.
