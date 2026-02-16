import json
from mysql.connector import pooling

class MySQLConnection:
    _pool = None

    @classmethod
    def get_pool(cls):
        if not cls._pool:
            with open("app/config/config.json") as f:
                cfg = json.load(f)["database"]

            cls._pool = pooling.MySQLConnectionPool(
                pool_name="mysql_pool",
                pool_size=10,
                host=cfg["host"],
                port=cfg["port"],
                user=cfg["username"],
                password=cfg["password"],
                database=cfg["name"],
                autocommit=False
            )
        return cls._pool
