# Phân tích và thiết kế: lịch sử xem Galaxy Play

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| 1. Xem lịch sử | Chọn `1`, sau đó chọn thứ tự `1` (mới nhất trước) hoặc `2` (cũ nhất trước) (`str`) | Chuỗi `to_text_backward()` (nếu `1`) hoặc `to_text()` (nếu `2`) và dòng `<size> mục` | Nhập thứ tự khác `1`/`2`: `Lựa chọn không hợp lệ.` Danh sách rỗng in `None` và `0 mục` |
| 2. Xem một phim | Chọn `2`, nhập tên phim (`str`) | `Đã ghi <tên> vào lịch sử.` Nếu vượt 6 mục, in thêm `Đã bỏ mục cũ nhất: <tên>.` | Tên rỗng, toàn khoảng trắng hoặc > 40 ký tự: `Lỗi: Tên phim phải có từ 1 đến 40 ký tự` |
| 3. Xóa mục vừa xem | Chọn `3` (`str`) | `Đã xóa <tên> khỏi lịch sử.` | Lịch sử trống: `Lỗi: Lịch sử xem đang trống` (`remove_last` báo `IndexError("danh sách rỗng, không có phần tử để xóa")`) |
| 4. Nhập mục cũ từ thiết bị khác | Chọn `4`, nhập tên phim cũ (`str`) | `Đã nhập <tên> vào đầu lịch sử.` | Tên rỗng hoặc > 40 ký tự (kiểm tra trước): `Lỗi: Tên phim phải có từ 1 đến 40 ký tự`. Đã đủ 6 mục: `Lỗi: Lịch sử đã đủ 6 mục, không nhập thêm mục cũ` |
| 5. Thoát | Chọn `5` (`str`) | `Hẹn gặp lại trên Galaxy Play!` rồi thoát | — |
| Chọn menu chính sai | Chuỗi khác `1`..`5` (`str`) | — | `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.` |

## 2. Luồng chương trình

```text
1. Khởi tạo history = make_history() gồm 4 phim mẫu (head là cũ nhất, tail là mới nhất).
2. Lặp vô hạn:
   a. In menu chính (1..5), đọc choice = input().strip().
   b. Nếu choice == "1":
      - In menu phụ "1. Mới nhất trước  2. Cũ nhất trước", đọc order.
      - Nếu order == "1": in history.to_text_backward() và "<size> mục".
      - Nếu order == "2": in history.to_text() và "<size> mục".
      - Ngược lại: in "Lựa chọn không hợp lệ.".
   c. Nếu choice == "2":
      - Đọc tên phim text, gọi watch(history, text):
        + Kiểm tra tên hợp lệ (strip, 1..40 ký tự).
        + history.add_last(title) ở tail trong O(1).
        + Nếu history.size > 6: dropped = history.remove_first() ở head trong O(1).
      - In "Đã ghi <title> vào lịch sử.", nếu dropped != None in "Đã bỏ mục cũ nhất: <dropped>.".
   d. Nếu choice == "3":
      - Gọi undo_last(history): nếu size == 0 báo ValueError("Lịch sử xem đang trống"), ngược lại gọi history.remove_last() trong O(1).
      - In "Đã xóa <title> khỏi lịch sử.".
   e. Nếu choice == "4":
      - Đọc tên phim cũ text, gọi import_old(history, text):
        + Kiểm tra tên trước; nếu size >= 6 báo ValueError("Lịch sử đã đủ 6 mục, không nhập thêm mục cũ").
        + history.add_first(title) ở head trong O(1).
      - In "Đã nhập <title> vào đầu lịch sử.".
   f. Nếu choice == "5":
      - In "Hẹn gặp lại trên Galaxy Play!" và thoát vòng lặp.
   g. Khác: in "Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.".
   * Mọi ValueError từ các hàm nghiệp vụ đều được bắt và in "Lỗi: <thông báo>".
```

## 3. Sơ đồ prev, next

### A. Khi có 3 node: `A <-> B <-> C`

**Trạng thái ban đầu (3 node, `size = 3`):**

```text
        head                                     tail
         ↓                                        ↓
None <- [A] <======> [B] <======> [C] -> None
        prev/next    prev/next    prev/next
```

**Sau `remove_first()` (xóa `A`, trả về `"A"`, `size = 2`):**
- `head` dời sang `B`, đặt `head.prev = None` để cắt liên kết về `A`.

```text
        head                     tail
         ↓                        ↓
None <- [B] <======> [C] -> None
```

**Sau `remove_last()` từ trạng thái 3 node (xóa `C`, trả về `"C"`, `size = 2`):**
- `tail` lùi sang `B`, đặt `tail.next = None` để cắt liên kết tới `C`.

```text
        head                     tail
         ↓                        ↓
None <- [A] <======> [B] -> None
```

### B. Khi có 1 node duy nhất: `B`

**Trạng thái ban đầu (1 node, `size = 1`):**

```text
      head, tail
          ↓
None <-  [B]  -> None
```

**Sau `remove_first()` hoặc `remove_last()` (xóa `B`, trả về `"B"`, `size = 0`):**
- Cả hai đầu đều không còn node nào nên phải cập nhật đồng thời `head = None` và `tail = None`.

```text
head = None, tail = None   (size = 0)
```

## 4. Danh sách đơn và danh sách đôi

| Thao tác | Danh sách đơn (Big-O) | Danh sách đôi (Big-O) | Ghi chú |
|---|---|---|---|
| `add_first` (thêm đầu) | $O(1)$ | $O(1)$ | Đều chỉ nối node mới trước `head`; danh sách đôi cập nhật thêm `prev` |
| `add_last` (thêm cuối, có `tail`) | $O(1)$ | $O(1)$ | Đều nối sau `tail`; danh sách đôi gán thêm `node.prev = tail` |
| `remove_first` (xóa đầu) | $O(1)$ | $O(1)$ | Dời `head = head.next`; danh sách đôi đặt thêm `head.prev = None` |
| `remove_last` (xóa cuối) | $O(n)$ | $O(1)$ | Danh sách đơn không có `prev` nên phải duyệt từ `head` để tìm node trước `tail`; danh sách đôi lùi thẳng `tail = tail.prev` |
| In mới nhất trước (`tail` → `head`) | $O(n)$ thời gian + $O(n)$ bộ nhớ phụ (phải lưu/đảo ngược) | $O(n)$ thời gian, duyệt trực tiếp theo `prev` | Danh sách đôi không cần đảo danh sách, thuận tiện cho màn hình TV |

**Bộ nhớ thêm mỗi node:**
- So với `Node(value, next)` của danh sách đơn, mỗi `DNode(value, prev, next)` của danh sách đôi lưu thêm **1 tham chiếu `prev`** (trên CPython 64-bit, 1 con trỏ tham chiếu tốn **8 byte** trong cấu trúc thuộc tính của đối tượng).
- Đổi lại, Galaxy Play đạt **$O(1)$** cho cả 4 thao tác ở hai đầu (đặc biệt là xóa mục vừa xem `remove_last`) và duyệt hai chiều trực tiếp không cần đảo danh sách.
