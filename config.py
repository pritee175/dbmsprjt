import os


def get_db_config() -> dict:
    """Return MySQL configuration for mysql.connector pooling.

    Values can be provided through environment variables; falls back to placeholders.
    Ask the user to provide these or set them as environment variables.
    """
    return {
        'host': os.getenv('DB_HOST', 'localhost'),
        'user': os.getenv('DB_USER', 'root'),
        'password': os.getenv('DB_PASSWORD', 'karpe2005'),
        'database': os.getenv('DB_NAME', 'loan_management'),
        'pool_name': os.getenv('DB_POOL_NAME', 'loan_pool'),
        'pool_size': int(os.getenv('DB_POOL_SIZE', '10')),
        'auth_plugin': os.getenv('DB_AUTH_PLUGIN', None) or 'mysql_native_password',
    }


