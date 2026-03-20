import db_helper
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel #for Data Validation
from datetime import date
from typing import List

app = FastAPI()

class Spending(BaseModel):
    # id : int
    # date : date
    category : str
    amount: float
    priority_level : str
    payment_type : str
    purchase_channel : str

class DateRange(BaseModel):
    start_date : date
    end_date : date


@app.get("/spending/{spending_date}", response_model= List[Spending])
def get_expenses(spending_date:date):
    expenses = db_helper.fetch_data(spending_date)
    if expenses is None:
        raise HTTPException(status_code=500, detail="Failed to retrieve spending from the database.")
    return expenses

@app.post("/spending/{spending_date}")
def add_or_update_spending(spending_date : date, spendings :List[Spending]):
    # db_helper.delete_data(spending_date)
    for s in spendings:
        db_helper.insert_data(spending_date, s.category, s.amount, s.priority_level, s.payment_type, s.purchase_channel)

    return {"message" : "Spending update successfully"}


@app.get("/analytics/{start_date}/{end_date}")
def get_analytics(start_date : date, end_date: date):
    # The SQL query already calculates 'total_amount' and 'percentage'
    data = db_helper.spending_summary(start_date, end_date)

    if data is None:
        raise HTTPException(
            status_code=500,
            detail="Failed to retrieve expense summary from the database."
        )

    # Transform the list of rows into the desired dictionary format
    # We use the 'percentage' and 'total_amount' directly from the SQL output
    return {
        row['category']: {
            "total": row['total_amount'],
            "percentage": row['percentage']
        }
        for row in data
    }