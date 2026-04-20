from app.extensions import db


class Category(db.Model):
    __tablename__ = "categories"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False, unique=True)
    type = db.Column(db.String(20), nullable=False)  # receita, despesa, ambos
    color = db.Column(db.String(20), default="#2563eb")
    active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, server_default=db.func.now())

    transactions = db.relationship("Transaction", back_populates="category")
    goals = db.relationship("FinancialGoal", back_populates="category", lazy=True)