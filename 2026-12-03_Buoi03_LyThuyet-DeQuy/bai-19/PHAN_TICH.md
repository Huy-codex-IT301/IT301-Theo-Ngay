# PHÂN TÍCH BÀI 19: BÁO CÁO CHI TIÊU THEO CÂY DANH MỤC TRÊN MOMO

## 1. Phân tích Input / Output & 5 bẫy dữ liệu

| Hàm | Input | Output | Xử lý các bẫy |
|---|---|---|---|
| `category_total(category)` | `category = (tên, list phần tử)` | `int` — tổng tiền gồm cả danh mục con | Bẫy 1 (số âm hoàn tiền được cộng bình thường nên tự trừ vào tổng); Bẫy 2 (danh mục rỗng `[]` → `0`); Bẫy 5 (cây sâu 300 cấp vẫn nằm dưới giới hạn ~1.000 của Python) |
| `report_lines(category, level=0)` | `category`, `level: int` | `list[str]` — mỗi danh mục 1 dòng `"  "*level + f"{name}: {money(total)}đ"` | Danh mục rỗng vẫn in `<tên>: 0đ`; số âm định dạng đúng qua `money()` (vd `-500đ`); giữ đúng thứ tự cha trước con |
| `find_path(category, name)` | `category`, `name: str` | `str` dạng `"Gốc > ... > Danh mục"` hoặc `None` | Bẫy 3 (chuẩn hóa 2 vế bằng `normalize()`, tìm gốc trả ngay tên gốc); Bẫy 4 (trùng tên ở 2 nhánh → trả danh mục đầu tiên theo thứ tự báo cáo) |
| `category_report(category)` | `category` | `str` — nối các dòng của `report_lines` bằng `"\n"` | Không sửa dữ liệu đầu vào |

---

## 2. Kiểm tra 3 câu hỏi đệ quy & Độ sâu Call Stack (tối đa `D = 300` cấp)

1. **`category_total(category)`:**
   - *Cơ sở:* Khi `items` không chứa danh mục con nào (rỗng hoặc chỉ gồm các số tiền), hàm cộng trực tiếp và trả về mà không gọi đệ quy nữa.
   - *Thu nhỏ đầu vào:* Mỗi lần gọi đệ quy truyền vào một `item` là danh mục con ở cấp sâu hơn → cây tiến dần về các nút lá.
   - *Ghép kết quả:* Tổng của danh mục cha = tổng các giao dịch trực tiếp + tổng `category_total` của từng danh mục con.
   - *Độ sâu Call Stack lớn nhất:* `D = 300` khung (an toàn dưới giới hạn `1.000` của Python).

2. **`report_lines(category, level=0)`:**
   - *Cơ sở:* Khi danh mục không có danh mục con, chỉ trả về list gồm 1 dòng của chính nó.
   - *Thu nhỏ đầu vào:* Gọi đệ quy trên từng danh mục con với `level + 1` → tiến về lá.
   - *Ghép kết quả:* Đặt dòng của cha ở đầu `lines`, sau đó `extend` lần lượt kết quả của các danh mục con theo đúng thứ tự.
   - *Độ sâu Call Stack lớn nhất:* `D = 300` khung (cộng thêm tối đa `D` khi gọi `category_total` tại cấp 0 → tổng tối đa `~301` khung, vẫn an toàn dưới `1.000`).

3. **`find_path(category, name)`:**
   - *Cơ sở:* Tìm thấy ngay tại danh mục hiện tại (`normalize(cat_name) == normalize(name)`) → trả về `cat_name`; hoặc duyệt hết danh mục con mà không thấy → trả về `None`.
   - *Thu nhỏ đầu vào:* Tìm lần lượt trong từng danh mục con ở cấp sâu hơn.
   - *Ghép kết quả:* Khi danh mục con trả về `sub_path` khác `None`, ghép `f"{cat_name} > {sub_path}"` và **trả về ngay lập tức**.
   - *Độ sâu Call Stack lớn nhất:* `D = 300` khung.

4. **`category_report(category)`:** Không cần đệ quy riêng vì chỉ là hàm bao bọc gọi `"\n".join(report_lines(category))`.

---

## 3. Cây danh mục Tháng 6 & Thứ tự lời gọi `report_lines`

```text
[1] Tháng 6 (level 0)
 ├── [2] Ăn uống (level 1)
 │    └── [3] Cà phê (level 2)
 ├── [4] Di chuyển (level 1)
 │    ├── [5] Xe ôm (level 2)
 │    └── [6] Xăng (level 2)
 ├── [7] Hóa đơn (level 1)
 └── [8] Giải trí (level 1)
```

- **Vì sao thứ tự lời gọi `[1] → [8]` chính là thứ tự dòng của báo cáo?**
  Vì `report_lines` thực hiện **duyệt tiền thứ tự (pre-order traversal)**: ngay khi bước vào một danh mục, nó thêm dòng của **chính danh mục cha** vào `lines` trước, rồi mới lần lượt đi sâu vào từng danh mục con từ trái sang phải. Do đó thứ tự gọi hàm trùng khớp 100% với thứ tự các dòng từ trên xuống dưới trong báo cáo.

