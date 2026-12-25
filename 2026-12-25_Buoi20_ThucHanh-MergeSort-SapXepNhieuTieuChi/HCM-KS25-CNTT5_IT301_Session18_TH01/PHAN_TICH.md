# Phân tích và thiết kế: lịch giao đơn Long Châu

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| 1. Xem đơn của hai kho | Lựa chọn `"1"` (`str`) | In danh sách đơn của `Kho A (Quận 1):` và `Kho B (Thủ Đức):` theo dạng `k. HH:MM \| MÃ` | — |
| 2. Thêm đơn vào một kho | Kho (`"A"`/`"B"`, `str`), Mã đơn (`str` dạng `LC` + 4 số), Giờ giao `HH:MM` (`str` `06:00–22:00`) | Chuẩn hóa mã viết hoa, thêm vào cuối kho tương ứng và in `Đã thêm <MÃ> vào kho <A/B>` | Kho khác A/B: `Lỗi: Kho phải là A hoặc B`; Mã sai dạng (`LC101`, `LX1010`, `LC10a0`, rỗng): `Lỗi: Mã đơn phải có dạng LC và 4 chữ số`; Mã trùng ở bất kỳ kho nào: `Lỗi: Mã đơn đã có: <MÃ>`; Giờ sai dạng/ngoài `06:00–22:00`: `Lỗi: Giờ giao phải có dạng HH:MM từ 06:00 đến 22:00`; Giờ sớm hơn đơn cuối kho: `Lỗi: Giờ giao không được sớm hơn đơn cuối của kho (<giờ>)` |
| 3. Xem lịch giao chung | Lựa chọn `"3"` (`str`) | Trộn 2 kho thành list mới (không sửa 2 kho gốc), in từng đơn và dòng `Tổng <n> đơn, <c> phép so sánh` | Nếu một kho rỗng vẫn trả bản sao kho còn lại với `0` phép so sánh; hai kho cùng rỗng trả `0` đơn, `0` phép so sánh |
| 4. Xem k đơn sớm nhất | Số nguyên `k` (`str`, từ `1` đến tổng số đơn `n`) | In `k` đơn đầu tiên của lịch giao chung | `k` ngoài `1..n` hoặc không phải số nguyên (`0`, `n+1`, `-1`, chữ, rỗng): `Lỗi: Số đơn phải từ 1 đến <n>` |
| 5. Thoát | Lựa chọn `"5"` (`str`) | In `Đang có <n> đơn. Tạm biệt!` và kết thúc chương trình | Chọn ngoài `1–5`: `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.` |

## 2. Luồng chương trình

```text
Bắt đầu
  store_a, store_b <- make_sources()
  Lặp vô hạn:
    Hiển thị menu (1-5)
    Đọc choice = input().strip()
    Trong khối try:
      Nếu choice == "1":
        In "Kho A (Quận 1):" và show_rows(store_a)
        In "Kho B (Thủ Đức):" và show_rows(store_b)
      Ngược lại nếu choice == "2":
        Đọc store_name = input().strip().upper()
        Nếu store_name không thuộc {"A", "B"} thì raise ValueError("Kho phải là A hoặc B")
        Đọc code, time_text
        Gọi add_order cho kho đã chọn (truyền kho kia làm other)
        In "Đã thêm <mã> vào kho <store_name>"
      Ngược lại nếu choice == "3":
        rows, comparisons <- merge_orders(store_a, store_b)
        show_rows(rows)
        In "Tổng <len(rows)> đơn, <comparisons> phép so sánh"
      Ngược lại nếu choice == "4":
        Đọc k_text
        rows <- earliest(store_a, store_b, k_text)
        show_rows(rows)
      Ngược lại nếu choice == "5":
        In "Đang có <len(store_a) + len(store_b)> đơn. Tạm biệt!"
        Thoát vòng lặp
      Ngược lại:
        In "Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5."
    Bắt ValueError as err:
      In "Lỗi: <err>"
Kết thúc
```

## 3. Phép trộn: giải thuật, lưu đồ, chạy tay

