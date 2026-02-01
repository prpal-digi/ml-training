"""
Core abstraction layer for Universal AI Data Framework
"""
from core.connectivity.rest_connection import RESTConnection
from core.connectivity.jdbc_connection import JDBCConnection
from core.connectivity.s3a_connection import S3AConnection
from core.connectivity.base_connection import IConnection

__all__ = [
    "RESTConnection",
    "JDBCConnection",
    "S3AConnection",
    "IConnection"
]

