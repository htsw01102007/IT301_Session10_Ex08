"""Chương trình menu dòng lệnh công thức khuyến mãi Haravan. Chạy: python main.py"""
from cong_thuc import Shop, money, eval_v1, eval_v2, set_formula, promo_prices, benchmark

SIZES = (1000, 2000, 4000)


def show_menu():
    """Có sẵn. In menu chính."""
    print()
    print("===== HARAVAN - CÔNG THỨC KHUYẾN MÃI =====")
    print("1. Xem giá khuyến mãi")
    print("2. Đổi công thức")
    print("3. Thử công thức với một giá")
    print("4. Đo so sánh hai giải pháp")
    print("5. Thoát")


def view_menu(shop):
    """Chức năng 1: hiển thị công thức hiện tại và bảng giá khuyến mãi."""
    print(f"Công thức: {shop.formula}")
    for code, name, orig, promo in promo_prices(shop):
        print(f"{code} | {name} | {money(orig)} -> {money(promo)}")


def change_formula_menu(shop):
    """Chức năng 2: nhập và kiểm tra công thức mới."""
    text = input("Công thức: ")
    try:
        applied = set_formula(shop, text)
        print(f"Đã áp dụng: {applied}")
    except ValueError as err:
        print(f"Lỗi: {err}")


def test_formula_menu():
    """Chức năng 3: chọn giải pháp 1 hoặc 2 rồi tính thử một công thức với một giá gốc."""
    print("1. Giải pháp 1  2. Giải pháp 2")
    sub_choice = input("Chọn giải pháp: ").strip()
    if sub_choice not in ("1", "2"):
        print("Lựa chọn không hợp lệ.")
        return

    text = input("Công thức: ")
    price_text = input("Giá gốc (đồng): ").strip()
    if not (price_text.isascii() and price_text.isdigit()):
        print("Lỗi: Giá gốc phải là số nguyên không âm")
        return
    price = int(price_text)

    try:
        result = eval_v1(text, price) if sub_choice == "1" else eval_v2(text, price)
        print(f"Kết quả: {money(result)}")
    except ValueError as err:
        print(f"Lỗi: {err}")


def benchmark_menu():
    """Chức năng 4: đo và in bảng so sánh thời gian hai giải pháp."""
    rows = benchmark(SIZES)
    print("n | giải pháp 1 (ms) | giải pháp 2 (ms)")
    for n, ms_v1, ms_v2 in rows:
        print(f"{n} | {ms_v1:.2f} | {ms_v2:.2f}")


def main():
    """Vòng lặp menu: đọc lựa chọn 1-5; lỗi dữ liệu in "Lỗi: <thông báo>"."""
    shop = Shop()
    while True:
        show_menu()
        choice = input("Chọn chức năng (1-5): ").strip()
        if choice == "1":
            view_menu(shop)
        elif choice == "2":
            change_formula_menu(shop)
        elif choice == "3":
            test_formula_menu()
        elif choice == "4":
            benchmark_menu()
        elif choice == "5":
            print("Đã lưu công thức. Tạm biệt!")
            break
        else:
            print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.")


if __name__ == "__main__":
    main()
