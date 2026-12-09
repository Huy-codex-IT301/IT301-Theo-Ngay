# PHÂN TÍCH BÀI 9: HÀNG CHỜ PHÁT NHẠC CỦA ZING MP3

## 1. Phân tích Input / Output các phương thức của `PlayQueue`

| Phương thức | Input | Output (trường hợp thường) | Xử lý các bẫy |
|---|---|---|---|
| `add_song(code, title)` | `code: str`, `title: str` | `"Đã thêm: <MÃ> - <TÊN>"` (nối vào `tail`) | Bẫy 1 (chuẩn hóa `.strip()`, `code.upper()`); Bẫy 2 (trùng mã đã có → không thêm, trả `"Bài <MÃ> đã có trong hàng chờ."`) |
| `play_next()` | *(không)* | `"Đang phát: <MÃ> - <TÊN>"` (lấy ở `head`) | Bẫy 3 (hàng rỗng → `"Hàng chờ đang trống, không có bài để phát."`; phát bài cuối cùng xong thì cả `head` và `tail` đều thành `None`) |
| `remove_song(code)` | `code: str` | `"Đã bỏ: <MÃ> - <TÊN>"` | Chuẩn hóa `.strip().upper()`; Bẫy 4 (không có → `"Không tìm thấy bài <MÃ> trong hàng chờ."`); Bẫy 5 (xóa nút cuối phải cập nhật `tail = prev`) |
| `to_lines()` | *(không)* | `list[str]` đánh số từ 1 (`"1. <MÃ> - <TÊN>"`, ...) | Rỗng → `["Hàng chờ đang trống."]` |

---

## 2. Thiết kế `remove_song(code)` & Sơ đồ 3 trường hợp gỡ nút

Khi duyệt tìm nút cần xóa, ta luôn giữ **hai con trỏ**: `current` (nút đang xét, từ `self.head`) và `prev` (nút đứng ngay trước `current`, ban đầu là `None`).

1. **Xóa nút đầu (`prev is None`):**
   - Trước: `head -> [N1] -> [N2] -> ...`
   - Cập nhật: **`self.head = current.next`**. Nếu `current is self.tail` (chỉ có 1 nút) thì **`self.tail = None`**.
2. **Xóa nút giữa (`prev is not None` và `current is not self.tail`):**
   - Trước: `... -> [prev] -> [current] -> [next] -> ...`
   - Cập nhật: **`prev.next = current.next`** (`head` và `tail` giữ nguyên).
3. **Xóa nút cuối (`current is self.tail`, `prev is not None`):**
   - Trước: `... -> [prev] -> [current (tail)] -> None`
   - Cập nhật: **`prev.next = None`** và **`self.tail = prev`** (để lần `add_song` sau nối đúng vào sau `prev`, không bị đứt chuỗi).

---

## 3. Mã giả `add_song` và `remove_song`

```text
HÀM add_song(code, title):
    cleaned_code ← code.strip().upper()
    cleaned_title ← title.strip()
    Duyệt current từ self.head đến None:
        NẾU mã trong current.value == cleaned_code:
            TRẢ VỀ "Bài <cleaned_code> đã có trong hàng chờ."
    Tạo node ← Node("<cleaned_code> - <cleaned_title>")
    NẾU self.head là None: self.head ← node; self.tail ← node
    NGƯỢC LẠI: self.tail.next ← node; self.tail ← node
    self.size += 1
    TRẢ VỀ "Đã thêm: <cleaned_code> - <cleaned_title>"

HÀM remove_song(code):
    cleaned_code ← code.strip().upper()
    prev ← None; current ← self.head
    TRONG KHI current khác None:
        NẾU mã trong current.value == cleaned_code:
            NẾU prev là None: self.head ← current.next
            NGƯỢC LẠI: prev.next ← current.next
            NẾU current là self.tail: self.tail ← prev
            self.size -= 1
            TRẢ VỀ "Đã bỏ: <current.value>"
        prev ← current; current ← current.next
    TRẢ VỀ "Không tìm thấy bài <cleaned_code> trong hàng chờ."
```

---

## 4. Độ phức tạp Big-O (theo `n` là số bài trong hàng chờ)

| Thao tác | Thời gian (Big-O) | Bộ nhớ phụ |
|---|---|---|
| `add_song` | `O(n)` *(do duyệt kiểm tra trùng mã; phần nối vào `tail` là `O(1)`)* | `O(1)` |
| `play_next` | **`O(1)`** *(lấy trực tiếp ở `head`)* | `O(1)` |
| `remove_song` | **`O(n)`** *(duyệt tìm nút rồi gỡ liên kết `O(1)`)* | `O(1)` |
| `to_lines` | **`O(n)`** | `O(n)` |
