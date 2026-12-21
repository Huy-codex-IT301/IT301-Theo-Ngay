"""Giỏ hàng Hasaki: gộp sản phẩm trùng, giữ thứ tự thêm, đo bộ nhớ list, set, dict."""
import sys

MAX_QTY = 50


def parse_line(text):
    """(SKU in hoa, số lượng) từ chuỗi "SKU xSỐ"; SKU 4 đến 10 chữ cái hoặc chữ số, số lượng 1 đến 50."""
    raw = text.strip()
    parts = raw.split()
    if len(parts) != 2:
        raise ValueError(f"Dòng sản phẩm sai dạng: {raw}")

    sku = parts[0].upper()
    if not (4 <= len(sku) <= 10 and sku.isascii() and sku.isalnum()):
        raise ValueError(f"Dòng sản phẩm sai dạng: {raw}")

    qty_token = parts[1]
    if len(qty_token) < 2 or qty_token[0] not in ("x", "X"):
        raise ValueError(f"Dòng sản phẩm sai dạng: {raw}")
    qty_digits = qty_token[1:]
    if not (qty_digits.isascii() and qty_digits.isdigit()):
        raise ValueError(f"Dòng sản phẩm sai dạng: {raw}")
    qty = int(qty_digits)
    if qty < 1 or qty > MAX_QTY:
        raise ValueError(f"Dòng sản phẩm sai dạng: {raw}")

    return (sku, qty)


def add_item(cart, text):
    """Thêm vào giỏ (dict SKU -> số lượng, giữ thứ tự thêm lần đầu); trả (SKU, số lượng mới)."""
    sku, qty = parse_line(text)
    # dict tra cứu/cập nhật trong O(1) trung bình và giữ nguyên thứ tự thêm khóa lần đầu
    new_qty = cart.get(sku, 0) + qty
    if new_qty > MAX_QTY:
        raise ValueError(f"Mỗi sản phẩm tối đa {MAX_QTY} cái: {sku}")
    cart[sku] = new_qty
    return (sku, new_qty)


def remove_item(cart, sku_text):
    """Bỏ sản phẩm khỏi giỏ; trả số lượng đã bỏ."""
    sku = sku_text.strip().upper()
    if sku not in cart:
        raise ValueError(f"Giỏ không có {sku}")
    return cart.pop(sku)


def merge_lines(cart, pasted):
    """Gộp nhiều dòng cách nhau dấu chấm phẩy vào giỏ; kiểm tra hết trước khi thêm (lỗi thì giỏ không đổi). Trả số dòng."""
    parsed = []
    preview = {}
    for raw in pasted.split(";"):
        sku, qty = parse_line(raw)
        next_qty = preview.get(sku, cart.get(sku, 0)) + qty
        if next_qty > MAX_QTY:
            raise ValueError(f"Mỗi sản phẩm tối đa {MAX_QTY} cái: {sku}")
        preview[sku] = next_qty
        parsed.append((sku, qty))

    for sku, qty in parsed:
        cart[sku] = cart.get(sku, 0) + qty
    return len(parsed)


def memory_report(sizes):
    """Mỗi n: (n, byte list, byte set, byte dict) của riêng vùng chứa với n SKU khác nhau (sys.getsizeof)."""
    rows = []
    for n in sizes:
        sku_list = ["HS%06d" % i for i in range(n)]
        sku_set = set(sku_list)
        sku_dict = {sku: 1 for sku in sku_list}
        rows.append((n, sys.getsizeof(sku_list), sys.getsizeof(sku_set), sys.getsizeof(sku_dict)))
    return rows
