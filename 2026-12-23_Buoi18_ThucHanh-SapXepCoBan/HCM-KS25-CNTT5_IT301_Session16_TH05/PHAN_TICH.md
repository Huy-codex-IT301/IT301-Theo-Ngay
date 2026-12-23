# Phân tích và thiết kế: xếp sản phẩm Điện Máy Xanh

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| 1. Xem sản phẩm theo giá (Menu phụ) | Chọn `"1"` (Selection), `"2"` (Bubble), `"3"` (Insertion) (`str`) | In danh sách mới xếp theo `(giá tăng dần, mã tăng dần)` theo dạng `MÃ \| Tên \| <giá> nghìn`, sau đó in `Số phép so sánh: <k>`. Không sửa danh sách gốc | Chọn ngoài `1–3`: `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 3.` |
| 2. Thêm sản phẩm | Mã (`str` dạng `DMX` + 3 chữ số), Tên (`str`), Giá (`str` nguyên `10–100000`) | Chuẩn hóa mã viết hoa, thêm vào cuối danh sách và in `Đã thêm <MÃ>` | Mã sai dạng (`DMX12`, `ABC123`, `DMX12A`, rỗng): `Lỗi: Mã phải có dạng DMX và 3 chữ số`; Mã trùng: `Lỗi: Mã đã có: <MÃ>`; Tên trống: `Lỗi: Tên sản phẩm không được để trống`; Giá ngoài `10–100000` hoặc số thập phân/chữ: `Lỗi: Giá phải là số nguyên từ 10 đến 100000`. Danh sách không đổi khi lỗi |
| 3. Đo thời gian ba thuật toán | Lựa chọn `"3"` (`str`) | Đo bằng `timeit` trên `n = 500, 1000, 2000` sản phẩm ngẫu nhiên (`random.Random(5)`, dựng ngoài phần bấm giờ) và in bảng `n \| selection (ms) \| bubble (ms) \| insertion (ms)` | — |
| 4. Thoát | Lựa chọn `"4"` (`str`) | In `Tạm biệt!` và kết thúc chương trình | Lựa chọn ngoài `1–4`: `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 4.` |

## 2. Luồng chương trình (cả menu phụ)

```text
Bắt đầu
  products <- make_products()
  Lặp vô hạn:
    Hiển thị menu chính (1-4)
    Đọc choice = input().strip()
    Trong khối try:
      Nếu choice == "1":
        Hiển thị menu phụ:
          1. Selection sort
          2. Bubble sort
          3. Insertion sort
        Đọc sub_choice = input().strip()
        Nếu sub_choice thuộc {"1", "2", "3"}:
          alg <- ALGORITHMS[int(sub_choice) - 1]
          ordered, comparisons <- sort_products(products, alg)
          In từng sản phẩm và "Số phép so sánh: <comparisons>"
        Ngược lại:
          In "Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 3."
      Ngược lại nếu choice == "2":
        Đọc code, name, price_text
        added_code <- add_product(products, code, name, price_text)
        In "Đã thêm <added_code>"
      Ngược lại nếu choice == "3":
        rows <- bench([500, 1000, 2000])
        In tiêu đề bảng và từng dòng kết quả (làm tròn 1 chữ số thập phân)
      Ngược lại nếu choice == "4":
        In "Tạm biệt!"
        Thoát vòng lặp
      Ngược lại:
        In "Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 4."
    Bắt ValueError as err:
      In "Lỗi: <err>"
Kết thúc
```

## 3. Chạy tay ba thuật toán trên 5 sản phẩm

Dữ liệu mẫu ban đầu (viết gọn theo `giá(mã)`):
`[1290(DMX104), 690(DMX101), 890(DMX107), 690(DMX102), 2190(DMX110)]`

### a) Selection sort
- `i = 0`: tìm nhỏ nhất trong `j = 1..4` (4 phép so sánh) → `min = 690(DMX101)`, đổi với vị trí 0 → `[690(101), 1290(104), 890(107), 690(102), 2190(110)]`
- `i = 1`: tìm nhỏ nhất trong `j = 2..4` (3 phép so sánh) → `min = 690(DMX102)`, đổi với vị trí 1 → `[690(101), 690(102), 890(107), 1290(104), 2190(110)]`
- `i = 2`: tìm nhỏ nhất trong `j = 3..4` (2 phép so sánh) → `min = 890(DMX107)`, giữ nguyên
- `i = 3`: tìm nhỏ nhất trong `j = 4..4` (1 phép so sánh) → `min = 1290(DMX104)`, giữ nguyên
- **Tổng số phép so sánh:** `4 + 3 + 2 + 1 = 10`.