---

## 4. Cơ chế trả về sớm và truyền `None` / đường dẫn trong `find_path`

- Khi tìm trong một danh mục, `find_path` kiểm tra tên của chính nó trước; nếu khớp thì trả `cat_name` ngay.
- Nếu chưa khớp, hàm duyệt lần lượt từng danh mục con:
  - Nếu nhánh con **không có** tên cần tìm → nhánh con trả `None` → vòng lặp bỏ qua nhánh đó và tiếp tục sang nhánh con kế tiếp.
  - Nếu nhánh con **tìm thấy** → nhánh con trả về chuỗi `sub_path` (khác `None`) → tầng cha lập tức nối `f"{cat_name} > {sub_path}"` và **`return` ngay**, không duyệt các nhánh phía sau nữa.
- Cơ chế này vừa bảo đảm **dừng sớm** ngay khi tìm thấy, vừa bảo đảm khi có 2 danh mục trùng tên (Bẫy 4) sẽ luôn lấy **danh mục đứng trước trong báo cáo**.

---

## 5. Phân tích Độ phức tạp & Cách tối ưu `report_lines`

Gọi `N` là tổng số phần tử (gồm cả nút danh mục lẫn số tiền) và `D` là độ sâu (số cấp) của cây:

| Hàm | Thời gian (Big-O) | Bộ nhớ phụ (kể cả Call Stack) |
|---|---|---|
| `category_total` | `O(N)` (mỗi phần tử thăm đúng 1 lần) | `O(D)` |
| `find_path` | `O(N)` (xấu nhất duyệt hết cây) | `O(D)` |
| `report_lines` | `O(N × D)` (mỗi danh mục lại gọi `category_total` duyệt lại cây con) | `O(N + D)` |
| `category_report` | `O(N × D)` (theo `report_lines`) | `O(N + D)` |

- **Phân tích cây sâu `D` cấp (mỗi cấp 1 danh mục + 1 số tiền):**
  - Danh mục cấp 1 cộng `D` số tiền; cấp 2 cộng `D - 1` số tiền; ...; cấp `D` cộng `1` số tiền.
  - Tổng số lần cộng = `D + (D - 1) + ... + 1 = D(D + 1) / 2` → **`O(D²)`** (với `D = 300` là `45.150` phép cộng thay vì `300`).
- **Cách giảm xuống `O(N)`:** Viết một hàm đệ quy phụ `build_report(category, level)` trả về **đồng thời cặp `(tổng_tiền, danh_sách_dòng)`** trong **một lần duyệt duy nhất**: tính tổng các con xong rồi ghép dòng của cha lên trước `child_lines`, mỗi phần tử chỉ bị cộng đúng 1 lần (`O(N)`).

---

## 6. Nghiên cứu mở rộng: Định dạng JSON & module `json` (`nghien_cuu.py`)

### 6.1. JSON biểu diễn dữ liệu lồng nhau như thế nào? Có kiểu `tuple` không?
- **JSON (JavaScript Object Notation)** là định dạng văn bản trao đổi dữ liệu phổ biến, hỗ trợ cấu trúc lồng nhau nhiều cấp thông qua hai kiểu tổng hợp: **Object** (`{"key": value}` — tương ứng `dict` trong Python) và **Array** (`[...]` — tương ứng `list` trong Python), cùng các kiểu cơ bản: chuỗi, số, boolean (`true`/`false`) và `null`.
- **JSON KHÔNG có kiểu `tuple`:** Khi dùng `json.dumps()` chuyển `tuple` của Python sang JSON, nó được biến thành JSON Array (`[...]`); ngược lại khi đọc bằng `json.loads()`, mọi JSON Array đều trở thành `list` và mọi JSON Object trở thành `dict`.
- Vì vậy, để chuyển cây danh mục từ JSON (dạng `{"name": "...", "items": [...]}`) sang cấu trúc `(tên, list)` của `danh_muc.py`, ta viết hàm đệ quy `json_to_category(node)` duyệt `node["items"]`: nếu phần tử là `dict` thì đệ quy chuyển thành `tuple`, còn nếu là số tiền thì giữ nguyên.

### 6.2. Kết quả chạy kiểm chứng (`python nghien_cuu.py`)
```text
=== BÁO CÁO CHI TIÊU THÁNG 7 (TỪ JSON) ===
Tháng 7: 745.000đ
  Ăn uống: 325.000đ
    Trà sữa & Cà phê: 80.000đ
  Di chuyển: 140.000đ
    Xăng: 120.000đ
    Gửi xe: 20.000đ
  Học tập: 280.000đ
  Du lịch: 0đ
```

### 6.3. Nguồn tham khảo
- Tài liệu chính thức Python — module `json` (`json.loads`, `json.dumps` & bảng chuyển đổi kiểu dữ liệu): https://docs.python.org/3/library/json.html
- *Ghi chú AI (AI-1):* Có tham khảo tổng quan về ánh xạ kiểu dữ liệu giữa JSON và Python; tự xây dựng dữ liệu JSON tháng 7, viết `nghien_cuu.py` và chạy kiểm chứng trực tiếp trên máy.
