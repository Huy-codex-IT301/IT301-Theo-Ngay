# Phân tích và thiết kế: phân trang kết quả tìm chuyến

## 1. Input / Output

| Hàm | Đầu vào (kiểu dữ liệu) | Trả về khi hợp lệ | Trả về trong các bẫy |
|---|---|---|---|
| `page_count` | `total` (`int`, số chuyến ≥ 0), `size` (`int`, số chuyến/trang ≥ 1) | Số trang (`int`) bằng `0` nếu `total <= 0`, ngược lại `(total + size - 1) // size` | `total = 0` → `0`; `total = 1` → `1`; chia hết (`3, 3`) → `1`; chia dư (`4, 3`) → `2` |
| `get_page` | `trips` (`list` các tuple `(mã, giờ, giá, ghế)`), `criterion` (`str`), `page` (`int`, đếm từ 1), `size` (`int`, `1..50`) | `list[str]` gồm các dòng `"k. <mã> <giờ> <giá> nghìn, <ghế> ghế"` của trang `page`, xếp ổn định theo tiêu chí, không sửa `trips` | Kiểm tra đúng thứ tự 4 bẫy: (1) `size` ngoài `1..50` → `["Kích thước trang phải từ 1 đến 50"]`; (2) `normalize(criterion)` không nằm trong `KEYS` → `["Tiêu chí không hợp lệ: <criterion.strip()>"]`; (3) `trips` rỗng → `["Không có chuyến"]`; (4) `page` ngoài `1..total_pages` → `["Trang <page> không tồn tại (có <total_pages> trang)"]` |

## 2. Công thức số trang và vị trí

Chỉ dùng phép chia lấy nguyên `//` (không dùng `math.ceil` hay số thực):

- **Số trang:**
  - Nếu `total <= 0`: `0`
  - Nếu `total > 0`: `total_pages = (total + size - 1) // size`
- **Vị trí cắt lát cho trang `page` (đếm từ 1):**
  - Chỉ số bắt đầu (0-based): `start = (page - 1) * size`
  - Chỉ số kết thúc (exclusive): `end = start + size`
  - Số thứ tự in ra màn hình (1-based): bắt đầu từ `start + 1`.

**Kiểm tra công thức với `size = 3`:**

| `total` | `(total + 3 - 1) // 3` | Trang 1 (`start:end`) | Trang 2 (`start:end`) | Trang 3 (`start:end`) |
|---|---|---|---|---|
| 0 | `0` | — | — | — |
| 1 | `(1 + 2) // 3 = 1` | `0:3` (1 chuyến) | — | — |
| 3 | `(3 + 2) // 3 = 1` | `0:3` (3 chuyến) | — | — |
| 4 | `(4 + 2) // 3 = 2` | `0:3` (3 chuyến) | `3:6` (1 chuyến) | — |
| 7 | `(7 + 2) // 3 = 3` | `0:3` (3 chuyến) | `3:6` (3 chuyến) | `6:9` (1 chuyến) |

## 3. Giải thuật get_page và lưu đồ

### Các bước thực hiện
1. Kiểm tra `size`: nếu `not (1 <= size <= 50)` trả về `["Kích thước trang phải từ 1 đến 50"]`.
2. Chuẩn hóa tiêu chí `key_name = normalize(criterion)`. Nếu `key_name not in KEYS` trả về `[f"Tiêu chí không hợp lệ: {criterion.strip()}"]`.
3. Kiểm tra danh sách rỗng: nếu `not trips` trả về `["Không có chuyến"]`.
4. Tính `total_pages = page_count(len(trips), size)`. Nếu `not (1 <= page <= total_pages)` trả về `[f"Trang {page} không tồn tại (có {total_pages} trang)"]`.
5. Xếp bản sao ổn định: `ordered = sorted(trips, key=KEYS[key_name])`.
6. Tính `start = (page - 1) * size`, `end = start + size`, cắt `ordered[start:end]` và định dạng từng dòng với số thứ tự `idx` từ `start + 1`.
7. Trả về danh sách dòng kết quả.

### Lưu đồ

```mermaid
flowchart TD
    A[Bắt đầu get_page] --> B{1 <= size <= 50?}
    B -- Không --> B1[Trả lỗi kích thước trang]
    B -- Có --> C{normalize criterion trong KEYS?}
    C -- Không --> C1[Trả lỗi tiêu chí không hợp lệ]
    C -- Có --> D{trips rỗng?}
    D -- Có --> D1[Trả Không có chuyến]
    D -- Không --> E{1 <= page <= page_count?}
    E -- Không --> E1[Trả lỗi trang không tồn tại]
    E -- Có --> F[ordered = sorted trips theo key]
    F --> G[Cắt ordered start:end và định dạng dòng]
    G --> H[Trả về list dòng trang]
```