### b) Bubble sort (có cờ dừng sớm)
- Lượt 1 (`j = 0..3`, 4 phép so sánh):
  - `(1290, 690/101)` đổi; `(1290, 890)` đổi; `(1290, 690/102)` đổi; `(1290, 2190)` giữ → `[690(101), 890(107), 690(102), 1290(104), 2190(110)]`, `swapped = True`
- Lượt 2 (`j = 0..2`, 3 phép so sánh):
  - `(690/101, 890)` giữ; `(890, 690/102)` đổi; `(890, 1290)` giữ → `[690(101), 690(102), 890(107), 1290(104), 2190(110)]`, `swapped = True`
- Lượt 3 (`j = 0..1`, 2 phép so sánh):
  - `(690/101, 690/102)` giữ; `(690/102, 890)` giữ → `swapped = False`, dừng sớm!
- **Tổng số phép so sánh:** `4 + 3 + 2 = 9`.

### c) Insertion sort
- `i = 1` (`690/101`): so với `1290` (`>`, dịch) → hết đoạn đầu (**1** phép so sánh) → `[690(101), 1290(104), 890(107), 690(102), 2190(110)]`
- `i = 2` (`890/107`): so với `1290` (`>`, dịch), so với `690/101` (`<=`, dừng) (**2** phép so sánh) → `[690(101), 890(107), 1290(104), 690(102), 2190(110)]`
- `i = 3` (`690/102`): so với `1290` (`>`, dịch), so với `890` (`>`, dịch), so với `690/101` (`<=`, dừng vì `"DMX101" < "DMX102"`) (**3** phép so sánh) → `[690(101), 690(102), 890(107), 1290(104), 2190(110)]`
- `i = 4` (`2190/110`): so với `1290` (`<=`, dừng) (**1** phép so sánh)
- **Tổng số phép so sánh:** `1 + 2 + 3 + 1 = 7`.

Kết quả cả 3 thuật toán giống nhau: `DMX101, DMX102, DMX107, DMX104, DMX110`; số phép so sánh tương ứng là **`10 / 9 / 7`**.

## 4. Bảng số đo trên máy của bạn

| n | selection (ms) | bubble (ms) | insertion (ms) |
|---|---|---|---|
| 500 | 14.8 | 33.1 | 14.1 |
| 1000 | 159.3 | 239.0 | 96.9 |
| 2000 | 733.5 | 943.8 | 166.4 |

Phiên bản Python, máy đo: `Python 3.13.15`, `Windows 11 (10.0.26300)`.

## 5. Nhận xét

- **Mức tăng thời gian khi `n` gấp đôi:** Về lý thuyết cả 3 thuật toán đều có độ phức tạp `O(n^2)` trên dữ liệu ngẫu nhiên nên khi `n` tăng gấp đôi, thời gian chạy tăng xấp xỉ **4 lần** (từ `n = 1000` lên `n = 2000`: Selection tăng ~4.6 lần, Bubble tăng ~3.95 lần; Insertion luôn nhanh nhất trong cả 3 vì trung bình chỉ so sánh một nửa đoạn đầu đã xếp và không cần hoán đổi liên tục như Bubble sort).
- **Vì sao số phép so sánh là thước đo tốt hơn thời gian thực tế để so sánh thuật toán:** Thời gian chạy (ms) phụ thuộc rất nhiều vào phần cứng CPU, phiên bản Python, hệ điều hành, và các tiến trình chạy nền tại thời điểm đo (nên cùng một chương trình chạy hai lần có thể ra kết quả chênh lệch). Ngược lại, **số phép so sánh** chỉ phụ thuộc vào bản thân thuật toán và kích thước/trạng thái dữ liệu đầu vào — hoàn toàn ổn định, khách quan và lặp lại chính xác trên mọi máy tính.
