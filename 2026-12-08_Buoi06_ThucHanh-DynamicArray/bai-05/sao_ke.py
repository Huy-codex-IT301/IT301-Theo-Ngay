"""Nghiệp vụ sao kê tài khoản trên ứng dụng MB Bank.

Lịch sử giao dịch là list, cũ trước mới sau; mỗi giao dịch là [mã, nội dung, số tiền] (số tiền âm là tiền ra).
Sao kê hiển thị mới nhất trước.
"""
import sys
import timeit

SAMPLE = [
    ["MB001", "Lương tháng 10", 15000000], ["MB002", "Tiền điện", -650000], ["MB003", "Chuyển khoản cho mẹ", -2000000],
    ["MB004", "Hoàn tiền Shopee", 120000], ["MB005", "Tiền nhà", -4500000],
]


def make_txs():
    """Có sẵn. Trả về bản sao lịch sử mẫu."""
    return [t[:] for t in SAMPLE]


def make_big_txs(n):
    """Có sẵn. Lịch sử giả lập n giao dịch."""
    return [[f"MB{k + 1:06d}", "Giao dịch", (k % 7 - 3) * 10000] for k in range(n)]


def money(amount):
    """Có sẵn. -650000 -> "-650.000đ", 120000 -> "+120.000đ"."""
    return ("+" if amount > 0 else "-") + f"{abs(amount):,}".replace(",", ".") + "đ"


def statement_slow(txs):
    """Có sẵn. Bản cũ: list mọi giao dịch, mới nhất trước, dựng bằng insert(0, ...)."""
    result = []
    for tx in txs:
        result.insert(0, tx)
    return result


def add_tx(txs, content, amount_text):
    """Ghi giao dịch vào cuối, mã "MB" + số thứ tự 3 chữ số (ít nhất). Lỗi (lịch sử giữ nguyên):
    "Nội dung không được để trống", "Số tiền phải là số nguyên khác 0 (âm là tiền ra)".
    - Thời gian: O(1) khấu hao; bộ nhớ phụ: O(1).
    """
    cleaned_content = content.strip()
    if not cleaned_content:
        raise ValueError("Nội dung không được để trống")

    amt_str = amount_text.strip()
    digits = amt_str[1:] if amt_str.startswith(("+", "-")) else amt_str
    if not digits or not digits.isdigit() or int(amt_str) == 0:
        raise ValueError("Số tiền phải là số nguyên khác 0 (âm là tiền ra)")

    amount = int(amt_str)
    tx = [f"MB{len(txs) + 1:03d}", cleaned_content, amount]
    txs.append(tx)
    return tx


def latest_first(txs, k):
    """List k giao dịch gần nhất, mới nhất trước (k lớn hơn số giao dịch thì trả tất cả). Đọc theo chỉ số từ cuối, dùng append;
    không dùng insert, reverse, [::-1], reversed. Không làm đổi txs.
    - Thời gian: O(min(k, n)); bộ nhớ phụ: O(min(k, n)).
    """
    if k <= 0 or not txs:
        return []
    n = len(txs)
    start = n - k
    if start < 0:
        start = 0
    result = []
    for idx in range(n - 1, start - 1, -1):
        result.append(txs[idx])
    return result


def capacity_steps(n):
    """Thêm lần lượt n phần tử (số 0) vào một list rỗng; trả về list bộ (số phần tử, sys.getsizeof) tại lúc bắt đầu
    và mỗi khi getsizeof thay đổi (tức là list vừa chuyển sang vùng nhớ lớn hơn).
    - Thời gian: O(n); bộ nhớ phụ: O(n).
    """
    data = []
    last_bytes = sys.getsizeof(data)
    steps = [(0, last_bytes)]
    for count in range(1, n + 1):
        data.append(0)
        cur_bytes = sys.getsizeof(data)
        if cur_bytes != last_bytes:
            steps.append((count, cur_bytes))
            last_bytes = cur_bytes
    return steps


def benchmark(sizes, number=3):
    """Với từng n trong sizes, trên make_big_txs(n): đo bằng timeit một lần statement_slow và một lần latest_first(txs, n) (ms).
    Trả về list bộ (n, ms bản cũ, ms bản mới)."""
    rows = []
    for n in sizes:
        sample = make_big_txs(n)
        ms_slow = timeit.timeit(lambda: statement_slow(sample), number=number) * 1000 / number
        ms_fast = timeit.timeit(lambda: latest_first(sample, n), number=number) * 1000 / number
        rows.append((n, ms_slow, ms_fast))
    return rows
