# Phân tích và thiết kế: hàng đợi thanh toán MoMo

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| 1. Xem hàng đợi | Chọn `1` (`str`) | Từng yêu cầu `YCxxxxx \| <SĐT> \| <tiền>đ` và `Đang chờ: <n> yêu cầu` | Hàng trống in `Đang chờ: 0 yêu cầu` |
| 2. Gửi yêu cầu | Chọn `2`, SĐT (`str`), số tiền (`str`) | `Đã nhận YCxxxxx: <tiền>.` (mã tăng dần không dùng lại) | SĐT không đủ 10 chữ số hoặc không bắt đầu bằng `0`: `Lỗi: Số điện thoại phải gồm 10 chữ số, bắt đầu bằng 0`. Tiền không nguyên hoặc ngoài `[1.000, 50.000.000]`: `Lỗi: Số tiền phải là số nguyên từ 1.000 đến 50.000.000` |
| 3. Xử lý yêu cầu | Chọn `3`, số lượng `k` (`str`) | Từng dòng `Đã xử lý YCxxxxx: <tiền>` theo thứ tự FIFO (`k > len` thì xử lý hết) | `k` không nguyên dương: `Lỗi: Số yêu cầu phải là số nguyên dương`. Hàng trống: `Lỗi: Không có yêu cầu đang chờ` |
| 4. Đo ba cách cài hàng đợi | Chọn `4` (`str`) | Bảng `n \| list.pop(0) (ms) \| LinkedQueue (ms) \| deque (ms)` cho `n = 20000, 40000, 80000` và dòng bộ nhớ 80.000 phần tử | Dựng dữ liệu ngoài phần tính giờ; đo `sys.getsizeof` thật trên máy |
| 5. Thoát | Chọn `5` (`str`) | `MoMo cảm ơn bạn!` rồi thoát | — |
| Chọn menu sai | Chuỗi khác `1`..`5` (`str`) | — | `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.` |

## 2. Luồng chương trình

```text
1. Khởi tạo queue = make_queue() gồm 4 yêu cầu mẫu (YC00001..YC00004, issued = 4).
2. Lặp vô hạn:
   a. In menu chính (1..5), đọc lựa chọn choice = input().strip().
   b. Nếu choice == "1":
      - Duyệt queue.requests (deque), in từng yêu cầu "mã | sđt | money(tiền)" và "Đang chờ: <n> yêu cầu".
   c. Nếu choice == "2":
      - Đọc phone_text, amount_text; gọi submit(queue, phone_text, amount_text):
        + Kiểm tra SĐT 10 chữ số ASCII bắt đầu bằng '0'; kiểm tra tiền nguyên trong [1.000, 50.000.000].
        + Tăng queue.issued += 1, tạo mã YCxxxxx, thêm vào cuối bằng deque.append() (O(1)).
      - In "Đã nhận <mã>: <tiền>.".
   d. Nếu choice == "3":
      - Đọc k_text; gọi process(queue, k_text):
        + Kiểm tra k nguyên dương; kiểm tra hàng không rỗng.
        + Lặp min(k, len(queue.requests)) lần: lấy ở đầu bằng deque.popleft() (O(1)).
      - In từng yêu cầu đã xử lý.
   e. Nếu choice == "4":
      - Gọi bench_drain((20000, 40000, 80000)) và memory_report(80000), in bảng kết quả.
   f. Nếu choice == "5": in "MoMo cảm ơn bạn!" và thoát vòng lặp.
   g. Khác: in "Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.".
   * Bắt ValueError ở các thao tác nhập liệu và in "Lỗi: <thông báo>".
```

## 3. Thời gian

| Cách | Lấy một phần tử (Big-O) | Lấy hết $n$ phần tử (Big-O) |
|---|---|---|
| `list.pop(0)` | $O(n)$ (dịch $n - 1$ phần tử sang trái) | $O(n^2)$ |
| `LinkedQueue` | $O(1)$ (dời con trỏ `head = head.next`) | $O(n)$ |
| `deque.popleft` | $O(1)$ (cập nhật chỉ số đầu khối bộ nhớ bằng C) | $O(n)$ |

Phiên bản Python, máy đo: **Python 3.13.15** (64-bit), **Windows 11**:

| n | `list.pop(0)` (ms) | `LinkedQueue` (ms) | `deque` (ms) |
|---|---|---|---|
| 20.000 | 53.8 | 4.0 | 0.7 |
| 40.000 | 132.2 | 4.9 | 1.4 |
| 80.000 | 475.6 | 10.2 | 1.9 |

**Nhận xét tỉ lệ tăng khi $n$ gấp đôi:**
- **`list.pop(0)` ($O(n^2)$):** tăng ~2,5 lần (20k → 40k) và ~3,6 lần (40k → 80k); tổng khi $n$ tăng 4 lần (20k → 80k) thời gian tăng gần **9 lần** (từ 53,8 ms vọt lên 475,6 ms).
- **`LinkedQueue` ($O(n)$):** tăng gần tuyến tính (~2,5 lần khi $n$ tăng 4 lần, từ 4,0 ms → 10,2 ms), nhanh hơn `list.pop(0)` khoảng **46 lần** ở 80.000 phần tử.
- **`deque.popleft` ($O(n)$):** tăng tuyến tính rất đẹp (0,7 → 1,4 → 1,9 ms), nhanh hơn `LinkedQueue` khoảng **5 lần** (vì `deque` được cài bằng C thay vì từng object `Node` Python) và nhanh hơn `list.pop(0)` tới **250 lần** ở 80.000 phần tử!

## 4. Bộ nhớ

Đo trực tiếp trên máy (`Python 3.13.15`, 64-bit) với `n = 80.000` phần tử:
- **`sys.getsizeof(list(range(80000)))`:** **640.056 byte** (~`625,1 KiB`, tức ~`8,0 byte/phần tử`).
- **`sys.getsizeof(deque(range(80000)))`:** **660.760 byte** (~`645,3 KiB`, tức ~`8,26 byte/phần tử` — chỉ tốn hơn `list` khoảng **20,2 KiB**, tương đương **+3,2%**).
- **So với `LinkedQueue`:** mỗi `Node` Python tốn `136 byte` (đối tượng `Node` + `__dict__`), nên 80.000 phần tử tốn khoảng `80.000 × 136 = 10.880.000 byte` (~**10,4 MiB** — nặng gấp **~16,5 lần** `deque`!).
- **Vì sao `deque` vừa nhanh vừa gọn:** CPython cài `deque` dưới dạng **danh sách liên kết đôi các khối mảng cố định 64 phần tử bằng C** (không tạo đối tượng Python riêng cho từng nút), nên vừa có `popleft()`/$O(1)$ tốc độ C, vừa giữ chi phí bộ nhớ gần sát `list`.

## 5. Kết luận

- **Khuyến nghị cho ví MoMo:** Sử dụng **`collections.deque`** (`append` + `popleft`) cho hàng đợi yêu cầu thanh toán.
- `deque` vượt trội toàn diện so với hai cách còn lại: tránh hoàn toàn nút thắt $O(n^2)$ của `list.pop(0)` (nhanh hơn 250 lần ở 80.000 yêu cầu), đồng thời nhanh hơn ~5 lần và tiết kiệm bộ nhớ hơn ~16 lần so với tự cài `LinkedQueue` bằng Python.
