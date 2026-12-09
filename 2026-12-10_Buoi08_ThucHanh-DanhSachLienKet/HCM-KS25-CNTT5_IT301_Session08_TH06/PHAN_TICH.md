# Phân tích và thiết kế: lệnh chờ Agribank

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| 1. Xem lệnh chờ | Chọn `1` (`str`) | Từng lệnh dạng `LCxxxx \| <13 số> \| <tiền>đ` và dòng `Tổng: <n> lệnh, <tổng tiền>đ` | Không còn lệnh nào: in `Tổng: 0 lệnh, 0đ` |
| 2. Nhập lệnh | Chọn `2`, tài khoản nhận (`str`), số tiền (`str`) | `Đã nhập <mã>: <tiền>. Còn <size> lệnh chờ.` (mã lệnh tăng tiếp `LC0005`, `LC0006`..., không dùng lại mã đã xử lý) | Tài khoản không đủ 13 chữ số ASCII: `Lỗi: Số tài khoản phải gồm 13 chữ số`. Số tiền không phải số nguyên hoặc ngoài `[10.000, 500.000.000]`: `Lỗi: Số tiền phải là số nguyên từ 10.000 đến 500.000.000` |
| 3. Xử lý lệnh | Chọn `3`, số lệnh `k` (`str`) | Với từng lệnh xử lý: `Đã xử lý <mã>: <tiền>`, cuối cùng `Còn <size> lệnh chờ.` (nếu `k > size` thì xử lý hết) | `k` không phải số nguyên dương (`0`, âm, chữ): `Lỗi: Số lệnh phải là số nguyên dương`. Hàng chờ rỗng: `Lỗi: Không có lệnh chờ xử lý` |
| 4. Đo so sánh với list | Chọn `4` (`str`) | Bảng `n \| pop(0) (ms) \| remove_first (ms)` với `n = 10000, 20000, 40000` và dòng `Bộ nhớ mỗi phần tử: list <x> byte, node <y> byte` | Dữ liệu dựng ngoài phần tính giờ để đo công bằng |
| 5. Thoát | Chọn `5` (`str`) | `Agribank cảm ơn quý khách!` rồi thoát | — |
| Chọn menu sai | Chuỗi khác `1`..`5` (`str`) | — | `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.` |

## 2. Luồng chương trình

```text
1. Khởi tạo line = make_line() gồm 4 lệnh mẫu (LC0001..LC0004, issued = 4).
2. Lặp vô hạn:
   a. In menu chính (1..5), đọc choice = input().strip().
   b. Nếu choice == "1":
      - Duyệt từ line.head tới None, in từng lệnh "mã | tài khoản | money(số tiền)".
      - In "Tổng: <line.size> lệnh, <money(pending_total(line))>".
   c. Nếu choice == "2":
      - Đọc account_text, amount_text.
      - Gọi submit(line, account_text, amount_text):
        + Kiểm tra tài khoản gồm đúng 13 chữ số.
        + Kiểm tra số tiền là số nguyên trong [10.000, 500.000.000].
        + Tăng line.issued += 1, tạo mã f"LC{line.issued:04d}", thêm vào tail bằng add_last (O(1)).
      - In "Đã nhập <mã>: <tiền>. Còn <size> lệnh chờ.".
   d. Nếu choice == "3":
      - Đọc k_text, gọi process(line, k_text):
        + Kiểm tra k là số nguyên dương; kiểm tra line.size > 0.
        + Lặp min(k, line.size) lần: lấy ở head bằng remove_first() (O(1)).
        + Khi lấy node cuối cùng, remove_first() đưa cả head và tail về None, size về 0.
      - In từng lệnh đã xử lý và "Còn <size> lệnh chờ.".
   e. Nếu choice == "4":
      - Gọi bench_drain((10000, 20000, 40000)) và memory_per_item(), in bảng kết quả.
   f. Nếu choice == "5":
      - In "Agribank cảm ơn quý khách!" và thoát vòng lặp.
   g. Khác: in "Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.".
   * Bắt ValueError ở các chức năng nhập liệu và in "Lỗi: <thông báo>".
```

## 3. Thời gian

| Thao tác | list | Danh sách liên kết | Lý do |
|---|---|---|---|
| Lấy một phần tử ở đầu | $O(n)$ | $O(1)$ | `list.pop(0)` phải dịch toàn bộ $n - 1$ phần tử còn lại sang trái; `remove_first()` chỉ dời con trỏ `head = head.next` |
| Lấy hết $n$ phần tử | $O(n^2)$ | $O(n)$ | Tổng số lượt dịch của `list.pop(0)` là $(n-1) + (n-2) + \dots + 1 = \frac{n(n-1)}{2} = O(n^2)$; danh sách liên kết làm $n$ bước $O(1)$ nên tổng là $O(n)$ |

