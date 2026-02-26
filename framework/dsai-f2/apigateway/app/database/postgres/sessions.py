# app/db/postgres/connection.py
import json
# import psycopg2
# from psycopg2.pool import ThreadedConnectionPool


# class PostgresConnection:
#     _pool = None

#     @classmethod
#     def get_pool(cls):
#         if cls._pool is None:
#             with open("config.json") as f:
#                 cfg = json.load(f)["database"]

#             cls._pool = ThreadedConnectionPool(
#                 minconn=1,
#                 maxconn=cfg.get("pool_size", 10),
#                 host=cfg["host"],
#                 port=cfg.get("port", 5432),
#                 user=cfg["username"],
#                 password=cfg["password"],
#                 dbname=cfg["name"],
#             )
#         return cls._pool

#     @classmethod
#     def get_connection(cls):
#         return cls.get_pool().getconn()

#     @classmethod
#     def release_connection(cls, conn):
#         cls.get_pool().putconn(conn)
# Note: Postgres DB connection code is commented out as psycopg2 is not installed in the environment.   