# PHÂN TÍCH BÀI 5: LỖI THỐNG KÊ THỜI LƯỢNG DANH SÁCH PHÁT ZING MP3

## 1. Lỗi trong `total_seconds(playlist)`
- **Quy đổi `8:48`:** $8 \times 60 + 48 = 528$ giây. So với tổng đúng $215 + 95 + 248 + 185 = 743$ giây, bị thiếu đúng **$743 - 528 = 215$ giây** — chính là bài đầu tiên **`ZM001 - 215`**.
- **Nguyên nhân:** Dòng khởi tạo viết `current = playlist.head.next` nên bỏ qua nút đầu `playlist.head`, đồng thời gây `AttributeError` khi danh sách rỗng (`playlist.head` là `None`).
- **Cách sửa & xử lý danh sách rỗng:** Sửa thành `current = playlist.head`. Khi danh sách rỗng (`head is None`), vòng `while current is not None:` không chạy và trả về `0` giây (`"0:00"`).

---

## 2. Lỗi trong `longest_song(playlist)`
- **Kiểu dữ liệu được so sánh ở bản cũ:** So sánh hai **chuỗi (`str`)** vì `split(" - ")[1]` trả về `str` (vd `"95"` và `"248"`).
- **Vì sao `"95" > "248"` ra `True`?** Trong Python, so sánh hai chuỗi theo **thứ tự từ điển (ký tự từng vị trí từ trái sang phải)** theo mã Unicode: ở ký tự đầu tiên, `'9' > '2'` là `True` nên `"95" > "248"` đúng dù `95 < 248`.
- **Với `["ZM001 - 95", "ZM002 - 1000"]`:** Bản cũ chọn **`"ZM001 - 95"`** (vì `'9' > '1'`).
- **Sửa phép so sánh bằng `int`:** Ép kiểu `int(current.value.split(" - ")[1]) > int(best.value.split(" - ")[1])` (dùng dấu `>` chặt chứ không dùng `>=`, nên khi hai bài có cùng số giây thì **giữ bài đứng trước** vì không cập nhật `best`).
- **Kiểm tra danh sách rỗng:** Thêm `if playlist.head is None: return None` ngay đầu hàm để không crash khi `head` là `None`.

---

## 3. Lỗi trong `format_duration(seconds)`
- Với `185`, `minutes = 3`, `rest = 5`. Bản cũ nối `str(3) + ":" + str(5)` ra `"3:5"` vì `str(5)` không tự thêm số `0` đằng trước.
- **Cách sửa:** Dùng f-string định dạng 2 chữ số có số `0` đệm: `return f"{minutes}:{rest:02d}"` (hoặc `str(rest).zfill(2)`), giúp `185` thành `"3:05"`, `60` thành `"1:00"`, `0` thành `"0:00"`.

---

## 4. Tính bất biến & Độ phức tạp Big-O
- Cả ba hàm (`total_seconds`, `longest_song`, `format_duration`) **không làm thay đổi danh sách phát** (chỉ đọc bằng biến tạm `current`, giữ nguyên `head`, `tail`, `size`).
- **Độ phức tạp theo `n` (số bài hát):**
  - `total_seconds`: Thời gian **`O(n)`**, bộ nhớ phụ `O(1)`.
  - `longest_song`: Thời gian **`O(n)`**, bộ nhớ phụ `O(1)`.
