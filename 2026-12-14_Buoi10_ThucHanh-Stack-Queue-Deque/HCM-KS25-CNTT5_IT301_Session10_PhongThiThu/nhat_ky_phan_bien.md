# Nhật ký giữ – sửa – loại bỏ (Phần C, Mức AI: AI-2)

Họ tên: Trịnh Trần Công Huy  |  Lớp: HCM-KS25-CNTT5

Quyết định: **giữ** (đúng ở mọi trường hợp, giữ nguyên), **sửa** (giữ cách làm của AI, thêm hoặc thay vài dòng), **loại bỏ** (bỏ cách làm của AI, viết lại).
Bằng chứng: tên test `test_em_` em viết hoặc số đo thời gian em tự đo, kết quả với bản của AI và với bản em đã sửa.

| Hàm | Trường hợp em thử | Test hoặc số đo | Kết quả với bản AI | Quyết định | Dòng gây lỗi và cách sửa | Kết quả sau khi sửa |
|---|---|---|---|---|---|---|
| `note` | Ghi dòng mới khi `room.log` đã đầy `maxlen=3`, rồi gọi `recent_log(room, 2)` | `test_em_note_thu_tu_va_maxlen` | Sai thứ tự & mất dòng mới: `appendleft` đẩy dòng mới vào đầu trái và tự bỏ dòng mới hơn ở đầu phải, làm `list(room.log)` thành `['SU_CO HV3', 'DEN HV1', 'DEN HV2']` | **sửa** | Dòng 10: `room.log.appendleft(text)` phá quy ước `cũ ở trái, mới ở phải` của `ExamRoom`. Đổi thành `room.log.append(text)` | `test_em_note_thu_tu_va_maxlen` ĐẠT (`['DEN HV2', 'DEN HV3', 'SU_CO HV3']`, `recent_log` ra `['SU_CO HV3', 'DEN HV3']`) |
| `peek_next` | Hàng chờ rỗng (`room.waiting` không có thí sinh) | `test_em_peek_next_hang_rong` | Văng lỗi `IndexError: deque index out of range` thay vì trả về `None` như đặc tả | **sửa** | Dòng 15: `return room.waiting[0]` không kiểm tra rỗng. Thêm `if not room.waiting: return None` trước khi trả `room.waiting[0]` | `test_em_peek_next_hang_rong` ĐẠT (trả về `None`) |
| `move_all_to_backup` | Hàng chờ lớn `n = 25.000, 50.000, 100.000` (và hàng rỗng) | `do_thoi_gian.py` & `test_em_move_all_to_backup_rong_va_nhieu` | Chạy đúng kết quả nhưng cực chậm ($O(n^2)$): mất **825,2 ms** ở `n = 100.000` (tăng ~4,85 lần khi `n` gấp đôi từ 50k → 100k) | **loại bỏ** | Dòng 23–27: ép sang `list` rồi dùng `while queue: moved.append(queue.pop(0))` gây dịch mảng $O(n^2)$. Viết lại lấy trực tiếp bằng `while room.waiting: moved.append(room.waiting.popleft())` ($O(n)$) | `n = 100.000` chỉ còn **4,1 ms** (nhanh hơn **~200 lần**, tăng tuyến tính ~1,9x); test ĐẠT |
| `waiting_position` | Hàng chờ rỗng, tìm đầu/giữa/cuối, tìm mã không có | `test_em_waiting_position_hang_rong_va_giua` | Đúng ở mọi trường hợp (trả `None` khi rỗng/không thấy, trả đúng vị trí đếm từ 1, không làm biến đổi `room.waiting`) | **giữ** | Không có lỗi; duyệt trực tiếp trên `deque` trong $O(n)$ không tốn bộ nhớ phụ | Giữ nguyên bản AI, tất cả test đều ĐẠT |

Bảng số đo `move_all_to_backup` (đo trên máy **Windows 11, Python 3.13.15** bằng `do_thoi_gian.py`):

| n | Bản AI (ms) | Tỉ lệ | Bản đã sửa (ms) | Tỉ lệ |
|---|---|---|---|---|
| 25 000 | 56.7 | — | 1.1 | — |
| 50 000 | 170.1 | 3.00x | 2.2 | 1.99x |
| 100 000 | 825.2 | 4.85x | 4.1 | 1.83x |

Kết quả cuối cùng của `python -m pytest -q test_ai_phong_thi.py`: **`8 passed`** (4 test có sẵn + 4 test `test_em_*` tự viết); `python -m pytest -q test_phong_thi.py`: **`8 passed`**.

Vì sao 4 test AI viết sẵn đều xanh mà module vẫn sai? Trả lời trong 1-2 câu:

Bốn test của AI chỉ kiểm tra các trường hợp thuận lợi cỡ nhỏ (hàng chờ luôn có người, nhật ký chưa chạm `maxlen`, chỉ dùng `in` mà không kiểm tra thứ tự `recent_log`, và chỉ thử 3 thí sinh nên không lộ độ phức tạp $O(n^2)$ của `list.pop(0)`). Vì bỏ sót các trường hợp biên (rỗng, đầy `maxlen`, tương tác giữa các hàm) và không đo hiệu năng ở dữ liệu lớn, lỗi logic lẫn hiệu năng đều bị che khuất.

Nếu em dùng AI trong phần này, ghi lại câu lệnh đã gửi và chỗ em không đồng ý với câu trả lời:

- Câu lệnh: *"Kiểm tra 4 hàm `note`, `peek_next`, `move_all_to_backup`, `waiting_position` trong `ai_phong_thi.py` so với quy ước của `ExamRoom` và đề xuất test trường hợp biên."*
- Chỗ không đồng ý và bằng chứng: Bản AI tự giải thích rằng dùng `appendleft` trong `note` để *"dòng mới nhất luôn ở vị trí 0 cho tiện đọc"*, nhưng em **không đồng ý** vì `ExamRoom` quy ước dòng cũ ở trái, dòng mới ở phải (`arrive`/`admit`/`rejoin`/`finish` đều dùng `append` và `recent_log` đọc từ phải sang trái). Bằng chứng là `test_em_note_thu_tu_va_maxlen` cho thấy khi đầy `maxlen=3`, `appendleft` của AI làm văng mất dòng mới và đảo lộn `recent_log`. Tương tự với `move_all_to_backup`, AI dùng `list.pop(0)` tuy qua test 3 phần tử nhưng đo bằng `do_thoi_gian.py` ở `n = 100.000` chậm gấp ~200 lần (`825,2 ms` so với `4,1 ms`).
