import sqlite3
import os

class ValidationError(Exception):
    """Raised when a request cannot be safely executed."""
    pass

class SQLiteAdapter:
    def __init__(self, db_path):
        self.db_path = db_path
        self._allowed_tables = None
        self._table_schemas = {}

    def _get_connection(self):
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def list_tables(self):
        if self._allowed_tables is not None:
            return self._allowed_tables
            
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'")
        tables = [row[0] for row in cursor.fetchall()]
        conn.close()
        
        self._allowed_tables = tables
        return tables

    def get_table_schema(self, table):
        self._validate_table(table)
        
        if table in self._table_schemas:
            return self._table_schemas[table]
            
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute(f"PRAGMA table_info({table})")
        columns = [dict(row) for row in cursor.fetchall()]
        conn.close()
        
        self._table_schemas[table] = columns
        return columns

    def _validate_table(self, table):
        allowed = self.list_tables()
        if table not in allowed:
            raise ValidationError(f"Table '{table}' does not exist.")

    def _validate_columns(self, table, columns):
        if not columns:
            return
        schema = self.get_table_schema(table)
        allowed_cols = {col['name'] for col in schema}
        for col in columns:
            if col not in allowed_cols:
                raise ValidationError(f"Column '{col}' does not exist in table '{table}'.")

    def search(self, table, columns=None, filters=None, limit=20, offset=0, order_by=None, descending=False):
        self._validate_table(table)
        if columns:
            self._validate_columns(table, columns)
            cols_sql = ", ".join(columns)
        else:
            cols_sql = "*"
            
        sql = f"SELECT {cols_sql} FROM {table}"
        params = []
        
        if filters:
            where_clauses = []
            for col, op, val in filters:
                self._validate_columns(table, [col])
                if op not in ['=', '>', '<', '>=', '<=', '!=', 'LIKE']:
                    raise ValidationError(f"Unsupported operator '{op}'.")
                where_clauses.append(f"{col} {op} ?")
                params.append(val)
            sql += " WHERE " + " AND ".join(where_clauses)
            
        if order_by:
            self._validate_columns(table, [order_by])
            direction = "DESC" if descending else "ASC"
            sql += f" ORDER BY {order_by} {direction}"
            
        if limit is not None:
            if not isinstance(limit, int) or limit < 0:
                raise ValidationError("Limit must be a non-negative integer.")
            sql += " LIMIT ?"
            params.append(limit)
            
        if offset:
            if not isinstance(offset, int) or offset < 0:
                raise ValidationError("Offset must be a non-negative integer.")
            sql += " OFFSET ?"
            params.append(offset)
            
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute(sql, params)
        rows = [dict(row) for row in cursor.fetchall()]
        conn.close()
        return rows

    def insert(self, table, values):
        self._validate_table(table)
        if not values:
            raise ValidationError("Values dict cannot be empty.")
            
        columns = list(values.keys())
        self._validate_columns(table, columns)
        
        cols_sql = ", ".join(columns)
        placeholders = ", ".join(["?"] * len(columns))
        sql = f"INSERT INTO {table} ({cols_sql}) VALUES ({placeholders})"
        params = [values[col] for col in columns]
        
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute(sql, params)
        inserted_id = cursor.lastrowid
        conn.commit()
        conn.close()
        
        return {"id": inserted_id, **values}

    def aggregate(self, table, metric, column=None, filters=None, group_by=None):
        self._validate_table(table)
        metric = metric.lower()
        if metric not in ['count', 'avg', 'sum', 'min', 'max']:
            raise ValidationError(f"Unsupported metric '{metric}'.")
            
        if metric == 'count' and column is None:
            metric_sql = "COUNT(*)"
        else:
            if column is None:
                raise ValidationError(f"Metric '{metric}' requires a column.")
            self._validate_columns(table, [column])
            metric_sql = f"{metric.upper()}({column})"
            
        sql_select = f"{metric_sql} AS value"
        if group_by:
            self._validate_columns(table, [group_by])
            sql_select = f"{group_by}, {sql_select}"
            
        sql = f"SELECT {sql_select} FROM {table}"
        params = []
        
        if filters:
            where_clauses = []
            for col, op, val in filters:
                self._validate_columns(table, [col])
                if op not in ['=', '>', '<', '>=', '<=', '!=', 'LIKE']:
                    raise ValidationError(f"Unsupported operator '{op}'.")
                where_clauses.append(f"{col} {op} ?")
                params.append(val)
            sql += " WHERE " + " AND ".join(where_clauses)
            
        if group_by:
            sql += f" GROUP BY {group_by}"
            
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute(sql, params)
        rows = [dict(row) for row in cursor.fetchall()]
        conn.close()
        return rows
