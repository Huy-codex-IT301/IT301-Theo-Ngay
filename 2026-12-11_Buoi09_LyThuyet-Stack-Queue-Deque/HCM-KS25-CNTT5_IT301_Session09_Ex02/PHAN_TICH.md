# Phân tích lỗi: kiểm tra dấu ngoặc trong mẫu tin nhắn

## 1. `matches` của mã hiện tại; viết lại

- Trong mã hiện tại: `return open_ch in "([{" and close_ch in ")]}"`.
- Với `matches("{", "]")`: `"{"` nằm trong `"([{"` (`True`) và `"]"` nằm trong `")]}"` (`True`), nên hàm trả về **`True`** dù `{` và `]` **không phải cùng một cặp**.
- Viết lại để chỉ 3 cặp đúng `()`, `[]`, `{}` trả về `True`:

```python
def matches(open_ch, close_ch):
    return (open_ch, close_ch) in (("(", ")"), ("[", "]"), ("{", "}"))
```

## 2. Chạy tay mẫu thiếu dấu đóng

Xét chuỗi `"Đơn (dự kiến {ngay}"` trên mã hiện tại:

| Ký tự | Ngăn xếp sau ký tự |
|---|---|
| `(` | `["("]` |
| `{` | `["(", "{"]` |
| `}` | `["("]` *(khớp `{` với `}` và `pop` `{` ra)* |

- Khi duyệt hết chuỗi, ngăn xếp vẫn còn **`["("]`** (dấu `(` chưa được đóng).
- Nhưng mã hiện tại kết thúc bằng `return True` mà không kiểm tra ngăn xếp có rỗng hay không, nên hàm **trả sai `True`** (đúng phải là `False`).

## 3. Chạy tay mẫu đóng thừa; cách sửa

- Xét chuỗi `"Hoàn tiền) cho đơn {ma_don}"`:
  - Các ký tự trước `)` không phải dấu ngoặc nên `stack = []` (rỗng).
  - Khi gặp ký tự `)` (nhánh `elif ch in ")]}":`), dòng **`top = stack.pop()`** cố lấy phần tử từ danh sách rỗng nên văng lỗi **`IndexError: pop from empty list`**, làm dừng cả quá trình kiểm tra hàng loạt.
- **Cách sửa:** Kiểm tra ngăn xếp rỗng **trước khi `pop()`**: nếu `not stack:` thì trả ngay `False`.

## 4. Ba kiểu sai và ba dòng xử lý

| Kiểu sai | Dòng xử lý |
|---|---|
| Lệch cặp (ví dụ `{]` hoặc `([)]`) | `if not matches(top, ch): return False` |
| Đóng thừa (gặp dấu đóng khi ngăn xếp rỗng) | `if not stack: return False` |
| Mở thừa (duyệt hết chuỗi nhưng vẫn còn dấu mở trong ngăn xếp) | `return len(stack) == 0` |

## 5. Số lần `push`, `pop`; Big-O

Với mẫu tin nhắn dài $n$ ký tự:
- Mỗi ký tự mở ngoặc được `push` (`append`) tối đa **1 lần**, và mỗi ký tự đó chỉ được `pop` tối đa **1 lần** → tổng số lần `push` tối đa là $n$, tổng số lần `pop` tối đa là $n$ (thực tế $\le \lfloor n/2 \rfloor$ nếu hợp lệ).
- **Độ phức tạp thời gian:** **$O(n)$** (duyệt qua từng ký tự 1 lần, mỗi thao tác `append`/`pop` ở cuối `list` tốn $O(1)$).
- **Độ phức tạp bộ nhớ phụ:** **$O(n)$** (trường hợp xấu nhất chuỗi chỉ toàn dấu mở như `"(((..."` khiến ngăn xếp chứa cả $n$ ký tự).

## 6. Bộ dữ liệu thử

| Dữ liệu | Kết quả mong đợi | Sau khi sửa |
|---|---|---|
| `""` (chuỗi rỗng) | `True` | `True` |
| `"([)]"` (lồng chéo / lệch cặp) | `False` | `False` |
| `")("` (đóng thừa rồi mở thừa) | `False` | `False` |
| `"{[({a})]}"` (lồng 3 tầng hợp lệ) | `True` | `True` |
| `"(([{"` (chỉ có dấu mở) | `False` | `False` |

## 7. Phản ví dụ khi chỉ đếm số dấu mở bằng số dấu đóng

- Nếu chỉ đếm `số dấu mở == số dấu đóng`, hai chuỗi **`")("`** và **`"([)]"`** (hoặc **`"Mã {ma_giam]"`**) đều có số dấu mở bằng số dấu đóng (đều bằng 1 hoặc 2) nên thuật toán đếm sẽ kết luận nhầm là **hợp lệ**, dù chúng sai thứ tự đóng/mở hoặc lệch loại cặp ngoặc.
- Do đó bắt buộc phải dùng **ngăn xếp (LIFO)** để kiểm tra dấu đóng luôn khớp đúng với dấu mở gần nhất chưa đóng.
