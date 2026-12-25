# Phân tích và thiết kế: bảng kê bưu phẩm Viettel Post

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| 1. Xem các bưu cục | Lựa chọn `"1"` (`str`) | In từng bưu cục theo dạng `k. <Tên>: <số lượng> bưu phẩm` | — |
| 2. Nhận bưu phẩm | Số thứ tự bưu cục (`str`, `1..k`), Mã (`str` `VP` + 4 số), Giờ nhận `HH:MM` (`str` `06:00–21:00`) | Chuẩn hóa mã viết hoa, thêm vào cuối bưu cục và in `Đã nhận <MÃ> tại bưu cục <Tên>` | Kiểm tra đúng thứ tự: (1) Bưu cục sai: `Lỗi: Bưu cục phải từ 1 đến <k>`; (2) Mã sai dạng: `Lỗi: Mã bưu phẩm phải có dạng VP và 4 chữ số`; (3) Mã trùng bất kỳ bưu cục nào: `Lỗi: Mã bưu phẩm đã có: <MÃ>`; (4) Giờ sai dạng/ngoài `06:00–21:00`: `Lỗi: Giờ phải có dạng HH:MM từ 06:00 đến 21:00`; (5) Giờ sớm hơn bưu phẩm cuối bưu cục: `Lỗi: Giờ nhận không được sớm hơn bưu phẩm cuối của bưu cục (<giờ>)` |
| 3. Xem bảng kê chung | Lựa chọn `"3"` (`str`) | Trộn lần lượt từng bưu cục thành list mới (không sửa gốc), in bảng kê và `Tổng <n> bưu phẩm, <c> phép so sánh` | Danh sách rỗng hoặc tất cả bưu cục rỗng trả `([], 0)`; 1 bưu cục trả bản sao mới và `0` phép so sánh |
| 4. Xem bưu phẩm trong khung giờ | Giờ bắt đầu `HH:MM` (`str`), Giờ kết thúc `HH:MM` (`str`) | In các bưu phẩm có `start <= giờ nhận <= end` (tính cả hai đầu) | Giờ sai định dạng: `Lỗi: Giờ phải có dạng HH:MM từ 06:00 đến 21:00`; `start > end`: `Lỗi: Giờ bắt đầu không được muộn hơn giờ kết thúc`; Không có bưu phẩm nào khớp: `Không có bưu phẩm trong khung giờ này` |
| 5. Thoát | Lựa chọn `"5"` (`str`) | In `Tạm biệt!` và kết thúc | Chọn ngoài `1–5`: `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.` |

## 2. Luồng chương trình

```text
Bắt đầu
  offices <- make_offices()
  Lặp vô hạn:
    Hiển thị menu (1-5)
    Đọc choice = input().strip()
    Trong khối try:
      Nếu choice == "1":
        In từng bưu cục và số lượng bưu phẩm
      Ngược lại nếu choice == "2":
        Đọc office_text, code, time_text
        added_code, office_name <- add_parcel(offices, office_text, code, time_text)
        In "Đã nhận <added_code> tại bưu cục <office_name>"
      Ngược lại nếu choice == "3":
        rows, comparisons <- merge_all(offices)
        show_rows(rows)
        In "Tổng <len(rows)> bưu phẩm, <comparisons> phép so sánh"
      Ngược lại nếu choice == "4":
        Đọc start_text, end_text
        found <- in_window(offices, start_text, end_text)
        Nếu found không rỗng thì show_rows(found), ngược lại in "Không có bưu phẩm trong khung giờ này"
      Ngược lại nếu choice == "5":
        In "Tạm biệt!"
        Thoát vòng lặp
      Ngược lại:
        In "Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5."
    Bắt ValueError as err:
      In "Lỗi: <err>"
Kết thúc
```

## 3. Trộn lần lượt: giải thuật, lưu đồ, chạy tay

### Giải thuật `merge_all(offices)`
1. Khởi tạo `merged = []`, `total_comparisons = 0`.
2. Duyệt từng `(name, parcels)` trong `offices` theo đúng thứ tự danh sách:
   - Gọi `merged, count = merge_two(merged, parcels)` (trong `merge_two` dùng `left[i][0] <= right[j][0]`, luôn trả về list mới).
   - Cộng dồn `total_comparisons += count`.
3. Trả về `(merged, total_comparisons)`.

### Lưu đồ

```mermaid
flowchart TD
    A[Bắt đầu: merged = rỗng, total = 0] --> B{Còn bưu cục tiếp theo?}
    B -- Không --> E[Trả về merged, total]
    B -- Có --> C[Lấy parcels của bưu cục tiếp theo]
    C --> D[merged, c = merge_two merged, parcels; total += c]
    D --> B
```

