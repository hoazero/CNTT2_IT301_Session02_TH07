
"""Nghiệp vụ đối soát giao dịch cuối ngày giữa hệ thống cổng thanh toán VNPAY và sao kê ngân hàng.

Mỗi giao dịch là một list: [mã giao dịch, số tiền (đồng)]. Trong mỗi sổ, mã không trùng nhau;
thứ tự trong sổ là thứ tự ghi nhận, không xếp theo mã.
"""
import timeit

SAMPLE_SYSTEM = [["VP1001", 150000], ["VP1002", 2300000], ["VP1003", 89000], ["VP1005", 560000], ["VP1006", 1200000]]
SAMPLE_BANK = [["VP1006", 1200000], ["VP1001", 150000], ["VP1003", 98000], ["VP1004", 45000], ["VP1002", 2300000]]


def make_books():
    """Có sẵn. Trả về (bản sao sổ hệ thống, bản sao sao kê ngân hàng)."""
    return [tx[:] for tx in SAMPLE_SYSTEM], [tx[:] for tx in SAMPLE_BANK]


def make_big_books(n):
    """Có sẵn. Hai sổ giả lập khoảng n giao dịch, có vài giao dịch thiếu và lệch tiền, thứ tự xáo trộn."""
    system = [[f"VP{(k * 7919) % (n + 17):07d}", 10000 + k] for k in range(n)]
    bank = [[code, amount + (1 if k % 97 == 0 else 0)] for k, (code, amount) in enumerate(system) if k % 50]
    bank.reverse()
    return system, bank


def money(amount):
    """Có sẵn. 2300000 -> "2.300.000đ"."""
    return f"{amount:,}".replace(",", ".") + "đ"


def add_tx(book, code_text, amount_text):
    """Thêm giao dịch vào cuối sổ, trả về giao dịch. Lỗi (sổ giữ nguyên):
    "Mã giao dịch phải gồm VP và 4 chữ số trở lên", "Mã <MÃ> đã có trong sổ", "Số tiền phải là số nguyên dương"."""

    # Chuẩn hóa mã giao dịch
    if not isinstance(code_text, str):
        raise ValueError("Mã giao dịch phải gồm VP và 4 chữ số trở lên")

    code = code_text.strip().upper()

    if (len(code) < 6 or code[:2] != "VP"
            or not code[2:].isdigit()):
        raise ValueError("Mã giao dịch phải gồm VP và 4 chữ số trở lên")

    # Kiểm tra mã trùng, không phân biệt chữ hoa và chữ thường
    for tx in book:
        if tx[0].strip().upper() == code:
            raise ValueError(f"Mã {code} đã có trong sổ")

    # Kiểm tra số tiền
    if not isinstance(amount_text, (str, int)):
        raise ValueError("Số tiền phải là số nguyên dương")

    amount_str = str(amount_text).strip()

    if not amount_str.isdigit():
        raise ValueError("Số tiền phải là số nguyên dương")

    amount = int(amount_str)

    if amount <= 0:
        raise ValueError("Số tiền phải là số nguyên dương")

    # Chỉ thêm khi toàn bộ dữ liệu hợp lệ
    transaction = [code, amount]
    book.append(transaction)

    return transaction


def summary(book):
    """Trả về bộ (số giao dịch, tổng tiền)."""

    count = len(book)
    total = 0

    for tx in book:
        total += tx[1]

    return count, total


def reconcile_v1(system, bank):
    """Giải pháp 1: tìm kiếm tuyến tính bằng vòng lặp lồng nhau.
    Trả về ba danh sách kết quả đã sắp xếp tăng dần theo mã.
    Không làm thay đổi hai sổ ban đầu.
    """

    only_system = []
    only_bank = []
    different_amount = []

    # Duyệt từng giao dịch trong sổ hệ thống
    for system_tx in system:
        found = False

        # Tìm mã tương ứng trong sổ ngân hàng
        for bank_tx in bank:
            if system_tx[0] == bank_tx[0]:
                found = True

                # So sánh số tiền nếu tìm thấy mã
                if system_tx[1] != bank_tx[1]:
                    different_amount.append(
                        (system_tx[0], system_tx[1], bank_tx[1])
                    )

                break

        # Không tìm thấy thì chỉ có ở hệ thống
        if not found:
            only_system.append(system_tx[0])

    # Duyệt sổ ngân hàng để tìm giao dịch không có ở hệ thống
    for bank_tx in bank:
        found = False

        for system_tx in system:
            if bank_tx[0] == system_tx[0]:
                found = True
                break

        if not found:
            only_bank.append(bank_tx[0])

    # Sắp xếp các nhóm theo mã tăng dần
    only_system.sort()
    only_bank.sort()
    different_amount.sort(key=lambda item: item[0])

    return only_system, only_bank, different_amount


def reconcile_v2(system, bank):
    """Giải pháp 2: sắp xếp bản sao và sử dụng hai con trỏ.
    Trả về cùng kết quả với reconcile_v1 nhưng nhanh hơn khi dữ liệu lớn.
    Không làm thay đổi hai sổ ban đầu.
    """

    # Sao chép và sắp xếp hai sổ theo mã giao dịch
    sorted_system = sorted(system, key=lambda tx: tx[0])
    sorted_bank = sorted(bank, key=lambda tx: tx[0])

    only_system = []
    only_bank = []
    different_amount = []

    i = 0
    j = 0

    # Duyệt đồng thời hai danh sách
    while i < len(sorted_system) and j < len(sorted_bank):
        system_tx = sorted_system[i]
        bank_tx = sorted_bank[j]

        if system_tx[0] < bank_tx[0]:
            only_system.append(system_tx[0])
            i += 1

        elif system_tx[0] > bank_tx[0]:
            only_bank.append(bank_tx[0])
            j += 1

        else:
            # Hai mã giống nhau, kiểm tra số tiền
            if system_tx[1] != bank_tx[1]:
                different_amount.append(
                    (system_tx[0], system_tx[1], bank_tx[1])
                )

            i += 1
            j += 1

    # Xử lý các giao dịch còn lại của sổ hệ thống
    while i < len(sorted_system):
        only_system.append(sorted_system[i][0])
        i += 1

    # Xử lý các giao dịch còn lại của sổ ngân hàng
    while j < len(sorted_bank):
        only_bank.append(sorted_bank[j][0])
        j += 1

    return only_system, only_bank, different_amount


def benchmark(sizes, number=1):
    """Đo thời gian chạy hai giải pháp bằng timeit.
    Trả về list bộ (n, ms giải pháp 1, ms giải pháp 2).
    """

    results = []

    for n in sizes:
        # Tạo dữ liệu giả lập
        system, bank = make_big_books(n)

        # Đo thời gian giải pháp 1
        time_v1 = timeit.timeit(
            lambda: reconcile_v1(system, bank),
            number=number
        )

        # Đo thời gian giải pháp 2
        time_v2 = timeit.timeit(
            lambda: reconcile_v2(system, bank),
            number=number
        )

        # Chuyển từ giây sang mili giây
        ms_v1 = time_v1 * 1000 / number
        ms_v2 = time_v2 * 1000 / number

        results.append((n, ms_v1, ms_v2))

    return results
