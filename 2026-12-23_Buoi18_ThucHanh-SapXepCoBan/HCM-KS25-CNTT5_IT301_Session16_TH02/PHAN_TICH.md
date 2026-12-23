# Phân tích và thiết kế: lô thuốc Pharmacity

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| 1. Xem lô theo hạn dùng | Lựa chọn `"1"` (`str`) | Danh sách lô xếp theo `(hạn dùng tăng dần, mã lô tăng dần)` theo dạng `MÃ \| Tên thuốc \| YYYY-MM-DD`, không làm thay đổi danh sách gốc | Nếu kho trống in `Kho trống` |
| 2. Nhập lô mới | Mã lô (`str`), Tên thuốc (`str`), Hạn dùng `YYYY-MM-DD` (`str`) | Chuẩn hóa mã lô viết hoa, bỏ khoảng trắng, thêm vào cuối kho và in `Đã nhập lô <MÃ>` | Mã trống: `Lỗi: Mã lô không được để trống`; Mã trùng (kể cả khác hoa/thường như `l02` và `L02`): `Lỗi: Mã lô đã có: <MÃ>`; Tên trống: `Lỗi: Tên thuốc không được để trống`; Ngày sai định dạng/miền (`2027-1-10`, `10/01/2027`, tháng 13, ngày 32, năm 2019, chữ, rỗng): `Lỗi: Ngày phải có dạng YYYY-MM-DD hợp lệ`. Kho không thay đổi khi có lỗi |
| 3. Xuất lô hết hạn trước | Lựa chọn `"3"` (`str`) | Xóa khỏi kho lô có `(hạn dùng, mã lô)` nhỏ nhất và in `Xuất lô <MÃ> (<Tên thuốc>, hạn <YYYY-MM-DD>)` | Kho trống: `Lỗi: Kho trống` |
| 4. Lô đã hết hạn tính đến ngày | Ngày kiểm tra `YYYY-MM-DD` (`str`) | In các lô có `hạn dùng < ngày kiểm tra`, xếp theo hạn dùng tăng dần (cùng hạn theo mã). Lô hết hạn đúng ngày kiểm tra **chưa** tính là hết hạn | Ngày sai định dạng: `Lỗi: Ngày phải có dạng YYYY-MM-DD hợp lệ`; Không có lô nào hết hạn: `Không có lô hết hạn` |
| 5. Thoát | Lựa chọn `"5"` (`str`) | In `Còn <k> lô trong kho. Tạm biệt!` và kết thúc vòng lặp | Nhập lựa chọn ngoài `1–5`: `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.` |

## 2. Luồng chương trình

```text
Bắt đầu
  lots <- make_lots()
  Lặp vô hạn:
    Hiển thị menu (1-5)
    Đọc choice = input().strip()
    Trong khối try:
      Nếu choice == "1":
        ordered <- sort_by_expiry(lots)
        In ordered (hoặc "Kho trống")
      Ngược lại nếu choice == "2":
        Đọc code, drug, date_text
        added_code <- add_lot(lots, code, drug, date_text)
        In "Đã nhập lô <added_code>"
      Ngược lại nếu choice == "3":
        sold_lot <- next_to_sell(lots)
        In "Xuất lô <mã> (<tên>, hạn <ngày>)"
      Ngược lại nếu choice == "4":
        Đọc today_text
        expired_lots <- expired(lots, today_text)
        Nếu expired_lots không rỗng thì in từng lô, ngược lại in "Không có lô hết hạn"
      Ngược lại nếu choice == "5":
        In "Còn <len(lots)> lô trong kho. Tạm biệt!"
        Thoát vòng lặp
      Ngược lại:
        In "Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5."
    Bắt ValueError as err:
      In "Lỗi: <err>"
Kết thúc
```

## 3. So sánh ngày dạng chuỗi

Khi so sánh hai chuỗi trong Python, phép so sánh thực hiện **từng ký tự từ trái sang phải** theo thứ tự từ điển (ASCII).

- Với định dạng **`YYYY-MM-DD`** (luôn đủ 4 chữ số năm, 2 chữ số tháng, 2 chữ số ngày, có số `0` đệm ở đầu): thứ tự các thành phần từ trái sang phải trùng khớp với độ ưu tiên của thời gian (`năm` -> `tháng` -> `ngày`). Do đó so sánh chuỗi cho kết quả **đúng tuyệt đối** theo trình tự thời gian.
- Với định dạng **`DD/MM/YYYY`**: ký tự ngày đứng đầu nên chuỗi sẽ so ngày trước khi so tháng và năm, dẫn đến sai thứ tự thời gian.

**Ví dụ minh họa:**
So sánh ngày `15 tháng 03 năm 2026` và ngày `01 tháng 12 năm 2026`:
- Dạng `DD/MM/YYYY`: `"01/12/2026" < "15/03/2026"` là `True` (vì `'0' < '1'`) → **Sai**, vì tháng 12 phải sau tháng 3.
- Dạng `YYYY-MM-DD`: `"2026-03-15" < "2026-12-01"` là `True` (năm bằng nhau `"2026"`, so đến tháng `"03" < "12"`) → **Đúng**.

## 4. Insertion sort: giải thuật, lưu đồ, số phép so sánh

### Giải thuật từng bước
1. Tạo bản chép `result = [lot[:] for lot in lots]` để không làm thay đổi danh sách gốc `lots`.
2. Duyệt chỉ số `i` từ `1` đến `len(result) - 1`:
   - Lưu `current = result[i]` và khóa so sánh `current_key = (current[2], current[0])`.
   - Đặt `j = i - 1`.
   - Trong khi `j >= 0` và `(result[j][2], result[j][0]) > current_key`:
     - Dịch `result[j]` sang phải: `result[j + 1] = result[j]`.
     - Giảm `j = j - 1`.
   - Chèn `current` vào vị trí `result[j + 1]`.
3. Trả về `result`.

### Lưu đồ

```mermaid
flowchart TD
    A[Bắt đầu: result = bản chép lots] --> B[i = 1]
    B --> C{i < len result?}
    C -- Không --> H[Trả về result]
    C -- Có --> D[current = result i; j = i - 1]
    D --> E{j >= 0 và key j > key current?}
    E -- Có --> F[result j+1 = result j; j = j - 1]
    F --> E
    E -- Không --> G[result j+1 = current; i = i + 1]
    G --> C
```

### Số phép so sánh theo các trường hợp

| Trường hợp dữ liệu (n lô) | Số phép so sánh | Độ phức tạp | Giải thích |
|---|---|---|---|
| **Đã xếp sẵn** | `n - 1` | `O(n)` | Mỗi vòng `i` chỉ so 1 lần với phần tử đứng ngay trước rồi dừng vòng `while` ngay |
| **Gần xếp xong (Bẫy 5: 3.000 lô đã xếp + 1 lô lệch ở cuối)** | Khoảng `2999 + 2999 = 5998` (~`2n`) | `O(n)` | 2.999 phần tử đầu mỗi phần tử chỉ tốn 1 phép so sánh; riêng lô lệch cuối cùng dịch về gần đầu tốn tối đa ~3.000 phép so sánh → chạy xong trong vài mili-giây (nhanh hơn rất nhiều so với giới hạn 1 giây) |
| **Xếp ngược hoàn toàn** | `n(n - 1) / 2` | `O(n^2)` | Phần tử thứ `i` phải so sánh và dịch qua toàn bộ `i` phần tử đứng trước |
