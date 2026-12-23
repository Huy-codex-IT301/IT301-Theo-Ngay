"""Xếp sản phẩm theo giá ở Điện Máy Xanh bằng ba thuật toán, đếm phép so sánh và đo thời gian."""
import random
import timeit

ALGORITHMS = ["selection", "bubble", "insertion"]


def make_products():
    """Có sẵn. Dữ liệu mẫu: list [mã, tên, giá (nghìn đồng)] theo thứ tự nhập."""
    return [["DMX104", "Nồi cơm điện", 1290], ["DMX101", "Quạt đứng", 690], ["DMX107", "Máy xay sinh tố", 890],
            ["DMX102", "Bàn ủi hơi nước", 690], ["DMX110", "Lò vi sóng", 2190]]


def add_product(products, code, name, price_text):
    """Thêm sản phẩm; mã DMX + 3 chữ số, không trùng; giá nguyên từ 10 đến 100000; trả mã."""
    prod_code = code.strip().upper()
    if (len(prod_code) != 6 or not prod_code.startswith("DMX")
            or not (prod_code[3:].isascii() and prod_code[3:].isdigit())):
        raise ValueError("Mã phải có dạng DMX và 3 chữ số")
    for product in products:
        if product[0] == prod_code:
            raise ValueError(f"Mã đã có: {prod_code}")
    prod_name = name.strip()
    if not prod_name:
        raise ValueError("Tên sản phẩm không được để trống")
    try:
        price = int(str(price_text).strip())
    except ValueError:
        raise ValueError("Giá phải là số nguyên từ 10 đến 100000")
    if not (10 <= price <= 100000):
        raise ValueError("Giá phải là số nguyên từ 10 đến 100000")
    products.append([prod_code, prod_name, price])
    return prod_code


def sort_products(products, algorithm):
    """(list MỚI xếp giá tăng dần, số phép so sánh hai sản phẩm) theo thuật toán đã chọn; không sửa products."""
    if algorithm not in ALGORITHMS:
        raise ValueError("Thuật toán phải là selection, bubble hoặc insertion")
    result = [item[:] for item in products]
    n = len(result)
    comparisons = 0

    if algorithm == "selection":
        for i in range(n - 1):
            min_idx = i
            for j in range(i + 1, n):
                comparisons += 1
                if (result[j][2], result[j][0]) < (result[min_idx][2], result[min_idx][0]):
                    min_idx = j
            if min_idx != i:
                result[i], result[min_idx] = result[min_idx], result[i]

    elif algorithm == "bubble":
        for i in range(n - 1):
            swapped = False
            for j in range(n - 1 - i):
                comparisons += 1
                if (result[j + 1][2], result[j + 1][0]) < (result[j][2], result[j][0]):
                    result[j], result[j + 1] = result[j + 1], result[j]
                    swapped = True
            if not swapped:
                break

    elif algorithm == "insertion":
        for i in range(1, n):
            current = result[i]
            current_key = (current[2], current[0])
            j = i - 1
            while j >= 0:
                comparisons += 1
                if (result[j][2], result[j][0]) > current_key:
                    result[j + 1] = result[j]
                    j -= 1
                else:
                    break
            result[j + 1] = current

    return result, comparisons


def bench(sizes):
    """Mỗi n trong sizes một dòng (n, ms selection, ms bubble, ms insertion): xếp n sản phẩm ngẫu nhiên (hạt giống 5), mỗi cách 1 lần."""
    rows = []
    for n in sizes:
        # Dựng dữ liệu ngẫu nhiên ngoài phần đo thời gian để cả 3 thuật toán nhận cùng đầu vào
        rng = random.Random(5)
        sample_products = [
            [f"DMX{idx % 1000:03d}", f"Sản phẩm {idx}", rng.randint(10, 100000)]
            for idx in range(n)
        ]
        timings = []
        for alg in ALGORITHMS:
            elapsed_ms = timeit.timeit(lambda a=alg: sort_products(sample_products, a), number=1) * 1000
            timings.append(elapsed_ms)
        rows.append((n, timings[0], timings[1], timings[2]))
    return rows
