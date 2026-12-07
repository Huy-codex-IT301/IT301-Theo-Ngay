"""Lịch trực và danh sách tài xế GrabBike của một điểm đón."""


def make_board(days):
    """Tạo lịch trực gồm days ngày, mỗi ngày là một list tài xế độc lập."""
    return [[] for _ in range(days)]


def assign(board, day, driver):
    board[day].append(driver)


def count_shifts(board, driver):
    total = 0
    for day in board:
        total += day.count(driver)
    return total


def remove_absent(drivers, absent):
    """Xóa tại chỗ khỏi drivers mọi tài xế có tên trong absent, giữ đúng thứ tự những người còn lại.
    - Độ phức tạp thời gian: O(n * m) với n = len(drivers), m = len(absent) (hoặc O(n + m) nếu chuyển absent sang set).
    - Độ phức tạp bộ nhớ phụ: O(n).
    """
    absent_set = set(absent)
    drivers[:] = [name for name in drivers if name not in absent_set]


if __name__ == "__main__":
    board = make_board(3)
    assign(board, 0, "An")
    assign(board, 1, "Bình")
    print("Lịch 3 ngày:", board)
    print("Số ca của An:", count_shifts(board, "An"))
    drivers = ["An", "Bình", "Chi", "Dũng", "Em"]
    remove_absent(drivers, ["Bình", "Chi"])
    print("Tài xế còn trực:", drivers)
