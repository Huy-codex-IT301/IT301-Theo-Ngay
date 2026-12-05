# PHÂN TÍCH BÀI 3: HỆ THỐNG KIỂM TRA MÃ VẬN ĐƠN CỦA J&T EXPRESS

## 1. Phân tích Input / Output & Luồng chương trình

| Chức năng | Input | Output (trường hợp thường) | Xử lý các bẫy |
|---|---|---|---|
| **1. Kiểm tra mã vận đơn** (`check_menu`) | Menu phụ `1` (mã vận đơn) hoặc `2` (9 chữ số đầu) | `Mã <MÃ> hợp lệ.` / `Mã <MÃ> sai chữ số kiểm tra.` / `Mã đầy đủ: JT<10 số>` | Bẫy 1: làm sạch `jt 8402-1937-52` → `JT8402193752`; Bẫy 2: sai dạng → `Lỗi: Mã vận đơn phải gồm JT và 10 chữ số`; sai 9 chữ số → `Lỗi: Cần đúng 9 chữ số`; menu phụ sai → `Lựa chọn không hợp lệ.` |
| **2. Nhận đơn** (`receive`) | `parcels`, `code_text`, `name` | `Đã nhận <MÃ> cho <tên>. Có <n> đơn.` | Sai dạng / sai Luhn / mã đã nhận (`Mã <MÃ> đã được nhận`) / thiếu tên (`Người nhận không được để trống`) → ném `ValueError`, giữ nguyên danh sách |
| **3. Kiểm tra lô mã** (`invalid_codes`) | Chuỗi các mã cách nhau bởi `,` | `Hợp lệ <a>/<n> mã.` và (nếu có mã sai) `Mã sai: ...` | Bẫy 3: chuỗi rỗng / lô không có mã sai thì không in dòng `Mã sai`; giữ nguyên thứ tự gốc đã bỏ khoảng trắng hai đầu |
| **4. Xem đơn đã nhận** | `parcels` | Các dòng `<i>. <MÃ> \| <người nhận>` | Danh sách rỗng → `Chưa có đơn nào.` |
| **5. Thoát** | Chọn `5` | `Đã đóng ca nhận hàng. Tạm biệt!` | Menu chính sai → `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.` |

### Luồng chương trình (`main.py`)
```text
1. Khởi tạo danh sách mẫu: parcels ← make_parcels()
2. LẶP VÔ HẠN:
   a. In menu chính (show_menu) và đọc choice
   b. "1" → check_menu() | "2" → đọc mã & tên, gọi receive() trong try/except
      "3" → tách theo dấu phẩy, gọi invalid_codes(), in số hợp lệ và mã sai (nếu có)
      "4" → in danh sách parcels | "5" → in lời chào và dừng
      Khác → in thông báo lựa chọn không hợp lệ
```

---

## 2. Phân tích 3 hàm đệ quy (`clean`, `luhn_sum`, `invalid_codes`)

1. **`clean(text)`** *(không vòng lặp, không `replace()`)*:
   - *Trường hợp cơ sở:* `text == ""` → trả `""`.
   - *Bước đệ quy:* Xét `first = text[0]` và gọi `rest = clean(text[1:])`. Nếu `first` là `" "` hoặc `"-"` thì bỏ qua (trả `rest`), ngược lại trả `first.upper() + rest`.
   - *Lý do dừng:* Mỗi bước độ dài `text` giảm `1`, chắc chắn chạm `""` sau `len(text)` bước.

2. **`luhn_sum(digits, double)`**:
   - *Trường hợp cơ sở:* `digits == ""` → trả `0`.
   - *Bước đệ quy:* Lấy chữ số cuối `val = int(digits[-1])`; nếu `double` là `True` thì nhân đôi (nếu `> 9` thì trừ `9`); trả `val + luhn_sum(digits[:-1], not double)`.
   - *Lý do dừng:* Mỗi bước chuỗi `digits` mất đi 1 ký tự cuối, chắc chắn chạm `""` sau `len(digits)` bước (với mã vận đơn chỉ đúng `10` bước).

3. **`invalid_codes(codes)`**:
   - *Trường hợp cơ sở:* `codes == []` → trả `[]`.
   - *Bước đệ quy:* Lấy `raw = codes[0].strip()`, gọi `rest = invalid_codes(codes[1:])`. Nếu `normalize(raw)` hợp lệ và `is_valid(...)` đúng thì trả `rest`, ngược lại trả `[raw] + rest`.
   - *Lý do dừng:* Mỗi bước `len(codes)` giảm `1`, chắc chắn chạm `[]`.

---

## 3. Chạy tay `luhn_sum("8402193752", False)` từng tầng

| Tầng | `digits` | Chữ số cuối | `double` | Giá trị cộng |
|---:|---|---:|---|---:|
| 1 | `"8402193752"` | `2` | `False` | `2` |
| 2 | `"840219375"` | `5` | `True` | `5×2 = 10 → 10 - 9 = 1` |
| 3 | `"84021937"` | `7` | `False` | `7` |
| 4 | `"8402193"` | `3` | `True` | `3×2 = 6` |
| 5 | `"840219"` | `9` | `False` | `9` |
| 6 | `"84021"` | `1` | `True` | `1×2 = 2` |
| 7 | `"8402"` | `2` | `False` | `2` |
| 8 | `"840"` | `0` | `True` | `0×2 = 0` |
| 9 | `"84"` | `4` | `False` | `4` |
| 10 | `"8"` | `8` | `True` | `8×2 = 16 → 16 - 9 = 7` |
| 11 | `""` | *(cơ sở)* | `False` | `0` |

- **Tổng cộng chiều quay lên:** `2 + 1 + 7 + 6 + 9 + 2 + 2 + 0 + 4 + 7 + 0 = 40`. Vì `40 % 10 == 0` nên mã `JT8402193752` **hợp lệ**.

---

## 4. Chi phí sao chép ký tự của `clean(text)` khi dùng `text[1:]`
- Với chuỗi dài `n` ký tự, chuỗi trong Python là bất biến (`immutable`), nên mỗi lần cắt `text[1:]` tạo chuỗi mới sao chép lần lượt `n - 1`, `n - 2`, ..., `1`, `0` ký tự:
  $$\text{Tổng ký tự sao chép (cắt lát)} = (n - 1) + (n - 2) + \dots + 1 = \frac{n(n - 1)}{2}$$
- Ngoài ra phép nối `first.upper() + rest` ở chiều quay lên cũng sao chép tối đa thêm `n(n + 1) / 2` ký tự.
- **Độ phức tạp Big-O của `clean(text)`:** Thời gian **`O(n²)`**, bộ nhớ phụ **`O(n²)`** *(chấp nhận được với mã vận đơn dài ~12–20 ký tự, nhưng nếu xử lý văn bản dài hàng chục nghìn ký tự thì cần dùng vòng lặp + `"".join(...)` để đạt `O(n)`).*
