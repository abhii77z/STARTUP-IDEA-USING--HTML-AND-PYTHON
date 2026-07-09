# config.py - MySQL Configuration
import os
import mysql.connector
from mysql.connector import pooling

class MySQL(object):
    def __init__(self, db_name=None, username=None, password=None, host=None, port=None):
        if db_name is None:
            db_name = os.getenv("MYSQL_DATABASE") or "startup_validator"
        if username is None:
            username = os.getenv("MYSQL_USERNAME") or "root"
        if password is None:
            password = os.getenv("MYSQL_PASSWORD") or ""
        if host is None:
            host = os.getenv("MYSQL_HOST") or "localhost"
        if port is None:
            port = os.getenv("MYSQL_PORT") or "3306"
        
        self.pool = mysql.connector.pooling.MySQLConnectionPool(
            pool_name="startup_pool",
            pool_size=5,
            pool_reset_session=True,
            host=host,
            port=port,
            database=db_name,
            user=username,
            password=password
        )
    
    def get_connection(self):
        return self.pool.get_connection()
    
    def execute_query(self, query, params=None, fetch=False, fetch_one=False):
        conn = self.get_connection()
        cursor = conn.cursor(dictionary=True)
        try:
            cursor.execute(query, params or ())
            if fetch:
                result = cursor.fetchone() if fetch_one else cursor.fetchall()
                return result
            else:
                conn.commit()
                return cursor.lastrowid if cursor.lastrowid else cursor.rowcount
        except Exception as e:
            conn.rollback()
            raise e
        finally:
            cursor.close()
            conn.close()
    
    def insert_one(self, table, data):
        columns = ', '.join(data.keys())
        placeholders = ', '.join(['%s'] * len(data))
        query = f"INSERT INTO {table} ({columns}) VALUES ({placeholders})"
        return self.execute_query(query, tuple(data.values()))
    
    def find_one(self, table, conditions):
        where_clause = ' AND '.join([f"{k} = %s" for k in conditions.keys()])
        query = f"SELECT * FROM {table} WHERE {where_clause} LIMIT 1"
        return self.execute_query(query, tuple(conditions.values()), fetch=True, fetch_one=True)
    
    def find_all(self, table, conditions=None):
        query = f"SELECT * FROM {table}"
        params = ()
        if conditions:
            where_clause = ' AND '.join([f"{k} = %s" for k in conditions.keys()])
            query += f" WHERE {where_clause}"
            params = tuple(conditions.values())
        return self.execute_query(query, params, fetch=True) or []
    
    def update_one(self, table, conditions, new_values):
        set_clause = ', '.join([f"{k} = %s" for k in new_values.keys()])
        where_clause = ' AND '.join([f"{k} = %s" for k in conditions.keys()])
        query = f"UPDATE {table} SET {set_clause} WHERE {where_clause}"
        params = tuple(list(new_values.values()) + list(conditions.values()))
        return self.execute_query(query, params)
    
    def count(self, table, conditions=None):
        query = f"SELECT COUNT(*) as count FROM {table}"
        params = ()
        if conditions:
            where_clause = ' AND '.join([f"{k} = %s" for k in conditions.keys()])
            query += f" WHERE {where_clause}"
            params = tuple(conditions.values())
        result = self.execute_query(query, params, fetch=True, fetch_one=True)
        return result['count'] if result else 0

def get_id(id_value):
    if isinstance(id_value, int):
        return id_value
    try:
        return int(id_value)
    except (ValueError, TypeError):
        return None