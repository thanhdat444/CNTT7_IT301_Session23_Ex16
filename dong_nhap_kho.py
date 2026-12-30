"""Đọc phiếu nhập kho trên KiotViet và bảng test cho các dòng phải báo lỗi."""

MESSAGES = [
    "dòng phải có 3 cột",
    "mã hàng không hợp lệ",
    "số lượng phải là số nguyên",
    "số lượng phải lớn hơn 0",
    "đơn giá phải là số nguyên",
]

ERROR_CASES = [
    # 1. Lỗi thiếu / sai số cột (MESSAGES[0])
    ("SP01;5", MESSAGES[0]),           # thiếu cột đơn giá (2 cột)
    ("SP01;5;20;ghi_chu", MESSAGES[0]),  # thừa cột (4 cột)
    ("", MESSAGES[0]),                 # dòng rỗng (1 cột)
    # 2. Lỗi mã hàng không hợp lệ (MESSAGES[1])
    ("SP1;5;20", MESSAGES[1]),         # thiếu chữ số (chỉ 1 chữ số sau SP)
    ("AB01;5;20", MESSAGES[1]),        # sai tiền tố (không bắt đầu bằng SP)
    ("SP001;5;20", MESSAGES[1]),       # thừa chữ số (3 chữ số sau SP)
    # 3. Lỗi số lượng không phải số nguyên (MESSAGES[2])
    ("SP01;-3;20", MESSAGES[2]),       # số âm (có dấu trừ)
    ("SP01;2.5;20", MESSAGES[2]),      # số thập phân (có dấu chấm)
    # 4. Lỗi số lượng bằng 0 (MESSAGES[3])
    ("SP01;0;20", MESSAGES[3]),        # số 0 một chữ số
    ("SP01;000;20", MESSAGES[3]),      # số 0 nhiều chữ số
    # 5. Lỗi đơn giá không phải số nguyên (MESSAGES[4])
    ("SP01;5;", MESSAGES[4]),          # cột đơn giá rỗng
    ("SP01;5;-10", MESSAGES[4]),       # đơn giá âm (có dấu trừ)
]


def _is_ascii_digits(text):
    """Kiểm tra chuỗi không rỗng và chỉ gồm các chữ số ASCII 0-9."""
    return bool(text) and text.isascii() and text.isdigit()


def parse_line(line):
    """Đọc dòng "mã;số lượng;đơn giá" thành (mã, số lượng, đơn giá); dòng sai thì báo ValueError với lời báo trong MESSAGES."""
    parts = line.split(";")
    if len(parts) != 3:
        raise ValueError(MESSAGES[0])

    code = parts[0].strip().upper()
    qty_text = parts[1].strip()
    price_text = parts[2].strip()

    if len(code) != 4 or not code.startswith("SP") or not _is_ascii_digits(code[2:]):
        raise ValueError(MESSAGES[1])

    if not _is_ascii_digits(qty_text):
        raise ValueError(MESSAGES[2])

    qty = int(qty_text)
    if qty == 0:
        raise ValueError(MESSAGES[3])

    if not _is_ascii_digits(price_text):
        raise ValueError(MESSAGES[4])

    price = int(price_text)
    return (code, qty, price)


def read_receipt(lines):
    """Đọc cả phiếu: trả (list dòng hợp lệ đã đọc, list "dòng k: <lời báo lỗi>"); một dòng sai không làm dừng các dòng sau."""
    items = []
    errors = []
    for index, line in enumerate(lines, start=1):
        try:
            items.append(parse_line(line))
        except ValueError as err:
            errors.append(f"dòng {index}: {err}")
    return (items, errors)


def check_error_table(cases):
    """List số thứ tự (từ 1) các dòng (line, text) KHÔNG đạt: parse_line không báo ValueError, hoặc lời báo khác text."""
    failed = []
    for index, (line, expected_text) in enumerate(cases, start=1):
        try:
            parse_line(line)
        except ValueError as err:
            if str(err) != expected_text:
                failed.append(index)
        else:
            failed.append(index)
    return failed


def coverage(cases):
    """Từ điển lời báo lỗi → số dòng của bảng chờ lời báo đó, đủ cả năm lời báo của MESSAGES."""
    counts = {message: 0 for message in MESSAGES}
    for _line, expected_text in cases:
        if expected_text in counts:
            counts[expected_text] += 1
    return counts


if __name__ == "__main__":
    receipt = ["SP01;5;20", " sp07 ; 12 ; 0", "SP02;0;15", "SP3;4;10", "SP04;ba;10", "SP05;2", "SP06;3;x"]
    items, errors = read_receipt(receipt)
    print(items)
    for error in errors:
        print(error)
    print("Bảng lỗi của bạn:", len(ERROR_CASES), "dòng, không đạt:", check_error_table(ERROR_CASES))
    print(sorted(coverage(ERROR_CASES).values()))
