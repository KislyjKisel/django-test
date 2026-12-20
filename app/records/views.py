import base64
import os

from django.db import IntegrityError, connection
from drf_spectacular.utils import extend_schema
from pydantic import AwareDatetime, BaseModel, Field
from rest_framework.decorators import api_view
from rest_framework.request import Request
from rest_framework.response import Response

_max_unit_id = 2**63 - 1


class Generate(BaseModel):
    length: int = Field(8, ge=1, le=32)


class BadUnitId(BaseModel):
    error: str = "unit_id out of range"


@extend_schema(
    request=Generate,
    responses={201: None, 400: BadUnitId, 409: None},
)
@api_view(["POST"])
def generate(request: Request, unit_id: int) -> Response:
    if unit_id < 1 or unit_id > _max_unit_id:
        return Response(BadUnitId(), status=400)
    data = Generate.model_validate(request.data)
    entropy = os.urandom(data.length)
    try:
        with connection.cursor() as cursor:
            cursor.execute(
                'INSERT INTO "records" ("id", "user_id", "entropy") VALUES (%s, %s, %s)',
                [unit_id, request.user.id, entropy],
            )
    except IntegrityError:
        return Response(status=409)
    return Response(status=201)


class GetRecord(BaseModel):
    created_at: AwareDatetime
    entropy: str = Field(json_schema_extra={"format": "byte"})


@extend_schema(
    request=None,
    responses={200: GetRecord, 400: BadUnitId, 404: None},
)
@api_view(["GET"])
def get(request: Request, unit_id: int) -> Response:
    if unit_id < 1 or unit_id > _max_unit_id:
        return Response(BadUnitId(), status=400)
    with connection.cursor() as cursor:
        cursor.execute(
            """
            SELECT \"created_at\", \"entropy\" FROM \"records\"
            WHERE \"user_id\" = %s AND \"id\" = %s;
            """,
            [request.user.id, unit_id],
        )
        row = cursor.fetchone()
        if row is None:
            return Response(status=404)
        created_at, entropy = row
    return Response(
        GetRecord(created_at=created_at, entropy=base64.b64encode(entropy).decode("ascii")),
        status=200,
    )
