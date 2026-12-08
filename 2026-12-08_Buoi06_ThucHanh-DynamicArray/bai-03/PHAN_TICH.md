# PHÂN TÍCH BÀI 3: HỆ THỐNG DỌN DANH SÁCH ĐƠN THUỐC ONLINE CỦA PHARMACITY

## 1. Phân tích Input / Output & Luồng chương trình

| Chức năng | Input | Output (trường hợp thường) | Xử lý các bẫy |
|---|---|---|---|
| **1. Xem danh sách đơn** (`show_orders`) | `orders` | `<i>. <mã> \| <trạng thái> \| <tiền>` và `Tổng: <n> đơn` | Rỗng → `Chưa có đơn nào.` |
| **2. Nhận đơn** (`add_order`) | `orders`, mã `PCxxxx`, số tiền | `Đã nhận <MÃ> (<tiền>).` | Sai mã (`PC12`) → `Lỗi: Mã đơn phải có dạng PC và 4 chữ số`; tiền `<= 0` → `Lỗi: Số tiền phải là số nguyên dương` |
| **3. Hủy đơn** (`cancel_order`) | `orders`, mã đơn | `Đã hủy <k> đơn.` (chuyển mọi đơn `"MOI"` trùng mã sang `"HUY"`) | Không có đơn `"MOI"` trùng mã → `Lỗi: Không có đơn <MÃ> đang chờ` |
| **4. Dọn danh sách** (`clean_menu`) | Menu phụ `1` (bỏ hủy), `2` (gộp trùng liền nhau), `3` (đảo ngược) | `Đã bỏ <k> đơn hủy. Còn <n> đơn.` / `Đã gộp <k> đơn trùng. Còn <n> đơn.` / `Đã đảo thứ tự danh sách.` | Bẫy 1 (giữ thứ tự đơn `"MOI"`); Bẫy 2 (`A, B, A` không gộp); Bẫy 3 (rỗng / 1 đơn không lỗi); Bẫy 4 (200.000 đơn < 2 giây); menu phụ sai → `Lựa chọn không hợp lệ.` |
| **5. Thoát** | Chọn `5` | `Đã chốt danh sách đơn. Tạm biệt!` | Menu chính sai → `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.` |

### Luồng chương trình (`main.py`)
```text
1. Khởi tạo orders ← make_orders() (9 đơn mẫu)
2. LẶP VÔ HẠN:
   a. In menu chính (show_menu) và đọc choice
   b. "1" → show_orders(orders) | "2" → add_order() | "3" → cancel_order()
      "4" → clean_menu(orders) | "5" → in lời chào và thoát
      Khác → in thông báo lựa chọn không hợp lệ
```

---

## 2. Chạy tay `compact(orders)` trên 9 đơn mẫu

Ban đầu: `[PC1001(MOI), PC1002(HUY), PC1003(MOI), PC1003(MOI), PC1004(HUY), PC1005(MOI), PC1005(MOI), PC1005(MOI), PC1006(MOI)]`.

| `read` | Đơn xét | `write` trước | Hành động | `write` sau | `assigns` tích lũy |
|---:|---|---:|---|---:|---:|
| 0 | `PC1001 (MOI)` | 0 | `read == write` → giữ nguyên | 1 | 0 |
| 1 | `PC1002 (HUY)` | 1 | Bỏ qua | 1 | 0 |
| 2 | `PC1003 (MOI)` | 1 | Hoán đổi ô `1` và `2` | 2 | 2 |
| 3 | `PC1003 (MOI)` | 2 | Hoán đổi ô `2` và `3` | 3 | 4 |
| 4 | `PC1004 (HUY)` | 3 | Bỏ qua | 3 | 4 |
| 5 | `PC1005 (MOI)` | 3 | Hoán đổi ô `3` và `5` | 4 | 6 |
| 6 | `PC1005 (MOI)` | 4 | Hoán đổi ô `4` và `6` | 5 | 8 |
| 7 | `PC1005 (MOI)` | 5 | Hoán đổi ô `5` và `7` | 6 | 10 |
| 8 | `PC1006 (MOI)` | 6 | Hoán đổi ô `6` và `8` | 7 | 12 |

- **Kết quả sau `compact`:** Trả về **`(7, 12)`**. 7 đơn đầu (`orders[:7]`) là toàn bộ đơn `"MOI"` giữ nguyên thứ tự gốc; 2 đơn cuối (`orders[7:]`) là `PC1002(HUY)` và `PC1004(HUY)`.

---

## 3. So sánh `remove` trong vòng lặp vs. Dồn tại chỗ (Two Pointers)

| Tiêu chí | Cách cũ (`remove` trong vòng lặp) | Cách mới (Dồn tại chỗ + `del orders[k:]`) |
|---|---|---|
| **Số phần tử bị dịch (200.000 đơn, 100.000 đơn hủy)** | Mỗi lần `remove` dịch ~`n/2` phần tử → tổng **~`10¹⁰` lượt dịch** | Mỗi phần tử xét đúng 1 lần, tối đa 1 lần đổi chỗ → **≤ `200.000` thao tác** |
| **Thời gian (Big-O)** | **`O(n²)`** (treo máy hàng phút) | **`O(n)`** (chạy xong trong **< 0,1 giây**) |
| **Bộ nhớ phụ (Big-O)** | `O(1)` | **`O(1)`** (sửa trực tiếp trên `orders`) |

- **Vì sao gọi đúng 1 lệnh `del orders[kept:]` ở cuối `drop_cancelled` lại nhanh (`O(1)` / không tốn dịch chuyển)?**
  Vì toàn bộ các đơn `"HUY"` đã được dồn hết ra **phần đuôi** của danh sách (`kept..n-1`). Cắt bỏ phần đuôi không có phần tử nào đứng sau cần phải kéo sang trái lấp chỗ trống, nên không gây dịch chuyển mảng và giữ nguyên tổng độ phức tạp **`O(n)`**!
