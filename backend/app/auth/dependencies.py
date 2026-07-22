from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import decode_access_token
from app.auth.repository import UserRepository


security = HTTPBearer()



def get_current_user(
    credentials = Depends(security),
    db: Session = Depends(get_db)
):

    token = credentials.credentials


    try:

        payload = decode_access_token(token)

        user_id = payload.get("sub")


        if not user_id:
            raise Exception()


    except Exception:

        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication token"
        )


    user_repo = UserRepository(db)


    user = user_repo.get_by_id(
        int(user_id)
    )


    if not user:

        raise HTTPException(
            status_code=401,
            detail="User not found"
        )


    return user