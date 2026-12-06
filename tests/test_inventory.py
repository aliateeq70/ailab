import pytest

from app.inventory import add_stock, low_stock, remove_stock


@pytest.mark.core
def test_add_stock_creates_item():
    stock = {}
    assert add_stock(stock, "pen", 5) == {"pen": 5}


@pytest.mark.core
def test_add_stock_increments_existing_item():
    stock = {"pen": 2}
    add_stock(stock, "pen", 3)
    assert stock == {"pen": 5}


@pytest.mark.core
def test_remove_stock_decrements_item():
    stock = {"pen": 5}
    remove_stock(stock, "pen", 2)
    assert stock == {"pen": 3}


def test_remove_stock_rejects_excess_quantity():
    with pytest.raises(ValueError):
        remove_stock({"pen": 2}, "pen", 3)


def test_low_stock_returns_items_below_threshold():
    assert low_stock({"pen": 2, "book": 8, "pad": 4}, 5) == ["pen", "pad"]


def test_add_stock_rejects_nonpositive_quantity():
    with pytest.raises(ValueError):
        add_stock({}, "pen", 0)
