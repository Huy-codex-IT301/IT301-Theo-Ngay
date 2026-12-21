"""Chương trình menu dòng lệnh thẻ thành viên WinMart. Chạy: python main.py"""
from the_thanh_vien import make_members, find_member, register, add_points, redeem, cancel, normalize_phone


def show_menu():
    """Có sẵn. In menu chính."""
    print()
    print("===== WINMART - THẺ THÀNH VIÊN =====")
    print("1. Tra điểm")
    print("2. Đăng ký thành viên")
    print("3. Tích điểm theo hóa đơn")
    print("4. Đổi điểm")
    print("5. Hủy thẻ")
    print("6. Thoát")


def main():
    """Vòng lặp menu: đọc lựa chọn 1-6; lỗi dữ liệu in "Lỗi: <thông báo>"."""
    members = make_members()
    while True:
        show_menu()
        choice = input("Chọn chức năng (1-6): ").strip()
        if choice == "1":
            phone_text = input("Số điện thoại: ")
            try:
                points = find_member(members, phone_text)
                print(f"Thành viên {normalize_phone(phone_text)}: {points} điểm")
            except ValueError as error:
                print(f"Lỗi: {error}")
        elif choice == "2":
            phone_text = input("Số điện thoại: ")
            try:
                phone = register(members, phone_text)
                print(f"Đã đăng ký {phone}, điểm: 0")
            except ValueError as error:
                print(f"Lỗi: {error}")
        elif choice == "3":
            phone_text = input("Số điện thoại: ")
            amount_text = input("Số tiền hóa đơn: ")
            try:
                earned, total = add_points(members, phone_text, amount_text)
                print(f"Cộng {earned} điểm. Tổng: {total} điểm")
            except ValueError as error:
                print(f"Lỗi: {error}")
        elif choice == "4":
            phone_text = input("Số điện thoại: ")
            points_text = input("Số điểm muốn đổi: ")
            try:
                left = redeem(members, phone_text, points_text)
                print(f"Đổi điểm thành công. Còn lại: {left} điểm")
            except ValueError as error:
                print(f"Lỗi: {error}")
        elif choice == "5":
            phone_text = input("Số điện thoại: ")
            try:
                removed = cancel(members, phone_text)
                print(f"Đã hủy thẻ {normalize_phone(phone_text)} ({removed} điểm bị hủy)")
            except ValueError as error:
                print(f"Lỗi: {error}")
        elif choice == "6":
            print(f"Đang có {len(members)} thành viên. Tạm biệt!")
            break
        else:
            print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 6.")


if __name__ == "__main__":
    main()
