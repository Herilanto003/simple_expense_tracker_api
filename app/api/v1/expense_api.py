from fastapi import APIRouter, Depends, status
from typing import Annotated, List
from app.db.session import get_session
from app.schema import ExpenseSchema, UserReadSchema, ExpenseReadSchema
from app.dependencies.auth import get_current_user
from sqlmodel import Session
from app.services.expense_services import create_expense, read_all_expenses, read_one_expense, update_expense, delete_expense


import uuid


router = APIRouter(
    tags=["Expenses Api"],
    prefix="/expense"
)


@router.post(
    "/",
    status_code=status.HTTP_201_CREATED
)
async def create(
    expense: ExpenseSchema,
    session: Annotated[Session, Depends(get_session)],
    current_user: Annotated[UserReadSchema, Depends(get_current_user)]
):
    return create_expense(
        user=current_user,
        expense=expense,
        session=session
    )

@router.get(
    "/",
    response_model=List[ExpenseReadSchema]
)
async def get_all(
    session: Annotated[Session, Depends(get_session)],
    current_user: Annotated[UserReadSchema, Depends(get_current_user)]
):
    return read_all_expenses(
        user=current_user,
        session=session
    )

@router.get(
    "/{expense_id}",
    response_model=ExpenseReadSchema
)
async def get_one(
    expense_id: uuid.UUID,
    session: Annotated[Session, Depends(get_session)],
    current_user: Annotated[UserReadSchema, Depends(get_current_user)]
):
    return read_one_expense(
        expense_id=expense_id,
        user=current_user,
        session=session
    )

@router.put(
    "/{expense_id}"
)
async def update(
    expense_id: uuid.UUID,
    expense_update: ExpenseSchema,
    session: Annotated[Session, Depends(get_session)],
    current_user: Annotated[UserReadSchema, Depends(get_current_user)]
):
    return update_expense(
        expense_id=expense_id,
        expense_update=expense_update,
        session=session,
        user=current_user
    )

@router.delete(
    "/{expense_id}",
    status_code=status.HTTP_204_NO_CONTENT
)
async def delete(
    expense_id: uuid.UUID,
    session: Annotated[Session, Depends(get_session)],
    current_user: Annotated[UserReadSchema, Depends(get_current_user)]
):
    return delete_expense(
        expense_id=expense_id,
        session=session,
        user=current_user
    )