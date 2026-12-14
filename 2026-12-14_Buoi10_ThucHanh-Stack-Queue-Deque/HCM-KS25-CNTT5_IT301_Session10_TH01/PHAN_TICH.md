# Phân tích và thiết kế: soạn tin Zalo

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| 1. Xem tin nhắn | Chọn `1` (`str`) | `Tin nhắn: <nội dung>` | Tin nhắn chưa có từ nào: `Tin nhắn: (trống)` |
| 2. Gõ một từ | Chọn `2`, nhập từ (`str`) | `Tin nhắn: <nội dung mới>` (đẩy `("gõ", từ)` vào `undo_stack`, xóa sạch `redo_stack`) | Rỗng, toàn khoảng trắng, có khoảng trắng ở giữa, hoặc > 20 ký tự: `Lỗi: Mỗi lần gõ một từ, 1 đến 20 ký tự` |
| 3. Xóa từ cuối | Chọn `3` (`str`) | `Đã xóa "<từ>". Tin nhắn: <nội dung>` (đẩy `("xóa", từ)` vào `undo_stack`, xóa sạch `redo_stack`) | Tin nhắn đang rỗng: `Lỗi: Tin nhắn đang trống` |
| 4. Hoàn tác (Undo) | Chọn `4` (`str`) | `Đã hoàn tác (<loại> "<từ>"). Tin nhắn: <nội dung>` (đảo ngược thao tác đỉnh `undo_stack` và chuyển sang `redo_stack`) | `undo_stack` rỗng: `Lỗi: Không có thao tác để hoàn tác` |
| 5. Làm lại (Redo) | Chọn `5` (`str`) | `Đã làm lại (<loại> "<từ>"). Tin nhắn: <nội dung>` (thực hiện lại thao tác đỉnh `redo_stack` và chuyển về `undo_stack`) | `redo_stack` rỗng (hoặc vừa bị xóa sau thao tác mới): `Lỗi: Không có thao tác để làm lại` |
| 6. Thoát | Chọn `6` (`str`) | `Đã lưu bản nháp. Tạm biệt!` rồi thoát | — |
| Chọn menu sai | Chuỗi khác `1`..`6` (`str`) | — | `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 6.` |

## 2. Luồng chương trình

```text
1. Khởi tạo draft = Draft() và gõ sẵn 3 từ mẫu: "Chào", "anh", "Hùng" bằng type_word().
2. Lặp vô hạn:
   a. In menu chính (1..6), đọc lựa chọn choice = input().strip().
   b. Nếu choice == "1": in "Tin nhắn: <draft.text()>".
   c. Nếu choice == "2":
      - Đọc text, gọi type_word(draft, text):
        + strip, kiểm tra 1 <= len <= 20 và không có khoảng trắng bên trong.
        + Thêm từ vào draft.words, push ("gõ", từ) vào undo_stack, đặt redo_stack = ArrayStack().
      - In "Tin nhắn: <draft.text()>".
   d. Nếu choice == "3":
      - Gọi delete_word(draft): nếu words rỗng báo ValueError; ngược lại pop từ cuối, push ("xóa", từ) vào undo_stack, xóa sạch redo_stack.
      - In 'Đã xóa "<từ>". Tin nhắn: <draft.text()>'.
   e. Nếu choice == "4":
      - Gọi undo(draft): nếu undo_stack rỗng báo ValueError; pop (loại, từ):
        + nếu loại == "gõ" -> words.pop()
        + nếu loại == "xóa" -> words.append(từ)
        + push (loại, từ) vào redo_stack.
      - In 'Đã hoàn tác (<loại> "<từ>"). Tin nhắn: <draft.text()>'.
   f. Nếu choice == "5":
      - Gọi redo(draft): nếu redo_stack rỗng báo ValueError; pop (loại, từ):
        + nếu loại == "gõ" -> words.append(từ)
        + nếu loại == "xóa" -> words.pop()
        + push (loại, từ) vào undo_stack.
      - In 'Đã làm lại (<loại> "<từ>"). Tin nhắn: <draft.text()>'.
   g. Nếu choice == "6": in "Đã lưu bản nháp. Tạm biệt!" và thoát vòng lặp.
   h. Khác: in "Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 6.".
   * Mọi ValueError từ hàm nghiệp vụ đều được bắt và in "Lỗi: <thông báo>".
```

## 3. Hai ngăn xếp sau từng thao tác

Theo chuỗi thao tác mẫu của chương trình:

| Thao tác | Tin nhắn | Ngăn xếp hoàn tác (`undo_stack`: đáy → đỉnh) | Ngăn xếp làm lại (`redo_stack`: đáy → đỉnh) |
|---|---|---|---|
| Khởi tạo mẫu | `Chào anh Hùng` | `(gõ,"Chào"), (gõ,"anh"), (gõ,"Hùng")` | *(rỗng)* |
| 3. Xóa từ cuối | `Chào anh` | `(gõ,"Chào"), (gõ,"anh"), (gõ,"Hùng"), (xóa,"Hùng")` | *(rỗng)* |
| 2. Gõ `"Lan"` | `Chào anh Lan` | `(gõ,"Chào"), (gõ,"anh"), (gõ,"Hùng"), (xóa,"Hùng"), (gõ,"Lan")` | *(rỗng)* |
| 4. Hoàn tác | `Chào anh` | `(gõ,"Chào"), (gõ,"anh"), (gõ,"Hùng"), (xóa,"Hùng")` | `(gõ,"Lan")` |
| 4. Hoàn tác | `Chào anh Hùng` | `(gõ,"Chào"), (gõ,"anh"), (gõ,"Hùng")` | `(gõ,"Lan"), (xóa,"Hùng")` |
| 5. Làm lại | `Chào anh` | `(gõ,"Chào"), (gõ,"anh"), (gõ,"Hùng"), (xóa,"Hùng")` | `(gõ,"Lan")` |
| 2. Gõ `"ơi"` | `Chào anh ơi` | `(gõ,"Chào"), (gõ,"anh"), (gõ,"Hùng"), (xóa,"Hùng"), (gõ,"ơi")` | *(rỗng — bị xóa sạch)* |
| 5. Làm lại | `Chào anh ơi` *(báo lỗi)* | *(không đổi)* | *(rỗng)* |

## 4. Đỉnh ở cuối hay ở đầu list

| Cách đặt đỉnh trong `ArrayStack` | `push(x)` | `pop()` | `peek()` | Chi phí $n$ lần `push` + $n$ lần `pop` |
|---|---|---|---|---|
| **Đỉnh ở cuối `list`** (`append` / `pop` / `_items[-1]`) | **$O(1)$ khấu hao** | **$O(1)$** | **$O(1)$** | **$O(n)$** |
| **Đỉnh ở đầu `list`** (`insert(0, x)` / `pop(0)` / `_items[0]`) | **$O(n)$** | **$O(n)$** | $O(1)$ | **$O(n^2)$** |

- **Kết luận:** Vì `list` Python là mảng động lưu liên tiếp, thao tác ở **cuối `list`** không phải dịch phần tử nên đạt **$O(1)$**; còn đặt đỉnh ở đầu `list` khiến mỗi lần `push`/`pop` đều dịch toàn bộ phần tử còn lại ($O(n)$). Do đó `ArrayStack` bắt buộc đặt đỉnh ở **cuối `list`**.
