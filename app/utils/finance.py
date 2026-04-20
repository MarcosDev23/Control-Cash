from datetime import datetime


def parse_date(value):
    if not value:
        return None
    try:
        return datetime.strptime(value, "%Y-%m-%d").date()
    except ValueError:
        return None


def parse_amount(value):
    if not value:
        return None

    normalized = value.strip().replace(".", "").replace(",", ".")
    try:
        amount = float(normalized)
        if amount <= 0:
            return None
        return round(amount, 2)
    except (ValueError, AttributeError):
        return None


def get_flow_date(transaction):
    return transaction.payment_date or transaction.due_date or transaction.launch_date