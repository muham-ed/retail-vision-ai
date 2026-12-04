import threading
import psycopg2
from psycopg2.extras import RealDictCursor
from contextlib import contextmanager
import logging
from config.settings import settings

logger = logging.getLogger(__name__)

# Verify DB existence once per process
_db_verified = False
_db_lock = threading.Lock()


def ensure_database_exists():
    """Create DB if missing. Runs once per process (thread-safe)."""
    global _db_verified
    if _db_verified:
        return
    with _db_lock:
        if _db_verified:
            return
        try:
            conn = psycopg2.connect(
                host=settings.POSTGRES_HOST,
                port=settings.POSTGRES_PORT,
                dbname="postgres",
                user=settings.POSTGRES_USER,
                password=settings.POSTGRES_PASSWORD,
            )
            conn.autocommit = True
            cur = conn.cursor()
            cur.execute("SELECT 1 FROM pg_database WHERE datname = %s",
                        (settings.POSTGRES_DB,))
            if not cur.fetchone():
                cur.execute(f'CREATE DATABASE "{settings.POSTGRES_DB}"')
                logger.info(f"Database '{settings.POSTGRES_DB}' created.")
            cur.close()
            conn.close()
        except Exception as e:
            logger.warning(f"Could not verify database existence: {e}")
        _db_verified = True


def get_db_connection():
    ensure_database_exists()
    return psycopg2.connect(
        host=settings.POSTGRES_HOST,
        port=settings.POSTGRES_PORT,
        dbname=settings.POSTGRES_DB,
        user=settings.POSTGRES_USER,
        password=settings.POSTGRES_PASSWORD,
    )


@contextmanager
def get_db_cursor():
    conn = get_db_connection()
    conn.autocommit = False
    cursor = conn.cursor(cursor_factory=RealDictCursor)
    try:
        yield cursor
        conn.commit()
    except Exception as e:
        conn.rollback()
        logger.error(f"Database transaction error: {e}")
        raise e
    finally:
        cursor.close()
        conn.close()

