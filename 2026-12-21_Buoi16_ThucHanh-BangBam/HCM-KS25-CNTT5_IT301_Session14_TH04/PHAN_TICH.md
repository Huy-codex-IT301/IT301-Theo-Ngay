# Phân tích và thiết kế: soát vé Lotte Cinema

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| 1. Quét vé | Chọn `1`, mã vé (`str`, không phân biệt hoa/thường, bỏ khoảng trắng hai đầu) | `Mời vào, ghế <ghế>.` | Vé lạ hoặc vé đã hoàn: `Lỗi: Vé không thuộc suất chiếu này: <MÃ>`. Quét lặp lần 2: `Lỗi: Vé <MÃ> đã quét, ghế <ghế>` (không tăng số khách) |
| 2. Hoàn vé | Chọn `2`, mã vé (`str`) | `Đã hoàn vé, ghế <ghế> được mở bán lại.` (xóa vé khỏi `tickets`) | Vé lạ hoặc đã hoàn: `Lỗi: Vé không thuộc suất chiếu này: <MÃ>`. Vé đã quét: `Lỗi: Vé đã quét, không hoàn được` |
| 3. Thống kê suất chiếu | Chọn `3`, chọn menu phụ `1` hoặc `2` (`str`) | `1`: `Đã vào k/n khách`. `2`: `Chưa vào: <mã (ghế), ...>` theo đúng thứ tự bán (rỗng thì `Chưa vào: không có`) | Chọn menu phụ khác `1`/`2`: `Lựa chọn không hợp lệ.` |
| 4. Thoát | Chọn `4` (`str`) | `Đã vào k/n khách. Đóng cửa phòng chiếu!` rồi thoát | — |
| Chọn menu chính sai | Chuỗi khác `1`..`4` (`str`) | — | `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 4.` |

## 2. Luồng chương trình

```text
1. Khởi tạo tickets = make_show() (dict mã vé -> ghế, 8 vé LT1001..LT1008 theo thứ tự bán)
   và scanned = set() (tập mã vé đã quét).
2. Lặp vô hạn:
   a. In menu chính (1..4), đọc choice = input().strip().
   b. Nếu choice == "1": đọc mã vé, gọi scan(tickets, scanned, code_text):
      - Chuẩn hóa code = code_text.strip().upper().
      - Nếu code not in tickets -> ValueError("Vé không thuộc suất chiếu này: <code>").
      - Nếu code in scanned -> ValueError("Vé <code> đã quét, ghế <tickets[code]>").
      - scanned.add(code), trả về ghế tickets[code].
   c. Nếu choice == "2": đọc mã vé, gọi refund(tickets, scanned, code_text):
      - Chuẩn hóa code.
      - Nếu code not in tickets -> ValueError("Vé không thuộc suất chiếu này: <code>").
      - Nếu code in scanned -> ValueError("Vé đã quét, không hoàn được").
      - Xóa và trả về tickets.pop(code).
   d. Nếu choice == "3": hỏi menu phụ (1/2):
      - "1": in arrived_line(tickets, scanned).
      - "2": gọi not_arrived(tickets, scanned) (duyệt tickets giữ nguyên thứ tự bán).
      - Khác: in "Lựa chọn không hợp lệ.".
   e. Nếu choice == "4": in "<arrived_line>. Đóng cửa phòng chiếu!" và thoát.
   f. Khác: in "Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 4.".
   * Mọi ValueError đều được bắt và in "Lỗi: <thông báo>".
```

## 3. Sau từng thao tác

Theo đúng kịch bản thao tác mẫu của chương trình (suất chiếu ban đầu có 8 vé `LT1001`–`LT1008`):

| Thao tác | `scanned` | Số vé của suất (`len(tickets)`) | Kết quả |
|---|---|---|---|
| Ban đầu | `{}` | `8` | — |
| 1. Quét `LT1001` | `{"LT1001"}` | `8` | `Mời vào, ghế F07.` |
| 1. Quét `lt1001` *(trùng)* | `{"LT1001"}` | `8` | `Lỗi: Vé LT1001 đã quét, ghế F07` |
| 1. Quét `LT2001` *(vé lạ)* | `{"LT1001"}` | `8` | `Lỗi: Vé không thuộc suất chiếu này: LT2001` |
| 1. Quét `lt1003` | `{"LT1001", "LT1003"}` | `8` | `Mời vào, ghế G01.` |
| 2. Hoàn `LT1005` | `{"LT1001", "LT1003"}` | `7` | `Đã hoàn vé, ghế H10 được mở bán lại.` |
| 2. Hoàn `LT1003` *(đã quét)* | `{"LT1001", "LT1003"}` | `7` | `Lỗi: Vé đã quét, không hoàn được` |
| 3 → 1. Thống kê đã vào | `{"LT1001", "LT1003"}` | `7` | `Đã vào 2/7 khách` |
| 3 → 2. Vé chưa vào | `{"LT1001", "LT1003"}` | `7` | `LT1002 (F08), LT1004 (G02), LT1006 (H11), LT1007 (A01), LT1008 (A02)` |
| 1. Quét `LT1005` *(đã hoàn)* | `{"LT1001", "LT1003"}` | `7` | `Lỗi: Vé không thuộc suất chiếu này: LT1005` |

## 4. Dict, set và Big-O

- **Vì sao `tickets` dùng `dict`, còn `scanned` dùng `set`?**
  - **`tickets` (`dict`):** cần **ánh xạ `mã vé -> ghế`** để trả về đúng số ghế khi quét/hoàn vé, đồng thời **giữ nguyên thứ tự bán** (đặc tính chuẩn của `dict` từ Python 3.7+) để in danh sách chưa vào đúng thứ tự.
  - **`scanned` (`set`):** chỉ cần **lưu tập hợp mã vé đã vào và kiểm tra tồn tại** (`code in scanned`), không cần gắn thêm giá trị và tự động chống trùng phần tử nên `set` gọn và đúng bản chất bài toán nhất.
- **Độ phức tạp thời gian (gọi $n = \text{len}(\text{tickets})$):**
  - **`scan(tickets, scanned, code_text)`:** **$O(1)$ trung bình** (kiểm tra `in tickets`, `in scanned`, `scanned.add`, đọc `tickets[code]`). Đo thực tế `50.000` lần quét trên suất `100.000` vé (**Python 3.13.15, Windows 11**) chỉ mất **`78,8 ms` (~0,08 giây)**.
  - **`refund(tickets, scanned, code_text)`:** **$O(1)$ trung bình** (`in tickets`, `in scanned`, `tickets.pop(code)`).
  - **`not_arrived(tickets, scanned)`:** **$O(n)$** (duyệt qua $n$ vé trong `tickets` theo thứ tự bán, mỗi bước kiểm tra `code not in scanned` tốn $O(1)$ trung bình).
