from fastapi import APIRouter, Depends
from sqlalchemy import func
from sqlalchemy.orm import Session
from .. import models, schemas, auth

router = APIRouter(prefix="/dashboard", tags=["dashboard"])


@router.get("/summary", response_model=schemas.DashboardSummary, dependencies=[Depends(auth.require_roles(["admin", "analyst", "viewer"]))])
def dashboard_summary(db: Session = Depends(auth.get_db)):
    income = db.query(func.coalesce(func.sum(models.FinancialRecord.amount), 0.0)).filter(models.FinancialRecord.type == "income").scalar()
    expenses = db.query(func.coalesce(func.sum(models.FinancialRecord.amount), 0.0)).filter(models.FinancialRecord.type == "expense").scalar()
    net = income - expenses

    category_rows = db.query(models.FinancialRecord.category, func.sum(models.FinancialRecord.amount)).group_by(models.FinancialRecord.category).all()
    category_totals = {category: total for category, total in category_rows}

    recent = db.query(models.FinancialRecord).order_by(models.FinancialRecord.date.desc()).limit(10).all()

    return schemas.DashboardSummary(
        total_income=income,
        total_expenses=expenses,
        net_balance=net,
        category_totals=category_totals,
        recent_transactions=recent,
    )
