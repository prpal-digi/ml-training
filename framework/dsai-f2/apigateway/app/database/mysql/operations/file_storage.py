import time
import mysql.connector
from contextlib import contextmanager

from app.db.base import BaseDB
from app.db.mysql.connection import MySQLConnection


class MySQLDB(BaseDB):

    # -------------------------------
    # CONNECTION
    # -------------------------------
    def get_connection(self):
        return MySQLConnection.get_pool().get_connection()

    # -------------------------------
    # TRANSACTION WRAPPER
    # -------------------------------
    @contextmanager
    def transaction(self, retries=2, retry_delay=0.5):
        attempt = 0
        while True:
            conn = self.get_connection()
            try:
                yield conn
                conn.commit()
                break
            except mysql.connector.Error:
                conn.rollback()
                attempt += 1
                if attempt > retries:
                    raise
                time.sleep(retry_delay)
            finally:
                conn.close()

    # -------------------------------
    # READ OPERATIONS
    # -------------------------------
    def validate_tenant_and_user(self, tenant_code, username, api_key):
        conn = self.get_connection()
        cur = conn.cursor(dictionary=True)
        try:
            cur.execute("""
                SELECT u.user_id, c.customer_id
                FROM users u
                JOIN customers c ON u.customer_id = c.customer_id
                JOIN licenses l ON l.customer_id = c.customer_id
                WHERE c.customer_code = %s
                  AND u.username = %s
                  AND l.api_key = %s
                  AND l.status = 'ACTIVE'
                  AND u.status = 'ACTIVE'
                  AND (l.end_date IS NULL OR l.end_date >= NOW())
            """, (tenant_code, username, api_key))
            return cur.fetchone()
        finally:
            cur.close()
            conn.close()

    # -------------------------------
    # This method retrieves storage configuration details for a specific customer and environment from the database.
    # -------------------------------
    def get_storage_provider_config(self, customer_id, environment):
        print(f"Fetching storage provider config for customer_id={customer_id}, environment={environment}")
        conn = self.get_connection()
        cur = conn.cursor(dictionary=True)
        try:
            cur.execute("""
                SELECT *
                FROM storage_provider_config
                WHERE customer_id = %s
                  AND environment = %s
            """, (customer_id, environment))
            return cur.fetchone()
        finally:
            cur.close()
            conn.close()

    # -------------------------------
    # WRITE OPERATIONS
    # -------------------------------
    def insert_file_storage(self, **data):
        with self.transaction() as conn:
            cur = conn.cursor()
            cur.execute("""
                INSERT INTO file_storage (
                    file_id, customer_id, uploaded_by,
                    file_name, file_path, file_size_bytes,
                    file_type, access_level, storage_provider,
                    checksum, status
                ) VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
            """, (
                data["file_id"],
                data["customer_id"],
                data["user_id"],
                data["file_name"],
                data["file_path"],
                data["size"],
                data["file_type"],
                data["access_level"],
                data["storage_provider"],
                data["checksum"],
                "ACTIVE"
            ))
