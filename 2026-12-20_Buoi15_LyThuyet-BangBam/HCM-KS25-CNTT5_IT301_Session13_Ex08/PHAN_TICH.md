# Phân tích lỗi: bộ nhớ đệm báo giá

## 1. Chạy tay kịch bản (mã hiện tại)

Trên mã cũ (`key = int(distance_km)`, không có loại xe):

| Lần hỏi | Khóa | Gọi dịch vụ? | `_cache` sau lần hỏi |
|---|---|---|---|
| `quote(5.2, "Bike")` | `5` | Có (lần 1) | `{5: 35400}` |
| `quote(5.2, "Car")` | `5` | **Không** *(trùng khóa `5`!)* | `{5: 35400}` *(trả sai giá Bike cho Car)* |
| `quote(5.8, "Bike")` | `5` | **Không** *(trùng khóa `5`!)* | `{5: 35400}` *(trả sai giá `5.2` cho `5.8`)* |
| `quote(5.24, "Bike")` | `5` | **Không** | `{5: 35400}` |

## 2. Khóa thiếu loại xe; vì sao không dùng `list`

- **`Car 5.2 km` trả nhầm giá `Bike`** vì khóa cũ chỉ là `int(distance_km)` = `5`, **thiếu thông tin loại xe (`vehicle`)**. Khi `Bike 5.2 km` đã lưu giá `35400` vào khóa `5`, lần hỏi `Car 5.2 km` trúng ngay khóa `5` và trả thẳng giá `Bike`.
- **Không thể dùng `list` `[distance, vehicle]` làm khóa `dict`** vì `list` là kiểu **khả biến (mutable)** nên không thể băm (`TypeError: unhashable type: 'list'`). Phải dùng **`tuple`** `(round(distance_km, 1), vehicle)` vì `tuple` là bất biến (immutable) và băm được.

## 3. `int` hay `round`

| Quãng đường | `int(distance_km)` | `round(distance_km, 1)` |
|---|---|---|
| `5.2` km | `5` | `5.2` |
| `5.24` km | `5` | `5.2` |
| `5.25` km | `5` | `5.2` *(làm tròn chẵn của Python 3)* |
| `5.8` km | `5` | `5.8` |

- Với **`int(distance_km)`**: cả 4 quãng đường `5.2`, `5.24`, `5.25`, `5.8` đều **đụng nhau ở khóa `5`** (lệch tới 0,8 km làm sai hẳn tiền cước).
- Với **`round(distance_km, 1)`**: `5.2`, `5.24`, `5.25` cùng làm tròn về `5.2` (cùng khóa `(5.2, vehicle)`), còn **`5.8` tách riêng** thành `(5.8, vehicle)`.

## 4. Gọi dịch vụ với quãng đường nào

- Nếu lưu khóa bằng `round(distance_km, 1)` nhưng lại gọi `self._service.price(distance_km, vehicle)` với **quãng đường gốc chưa làm tròn**, thì giá lưu trong `_cache` sẽ **phụ thuộc vào thứ tự hỏi đầu tiên**:
  - Hỏi `quote(5.2, "Bike")` trước, `quote(5.24, "Bike")` sau → cả hai cùng nhận **`35400đ`**.
  - Hỏi `quote(5.24, "Bike")` trước, `quote(5.2, "Bike")` sau → cả hai cùng nhận **`35500đ`** *(chênh 100đ dù cùng khóa `(5.2, "Bike")`!)*.
- Do đó bắt buộc phải gọi `self._service.price(rounded_km, vehicle)` với **quãng đường đã làm tròn** để kết quả nhất quán bất kể thứ tự truy vấn.

## 5. `clear` và `clear()`

- Trong Python, dòng `self._cache.clear` (thiếu cặp ngoặc tròn `()`) chỉ **tham chiếu tới đối tượng phương thức `clear`** rồi bỏ qua, **không hề gọi hàm** nên không báo lỗi nhưng `_cache` vẫn giữ nguyên toàn bộ giá cũ.
- **Cách sửa:** thêm dấu ngoặc tròn → **`self._cache.clear()`**.

## 6. Số lần gọi dịch vụ, thời gian tiết kiệm

- Trong kịch bản (`Bike 5.2`, `Car 5.2`, `Bike 5.8`, `Bike 5.24`, lặp `1.000` lần `Car 5.2`, rồi `surge = 1.5`, `reset()`, hỏi lại `Car 5.2`):
  - **Tổng số lần hỏi giá:** `4 + 1.000 + 1 = 1.005` lần.
  - **Số lần gọi dịch vụ sau khi sửa (có cache):** **`4` lần** (`3` lần trước `reset()` + `1` lần sau `reset()`).
  - **Số lần gọi nếu không có cache:** **`1.005` lần**.
  - **Số lần tiết kiệm được:** `1.005 - 4 = 1.001` lần.
  - **Thời gian tiết kiệm được (với `300 ms/lần`):** $1.001 \times 0,3\text{ s} = \mathbf{300,3\text{ giây}}$ (~**5 phút**).

## 7. Kích thước bộ nhớ đệm

- Với quãng đường từ `0.1` đến `50.0` km (bước `0.1` km có `500` giá trị) và `2` loại xe (`Bike`, `Car`), số khóa tối đa trong bộ nhớ đệm là:
  $$500 \times 2 = \mathbf{1.000\text{ khóa}}$$
  *(rất nhỏ, chỉ vài chục KiB trong RAM — không đáng lo về bộ nhớ khi quãng đường bị giới hạn).*
- **Khi nào cache KHÔNG đáng dùng:** khi khóa quá đa dạng/ít lặp lại (hit rate thấp, ví dụ mỗi truy vấn là tọa độ GPS thực chính xác tới từng mét hoặc có timestamp), hoặc dữ liệu thay đổi liên tục khiến phải `reset()` liên tục mà không kịp tận dụng lại kết quả cũ.

## 8. Bộ dữ liệu thử

| Dữ liệu | Kết quả mong đợi | Sau khi sửa |
|---|---|---|
| `quote(5.2, "Bike")`, `quote(5.2, "Car")` | `35400`, `90700` (khóa tách theo loại xe) | Đạt (`35400`, `90700`) |
| `quote(5.8, "Bike")`, `quote(5.24, "Bike")` | `37900`, `35400`, `service.calls == 2` | Đạt |
| Đổi `surge = 1.5` rồi gọi `reset()` và hỏi `Car 5.2` | `size()` về `0` sau `reset()`, giá mới `136100` | Đạt |
| Đổi `surge = 1.5` **không** gọi `reset()` và hỏi `Car 5.2` | Vẫn trả giá cũ trong cache (`90700`) | Đạt |
| Hỏi lặp `1.000` lần cùng `(3.0, "Car")` và `(3.0, "Bike")` | `service.calls == 2`, `cache.size() == 2` | Đạt |
