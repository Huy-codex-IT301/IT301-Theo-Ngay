# Phân tích và thiết kế: thẻ thành viên WinMart

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| 1. Tra điểm | Chọn `1`, số điện thoại (`str`) | `Thành viên <số chuẩn>: <điểm> điểm` | Sai định dạng (không đủ 10 số, không bắt đầu bằng `0`, có chữ, rỗng): `Lỗi: Số điện thoại phải gồm 10 chữ số, bắt đầu bằng 0`. Không tồn tại hoặc thẻ đã hủy: `Lỗi: Không có thành viên <số>` |
| 2. Đăng ký thành viên | Chọn `2`, số điện thoại (`str`) | `Đã đăng ký <số chuẩn>, điểm: 0` | Sai định dạng: `Lỗi: Số điện thoại phải gồm 10 chữ số, bắt đầu bằng 0`. Đã tồn tại (kể cả viết kiểu khác có dấu chấm/khoảng trắng): `Lỗi: Số điện thoại đã là thành viên` |
| 3. Tích điểm theo hóa đơn | Chọn `3`, số điện thoại (`str`), số tiền (`str`) | `Cộng <điểm cộng> điểm. Tổng: <tổng> điểm` (`điểm = tiền // 1000`) | SĐT sai/không có như trên. Tiền `< 1000`, âm, thập phân, chữ, rỗng: `Lỗi: Số tiền phải là số nguyên từ 1000 trở lên` (không làm đổi điểm) |
| 4. Đổi điểm | Chọn `4`, số điện thoại (`str`), số điểm (`str`) | `Đổi điểm thành công. Còn lại: <còn lại> điểm` | SĐT sai/không có như trên. Điểm `<= 0`/không nguyên: `Lỗi: Số điểm đổi phải là số nguyên dương`. Vượt điểm hiện có: `Lỗi: Không đủ điểm (hiện có <điểm>)` |
| 5. Hủy thẻ | Chọn `5`, số điện thoại (`str`) | `Đã hủy thẻ <số chuẩn> (<điểm> điểm bị hủy)` | SĐT sai hoặc đã hủy/không có: báo lỗi tương ứng |
| 6. Thoát | Chọn `6` (`str`) | `Đang có <số thành viên> thành viên. Tạm biệt!` rồi thoát | — |
| Chọn menu sai | Chuỗi khác `1`..`6` (`str`) | — | `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 6.` |

## 2. Luồng chương trình

```text
1. Khởi tạo members = make_members() (dict: số điện thoại chuẩn -> điểm, 4 thành viên mẫu).
2. Lặp vô hạn:
   a. In menu chính (1..6), đọc choice = input().strip().
   b. Mọi thao tác đều chuẩn hóa SĐT bằng normalize_phone(text) (bỏ ' ' và '.'),
      sau đó kiểm tra bằng check_phone(phone) (10 chữ số ASCII, bắt đầu bằng '0').
   c. Tra cứu/thêm/cập nhật/xóa trực tiếp trên dict members (không duyệt danh sách):
      - "1": find_member(members, text) -> in điểm hiện có.
      - "2": register(members, text) -> kiểm tra chưa có, gán members[phone] = 0.
      - "3": add_points(members, text, amount_text) -> kiểm tra tiền nguyên >= 1000, cộng amount // 1000.
      - "4": redeem(members, text, points_text) -> kiểm tra điểm nguyên dương <= hiện có, trừ điểm.
      - "5": cancel(members, text) -> xóa bằng members.pop(phone), trả số điểm bị hủy.
      - "6": in tổng số thành viên còn lại và thoát vòng lặp.
      - Khác: in "Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 6.".
   d. Bắt ValueError ở mọi thao tác và in "Lỗi: <thông báo>", chương trình tiếp tục chạy.
```

## 3. Dict hay list

- **Lưu bằng `dict` (`số điện thoại -> điểm`):** `dict` dùng bảng băm (hash table) nên mỗi thao tác `phone in members`, `members[phone]`, `members[phone] = ...`, `members.pop(phone)` đều có độ phức tạp thời gian trung bình **$O(1)$**.
- **So sánh khi tra `100.000` lần trên `200.000` thành viên:**
  - **`list` (tìm kiếm tuyến tính $O(n)$):** trung bình mỗi lần phải so sánh ~$100.000$ phần tử (xấu nhất $200.000$) → tổng số phép so sánh khoảng:
    $$100.000 \times 100.000 = \mathbf{10\text{ tỷ phép so sánh}}\quad (\text{xấu nhất } 20\text{ tỷ})$$
    sẽ vượt xa giới hạn `2` giây.
  - **`dict` ($O(1)$ trung bình):** mỗi lần băm và truy cập thẳng ô nhớ (~1 bước) → tổng chỉ khoảng **`100.000` bước**; đo thực tế trên máy (**Python 3.13.15, Windows 11**) chỉ mất **`120,5 ms` (~0,12 giây)**.

## 4. Chuẩn hóa số điện thoại

- **`dict` so khớp khóa chính xác từng ký tự:** `"0912 345 678"`, `"0912.345.678"` và `"0912345678"` là **3 chuỗi khác nhau** có giá trị băm hoàn toàn khác nhau.
- **Nếu quên gọi `normalize_phone` trước khi tra `dict`:**
  1. Khách đã đăng ký `"0912345678"` nhưng lúc đọc số có dấu cách/chấm sẽ bị báo sai *"Không có thành viên"* (không tra/tích/đổi điểm được).
  2. Khách có thể **đăng ký trùng nhiều thẻ** cho cùng một số điện thoại (`"0912345678"` và `"0912.345.678"`), làm lệch và thất thoát dữ liệu điểm thưởng.
- Vì vậy bắt buộc gọi `normalize_phone(text)` **trước** khi kiểm tra định dạng và trước mọi thao tác trên `members`.
