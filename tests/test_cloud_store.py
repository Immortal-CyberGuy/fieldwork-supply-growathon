"""Driver-boundary checks using a fake connection. live_deployment.py exercises real PostgreSQL via HTTPS."""

from concurrent.futures import ThreadPoolExecutor
import os
from types import SimpleNamespace
import unittest
from unittest.mock import MagicMock, patch

import psycopg

from app import create_app
from cloud_store import PostgresStore, Record, Transaction, records
from storage import Problem


class CloudStoreContractTests(unittest.TestCase):
    def test_psycopg_rows_support_named_and_positional_reads(self):
        cursor = SimpleNamespace(description=[SimpleNamespace(name="sku"), SimpleNamespace(name="stock")])
        row = records(cursor)(["L-102", 4])
        self.assertEqual((row["stock"],row[0]), (4,"L-102"))
        self.assertEqual(records(SimpleNamespace(description=None))([]), {})

    def test_sql_bindings_and_bulk_catalog_rows_are_forwarded_as_parameters(self):
        connection = MagicMock()
        db = Transaction(connection)
        db.execute("SELECT * FROM products WHERE sku=?", ("L-102",))
        connection.execute.assert_called_once_with("SELECT * FROM products WHERE sku=%s", ("L-102",))
        rows = [("L-101", "{}"), ("L-102","{}")]
        db.executemany("INSERT INTO products VALUES (?,?)", rows)
        connection.cursor.return_value.__enter__.return_value.executemany.assert_called_once_with(
            "INSERT INTO products VALUES (%s,%s)", rows)

    def test_vercel_requires_cloud_configuration_and_never_opens_fixture_store(self):
        with patch.dict(os.environ, VERCEL="1", DATABASE_URL=""), patch("app.Store") as fixture:
            with self.assertRaisesRegex(RuntimeError, "PostgreSQL"):
                create_app()
            fixture.assert_not_called()

    def test_first_cloud_error_is_retryable_without_exposing_connection_details(self):
        with patch.dict(os.environ, VERCEL="1", DATABASE_URL="postgresql://example.invalid/fixture"), \
             patch("cloud_store.psycopg.connect", side_effect=psycopg.OperationalError("private connection detail")):
            client = create_app().test_client()
            response = client.get("/api/state")
        self.assertEqual(response.status_code, 503)
        self.assertIn("retry", response.get_json()["error"].lower())
        self.assertNotIn("private connection detail", response.get_data(as_text=True))

    def test_initialization_runs_once_per_worker_for_existing_catalog(self):
        store = PostgresStore("fixture", lambda: "buyer")
        connection = MagicMock()
        db = connection.__enter__.return_value
        def execute(sql, params=()):
            response = MagicMock()
            value = "catalog_meta" if "to_regclass" in sql else 1
            response.fetchone.return_value = Record(value=value)
            return response
        db.execute.side_effect = execute
        with patch.object(store, "connect", return_value=connection) as connect:
            with ThreadPoolExecutor(max_workers=4) as pool:
                list(pool.map(lambda _: store._initialize(), range(8)))
            connect.assert_called_once()
        self.assertTrue(store.initialized)

    def test_per_buyer_writes_acquire_lock_in_transaction_and_propagate_conflicts(self):
        store = PostgresStore("fixture", lambda: "sample-session")
        store.initialized = True
        connection = MagicMock()
        db = connection.__enter__.return_value
        def operation(_):
            raise Problem("stale preview", 409)
        with patch.object(store, "connect", return_value=connection):
            with self.assertRaises(Problem) as error:
                store.run(operation)
        self.assertEqual(error.exception.status, 409)
        statements = [call.args for call in db.execute.call_args_list]
        self.assertIn("pg_advisory_xact_lock_shared", statements[0][0])
        self.assertIn("pg_advisory_xact_lock", statements[1][0])
        self.assertEqual(statements[1][1], ("sample-session",))
        self.assertIs(connection.__exit__.call_args.args[0], Problem)
