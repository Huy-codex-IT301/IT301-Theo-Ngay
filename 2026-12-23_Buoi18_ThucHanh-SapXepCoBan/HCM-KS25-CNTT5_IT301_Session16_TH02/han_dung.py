"""Quản lý lô thuốc theo hạn dùng ở nhà thuốc Pharmacity: hết hạn trước, xuất trước."""


def make_lots():
    """Có sẵn. Dữ liệu mẫu: list các lô [mã lô, tên thuốc, hạn dùng YYYY-MM-DD] theo thứ tự nhập kho."""
    return [["L01", "Paracetamol 500mg", "2027-03-15"], ["L02", "Vitamin C", "2026-11-30"],
            ["L03", "Oresol", "2027-01-10"], ["L04", "Siro ho", "2026-08-05"]]


def check_date(text):
    """Ngày dạng YYYY-MM-DD, năm 2020-2040, tháng 01-12, ngày 01-31; trả chuỗi đã bỏ khoảng trắng; sai thì ValueError."""
    cleaned = text.strip()
    if len(cleaned) != 10 or cleaned[4] != "-" or cleaned[7] != "-":
        raise ValueError("Ngày phải có dạng YYYY-MM-DD hợp lệ")
    year_str, month_str, day_str = cleaned[:4], cleaned[5:7], cleaned[8:10]
    if not (year_str.isascii() and year_str.isdigit()
            and month_str.isascii() and month_str.isdigit()
            and day_str.isascii() and day_str.isdigit()):
        raise ValueError("Ngày phải có dạng YYYY-MM-DD hợp lệ")
    year = int(year_str)
    month = int(month_str)
    day = int(day_str)
    if not (2020 <= year <= 2040 and 1 <= month <= 12 and 1 <= day <= 31):
        raise ValueError("Ngày phải có dạng YYYY-MM-DD hợp lệ")
    return cleaned


def add_lot(lots, code, drug, date_text):
    """Nhập lô mới vào cuối; mã lô viết hoa, không trùng; trả mã lô."""
    lot_code = code.strip().upper()
    if not lot_code:
        raise ValueError("Mã lô không được để trống")
    for lot in lots:
        if lot[0] == lot_code:
            raise ValueError(f"Mã lô đã có: {lot_code}")
    drug_name = drug.strip()
    if not drug_name:
        raise ValueError("Tên thuốc không được để trống")
    expiry_date = check_date(date_text)
    lots.append([lot_code, drug_name, expiry_date])
    return lot_code


def sort_by_expiry(lots):
    """List MỚI các lô xếp hạn dùng tăng dần, cùng hạn thì theo mã lô; Insertion sort, không sửa lots."""
    result = [lot[:] for lot in lots]
    # Chèn từng phần tử vào đúng vị trí trong đoạn đầu đã xếp
    for i in range(1, len(result)):
        current = result[i]
        current_key = (current[2], current[0])
        j = i - 1
        while j >= 0 and (result[j][2], result[j][0]) > current_key:
            result[j + 1] = result[j]
            j -= 1
        result[j + 1] = current
    return result


def next_to_sell(lots):
    """Lấy ra lô có hạn dùng sớm nhất (cùng hạn: mã nhỏ hơn) để bán trước; trả lô đó."""
    if not lots:
        raise ValueError("Kho trống")
    # Tìm vị trí lô có cặp (hạn dùng, mã lô) nhỏ nhất
    best_idx = 0
    best_key = (lots[0][2], lots[0][0])
    for i in range(1, len(lots)):
        key = (lots[i][2], lots[i][0])
        if key < best_key:
            best_key = key
            best_idx = i
    return lots.pop(best_idx)


def expired(lots, today_text):
    """Các lô có hạn dùng TRƯỚC ngày today, xếp theo hạn dùng."""
    today = check_date(today_text)
    # Chỉ tính lô có hạn dùng nhỏ hơn hẳn ngày kiểm tra
    expired_lots = [lot[:] for lot in lots if lot[2] < today]
    return sort_by_expiry(expired_lots)
