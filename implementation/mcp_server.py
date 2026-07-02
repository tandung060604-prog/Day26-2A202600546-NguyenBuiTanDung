from fastmcp import FastMCP
from db import SQLiteAdapter, ValidationError
import os
import json

# Create the server object.
mcp = FastMCP("SQLite Lab MCP Server")

# Initialize database adapter
db_path = os.path.join(os.path.dirname(__file__), "lab.db")
adapter = SQLiteAdapter(db_path)

@mcp.tool(name="search")
def search(
    table: str, 
    filters: list[list] = None, 
    columns: list[str] = None, 
    limit: int = 20, 
    offset: int = 0, 
    order_by: str = None, 
    descending: bool = False
) -> str:
    """
    Search for records in a database table.
    - table: Name of the table.
    - filters: Optional list of filters, where each filter is a list of [column_name, operator, value]. Example: [["cohort", "=", "A1"]]
    - columns: Optional list of columns to return.
    - limit: Maximum number of rows to return (default 20).
    - offset: Number of rows to skip.
    - order_by: Column to order by.
    - descending: Set to true for descending order.
    """
    try:
        results = adapter.search(
            table=table,
            columns=columns,
            filters=filters,
            limit=limit,
            offset=offset,
            order_by=order_by,
            descending=descending
        )
        return json.dumps(results, indent=2)
    except ValidationError as e:
        return f"Validation Error: {str(e)}"
    except Exception as e:
        return f"Error: {str(e)}"

@mcp.tool(name="insert")
def insert(table: str, values: dict) -> str:
    """
    Insert a new record into a database table.
    - table: Name of the table.
    - values: A dictionary of column-value pairs to insert. Example: {"name": "John", "score": 100, "cohort": "A1"}
    """
    try:
        result = adapter.insert(table=table, values=values)
        return json.dumps(result, indent=2)
    except ValidationError as e:
        return f"Validation Error: {str(e)}"
    except Exception as e:
        return f"Error: {str(e)}"

@mcp.tool(name="aggregate")
def aggregate(table: str, metric: str, column: str = None, filters: list[list] = None, group_by: str = None) -> str:
    """
    Perform an aggregation query on a table.
    - table: Name of the table.
    - metric: One of 'count', 'avg', 'sum', 'min', 'max'.
    - column: Column to apply the metric on (required unless metric is 'count').
    - filters: Optional list of filters.
    - group_by: Optional column to group the results by.
    """
    try:
        results = adapter.aggregate(
            table=table,
            metric=metric,
            column=column,
            filters=filters,
            group_by=group_by
        )
        return json.dumps(results, indent=2)
    except ValidationError as e:
        return f"Validation Error: {str(e)}"
    except Exception as e:
        return f"Error: {str(e)}"

@mcp.resource("schema://database")
def database_schema() -> str:
    """
    Get the full database schema including all tables.
    """
    try:
        tables = adapter.list_tables()
        full_schema = {}
        for t in tables:
            full_schema[t] = adapter.get_table_schema(t)
        return json.dumps(full_schema, indent=2)
    except Exception as e:
        return f"Error: {str(e)}"

@mcp.resource("schema://table/{table_name}")
def table_schema(table_name: str) -> str:
    """
    Get the schema for a specific table.
    """
    try:
        schema = adapter.get_table_schema(table_name)
        return json.dumps(schema, indent=2)
    except ValidationError as e:
        return f"Validation Error: {str(e)}"
    except Exception as e:
        return f"Error: {str(e)}"

if __name__ == "__main__":
    mcp.run()
