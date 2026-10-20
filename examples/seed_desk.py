"""Fictional Seed Desk demo: a small, deliberately limited stock counter."""


def available_packets(stock, reserved):
    """Never advertise a negative count; callers supply integer counts."""
    return max(0, stock - reserved)


if __name__ == '__main__':
    assert available_packets(12, 3) == 9
    assert available_packets(2, 5) == 0
    print('Seed Desk demo: 2 stock-counter checks passed')
