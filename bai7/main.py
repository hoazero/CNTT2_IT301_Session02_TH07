
"""Chương trình menu dòng lệnh đối soát VNPAY. Chạy: python main.py"""

from doi_soat import (
    make_books, money, add_tx, summary,
    reconcile_v1, reconcile_v2, benchmark
)

SIZES = (1000, 2000, 4000)


def show_menu():
    """In menu chính."""
    print()
    print("===== VNPAY - ĐỐI SOÁT CUỐI NGÀY =====")
    print("1. Xem tóm tắt hai sổ")
    print("2. Thêm giao dịch")
    print("3. Đối soát")
    print("4. Đo so sánh hai giải pháp")
    print("5. Thoát")


def print_result(result):
    """In ba nhóm kết quả đối soát; nhóm rỗng in '(không có)'."""
    only_system, only_bank, different_amount = result

    if only_system:
        print("Chỉ có ở hệ thống: " + ", ".join(only_system))
    else:
        print("Chỉ có ở hệ thống: (không có)")

    if only_bank:
        print("Chỉ có ở ngân hàng: " + ", ".join(only_bank))
    else:
        print("Chỉ có ở ngân hàng: (không có)")

    if different_amount:
        for code, system_amount, bank_amount in different_amount:
            print(
                f"Lệch số tiền: {code} hệ thống {money(system_amount)}, "
                f"ngân hàng {money(bank_amount)}"
            )
    else:
        print("Lệch số tiền: (không có)")


def add_menu(system, bank):
    """Menu phụ thêm giao dịch vào một trong hai sổ."""
    print("1. Sổ hệ thống")
    print("2. Sổ ngân hàng")

    choice = input("Chọn sổ: ").strip()

    if choice == "1":
        book = system
    elif choice == "2":
        book = bank
    else:
        print("Lựa chọn không hợp lệ.")
        return

    code = input("Nhập mã giao dịch: ")
    amount = input("Nhập số tiền: ")

    try:
        transaction = add_tx(book, code, amount)
        print(
            f"Đã thêm {transaction[0]} {money(transaction[1])}. "
            f"Sổ có {len(book)} giao dịch."
        )
    except ValueError as error:
        print(f"Lỗi: {error}")


def reconcile_menu(system, bank):
    """Chọn giải pháp đối soát và in kết quả."""
    print("1. Giải pháp 1")
    print("2. Giải pháp 2")

    choice = input("Chọn giải pháp: ").strip()

    if choice == "1":
        result = reconcile_v1(system, bank)
    elif choice == "2":
        result = reconcile_v2(system, bank)
    else:
        print("Lựa chọn không hợp lệ.")
        return

    print_result(result)


def benchmark_menu():
    """In bảng thời gian chạy hai giải pháp."""
    results = benchmark(SIZES)

    print("n | giải pháp 1 (ms) | giải pháp 2 (ms)")

    previous_v1 = None
    previous_v2 = None

    for n, ms_v1, ms_v2 in results:
        if previous_v1 is None:
            print(f"{n} | {ms_v1:.2f} | {ms_v2:.2f}")
        else:
            ratio_v1 = ms_v1 / previous_v1 if previous_v1 else 0
            ratio_v2 = ms_v2 / previous_v2 if previous_v2 else 0

            print(
                f"{n} | {ms_v1:.2f} (x{ratio_v1:.1f}) | "
                f"{ms_v2:.2f} (x{ratio_v2:.1f})"
            )

        previous_v1 = ms_v1
        previous_v2 = ms_v2


def main():
    system, bank = make_books()

    while True:
        show_menu()

        try:
            choice = input("Chọn chức năng (1-5): ").strip()

            if choice == "1":
                count_system, total_system = summary(system)
                count_bank, total_bank = summary(bank)

                print(f"Hệ thống: {count_system} giao dịch, tổng {money(total_system)}")
                print(f"Ngân hàng: {count_bank} giao dịch, tổng {money(total_bank)}")

            elif choice == "2":
                add_menu(system, bank)

            elif choice == "3":
                reconcile_menu(system, bank)

            elif choice == "4":
                benchmark_menu()

            elif choice == "5":
                print("Đã lưu biên bản đối soát. Tạm biệt!")
                break

            else:
                print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.")

        except (EOFError, KeyboardInterrupt):
            print("Đã lưu biên bản đối soát. Tạm biệt!")
            break


if __name__ == "__main__":
    main()