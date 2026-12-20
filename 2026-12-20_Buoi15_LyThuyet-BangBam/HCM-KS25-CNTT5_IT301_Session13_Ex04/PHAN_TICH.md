# Phân tích lỗi: bảng tài xế tự mở rộng

## 1. Chạy tay kịch bản (mã hiện tại)

Trên mã cũ (`load_factor` dùng `//`, điều kiện `>= 0.75`, và `_resize` gọi `self.put`):

| Lệnh `put` | `_size` | `_capacity` | `load_factor()` | Gọi `_resize`? |
|---|---|---|---|---|
| put 1 (`TX1001`) | 1 | 8 | 0 | Không |
| put 2 (`TX1002`) | 2 | 8 | 0 | Không |
| put 3 (`TX1003`) | 3 | 8 | 0 | Không |
| put 4 (`TX1004`) | 4 | 8 | 0 | Không |
| put 5 (`TX1005`) | 5 | 8 | 0 | Không |
| put 6 (`TX1006`) | 6 | 8 | 0 | Không |
| put 7 (`TX1007`) | 7 | 8 | 0 | Không |
| put 8 (`TX1008`) | **24** | **32** | 0 | **Có (2 lần lồng nhau: `8→16` rồi `16→32`)** |
| put 9 (`TX1009`) | 25 | 32 | 0 | Không |
| put 10 (`TX1010`) | 26 | 32 | 0 | Không |
| put 11 (`TX1011`) | 27 | 32 | 0 | Không |
| put 12 (`TX1012`) | 28 | 32 | 0 | Không |
| put 13 (`TX1013`) | **29** | 32 | 0 | Không |

## 2. Phép chia trong `load_factor` và lần mở rộng đầu

- Trong mã cũ, `self._size // self._capacity` dùng **phép chia lấy phần nguyên (`//`)**.
- Với mọi `0 <= _size < _capacity`, kết quả luôn bằng **`0`**; chỉ khi `_size == _capacity` mới bằng **`1`**. Vì vậy trên kịch bản này `load_factor()` chỉ trả về `0` hoặc `1`.
- Do đó, dù điều kiện viết `>= 0.75`, bảng cũng **chỉ kích hoạt `_resize()` lần đầu ở tài xế thứ 8** (khi `8 // 8 == 1 >= 0.75`), chứ không phải ở tài xế thứ 6 hay thứ 7.

## 3. `put` bên trong `_resize`

- Khi `_resize()` gọi lại `self.put(pair[0], pair[1])` cho từng cặp cũ, vì bảng mới đang rỗng nên mỗi cặp đều được coi là khóa mới và làm **`self._size += 1` thêm một lần nữa** → `_size` bị cộng dồn sai (sau 13 tài xế thành `29`, sau 1.000 tài xế thành `2.024`).
- Chuỗi gọi lồng nhau ngay tại lần `put` tài xế thứ 8:

```text
put("TX1008")  [_size: 7→8, 8//8=1 >= 0.75]
  └─ _resize()  [_capacity: 8→16, tạo 16 ô mới]
       └─ gọi self.put() lần lượt cho 8 cặp cũ  [_size: 8→9→...→16]
            └─ tới cặp thứ 8: 16//16=1 >= 0.75  → gọi _resize() LỒNG NHAU!
                 └─ _resize()  [_capacity: 16→32, tạo 32 ô mới]
                      └─ gọi self.put() cho 8 cặp cũ  [_size: 16→17→...→24]
```

- Vì vậy chỉ sau **8 tài xế**, `_size` đã nhảy lên **`24`** và `_capacity` nhảy lên **`32`**.

## 4. Chỉ sửa phép chia thì còn lỗi gì

Nếu chỉ đổi `//` sang `/` trong `load_factor()`, giữ nguyên `>= 0.75` và `_resize` vẫn gọi `self.put()`, kết quả chạy kịch bản là:

- Sau 6 tài xế: **32 ô, size 18**, hệ số tải `0.5625`
- Sau 7 tài xế: **32 ô, size 19**, hệ số tải `0.59375`
- Sau 13 tài xế: **64 ô, size 37**, hệ số tải `0.578125`

