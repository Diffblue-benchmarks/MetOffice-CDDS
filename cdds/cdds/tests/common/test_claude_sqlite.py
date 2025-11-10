# (C) British Crown Copyright 2020-2025, Met Office.
# Please see LICENSE.md for license details.
"""
Comprehensive tests for cdds.common.sqlite module.
"""
import sqlite3
import pytest

from cdds.common.sqlite import (
    generate_insert_sql,
    execute_insert_query,
    execute_query
)


class TestGenerateInsertSql:
    """Tests for generate_insert_sql function."""

    def test_generate_insert_sql_single_column(self):
        """Test generating insert SQL for a single column."""
        result = generate_insert_sql('users', ['name'])

        assert result == 'INSERT INTO users (id, name) VALUES (NULL, ?)'

    def test_generate_insert_sql_multiple_columns(self):
        """Test generating insert SQL for multiple columns."""
        result = generate_insert_sql('users', ['name', 'email', 'age'])

        assert result == 'INSERT INTO users (id, name, email, age) VALUES (NULL, ?, ?, ?)'

    def test_generate_insert_sql_custom_primary_key(self):
        """Test generating insert SQL with custom primary key."""
        result = generate_insert_sql('users', ['name', 'email'], pk='user_id')

        assert result == 'INSERT INTO users (user_id, name, email) VALUES (NULL, ?, ?)'

    def test_generate_insert_sql_empty_columns(self):
        """Test generating insert SQL with no columns."""
        result = generate_insert_sql('users', [])

        assert result == 'INSERT INTO users (id, ) VALUES (NULL, )'

    def test_generate_insert_sql_column_ordering(self):
        """Test that column order is preserved."""
        columns = ['col_a', 'col_b', 'col_c']
        result = generate_insert_sql('table', columns)

        expected = 'INSERT INTO table (id, col_a, col_b, col_c) VALUES (NULL, ?, ?, ?)'
        assert result == expected

    def test_generate_insert_sql_special_table_name(self):
        """Test with special characters in table name."""
        result = generate_insert_sql('user_data_2024', ['field'])

        assert result == 'INSERT INTO user_data_2024 (id, field) VALUES (NULL, ?)'


class TestExecuteInsertQuery:
    """Tests for execute_insert_query function."""

    @pytest.fixture
    def in_memory_db(self):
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

        yield conn, cursor

        conn.close()

    def test_execute_insert_query_single_row(self, in_memory_db):
        """Test inserting a single row."""
        conn, cursor = in_memory_db

        values = {'name': 'John Doe', 'email': 'john@example.com', 'age': 30}
        execute_insert_query(cursor, 'users', values)
        conn.commit()

        cursor.execute('SELECT * FROM users')
        rows = cursor.fetchall()

        assert len(rows) == 1
        assert rows[0][1] == 'John Doe'
        assert rows[0][2] == 'john@example.com'
        assert rows[0][3] == 30

    def test_execute_insert_query_multiple_rows(self, in_memory_db):
        """Test inserting multiple rows."""
        conn, cursor = in_memory_db

        users = [
            {'name': 'Alice', 'email': 'alice@example.com', 'age': 25},
            {'name': 'Bob', 'email': 'bob@example.com', 'age': 35},
        ]

        for user in users:
            execute_insert_query(cursor, 'users', user)
        conn.commit()

        cursor.execute('SELECT COUNT(*) FROM users')
        count = cursor.fetchone()[0]

        assert count == 2

    def test_execute_insert_query_autoincrement_id(self, in_memory_db):
        """Test that ID is auto-incremented."""
        conn, cursor = in_memory_db

        execute_insert_query(cursor, 'users', {'name': 'User1', 'email': 'u1@test.com', 'age': 20})
        execute_insert_query(cursor, 'users', {'name': 'User2', 'email': 'u2@test.com', 'age': 21})
        conn.commit()

        cursor.execute('SELECT id FROM users ORDER BY id')
        ids = [row[0] for row in cursor.fetchall()]

        assert ids == [1, 2]

    def test_execute_insert_query_partial_columns(self, in_memory_db):
        """Test inserting with only some columns."""
        conn, cursor = in_memory_db

        values = {'name': 'Partial User', 'age': 40}
        execute_insert_query(cursor, 'users', values)
        conn.commit()

        cursor.execute('SELECT name, email, age FROM users')
        row = cursor.fetchone()

        assert row[0] == 'Partial User'
        assert row[1] is None  # email not provided
        assert row[2] == 40

    def test_execute_insert_query_custom_pk(self):
        """Test with custom primary key."""
        conn = sqlite3.connect(':memory:')
        cursor = conn.cursor()

        cursor.execute('''
            CREATE TABLE products (
                product_id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT,
                price REAL
            )
        ''')
        conn.commit()

        values = {'name': 'Widget', 'price': 19.99}
        execute_insert_query(cursor, 'products', values, pk='product_id')
        conn.commit()

        cursor.execute('SELECT * FROM products')
        row = cursor.fetchone()

        assert row[1] == 'Widget'
        assert row[2] == 19.99

        conn.close()

    def test_execute_insert_query_none_values(self, in_memory_db):
        """Test inserting None values."""
        conn, cursor = in_memory_db

        values = {'name': 'No Email', 'email': None, 'age': 25}
        execute_insert_query(cursor, 'users', values)
        conn.commit()

        cursor.execute('SELECT email FROM users')
        email = cursor.fetchone()[0]

        assert email is None


