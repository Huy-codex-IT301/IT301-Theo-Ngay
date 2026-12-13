# Phân tích và thiết kế: công thức giá hậu tố

## 1. Input / Output

| Hàm | Đầu vào (kiểu dữ liệu) | Trả về khi hợp lệ | Lỗi / trả về trong các bẫy |
|---|---|---|---|
| `evaluate(formula)` | `formula` (`str`) — công thức hậu tố gồm các số nguyên và toán tử `+`, `-`, `*`, `/` cách nhau bằng khoảng trắng | Giá trị nguyên (`int`) của công thức (chia nguyên `//`) | Báo `ValueError`: `"Công thức rỗng"`, `"Thiếu số cho phép tính <op>"`, `"Thừa số, công thức chưa hoàn chỉnh"`, `"Chia cho 0"`, `"Ký hiệu không hợp lệ: <token>"` |
| `price_message(formula)` | `formula` (`str`) | Chuỗi `"Giá: <money(kq)>đ"` (ví dụ `"Giá: 225.000đ"`, `"Giá: -3.000đ"`) | Bắt `ValueError` từ `evaluate` và trả `"Lỗi công thức: <thông báo>"` |

## 2. Chạy tay `500000 500000 10 * 100 / -`

| Phần tử | Ngăn xếp sau phần tử |
|---|---|
| `500000` | `[500000]` |
| `500000` | `[500000, 500000]` |
| `10` | `[500000, 500000, 10]` |
| `*` (`500000 * 10 = 5000000`) | `[500000, 5000000]` |
| `100` | `[500000, 5000000, 100]` |
| `/` (`5000000 // 100 = 50000`) | `[500000, 50000]` |
| `-` (`500000 - 50000 = 450000`) | `[450000]` |

Kết quả cuối cùng: **`450000`** (`Giá: 450.000đ`).

## 3. Vị trí phát hiện từng loại lỗi

1. **Công thức rỗng (`"Công thức rỗng"`):** Ngay sau `tokens = formula.split()`, nếu `not tokens`.
2. **Thiếu số cho phép tính (`"Thiếu số cho phép tính <op>"`):** Trong vòng lặp duyệt `tokens`, khi gặp toán tử `+`, `-`, `*`, `/` mà `len(stack) < 2`.
3. **Chia cho 0 (`"Chia cho 0"`):** Trong nhánh toán tử `/` sau khi đã lấy `right = stack.pop()`, nếu `right == 0`.
4. **Ký hiệu không hợp lệ (`"Ký hiệu không hợp lệ: <token>"`):** Trong vòng lặp duyệt `tokens`, khi `token` không phải một trong 4 toán tử và cũng không phải số nguyên hợp lệ (như `x`, `12a`, `1.5`, `^`).
5. **Thừa số (`"Thừa số, công thức chưa hoàn chỉnh"`):** Sau khi duyệt xong toàn bộ `tokens`, nếu `len(stack) != 1` (còn dư từ 2 số trở lên trong ngăn xếp).

## 4. Thứ tự hai số

- Trong ký pháp hậu tố `a b op`, số đứng trước (`a`, toán hạng trái) được `push` vào ngăn xếp trước, còn số đứng sau (`b`, toán hạng phải) được `push` sau và nằm **trên đỉnh ngăn xếp**.
- Vì ngăn xếp hoạt động theo **LIFO** (*vào sau ra trước*), lần `pop()` thứ nhất luôn lấy ra **`right = b`**, lần `pop()` thứ hai mới lấy ra **`left = a`**.
- Nếu đảo ngược thứ tự (`right - left` hoặc `right // left`):
  - Với `+` và `*` (có tính giao hoán) thì kết quả không đổi.
  - Với `-` và `/` (không giao hoán) sẽ **sai hoàn toàn**: ví dụ `10 3 -` ra `3 - 10 = -7` thay vì `7`; `10 3 /` ra `3 // 10 = 0` thay vì `3`.

## 5. Đổi `(120000 - 15000) * 2` sang hậu tố

- Phép trừ trong ngoặc làm trước: `120000 15000 -` (= `105000`).
- Sau đó nhân với `2`: **`120000 15000 - 2 *`**.
- Kiểm tra bằng hàm `evaluate("120000 15000 - 2 *")`: trả về **`210000`** (`Giá: 210.000đ`), khớp đúng với `(120000 - 15000) * 2 = 210000`.

## 6. Bộ dữ liệu thử

| Công thức | Kết quả mong đợi | Kết quả chạy thật |
|---|---|---|
| `"10 3 -"` *(bẫy 1 — thứ tự toán hạng)* | `7` | `7` |
| `"   7   -2   * "` *(bẫy 2 — khoảng trắng thừa & số âm)* | `-14` | `-14` |
| `"120000 * 2"` *(bẫy 3 — thiếu số)* | `ValueError("Thiếu số cho phép tính *")` | `ValueError("Thiếu số cho phép tính *")` |
| `"120000 2 3 *"` *(bẫy 3 — thừa số)* | `ValueError("Thừa số, công thức chưa hoàn chỉnh")` | `ValueError("Thừa số, công thức chưa hoàn chỉnh")` |
| `"100000 0 /"` *(bẫy 4 — chia cho 0)* | `ValueError("Chia cho 0")` | `ValueError("Chia cho 0")` |
| `"120000 2 x"` *(bẫy 4 — ký hiệu lạ)* | `ValueError("Ký hiệu không hợp lệ: x")` | `ValueError("Ký hiệu không hợp lệ: x")` |
| `"1 " + "1 + " * 50000` *(bẫy 5 — 100.001 token, không đệ quy)* | `50001` | `50001` |

## 7. Độ phức tạp

Gọi $n$ là số phần tử (`token`) trong công thức:
- **Thời gian:** **$O(n)$** — duyệt qua từng token đúng 1 lần; mỗi token chỉ thực hiện một số hằng thao tác (`append`/`pop` cuối `list`, phép tính số học) tốn $O(1)$.
- **Bộ nhớ phụ:** **$O(n)$** — lưu danh sách `tokens` và ngăn xếp `stack`.
- **Chiều cao lớn nhất của ngăn xếp:**
  - Với công thức **hợp lệ** gồm $n$ token (gồm $\frac{n+1}{2}$ số và $\frac{n-1}{2}$ toán tử): khi toàn bộ các số xuất hiện trước toàn bộ các toán tử (ví dụ `1 1 1 ... + +`), chiều cao cực đại của ngăn xếp là **$\frac{n + 1}{2} = O(n)$**.
  - Với chuỗi đầu vào chỉ toàn số (chưa hoàn chỉnh), ngăn xếp có thể lên tới **$n$** phần tử.
