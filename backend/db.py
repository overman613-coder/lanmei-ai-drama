
import os
import psycopg

print("===== LANMEI DATABASE DIAGNOSTIC =====", flush=True)

host = os.getenv("DB_HOST", "")
port = os.getenv("DB_PORT", "5432")
user = os.getenv("DB_USER", "")
dbname = os.getenv("DB_NAME", "postgres")
password = os.getenv("DB_PASSWORD", "")

print("DB_HOST:", repr(host), flush=True)
print("DB_PORT:", repr(port), flush=True)
print("DB_USER:", repr(user), flush=True)
print("DB_NAME:", repr(dbname), flush=True)

print("PASSWORD_PRESENT:", bool(password), flush=True)
print("PASSWORD_LENGTH:", len(password), flush=True)
print("PASSWORD_HAS_OUTER_SPACE:",
      password != password.strip(), flush=True)
print("PASSWORD_HAS_NEWLINE:",
      "\n" in password or "\r" in password, flush=True)
print("PASSWORD_HAS_OUTER_QUOTES:",
      password.startswith(("'", '"')) or
      password.endswith(("'", '"')), flush=True)

print("DATABASE_URL_PRESENT:",
      bool(os.getenv("DATABASE_URL")), flush=True)

print("STARTING CONNECTION TEST...", flush=True)

try:
    with psycopg.connect(
        host=host.strip(),
        port=int(port),
        dbname=dbname.strip(),
        user=user.strip(),
        password=password,
        sslmode="require",
        connect_timeout=10
    ) as conn:
        result = conn.execute("SELECT 1").fetchone()
        print("CONNECTION_SUCCESS:", result, flush=True)
        print("DB_AUTH_OK", flush=True)

except Exception as exc:
    print("CONNECTION_FAILED", flush=True)
    print("ERROR_TYPE:", type(exc).__name__, flush=True)
    print("SQLSTATE:", getattr(exc, "sqlstate", None), flush=True)

    message = str(exc).lower()

    if "password authentication failed" in message:
        print("REASON: PASSWORD_AUTH_FAILED", flush=True)
    elif "tenant or user not found" in message:
        print("REASON: TENANT_OR_USER_NOT_FOUND", flush=True)
    else:
        print("REASON: OTHER_CONNECTION_ERROR", flush=True)

    raise SystemExit(1)

print("===== DIAGNOSTIC COMPLETE =====", flush=True)
