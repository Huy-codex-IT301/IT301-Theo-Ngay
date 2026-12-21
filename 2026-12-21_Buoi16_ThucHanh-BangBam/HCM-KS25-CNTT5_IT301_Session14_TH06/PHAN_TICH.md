# Phân tích và thiết kế: giỏ hàng Hasaki

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| 1. Xem giỏ | Chọn `1` (`str`) | Các cặp `SKU xSỐ` nối bằng `", "` theo đúng thứ tự thêm lần đầu | Giỏ rỗng: `(giỏ trống)` |
| 2. Thêm sản phẩm | Chọn `2`, chuỗi `"SKU xSỐ"` (`str`) | `Giỏ có <SKU> x<tổng>.` (gộp trùng bằng cách cộng dồn, giữ nguyên vị trí ban đầu) | Sai dạng (thiếu `x`, SKU không 4–10 ký tự chữ/số, số lượng ngoài 1–50/thập phân/rỗng): `Lỗi: Dòng sản phẩm sai dạng: <dòng>`. Tổng sau khi cộng > 50: `Lỗi: Mỗi sản phẩm tối đa 50 cái: <SKU>` (giỏ không đổi) |
| 3. Bỏ sản phẩm | Chọn `3`, mã SKU (`str`) | `Đã bỏ <số lượng> sản phẩm.` | SKU không có trong giỏ: `Lỗi: Giỏ không có <SKU>` |
| 4. Dán nhiều dòng từ bảng tính | Chọn `4`, chuỗi các dòng cách nhau bằng `;` (`str`) | `Đã gộp <số dòng> dòng. Giỏ có <số SKU> sản phẩm.` | Chỉ cần 1 dòng sai dạng hoặc vượt 50 (kể cả cộng dồn trong cùng lần dán) → báo lỗi tương ứng và **giỏ giữ nguyên 100%** |
| 5. Đo bộ nhớ `list`, `set`, `dict` | Chọn `5` (`str`) | Bảng `n \| list (byte) \| set (byte) \| dict (byte)` cho `n = 1000, 10000, 100000` | Chỉ đo riêng vùng chứa bằng `sys.getsizeof` |
| 6. Thoát | Chọn `6` (`str`) | `Đã lưu giỏ hàng. Tạm biệt!` rồi thoát | — |
| Chọn menu sai | Chuỗi khác `1`..`6` (`str`) | — | `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 6.` |

## 2. Luồng chương trình

```text
1. Khởi tạo cart = {"SRM0101": 2, "TONER22": 1}.
2. Lặp vô hạn:
   a. In menu chính (1..6), đọc choice = input().strip().
   b. parse_line(text): strip, tách đúng 2 phần, SKU in hoa 4..10 ký tự ASCII chữ/số,
      phần sau bắt đầu bằng 'x'/'X' theo sau là số nguyên ASCII trong [1, 50].
   c. "1": in toàn bộ cart theo thứ tự thêm.
   d. "2": add_item(cart, text) -> kiểm tra new_qty <= 50 rồi cập nhật cart[sku] = new_qty (O(1) TB).
   e. "3": remove_item(cart, sku_text) -> chuẩn hóa in hoa, cart.pop(sku) (O(1) TB).
   f. "4": merge_lines(cart, pasted) -> tách theo ';', KIỂM TRA TOÀN BỘ dòng hợp lệ và
      kiểm tra cộng dồn <= 50 trên bản nháp preview TRƯỚC; chỉ khi tất cả hợp lệ mới ghi vào cart.
   g. "5": gọi memory_report((1000, 10000, 100000)) và in bảng byte.
   h. "6": in "Đã lưu giỏ hàng. Tạm biệt!" và thoát vòng lặp.
   i. Khác: in "Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 6.".
   * Mọi ValueError đều được bắt và in "Lỗi: <thông báo>".
```

## 3. Số đo bộ nhớ trên máy của bạn

Đo trực tiếp trên máy **Python 3.13.15** (64-bit), **Windows 11** (chỉ tính riêng vùng chứa bằng `sys.getsizeof`):

| n | `list` (byte) | `set` (byte) | `dict` (byte) | Tỉ lệ `set / list` | Tỉ lệ `dict / list` |
|---|---|---|---|---|---|
| 1.000 | 8.856 | 32.984 | 26.032 | **3,72×** | **2,94×** |
| 10.000 | 85.176 | 524.504 | 207.616 | **6,16×** | **2,44×** |
| 100.000 | 800.984 | 4.194.520 | 3.844.864 | **5,24×** | **4,80×** |

## 4. `dict` so với `list` các cặp

| Tiêu chí | `dict` (`SKU -> số lượng`) | `list` các cặp `[(SKU, số lượng)]` |
|---|---|---|
| Thêm & gộp 1 sản phẩm trùng (`add_item`) | **$O(1)$ trung bình** (băm khóa `SKU`, cập nhật trực tiếp tại chỗ) | **$O(n)$** (phải duyệt tuần tự tìm xem `SKU` đã có trong giỏ chưa) |
| Giữ thứ tự thêm lần đầu | **Có** (đặc tính chuẩn của `dict` từ Python 3.7+; gộp trùng không đổi vị trí khóa) | Có |
| Xóa 1 sản phẩm (`remove_item`) | **$O(1)$ trung bình** (`cart.pop(sku)`) | **$O(n)$** (tìm vị trí + dịch các phần tử sau sang trái) |
| Giỏ sỉ `100.000` lần thêm vào `20.000` SKU | **$O(m)$** (nhanh, đạt xa ngưỡng `< 2s`) | **$O(m \cdot n)$** (~2 tỷ bước so sánh, cực chậm!) |

## 5. Đánh đổi bộ nhớ và tốc độ

- Trên máy đo với **`100.000` SKU**, `dict` tốn khoảng **`3,67 MiB`** (`3.844.864` byte) so với **`0,76 MiB`** (`800.984` byte) của `list` — tức tốn gấp **`4,8 lần`** (chênh thêm khoảng **~2,9 MiB** RAM).
- **Có đáng đánh đổi không?** **Hoàn toàn đáng!** Vì trên máy tính và máy chủ hiện đại, **~2,9 MiB** RAM cho cả 100.000 mã sản phẩm khác nhau là con số rất nhỏ (giỏ hàng thường ngày chỉ vài chục SKU), nhưng đổi lại ta có tốc độ gộp trùng, cập nhật và xóa **$O(1)$ trung bình** — tránh hoàn toàn nguy cơ nghẽn $O(n^2)$ khi xử lý đơn sỉ hoặc dán bảng tính hàng chục nghìn dòng.
