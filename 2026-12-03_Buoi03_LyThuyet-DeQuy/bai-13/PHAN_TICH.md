# PHÂN TÍCH BÀI 13: ĐẾM SỐ CÁCH GHÉP THẺ QUÀ TẶNG THANH TOÁN TRÊN MOMO

## 1. Phân tích Input / Output & 5 bẫy dữ liệu

| Hàm | Input | Output (trường hợp thường) | Xử lý các bẫy |
|---|---|---|---|
| `clean_values(values)` | `list` mệnh giá thô (`int`) | `list[int]` số nguyên dương, không trùng, xếp tăng dần | Bẫy 1 (trùng `[50, 20, 10, 20]` → `[10, 20, 50]`); Bẫy 2 (loại `<= 0`: `[0, -10, 20, 30]` → `[20, 30]`); list rỗng → `[]`; không dùng `set`/`dict` |
| `count_pay_ways_v1(amount, values)` / `count_pay_ways_v2(amount, values)` | `amount: int`, `values: list[int]` | `int` — số cách ghép đúng `amount` nghìn đồng không kể thứ tự | Bẫy 3 (không ghép được → `0`); Bẫy 4 (`amount == 0` → `1` cách không dùng thẻ nào, `amount < 0` → `0`); Bẫy 5 (`amount = 1.000` chạy `< 2` giây, không `RecursionError`) |
| `pay_ways_message(amount, values)` | `amount: int`, `values: list[int]` | Chuỗi thông báo dùng giải pháp 2, in mệnh giá đã làm sạch tăng dần | `amount <= 0` → `"Số tiền không hợp lệ."`; `ways == 0` → `"Không ghép được <amount> nghìn đồng từ các thẻ hiện có."`; `ways > 0` → `"Có <ways> cách ghép <amount> nghìn đồng từ các thẻ <...>"` |

---

## 2. Đề xuất hai giải pháp

### Giải pháp 1: Đệ quy thuần 2 nhánh (`count_pay_ways_v1`)
- **Ý tưởng:** Sau khi làm sạch mệnh giá thành `coins`, xét lần lượt từng mệnh giá theo chỉ số `idx` để không đếm trùng các hoán vị. Tại `(rem, idx)` ta rẽ 2 nhánh: **dùng thêm 1 thẻ `coins[idx]`** (`rem - coins[idx]`, giữ nguyên `idx`) **cộng với** **bỏ hẳn mệnh giá `coins[idx]`** (`rem`, chuyển sang `idx + 1`).
- **Minh họa với `amount = 100`, `coins = [10, 20, 50]`:** Tách thành 2 nhánh `solve(90, 0)` (dùng ít nhất một thẻ 10) + `solve(100, 1)` (chỉ dùng thẻ 20, 50) → tổng ra đúng **10 cách**.
- **3 câu hỏi kiểm tra đệ quy (Lesson 01):**
  1. *Trường hợp cơ sở:* `rem == 0` trả về `1` (ghép thành công); `rem < 0` hoặc `idx == len(coins)` trả về `0` (không ghép được).
  2. *Đầu vào có nhỏ dần tiến về cơ sở không?* Có: nhánh 1 giảm `rem` đi ít nhất `min(coins) >= 1` (nhờ `clean_values` đã loại `<= 0`); nhánh 2 tăng `idx` lên 1 tiến tới `len(coins)`.
  3. *Ghép kết quả có đúng không?* Có: hai nhánh loại trừ nhau (có dùng `coins[idx]` và không dùng `coins[idx]` nữa) và bao phủ toàn bộ cách ghép nên cộng lại cho đúng tổng số cách không trùng lặp.
- **Độ sâu Call Stack lớn nhất:** `amount // min(coins) + m` (với `amount = 1.000`, `min(coins) = 1`, `m = 6` thì sâu tới `1.006` tầng → vượt giới hạn mặc định `1.000` của Python, gây `RecursionError`!).
- **Mã giả:**
```text
HÀM solve(rem, idx):
    NẾU rem == 0: TRẢ VỀ 1
    NẾU rem < 0 HOẶC idx == len(coins): TRẢ VỀ 0
    TRẢ VỀ solve(rem - coins[idx], idx) + solve(rem, idx + 1)
```

### Giải pháp 2: Quy hoạch động bảng 1 chiều bằng vòng lặp (`count_pay_ways_v2`)
- **Ý tưởng:** Tạo mảng `ways` kích thước `amount + 1` với `ways[s]` là số cách ghép đúng `s` nghìn đồng; khởi tạo `ways[0] = 1` và các ô còn lại bằng `0`. Duyệt từng mệnh giá `coin` ở vòng ngoài (đảm bảo mỗi mệnh giá chỉ xét theo một thứ tự cố định, không đếm trùng hoán vị) và cập nhật `ways[s] += ways[s - coin]` cho `s` chạy từ `coin` đến `amount`.
- **Minh họa với `amount = 100`, `coins = [10, 20, 50]`:**
  - Sau thẻ `10`: mọi bội của 10 đều có `1` cách.
  - Sau thẻ `20`: `ways[100]` tăng từ `1` lên `6`.
  - Sau thẻ `50`: `ways[100]` tăng thêm `ways[50]` (= 3) + `ways[0]` (= 1) → tổng **`10` cách**.
- **Mã giả:**
```text
HÀM count_pay_ways_v2(amount, values):
    NẾU amount < 0: TRẢ VỀ 0
    NẾU amount == 0: TRẢ VỀ 1
    coins ← clean_values(values)
    ways ← danh sách (amount + 1) số 0; ways[0] ← 1
    VỚI MỖI coin TRONG coins:
        VỚI s TỪ coin ĐẾN amount:
            ways[s] ← ways[s] + ways[s - coin]
    TRẢ VỀ ways[amount]
```

