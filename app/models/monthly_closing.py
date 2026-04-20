from app.extensions import db


class MonthlyClosing(db.Model):
    __tablename__ = "monthly_closings"
    __table_args__ = (
        db.UniqueConstraint("month", "year", name="uq_monthly_closing_month_year"),
    )

    id = db.Column(db.Integer, primary_key=True)
    month = db.Column(db.Integer, nullable=False)
    year = db.Column(db.Integer, nullable=False)

    total_income = db.Column(db.Numeric(12, 2), nullable=False, default=0)
    total_expense = db.Column(db.Numeric(12, 2), nullable=False, default=0)
    balance = db.Column(db.Numeric(12, 2), nullable=False, default=0)
    total_transactions = db.Column(db.Integer, nullable=False, default=0)

    notes = db.Column(db.Text, nullable=True)

    closed_by_user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    closed_at = db.Column(db.DateTime, server_default=db.func.now(), nullable=False)
    updated_at = db.Column(
        db.DateTime,
        server_default=db.func.now(),
        onupdate=db.func.now()
    )

    closed_by = db.relationship("User", back_populates="monthly_closings")