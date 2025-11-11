# (C) British Crown Copyright 2020-2025, Met Office.
# Please see LICENSE.md for license details.
"""Tests for cdds.common.sqlite module."""

import sqlite3
import pytest

from cdds.common.sqlite import (
    generate_insert_sql,
    execute_insert_query,
    execute_query,
)


class TestGenerateInsertSql:
    """Tests for generate_insert_sql function."""

    def test_single_column(self):
        """Test generating insert SQL with a single column."""
        result = generate_insert_sql('users', ['name'])
        expected = 'INSERT INTO users (id, name) VALUES (NULL, ?)'
        assert result == expected

    def test_multiple_columns(self):
        """Test generating insert SQL with multiple columns."""
        result = generate_insert_sql('users', ['name', 'email', 'age'])
        expected = 'INSERT INTO users (id, name, email, age) VALUES (NULL, ?, ?, ?)'
        assert result == expected

    def test_empty_columns(self):
        """Test generating insert SQL with no columns."""
        result = generate_insert_sql('users', [])
        expected = 'INSERT INTO users (id, ) VALUES (NULL, )'
        assert result == expected

    def test_custom_primary_key(self):
        """Test generating insert SQL with a custom primary key name."""
        result = generate_insert_sql('users', ['name', 'email'], pk='user_id')
        expected = 'INSERT INTO users (user_id, name, email) VALUES (NULL, ?, ?)'
        assert result == expected

    def test_different_table_names(self):
        """Test generating insert SQL with different table names."""
        result = generate_insert_sql('products', ['title', 'price'])
        expected = 'INSERT INTO products (id, title, price) VALUES (NULL, ?, ?)'
        assert result == expected


class TestExecuteInsertQuery:
    """Tests for execute_insert_query function."""

    @pytest.fixture
    def db_connection(self):
        """Create an in-memory SQLite database for testing."""
        conn = sqlite3.connect(':memory:')
        cursor = conn.cursor()
        # Create a test table
        cursor.execute('''
            CREATE TABLE users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT,
                email TEXT,
                age INTEGER
            )
        ''')
        conn.commit()
        yield conn
        conn.close()

    def test_insert_single_row(self, db_connection):
        """Test inserting a single row with multiple columns."""
        cursor = db_connection.cursor()
        values = {'name': 'Alice', 'email': 'alice@example.com', 'age': 30}

        execute_insert_query(cursor, 'users', values)
        db_connection.commit()

        # Verify the data was inserted
        cursor.execute('SELECT name, email, age FROM users WHERE id = 1')
        result = cursor.fetchone()
        assert result == ('Alice', 'alice@example.com', 30)

    def test_insert_multiple_rows(self, db_connection):
        """Test inserting multiple rows sequentially."""
        cursor = db_connection.cursor()

        execute_insert_query(cursor, 'users', {'name': 'Bob', 'email': 'bob@example.com', 'age': 25})
        execute_insert_query(cursor, 'users', {'name': 'Charlie', 'email': 'charlie@example.com', 'age': 35})
        db_connection.commit()

        # Verify both rows were inserted
        cursor.execute('SELECT COUNT(*) FROM users')
        count = cursor.fetchone()[0]
        assert count == 2

        cursor.execute('SELECT name FROM users ORDER BY id')
        names = [row[0] for row in cursor.fetchall()]
        assert names == ['Bob', 'Charlie']

    def test_insert_partial_columns(self, db_connection):
        """Test inserting a row with only some columns."""
        cursor = db_connection.cursor()
        values = {'name': 'Dave'}

        execute_insert_query(cursor, 'users', values)
        db_connection.commit()

        # Verify the data was inserted with NULL for missing columns
        cursor.execute('SELECT name, email, age FROM users WHERE id = 1')
        result = cursor.fetchone()
        assert result == ('Dave', None, None)

    def test_insert_with_custom_primary_key(self):
        """Test inserting with a custom primary key name."""
        conn = sqlite3.connect(':memory:')
        cursor = conn.cursor()
        # Create a table with custom primary key
        cursor.execute('''
            CREATE TABLE products (
                product_id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT,
                price REAL
            )
        ''')
        conn.commit()

        values = {'title': 'Widget', 'price': 9.99}
        execute_insert_query(cursor, 'products', values, pk='product_id')
        conn.commit()

        # Verify the data was inserted
        cursor.execute('SELECT title, price FROM products WHERE product_id = 1')
        result = cursor.fetchone()
        assert result == ('Widget', 9.99)

        conn.close()

    def test_insert_preserves_value_order(self, db_connection):
        """Test that values are inserted in the correct order corresponding to keys."""
        cursor = db_connection.cursor()
        # Dictionary with specific order (though dict order is preserved in Python 3.7+)
        values = {'age': 40, 'name': 'Eve', 'email': 'eve@example.com'}

        execute_insert_query(cursor, 'users', values)
        db_connection.commit()

        cursor.execute('SELECT name, email, age FROM users WHERE id = 1')
        result = cursor.fetchone()
        assert result == ('Eve', 'eve@example.com', 40)


