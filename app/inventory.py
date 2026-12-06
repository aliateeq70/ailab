def add_stock(stock, item, qty):
    """Add a positive quantity of an item and return the updated stock."""
    if qty <= 0:
        raise ValueError("quantity must be positive")
    stock[item] = stock.get(item, 0) + qty
    return stock


def remove_stock(stock, item, qty):
    """Remove a positive quantity, rejecting requests beyond available stock."""
    if qty <= 0:
        raise ValueError("quantity must be positive")
    if qty > stock.get(item, 0):
        raise ValueError(f"insufficient stock for {item!r}")
    stock[item] -= qty
    return stock


def low_stock(stock, threshold):
    """Return item names whose quantities are below threshold."""
    if threshold < 0:
        raise ValueError("threshold cannot be negative")
    return [item for item, qty in stock.items() if qty < threshold]
