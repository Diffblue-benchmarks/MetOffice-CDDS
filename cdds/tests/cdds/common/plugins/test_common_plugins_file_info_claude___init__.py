"""
Tests for cdds.common.plugins.file_info.__init__ method.

This module tests the __init__ method (constructors) for:
- GlobalModelFileInfo class
- RegionalModelFileInfo class

These are simple constructors that just call super().__init__() with no
additional initialization logic.
"""

import pytest
from cdds.common.plugins.file_info import GlobalModelFileInfo, RegionalModelFileInfo, ModelFileInfo


class TestGlobalModelFileInfoInit:
    """Test suite for GlobalModelFileInfo.__init__ method."""

    def test_init_creates_instance(self):
        """Test that __init__ creates a GlobalModelFileInfo instance."""
        # Act
        file_info = GlobalModelFileInfo()

        # Assert
        assert file_info is not None
        assert isinstance(file_info, GlobalModelFileInfo)

    def test_init_creates_instance_of_base_class(self):
        """Test that instance is also an instance of ModelFileInfo base class."""
        # Act
        file_info = GlobalModelFileInfo()

        # Assert
        assert isinstance(file_info, ModelFileInfo)

    def test_init_multiple_instances_are_independent(self):
        """Test that multiple instances are independent objects."""
        # Act
        file_info1 = GlobalModelFileInfo()
        file_info2 = GlobalModelFileInfo()

        # Assert
        assert file_info1 is not file_info2
        assert file_info1 != file_info2

    def test_init_instance_has_expected_methods(self):
        """Test that instance has all expected public methods."""
        # Act
        file_info = GlobalModelFileInfo()

        # Assert
        assert hasattr(file_info, 'mass_location_suffix')
        assert hasattr(file_info, 'mass_root_location_suffix')
        assert hasattr(file_info, 'output_file_template')
        assert hasattr(file_info, 'is_cmor_file')
        assert hasattr(file_info, 'is_relevant_for_archiving')
        assert hasattr(file_info, 'get_date_range')

    def test_init_instance_has_expected_properties(self):
        """Test that instance has expected properties."""
        # Act
        file_info = GlobalModelFileInfo()

        # Assert
        # _nc_files_to_archive_regex is a property
        assert hasattr(file_info, '_nc_files_to_archive_regex')
        assert callable(file_info.is_cmor_file)

    def test_init_no_arguments_required(self):
        """Test that __init__ requires no arguments."""
        # Act - should not raise any exception
        file_info = GlobalModelFileInfo()

        # Assert
        assert file_info is not None


class TestRegionalModelFileInfoInit:
    """Test suite for RegionalModelFileInfo.__init__ method."""

    def test_init_creates_instance(self):
        """Test that __init__ creates a RegionalModelFileInfo instance."""
        # Act
        file_info = RegionalModelFileInfo()

        # Assert
        assert file_info is not None
        assert isinstance(file_info, RegionalModelFileInfo)

    def test_init_creates_instance_of_base_class(self):
        """Test that instance is also an instance of ModelFileInfo base class."""
        # Act
        file_info = RegionalModelFileInfo()

        # Assert
        assert isinstance(file_info, ModelFileInfo)

    def test_init_multiple_instances_are_independent(self):
        """Test that multiple instances are independent objects."""
        # Act
        file_info1 = RegionalModelFileInfo()
        file_info2 = RegionalModelFileInfo()

        # Assert
        assert file_info1 is not file_info2
        assert file_info1 != file_info2

    def test_init_instance_has_expected_methods(self):
        """Test that instance has all expected public methods."""
        # Act
        file_info = RegionalModelFileInfo()

        # Assert
        assert hasattr(file_info, 'mass_location_suffix')
        assert hasattr(file_info, 'mass_root_location_suffix')
        assert hasattr(file_info, 'output_file_template')
        assert hasattr(file_info, 'is_cmor_file')
        assert hasattr(file_info, 'is_relevant_for_archiving')
        assert hasattr(file_info, 'get_date_range')

    def test_init_instance_has_expected_properties(self):
        """Test that instance has expected properties."""
        # Act
        file_info = RegionalModelFileInfo()

        # Assert
        # _nc_files_to_archive_regex is a property
        assert hasattr(file_info, '_nc_files_to_archive_regex')
        assert callable(file_info.is_cmor_file)

    def test_init_no_arguments_required(self):
        """Test that __init__ requires no arguments."""
        # Act - should not raise any exception
        file_info = RegionalModelFileInfo()

        # Assert
        assert file_info is not None

    def test_init_output_file_template_is_set(self):
        """Test that output_file_template is accessible after initialization."""
        # Act
        file_info = RegionalModelFileInfo()

        # Assert
        # RegionalModelFileInfo should return a non-empty template
        assert file_info.output_file_template != ''


class TestModelFileInfoInit:
    """Test suite for ModelFileInfo base class."""

    def test_cannot_instantiate_abstract_base_class(self):
        """Test that ModelFileInfo cannot be instantiated directly."""
        # Act & Assert
        with pytest.raises(TypeError):
            ModelFileInfo()

    def test_subclasses_implement_abstract_methods(self):
        """Test that concrete subclasses implement all abstract methods."""
        # Act
        global_info = GlobalModelFileInfo()
        regional_info = RegionalModelFileInfo()

        # Assert - if abstract methods weren't implemented, instantiation would fail
        assert global_info is not None
        assert regional_info is not None
