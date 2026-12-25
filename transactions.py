from datetime import date
from flask import Blueprint, render_template, request, redirect, url_for, session, flash, Response
from finance_coach.extensions import db
from finance_coach.models import Transaction
from finance_coach.routes import login_required
from finance_coach.services.finance_math import to_decimal
from finance_coach.services.csv_export import transactions_to_csv

transactions_bp = Blueprint("transactions", __name__, url_prefix="/transactions")

DEFAULT_CATEGORIES = [
    "Salary", "Freelance", "Food", "Rent", "Utilities",
    "Transport", "Education", "Health", "Shopping", "Other"
]


@transactions_bp.route("/", methods=["GET", "POST"])
@login_required
def index():
    uid = session["user_id"]
    form_data = {}

    if request.method == "POST":
        tx_type = request.form.get("tx_type", "expense")
        category = request.form.get("category", "").strip() or "Other"
        description = request.form.get("description", "").strip()
        amount_raw = request.form.get("amount", "").strip()
        date_raw = request.form.get("tx_date", "").strip()
        form_data = {
            "tx_type": tx_type,
            "category": category,
            "description": description,
            "amount": amount_raw,
            "tx_date": date_raw,
        }

        try:
            amount = to_decimal(amount_raw)
            if amount <= 0:
                raise ValueError("Amount must be greater than zero.")
            tx_date = date.fromisoformat(date_raw) if date_raw else date.today()
            if tx_type not in ("income", "expense"):
                raise ValueError("Invalid transaction type.")
        except ValueError as err:
            flash(str(err), "error")
            txs = Transaction.query.filter_by(user_id=uid).order_by(Transaction.tx_date.desc()).limit(25).all()
            return render_template(
                "app/transactions.html",
                transactions=txs,
                categories=DEFAULT_CATEGORIES,
                form_data=form_data,
                filters={},
            )

        tx = Transaction(
            user_id=uid,
            tx_type=tx_type,
            category=category,
            description=description,
            amount=amount,
            tx_date=tx_date,
        )
        db.session.add(tx)
        db.session.commit()
        flash("Transaction saved.", "success")
        return redirect(url_for("transactions.index"))

    q = Transaction.query.filter_by(user_id=uid)
    search = request.args.get("q", "").strip()
    tx_type_f = request.args.get("type", "").strip()
    category_f = request.args.get("category", "").strip()
    sort_by = request.args.get("sort", "date_desc")

    if search:
        q = q.filter(Transaction.description.ilike(f"%{search}%"))
    if tx_type_f in ("income", "expense"):
        q = q.filter_by(tx_type=tx_type_f)
    if category_f:
        q = q.filter_by(category=category_f)

    if sort_by == "date_asc":
        q = q.order_by(Transaction.tx_date.asc(), Transaction.id.asc())
    elif sort_by == "amount_desc":
        q = q.order_by(Transaction.amount.desc())
    elif sort_by == "amount_asc":
        q = q.order_by(Transaction.amount.asc())
    else:
        q = q.order_by(Transaction.tx_date.desc(), Transaction.id.desc())

    page = max(1, request.args.get("page", 1, type=int))
    pagination = q.paginate(page=page, per_page=20, error_out=False)

    return render_template(
        "app/transactions.html",
        transactions=pagination.items,
        pagination=pagination,
        categories=DEFAULT_CATEGORIES,
        form_data=form_data,
        filters={"q": search, "type": tx_type_f, "category": category_f, "sort": sort_by},
    )


@transactions_bp.route("/<int:tx_id>/edit", methods=["POST"])
@login_required
def edit(tx_id):
    uid = session["user_id"]
    tx = Transaction.query.filter_by(id=tx_id, user_id=uid).first_or_404()
    try:
        tx.tx_type = request.form.get("tx_type", tx.tx_type)
        tx.category = request.form.get("category", tx.category).strip() or "Other"
        tx.description = request.form.get("description", tx.description).strip()
        amount = to_decimal(request.form.get("amount", tx.amount))
        if amount <= 0:
            raise ValueError("Amount must be greater than zero.")
        tx.amount = amount
        date_raw = request.form.get("tx_date", "").strip()
        if date_raw:
            tx.tx_date = date.fromisoformat(date_raw)
        db.session.commit()
        flash("Transaction updated.", "success")
    except ValueError as err:
        flash(str(err), "error")
    return redirect(url_for("transactions.index"))


@transactions_bp.route("/<int:tx_id>/delete", methods=["POST"])
@login_required
def delete(tx_id):
    uid = session["user_id"]
    tx = Transaction.query.filter_by(id=tx_id, user_id=uid).first_or_404()
    db.session.delete(tx)
    db.session.commit()
    flash("Transaction deleted.", "info")
    return redirect(url_for("transactions.index"))


@transactions_bp.route("/export.csv")
@login_required
def export_csv():
    uid = session["user_id"]
    txs = Transaction.query.filter_by(user_id=uid).order_by(Transaction.tx_date.desc()).all()
    csv_data = transactions_to_csv(txs)
    return Response(
        csv_data,
        mimetype="text/csv",
        headers={"Content-Disposition": "attachment; filename=finance-coach-transactions.csv"},
    )
