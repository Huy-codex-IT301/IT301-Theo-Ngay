"""Đo so sánh thời gian move_all_to_backup: bản AI (list.pop(0), O(n²)) vs bản đã sửa (deque.popleft(), O(n)).

Chạy: python do_thoi_gian.py
"""
import timeit
from collections import deque
from ai_phong_thi import move_all_to_backup
from phong_thi import ExamRoom


def move_all_ai_old(room):
    """Bản gốc của AI (dùng list.pop(0) — O(n²)) để đo so sánh."""
    queue = list(room.waiting)
    moved = []
    while queue:
        moved.append(queue.pop(0))
    room.waiting.clear()
    return moved


def measure(func, n, number=1):
    total = 0.0
    for _ in range(number):
        room = ExamRoom(capacity=10)
        room.waiting = deque(f"HV{i}" for i in range(n))
        start = timeit.default_timer()
        func(room)
        total += timeit.default_timer() - start
    return (total / number) * 1000


if __name__ == "__main__":
    sizes = (25_000, 50_000, 100_000)
    print(f"{'n':>10} | {'Bản AI (ms)':>12} | {'Tỉ lệ AI':>9} | {'Bản sửa (ms)':>13} | {'Tỉ lệ sửa':>10}")
    print("-" * 66)
    prev_ai = prev_fix = None
    for n in sizes:
        ai_ms = measure(move_all_ai_old, n, number=1)
        fix_ms = measure(move_all_to_backup, n, number=1)
        r_ai = "-" if prev_ai is None else f"{ai_ms / prev_ai:.2f}x"
        r_fix = "-" if prev_fix is None else f"{fix_ms / prev_fix:.2f}x"
        print(f"{n:>10} | {ai_ms:>12.1f} | {r_ai:>9} | {fix_ms:>13.1f} | {r_fix:>10}")
        prev_ai, prev_fix = ai_ms, fix_ms
