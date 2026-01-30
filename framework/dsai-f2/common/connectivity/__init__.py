"""
Core abstraction layer for Universal AI Data Framework
"""
from connectivity.rest_connection import RESTConnection
from connectivity.jdbc_connection import JDBCConnection
from connectivity.s3a_connection import S3AConnection
from connectivity.base_connection import IConnection

__all__ = [
    "RESTConnection",
    "JDBCConnection",
    "S3AConnection",
    "IConnection"
]

