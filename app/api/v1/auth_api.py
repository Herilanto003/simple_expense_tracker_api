from fastapi import APIRouter, Depends, HTTPException, status, Response
from app.db.session import get_session
from app.schema import UserRegisterSchema, UserLoginSchema, UserReadSchema
from app.models import Users
from typing import Annotated
from sqlmodel import Session, select
from app.dependencies.auth import get_password_hash, create_access_token, authenticate_user, get_current_user
from datetime import timedelta
from app.core.config import ACCESS_TOKEN_EXPIRE_MINUTES

import json

router = APIRouter(
    prefix="/auth",
    tags=["Auth Api"]
)




@router.post(
    "/register",
    response_model=UserReadSchema,
    status_code=status.HTTP_201_CREATED
)
async def register(
    user_register: UserRegisterSchema, 
    session: Annotated[Session, Depends(get_session)],
    response: Response    
):
    try:
        user = session.exec(select(Users).where(Users.email == user_register.email)).first()

        if user is None:
            hashed_password = get_password_hash(user_register.password)

            db_user = Users(
                name=user_register.name,
                email=user_register.email,
                password=hashed_password
            )

            session.add(db_user)
            session.commit()
            session.refresh(db_user)

            access_token_expires = timedelta(minutes=int(ACCESS_TOKEN_EXPIRE_MINUTES))
            token = create_access_token(
                data={
                    "sub": json.dumps({
                        "id": str(db_user.id),
                        "email": db_user.email,
                        "name": db_user.name
                    })
                },
                expires_delta=access_token_expires
            )

            response.set_cookie(
                key="access_token",
                value=token,
                httponly=True,
                secure=False,
                samesite='lax',
                max_age=ACCESS_TOKEN_EXPIRE_MINUTES * 60,
                domain=None
            )

            return UserReadSchema(
                id=str(db_user.id),
                email=db_user.email,
                name=db_user.name
            )

        else:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="User already existed !"
            )
    
    except Exception as e:
        print(str(e))

        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.post(
    "/login",
    response_model=UserReadSchema,
    status_code=status.HTTP_200_OK
)
async def login(
    user_login: UserLoginSchema,
    session: Annotated[Session, Depends(get_session)],
    response: Response
):
    try:
        user = authenticate_user(
            user_login,
            session=session
        )

        if user is None:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail='Invalid credentials'
            )
        

        access_token_expires = timedelta(minutes=int(ACCESS_TOKEN_EXPIRE_MINUTES))
        token = create_access_token(
            data={
                "sub": json.dumps({
                    "id": str(user.id),
                    "email": user.email,
                    "name": user.name
                })
            },
            expires_delta=access_token_expires
        )

        response.set_cookie(
            key="access_token",
            value=token,
            httponly=True,
            secure=False,
            samesite='lax',
            max_age=ACCESS_TOKEN_EXPIRE_MINUTES * 60 * 60,
            domain=None
        )

        return UserReadSchema(
            id=user.id,
            name=user.name,
            email=user.email
        )

    except Exception as e:
        print(str(e))

        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )

@router.post(
    "/logout"   
)
async def logout(
    response: Response
):
    response.delete_cookie(
        key="access_token",
        httponly=True,
        secure=False,
        samesite="lax",
        domain=None
    )

    return {"message": "Successfully logged out"}

@router.get(
    "/me"
)
async def get_profile(
    current_user: Annotated[UserReadSchema, Depends(get_current_user)]
):
    return current_user