from mysql.connector import pooling
from app.config import DB_HOST, DB_USER, DB_PASSWORD, DB_NAME

connection_pool = pooling.MySQLConnectionPool(
    pool_name="cinemax_pool",
    pool_size=5,
    host=DB_HOST,
    user=DB_USER,
    password=DB_PASSWORD,
    database=DB_NAME, charset="utf8mb4", ssl_verify_cert=False
)

def get_db_connection():
    return connection_pool.get_connection()
