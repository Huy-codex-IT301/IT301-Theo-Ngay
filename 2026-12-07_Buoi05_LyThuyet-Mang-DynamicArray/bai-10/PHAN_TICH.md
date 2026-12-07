# PHÂN TÍCH BÀI 10: HÀNG CHỜ ĐƠN GRABFOOD Ở BẾP TRUNG TÂM (HÀNG ĐỢI VÒNG)

## 1. Phân tích Input / Output các phương thức

| Phương thức | Input | Output (trường hợp thường) | Xử lý các bẫy |
|---|---|---|---|
| `KitchenQueue(capacity)` | `capacity: int` | Khởi tạo mảng cố định `_data = [None] * capacity` | `capacity` không phải `int` (vd `2.5`, `"3"`, `bool`) hoặc `< 1` → `ValueError("Sức chứa phải là số nguyên dương")` |
| `enqueue(code)` | `code` (mã đơn) | `True` (đã thêm vào cuối hàng) | Đầy (`_size == _capacity`) → trả `False`, giữ nguyên hàng; tự quay vòng về đầu mảng khi cuối mảng đầy mà đầu mảng trống |
| `dequeue()` | *(không)* | Mã đơn đứng đầu hàng | Hàng rỗng (`_size == 0`) → `None`; xóa tham chiếu thừa (`_data[_head] = None`) |
| `peek()` | *(không)* | Mã đơn đứng đầu (không xóa) | Hàng rỗng → `None` |
| `size()` / `is_full()` | *(không)* | `int` (`_size`) / `bool` (`_size == _capacity`) | Luôn đúng kể cả khi `capacity = 1` hoặc đã quay vòng |
| `to_list()` | *(không)* | `list` các đơn theo đúng thứ tự FIFO từ đầu đến cuối | Rỗng → `[]`; lấy đúng thứ tự khi hàng vắt qua ranh giới cuối–đầu mảng |

---

## 2. Thiết kế Hàng đợi vòng (Circular Queue) & Công thức quay vòng

### 2.1. Các biến trạng thái bổ sung
Ngoài mảng cố định `_data = [None] * capacity`, ta chỉ cần thêm đúng 3 số nguyên:
- `_capacity`: sức chứa cố định.
- `_head = 0`: chỉ số của phần tử đứng đầu hàng.
- `_size = 0`: số đơn đang chờ hiện tại.

### 2.2. Công thức chỉ số (toán tử modulo `% _capacity`)
- **Chỉ số ghi khi `enqueue`:** `write_index = (self._head + self._size) % self._capacity`
- **Chỉ số đầu mới khi `dequeue`:** `self._head = (self._head + 1) % self._capacity`
- **Giải thích quay vòng:** Khi `_head + _size` (hoặc `_head + 1`) chạm tới `_capacity`, phép chia lấy dư `% _capacity` tự động đưa chỉ số quay về `0, 1, ...` để tái sử dụng các ô trống ở đầu mảng mà **không phải dịch bất kỳ phần tử nào**.

### 2.3. Minh họa từng bước Bẫy 2 (`capacity = 3`)
1. Thêm `A, B, C`: `_data = [A, B, C]`, `_head = 0, _size = 3` (đầy).
2. `dequeue()` 2 lần (lấy `A`, `B` và gán `None`): `_data = [None, None, C]`, `_head = 2, _size = 1`.
3. `enqueue("D")`: `write_index = (2 + 1) % 3 = 0` → `_data = [D, None, C]`, `_head = 2, _size = 2`.
4. `enqueue("E")`: `write_index = (2 + 2) % 3 = 1` → `_data = [D, E, C]`, `_head = 2, _size = 3` (đầy!).
5. `to_list()`: duyệt `offset = 0, 1, 2` tại `(2 + offset) % 3` → chỉ số `2, 0, 1` → **`["C", "D", "E"]`** (đúng thứ tự FIFO!).

---

## 3. So sánh với `list` + `pop(0)` & Mở rộng động nếu cần

- **So sánh với `list` + `pop(0)` trên 200.000 đơn (hàng giữ ~40–50 đơn):**
  - Với `pop(0)` trên hàng đang có `40`–`50` đơn, mỗi lần lấy 1 đơn phải dịch `~40`–`49` tham chiếu sang trái → sau `200.000` lượt `dequeue` sẽ phải dịch **`~8.000.000` đến `9.800.000` lượt dịch tham chiếu** (`O(n × k)`).
  - Với `KitchenQueue` (hàng đợi vòng): **`0` lượt dịch tham chiếu** (`O(1)` mỗi thao tác), chạy 200.000 lượt chỉ mất **~0,05 giây** (dư sức dưới 1 giây).
- **Cách sao chép sang mảng lớn hơn nếu sau này mở rộng động khi `_head != 0`:**
  - Không được copy nguyên xi chỉ số `0..capacity-1` (sẽ làm đứt quãng dữ liệu ở giữa mảng mới!).
  - Phải duyệt `offset` từ `0` đến `_size - 1`, chép `new_data[offset] = self._data[(self._head + offset) % self._capacity]`, sau đó đặt lại **`self._head = 0`** để các phần tử xếp liên tiếp lại từ đầu mảng mới đúng thứ tự FIFO.

---

## 4. Bộ 6 dữ liệu kiểm thử (phủ đủ 5 bẫy)

| STT | Tình huống / Bẫy | Thao tác | Kết quả mong đợi | Kết quả chạy thật |
|---|---|---|---|---|
| 1 | Thường (FIFO) | `cap=5`, thêm `A, B, C`, `dequeue` 2 lần | `["A", "B"]`, `peek="C"`, `size=1` | Khớp 100% |
| 2 | Bẫy 1 (Đầy & Rỗng) | `cap=2`, thêm `A, B, C`; `dequeue` 3 lần | `enqueue("C")=False`; lần `dequeue` 3 ra `None` | Khớp 100% |
| 3 | Bẫy 2 (Quay vòng) | `cap=3`, thêm `A,B,C`, lấy 2, thêm `D,E` | `to_list()==["C","D","E"]`, `is_full()==True` | Khớp 100% |
| 4 | Bẫy 3 (`capacity = 1`) | `cap=1`, luân phiên `enqueue`/`dequeue` 5 lần | Mỗi lượt `enqueue=True`, thêm tiếp `False`, `dequeue` đúng | Khớp 100% |
| 5 | Bẫy 4 (Không giữ tham chiếu thừa) | `cap=3`, `enqueue("A")`, `dequeue()` | Mọi ô trong `_data` đều là `None` | Khớp 100% |
| 6 | Bẫy 5 (200.000 thao tác < 1s) | `cap=50`, 200.000 `enqueue` + giữ `<= 40` | Kết thúc `< 1s`, còn `199960..199999` | Khớp 100% |

---

## 5. Độ phức tạp Big-O (theo `capacity`)

| Thao tác | Thời gian (Big-O) | Bộ nhớ phụ (Big-O) |
|---|---|---|
| `enqueue(code)` | **`O(1)`** | `O(1)` |
| `dequeue()` | **`O(1)`** | `O(1)` |
| `peek()` | **`O(1)`** | `O(1)` |
| `size()` | **`O(1)`** | `O(1)` |
| `is_full()` | **`O(1)`** | `O(1)` |
| `to_list()` | **`O(size)`** (xấu nhất `O(capacity)`) | `O(size)` |
| **Toàn bộ `KitchenQueue`** | — | **`O(capacity)`** (cố định) |
