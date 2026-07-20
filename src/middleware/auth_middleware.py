# src/middleware/auth_middleware.py

from fastapi import Request, Depends, HTTPException
from fastapi.responses import JSONResponse
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from jwt import ExpiredSignatureError, InvalidTokenError

from src.utils.jwt.jwt_service import verify_access_token


async def auth_middleware(request: Request, call_next):

    authorization = request.headers.get("Authorization")

    if not authorization:
        return JSONResponse(
            status_code=401,
            content={
                "message": "Authorization token is required"
            }
        )

    try:
        scheme, token = authorization.split(" ", 1)

        if scheme.lower() != "bearer":
            return JSONResponse(
                status_code=401,
                content={
                    "message": "Invalid authentication scheme"
                }
            )

        payload = verify_access_token(token)

        # Your JWT payload:
        # {
        #     "sub": "user-uuid",
        #     "email": "user@email.com"
        # }

        request.state.user_id = payload.get("sub")
        request.state.user_email = payload.get("email")

    except ExpiredSignatureError:
        return JSONResponse(
            status_code=401,
            content={
                "message": "Token has expired"
            }
        )

    except InvalidTokenError:
        return JSONResponse(
            status_code=401,
            content={
                "message": "Invalid token"
            }
        )

    except Exception:
        return JSONResponse(
            status_code=401,
            content={
                "message": "Authentication failed"
            }
        )

    return await call_next(request)


security = HTTPBearer()


def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security)
):
    try:
        token = credentials.credentials

        payload = verify_access_token(token)

        return {
            "id": payload.get("sub"),
            "email": payload.get("email")
        }

    except ExpiredSignatureError:
        raise HTTPException(
            status_code=401,
            detail="Token has expired"
        )

    except InvalidTokenError:
        raise HTTPException(
            status_code=401,
            detail="Invalid token"
        )

    except HTTPException:
        raise

    except Exception:
        raise HTTPException(
            status_code=401,
            detail="Authentication failed"
        )