Còn **2 lỗi**: (1) `_resize()` vẫn gọi `put()` làm phình `_size` sai (18 thay vì 6, 37 thay vì 13) và gây `_resize` lồng nhau; (2) điều kiện `>= 0.75` làm mở rộng sớm ngay ở tài xế thứ 6 (`6/8 = 0.75`).

## 5. `> 0.75` hay `>= 0.75`

- Đề yêu cầu *"lớn hơn 0,75"*, tức `load_factor() > 0.75`.
- Với bảng 8 ô ban đầu:
  - Dùng **`>= 0.75`**: mở rộng sớm ngay ở **tài xế thứ 6** (`6 / 8 = 0.75`).
  - Dùng **`> 0.75`**: giữ nguyên 8 ô ở tài xế thứ 6, chỉ mở rộng ở **tài xế thứ 7** (`7 / 8 = 0.875`).
- Thử chạy với **1.000 tài xế**: cả `>` và `>=` đều mở rộng **8 lần** và kết thúc với cùng số ô cuối là **`2.048` ô**, chỉ lệch nhau 1 tài xế ở mỗi mốc mở rộng:
  - `> 0.75`: mở rộng tại các tài xế thứ `[7, 13, 25, 49, 97, 193, 385, 769]`.
  - `>= 0.75`: mở rộng tại các tài xế thứ `[6, 12, 24, 48, 96, 192, 384, 768]`.

## 6. Số lần mở rộng và số cặp băm lại với 100 tài xế

Sau khi sửa đúng, khi thêm 100 tài xế vào bảng ban đầu `8` ô (`> 0.75`):
- Số lần mở rộng: **5 lần** (dung lượng cuối là **`256` ô**).
- Các mốc tài xế kích hoạt mở rộng:
  1. Tài xế thứ **7** (`8 → 16` ô): băm lại `7` cặp.
  2. Tài xế thứ **13** (`16 → 32` ô): băm lại `13` cặp.
  3. Tài xế thứ **25** (`32 → 64` ô): băm lại `25` cặp.
  4. Tài xế thứ **49** (`64 → 128` ô): băm lại `49` cặp.
  5. Tài xế thứ **97** (`128 → 256` ô): băm lại `97` cặp.
- Tổng số cặp được băm lại: $7 + 13 + 25 + 49 + 97 = \mathbf{191}$ **cặp**.

## 7. Gấp đôi hay cộng thêm 8 ô

Với **1.000 tài xế** (từ bảng ban đầu `8` ô, ngưỡng `> 0.75`):
- **Gấp đôi (`*= 2`):** chỉ mở rộng **8 lần** (lên `2.048` ô), tổng số cặp băm lại nhỏ ($7 + 13 + 25 + 49 + 97 + 193 + 385 + 769 = 1.538 = O(n)$) → chi phí thêm mỗi tài xế là **$O(1)$ khấu hao**.
- **Cộng thêm cố định `+ 8` ô:** phải mở rộng tới **166 lần** (lên `1.336` ô), tổng số cặp băm lại lên tới **`83.332` cặp** ($O(n^2)$) vì mỗi lần mở rộng lại băm lại toàn bộ số tài xế hiện có → rất chậm khi dữ liệu lớn.

## 8. Bộ dữ liệu thử

| Dữ liệu | Kết quả mong đợi | Sau khi sửa |
|---|---|---|
| Thêm 6 tài xế | `_capacity == 8`, `size() == 6`, `load_factor() == 0.75` | Đạt (`8`, `6`, `0.75`) |
| Thêm 7 tài xế | `_capacity == 16`, `size() == 7`, `load_factor() == 0.4375` | Đạt (`16`, `7`, `0.4375`) |
| Cập nhật tên 1 tài xế 20 lần (khi có 6 tài xế) | `_capacity == 8`, `size() == 6`, tên mới được lưu | Đạt |
| Thêm 100 tài xế | `_capacity == 256`, `size() == 100`, 100/100 cặp nằm đúng ô `_index(key)` | Đạt |
| Tra cứu mã không tồn tại (`get("TX9999")`) | Trả về `None` (hoặc giá trị `default`) | Đạt |
