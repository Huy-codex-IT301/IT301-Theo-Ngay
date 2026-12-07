# PHÂN TÍCH BÀI 4: LỖI LỊCH TRỰC TÀI XẾ GRABBIKE TẠI ĐIỂM ĐÓN

## 1. Lỗi trong `make_board(days)` — Sơ đồ tham chiếu & Cách sửa

### 1.1. Sơ đồ tham chiếu của mã cũ (`return [[]] * days` với `days = 3`)
```text
board ──► [ ô 0 | ô 1 | ô 2 ]
             │     │     │
             ▼     ▼     ▼
             [ ]  (CÙNG MỘT ĐỐI TƯỢNG LIST DUY NHẤT!)
```
- Kiểm chứng: `board = make_board(3)` → `board[0] is board[1]` trả về **`True`**!
- Do cả 3 ngày trỏ vào cùng một `list`, khi gọi `assign(board, 0, "An")` thì cả 3 ngày đều chứa `"An"`, làm `count_shifts(board, "An")` trả về `3` thay vì `1`.

### 1.2. Cách sửa `make_board(days)`
```python
def make_board(days):
    return [[] for _ in range(days)]
```
- Mỗi vòng lặp tạo một đối tượng `list` rỗng mới độc lập.
- Kiểm chứng lại: `board = make_board(3)` → `board[0] is board[1]` trả về **`False`** (`board[0] is not board[1]` là `True`).

---

## 2. Chạy tay lỗi của `remove_absent` cũ

### 2.1. Chạy tay trên `drivers = ["An", "Bình", "Chi", "Dũng", "Em"]`, `absent = ["Bình", "Chi"]`

| Bước lặp | Chỉ số nội bộ của `for` | Giá trị `name` | Hành động | Trạng thái `drivers` sau bước |
|---:|---:|---|---|---|
| 1 | `0` | `"An"` | Không thuộc `absent` | `["An", "Bình", "Chi", "Dũng", "Em"]` |
| 2 | `1` | `"Bình"` | Thuộc `absent` → `remove("Bình")` (dịch trái từ ô 2!) | `["An", "Chi", "Dũng", "Em"]` |
| 3 | `2` | `"Dũng"` | **BỎ SÓT `"Chi"`** (vì `"Chi"` vừa dịch sang ô `1` đã xét rồi!) | `["An", "Chi", "Dũng", "Em"]` |
| 4 | `3` | `"Em"` | Không thuộc `absent` | `["An", "Chi", "Dũng", "Em"]` |

- **Giải thích:** Khi xóa `"Bình"` ở vị trí `1`, toàn bộ phần tử phía sau bị kéo sang trái 1 ô khiến `"Chi"` trượt về vị trí `1`. Tuy nhiên bộ lặp `for` vẫn tăng chỉ số nội bộ lên `2`, nhảy thẳng sang `"Dũng"` nên bỏ sót `"Chi"`.

### 2.2. Mã cũ với `drivers = ["An", "An", "Bình", "An"]`, `absent = ["An"]`
- Bước 1 (`i = 0`): thấy `"An"` → xóa `"An"` đầu tiên → `["An", "Bình", "An"]` (cái `"An"` thứ hai trượt về ô `0`, bị bỏ sót!).
- Bước 2 (`i = 1`): thấy `"Bình"` → giữ nguyên.
- Bước 3 (`i = 2`): thấy `"An"` → xóa `"An"` đầu tiên tìm thấy (ô `0`!) → kết quả còn **`["Bình", "An"]`** (vẫn sót một `"An"`!).

---

## 3. Sửa `remove_absent` tại chỗ (in-place) & Độ phức tạp
```python
def remove_absent(drivers, absent):
    absent_set = set(absent)
    drivers[:] = [name for name in drivers if name not in absent_set]
```
- **Kiểm chứng định danh đối tượng:** Lưu `same = drivers`, gọi `remove_absent(drivers, ["An"])` → `same is drivers` vẫn là **`True`** (vì gán lát cắt `drivers[:] = ...` thay nội dung ngay trên cùng vùng đối tượng `list`, không tạo biến `list` mới tách rời màn hình điều phối) và hàm trả về `None`.
- **Độ phức tạp Big-O:** Gọi `n = len(drivers)`, `m = len(absent)`:
  - Thời gian: **`O(n + m)`** (tạo `set` mất `O(m)`, lọc 1 vòng + gán lại lát cắt mất `O(n)`).
  - Bộ nhớ phụ: **`O(n + m)`**.

---

## 4. Bộ 4 dữ liệu kiểm thử

| STT | Đầu vào (`drivers`, `absent`) | Tình huống kiểm tra | Kết quả mong đợi | Kết quả chạy thật |
|---|---|---|---|---|
| 1 | `["An", "Bình", "Chi", "Dũng", "Em"]`, `["Bình", "Chi"]` | Hai người nghỉ đứng liền nhau | `["An", "Dũng", "Em"]` | `["An", "Dũng", "Em"]` |
| 2 | `["An", "An", "Bình", "An"]`, `["An"]` | Tên lặp lại nhiều lần | `["Bình"]` | `["Bình"]` |
| 3 | `["An", "Bình"]`, `[]` | Không ai nghỉ | `["An", "Bình"]` | `["An", "Bình"]` |
| 4 | `["An", "Bình"]`, `["An", "Bình"]` | Tất cả đều nghỉ | `[]` | `[]` |