### Chạy tay trên 3 bưu cục mẫu
- Bưu cục 1 (Cầu Giấy): `[("07:10", "VP1001"), ("08:40", "VP1004"), ("10:05", "VP1007")]`
- Bưu cục 2 (Hà Đông): `[("07:10", "VP1002"), ("09:00", "VP1005")]`
- Bưu cục 3 (Long Biên): `[("06:55", "VP1003"), ("08:40", "VP1006"), ("11:30", "VP1008")]`

1. **Sau bưu cục 1 (`merge_two([], Cầu Giấy)`):**
   - Một bên rỗng → vòng `while` không chạy, chép thẳng qua `extend`.
   - Kết quả: `[VP1001(07:10), VP1004(08:40), VP1007(10:05)]`
   - Số phép so sánh bước này: **`0`** (tổng tích lũy: **`0`**).
2. **Sau bưu cục 2 (`merge_two(merged, Hà Đông)`):**
   - So `07:10 <= 07:10` (chọn `VP1001`), `08:40 > 07:10` (chọn `VP1002`), `08:40 <= 09:00` (chọn `VP1004`), `10:05 > 09:00` (chọn `VP1005`, hết Hà Đông → nối `VP1007`).
   - Kết quả: `[VP1001(07:10), VP1002(07:10), VP1004(08:40), VP1005(09:00), VP1007(10:05)]`
   - Số phép so sánh bước này: **`4`** (tổng tích lũy: **`4`**).
3. **Sau bưu cục 3 (`merge_two(merged, Long Biên)`):**
   - So `07:10 > 06:55` (`VP1003`), `07:10 <= 08:40` (`VP1001`), `07:10 <= 08:40` (`VP1002`), `08:40 <= 08:40` (`VP1004`), `09:00 > 08:40` (`VP1006`), `09:00 <= 11:30` (`VP1005`), `10:05 <= 11:30` (`VP1007`, hết `merged` → nối `VP1008`).
   - Kết quả: `[VP1003, VP1001, VP1002, VP1004, VP1006, VP1005, VP1007, VP1008]`
   - Số phép so sánh bước này: **`7`** (tổng tích lũy: **`4 + 7 = 11`**).

## 4. Quy định cùng giờ

Hai yếu tố phối hợp đảm bảo bưu phẩm cùng giờ của bưu cục đứng trước trong `offices` luôn đứng trước trong bảng kê chung:
1. **Thứ tự trộn trong `merge_all`:** các bưu cục đứng trước luôn nằm ở tham số `left` (`merged`), còn bưu cục đứng sau nằm ở tham số `right` (`parcels`).
2. **Dấu `<=` trong `merge_two` (`if left[i][0] <= right[j][0]:`):** khi hai bưu phẩm cùng giờ nhận (như `VP1001` của Cầu Giấy và `VP1002` của Hà Đông lúc `07:10`, hay `VP1004` của Cầu Giấy và `VP1006` của Long Biên lúc `08:40`), điều kiện `<=` luôn chọn phần tử bên `left` trước.

## 5. Chi phí khi có k bưu cục

Giả sử có `k` bưu cục, mỗi bưu cục có `m` bưu phẩm (tổng `N = k · m`):
- Khi trộn lần lượt:
  - Bước 1 sao chép `m` phần tử
  - Bước 2 trộn `m` với `m` → sao chép `2m` phần tử
  - Bước 3 trộn `2m` với `m` → sao chép `3m` phần tử
  - ...
  - Bước `k` trộn `(k - 1)m` với `m` → sao chép `k·m` phần tử
- **Tổng số lượt phần tử bị sao chép:**
  `m + 2m + 3m + ... + km = m · k(k + 1) / 2 ≈ k² · m / 2 = O(k · N)`.
  (Các bưu phẩm của bưu cục đầu tiên bị chép lại tới `k` lần!)
- **Cách trộn nhanh hơn (khi `k` lớn):**
  - **Trộn theo cặp phân đôi (divide & conquer / tournament tree):** ở mỗi vòng ghép đôi từng cặp bưu cục `(BC1+BC2), (BC3+BC4), ...` rồi lặp lại trên các danh sách kết quả. Số vòng chỉ là `⌈log₂ k⌉` và mỗi vòng chỉ duyệt/chép đúng `N = k · m` phần tử → giảm độ phức tạp từ `O(k² · m)` xuống **`O(k · m · log k) = O(N log k)`** (hoặc dùng Min-Heap kích thước `k` cũng đạt `O(N log k)`).
