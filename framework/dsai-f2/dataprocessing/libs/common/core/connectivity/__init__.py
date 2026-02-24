"""
Core abstraction layer for Universal AI Data Framework
"""
from common.core.connectivity.rest_connection import RESTConnection
from common.core.connectivity.jdbc_connection import JDBCConnection
from common.core.connectivity.s3a_connection import S3AConnection
from common.core.connectivity.base_connection import IConnection

__all__ = [
    "RESTConnection",
    "JDBCConnection",
    "S3AConnection",
    "IConnection"
]

