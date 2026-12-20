"""Gom đơn thuốc theo khách cho Nhà thuốc An Khang."""
import re


def make_book():
    """Có sẵn. Sổ đơn mẫu: 3 đơn của 2 khách."""
    book = {"orders": {}, "by_phone": {}, "next": 1}
    for phone, items in (("0912345678", "PARA x2, VITC x1"), ("0987654321", "AMOX x1"), ("0912345678", "VITC x3")):
        add_order(book, phone, items)
    return book


def parse_items(text):
    """Chuyển chuỗi thuốc thành list (mã thuốc, số lượng), kiểm tra trùng."""
    result = []
    seen = set()

    for part in text.split(","):
        line = part.strip()
        match = re.fullmatch(r"([A-Za-z0-9]{2,8})\\s*[xX]\\s*(\\d+)", line)
        if match is None:
            raise ValueError(f"Dòng thuốc sai dạng: {line}")

        code = match.group(1).upper()
        quantity = int(match.group(2))
        if not 1 <= quantity <= 10:
            raise ValueError(f"Dòng thuốc sai dạng: {line}")
        if code in seen:
            raise ValueError(f"Thuốc lặp trong đơn: {code}")

        seen.add(code)
        result.append((code, quantity))

    return result


def add_order(book, phone_text, items_text):
    """Kiểm tra dữ liệu rồi mới cấp mã và lưu đơn."""
    phone = "".join(phone_text.split())
    if len(phone) != 10 or not phone.startswith("0") or not phone.isdigit():
        raise ValueError("Số điện thoại phải gồm 10 chữ số, bắt đầu bằng 0")

    items = parse_items(items_text)

    order_id = f"DT{book['next']:04d}"
    book["orders"][order_id] = {"phone": phone, "items": items}
    book["by_phone"].setdefault(phone, []).append(order_id)
    book["next"] += 1
    return order_id


def orders_of(book, phone_text):
    """Trả danh sách mã đơn theo thứ tự tạo, không duyệt toàn bộ sổ đơn."""
    phone = "".join(phone_text.split())
    if len(phone) != 10 or not phone.startswith("0") or not phone.isdigit():
        raise ValueError("Số điện thoại phải gồm 10 chữ số, bắt đầu bằng 0")
    if phone not in book["by_phone"]:
        raise ValueError(f"Khách {phone} chưa có đơn")
    return list(book["by_phone"][phone])


def top_medicine(book, phone_text):
    """Cộng số lượng theo khách; dict giữ thứ tự xuất hiện để xử lý hòa."""
    order_ids = orders_of(book, phone_text)
    totals = {}
    for order_id in order_ids:
        for code, quantity in book["orders"][order_id]["items"]:
            totals[code] = totals.get(code, 0) + quantity

    best_code = max(totals, key=totals.get)
    return best_code, totals[best_code]


def cancel_order(book, order_text):
    """Hủy đơn khỏi cả hai dict và trả số điện thoại khách."""
    order_id = order_text.strip().upper()
    if order_id not in book["orders"]:
        raise ValueError(f"Không có đơn {order_id}")

    order = book["orders"].pop(order_id)
    phone = order["phone"]
    book["by_phone"][phone].remove(order_id)
    if not book["by_phone"][phone]:
        del book["by_phone"][phone]
    return phone
