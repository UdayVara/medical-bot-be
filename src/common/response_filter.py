from typing import Any

from src.common.schemas.common_schema import ApiResponse


def success_response(
    message: str = "Success",
    statusCode: int = 200,
    data: Any = None,
) -> ApiResponse[Any]:
    return ApiResponse(
        message=message,
        data=data,
        statusCode= statusCode
    )