### Giải thuật `merge_orders(store_a, store_b)`
1. Khởi tạo `result = []`, hai chỉ số `i = 0`, `j = 0`, bộ đếm `comparisons = 0`.
2. Trong khi `i < len(store_a)` **và** `j < len(store_b)`:
   - Tăng `comparisons += 1`.
   - Nếu `store_a[i][0] <= store_b[j][0]`: thêm `store_a[i]` vào `result`, tăng `i += 1`.
   - Ngược lại: thêm `store_b[j]` vào `result`, tăng `j += 1`.
3. Nối phần còn dư vào cuối `result` (không tính thêm phép so sánh):
   - `result.extend(store_a[i:])`
   - `result.extend(store_b[j:])`
4. Trả về `(result, comparisons)`.

### Lưu đồ

```mermaid
flowchart TD
    A[Bắt đầu: result=[], i=0, j=0, comparisons=0] --> B{i < len A và j < len B?}
    B -- Không --> G[Nối store_a i: và store_b j: vào result]
    G --> H[Trả về result, comparisons]
    B -- Có --> C[comparisons += 1]
    C --> D{store_a i 0 <= store_b j 0?}
    D -- Có --> E[Thêm store_a i vào result; i += 1]
    D -- Không --> F[Thêm store_b j vào result; j += 1]
    E --> B
    F --> B
```

### Chạy tay trên dữ liệu mẫu
- `store_a = [("08:00", "LC1001"), ("09:30", "LC1003"), ("11:15", "LC1006")]`
- `store_b = [("07:45", "LC1002"), ("09:30", "LC1004"), ("10:00", "LC1005"), ("13:20", "LC1007")]`

| Bước | `i` | `j` | Cặp so sánh | Đơn được chọn | `comparisons` |
|---|---|---|---|---|---|
| 1 | 0 | 0 | `08:00` vs `07:45` | `("07:45", "LC1002")` (B) | 1 |
| 2 | 0 | 1 | `08:00` vs `09:30` | `("08:00", "LC1001")` (A) | 2 |
| 3 | 1 | 1 | `09:30` vs `09:30` | `("09:30", "LC1003")` (A, nhờ `<=`) | 3 |
| 4 | 2 | 1 | `11:15` vs `09:30` | `("09:30", "LC1004")` (B) | 4 |
| 5 | 2 | 2 | `11:15` vs `10:00` | `("10:00", "LC1005")` (B) | 5 |
| 6 | 2 | 3 | `11:15` vs `13:20` | `("11:15", "LC1006")` (A) → `i = 3` (hết A) | 6 |
| Đuôi | 3 | 3 | Không so sánh (`extend`) | `("13:20", "LC1007")` (B) | 6 |

Tổng cộng: **7 đơn**, **6 phép so sánh**.

## 4. Số phép so sánh và Big-O

Với kho A có `n` đơn và kho B có `m` đơn:
- **Ít phép so sánh nhất:** `min(n, m)` (khi mọi đơn của kho ngắn hơn đều sớm hơn đơn đầu của kho kia; nếu một kho rỗng thì là `0`).
- **Nhiều phép so sánh nhất:** `n + m - 1` (khi hai kho xen kẽ nhau đến tận hai phần tử cuối cùng; chỉ phần tử cuối cùng nối đuôi không cần so sánh).
- **Độ phức tạp thời gian:** **`O(n + m)`** (tuyến tính — trộn 200.000 đơn chỉ tốn < 200.000 phép so sánh, chạy dưới 0,1 giây).
- **Độ phức tạp bộ nhớ phụ:** **`O(n + m)`** để chứa danh sách `result` mới (không sửa 2 kho gốc).

## 5. Vì sao dùng <=

Khi hai đơn có cùng giờ giao (như `("09:30", "LC1003")` ở kho A và `("09:30", "LC1004")` ở kho B):
- Dùng **`<=`** (`store_a[i][0] <= store_b[j][0]`): biểu thức `"09:30" <= "09:30"` là `True` nên **đơn kho A luôn được chọn trước** → đúng quy định nghiệp vụ và đảm bảo tính ổn định.
- Nếu viết nhầm thành **`<`**: `"09:30" < "09:30"` là `False`, nhánh `else` chạy và lấy đơn kho B (`LC1004`) trước `LC1003` → **sai quy định**.
