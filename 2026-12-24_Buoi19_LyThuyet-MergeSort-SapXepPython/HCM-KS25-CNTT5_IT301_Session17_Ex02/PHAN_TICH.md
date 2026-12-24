# Phân tích lỗi: xếp giá vé bằng Merge sort

## 1. Cây chia của mã hiện tại

Với đầu vào `prices = [290, 250, 310, 250, 275, 330, 265]` (7 phần tử), mã lỗi tách `left = a[:mid]` và `right = a[mid + 1:]` (bỏ qua đúng phần tử `a[mid]` ở mỗi lần tách!):

```text
[290, 250, 310, 250, 275, 330, 265]  (len=7, mid=3, BỎ a[3]=250)
 ├── left  = [290, 250, 310]         (len=3, mid=1, BỎ a[1]=250)
 │    ├── left  = [290]              (len=1 -> dừng, trả [290])
 │    └── right = [310]              (len=1 -> dừng, trả [310])
 └── right = [275, 330, 265]         (len=3, mid=1, BỎ a[1]=330)
      ├── left  = [275]              (len=1 -> dừng, trả [275])
      └── right = [265]              (len=1 -> dừng, trả [265])
```

Kết quả trộn từ 4 lá `[290]`, `[310]`, `[275]`, `[265]` chỉ còn `[265, 275, 290, 310]` (mất 3 chuyến: `250`, `250`, `330`).

## 2. Lỗi làm mất phần tử

- Dòng `right = merge_sort(a[mid + 1:])` bỏ sót phần tử ở chỉ số `mid` vì lát cắt `a[:mid]` chỉ lấy từ `0` đến `mid - 1`, còn `a[mid + 1:]` lại bắt đầu từ `mid + 1`.
- Do đó phần tử `a[mid]` không thuộc cả nửa trái lẫn nửa phải và bị mất hoàn toàn ở mọi bước chia.
- **Cách sửa:** đổi thành `right = merge_sort(a[mid:])` để `a[:mid]` và `a[mid:]` phủ kín toàn bộ danh sách không sót, không trùng phần tử nào.

## 3. Lỗi với tuyến chưa mở bán

Với `merge_sort([])`, điều kiện `if len(a) == 1:` cho kết quả `False` (vì `len([]) == 0`), nên hàm tiếp tục chia vô hạn:

| Lần gọi | len(a) | mid | Nửa trái `a[:mid]` | Nửa phải `a[mid+1:]` |
|---|---|---|---|---|
| 1 | 0 | 0 | `[]` | `[]` |
| 2 | 0 | 0 | `[]` | `[]` |
| 3 | 0 | 0 | `[]` | `[]` |
| ... | 0 | 0 | `[]` | `[]` (lặp vô hạn → `RecursionError`) |

**Cách sửa:** đổi trường hợp cơ sở thành `if len(a) <= 1:` để dừng cho cả list rỗng (`0` phần tử) và list có `1` phần tử.

## 4. Đầu vào khác gọi đệ quy mãi

Với mã cũ (`if len(a) == 1:` và `a[mid + 1:]`), bất kỳ danh sách nào có **độ dài bằng 2** (hoặc chia xuống còn độ dài 2, ví dụ `[290, 250]`, `[5, 4, 3, 2, 1, 0]`) đều gọi đệ quy vô hạn:
- Với `a = [290, 250]`: `len(a) = 2`, `mid = 2 // 2 = 1`.
- Nửa trái: `a[:1] = [290]` (dừng).
- Nửa phải: `a[mid + 1:] = a[2:] = []` → gọi `merge_sort([])` → lặp vô hạn và báo `RecursionError`!

## 5. Cây chia và các lần trộn sau khi sửa

Với `prices = [290, 250, 310, 250, 275, 330, 265]` sau khi sửa (`len(a) <= 1` và `a[mid:]`):

```text
[290, 250, 310, 250, 275, 330, 265] (mid=3)
 ├── [290, 250, 310] (mid=1)
 │    ├── [290]
 │    └── [250, 310] (mid=1) -> [250], [310]
 └── [250, 275, 330, 265] (mid=2)
      ├── [250, 275] (mid=1) -> [250], [275]
      └── [330, 265] (mid=1) -> [330], [265]
```

Các lần trộn (`merge`) và số phép so sánh:
1. `merge([250], [310])` → `[250, 310]` (**1** phép so sánh)
2. `merge([290], [250, 310])` → `[250, 290, 310]` (**2** phép so sánh: `290` vs `250`, `290` vs `310`)
3. `merge([250], [275])` → `[250, 275]` (**1** phép so sánh)
4. `merge([330], [265])` → `[265, 330]` (**1** phép so sánh)
5. `merge([250, 275], [265, 330])` → `[250, 265, 275, 330]` (**3** phép so sánh: `250` vs `265`, `275` vs `265`, `275` vs `330`)
6. `merge([250, 290, 310], [250, 265, 275, 330])` → `[250, 250, 265, 275, 290, 310, 330]` (**6** phép so sánh: `250<=250`, `290>250`, `290>265`, `290>275`, `290<=330`, `310<=330`)

Tổng cộng: `1 + 2 + 1 + 1 + 3 + 6 = 14` phép so sánh, đủ cả 7 chuyến.

## 6. Vì sao trả a[:]

- `a[:]` tạo một **list mới (bản sao)** thay vì trả về tham chiếu tới chính list `a` ban đầu.
- Nhờ đó `merge_sort` luôn nhất quán trả về một danh sách mới ở mọi kích thước (kể cả khi `len(a) <= 1`). Nếu người gọi sửa đổi kết quả (ví dụ `result.append(1)` trong `test_tra_list_moi`), danh sách gốc `data` vẫn giữ nguyên không bị thay đổi.

## 7. Độ sâu đệ quy

Mỗi tầng đệ quy chia đôi kích thước danh sách (nửa lớn hơn có kích thước `ceil(n / 2)`), nên độ sâu đệ quy tối đa xấp xỉ `ceil(log₂ n)` tầng chia:
- Với **`n = 7`**: `7 → 4 → 2 → 1` → độ sâu chia là **3 tầng** (tổng 4 khung gọi tính cả lời gọi gốc `merge_sort(7)`).
- Với **`n = 4.000`**: `2¹¹ = 2.048 < 4.000 ≤ 4.096 = 2¹²` → độ sâu chia là **12 tầng** (tổng 13 khung gọi), nhỏ hơn rất nhiều so với giới hạn đệ quy mặc định của Python (~1.000).

## 8. Bộ dữ liệu thử

| Dữ liệu | Kết quả mong đợi | Kết quả sau khi sửa |
|---|---|---|
| `[290, 250, 310, 250, 275, 330, 265]` | `[250, 250, 265, 275, 290, 310, 330]` (giữ nguyên list gốc) | `[250, 250, 265, 275, 290, 310, 330]` (đạt) |
| `[]` | `[]` | `[]` (đạt) |
| `[300]` | `[300]` (trả về list mới khác tham chiếu) | `[300]` (đạt) |
| `[5, 4, 3, 2, 1, 0]` | `[0, 1, 2, 3, 4, 5]` (đủ 6 phần tử, không `RecursionError`) | `[0, 1, 2, 3, 4, 5]` (đạt) |
