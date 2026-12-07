# PHÂN TÍCH BÀI 6: LỖI CHÈN ĐIỂM DỪNG VÀO LỘ TRÌNH GRABCAR

## 1. Chạy tay lỗi vòng dịch xuôi trong `insert` cũ

Ban đầu sau 3 lần `append`: `_size = 3`, `_capacity = 4`, `_data = ["Đón khách", "Bến Thành", "Sân bay", None]`.
Gọi `insert(1, "Chợ Lớn")` với vòng dịch cũ `for j in range(1, 3): self._data[j + 1] = self._data[j]`:

| Bước | `j` | Lệnh thực hiện | Trạng thái `_data` sau bước |
|---:|---:|---|---|
| 1 | `1` | `_data[2] = _data[1]` (`"Bến Thành"`) | `["Đón khách", "Bến Thành", "Bến Thành", None]` ← **MẤT `"Sân bay"` ngay ở bước này!** |
| 2 | `2` | `_data[3] = _data[2]` (`"Bến Thành"`) | `["Đón khách", "Bến Thành", "Bến Thành", "Bến Thành"]` |
| Ghi | — | `_data[1] = "Chợ Lớn"` | `["Đón khách", "Chợ Lớn", "Bến Thành", "Bến Thành"]` |

- **Bước làm mất `"Sân bay"`:** Bước 1 (`j = 1`), khi ghi đè `_data[1]` lên `_data[2]` trước khi kịp dời `"Sân bay"` sang `_data[3]`.

### Vòng dịch lùi đúng (từ phải sang trái)
```python
for j in range(self._size - 1, index - 1, -1):
    self._data[j + 1] = self._data[j]
    self.moves += 1
```
Chạy tay `insert(1, "Chợ Lớn")`:
- `j = 2`: `_data[3] = _data[2]` (`"Sân bay"`) → `["Đón khách", "Bến Thành", "Sân bay", "Sân bay"]` (`moves = 1`).
- `j = 1`: `_data[2] = _data[1]` (`"Bến Thành"`) → `["Đón khách", "Bến Thành", "Bến Thành", "Sân bay"]` (`moves = 2`).
- Ghi `_data[1] = "Chợ Lớn"` → `["Đón khách", "Chợ Lớn", "Bến Thành", "Sân bay"]` — tổng cộng **2 lượt dịch**, không mất điểm nào.

---

## 2. Nguyên nhân `IndexError` ở lần chèn thứ hai
- Sau lần `insert` thứ nhất (`Chợ Lớn`), mảng đã đạt **`_size = 4` và `_capacity = 4`** (đầy hoàn toàn, không còn ô trống nào ở cuối).
- Ở lần `insert` thứ hai, mã cũ **không kiểm tra `if self._size == self._capacity: self._resize(2 * self._capacity)`** trước khi dịch. Khi cố gán `self._data[j + 1]` tại `j = 3` (`_data[4]`), chỉ số `4` vượt ngoài độ dài `_capacity = 4` nên Python báo **`IndexError: list assignment index out of range`**.

---

## 3. Xử lý chỉ số âm (`index < 0`)
- **Mã cũ:** Không xử lý `index < 0`, nên `insert(-1, ...)` chạy `range(-1, self._size)` gán sai vị trí và làm hỏng dữ liệu.
- **Đúng theo quy ước `list.insert`:**
  - Nếu `index < 0`: cộng thêm `self._size` (`index += self._size`).
  - Với `index = -1` trên lộ trình 4 điểm (`_size = 4`): trở thành `4 + (-1) = 3` (chèn ngay trước điểm cuối cùng).
  - Với `index = -99`: `4 + (-99) = -95 < 0` → kẹp về **`0`** (chèn vào đầu lộ trình).

---

## 4. Số lượt dịch trên lộ trình 6 điểm & Độ phức tạp Big-O

| Vị trí chèn (`index`) trên lộ trình 6 điểm (`n = 6`) | Số tham chiếu phải dịch (`n - index`) |
|---:|---:|
| `index = 0` (đầu lộ trình) | `6 - 0 = 6` |
| `index = 2` (giữa lộ trình) | `6 - 2 = 4` |
| `index = 6` (`len`, cuối lộ trình) | `6 - 6 = 0` |

- **Độ phức tạp thời gian của `insert`:**
  - **Tốt nhất:** **`O(1)`** (chèn vào cuối khi mảng chưa đầy: 0 lượt dịch).
  - **Xấu nhất:** **`O(n)`** (chèn vào đầu lộ trình phải dịch toàn bộ `n` phần tử, hoặc khi mảng đầy phải `_resize` chép `n` phần tử).
- **Bộ nhớ phụ:** `O(1)` khi chưa đầy; `O(n)` khi cần `_resize`.

---

## 5. Bộ 4 dữ liệu kiểm thử

| STT | Tình huống kiểm tra | Đầu vào / Thao tác | Kết quả mong đợi | Kết quả chạy thật |
|---|---|---|---|---|
| 1 | Lộ trình rỗng | `Route().insert(0, "A")` | `["A"]` | `["A"]` |
| 2 | Chèn khi mảng đã đầy | `make("A", "B")`, `insert(0, "X")`, `insert(0, "Y")` | `["Y", "X", "A", "B"]`, `len = 4` | `["Y", "X", "A", "B"]`, `len = 4` |
| 3 | Chỉ số âm & quá âm | `make("A", "B", "C")`, `insert(-1, "X")`, `insert(-99, "Y")` | `["Y", "A", "B", "X", "C"]` | `["Y", "A", "B", "X", "C"]` |
| 4 | Chỉ số dương vượt `len` | `insert(99, "Z")` vào lộ trình trên | `["Y", "A", "B", "X", "C", "Z"]` | `["Y", "A", "B", "X", "C", "Z"]` |
