"""Nghiệp vụ công thức giá khuyến mãi dạng hậu tố trên Haravan.

Công thức viết dạng hậu tố (toán tử đứng sau hai toán hạng, không cần ngoặc), các phần cách nhau bằng khoảng trắng:
số nguyên không âm, biến gia (giá gốc), toán tử + - * / (/ là chia lấy phần nguyên //).
Ví dụ "gia 90 * 100 /" là giảm 10%; "gia 20000 -" là giảm 20.000đ.
"""
import timeit

OPS = ("+", "-", "*", "/")
INVALID = "Biểu thức không hợp lệ"
DIV_ZERO = "Không chia được cho 0"


def to_tokens(text, price):
    """Có sẵn. Tách công thức thành list: số (int) hoặc toán tử (str); gia thay bằng price. Phần lạ hoặc công thức trống báo
    ValueError(INVALID)."""
    parts = text.split()
    if not parts:
        raise ValueError(INVALID)
    tokens = []
    for part in parts:
        if part == "gia":
            tokens.append(price)
        elif part.isdigit():
            tokens.append(int(part))
        elif part in OPS:
            tokens.append(part)
        else:
            raise ValueError(INVALID)
    return tokens


def apply(op, a, b):
    """Có sẵn. a op b; chia cho 0 báo ValueError(DIV_ZERO)."""
    if op == "+":
        return a + b
    if op == "-":
        return a - b
    if op == "*":
        return a * b
    if b == 0:
        raise ValueError(DIV_ZERO)
    return a // b


def eval_v1(text, price):
    """Giải pháp 1. Giá trị công thức với gia = price. Lỗi: ValueError(INVALID) khi phần lạ, thiếu toán hạng, thừa toán hạng;
    ValueError(DIV_ZERO) khi chia cho 0 (xét theo thứ tự tính từ trái sang phải). Không làm đổi gì ngoài biến cục bộ."""
    # Lặp: tìm toán tử đầu tiên, tính với hai số đứng trước rồi ghép lại list -> thời gian O(n^2), bộ nhớ O(n).
    tokens = to_tokens(text, price)
    while len(tokens) > 1:
        op_idx = -1
        for idx, tok in enumerate(tokens):
            if isinstance(tok, str):
                op_idx = idx
                break
        if op_idx < 2:
            raise ValueError(INVALID)
        val = apply(tokens[op_idx], tokens[op_idx - 2], tokens[op_idx - 1])
        tokens = tokens[:op_idx - 2] + [val] + tokens[op_idx + 1:]

    if isinstance(tokens[0], str):
        raise ValueError(INVALID)
    return tokens[0]


def eval_v2(text, price):
    """Giải pháp 2: cùng kết quả, cùng lỗi, cách làm khác, nhanh hơn rõ rệt; công thức 200.001 phần trong 1 giây."""
    # Dùng ngăn xếp (stack): duyệt các phần tử một lượt, gặp số đẩy vào stack, gặp toán tử pop 2 số -> O(n).
    tokens = to_tokens(text, price)
    stack = []
    for tok in tokens:
        if isinstance(tok, str):
            if len(stack) < 2:
                raise ValueError(INVALID)
            b = stack.pop()
            a = stack.pop()
            stack.append(apply(tok, a, b))
        else:
            stack.append(tok)

    if len(stack) != 1:
        raise ValueError(INVALID)
    return stack[0]


class Shop:
    """Có sẵn. Sản phẩm (mã, tên, giá gốc) và công thức đang áp dụng."""

    def __init__(self):
        self.products = [("SP01", "Áo thun", 250000), ("SP02", "Quần jean", 480000), ("SP03", "Mũ lưỡi trai", 120000)]
        self.formula = "gia"


def money(value):
    """Có sẵn. 225000 -> "225.000đ"."""
    return ("-" if value < 0 else "") + f"{abs(value):,}".replace(",", ".") + "đ"


def set_formula(shop, text):
    """Đổi công thức (bỏ khoảng trắng thừa): phải tính được (eval_v2) cho mọi sản phẩm và không ra giá âm, không thì báo lỗi của
    eval_v2 hoặc ValueError("Giá sau khuyến mãi của <mã> bị âm") (sản phẩm đầu tiên bị âm) và giữ công thức cũ. Trả về công thức."""
    normalized = " ".join(text.split())
    for code, _name, price in shop.products:
        promo = eval_v2(normalized, price)
        if promo < 0:
            raise ValueError(f"Giá sau khuyến mãi của {code} bị âm")
    shop.formula = normalized
    return normalized


def promo_prices(shop):
    """List (mã, tên, giá gốc, giá khuyến mãi) theo công thức hiện tại."""
    return [(code, name, price, eval_v2(shop.formula, price)) for code, name, price in shop.products]


def benchmark(sizes):
    """Với từng n: công thức "gia" + n lần " 1 +"; đo (ms) eval_v1 và eval_v2 với giá 100. Trả về list bộ (n, ms 1, ms 2)."""
    rows = []
    number = 3
    for n in sizes:
        formula = "gia" + " 1 +" * n
        ms_v1 = (timeit.timeit(lambda f=formula: eval_v1(f, 100), number=number) / number) * 1000
        ms_v2 = (timeit.timeit(lambda f=formula: eval_v2(f, 100), number=number) / number) * 1000
        rows.append((n, ms_v1, ms_v2))
    return rows