class TestExecuteQuery:
    """Tests for execute_query function."""

    @pytest.fixture
    def db_connection(self):
        """Create an in-memory SQLite database with test data."""
        conn = sqlite3.connect(':memory:')
        cursor = conn.cursor()
        # Create a test table
        cursor.execute('''
            CREATE TABLE users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT,
                email TEXT,
                age INTEGER
            )
        ''')
        # Insert test data
        cursor.execute("INSERT INTO users (name, email, age) VALUES ('Alice', 'alice@example.com', 30)")
        cursor.execute("INSERT INTO users (name, email, age) VALUES ('Bob', 'bob@example.com', 25)")
        cursor.execute("INSERT INTO users (name, email, age) VALUES ('Charlie', 'charlie@example.com', 35)")
        conn.commit()
        yield conn
        conn.close()

    def test_select_all(self, db_connection):
        """Test executing a SELECT query for all rows."""
        cursor = db_connection.cursor()
        sql = "SELECT * FROM users"
        params = ()

        result_cursor = execute_query(cursor, sql, params)
        results = result_cursor.fetchall()

        assert len(results) == 3
        assert results[0][1] == 'Alice'  # name column

    def test_select_with_where_clause(self, db_connection):
        """Test executing a SELECT query with a WHERE clause."""
        cursor = db_connection.cursor()
        sql = "SELECT name, age FROM users WHERE age > ?"
        params = (26,)

        result_cursor = execute_query(cursor, sql, params)
        results = result_cursor.fetchall()

        assert len(results) == 2
        names = [row[0] for row in results]
        assert 'Alice' in names
        assert 'Charlie' in names
        assert 'Bob' not in names

    def test_update_query(self, db_connection):
        """Test executing an UPDATE query."""
        cursor = db_connection.cursor()
        sql = "UPDATE users SET age = ? WHERE name = ?"
        params = (31, 'Alice')

        execute_query(cursor, sql, params)
        db_connection.commit()

        # Verify the update
        cursor.execute("SELECT age FROM users WHERE name = 'Alice'")
        result = cursor.fetchone()
        assert result[0] == 31

    def test_delete_query(self, db_connection):
        """Test executing a DELETE query."""
        cursor = db_connection.cursor()
        sql = "DELETE FROM users WHERE name = ?"
        params = ('Bob',)

        execute_query(cursor, sql, params)
        db_connection.commit()

        # Verify the deletion
        cursor.execute("SELECT COUNT(*) FROM users")
        count = cursor.fetchone()[0]
        assert count == 2

        cursor.execute("SELECT name FROM users")
        names = [row[0] for row in cursor.fetchall()]
        assert 'Bob' not in names

    def test_returns_cursor(self, db_connection):
        """Test that execute_query returns a cursor object."""
        cursor = db_connection.cursor()
        sql = "SELECT * FROM users"
        params = ()

        result = execute_query(cursor, sql, params)

        assert isinstance(result, sqlite3.Cursor)

    def test_query_with_multiple_params(self, db_connection):
        """Test executing a query with multiple parameters."""
        cursor = db_connection.cursor()
        sql = "SELECT * FROM users WHERE age >= ? AND age <= ?"
        params = (25, 30)

        result_cursor = execute_query(cursor, sql, params)
        results = result_cursor.fetchall()

        assert len(results) == 2
        names = [row[1] for row in results]
        assert 'Alice' in names
        assert 'Bob' in names
        assert 'Charlie' not in names

    def test_query_with_no_results(self, db_connection):
        """Test executing a query that returns no results."""
        cursor = db_connection.cursor()
        sql = "SELECT * FROM users WHERE age > ?"
        params = (100,)

        result_cursor = execute_query(cursor, sql, params)
        results = result_cursor.fetchall()

        assert len(results) == 0
