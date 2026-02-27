# app/db/oracle/connection.py
import json
#import cx_Oracle


# class OracleConnection:
#     _pool = None

#     @classmethod
#     def get_pool(cls):
#         if cls._pool is None:
#             with open("config.json") as f:
#                 cfg = json.load(f)["database"]

#             dsn = cx_Oracle.makedsn(
#                 cfg["host"],
#                 cfg.get("port", 1521),
#                 service_name=cfg.get("service_name")
#             )

#             cls._pool = cx_Oracle.SessionPool(
#                 user=cfg["username"],
#                 password=cfg["password"],
#                 dsn=dsn,
#                 min=1,
#                 max=cfg.get("pool_size", 10),
#                 increment=1,
#                 threaded=True,
#                 encoding="UTF-8"
#             )
#         return cls._pool

#     @classmethod
#     def get_connection(cls):
#         return cls.get_pool().acquire()

#     @classmethod
#     def release_connection(cls, conn):
#         cls.get_pool().release(conn)
# Note: Oracle DB connection code is commented out as cx_Oracle is not installed in the environment.