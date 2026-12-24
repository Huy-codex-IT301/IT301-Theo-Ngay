# Phân tích lỗi: kiểm tra bảng xếp hạng chuyến

## 1. Chạy tay mã hiện tại

Mã cũ duyệt `for k in range(len(ranking)):` và kiểm tra `if a[1] >= b[1]:`:

| Bảng | k | Cặp được so `(a, b)` | Kết quả |
|---|---|---|---|
| Máy chủ A (`dung`, 4 chuyến) | `0` | `("05:30", 250, "FT101")` vs `("09:15", 250, "FT103")` | `250 >= 250` đúng → trả sai `"Sai ở vị trí 1: FT101 đứng trước FT103"` |
| Máy chủ B (`sai_gio`, 3 chuyến) | `0` | `("09:15", 250, "FT103")` vs `("05:30", 250, "FT101")` | `250 >= 250` đúng → trả `"Sai ở vị trí 1: FT103 đứng trước FT101"` (đúng tình cờ) |
| Máy chủ C (`sai_gia`, 3 chuyến) | `0` | `("05:30", 250, "FT101")` vs `("06:30", 290, "FT108")` | `250 >= 290` sai → tiếp |
| Máy chủ C (`sai_gia`, 3 chuyến) | `1` | `("06:30", 290, "FT108")` vs `("10:00", 275, "FT110")` | `290 >= 275` đúng → trả `"Sai ở vị trí 2: FT108 đứng trước FT110"` |
| Tuyến một chuyến (`[("07:00", 310, "FT102")]`) | `0` | `ranking[0]` vs `ranking[1]` | `ranking[1]` vượt giới hạn → lỗi **`IndexError: list index out of range`** |

## 2. Lỗi báo sai bảng đúng

- Quy tắc hợp lệ là: **giá tăng dần** (`a[1] <= b[1]`), nếu **cùng giá** (`a[1] == b[1]`) thì **giờ sớm trước** (`a[0] <= b[0]`).
- Mã cũ dùng điều kiện `if a[1] >= b[1]:`, tức là coi **cả trường hợp bằng giá (`a[1] == b[1]`) là sai**.
- Vì thế trên bảng đúng của Máy chủ A có hai chuyến cùng giá `250` (`FT101` lúc `05:30` đứng trước `FT103` lúc `09:15` là hoàn toàn hợp lệ), hàm vẫn báo sai ngay ở vị trí 1.

## 3. Lỗi IndexError

- Danh sách có `n` chuyến thì chỉ có `n - 1` cặp kề nhau (chỉ số `k` từ `0` đến `n - 2`).
- Mã cũ lặp `for k in range(len(ranking)):` nên ở vòng cuối (`k = n - 1`), biểu thức `ranking[k + 1]` truy cập `ranking[n]` gây lỗi **`IndexError`**.
- Máy chủ B và C **không bị văng lỗi** vì hàm gặp điều kiện `if` đúng và `return` sớm trước khi `k` chạy tới `n - 1`. Riêng tuyến 1 chuyến (`n = 1`) hay mọi bảng đúng đều chạy tới `k = n - 1` và văng `IndexError`.
- **Cách sửa:** đổi thành `for k in range(len(ranking) - 1):` (khi `n <= 1`, `range` rỗng và hàm trả thẳng `"Đúng thứ tự"`).

## 4. Điều kiện còn thiếu

- Nếu chỉ đổi `a[1] >= b[1]` thành `a[1] > b[1]`, hàm sẽ **bỏ sót trường hợp hai chuyến cùng giá nhưng sai thứ tự giờ khởi hành** (giờ muộn đứng trước giờ sớm).
- Ví dụ trên Máy chủ B: `("09:15", 250, "FT103")` đứng trước `("05:30", 250, "FT101")`. Với `a[1] > b[1]`, `250 > 250` là `False`, nên hàm bỏ qua lỗi này và báo nhầm `"Đúng thứ tự"`.

## 5. Điều kiện đúng hai cách

