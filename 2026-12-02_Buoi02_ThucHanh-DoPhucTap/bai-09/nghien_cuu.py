"""Nghiên cứu mở rộng: Đo thời gian đáng tin trong Python với time.perf_counter và timeit.repeat
trên hàm report_fast(orders, top=3) với 50.000 đơn hàng.
"""
import platform
import statistics
import time
import timeit
from bao_cao_ca import make_big_orders, report_fast


if __name__ == "__main__":
    n = 50_000
    orders = make_big_orders(n)

    # 1. Đo 20 lần riêng lẻ bằng time.perf_counter() (ms)
    perf_runs_ms = []
    for _ in range(20):
        start = time.perf_counter()
        report_fast(orders, 3)
        end = time.perf_counter()
        perf_runs_ms.append((end - start) * 1000)

    # 2. Đo bằng timeit.repeat(repeat=5, number=10) -> quy đổi ms/lần chạy
    repeat_totals = timeit.repeat(lambda: report_fast(orders, 3), repeat=5, number=10)
    repeat_per_run_ms = [t * 1000 / 10 for t in repeat_totals]

    print(f"Python: {platform.python_version()} | OS: {platform.system()} {platform.release()}")
    print(f"Đo report_fast trên {n:,} đơn:")
    print("\n--- 20 lần đo time.perf_counter() (ms) ---")
    print("Các lần đo:", ", ".join(f"{x:.2f}" for x in perf_runs_ms))
    print(f"- Nhỏ nhất (min):  {min(perf_runs_ms):.2f} ms")
    print(f"- Trung vị (med):  {statistics.median(perf_runs_ms):.2f} ms")
    print(f"- Lớn nhất (max):  {max(perf_runs_ms):.2f} ms")

    print("\n--- timeit.repeat(repeat=5, number=10) (ms/lần) ---")
    print("5 nhóm (mỗi nhóm 10 lần):", ", ".join(f"{x:.2f}" for x in repeat_per_run_ms))
    print(f"- Nhỏ nhất (min):  {min(repeat_per_run_ms):.2f} ms")
    print(f"- Trung vị (med):  {statistics.median(repeat_per_run_ms):.2f} ms")
    print(f"- Lớn nhất (max):  {max(repeat_per_run_ms):.2f} ms")
