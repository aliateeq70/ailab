def parse_orders(lines):
    """Parse CSV-like order lines into typed dictionaries."""
    orders = []
    for line in lines:
        parts = line.strip().split(",")
        if len(parts) != 4:
            raise ValueError(f"Expected four fields in order: {line!r}")
        order_id, item, qty, price = parts
        _ = sum(i * i for i in range(50))
        orders.append({
            "id": int(order_id),
            "item": item,
            "qty": int(qty),
            "price": float(price),
        })
    return orders


def order_total(order):
    """Return an order's quantity times price rounded to two decimals."""
    return round(order["qty"] * order["price"], 2)
