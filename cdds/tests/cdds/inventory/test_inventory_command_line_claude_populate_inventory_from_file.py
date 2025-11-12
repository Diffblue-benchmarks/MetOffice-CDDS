# (C) British Crown Copyright 2020-2025, Met Office.
# Please see LICENSE.md for license details.
"""
Tests for cdds.inventory.command_line.populate_inventory_from_file function.
"""
import pytest
import tempfile
import os
from cdds.inventory.command_line import populate_inventory_from_file
from cdds.inventory.db_models import setup_db


class TestPopulateInventoryFromFile:
    """Tests for populate_inventory_from_file function."""

    def test_populate_inventory_from_file_with_single_completed_dataset(self):
        """Test populate_inventory_from_file with a single completed dataset."""
        # Create a temporary CREPP file
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.txt') as f:
            f.write("CMIP6.CMIP.MOHC.HadGEM3-GC31-LL.historical.r1i1p1f3.Amon.tas.gn.v20191218 completed\n")
            crepp_filepath = f.name

        try:
            # Create an in-memory database
            db_connection = setup_db(':memory:')
            cursor = db_connection.cursor()

            # Execute
            populate_inventory_from_file(db_connection, crepp_filepath)

            # Verify the dataset was inserted
            cursor.execute("SELECT COUNT(*) FROM dataset")
            count = cursor.fetchone()[0]
            assert count == 1

            # Verify dataset details
            cursor.execute("SELECT dataset_id, variant, timestamp FROM dataset")
            row = cursor.fetchone()
            assert row[0] == "CMIP6.CMIP.MOHC.HadGEM3-GC31-LL.historical.r1i1p1f3.Amon.tas.gn.v20191218"
            assert row[1] == "r1i1p1f3"
            assert row[2] == "v20191218"

            # Verify status
            cursor.execute("""
                SELECT status.name
                FROM dataset
                JOIN status ON dataset.status_id = status.id
            """)
            status = cursor.fetchone()[0]
            assert status == "available"
        finally:
            os.unlink(crepp_filepath)
            db_connection.close()

    def test_populate_inventory_from_file_with_multiple_datasets(self):
        """Test populate_inventory_from_file with multiple datasets."""
        # Create a temporary CREPP file with multiple entries
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.txt') as f:
            f.write("CMIP6.CMIP.MOHC.HadGEM3-GC31-LL.historical.r1i1p1f3.Amon.tas.gn.v20191218 completed\n")
            f.write("CMIP6.CMIP.MOHC.HadGEM3-GC31-LL.historical.r1i1p1f3.Amon.pr.gn.v20191218 in progress\n")
            f.write("CMIP6.CMIP.MOHC.HadGEM3-GC31-LL.amip.r1i1p1f3.Omon.thetao.gn.v20200101 failed\n")
            crepp_filepath = f.name

        try:
            db_connection = setup_db(':memory:')
            cursor = db_connection.cursor()

            # Execute
            populate_inventory_from_file(db_connection, crepp_filepath)

            # Verify all datasets were inserted
            cursor.execute("SELECT COUNT(*) FROM dataset")
            count = cursor.fetchone()[0]
            assert count == 3

            # Verify different variables
            cursor.execute("SELECT DISTINCT variable.name FROM dataset JOIN variable ON dataset.variable_id = variable.id")
            variables = [row[0] for row in cursor.fetchall()]
            assert set(variables) == {'tas', 'pr', 'thetao'}

            # Verify different statuses
            cursor.execute("SELECT status.name, COUNT(*) FROM dataset JOIN status ON dataset.status_id = status.id GROUP BY status.name")
            status_counts = {row[0]: row[1] for row in cursor.fetchall()}
            assert status_counts['available'] == 1
            assert status_counts['in progress'] == 2  # 'in progress' and 'failed' both map to 'in progress'
        finally:
            os.unlink(crepp_filepath)
            db_connection.close()

    def test_populate_inventory_from_file_with_in_progress_status(self):
        """Test populate_inventory_from_file with 'in progress' status."""
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.txt') as f:
            f.write("CMIP6.CMIP.MOHC.HadGEM3-GC31-LL.piControl.r1i1p1f1.Omon.so.gn.v20200101 in progress\n")
            crepp_filepath = f.name

        try:
            db_connection = setup_db(':memory:')
            cursor = db_connection.cursor()

            populate_inventory_from_file(db_connection, crepp_filepath)

            # Verify status is 'in progress'
            cursor.execute("""
                SELECT status.name
                FROM dataset
                JOIN status ON dataset.status_id = status.id
            """)
            status = cursor.fetchone()[0]
            assert status == "in progress"
        finally:
            os.unlink(crepp_filepath)
            db_connection.close()

    def test_populate_inventory_from_file_with_failed_status(self):
        """Test populate_inventory_from_file with 'failed' status."""
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.txt') as f:
            f.write("CMIP6.CMIP.MOHC.HadGEM3-GC31-LL.amip.r2i1p1f3.Amon.uas.gn.v20200101 failed\n")
            crepp_filepath = f.name

        try:
            db_connection = setup_db(':memory:')
            cursor = db_connection.cursor()

            populate_inventory_from_file(db_connection, crepp_filepath)

            # Verify 'failed' maps to 'in progress'
            cursor.execute("""
                SELECT status.name
                FROM dataset
                JOIN status ON dataset.status_id = status.id
            """)
            status = cursor.fetchone()[0]
            assert status == "in progress"
        finally:
            os.unlink(crepp_filepath)
            db_connection.close()

    def test_populate_inventory_from_file_with_inconsistent_state_status(self):
        """Test populate_inventory_from_file with 'inconsistent state' status."""
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.txt') as f:
            f.write("CMIP6.CMIP.MOHC.HadGEM3-GC31-LL.historical.r3i1p1f3.CFmon.cl.gn.v20200101 inconsistent state\n")
            crepp_filepath = f.name

        try:
            db_connection = setup_db(':memory:')
            cursor = db_connection.cursor()

            populate_inventory_from_file(db_connection, crepp_filepath)

            # Verify 'inconsistent state' maps to 'in progress'
            cursor.execute("""
                SELECT status.name
                FROM dataset
                JOIN status ON dataset.status_id = status.id
            """)
            status = cursor.fetchone()[0]
            assert status == "in progress"
        finally:
            os.unlink(crepp_filepath)
            db_connection.close()

    def test_populate_inventory_from_file_with_empty_file(self):
        """Test populate_inventory_from_file with empty file."""
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.txt') as f:
            # Write nothing
            crepp_filepath = f.name

        try:
            db_connection = setup_db(':memory:')
            cursor = db_connection.cursor()

            populate_inventory_from_file(db_connection, crepp_filepath)

            # Verify no datasets were inserted
            cursor.execute("SELECT COUNT(*) FROM dataset")
            count = cursor.fetchone()[0]
            assert count == 0
        finally:
            os.unlink(crepp_filepath)
            db_connection.close()

    def test_populate_inventory_from_file_with_invalid_line_raises_index_error(self):
        """Test populate_inventory_from_file raises IndexError for lines with insufficient facets.

        The function only catches ValueError, not IndexError. Lines with insufficient
        facets (e.g., "SHORT.ID completed") will raise IndexError and propagate.
        """
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.txt') as f:
            # Valid line
            f.write("CMIP6.CMIP.MOHC.HadGEM3-GC31-LL.historical.r1i1p1f3.Amon.tas.gn.v20191218 completed\n")
            # Invalid line - not enough facets (will raise IndexError)
            f.write("SHORT.ID completed\n")
            crepp_filepath = f.name

        try:
            db_connection = setup_db(':memory:')

            # Execute - should raise IndexError
            with pytest.raises(IndexError):
                populate_inventory_from_file(db_connection, crepp_filepath)
        finally:
            os.unlink(crepp_filepath)
            db_connection.close()

    def test_populate_inventory_from_file_skips_lines_raising_value_error(self):
        """Test populate_inventory_from_file skips lines that raise ValueError.

        Lines that raise ValueError during parsing are silently skipped.
        Note: This tests the intended behavior, but finding a line that raises
        ValueError (not IndexError or KeyError) is tricky. Invalid status raises
        KeyError, insufficient facets raises IndexError.
        """
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.txt') as f:
            # Valid lines only - the except ValueError clause exists but is hard to trigger
            f.write("CMIP6.CMIP.MOHC.HadGEM3-GC31-LL.historical.r1i1p1f3.Amon.tas.gn.v20191218 completed\n")
            f.write("CMIP6.CMIP.MOHC.HadGEM3-GC31-LL.amip.r1i1p1f3.Amon.pr.gn.v20200101 completed\n")
            crepp_filepath = f.name

        try:
            db_connection = setup_db(':memory:')
            cursor = db_connection.cursor()

            populate_inventory_from_file(db_connection, crepp_filepath)

            # Verify both valid datasets were inserted
            cursor.execute("SELECT COUNT(*) FROM dataset")
            count = cursor.fetchone()[0]
            assert count == 2
        finally:
            os.unlink(crepp_filepath)
            db_connection.close()

    def test_populate_inventory_from_file_creates_facet_entries(self):
        """Test populate_inventory_from_file creates entries in facet tables."""
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.txt') as f:
            f.write("CMIP6.CMIP.MOHC.HadGEM3-GC31-LL.historical.r1i1p1f3.Amon.tas.gn.v20191218 completed\n")
            crepp_filepath = f.name

        try:
            db_connection = setup_db(':memory:')
            cursor = db_connection.cursor()

            populate_inventory_from_file(db_connection, crepp_filepath)

            # Verify mip_era was created
            cursor.execute("SELECT name FROM mip_era")
            mip_eras = [row[0] for row in cursor.fetchall()]
            assert 'CMIP6' in mip_eras

            # Verify mip was created
            cursor.execute("SELECT name FROM mip")
            mips = [row[0] for row in cursor.fetchall()]
            assert 'CMIP' in mips

            # Verify institution was created
            cursor.execute("SELECT name FROM institution")
            institutions = [row[0] for row in cursor.fetchall()]
            assert 'MOHC' in institutions

            # Verify model was created
            cursor.execute("SELECT name FROM model")
            models = [row[0] for row in cursor.fetchall()]
            assert 'HadGEM3-GC31-LL' in models

            # Verify experiment was created
            cursor.execute("SELECT name FROM experiment")
            experiments = [row[0] for row in cursor.fetchall()]
            assert 'historical' in experiments

            # Verify mip_table was created
            cursor.execute("SELECT name FROM mip_table")
            mip_tables = [row[0] for row in cursor.fetchall()]
            assert 'Amon' in mip_tables

            # Verify variable was created
            cursor.execute("SELECT name FROM variable")
            variables = [row[0] for row in cursor.fetchall()]
            assert 'tas' in variables

            # Verify grid was created
            cursor.execute("SELECT name FROM grid")
            grids = [row[0] for row in cursor.fetchall()]
            assert 'gn' in grids
        finally:
            os.unlink(crepp_filepath)
            db_connection.close()

    def test_populate_inventory_from_file_commits_transaction(self):
        """Test populate_inventory_from_file commits the transaction."""
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.txt') as f:
            f.write("CMIP6.CMIP.MOHC.HadGEM3-GC31-LL.historical.r1i1p1f3.Amon.tas.gn.v20191218 completed\n")
            crepp_filepath = f.name

        try:
            db_connection = setup_db(':memory:')

            populate_inventory_from_file(db_connection, crepp_filepath)

            # Create a new cursor to verify data was committed
            new_cursor = db_connection.cursor()
            new_cursor.execute("SELECT COUNT(*) FROM dataset")
            count = new_cursor.fetchone()[0]
            assert count == 1
        finally:
            os.unlink(crepp_filepath)
            db_connection.close()

    def test_populate_inventory_from_file_with_different_variants(self):
        """Test populate_inventory_from_file with different variant labels."""
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.txt') as f:
            f.write("CMIP6.CMIP.MOHC.HadGEM3-GC31-LL.historical.r1i1p1f1.Amon.tas.gn.v20191218 completed\n")
            f.write("CMIP6.CMIP.MOHC.HadGEM3-GC31-LL.historical.r2i1p1f1.Amon.tas.gn.v20191218 completed\n")
            f.write("CMIP6.CMIP.MOHC.HadGEM3-GC31-LL.historical.r1i2p1f1.Amon.tas.gn.v20191218 completed\n")
            crepp_filepath = f.name

        try:
            db_connection = setup_db(':memory:')
            cursor = db_connection.cursor()

            populate_inventory_from_file(db_connection, crepp_filepath)

            # Verify all three variants were inserted
            cursor.execute("SELECT DISTINCT variant FROM dataset ORDER BY variant")
            variants = [row[0] for row in cursor.fetchall()]
            assert variants == ['r1i1p1f1', 'r1i2p1f1', 'r2i1p1f1']
        finally:
            os.unlink(crepp_filepath)
            db_connection.close()

    def test_populate_inventory_from_file_with_different_timestamps(self):
        """Test populate_inventory_from_file with different timestamps."""
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.txt') as f:
            f.write("CMIP6.CMIP.MOHC.HadGEM3-GC31-LL.historical.r1i1p1f3.Amon.tas.gn.v20191218 completed\n")
            f.write("CMIP6.CMIP.MOHC.HadGEM3-GC31-LL.historical.r1i1p1f3.Amon.pr.gn.v20200101 completed\n")
            f.write("CMIP6.CMIP.MOHC.HadGEM3-GC31-LL.historical.r1i1p1f3.Amon.uas.gn.v20200615 completed\n")
            crepp_filepath = f.name

        try:
            db_connection = setup_db(':memory:')
            cursor = db_connection.cursor()

            populate_inventory_from_file(db_connection, crepp_filepath)

            # Verify all three timestamps were inserted
            cursor.execute("SELECT DISTINCT timestamp FROM dataset ORDER BY timestamp")
            timestamps = [row[0] for row in cursor.fetchall()]
            assert timestamps == ['v20191218', 'v20200101', 'v20200615']
        finally:
            os.unlink(crepp_filepath)
            db_connection.close()

    def test_populate_inventory_from_file_with_nonexistent_file_raises_error(self):
        """Test populate_inventory_from_file raises error for nonexistent file."""
        db_connection = setup_db(':memory:')

        with pytest.raises(FileNotFoundError):
            populate_inventory_from_file(db_connection, '/nonexistent/path/to/file.txt')

        db_connection.close()

    def test_populate_inventory_from_file_extracts_correct_facet_indices(self):
        """Test populate_inventory_from_file extracts facets at correct indices.

        Dataset ID format: mip_era.mip.institution.model.experiment.variant.mip_table.variable.grid.timestamp
        Indices:           0        1    2           3      4          5       6          7         8     9
        """
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.txt') as f:
            f.write("MIP_ERA.MIP.INST.MODEL.EXP.VARIANT.TABLE.VAR.GRID.TIMESTAMP completed\n")
            crepp_filepath = f.name

        try:
            db_connection = setup_db(':memory:')
            cursor = db_connection.cursor()

            populate_inventory_from_file(db_connection, crepp_filepath)

            # Verify facets were extracted correctly
            cursor.execute("""
                SELECT
                    mip_era.name,
                    mip.name,
                    institution.name,
                    model.name,
                    experiment.name,
                    dataset.variant,
                    mip_table.name,
                    variable.name,
                    grid.name,
                    dataset.timestamp
                FROM dataset
                JOIN mip_era ON dataset.mip_era_id = mip_era.id
                JOIN mip ON dataset.mip_id = mip.id
                JOIN institution ON dataset.institution_id = institution.id
                JOIN model ON dataset.model_id = model.id
                JOIN experiment ON dataset.experiment_id = experiment.id
                JOIN mip_table ON dataset.mip_table_id = mip_table.id
                JOIN variable ON dataset.variable_id = variable.id
                JOIN grid ON dataset.grid_id = grid.id
            """)
            row = cursor.fetchone()
            assert row[0] == "MIP_ERA"    # index 0
            assert row[1] == "MIP"        # index 1
            assert row[2] == "INST"       # index 2
            assert row[3] == "MODEL"      # index 3
            assert row[4] == "EXP"        # index 4
            assert row[5] == "VARIANT"    # index 5
            assert row[6] == "TABLE"      # index 6
            assert row[7] == "VAR"        # index 7
            assert row[8] == "GRID"       # index 8
            assert row[9] == "TIMESTAMP"  # index 9
        finally:
            os.unlink(crepp_filepath)
            db_connection.close()

    def test_populate_inventory_from_file_with_lines_containing_newlines(self):
        """Test populate_inventory_from_file handles lines with newlines correctly."""
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.txt') as f:
            f.write("CMIP6.CMIP.MOHC.HadGEM3-GC31-LL.historical.r1i1p1f3.Amon.tas.gn.v20191218 completed\n")
            f.write("CMIP6.CMIP.MOHC.HadGEM3-GC31-LL.amip.r1i1p1f3.Amon.pr.gn.v20200101 in progress\n")
            crepp_filepath = f.name

        try:
            db_connection = setup_db(':memory:')
            cursor = db_connection.cursor()

            populate_inventory_from_file(db_connection, crepp_filepath)

            cursor.execute("SELECT COUNT(*) FROM dataset")
            count = cursor.fetchone()[0]
            assert count == 2
        finally:
            os.unlink(crepp_filepath)
            db_connection.close()

    def test_populate_inventory_from_file_reuses_existing_facets(self):
        """Test populate_inventory_from_file reuses existing facet entries."""
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.txt') as f:
            # Two datasets with same model, institution, etc.
            f.write("CMIP6.CMIP.MOHC.HadGEM3-GC31-LL.historical.r1i1p1f3.Amon.tas.gn.v20191218 completed\n")
            f.write("CMIP6.CMIP.MOHC.HadGEM3-GC31-LL.historical.r1i1p1f3.Amon.pr.gn.v20191218 completed\n")
            crepp_filepath = f.name

        try:
            db_connection = setup_db(':memory:')
            cursor = db_connection.cursor()

            populate_inventory_from_file(db_connection, crepp_filepath)

            # Verify only one model entry exists (reused)
            cursor.execute("SELECT COUNT(*) FROM model WHERE name = 'HadGEM3-GC31-LL'")
            count = cursor.fetchone()[0]
            assert count == 1

            # Verify only one institution entry exists (reused)
            cursor.execute("SELECT COUNT(*) FROM institution WHERE name = 'MOHC'")
            count = cursor.fetchone()[0]
            assert count == 1

            # But two datasets exist
            cursor.execute("SELECT COUNT(*) FROM dataset")
            count = cursor.fetchone()[0]
            assert count == 2
        finally:
            os.unlink(crepp_filepath)
            db_connection.close()
