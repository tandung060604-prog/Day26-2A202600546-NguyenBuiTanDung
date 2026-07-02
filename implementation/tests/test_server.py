import pytest
import json
import os
import sys

# Add the parent directory to sys.path so we can import from implementation
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from init_db import create_database, DB_PATH
from mcp_server import search, insert, aggregate, database_schema, table_schema

@pytest.fixture(scope="session", autouse=True)
def setup_database():
    """Create the test database before running tests."""
    create_database()
    yield
    # We could remove the db here, but keeping it is fine for inspection
    # if os.path.exists(DB_PATH):
    #     os.remove(DB_PATH)

def test_database_schema_resource():
    result = database_schema()
    assert "Error" not in result
    schema = json.loads(result)
    assert "students" in schema
    assert "courses" in schema
    assert "enrollments" in schema

def test_table_schema_resource():
    result = table_schema("students")
    assert "Error" not in result
    schema = json.loads(result)
    assert len(schema) > 0
    names = [col['name'] for col in schema]
    assert "name" in names
    assert "cohort" in names

    # Invalid table
    result = table_schema("missing_table")
    assert "Validation Error" in result

def test_search_tool():
    # Valid search
    result = search(table="students", filters=[["cohort", "=", "A1"]])
    assert "Error" not in result
    rows = json.loads(result)
    assert len(rows) > 0
    for row in rows:
        assert row["cohort"] == "A1"

    # Invalid table
    result = search(table="missing_table")
    assert "Validation Error" in result

    # Invalid column in filter
    result = search(table="students", filters=[["missing_col", "=", "A1"]])
    assert "Validation Error" in result

def test_insert_tool():
    # Valid insert
    result = insert(table="students", values={"name": "Test Student", "cohort": "C3", "score": 100})
    assert "Error" not in result
    row = json.loads(result)
    assert row["id"] is not None
    assert row["name"] == "Test Student"

    # Invalid column insert
    result = insert(table="students", values={"name": "Test", "missing_col": 1})
    assert "Validation Error" in result

def test_aggregate_tool():
    # Valid aggregate
    result = aggregate(table="students", metric="count")
    assert "Error" not in result
    rows = json.loads(result)
    assert len(rows) == 1
    assert "value" in rows[0]
    assert rows[0]["value"] > 0

    # Group by
    result = aggregate(table="students", metric="avg", column="score", group_by="cohort")
    assert "Error" not in result
    rows = json.loads(result)
    assert len(rows) > 0
    for row in rows:
        assert "cohort" in row
        assert "value" in row

    # Invalid metric
    result = aggregate(table="students", metric="invalid_metric")
    assert "Validation Error" in result
