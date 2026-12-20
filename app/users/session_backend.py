from django.conf import settings
from django.contrib.sessions.backends.base import CreateError, SessionBase
from django.db import IntegrityError, connection


class SessionStore(SessionBase):
    def exists(self, session_key):
        with connection.cursor() as cursor:
            cursor.execute(
                'SELECT EXISTS(SELECT 1 FROM "user_sessions" WHERE "key" = %s)',
                [session_key],
            )
            return cursor.fetchone()[0]

    def create(self: SessionBase):
        while True:
            self._session_key = self._get_new_session_key()  # ty: ignore[missing-attribute]
            try:
                self.save(must_create=True)
            except CreateError:
                continue
            self.modified = True
            return

    def save(self, must_create=False):
        if self.session_key is None:
            return self.create()

        data = self.encode(self._get_session(no_load=must_create))  # ty: ignore[missing-attribute]

        with connection.cursor() as cursor:
            if must_create:
                try:
                    cursor.execute(
                        """
                        INSERT INTO \"user_sessions\" (\"key\", \"data\", \"expires_at\")
                        VALUES (%s, %s, NOW() + MAKE_INTERVAL(secs => %s))
                        """,
                        [self.session_key, data, settings.SESSION_COOKIE_AGE],
                    )
                except IntegrityError:
                    raise CreateError
            else:
                cursor.execute(
                    """
                    INSERT INTO \"user_sessions\" (\"key\", \"data\", \"expires_at\")
                    VALUES (%s, %s, NOW() + MAKE_INTERVAL(secs => %s))
                    ON CONFLICT (\"key\") DO UPDATE
                    SET \"data\" = EXCLUDED.data,
                        \"expires_at\" = EXCLUDED.expires_at
                    """,
                    [self.session_key, data, settings.SESSION_COOKIE_AGE],
                )

    def delete(self, session_key=None):
        if session_key is None:
            if self.session_key is None:
                return
            session_key = self.session_key
        with connection.cursor() as cursor:
            cursor.execute(
                'DELETE FROM "user_sessions" WHERE "key" = %s',
                [session_key],
            )

    def load(self):
        with connection.cursor() as cursor:
            cursor.execute(
                """
                SELECT \"data\" FROM \"user_sessions\"
                WHERE \"key\" = %s AND \"expires_at\" > NOW()
                """,
                [self.session_key],
            )
            row = cursor.fetchone()
        if row:
            return self.decode(row[0])
        self._session_key = None
        return {}

    @classmethod
    def clear_expired(cls):
        with connection.cursor() as cursor:
            cursor.execute('DELETE FROM "user_sessions" WHERE "expires_at" < NOW()')