Phiên bản Python, máy đo: **Python 3.13.15** (64-bit), **Windows 11** (`Windows-11-10.0.26300-SP0`), trung bình 3 lượt đo (`number=3`):

| n | pop(0) (ms) | remove_first (ms) |
|---|---|---|
| 10.000 | 5.3 | 0.9 |
| 20.000 | 36.4 | 2.3 |
| 40.000 | 121.1 | 4.6 |

**Hệ số tăng khi $n$ gấp đôi:**
- Với `list.pop(0)` ($O(n^2)$):
  - Từ 10.000 → 20.000: tăng khoảng **6,9 lần** (vượt ngưỡng cache L1/L2 + tăng bậc hai).
  - Từ 20.000 → 40.000: tăng khoảng **3,3 lần** (xấp xỉ $2^2 = 4$ lần theo lý thuyết $O(n^2)$).
  - Tổng từ 10.000 → 40.000 ($n$ tăng 4 lần): thời gian tăng **~22,9 lần**.
- Với `OrderLine.remove_first()` ($O(n)$):
  - Từ 10.000 → 20.000: tăng khoảng **2,6 lần**.
  - Từ 20.000 → 40.000: tăng khoảng **2,0 lần** (khớp sát quy luật tuyến tính $O(n)$).
  - Ở `n = 40.000`, `remove_first()` nhanh hơn `list.pop(0)` hơn **26 lần** (4,6 ms so với 121,1 ms).

## 4. Bộ nhớ

Đo thực tế trên máy (**Python 3.13.15**, 64-bit) bằng `memory_per_item()`:
- **Mỗi ô `list`**: **8 byte** (`(sys.getsizeof([0] * 1000) - sys.getsizeof([])) / 1000 = 8.0`).
- **Mỗi `Node`**: **136 byte** (`sys.getsizeof(Node(0)) + sys.getsizeof(Node(0).__dict__) = 136`).

**Vì sao `Node` tốn bộ nhớ hơn nhiều so với 1 ô `list`?**
- Một mảng `list` lưu các con trỏ tham chiếu liền kề nhau, nên mỗi phần tử chỉ cần đúng **1 con trỏ 8 byte** (trên hệ thống 64-bit).
- Ngược lại, mỗi `Node` là một **đối tượng Python đầy đủ**, mang theo:
  1. Tiêu đề đối tượng (`PyObject` header: reference count, con trỏ kiểu lớp `Node`).
  2. Bảng thuộc tính `__dict__` riêng để lưu hai khóa `"value"` và `"next"` cùng các tham chiếu tương ứng.
- Vì vậy, phần chi phí khung lưu trữ (overhead) của 1 `Node` lớn hơn 1 ô `list` là:
  $$136 - 8 = 128\text{ byte/phần tử}\quad (\text{gấp } 17\text{ lần}).$$

**Chênh lệch bộ nhớ với 40.000 lệnh chờ:**
- Tổng bộ nhớ tăng thêm của khung danh sách liên kết so với `list`:
  $$40.000 \times 128\text{ byte} = 5.120.000\text{ byte} = \frac{5.120.000}{1024} = 5.000\text{ KiB} \approx 4,88\text{ MiB}.$$

## 5. Kết luận

- Với Agribank, ở mức **40.000 lệnh chờ** cuối ngày, việc chuyển từ `list.pop(0)` sang **danh sách liên kết đơn (`OrderLine`)** chỉ tốn thêm khoảng **5.000 KiB (~4,88 MiB)** RAM — con số rất nhỏ trên máy chủ hiện đại — nhưng giảm thời gian lấy hết 40.000 lệnh từ **121,1 ms xuống còn 4,6 ms** (nhanh hơn > 26 lần) và quan trọng hơn là **loại bỏ nguy cơ nghẽn $O(n^2)$** khi số lượng lệnh tiếp tục tăng lên hàng trăm nghìn lệnh trong ngày cao điểm.
- Do đó, dùng danh sách liên kết đơn (hoặc `collections.deque` trong thực tế sản xuất) là lựa chọn hoàn toàn hợp lý và xứng đáng đánh đổi ~5 MiB bộ nhớ lấy tốc độ xử lý ổn định $O(1)$ cho mỗi lệnh.
