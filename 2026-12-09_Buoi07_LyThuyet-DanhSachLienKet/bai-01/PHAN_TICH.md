# PHÂN TÍCH BÀI 1: LỖI ĐẾM VÀ TÌM BÀI HÁT TRONG DANH SÁCH PHÁT ZING MP3

## 1. Chạy tay lỗi của `count()` cũ trên 4 bài `ZM001 -> ZM002 -> ZM003 -> ZM004 -> None`

Với vòng lặp cũ `while current.next is not None:`:

| Bước lặp | `current` đầu bước | `current.next` | `total` sau bước | `current` sau bước |
|---:|---|---|---:|---|
| 1 | `ZM001` | `ZM002` (khác `None`) | `1` | `ZM002` |
| 2 | `ZM002` | `ZM003` (khác `None`) | `2` | `ZM003` |
| 3 | `ZM003` | `ZM004` (khác `None`) | `3` | `ZM004` |
| 4 | `ZM004` | `None` → **DỪNG VÒNG LẶP** | *(không tăng)* | `ZM004` |

- **Nút dừng lại & có được đếm không?** Dừng ở nút cuối **`ZM004`** và nút này **chưa được đếm**, nên chỉ trả về `3` thay vì `4`.
- **Điều kiện `while` đúng:** `while current is not None:` (đếm xong `ZM004` mới chuyển sang `None` và dừng).
- **Lỗi khi gọi `empty.count()` trên danh sách rỗng:** `current` bằng `None`, nên dòng `while current.next is not None:` cố đọc `.next` của `None` và văng **`AttributeError: 'NoneType' object has no attribute 'next'`**. Sau khi sửa thành `while current is not None:`, với danh sách rỗng vòng lặp không chạy lần nào và trả về `0` an toàn, không còn `AttributeError`.

---

## 2. Phân tích lỗi trong `find(code)` cũ

- **Con trỏ bị dời:** `self.head` (thay vì dùng biến phụ `current`).
- **Sau khi gọi `find("ZM003")`:** `self.head` trỏ thẳng vào nút **`"ZM003"`**.
- **Số phận của `ZM001`, `ZM002`:** Dù các đối tượng `Node("ZM001")`, `Node("ZM002")` có thể chưa bị dọn ngay trong RAM lúc đó, nhưng **không còn tham chiếu nào trỏ tới chúng nữa** nên không thể truy cập lại từ `playlist` (bị mất hoàn toàn khỏi danh sách phát).
- **Vì sao `find("ZM999")` trả về `2`?**
  Vì sau `find("ZM003")`, `self.head` chỉ còn trỏ tới `ZM003 -> ZM004 -> None` (`2` nút); duyệt qua `2` nút này không thấy `"ZM999"` nên `position` tăng lên `2` và câu `return position` ở cuối trả về `2`. Đúng ra khi không tìm thấy phải trả về **`None`**.
- **Vòng lặp `find` đúng dùng biến `current`:**
```python
position = 0
current = self.head
while current is not None:
    if current.value == code:
        return position
    current = current.next
    position += 1
return None
```

---

## 3. Độ phức tạp Big-O (theo `n` là số bài hát)

| Phương thức | Thời gian (Big-O) | Bộ nhớ phụ (Big-O) | Giải thích |
|---|---|---|---|
| `count()` | **`O(n)`** | `O(1)` | Phải đi qua từng nút từ `head` đến `None` để đếm đủ `n` bài |
| `find(code)` | Tốt nhất `O(1)`, xấu nhất **`O(n)`** | `O(1)` | Tốt nhất thấy ngay ở `head`; xấu nhất (nằm cuối hoặc không có) phải duyệt hết `n` nút |
