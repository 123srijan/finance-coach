import csv
import io
from typing import Iterable, Any


def transactions_to_csv(transactions: Iterable[Any]) -> str:
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["Date", "Type", "Category", "Description", "Amount"])
    for tx in transactions:
        tx_date = tx.tx_date.isoformat() if hasattr(tx.tx_date, "isoformat") else str(tx.tx_date)
        writer.writerow([tx_date, tx.tx_type, tx.category, tx.description, f"{tx.amount:.2f}"])
    return output.getvalue()
