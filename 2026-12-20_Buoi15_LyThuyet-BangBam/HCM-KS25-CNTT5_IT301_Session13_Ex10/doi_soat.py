"""Đối soát cuối ngày giữa nhật ký chuyến đi và nhật ký thanh toán của Xanh SM."""


def normalize(code):
    """Có sẵn. Mã chuyến chuẩn: bỏ khoảng trắng hai đầu, chữ in hoa."""
    return code.strip().upper()


def reconcile(trips, payments):
    """Trả dict ba danh sách: "chua_thanh_toan", "khong_co_chuyen", "thanh_toan_trung"."""
    # Lưu tập mã chuyến để tra cứu tồn tại trong O(1) trung bình và giữ thứ tự xuất hiện đầu tiên
    trip_set = set()
    trip_order = []
    for raw_code in trips:
        code = normalize(raw_code)
        if code not in trip_set:
            trip_set.add(code)
            trip_order.append(code)

    # Đếm số lần thanh toán bằng dict (O(1) trung bình) và giữ thứ tự xuất hiện đầu tiên trong payments
    payment_counts = {}
    payment_order = []
    for raw_code, _ in payments:
        code = normalize(raw_code)
        if code not in payment_counts:
            payment_counts[code] = 1
            payment_order.append(code)
        else:
            payment_counts[code] += 1

    # Chuyến có trong trips nhưng không xuất hiện trong payment_counts (giữ thứ tự trips)
    chua_thanh_toan = [code for code in trip_order if code not in payment_counts]
    # Mã xuất hiện trong payments nhưng không có trong trip_set (giữ thứ tự payments)
    khong_co_chuyen = [code for code in payment_order if code not in trip_set]
    # Mã có từ 2 lần thanh toán trở lên, dù có trong trips hay không (giữ thứ tự payments)
    thanh_toan_trung = [code for code in payment_order if payment_counts[code] >= 2]

    return {
        "chua_thanh_toan": chua_thanh_toan,
        "khong_co_chuyen": khong_co_chuyen,
        "thanh_toan_trung": thanh_toan_trung,
    }


def _format_line(label, items):
    if not items:
        return f"{label} (0): không có"
    return f"{label} ({len(items)}): " + ", ".join(items)


def report(result):
    """Các dòng báo cáo đối soát (list chuỗi)."""
    return [
        _format_line("Chưa thanh toán", result["chua_thanh_toan"]),
        _format_line("Thanh toán không có chuyến", result["khong_co_chuyen"]),
        _format_line("Thanh toán trùng", result["thanh_toan_trung"]),
    ]


if __name__ == "__main__":
    trips = ["CX0001", "CX0002", "cx0003 ", "CX0004", "CX0002", "CX0005"]
    payments = [("CX0001", 125000), ("CX0003", 48000), ("CX0009", 61000), ("cx0001", 125000),
                ("CX0005", 230000), ("CX0001", 125000), ("CX0009", 61000)]
    for line in report(reconcile(trips, payments)):
        print(line)
    big_trips = ["CX%06d" % i for i in range(200000)]
    big_payments = [("CX%06d" % i, 50000) for i in range(1000, 201000)]
    big = reconcile(big_trips, big_payments)
    print("Ngày lớn:", len(big["chua_thanh_toan"]), len(big["khong_co_chuyen"]), len(big["thanh_toan_trung"]))
