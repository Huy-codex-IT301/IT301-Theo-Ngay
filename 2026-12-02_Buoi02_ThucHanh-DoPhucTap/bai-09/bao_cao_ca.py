"""Nghiệp vụ sổ đơn trong ca và báo cáo cuối ca của cửa hàng The Coffee House Hồ Con Rùa.

Mỗi đơn là một list: [mã đơn, tên món, số ly]. Sổ xếp theo thời gian, cũ trước mới sau.
"""
import timeit

DRINKS = ["Cà phê sữa đá", "Trà đào cam sả", "Bạc xỉu", "Trà sữa oolong", "Cold brew"]
SAMPLE_ORDERS = [
    ["TCH0001", "Bạc xỉu", 2], ["TCH0002", "Trà đào cam sả", 1], ["TCH0003", "Cà phê sữa đá", 3],
    ["TCH0004", "Bạc xỉu", 1], ["TCH0005", "Trà đào cam sả", 3], ["TCH0006", "Cold brew", 1],
]


def make_orders():
    """Có sẵn. Trả về bản sao sổ đơn mẫu."""
    return [o[:] for o in SAMPLE_ORDERS]


def make_big_orders(n):
    """Có sẵn. Sổ giả lập n đơn với 30 món khác nhau."""
    return [[f"TCH{k + 1:04d}", f"Món {(k * 7) % 30}", 1 + k % 4] for k in range(n)]


def report_slow(orders, top):
    """Có sẵn. Bản cũ đang chạy, KHÔNG sửa. Trả về bộ (tổng số ly, số món khác nhau, món bán nhiều ly nhất
    (bằng nhau lấy món xuất hiện trước trong sổ; sổ rỗng là None), số ly của món đó, list mã của top đơn gần nhất, mới nhất trước)."""
    drinks = []
    for order in orders:
        if order[1] not in drinks:
            drinks = drinks + [order[1]]
    best, best_cups = None, 0
    for drink in drinks:
        cups = 0
        for order in orders:
            if order[1] == drink:
                cups += order[2]
        if cups > best_cups:
            best, best_cups = drink, cups
    total = 0
    for order in orders:
        total += order[2]
    recent = []
    for order in orders:
        recent.insert(0, order[0])
    while len(recent) > top:
        recent.pop()
    return total, len(drinks), best, best_cups, recent


def report_fast(orders, top):
    """Cùng kết quả với report_slow cho mọi sổ và mọi top >= 0; 200.000 đơn trong 2 giây; không sửa orders.
    Không gọi report_slow; không dùng insert(0, ...), pop(0), nối list bằng + trong vòng lặp; không dùng dict, set.
    - Ý tưởng: Duyệt một lần tính tổng ly và trích (tên món, vị trí xuất hiện, số ly), sắp xếp theo (tên món, vị trí)
      để các đơn cùng món đứng liền kề và giữ được vị trí xuất hiện đầu tiên; duyệt một lần gom số ly từng món
      và chọn món bán chạy nhất (bằng ly ưu tiên vị trí đầu tiên nhỏ hơn). Lấy top đơn gần nhất bằng duyệt ngược cuối sổ.
    - Độ phức tạp thời gian: O(n log n); bộ nhớ phụ: O(n).
    """
    n = len(orders)
    if n == 0:
        return 0, 0, None, 0, []

    total = 0
    items = []
    for idx in range(n):
        order = orders[idx]
        total += order[2]
        items.append((order[1], idx, order[2]))

    items.sort()

    num_drinks = 0
    best_drink = None
    best_cups = 0
    best_first_idx = n

    cur_drink = items[0][0]
    cur_first_idx = items[0][1]
    cur_cups = items[0][2]

    for i in range(1, n):
        drink_name, first_idx, cups = items[i]
        if drink_name == cur_drink:
            cur_cups += cups
        else:
            num_drinks += 1
            if cur_cups > best_cups or (cur_cups == best_cups and cur_first_idx < best_first_idx):
                best_drink = cur_drink
                best_cups = cur_cups
                best_first_idx = cur_first_idx
            cur_drink = drink_name
            cur_first_idx = first_idx
            cur_cups = cups

    num_drinks += 1
    if cur_cups > best_cups or (cur_cups == best_cups and cur_first_idx < best_first_idx):
        best_drink = cur_drink
        best_cups = cur_cups

    recent = []
    if top > 0:
        start = n - top
        if start < 0:
            start = 0
        for i in range(n - 1, start - 1, -1):
            recent.append(orders[i][0])

    return total, num_drinks, best_drink, best_cups, recent


def next_code(orders):
    """Mã đơn tiếp theo: "TCH" + số thứ tự 4 chữ số, số thứ tự = số đơn hiện có + 1.
    Độ phức tạp thời gian: O(1); bộ nhớ phụ: O(1).
    """
    return f"TCH{len(orders) + 1:04d}"


def add_order(orders, drink_text, cups_text):
    """Ghi đơn mới vào cuối sổ, trả về đơn. drink_text là số thứ tự món trong DRINKS (1-5).
    Lỗi (sổ giữ nguyên): "Món phải là số từ 1 đến 5", "Số ly phải là số nguyên từ 1 đến 20".
    Độ phức tạp thời gian: O(1); bộ nhớ phụ: O(1).
    """
    d_str = drink_text.strip()
    if not d_str.isdigit() or not (1 <= int(d_str) <= len(DRINKS)):
        raise ValueError("Món phải là số từ 1 đến 5")

    c_str = cups_text.strip()
    if not c_str.isdigit() or not (1 <= int(c_str) <= 20):
        raise ValueError("Số ly phải là số nguyên từ 1 đến 20")

    order = [next_code(orders), DRINKS[int(d_str) - 1], int(c_str)]
    orders.append(order)
    return order


def find_order(orders, code):
    """Đơn có mã code (không phân biệt hoa thường) hoặc None.
    Độ phức tạp thời gian: Tốt nhất O(1), Xấu nhất O(n); bộ nhớ phụ: O(1).
    """
    target = code.strip().upper()
    for order in orders:
        if order[0].upper() == target:
            return order
    return None


def benchmark(sizes, number=1):
    """Với từng n trong sizes, trên make_big_orders(n) và top = 3: đo bằng timeit một lần report_slow và report_fast (ms).
    Trả về list bộ (n, ms bản cũ, ms bản mới).
    """
    rows = []
    for n in sizes:
        sample = make_big_orders(n)
        ms_slow = timeit.timeit(lambda: report_slow(sample, 3), number=number) * 1000 / number
        ms_fast = timeit.timeit(lambda: report_fast(sample, 3), number=number) * 1000 / number
        rows.append((n, ms_slow, ms_fast))
    return rows
