# Phân tích và thiết kế: Xem tiếp FPT Play

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| 1. Xem danh sách | Chọn `1` (`str`) | Chuỗi `to_text()` (dạng `A -> B -> None`) và dòng `Có <n> chương trình` | Danh sách rỗng in `None` và `Có 0 chương trình` |
| 2. Mở một chương trình | Chọn `2`, nhập tên chương trình (`str`) | `Đang xem: <tên>.` Nếu vượt 5 chương trình, in thêm `Đã bỏ chương trình cũ nhất: <tên>.` | Tên rỗng, toàn khoảng trắng hoặc dài > 40 ký tự: `Lỗi: Tên chương trình phải có từ 1 đến 40 ký tự`. Mở lại chương trình ở `head`/`tail`: không trùng, `tail` được cập nhật đúng |
| 3. Xem tiếp | Chọn `3` (`str`) | `Tiếp tục xem: <tên ở head>` | Danh sách rỗng: `Danh sách xem tiếp đang trống.` |
| 4. Đánh dấu đã xem xong | Chọn `4`, nhập tên chương trình (`str`) | `Đã xem xong <tên>.` | Tên rỗng hoặc > 40 ký tự: `Lỗi: Tên chương trình phải có từ 1 đến 40 ký tự`. Tên không có trong danh sách: `Lỗi: Không có <tên> trong danh sách xem tiếp` |
| 5. Thoát | Chọn `5` (`str`) | `Hẹn gặp lại trên FPT Play!` rồi kết thúc vòng lặp | — |
| Chọn menu sai | Chuỗi khác `1`..`5` (`str`) | — | `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.` (không dừng chương trình) |

## 2. Luồng chương trình

```text
1. Khởi tạo shows = make_list() gồm 4 chương trình mẫu.
2. Lặp vô hạn:
   a. In menu chính (1..5).
   b. Đọc lựa chọn choice = input().strip().
   c. Nếu choice == "1":
      - In shows.to_text() và "Có <shows.count()> chương trình".
   d. Nếu choice == "2":
      - Đọc tên chương trình text.
      - Gọi watch(shows, text):
        + check_title(text): strip và kiểm tra 1 <= len <= 40.
        + shows.remove(title) để xóa bản cũ nếu đã tồn tại.
        + shows.add_first(title) để đưa lên đầu (head).
        + Nếu shows.count() > 5: lấy tên ở shows.tail.value, gọi shows.remove(dropped) và trả về dropped.
      - In "Đang xem: <head>.", nếu dropped != None thì in "Đã bỏ chương trình cũ nhất: <dropped>.".
      - Bắt ValueError và in "Lỗi: <thông báo>".
   e. Nếu choice == "3":
      - Lấy title = next_show(shows); nếu None thì báo trống, ngược lại in "Tiếp tục xem: <title>".
   f. Nếu choice == "4":
      - Đọc tên chương trình text.
      - Gọi finish(shows, text): kiểm tra tên, gọi shows.remove(title); nếu False báo ValueError.
      - In "Đã xem xong <title>." (bắt ValueError in "Lỗi: <thông báo>").
   g. Nếu choice == "5":
      - In "Hẹn gặp lại trên FPT Play!" và thoát vòng lặp.
   h. Khác:
      - In "Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.".
```

## 3. Sơ đồ head, tail

### Trường hợp A: Mở lại chương trình đang ở cuối (`Phim tối thứ Bảy`)

**Trước khi mở lại `Phim tối thứ Bảy`:**

```text
head                                                                  tail
 ↓                                                                     ↓
[Cà phê sáng] -> [V-League vòng 5] -> [Thời sự 19h] -> [Phim tối thứ Bảy] -> None
```

**Bước 1 — Xóa node ở `tail` (`Phim tối thứ Bảy`), lùi `tail` về node trước (`Thời sự 19h`):**

