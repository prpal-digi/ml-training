# app/db/sqlserver/connection.py
import json
#import pyodbc


    # class SQLServerConnection:

    #     @staticmethod
    #     def get_connection():
    #         with open("config.json") as f:
    #             cfg = json.load(f)["database"]

    #         conn_str = (
    #             "DRIVER={ODBC Driver 17 for SQL Server};"
    #             f"SERVER={cfg['host']},{cfg.get('port', 1433)};"
    #             f"DATABASE={cfg['name']};"
    #             f"UID={cfg['username']};"
    #             f"PWD={cfg['password']};"
    #             "TrustServerCertificate=yes;"
    #         )

    #         return pyodbc.connect(conn_str, autocommit=False)
# Note: SQL Server DB connection code is commented out as pyodbc is not installed in the environment.