# Phân tích và thiết kế: danh sách chờ nâng hạng Vietnam Airlines

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| 1. Xem danh sách ưu tiên | Lựa chọn `"1"` (`str`) | In danh sách mới xếp ưu tiên theo dạng `k. <MÃ> <Tên> \| <Hạng> \| <điểm> điểm \| <HH:MM>` (không sửa danh sách chờ gốc) | — |
| 2. Thêm hành khách chờ | Mã (`str` `VN`+4 số), Tên (`str`), Hạng thẻ (`str`), Điểm (`str` nguyên `0..10000000`), Giờ check-in `HH:MM` (`str`) | Chuẩn hóa mã viết hoa & tên hạng chuẩn trong `TIERS`, thêm vào cuối danh sách chờ và in `Đã thêm <MÃ>` | Kiểm tra đúng thứ tự 6 lỗi: (1) Mã sai dạng: `Lỗi: Mã hành khách phải có dạng VN và 4 chữ số`; (2) Trùng mã: `Lỗi: Hành khách đã trong danh sách chờ: <MÃ>`; (3) Tên trống: `Lỗi: Tên hành khách không được để trống`; (4) Hạng sai: `Lỗi: Hạng thẻ phải là một trong: Bạch kim, Vàng, Titan, Bạc, Thường`; (5) Điểm sai: `Lỗi: Điểm tích lũy phải là số nguyên từ 0 đến 10000000`; (6) Giờ sai (`24:00`, chữ...): `Lỗi: Giờ check-in phải có dạng HH:MM` |
| 3. Cấp ghế Thương gia | Số ghế `k` (`str`, nguyên từ `1` đến `n`) | Xóa `k` người ưu tiên nhất khỏi danh sách chờ (người còn lại giữ nguyên thứ tự đăng ký), in `Được nâng hạng:`, danh sách `k` người được cấp, và `Còn <m> hành khách chờ` | Danh sách chờ trống: `Lỗi: Danh sách chờ đang trống`; `k` ngoài `1..n` hoặc không phải số nguyên: `Lỗi: Số ghế phải từ 1 đến <n>` |
| 4. Thoát | Lựa chọn `"4"` (`str`) | In `Tạm biệt!` và kết thúc | Chọn ngoài `1–4`: `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 4.` |

## 2. Luồng chương trình

```text
Bắt đầu
  waitlist <- make_waitlist()
  Lặp vô hạn:
    Hiển thị menu (1-4)
    Đọc choice = input().strip()
    Trong khối try:
      Nếu choice == "1":
        show_rows(priority_list(waitlist))
      Ngược lại nếu choice == "2":
        Đọc code, name, tier_text, points_text, time_text
        added_code <- add_passenger(waitlist, code, name, tier_text, points_text, time_text)
        In "Đã thêm <added_code>"
      Ngược lại nếu choice == "3":
        Đọc seats_text
        upgraded <- upgrade(waitlist, seats_text)
        In "Được nâng hạng:"
        show_rows(upgraded)
        In "Còn <len(waitlist)> hành khách chờ"
      Ngược lại nếu choice == "4":
        In "Tạm biệt!"
        Thoát vòng lặp
      Ngược lại:
        In "Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 4."
    Bắt ValueError as err:
      In "Lỗi: <err>"
Kết thúc
```

## 3. Khóa tuple, chạy tay

### Khóa tuple của `priority_list(waitlist)`
```python
sorted(waitlist, key=lambda p: (TIER_RANK[p[2]], -p[3], p[4], p[0]))
```
Python so sánh hai tuple **từ trái sang phải** theo thứ tự tăng dần:
1. `TIER_RANK[p[2]]`: số thứ tự hạng thẻ (`Bạch kim=0, Vàng=1, Titan=2, Bạc=3, Thường=4`) → số nhỏ hơn (hạng cao hơn) đứng trước.
2. `-p[3]`: đổi dấu điểm tích lũy → điểm càng cao thì `-p[3]` càng nhỏ, đứng trước.
3. `p[4]`: giờ check-in dạng `HH:MM` → giờ sớm hơn đứng trước.
4. `p[0]`: mã hành khách `VNxxxx` → mã nhỏ hơn đứng trước khi cả 3 tiêu chí trên đều bằng nhau.