```text
head                                              tail
 ↓                                                 ↓
[Cà phê sáng] -> [V-League vòng 5] -> [Thời sự 19h] -> None
```

**Bước 2 — `add_first("Phim tối thứ Bảy")` đưa lên đầu:**

```text
head                                                                 tail
 ↓                                                                    ↓
[Phim tối thứ Bảy] -> [Cà phê sáng] -> [V-League vòng 5] -> [Thời sự 19h] -> None
```

### Trường hợp B: Mở chương trình thứ 6 (`Hoạt hình cho bé`) khi danh sách đã có 5 chương trình

**Trước khi mở `Hoạt hình cho bé` (5 chương trình):**

```text
head                                                                                      tail
 ↓                                                                                         ↓
[Đố vui cuối tuần] -> [Thời sự 19h] -> [Cà phê sáng] -> [V-League vòng 5] -> [Phim tối thứ Bảy] -> None
```

**Bước 1 — `add_first("Hoạt hình cho bé")` (tạm thời 6 node):**

```text
head                                                                                                             tail
 ↓                                                                                                                ↓
[Hoạt hình cho bé] -> [Đố vui cuối tuần] -> [Thời sự 19h] -> [Cà phê sáng] -> [V-League vòng 5] -> [Phim tối thứ Bảy] -> None
```

**Bước 2 — Vì `count() == 6 > 5`, bỏ node ở `tail` (`Phim tối thứ Bảy`) và lùi `tail` về `V-League vòng 5`:**

```text
head                                                                                      tail
 ↓                                                                                         ↓
[Hoạt hình cho bé] -> [Đố vui cuối tuần] -> [Thời sự 19h] -> [Cà phê sáng] -> [V-League vòng 5] -> None
```

## 4. Trường hợp biên

| Phương thức | Trường hợp | Trước | Sau / kết quả |
|---|---|---|---|
| `add_first("A")` | Danh sách rỗng | `head = None`, `tail = None` | `head = tail = Node("A")`, `head.next = None` |
| `add_first("A")` | Có 1 node `B` | `head = tail = [B]` | `head = [A] -> [B] = tail` |
| `remove("A")` | Danh sách rỗng | `head = None`, `tail = None` | Không đổi, trả `False` |
| `remove("A")` | 1 node duy nhất `A` | `head = tail = [A]` | `head = None`, `tail = None`, trả `True` |
| `remove("A")` | Trúng `head` (nhiều node) | `head = [A] -> [B] -> [C] = tail` | `head = [B] -> [C] = tail`, trả `True` |
| `remove("C")` | Trúng `tail` (nhiều node) | `head = [A] -> [B] -> [C] = tail` | `head = [A] -> [B] = tail`, `tail.next = None`, trả `True` |
| `remove("B")` | Trúng node giữa | `head = [A] -> [B] -> [C] = tail` | `head = [A] -> [C] = tail`, trả `True` |
| `remove("X")` | Không có trong danh sách | `head = [A] -> [B] = tail` | Giữ nguyên danh sách, trả `False` |

## 5. Big-O

Gọi $n$ là số chương trình hiện có trong `ContinueList`:
- `check_title`: $O(1)$ (độ dài tối đa 40 ký tự).
- `shows.remove(title)`: duyệt tối đa $n$ node từ `head` → $O(n)$.
- `shows.add_first(title)`: nối con trỏ ở đầu → $O(1)$.
- `shows.count()`: duyệt toàn bộ $n$ node → $O(n)$.
- Nếu vượt `MAX_SHOWS`, `shows.remove(dropped)` duyệt tới `tail` để tìm node liền trước → $O(n)$.

Tổng độ phức tạp thời gian của `watch(shows, text)` theo $n$ là **$O(n)$** (và vì bài toán giới hạn `MAX_SHOWS = 5`, thời gian thực tế luôn rất nhỏ, coi như hằng số nhỏ trong ứng dụng FPT Play). Độ phức tạp không gian phụ là **$O(1)$**.
