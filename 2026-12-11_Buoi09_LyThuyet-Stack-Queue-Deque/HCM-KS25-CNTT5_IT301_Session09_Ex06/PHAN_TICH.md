# Phân tích lỗi: hàng chờ đóng gói cài bằng chuỗi nút

## 1. Chuỗi nút sau ba lần `enqueue` (mã hiện tại)

Sau 3 lệnh `enqueue("TK101")`, `enqueue("TK102")`, `enqueue("TK103")` trên mã cũ (vì nhánh `else` thiếu `self.tail = node`, `tail` đứng yên ở `TK101`):
- Lần 1 (`TK101`): `head = tail = [TK101] -> None`.
- Lần 2 (`TK102`): `tail.next = [TK102]` nhưng `tail` vẫn ở `TK101` → `head = tail = [TK101] -> [TK102] -> None`.
- Lần 3 (`TK103`): `tail.next = [TK103]` **ghi đè lên `TK101.next`**, làm đứt liên kết tới `TK102`:

```text
head, tail
   ↓
[TK101] -> [TK103] -> None

(Nút [TK102] bị mất liên kết, trôi ngoài chuỗi và bị mất đơn!)
```

## 2. Sửa `enqueue`; vì sao `peek` lộ lỗi; sửa `peek`

- **Sửa `enqueue`:** Thêm `self.tail = node` trong nhánh `else` để `tail` luôn trỏ tới nút mới nhất ở cuối hàng:
  ```python
  else:
      self.tail.next = node
      self.tail = node
  ```
- **Vì sao `peek()` lộ lỗi sau khi sửa `enqueue`:** Trước khi sửa `enqueue`, `tail` bị kẹt ở `TK101` (trùng `head`) nên `return self.tail.value` vô tình trả đúng `"TK101"`. Sau khi sửa `enqueue`, `tail` đã di chuyển đúng ra cuối hàng (`TK103`), nên `peek()` lại trả về `"TK103"` (đơn mới nhất) thay vì `"TK101"` (đơn đứng đầu hàng chờ đóng gói).
- **Sửa `peek`:** Đổi `return self.tail.value` thành `return self.head.value`.

## 3. Hàng rỗng rồi thêm 2 đơn

Giả sử đã sửa `enqueue` và `peek` nhưng **chưa sửa `dequeue`**:

| Bước | `head` | `tail` | Chuỗi nút |
|---|---|---|---|
| Sau 3 lần `enqueue` | `TK101` | `TK103` | `TK101 -> TK102 -> TK103 -> None` |
| Sau `dequeue()` × 2 (`TK101`, `TK102`) | `TK103` | `TK103` | `TK103 -> None` |
| Sau `dequeue()` thứ 3 (`TK103`) | **`None`** | **`TK103`** *(vẫn trỏ nút cũ!)* | `head = None` nhưng `tail` vẫn trỏ `[TK103]` |
| Gọi `enqueue("TK104")` | **`None`** | `TK104` | Vì `self.tail is not None`, `TK104` bị nối sau `[TK103]` đã bị lấy (`TK103 -> TK104`), trong khi `head` vẫn là `None` → lần `dequeue()` sau báo lỗi `IndexError("hàng đợi rỗng")`! |

## 4. Sửa `dequeue`; vì sao `enqueue` dựa vào `tail is None`

- **Sửa `dequeue`:** Khi dời `self.head = self.head.next`, nếu `self.head is None` (vừa lấy mất nút cuối cùng) thì phải đặt `self.tail = None`:
  ```python
  self.head = self.head.next
  if self.head is None:
      self.tail = None
  ```
- **Vì sao `enqueue` dựa vào `tail is None`:** Trong hàng đợi liên kết có bất biến: hàng rỗng $\iff$ `head is None` và `tail is None`. `enqueue` kiểm tra `if self.tail is None:` để nhận biết hàng đang rỗng và gắn nút mới vào cả `head` lẫn `tail`. Nếu `dequeue` quên đặt `tail = None` khi hàng cạn, bất biến bị phá vỡ làm `enqueue` đi nhầm vào nhánh `else`.

## 5. Big-O; nếu không có `tail`

| Thao tác | Độ phức tạp thời gian | Giải thích |
|---|---|---|
| `enqueue(order)` | **$O(1)$** | Nối trực tiếp sau `self.tail` và dời `self.tail` |
| `dequeue()` | **$O(1)$** | Lấy ở `self.head` và dời `self.head = self.head.next` |
| `peek()` | **$O(1)$** | Đọc trực tiếp `self.head.value` |
| `size()` | **$O(1)$** | Trả về biến đếm `self._size` |

- **Nếu bỏ con trỏ `tail`:** mỗi lần `enqueue` phải duyệt từ `head` đến nút cuối cùng (`while curr.next is not None`) nên chi phí tăng từ **$O(1)$ lên $O(n)$** (nhập $n$ đơn liên tiếp sẽ thành $O(n^2)$).

## 6. Bộ dữ liệu thử

| Dữ liệu | Kết quả mong đợi | Sau khi sửa |
|---|---|---|
| Hàng 1 đơn: `enqueue("TK1")`, `peek()`, `dequeue()` | `peek() == "TK1"`, `dequeue() == "TK1"`, `head is None`, `tail is None`, `size() == 0` | Đạt |
| Hàng rỗng rồi thêm lại: `enqueue("A")`, `dequeue()`, `enqueue("X")`, `enqueue("Y")` | Sau `dequeue()`: `tail is None`; sau đó lấy ra `"X"`, `"Y"` đúng thứ tự | Đạt |
| `peek()` và `dequeue()` khi hàng rỗng | Cả hai báo `IndexError("hàng đợi rỗng")` | Đạt |
| Xen kẽ: `enqueue("A")`, `enqueue("B")`, `dequeue()`, `enqueue("C")`, `dequeue()`, `dequeue()` | Lấy ra lần lượt `"A"`, `"B"`, `"C"`, cuối cùng `size() == 0`, `head = tail = None` | Đạt |

## 7. Vì sao bộ test kiểm tra `assert q.tail is None` ngay sau khi làm rỗng

- Ngay cả khi các giá trị `dequeue()` trả về lúc trước đều đúng (`TK101`, `TK102`, `TK103`), nếu `tail` không được đưa về `None` thì lỗi **ẩn bên trong trạng thái con trỏ** và chỉ phát tác ở thao tác `enqueue` tiếp theo.
- Khẳng định `assert q.tail is None` kiểm tra trực tiếp **bất biến của cấu trúc dữ liệu** ngay tại thời điểm hàng vừa rỗng, giúp phát hiện lỗi tận gốc sớm nhất.
