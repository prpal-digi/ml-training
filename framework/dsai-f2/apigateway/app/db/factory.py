import json
from app.db.mysql.operations import MySQLDB

def get_db():
    with open("app/config/config.json") as f:
        db_type = json.load(f)["database"]["type"].lower()

    if db_type == "mysql":
        return MySQLDB()

    if db_type == "postgres":
        raise NotImplementedError("Postgres not enabled yet")

    if db_type == "oracle":
        raise NotImplementedError("Oracle not enabled yet")

    if db_type == "sqlserver":
        raise NotImplementedError("SQL Server not enabled yet")

    raise ValueError(f"Unsupported DB type: {db_type}")
