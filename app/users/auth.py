from dataclasses import dataclass, field

from django.db import connection
from drf_spectacular.extensions import OpenApiAuthenticationExtension
from rest_framework.authentication import BaseAuthentication


@dataclass(frozen=True, slots=True)
class UserBase:
    is_authenticated: bool = field(init=False)


@dataclass(frozen=True, slots=True)
class AuthenticatedUser(UserBase):
    is_authenticated: bool = field(default=True, init=False)
    username: str
    id: int


@dataclass(frozen=True, slots=True)
class AnonymousUser(UserBase):
    is_authenticated: bool = field(default=False, init=False)


def session_authentication_middleware(get_response):
    def middleware(request):
        request.user = AnonymousUser()
        user_id = request.session.get("user_id")
        if user_id is not None:
            with connection.cursor() as cursor:
                cursor.execute(
                    'SELECT "id", "username" FROM "users" WHERE "id" = %s',
                    [user_id],
                )
                row = cursor.fetchone()
            if row is not None:
                request.user = AuthenticatedUser(id=row[0], username=row[1])
            else:
                request.session.flush()
        return get_response(request)

    return middleware


class SessionAuthentication(BaseAuthentication):
    def authenticate(self, request):
        user = getattr(request._request, "user", None)
        assert user is None or isinstance(user, UserBase)
        if user is None or not user.is_authenticated:
            return None
        return (user, None)

    def authenticate_header(self, request):
        # Returning a string makes DRF return 401 instead of 403 on unauthenticated requests
        return "Session"


class SessionAuthenticationSchema(OpenApiAuthenticationExtension):
    target_class = "users.auth.SessionAuthentication"
    name = "sessionAuth"

    def get_security_definition(self, auto_schema):
        return {
            "type": "apiKey",
            "in": "cookie",
            "name": "sessionid",
        }