### Chạy tay trên 7 hành khách mẫu

| Hành khách | Khóa `(TIER_RANK, -điểm, giờ, mã)` | Thứ tự sau khi xếp |
|---|---|---|
| `VN1003` Chi (Bạch kim, 150000, 07:20) | `(0, -150000, "07:20", "VN1003")` | **1** |
| `VN1007` Khánh (Vàng, 120000, 07:05) | `(1, -120000, "07:05", "VN1007")` | **2** |
| `VN1004` Dũng (Vàng, 88000, 06:30) | `(1, -88000, "06:30", "VN1004")` | **3** *(cùng Vàng, 88000 với Bình, nhưng `06:30 < 06:55`)* |
| `VN1002` Bình (Vàng, 88000, 06:55) | `(1, -88000, "06:55", "VN1002")` | **4** |
| `VN1005` Giang (Titan, 61000, 06:10) | `(2, -61000, "06:10", "VN1005")` | **5** |
| `VN1001` An (Bạc, 52000, 06:40) | `(3, -52000, "06:40", "VN1001")` | **6** |
| `VN1006` Hà (Thường, 0, 06:05) | `(4, 0, "06:05", "VN1006")` | **7** |

Thứ tự kết quả: `VN1003 → VN1007 → VN1004 → VN1002 → VN1005 → VN1001 → VN1006`.

## 4. Hai cách làm sai và kết quả sai

1. **So chuỗi tên hạng thẻ trực tiếp (`p[2]` thay vì `TIER_RANK[p[2]]`):**
   - Theo bảng chữ cái/Unicode tiếng Việt: `"Bạc" < "Bạch kim" < "Thường" < "Titan" < "Vàng"`.
   - Khi xếp tăng dần, **`VN1001` (Bạc)** lại đứng trước **`VN1003` (Bạch kim)**, còn **`VN1006` (Thường)** lại đứng trước cả **Titan** và **Vàng** → hoàn toàn sai thứ tự ưu tiên nghiệp vụ!
2. **Dùng khóa `(TIER_RANK[p[2]], p[3], p[4], p[0])` kèm `reverse=True`:**
   - `reverse=True` đảo ngược **toàn bộ 4 thành phần** của tuple:
     - Hạng thẻ bị đảo ngược (`Thường` lên đầu, `Bạch kim` xuống cuối).
     - Ngay cả nếu đảo riêng `TIER_RANK` thành số lớn cho Bạch kim, khi cùng hạng `Vàng` và cùng `88000` điểm, `reverse=True` vẫn đảo luôn giờ check-in thành giảm dần → **`VN1002` Bình (`06:55`)** đứng trước **`VN1004` Dũng (`06:30`)**, sai yêu cầu *check-in sớm trước*!

## 5. Big-O

Gọi `n` là số hành khách trong `waitlist`:
- **Tra cứu `TIER_RANK[p[2]]`:** dùng `dict` (bảng băm) nên tốn **`O(1)`** trung bình cho mỗi hành khách (không cần duyệt tìm tuyến tính trong `TIERS`).
- **`priority_list(waitlist)`:** gọi một lần `sorted()` (Timsort) với hàm khóa `O(1)` cho mỗi phần tử → thời gian **`O(n log n)`**, bộ nhớ phụ **`O(n)`** (trên 30.000 hành khách chạy xong dưới 0,1 giây).
- **`upgrade(waitlist, seats_text)`:** gọi `priority_list` mất `O(n log n)`, tạo `set` các mã được chọn `O(k)`, lọc giữ nguyên thứ tự các hành khách còn lại `O(n)` → tổng thời gian **`O(n log n)`**, bộ nhớ phụ **`O(n)`**.
