"""DEMO NHÓM 6: Các lỗi thường gặp khi viết hàm đệ quy & Cách gỡ lỗi / khắc phục.
Chạy trực tiếp khi thuyết trình: python demo_nhom6_de_quy.py
"""


# =====================================================================
# VÍ DỤ 1: Base Case quá hẹp -> RecursionError khi n = 0
# =====================================================================
def sum_to_loi_1(n):
    if n == 1:                  # LỖI: chỉ dừng ở 1, bỏ sót n = 0
        return 1
    return n + sum_to_loi_1(n - 1)


def sum_to_dung_1(n):
    if n <= 0:                  # SỬA: chặn cả n = 0 và số âm
        return 0
    return n + sum_to_dung_1(n - 1)


# =====================================================================
# VÍ DỤ 2: Quên từ khóa return -> TypeError với NoneType
# =====================================================================
def sum_to_loi_2(n):
    if n <= 0:
        return 0
    n + sum_to_loi_2(n - 1)     # LỖI: quên từ khóa return -> trả về None


def sum_to_dung_2(n):
    if n <= 0:
        return 0
    return n + sum_to_dung_2(n - 1)  # SỬA: thêm return


# =====================================================================
# VÍ DỤ 3: Sai giá trị Base Case -> Không báo lỗi nhưng ra sai kết quả
# =====================================================================
def giai_thua_loi_3(n):
    if n == 0:
        return 0                # LỖI: 0! = 1, trả 0 làm cả tích = 0
    return n * giai_thua_loi_3(n - 1)


def giai_thua_dung_3(n):
    if n <= 1:
        return 1                # SỬA: trả về 1
    return n * giai_thua_dung_3(n - 1)


# =====================================================================
# VÍ DỤ 4: Gọi quá sâu vượt giới hạn Call Stack (~1000) -> RecursionError
# =====================================================================
def sum_to_vong_lap(n):
    """SỬA cho n lớn (vd n = 5000): chuyển sang vòng lặp, bộ nhớ O(1)."""
    total = 0
    for i in range(1, n + 1):
        total += i
    return total


if __name__ == "__main__":
    print("=== DEMO 1: Base Case quá hẹp (n = 0) ===")
    print("  sum_to_loi_1(3) =", sum_to_loi_1(3), " (n=3 vẫn đúng!)")
    try:
        sum_to_loi_1(0)
    except RecursionError as e:
        print("  sum_to_loi_1(0) -> BÁO LỖI:", type(e).__name__, "-", e)
    print("  Sau khi sửa -> sum_to_dung_1(0) =", sum_to_dung_1(0), "| sum_to_dung_1(3) =", sum_to_dung_1(3))

    print("\n=== DEMO 2: Quên từ khóa return ===")
    try:
        sum_to_loi_2(3)
    except TypeError as e:
        print("  sum_to_loi_2(3) -> BÁO LỖI:", type(e).__name__, "-", e)
    print("  Sau khi sửa -> sum_to_dung_2(3) =", sum_to_dung_2(3))

    print("\n=== DEMO 3: Sai giá trị Base Case (Giai thừa) ===")
    print("  giai_thua_loi_3(4) =", giai_thua_loi_3(4), " (không crash nhưng SAI, phải là 24!)")
    print("  Sau khi sửa -> giai_thua_dung_3(4) =", giai_thua_dung_3(4))

    print("\n=== DEMO 4: Vượt giới hạn Call Stack (n = 5000) ===")
    try:
        sum_to_dung_1(5000)
    except RecursionError as e:
        print("  sum_to_dung_1(5000) -> BÁO LỖI:", type(e).__name__, "-", e)
    print("  Sau khi chuyển sang vòng lặp -> sum_to_vong_lap(5000) =", sum_to_vong_lap(5000))
