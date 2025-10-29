import mysql.connector
from mysql.connector import pooling
from contextlib import contextmanager

_cnx_pool = None


def init_connection_pool(db_config: dict) -> None:
    global _cnx_pool
    if _cnx_pool is None:
        _cnx_pool = pooling.MySQLConnectionPool(
            pool_name=db_config.get('pool_name', 'loan_pool'),
            pool_size=db_config.get('pool_size', 10),
            host=db_config.get('host'),
            user=db_config.get('user'),
            password=db_config.get('password'),
            database=db_config.get('database'),
            auth_plugin=db_config.get('auth_plugin', 'mysql_native_password'),
        )


@contextmanager
def get_connection():
    if _cnx_pool is None:
        raise RuntimeError('Connection pool not initialized. Call init_connection_pool first.')
    cnx = _cnx_pool.get_connection()
    try:
        yield cnx
    finally:
        cnx.close()


@contextmanager
def transaction():
    """Context manager providing a transactional cursor.
    Commits on success, rolls back on exception.
    """
    with get_connection() as cnx:
        cursor = cnx.cursor(dictionary=True)
        try:
            yield cursor
            cnx.commit()
        except Exception:
            cnx.rollback()
            raise
        finally:
            cursor.close()


