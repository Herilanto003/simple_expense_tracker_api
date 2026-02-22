from pwdlib import PasswordHash
from app.schema import UserLoginSchema, UserReadSchema
from app.models import Users
from sqlmodel import Session, select
from datetime import timedelta, datetime, timezone
from app.core.config import SECRET_KEY, ALGORITHM
from fastapi import Request, HTTPException, status, Depends
from typing import Annotated
from app.db.session import get_session

import jwt
import json


password_hash=PasswordHash.recommended()


def verify_password(
    plain_passowrd,
    hashed_passowrd
):
    return password_hash.verify(
        plain_passowrd,
        hashed_passowrd
    )

def get_password_hash(password):
    return password_hash.hash(password)


def authenticate_user(
    user_login: UserLoginSchema,
    session: Session
) -> UserReadSchema:
    # Get user by email
    user = session.exec(
        select(
            Users
        ).where(
            Users.email==user_login.email
        )
    ).first()

    if user is None:
        return None
    
    # Verify password
    if not verify_password(user_login.password, user.password):
        return None
    
    # return user
    return UserReadSchema(
        id=user.id,
        name=user.name,
        email=user.email
    )


def create_access_token(
    data: dict,
    expires_delta: timedelta | None = None
):
    to_enconde=data.copy()

    if expires_delta is None:
        expire=datetime.now(timezone.utc) + timedelta(minutes=240)
    else:
        expire=datetime.now(timezone.utc) + expires_delta

    to_enconde.update({"exp": expire})

    encode_jwt=jwt.encode(
        to_enconde,
        SECRET_KEY,
        algorithm=ALGORITHM
    )

    return encode_jwt


async def get_current_user(
    request: Request,
    session: Annotated[Session, Depends(get_session)]
):
    
    credentials_exception=HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials"
    )

    token=request.cookies.get("access_token")

    if token is None:
        raise credentials_exception
    
    try:
        payload=jwt.decode(
            str(token),
            SECRET_KEY,
            algorithms=ALGORITHM
        )

        current_user=json.loads(payload["sub"])

        user=session.exec(
            select(Users).where(
                Users.email==current_user["email"]
            )
        ).first()

        if user is None:
            raise credentials_exception
        
        return UserReadSchema(
            id=str(user.id),
            email=user.email,
            name=user.name
        )
    
    except jwt.ExpiredSignatureError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token expired"
        )   
    
    except jwt.InvalidTokenError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token invalid"
        )
    
    except Exception as e:
        print(str(e))

        raise credentials_exception