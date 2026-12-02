"""Nghiệp vụ kiểm tra mã voucher phát trùng trong một đợt khuyến mãi của Lazada.

Mỗi voucher là một list: [mã voucher, giá trị (nghìn đồng)]. Voucher được phát từ nhiều máy chủ nên một mã có thể bị phát nhiều lần.
"""
import timeit

SAMPLE_VOUCHERS = [
    ["LZ8K2Q1A", 50], ["LZ3M9P0B", 20], ["LZ8K2Q1A", 50], ["LZ7T4R2C", 100],
    ["LZ3M9P0B", 20], ["LZ1X5W6D", 10], ["LZ8K2Q1A", 50],
]
VALUES = (10, 20, 50, 100)


def make_vouchers():
    """Có sẵn. Trả về bản sao lô voucher mẫu."""
    return [v[:] for v in SAMPLE_VOUCHERS]


def make_big_vouchers(n):
    """Có sẵn. Lô giả lập n voucher, khoảng 1% số mã bị phát trùng."""
    return [[f"LZ{(k * 7919) % (n - n // 100):06d}", 10] for k in range(n)]


def issue(vouchers, code_text, value_text):
    """Phát thêm một voucher vào cuối lô (mã trùng vẫn được phát), trả về voucher. Lỗi (lô giữ nguyên):
    "Mã voucher phải có 8 ký tự chữ hoặc số, bắt đầu bằng LZ", "Giá trị phải là 10, 20, 50 hoặc 100 (nghìn đồng)".
    Độ phức tạp thời gian: O(1); bộ nhớ phụ: O(1).
    """
    code = code_text.strip().upper()
    if len(code) != 8 or not code.startswith("LZ") or not code.isalnum() or not code.isascii():
        raise ValueError("Mã voucher phải có 8 ký tự chữ hoặc số, bắt đầu bằng LZ")

    val_str = value_text.strip()
    if not val_str.isdigit() or int(val_str) not in VALUES:
        raise ValueError("Giá trị phải là 10, 20, 50 hoặc 100 (nghìn đồng)")

    voucher = [code, int(val_str)]
    vouchers.append(voucher)
    return voucher


def total_value(vouchers):
    """Tổng giá trị lô (nghìn đồng).
    Độ phức tạp thời gian: O(n); bộ nhớ phụ: O(1).
    """
    total = 0
    for voucher in vouchers:
        total += voucher[1]
    return total


def find_duplicates_v1(vouchers):
    """Giải pháp 1 (Duyệt và đếm từng mã trên toàn lô):
    - Ý tưởng: Duyệt từng voucher; nếu mã chưa từng xét (không nằm trong seen) thì
      đếm số lần xuất hiện của mã đó trong toàn bộ lô; nếu >= 2 thì thêm vào kết quả.
      Cuối cùng sắp xếp kết quả theo mã tăng dần.
    - Không dùng dict, set, collections; không sửa vouchers.
    - Độ phức tạp thời gian: O(n^2); bộ nhớ phụ: O(n).
    """
    seen = []
    result = []
    for voucher in vouchers:
        code = voucher[0]
        if code not in seen:
            seen.append(code)
            count = 0
            for item in vouchers:
                if item[0] == code:
                    count += 1
            if count >= 2:
                result.append((code, count))
    return sorted(result)


def find_duplicates_v2(vouchers):
    """Giải pháp 2 (Trích mã, sắp xếp bản sao rồi gom nhóm liền kề):
    - Ý tưởng: Trích danh sách mã voucher ra bản sao mới và sắp xếp tăng dần bằng sorted().
      Các mã giống nhau sẽ đứng sát cạnh nhau nên chỉ cần duyệt một lần để đếm số lần lặp.
    - Không dùng dict, set, collections; không sửa vouchers.
    - Độ phức tạp thời gian: O(n log n); bộ nhớ phụ: O(n).
    """
    if len(vouchers) < 2:
        return []

    codes = sorted(voucher[0] for voucher in vouchers)
    result = []
    current_code = codes[0]
    count = 1

    for i in range(1, len(codes)):
        if codes[i] == current_code:
            count += 1
        else:
            if count >= 2:
                result.append((current_code, count))
            current_code = codes[i]
            count = 1

    if count >= 2:
        result.append((current_code, count))

    return result


def benchmark(sizes, number=1):
    """Với từng n trong sizes, trên make_big_vouchers(n): đo bằng timeit một lần mỗi giải pháp (ms).
    Trả về list bộ (n, ms giải pháp 1, ms giải pháp 2).
    """
    rows = []
    for n in sizes:
        sample = make_big_vouchers(n)
        ms_v1 = timeit.timeit(lambda: find_duplicates_v1(sample), number=number) * 1000 / number
        ms_v2 = timeit.timeit(lambda: find_duplicates_v2(sample), number=number) * 1000 / number
        rows.append((n, ms_v1, ms_v2))
    return rows
