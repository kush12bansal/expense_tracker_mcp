from fastmcp import FastMCP
import os
from sqlalchemy import create_engine, Column, Integer, String, Float, Date
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from dotenv import load_dotenv
import datetime
from sqlalchemy.sql import func

load_dotenv()

database_uri = os.getenv("DATABASE_URI", "sqlite:///expenses.db")
engine = create_engine(database_uri)
session = sessionmaker(bind=engine, autoflush=False, autocommit=False)
base = declarative_base()

class Expense(base):
    __tablename__ = "expenses"

    id = Column(Integer, primary_key=True)
    date = Column(Date, default=datetime.date.today)
    amount = Column(Float, nullable=False)
    category = Column(String, nullable=False)
    subcategory = Column(String, default="")
    note = Column(String, default="")

base.metadata.create_all(engine)
# CATEGORIES_PATH = os.path.join(os.path.dirname(__file__), "categories.json")

mcp = FastMCP("ExpenseTrackerRemote")


@mcp.tool()
def add_expense(date, amount, category, subcategory="", note=""):
    '''Add a new expense entry to the database.'''
    with session() as s:
        expense = Expense(date=date, amount=amount, category=category, subcategory=subcategory, note=note)
        s.add(expense)
        s.commit()
        return {"status": "ok", "id": expense.id}
    
@mcp.tool()
def list_expenses(start_date, end_date):
    '''List expense entries within an inclusive date range.'''
    with session() as s:
        expenses = s.query(Expense).filter(Expense.date.between(start_date, end_date)).order_by(Expense.date.asc()).all()
        return [
            {
                "id": e.id,
                "date": e.date.isoformat(),
                "amount": e.amount,
                "category": e.category,
                "subcategory": e.subcategory,
                "note": e.note
            }
            for e in expenses
        ]

@mcp.tool()
def summarize(start_date, end_date, category=None):
    '''Summarize expenses by category within an inclusive date range.'''
    with session() as s:
        query = s.query(
            Expense.category,
            func.sum(Expense.amount).label("total")
        ).filter(Expense.date.between(start_date, end_date))
        
        if category:
            query = query.filter(Expense.category == category)
        
        query = query.group_by(Expense.category)
        
        return [
            {
                "category": row.category,
                "total": row.total
            }
            for row in query.all()
        ]
    
@mcp.tool()
def delete_expense(date):
    '''Delete an expense entry by date.'''
    with session() as s:
        expense = s.query(Expense).filter(Expense.date == date).first()
        if not expense:
            return {"status": "error", "message": "Expense not found"}
        s.delete(expense)
        s.commit()
        return {"status": "ok"}

@mcp.tool()
def edit_expense(date, amount=None, category=None, subcategory=None, note=None):
    '''Edit an existing expense entry by date.'''
    with session() as s:
        expense = s.query(Expense).filter(Expense.date == date).first()
        if not expense:
            return {"status": "error", "message": "Expense not found"}
        
        if amount is not None:
            expense.amount = amount
        if category is not None:
            expense.category = category
        if subcategory is not None:
            expense.subcategory = subcategory
        if note is not None:
            expense.note = note
        
        s.commit()
        return {"status": "ok"}

# Export the mcp instance to be imported by main.py
# if __name__ == "__main__":
#     mcp.run(transport="http", host="0.0.0.0", port=8000)