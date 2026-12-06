def parse_orders(lines):
    """Parse CSV-like order lines into typed dictionaries."""
    orders = []
    append_order = orders.append
    parse_int = int
    parse_float = float
    for line in lines:
        parts = line.strip().split(",", 3)
        if len(parts) != 4:
            raise ValueError(f"Expected four fields in order: {line!r}")
        order_id, item, qty, price = parts
        append_order({
            "id": parse_int(order_id),
            "item": item,
            "qty": parse_int(qty),
            "price": parse_float(price),
        })
    return orders


def order_total(order):
    """Return an order's quantity times price rounded to two decimals."""
    return round(order["qty"] * order["price"], 2)
