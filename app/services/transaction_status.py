from datetime import date

from app.extensions import db
from app.models.transaction import Transaction

# Sincroniza o status de uma transação com base nas datas e tipo
def sync_transaction_status(transaction, reference_date=None):
    today = reference_date or date.today()
    current_status = transaction.status

    if transaction.type == "receita":
        if transaction.payment_date:
            new_status = "recebido"
        elif transaction.due_date and transaction.due_date < today:
            new_status = "atrasado"
        else:
            new_status = "pendente"

    elif transaction.type == "despesa":
        if transaction.payment_date:
            new_status = "pago"
        elif transaction.due_date and transaction.due_date < today:
            new_status = "atrasado"
        else:
            new_status = "pendente"
    else:
        new_status = current_status

    if current_status != new_status:
        transaction.status = new_status
        return True

    return False

# Sincroniza o status de todas as transações e salva as mudanças no banco
def sync_all_transaction_statuses():
    transactions = Transaction.query.all()
    changed = False

    for transaction in transactions:
        if sync_transaction_status(transaction):
            changed = True

    if changed:
        db.session.commit()