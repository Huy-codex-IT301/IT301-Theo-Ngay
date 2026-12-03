"""Đếm số cách ghép thẻ quà tặng để thanh toán trên ví MoMo."""


def clean_values(values):
    """List mệnh giá hợp lệ (số nguyên dương), mỗi mệnh giá một lần, xếp tăng dần.
    - Không dùng set hay dict; không sửa list values gốc.
    - Độ phức tạp thời gian: O(m log m) với m = len(values); bộ nhớ phụ: O(m).
    """
    positives = []
    for val in values:
        if isinstance(val, int) and not isinstance(val, bool) and val > 0:
            positives.append(val)

    positives_sorted = sorted(positives)
    cleaned = []
    for val in positives_sorted:
        if not cleaned or cleaned[-1] != val:
            cleaned.append(val)
    return cleaned


def count_pay_ways_v1(amount, values):
    """Giải pháp 1 (Đệ quy thuần 2 nhánh):
    - Ý tưởng: Xét mệnh giá tại chỉ số idx: hoặc dùng thêm 1 thẻ mệnh giá đó (rem - coins[idx], giữ idx),
      hoặc bỏ hẳn mệnh giá đó chuyển sang mệnh giá tiếp theo (giữ rem, idx + 1).
    - Không dùng set hay dict; không sửa values gốc.
    - Độ phức tạp thời gian: hàm mũ (rất lớn khi amount lớn và có mệnh giá nhỏ);
      bộ nhớ phụ (kể cả call stack): O(amount / min(coins) + m).
    """
    if amount < 0:
        return 0
    if amount == 0:
        return 1

    coins = clean_values(values)
    if not coins:
        return 0

    def solve(rem, idx):
        if rem == 0:
            return 1
        if rem < 0 or idx == len(coins):
            return 0
        return solve(rem - coins[idx], idx) + solve(rem, idx + 1)

    return solve(amount, 0)


def count_pay_ways_v2(amount, values):
    """Giải pháp 2 (Quy hoạch động bảng 1 chiều bằng vòng lặp):
    - Ý tưởng: Tạo mảng ways độ dài amount + 1, trong đó ways[s] là số cách ghép đúng s nghìn đồng
      (ban đầu ways[0] = 1). Duyệt lần lượt từng mệnh giá coin (đảm bảo không đếm trùng hoán vị),
      cập nhật ways[s] += ways[s - coin] cho mọi s từ coin đến amount.
    - Không dùng set hay dict; không đệ quy nên không bao giờ gặp RecursionError.
    - Độ phức tạp thời gian: O(m * amount); bộ nhớ phụ: O(amount).
    """
    if amount < 0:
        return 0
    if amount == 0:
        return 1

    coins = clean_values(values)
    if not coins:
        return 0

    ways = [0] * (amount + 1)
    ways[0] = 1
    for coin in coins:
        for s in range(coin, amount + 1):
            ways[s] += ways[s - coin]
    return ways[amount]


def pay_ways_message(amount, values):
    """Thông báo cho người dùng, dùng giải pháp 2 (O(m * amount)) để chạy 1.000 nghìn đồng < 2 giây."""
    if amount <= 0:
        return "Số tiền không hợp lệ."

    coins = clean_values(values)
    ways = count_pay_ways_v2(amount, coins)
    if ways == 0:
        return f"Không ghép được {amount} nghìn đồng từ các thẻ hiện có."

    coins_text = ", ".join(str(coin) for coin in coins)
    return f"Có {ways} cách ghép {amount} nghìn đồng từ các thẻ {coins_text}."


if __name__ == "__main__":
    print(pay_ways_message(100, [10, 20, 50]))
    print(pay_ways_message(100, [50, 20, 10, 20]))
    print(pay_ways_message(35, [10, 20]))
    print(pay_ways_message(60, [0, -10, 20, 30]))
    print(pay_ways_message(0, [10, 20]))
    print(pay_ways_message(1000, [1, 2, 5, 10, 20, 50]))
