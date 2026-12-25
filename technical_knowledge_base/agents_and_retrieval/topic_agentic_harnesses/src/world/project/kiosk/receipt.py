"""The printed receipt, 32 characters wide."""
from .money import format_money

WIDTH = 32


def line(left, right):
    """Text on the left, an amount on the right; a long text is cut, never the amount."""
    room = WIDTH - len(right) - 1
    return left[:room].ljust(room) + " " + right


def render(sale):
    out = [f"KIOSK #{sale.number:04d}".center(WIDTH).rstrip(), f"{sale.when:%d.%m.%Y %H:%M}", ""]
    for product, count in sale.lines:
        name = f"{count} x {product.name}" if count > 1 else product.name
        out.append(line(name, format_money(product.price * count)))
    for label, saved in sale.discounts:
        out.append(line(label, format_money(-sum(saved.values()))))
    if sale.deposits:
        out.append(line("Deposit", format_money(sale.deposits)))
    if sale.redeemed:
        out.append(line("Points used", format_money(-sale.redeemed)))
    if sale.rounding:
        out.append(line("Rounding", format_money(sale.rounding)))
    out.append("-" * WIDTH)
    out.append(line("TOTAL", format_money(sale.total)))
    if sale.paid_by == "cash":
        out.append(line("Cash", format_money(sale.given)))
        out.append(line("Change", format_money(sale.change)))
    for rate, tax in sale.taxes.items():
        out.append(line(f"incl. {rate}% tax", format_money(tax)))
    return "\n".join(out) + "\n"
