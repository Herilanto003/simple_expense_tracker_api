from sqlmodel import Session, select, and_
from app.schema import UserReadSchema, ExpenseSchema, ExpenseReadSchema
from app.models import Expenses
from fastapi import HTTPException, status
from typing import List

import uuid


def create_expense(
    user: UserReadSchema,
    expense: ExpenseSchema,
    session: Session
):
    
    try:
        expense_create = Expenses(
            amount=expense.amount,
            category=expense.category,
            date=expense.date,
            user_id=user.id
        )

        session.add(expense_create)
        session.commit()
        session.refresh(expense_create)

        return expense_create
    
    except Exception as e:
        print(str(e))

        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Error to create Expense"
        )

def read_all_expenses(
    user: UserReadSchema,
    session: Session
) -> List[ExpenseReadSchema]:

    expenses = session.exec(
        select(
            Expenses
        ).where(
            Expenses.user_id==user.id
        )
    ).all()

    return expenses

def read_one_expense(
    expense_id: uuid.UUID,
    user: UserReadSchema,
    session: Session
) -> ExpenseReadSchema:
    
    expense = session.exec(
        select(
            Expenses
        ).where(
            Expenses.id==expense_id
        )
    ).first()

    if expense is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Expense with ID {expense_id} not Found !"
        )
    
    if expense.user_id != user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=f"Expense with ID {expense_id} does not belong for current user !"
        )
    
    return expense

def update_expense(
    expense_id: uuid.UUID,
    expense_update: ExpenseSchema,
    user: UserReadSchema,
    session: Session
):
    
    expense = session.exec(
        select(
            Expenses
        ).where(
            Expenses.id==expense_id
        )
    ).first()

    if expense is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Expense with ID {expense_id} not Found !"
        )
    
    if expense.user_id != user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=f"Expense with ID {expense_id} does not belong for current user !"
        )
    
    for key, value in dict(expense_update).items():
        setattr(
            expense,
            key,
            value
        )

    session.add(expense)
    session.commit()
    session.refresh(expense)

    return expense
    
def delete_expense(
    expense_id: uuid.UUID,
    user: UserReadSchema,
    session: Session
):
    
    expense = session.exec(
        select(
            Expenses
        ).where(
            Expenses.id==expense_id
        )
    ).first()

    if expense is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Expense with ID {expense_id} not Found !"
        )
    
    if expense.user_id != user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=f"Expense with ID {expense_id} does not belong for current user !"
        )
    
    session.delete(expense)
    session.commit()
    
    return {
        "message": f"Expense with ID {expense_id} is deleted successfully !"
    }
    