Hai cách viết tương đương để phát hiện cặp `(a, b)` vi phạm quy tắc *(giá tăng dần; cùng giá thì giờ khởi hành tăng dần)*:

- **Cách 1 (so sánh tuple — ngắn gọn, dùng trong code):**
  ```python
  if (a[1], a[0]) > (b[1], b[0]):
  ```
- **Cách 2 (biểu thức `or` / `if` lồng nhau):**
  ```python
  if a[1] > b[1] or (a[1] == b[1] and a[0] > b[0]):
  ```

**Chạy thử trên Máy chủ B (`[("09:15", 250, "FT103"), ("05:30", 250, "FT101"), ("10:00", 275, "FT110")]`):**
- Tại `k = 0`: `(a[1], a[0]) = (250, "09:15")` và `(b[1], b[0]) = (250, "05:30")`.
- Giá bằng nhau (`250 == 250`), so tiếp giờ: `"09:15" > "05:30"` là `True` → báo đúng `"Sai ở vị trí 1: FT103 đứng trước FT101"`.

## 6. Lỗi và loại bảng bị ảnh hưởng

| Lỗi trong mã gốc | Loại bảng bị ảnh hưởng | Hậu quả |
|---|---|---|
| `range(len(ranking))` thay vì `range(len(ranking) - 1)` | Mọi bảng đúng thứ tự (kể cả bảng 1 chuyến) | Văng `IndexError` thay vì trả `"Đúng thứ tự"` |
| Dùng `a[1] >= b[1]` | Bảng đúng có ít nhất 2 chuyến cùng giá (như Máy chủ A) | Báo nhầm là sai thứ tự |
| Thiếu so sánh giờ khi bằng giá (nếu chỉ sửa thành `>`) | Bảng có 2 chuyến cùng giá nhưng giờ muộn đứng trước giờ sớm (như Máy chủ B) | Bỏ lọt lỗi, báo nhầm `"Đúng thứ tự"` |

## 7. Độ phức tạp, so với xếp lại

- Hàm `check_ranking(ranking)` chỉ duyệt một vòng lặp qua tối đa **`n - 1` cặp kề nhau** → tốn tối đa **`n - 1` phép so sánh**, độ phức tạp thời gian **`O(n)`**, bộ nhớ phụ **`O(1)`** (và có thể dừng sớm ngay ở cặp sai đầu tiên).
- So với cách gọi `ranking == sorted(ranking, key=lambda t: (t[1], t[0]))`: `sorted()` tốn **`O(n log n)`** thời gian và **`O(n)`** bộ nhớ phụ để tạo danh sách mới. Do đó duyệt một lượt `O(n)` nhanh hơn và tiết kiệm bộ nhớ hơn nhiều, đồng thời còn chỉ ra được chính xác vị trí và mã chuyến bị sai đầu tiên.

## 8. Bộ dữ liệu thử

| Dữ liệu | Kết quả mong đợi | Kết quả sau khi sửa |
|---|---|---|
| `[("05:30", 250, "FT101"), ("09:15", 250, "FT103"), ("10:00", 275, "FT110"), ("06:30", 290, "FT108")]` | `"Đúng thứ tự"` | `"Đúng thứ tự"` (đạt) |
| `[("09:15", 250, "FT103"), ("05:30", 250, "FT101")]` | `"Sai ở vị trí 1: FT103 đứng trước FT101"` | `"Sai ở vị trí 1: FT103 đứng trước FT101"` (đạt) |
| `[("05:30", 250, "FT101"), ("06:30", 290, "FT108"), ("10:00", 275, "FT110")]` | `"Sai ở vị trí 2: FT108 đứng trước FT110"` | `"Sai ở vị trí 2: FT108 đứng trước FT110"` (đạt) |
| `[]`, `[("07:00", 310, "FT102")]`, `[("07:00", 310, "FT102"), ("07:00", 310, "FT112")]` | `"Đúng thứ tự"` | `"Đúng thứ tự"` (đạt) |