class TestExecuteQuery:
    """Tests for execute_query function."""

    @pytest.fixture
    def populated_db(self):
        """Create and populate an in-memory database."""
        conn = sqlite3.connect(':memory:')
        cursor = conn.cursor()

        cursor.execute('''
            CREATE TABLE users (
                id INTEGER PRIMARY KEY,
                name TEXT,
                age INTEGER
            )
        ''')

        users = [
            (1, 'Alice', 25),
            (2, 'Bob', 30),
            (3, 'Charlie', 35),
        ]
        cursor.executemany('INSERT INTO users VALUES (?, ?, ?)', users)
        conn.commit()

        yield conn, cursor

        conn.close()

    def test_execute_query_select_all(self, populated_db):
        """Test executing a SELECT query."""
        conn, cursor = populated_db

        result = execute_query(cursor, 'SELECT * FROM users', ())

        rows = result.fetchall()
        assert len(rows) == 3

    def test_execute_query_with_where_clause(self, populated_db):
        """Test executing query with WHERE clause."""
        conn, cursor = populated_db

        result = execute_query(cursor, 'SELECT * FROM users WHERE age > ?', (25,))

        rows = result.fetchall()
        assert len(rows) == 2
        assert all(row[2] > 25 for row in rows)

    def test_execute_query_with_named_parameters(self, populated_db):
        """Test executing query with named parameters."""
        conn, cursor = populated_db

        result = execute_query(cursor, 'SELECT * FROM users WHERE name = :name', {'name': 'Alice'})

        row = result.fetchone()
        assert row is not None
        assert row[1] == 'Alice'

    def test_execute_query_no_results(self, populated_db):
        """Test executing query that returns no results."""
        conn, cursor = populated_db

        result = execute_query(cursor, 'SELECT * FROM users WHERE age > ?', (100,))

        rows = result.fetchall()
        assert len(rows) == 0

    def test_execute_query_count(self, populated_db):
        """Test executing COUNT query."""
        conn, cursor = populated_db

        result = execute_query(cursor, 'SELECT COUNT(*) FROM users', ())

        count = result.fetchone()[0]
        assert count == 3

    def test_execute_query_update(self, populated_db):
        """Test executing UPDATE query."""
        conn, cursor = populated_db

        execute_query(cursor, 'UPDATE users SET age = ? WHERE name = ?', (26, 'Alice'))
        conn.commit()

        cursor.execute('SELECT age FROM users WHERE name = ?', ('Alice',))
        age = cursor.fetchone()[0]
        assert age == 26

    def test_execute_query_delete(self, populated_db):
        """Test executing DELETE query."""
        conn, cursor = populated_db

        execute_query(cursor, 'DELETE FROM users WHERE name = ?', ('Bob',))
        conn.commit()

        cursor.execute('SELECT COUNT(*) FROM users')
        count = cursor.fetchone()[0]
        assert count == 2

    def test_execute_query_returns_cursor(self, populated_db):
        """Test that execute_query returns a cursor."""
        conn, cursor = populated_db

        result = execute_query(cursor, 'SELECT * FROM users', ())

        assert isinstance(result, sqlite3.Cursor)

    def test_execute_query_multiple_parameters(self, populated_db):
        """Test query with multiple parameters."""
        conn, cursor = populated_db

        result = execute_query(
            cursor,
            'SELECT * FROM users WHERE age >= ? AND age <= ?',
            (25, 30)
        )

        rows = result.fetchall()
        assert len(rows) == 2
