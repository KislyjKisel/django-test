CREATE DATABASE "app_db";
\connect "app_db";

CREATE TABLE "users" (
  "id" BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  "username" VARCHAR(32) NOT NULL UNIQUE CHECK ("username" ~ '^[[:graph:]]{4,32}$'),
  "password_hash" VARCHAR(255) NOT NULL
);

CREATE TABLE "user_sessions" (
  "key" VARCHAR(40) PRIMARY KEY,
  "data" TEXT NOT NULL,
  "expires_at" TIMESTAMPTZ NOT NULL
);

CREATE TABLE "records" (
  "id" BIGINT,
  "user_id" BIGINT REFERENCES "users" ("id") ON DELETE CASCADE,
  "created_at" TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  "entropy" BYTEA NOT NULL CHECK (OCTET_LENGTH("entropy") <= 32),
  PRIMARY KEY ("user_id", "id")
);