---

## 3. Đo thời gian thực nghiệm (`timeit`) & So sánh 5 tiêu chí

- **Môi trường đo:** Python `3.13.15` trên `Windows 11`, thẻ `[1, 2, 5, 10, 20, 50]`:

| `amount` (nghìn đồng) | `v1` — Đệ quy thuần (ms) | Số lời gọi `v1` | `v2` — Bảng 1D vòng lặp (ms) |
|---:|---:|---:|---:|
| 50 | 2.430 ms | 38.853 | 0.0090 ms |
| 100 | 33.915 ms | 545.667 | 0.0203 ms |
| 150 | 182.123 ms | 3.085.369 | 0.0309 ms |
| 200 | 684.270 ms | 11.411.833 | 0.0417 ms |

| Tiêu chí | Giải pháp 1 (`count_pay_ways_v1`) | Giải pháp 2 (`count_pay_ways_v2`) |
|---|---|---|
| **Thời gian (Big-O)** | Hàm mũ (bùng nổ theo số cách chia; 11,4 triệu lời gọi ở `amount = 200`) | `O(m × amount)` (tuyến tính theo `amount` khi `m` cố định) |
| **Bộ nhớ phụ (kể cả Call Stack)** | `O(amount / min(coins) + m)` (dễ vượt 1.000 khung → `RecursionError`) | `O(amount)` (mảng 1D, không tốn Call Stack) |
| **Kết quả đo (`amount = 200`)** | 684.270 ms | 0.0417 ms (nhanh hơn **~16.400 lần**) |
| **Độ dễ đọc & bảo trì** | Dễ hiểu tư duy rẽ 2 nhánh nhưng khó kiểm soát độ sâu stack | Rất ngắn gọn (chỉ 2 vòng lặp lồng), dễ bảo trì |
| **Phù hợp bối cảnh (`amount = 1.000`, `< 2s`)** | **Không đạt** (vừa quá giờ vừa `RecursionError` khi có thẻ `1`) | **Rất phù hợp** (chạy `amount = 1.000` chỉ tốn **< 1 ms**, không bao giờ tràn stack) |

- **Lựa chọn cho `pay_ways_message`:** Chọn **Giải pháp 2 (`count_pay_ways_v2`)** vì tốc độ `O(m × amount)` cực nhanh, hoàn thành `1.000` nghìn đồng dưới `1 ms`, không dùng đệ quy nên tuyệt đối an toàn với thẻ mệnh giá `1` nghìn.

---

## 4. Chạy tay trên `amount = 40`, thẻ `[10, 20]`

### 4.1. Chạy tay Giải pháp 1 (Đệ quy thuần `solve(rem, idx)` với `coins = [10, 20]`)
Thứ tự các bài toán con được gọi:
1. `solve(40, 0)` → gọi `solve(30, 0)` và `solve(40, 1)`
2. `solve(30, 0)` → gọi `solve(20, 0)` và `solve(30, 1)`
3. `solve(20, 0)` → gọi `solve(10, 0)` và `solve(20, 1)`
4. `solve(10, 0)` → gọi `solve(0, 0) = 1` và `solve(10, 1)` (`solve(-10, 1)=0`, `solve(10, 2)=0` → `0`) ⇒ `solve(10, 0) = 1`
5. `solve(20, 1)` → gọi `solve(0, 1) = 1` và `solve(20, 2) = 0` ⇒ `solve(20, 1) = 1` ⇒ `solve(20, 0) = 2`
6. `solve(30, 1)` → gọi **`solve(10, 1)` (TÍNH LẶP LẦN 2!)** `= 0` và `solve(30, 2) = 0` ⇒ `solve(30, 1) = 0` ⇒ `solve(30, 0) = 2`
7. `solve(40, 1)` → gọi **`solve(20, 1)` (TÍNH LẶP LẦN 2!)** `= 1` và `solve(40, 2) = 0` ⇒ `solve(40, 1) = 1`
8. Tổng: `solve(40, 0) = 2 + 1 = 3` cách (`10×4`, `10×2 + 20`, `20×2`).
- **Bài toán con bị tính lặp:** `solve(10, 1)` bị tính 2 lần (từ `solve(10, 0)` và `solve(30, 1)`), `solve(20, 1)` bị tính 2 lần (từ `solve(20, 0)` và `solve(40, 1)`). Khi `amount` tăng, số lần tính lặp tăng theo hàm mũ.

### 4.2. Chạy tay Giải pháp 2 (Bảng 1D `ways[0..40]`, chỉ ghi các bội của 10 cho gọn)
- Khởi tạo: `ways[0]=1, ways[10]=0, ways[20]=0, ways[30]=0, ways[40]=0` (các chỉ số không chia hết cho 10 luôn bằng `0`).
- **Xét `coin = 10`:**
  - `ways[10] += ways[0]` → `1`
  - `ways[20] += ways[10]` → `1`
  - `ways[30] += ways[20]` → `1`
  - `ways[40] += ways[30]` → `1`
- **Xét `coin = 20`:**
  - `ways[20] += ways[0]` → `1 + 1 = 2`
  - `ways[30] += ways[10]` → `1 + 1 = 2`
  - `ways[40] += ways[20]` → `1 + 2 = 3`
- Kết quả: `ways[40] = 3` (mỗi ô chỉ cập nhật đúng 1 lần theo mỗi mệnh giá, không hề tính lặp!).
