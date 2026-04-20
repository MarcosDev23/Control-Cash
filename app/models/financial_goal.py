from app.extensions import db


class FinancialGoal(db.Model):
    __tablename__ = "financial_goals"
    __table_args__ = (
        db.UniqueConstraint(
            "month",
            "year",
            "category_id",
            "type",
            name="uq_financial_goal_period_category_type"
        ),
    )

    id = db.Column(db.Integer, primary_key=True)
    month = db.Column(db.Integer, nullable=False)
    year = db.Column(db.Integer, nullable=False)

    type = db.Column(db.String(20), nullable=False)  # receita ou despesa
    target_amount = db.Column(db.Numeric(12, 2), nullable=False)

    active = db.Column(db.Boolean, default=True, nullable=False)
    notes = db.Column(db.Text, nullable=True)

    category_id = db.Column(db.Integer, db.ForeignKey("categories.id"), nullable=False)

    created_at = db.Column(db.DateTime, server_default=db.func.now())
    updated_at = db.Column(
        db.DateTime,
        server_default=db.func.now(),
        onupdate=db.func.now()
    )

    category = db.relationship("Category", back_populates="goals")