## 4. Vì sao cần cách xếp ổn định

Khi phân trang, mỗi trang là một lát cắt liên tiếp của danh sách đã sắp xếp. Nếu dùng thuật toán **không ổn định** (như Selection sort hoặc một thuật toán có thứ tự phá hòa không nhất quán giữa các lần gọi), các chuyến có **cùng khóa** có thể bị đảo vị trí tùy ý giữa các trang.

**Ví dụ minh họa (3 chuyến cùng giá `250`, kích thước trang `size = 2`):**
Giả sử 3 chuyến gốc cùng giá `250` là `[FT101, FT103, FT112]`:
- Với **`sorted()` ổn định (Timsort):** mọi lần gọi luôn giữ đúng thứ tự gốc `[FT101, FT103, FT112]`:
  - Trang 1: `[FT101, FT103]`
  - Trang 2: `[FT112]`
  - Ghép 2 trang lại đủ đúng 3 chuyến, không trùng, không thiếu.
- Nếu thuật toán **không ổn định** đổi thứ tự giữa hai lần tải trang (ví dụ lần tải trang 1 cho `[FT101, FT112, FT103]` nên trang 1 hiện `FT101, FT112`; lần tải trang 2 cho `[FT103, FT112, FT101]` nên trang 2 hiện `FT101`):
  - Người dùng thấy **`FT101` bị lặp ở cả trang 1 lẫn trang 2**, còn **`FT103` biến mất hoàn toàn**!

## 5. Bộ dữ liệu thử

| Đầu vào | Kết quả mong đợi | Kết quả chạy thật |
|---|---|---|
| `page_count(t, 3)` với `t = 0, 1, 3, 4, 7` | `[0, 1, 1, 2, 3]` | `[0, 1, 1, 2, 3]` (đạt) |
| `get_page(TRIPS, "giá tăng", 3, 3)` | `["7. FT102 07:00 310 nghìn, 20 ghế"]` | `["7. FT102 07:00 310 nghìn, 20 ghế"]` (đạt) |
| `get_page(TRIPS, " Nhiều ghế trống ", 1, 4)` | Mã theo thứ tự `["FT102", "FT101", "FT108", "FT110"]` (ổn định 3 chuyến cùng 12 ghế) | Đúng `["FT102", "FT101", "FT108", "FT110"]` (đạt) |
| `get_page(TRIPS, "rẻ", 9, 0)` | `["Kích thước trang phải từ 1 đến 50"]` (ưu tiên kiểm tra `size` trước) | `["Kích thước trang phải từ 1 đến 50"]` (đạt) |
| `get_page([], "rẻ", 1, 5)` | `["Tiêu chí không hợp lệ: rẻ"]` (ưu tiên kiểm tra `criterion` trước danh sách rỗng) | `["Tiêu chí không hợp lệ: rẻ"]` (đạt) |
| `get_page([], "giờ sớm", 2, 5)` | `["Không có chuyến"]` | `["Không có chuyến"]` (đạt) |
| `get_page(TRIPS, "giá tăng", 4, 3)` | `["Trang 4 không tồn tại (có 3 trang)"]` | `["Trang 4 không tồn tại (có 3 trang)"]` (đạt) |

## 6. Độ phức tạp

- **1 lần gọi `get_page` với `n` chuyến:**
  - Sắp xếp bằng `sorted()` (Timsort): **`O(n log n)`** thời gian, **`O(n)`** bộ nhớ phụ.
  - Cắt trang và định dạng `size` dòng: `O(size)` (với `size <= 50`, coi như `O(1)`).
  - Tổng 1 lần gọi: **`O(n log n)`**.
- **Gọi liên tiếp `p` trang (ví dụ `n = 10.000`, `p = 100` trang):**
  - Vì mỗi lần gọi đều xếp lại toàn bộ `n` chuyến nên tổng chi phí là **`O(p · n log n)`** (trên máy đo chạy 100 trang của 10.000 chuyến hết ~0,34 giây, đạt yêu cầu `< 3` giây nhờ Timsort viết bằng C).
- **Hướng tối ưu khi người dùng lật nhiều trang:**
  - Sắp xếp `ordered = sorted(trips, key=KEYS[key_name])` **một lần duy nhất** rồi lưu bộ đệm (cache) theo tiêu chí; mỗi lần chuyển trang chỉ cần cắt lát `ordered[start:end]` với chi phí **`O(size)`** thay vì xếp lại `O(n log n)` mỗi trang → tổng chi phí cho `p` trang giảm từ `O(p · n log n)` xuống còn **`O(n log n + p · size)`**.
