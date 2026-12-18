"""Shared database configuration; never log credentials."""
import os, sqlite3, time, logging
from pathlib import Path
from contextlib import contextmanager
from threading import Lock
log = logging.getLogger('lanmei.db')
DB = bool(os.getenv('DB_HOST') or os.getenv('DATABASE_URL') or os.getenv('RAILWAY_ENVIRONMENT') or os.getenv('RAILWAY_ENVIRONMENT_NAME'))
TABLES = ('jobs','market','logs','attempts','job_skills','team_members','queue')
_lock = Lock()
_ready = False

def parameters():
    if os.getenv('DB_HOST'):
        for key in ('DB_HOST','DB_USER','DB_PASSWORD'):
            if not os.getenv(key): raise ValueError('Missing '+key)
        port = int(os.getenv('DB_PORT','5432'))
        if port != 5432: raise ValueError('Use session pooler port 5432')
        return dict(host=os.environ['DB_HOST'].strip(), port=port, dbname=os.getenv('DB_NAME','postgres'), user=os.environ['DB_USER'].strip(), password=os.environ['DB_PASSWORD'], sslmode='require', connect_timeout=8)
    from psycopg.conninfo import conninfo_to_dict
    url = os.getenv('DATABASE_URL','').strip()
    if not url: raise ValueError('Missing DATABASE_URL or DB_HOST')
    p = conninfo_to_dict(url)
    if not all(p.get(k) for k in ('host','user','password','dbname')): raise ValueError('Incomplete DATABASE_URL')
    if p.get('port','5432') != '5432': raise ValueError('Use session pooler port 5432')
    p.update(sslmode='require',connect_timeout=8)
    return p

def error_code(exc):
    s = str(exc).lower()
    if getattr(exc,'sqlstate',None)=='28P01' or 'password authentication failed' in s: return 'DB_AUTH_FAILED'
    if 'tenant or user not found' in s: return 'DB_USER_INVALID'
    if isinstance(exc, ValueError) or 'invalid connection option' in s: return 'DB_CONFIG_INVALID'
    if getattr(exc,'sqlstate',None)=='42P01': return 'DB_SCHEMA_MISSING'
    if 'timeout' in s or 'connection refused' in s or 'could not translate' in s: return 'DB_NETWORK_FAILED'
    return 'DB_UNAVAILABLE'

@contextmanager
def conn():
    if DB:
        import psycopg
        from psycopg.rows import dict_row
        p = parameters()
        for attempt in range(2):
            try:
                c = psycopg.connect(**p,row_factory=dict_row)
                break
            except psycopg.OperationalError as exc:
                code = error_code(exc)
                if attempt or code != 'DB_NETWORK_FAILED':
                    log.error('Database connection: %s',code)
                    raise
                time.sleep(1)
    else:
        c=sqlite3.connect(os.getenv('SQLITE_PATH',str(Path(__file__).parent/'lanmei.db')),timeout=30)
        c.row_factory=sqlite3.Row
    try:
        yield c
        c.commit()
    except Exception:
        c.rollback(); raise
    finally: c.close()

def sql(c,q,args=()): return c.execute(q.replace('?','%s') if DB else q,args)
def run(q,args=(),fetch=False):
    with conn() as c:
        r=sql(c,q,args)
        return [dict(x) for x in r.fetchall()] if fetch else r.rowcount

def ready():
    global _ready
    with _lock:
        with conn() as c:
            if not DB and not _ready:
                c.executescript((Path(__file__).parent/'sqlite_schema.sql').read_text())
            for table in TABLES:
                sql(c,'SELECT 1 FROM '+('public.' if DB else '')+table+' LIMIT 0')
            sql(c,'SELECT 1')
        _ready=True
