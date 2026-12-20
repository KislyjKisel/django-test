from pydantic import ValidationError
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import exception_handler


def pydantic_exception_handler(exc, context):
    if isinstance(exc, ValidationError):
        return Response(
            {"detail": "Validation error", "errors": exc.errors(include_context=False)},
            status=status.HTTP_400_BAD_REQUEST,
        )
    return exception_handler(exc, context)
