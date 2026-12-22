import argon2
from django.contrib.auth.models import User
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.db import IntegrityError, connection
from drf_spectacular.utils import extend_schema
from pydantic import BaseModel, Field, model_validator
from rest_framework.decorators import api_view, authentication_classes, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.request import Request
from rest_framework.response import Response

_min_username_length = 4
_max_username_length = 32
_min_password_length = 8
_max_password_length = 32
_printable_ascii_str_pattern = r"^[\x21-\x7E]+$"
_password_hasher = argon2.PasswordHasher()


class Register(BaseModel):
    username: str = Field(
        ...,
        min_length=_min_username_length,
        max_length=_max_username_length,
        pattern=_printable_ascii_str_pattern,
    )
    password: str = Field(
        ...,
        min_length=_min_password_length,
        max_length=_max_password_length,
        pattern=_printable_ascii_str_pattern,
    )

    @model_validator(mode="after")
    def validate_password(self) -> "Register":
        try:
            validate_password(
                self.password,
                user=User(username=self.username),
            )
        except ValidationError as exc:
            raise ValueError("\n".join(exc.messages)) from exc
        return self


@extend_schema(
    request=Register,
    responses={201: None, 409: None},
)
@api_view(["POST"])
@authentication_classes([])
@permission_classes([AllowAny])
def register(request: Request) -> Response:
    data = Register.model_validate(request.data)
    password_hash = _password_hasher.hash(data.password)
    try:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                INSERT INTO \"users\" (\"username\", \"password_hash\")
                VALUES (%s, %s)
                RETURNING \"id\"
                """,
                [data.username, password_hash],
            )
            id = cursor.fetchone()[0]
    except IntegrityError:
        return Response(status=409)
    request.session.cycle_key()
    request.session["user_id"] = id
    request.session["user_username"] = data.username
    return Response(status=201)


class Login(BaseModel):
    username: str = Field(
        ...,
        min_length=_min_username_length,
        max_length=_max_username_length,
        pattern=_printable_ascii_str_pattern,
    )
    password: str = Field(
        ...,
        min_length=_min_password_length,
        max_length=_max_password_length,
        pattern=_printable_ascii_str_pattern,
    )


@extend_schema(
    request=Login,
    responses={201: None, 400: None, 404: None},
)
@api_view(["POST"])
@authentication_classes([])
@permission_classes([AllowAny])
def login(request: Request) -> Response:
    data = Login.model_validate(request.data)
    with connection.cursor() as cursor:
        cursor.execute(
            'SELECT "id", "password_hash" FROM "users" WHERE "username" = %s',
            [data.username],
        )
        row = cursor.fetchone()
        if row is None:
            return Response(status=404)
        id, password_hash = row
    try:
        _password_hasher.verify(password_hash, data.password)
    except argon2.exceptions.VerifyMismatchError:
        return Response(status=400)
    request.session.cycle_key()
    request.session["user_id"] = id
    request.session["user_username"] = data.username
    return Response(status=200)


@extend_schema(request=None, responses={204: None})
@api_view(["POST"])
def logout(request: Request) -> Response:
    request.session.flush()
    return Response(status=204)


class Profile(BaseModel):
    username: str


@extend_schema(request=None, responses={200: Profile, 204: None})
@api_view(["GET"])
@permission_classes([AllowAny])
def profile(request: Request) -> Response:
    if not request.user.is_authenticated:
        return Response(status=204)
    return Response(Profile(username=request.user.username), status=200)
