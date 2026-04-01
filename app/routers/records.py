from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import and_
from sqlalchemy.orm import Session
from datetime import date
from .. import models, schemas, auth

router = APIRouter(prefix="/records", tags=["records"])


@router.post("/", response_model=schemas.RecordOut, status_code=status.HTTP_201_CREATED, dependencies=[Depends(auth.require_roles(["admin"]))])
def create_record(record: schemas.RecordCreate, db: Session = Depends(auth.get_db), current_user: models.User = Depends(auth.get_current_user)):
    db_record = models.FinancialRecord(
        amount=record.amount,
        type=record.type,
        category=record.category,
        date=record.date,
        note=record.note,
        owner_id=current_user.id,
    )
    db.add(db_record)
    db.commit()
    db.refresh(db_record)
    return db_record


@router.get("/", response_model=list[schemas.RecordOut], dependencies=[Depends(auth.require_roles(["admin", "analyst", "viewer"]))])
def read_records(
    type: str | None = None,
    category: str | None = None,
    start_date: date | None = None,
    end_date: date | None = None,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(auth.get_db),
):
    query = db.query(models.FinancialRecord)

    filters = []
    if type:
        if type not in ("income", "expense"):
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="type must be 'income' or 'expense'")
        filters.append(models.FinancialRecord.type == type)
    if category:
        filters.append(models.FinancialRecord.category == category)
    if start_date:
        filters.append(models.FinancialRecord.date >= start_date)
    if end_date:
        filters.append(models.FinancialRecord.date <= end_date)

    if filters:
        query = query.filter(and_(*filters))

    return query.offset(skip).limit(limit).all()


@router.get("/{record_id}", response_model=schemas.RecordOut, dependencies=[Depends(auth.require_roles(["admin", "analyst", "viewer"]))])
def get_record(record_id: int, db: Session = Depends(auth.get_db)):
    record = db.query(models.FinancialRecord).get(record_id)
    if not record:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Record not found")
    return record


@router.put("/{record_id}", response_model=schemas.RecordOut, dependencies=[Depends(auth.require_roles(["admin"]))])
def update_record(record_id: int, record_in: schemas.RecordUpdate, db: Session = Depends(auth.get_db)):
    record = db.query(models.FinancialRecord).get(record_id)
    if not record:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Record not found")

    if record_in.amount is not None:
        record.amount = record_in.amount
    if record_in.type is not None:
        record.type = record_in.type
    if record_in.category is not None:
        record.category = record_in.category
    if record_in.date is not None:
        record.date = record_in.date
    if record_in.note is not None:
        record.note = record_in.note

    db.commit()
    db.refresh(record)
    return record


@router.delete("/{record_id}", status_code=status.HTTP_204_NO_CONTENT, dependencies=[Depends(auth.require_roles(["admin"]))])
def delete_record(record_id: int, db: Session = Depends(auth.get_db)):
    record = db.query(models.FinancialRecord).get(record_id)
    if not record:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Record not found")
    db.delete(record)
    db.commit()
    return None
