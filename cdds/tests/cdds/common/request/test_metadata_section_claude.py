"""
Tests for cdds.common.request.metadata_section module.

This module tests the MetadataSection class including:
- metadata_defaults function
- __post_init__ method
- name class method
- items property
- from_config static method
- from_rose_suite_info static method
- add_to_config method
"""

import pytest
from configparser import ConfigParser
from unittest.mock import MagicMock, patch
from metomi.isodatetime.data import TimePoint

from cdds.common.request.metadata_section import MetadataSection, metadata_defaults
from cdds.common.request.rose_suite.suite_info import RoseSuiteInfo, RoseSuiteArguments
from cdds.common.plugins.plugins import PluginStore


def get_valid_metadata_no_parent(**kwargs):
    """Helper to create valid metadata section with no parent."""
    base_date = TimePoint(year=1850, month_of_year=1, day_of_month=1)
    defaults = {
        'model_id': 'test_model',
        'branch_method': 'no parent',
        'experiment_id': 'test_exp',
        'variant_label': 'r1i1p1f1',
        'calendar': 'gregorian',
        'mip': 'CMIP',
        'mip_era': 'CMIP6',
        'base_date': base_date
    }
    defaults.update(kwargs)
    return defaults


def get_valid_metadata_standard(**kwargs):
    """Helper to create valid metadata section with standard branch method."""
    base_date = TimePoint(year=1850, month_of_year=1, day_of_month=1)
    branch_date = TimePoint(year=2020, month_of_year=1, day_of_month=1)
    defaults = {
        'model_id': 'test_model',
        'branch_method': 'standard',
        'experiment_id': 'historical',
        'variant_label': 'r1i1p1f1',
        'calendar': 'gregorian',
        'mip': 'CMIP',
        'mip_era': 'CMIP6',
        'base_date': base_date,
        'parent_base_date': base_date,
        'parent_experiment_id': 'piControl',
        'parent_mip': 'CMIP',
        'parent_mip_era': 'CMIP6',
        'parent_model_id': 'test_model',
        'parent_time_units': 'days since 1850-01-01',
        'parent_variant_label': 'r1i1p1f1',
        'branch_date_in_child': branch_date,
        'branch_date_in_parent': branch_date
    }
    defaults.update(kwargs)
    return defaults


def add_valid_config_no_parent(config, **overrides):
    """Helper to add valid metadata config section with no parent."""
    config.add_section('metadata')
    config.set('metadata', 'model_id', overrides.get('model_id', 'test_model'))
    config.set('metadata', 'branch_method', 'no parent')
    config.set('metadata', 'experiment_id', overrides.get('experiment_id', 'test_exp'))
    config.set('metadata', 'variant_label', overrides.get('variant_label', 'r1i1p1f1'))
    config.set('metadata', 'calendar', overrides.get('calendar', 'gregorian'))
    config.set('metadata', 'mip', overrides.get('mip', 'CMIP'))
    config.set('metadata', 'mip_era', overrides.get('mip_era', 'CMIP6'))
    for key, value in overrides.items():
        if key not in ['model_id', 'experiment_id', 'variant_label', 'calendar', 'mip', 'mip_era']:
            config.set('metadata', key, str(value))
    return config


def add_valid_config_standard(config, **overrides):
    """Helper to add valid metadata config section with standard branch method."""
    config.add_section('metadata')
    config.set('metadata', 'model_id', overrides.get('model_id', 'test_model'))
    config.set('metadata', 'branch_method', 'standard')
    config.set('metadata', 'experiment_id', overrides.get('experiment_id', 'historical'))
    config.set('metadata', 'variant_label', overrides.get('variant_label', 'r1i1p1f1'))
    config.set('metadata', 'calendar', overrides.get('calendar', 'gregorian'))
    config.set('metadata', 'mip', overrides.get('mip', 'CMIP'))
    config.set('metadata', 'mip_era', overrides.get('mip_era', 'CMIP6'))
    config.set('metadata', 'parent_experiment_id', overrides.get('parent_experiment_id', 'piControl'))
    config.set('metadata', 'parent_mip', overrides.get('parent_mip', 'CMIP'))
    config.set('metadata', 'parent_mip_era', overrides.get('parent_mip_era', 'CMIP6'))
    config.set('metadata', 'parent_model_id', overrides.get('parent_model_id', 'test_model'))
    config.set('metadata', 'parent_time_units', overrides.get('parent_time_units', 'days since 1850-01-01'))
    config.set('metadata', 'parent_variant_label', overrides.get('parent_variant_label', 'r1i1p1f1'))
    config.set('metadata', 'branch_date_in_child', overrides.get('branch_date_in_child', '2020-01-01T00:00:00Z'))
    config.set('metadata', 'branch_date_in_parent', overrides.get('branch_date_in_parent', '2020-01-01T00:00:00Z'))
    for key, value in overrides.items():
        if key not in ['model_id', 'experiment_id', 'variant_label', 'calendar', 'mip', 'mip_era',
                       'parent_experiment_id', 'parent_mip', 'parent_mip_era', 'parent_model_id',
                       'parent_time_units', 'parent_variant_label', 'branch_date_in_child', 'branch_date_in_parent']:
            config.set('metadata', key, str(value))
    return config


class TestMetadataDefaults:
    """Test suite for metadata_defaults function."""

    def setup_method(self):
        """Setup mock plugin before each test."""
        PluginStore.clean_instance()
        mock_plugin = MagicMock()
        mock_plugin.license.return_value = 'Test License'
        PluginStore.instance().register_plugin(mock_plugin)

    def teardown_method(self):
        """Clean up plugin store after each test."""
        PluginStore.clean_instance()

    def test_metadata_defaults_with_no_parent_branch_method(self):
        """Test metadata_defaults returns correct fields for 'no parent' branch method."""
        result = metadata_defaults('test_model', 'no parent')

        assert 'base_date' in result
        assert 'license' in result
        assert result['base_date'] == TimePoint(year=1850, month_of_year=1, day_of_month=1)
        assert result['license'] == 'Test License'
        assert 'parent_base_date' not in result
        assert 'parent_model_id' not in result
        assert 'parent_time_units' not in result

    def test_metadata_defaults_with_standard_branch_method(self):
        """Test metadata_defaults returns correct fields for 'standard' branch method."""
        result = metadata_defaults('test_model', 'standard')

        assert 'base_date' in result
        assert 'license' in result
        assert 'parent_base_date' in result
        assert 'parent_model_id' in result
        assert 'parent_time_units' in result
        assert result['base_date'] == TimePoint(year=1850, month_of_year=1, day_of_month=1)
        assert result['license'] == 'Test License'
        assert result['parent_base_date'] == TimePoint(year=1850, month_of_year=1, day_of_month=1)
        assert result['parent_model_id'] == 'test_model'
        assert result['parent_time_units'] == 'days since 1850-01-01'

    def test_metadata_defaults_with_arbitrary_branch_method(self):
        """Test metadata_defaults returns standard format for non-'no parent' branch method."""
        result = metadata_defaults('another_model', 'custom')

        # Any branch method other than 'no parent' returns full defaults
        assert 'parent_base_date' in result
        assert 'parent_model_id' in result
        assert result['parent_model_id'] == 'another_model'

    def test_metadata_defaults_uses_plugin_license(self):
        """Test metadata_defaults retrieves license from plugin."""
        # Register a new plugin with different license
        mock_plugin = MagicMock()
        mock_plugin.license.return_value = 'Different License'
        PluginStore.instance().register_plugin(mock_plugin)

        result = metadata_defaults('model', 'no parent')

        assert result['license'] == 'Different License'

    def test_metadata_defaults_base_date_format(self):
        """Test metadata_defaults creates proper TimePoint for base_date."""
        result = metadata_defaults('model', 'no parent')

        assert isinstance(result['base_date'], TimePoint)
        assert result['base_date'].year == 1850
        assert result['base_date'].month_of_year == 1
        assert result['base_date'].day_of_month == 1

    def test_metadata_defaults_parent_base_date_format(self):
        """Test metadata_defaults creates proper TimePoint for parent_base_date."""
        result = metadata_defaults('model', 'standard')

        assert isinstance(result['parent_base_date'], TimePoint)
        assert result['parent_base_date'].year == 1850
        assert result['parent_base_date'].month_of_year == 1
        assert result['parent_base_date'].day_of_month == 1

    def test_metadata_defaults_parent_time_units_format(self):
        """Test metadata_defaults returns correct parent_time_units format."""
        result = metadata_defaults('model', 'standard')

        assert result['parent_time_units'] == 'days since 1850-01-01'

    def test_metadata_defaults_preserves_model_id(self):
        """Test metadata_defaults preserves model_id in parent_model_id."""
        result = metadata_defaults('unique_model_id', 'standard')

        assert result['parent_model_id'] == 'unique_model_id'


class TestMetadataSectionPostInit:
    """Test suite for MetadataSection.__post_init__ method."""

    def setup_method(self):
        """Setup mock plugin before each test."""
        PluginStore.clean_instance()
        mock_plugin = MagicMock()
        mock_plugin.license.return_value = 'Test License'
        PluginStore.instance().register_plugin(mock_plugin)

    def teardown_method(self):
        """Clean up plugin store after each test."""
        PluginStore.clean_instance()

    def test_post_init_succeeds_with_valid_minimal_metadata(self):
        """Test __post_init__ succeeds with minimal valid metadata."""
        section = MetadataSection(**get_valid_metadata_no_parent())

        assert section.model_id == 'test_model'

    def test_post_init_calls_validation(self):
        """Test __post_init__ calls validate_metadata_section."""
        with patch('cdds.common.request.metadata_section.validate_metadata_section') as mock_validate:
            section = MetadataSection(**get_valid_metadata_no_parent())

            mock_validate.assert_called_once()
            # The argument should be the section itself
            assert mock_validate.call_args[0][0].model_id == 'test_model'

    def test_post_init_raises_on_validation_failure(self):
        """Test __post_init__ raises AttributeError when validation fails."""
        with patch('cdds.common.request.metadata_section.validate_metadata_section') as mock_validate:
            mock_validate.side_effect = AttributeError('Validation error')

            with pytest.raises(AttributeError, match='Validation error'):
                MetadataSection(
                    model_id='test_model',
                    branch_method='no parent'
                )

    def test_post_init_preserves_all_fields(self):
        """Test __post_init__ preserves all field values."""
        branch_date = TimePoint(year=2020, month_of_year=1, day_of_month=1)
        base_date = TimePoint(year=1850, month_of_year=1, day_of_month=1)

        section = MetadataSection(
            branch_date_in_child=branch_date,
            branch_date_in_parent=branch_date,
            branch_method='standard',
            base_date=base_date,
            calendar='gregorian',
            experiment_id='historical',
            institution_id='MOHC',
            license='CC BY 4.0',
            mip='CMIP',
            mip_era='CMIP6',
            parent_base_date=base_date,
            parent_experiment_id='piControl',
            parent_mip='CMIP',
            parent_mip_era='CMIP6',
            parent_model_id='HadGEM3-GC31-LL',
            parent_time_units='days since 1850-01-01',
            parent_variant_label='r1i1p1f1',
            sub_experiment_id='none',
            variant_label='r1i1p1f1',
            model_id='HadGEM3-GC31-LL',
            model_type=['AOGCM']
        )

        assert section.branch_date_in_child == branch_date
        assert section.branch_date_in_parent == branch_date
        assert section.branch_method == 'standard'
        assert section.calendar == 'gregorian'
        assert section.experiment_id == 'historical'
        assert section.institution_id == 'MOHC'
        assert section.mip == 'CMIP'
        assert section.variant_label == 'r1i1p1f1'
        assert section.model_id == 'HadGEM3-GC31-LL'
        assert section.model_type == ['AOGCM']


class TestMetadataSectionName:
    """Test suite for MetadataSection.name class method."""

    def test_name_returns_metadata(self):
        """Test name() returns 'metadata'."""
        result = MetadataSection.name()

        assert result == 'metadata'

    def test_name_is_classmethod(self):
        """Test name() can be called without instance."""
        result = MetadataSection.name()

        assert isinstance(result, str)

    def test_name_consistent_across_calls(self):
        """Test name() returns the same value on multiple calls."""
        result1 = MetadataSection.name()
        result2 = MetadataSection.name()

        assert result1 == result2


class TestMetadataSectionItems:
    """Test suite for MetadataSection.items property."""

    def setup_method(self):
        """Setup mock plugin before each test."""
        PluginStore.clean_instance()
        mock_plugin = MagicMock()
        mock_plugin.license.return_value = 'Test License'
        PluginStore.instance().register_plugin(mock_plugin)

    def teardown_method(self):
        """Clean up plugin store after each test."""
        PluginStore.clean_instance()

    def test_items_returns_dict(self):
        """Test items property returns a dictionary."""
        section = MetadataSection(**get_valid_metadata_no_parent())

        result = section.items

        assert isinstance(result, dict)

    def test_items_contains_all_fields(self):
        """Test items property contains all dataclass fields."""
        section = MetadataSection(**get_valid_metadata_no_parent())

        result = section.items

        expected_fields = [
            'branch_date_in_child', 'branch_date_in_parent', 'branch_method',
            'base_date', 'calendar', 'experiment_id', 'institution_id',
            'license', 'mip', 'mip_era', 'parent_base_date', 'parent_experiment_id',
            'parent_mip', 'parent_mip_era', 'parent_model_id', 'parent_time_units',
            'parent_variant_label', 'sub_experiment_id', 'variant_label',
            'model_id', 'model_type'
        ]

        for field in expected_fields:
            assert field in result

    def test_items_values_match_attributes(self):
        """Test items property values match the section attributes."""
        section = MetadataSection(**get_valid_metadata_no_parent())

        result = section.items

        assert result['model_id'] == 'test_model'
        assert result['branch_method'] == 'no parent'
        assert result['experiment_id'] == 'test_exp'
        assert result['variant_label'] == 'r1i1p1f1'
        assert result['calendar'] == 'gregorian'
        assert result['mip'] == 'CMIP'

    def test_items_includes_list_fields(self):
        """Test items property correctly includes list fields."""
        section = MetadataSection(**get_valid_metadata_no_parent(model_type=['AOGCM', 'BGC']))

        result = section.items

        assert result['model_type'] == ['AOGCM', 'BGC']
        assert isinstance(result['model_type'], list)


class TestMetadataSectionFromConfig:
    """Test suite for MetadataSection.from_config static method."""

    def setup_method(self):
        """Setup mock plugin before each test."""
        PluginStore.clean_instance()
        mock_plugin = MagicMock()
        mock_plugin.license.return_value = 'Test License'
        PluginStore.instance().register_plugin(mock_plugin)

    def teardown_method(self):
        """Clean up plugin store after each test."""
        PluginStore.clean_instance()

    def test_from_config_returns_metadata_section(self):
        """Test from_config returns a MetadataSection instance."""
        config = ConfigParser()
        add_valid_config_no_parent(config)

        result = MetadataSection.from_config(config)

        assert isinstance(result, MetadataSection)

    def test_from_config_loads_string_fields(self):
        """Test from_config correctly loads string fields."""
        config = ConfigParser()
        add_valid_config_standard(config, model_id='HadGEM3-GC31-LL', institution_id='MOHC')

        result = MetadataSection.from_config(config)

        assert result.model_id == 'HadGEM3-GC31-LL'
        assert result.branch_method == 'standard'
        assert result.experiment_id == 'historical'
        assert result.variant_label == 'r1i1p1f1'
        assert result.calendar == 'gregorian'
        assert result.institution_id == 'MOHC'
        assert result.mip == 'CMIP'
        assert result.mip_era == 'CMIP6'

    def test_from_config_loads_list_field(self):
        """Test from_config correctly parses model_type as a list."""
        config = ConfigParser()
        add_valid_config_no_parent(config, model_type='AOGCM BGC')

        result = MetadataSection.from_config(config)

        assert result.model_type == ['AOGCM', 'BGC']
        assert isinstance(result.model_type, list)

    def test_from_config_loads_date_fields(self):
        """Test from_config correctly parses date fields as TimePoint."""
        config = ConfigParser()
        add_valid_config_standard(config,
                                   branch_date_in_child='2020-01-01T00:00:00Z',
                                   branch_date_in_parent='2019-12-31T00:00:00Z',
                                   base_date='1850-01-01T00:00:00Z',
                                   parent_base_date='1850-01-01T00:00:00Z')

        result = MetadataSection.from_config(config)

        assert result.branch_date_in_child is not None
        assert result.branch_date_in_parent is not None
        assert result.base_date is not None
        assert result.parent_base_date is not None
        assert isinstance(result.base_date, TimePoint)

    def test_from_config_merges_with_defaults_no_parent(self):
        """Test from_config merges config with defaults for 'no parent' branch method."""
        config = ConfigParser()
        add_valid_config_no_parent(config)

        result = MetadataSection.from_config(config)

        # Should have defaults applied
        assert result.base_date == TimePoint(year=1850, month_of_year=1, day_of_month=1)
        assert result.license == 'Test License'

    def test_from_config_merges_with_defaults_standard(self):
        """Test from_config merges config with defaults for 'standard' branch method."""
        config = ConfigParser()
        add_valid_config_standard(config)

        result = MetadataSection.from_config(config)

        # Should have full defaults applied
        assert result.base_date == TimePoint(year=1850, month_of_year=1, day_of_month=1)
        assert result.license == 'Test License'
        assert result.parent_base_date == TimePoint(year=1850, month_of_year=1, day_of_month=1)
        assert result.parent_model_id == 'test_model'
        assert result.parent_time_units == 'days since 1850-01-01'

    def test_from_config_config_overrides_defaults(self):
        """Test from_config allows config values to override defaults."""
        config = ConfigParser()
        add_valid_config_standard(config, license='Custom License', parent_model_id='different_model')

        result = MetadataSection.from_config(config)

        assert result.license == 'Custom License'
        assert result.parent_model_id == 'different_model'

    @patch('cdds.common.request.metadata_section.do_pre_validations')
    def test_from_config_calls_pre_validations(self, mock_validations):
        """Test from_config calls do_pre_validations."""
        config = ConfigParser()
        add_valid_config_no_parent(config)

        result = MetadataSection.from_config(config)

        mock_validations.assert_called_once_with(config, MetadataSection)

    def test_from_config_uses_correct_section_name(self):
        """Test from_config uses the name() method to get the section name."""
        config = ConfigParser()
        section_name = MetadataSection.name()
        # Use helper that will set section_name to 'metadata'
        add_valid_config_no_parent(config)

        result = MetadataSection.from_config(config)

        assert result.model_id == 'test_model'

    def test_from_config_is_staticmethod(self):
        """Test from_config is a staticmethod and can be called without instance."""
        config = ConfigParser()
        add_valid_config_no_parent(config)

        result = MetadataSection.from_config(config)

        assert isinstance(result, MetadataSection)

    def test_from_config_creates_new_instance_each_time(self):
        """Test from_config creates a new instance on each call."""
        config = ConfigParser()
        add_valid_config_no_parent(config)

        result1 = MetadataSection.from_config(config)
        result2 = MetadataSection.from_config(config)

        assert result1 is not result2
        assert result1.model_id == result2.model_id

    def test_from_config_with_empty_model_type(self):
        """Test from_config handles empty model_type correctly."""
        config = ConfigParser()
        add_valid_config_no_parent(config, model_type='')

        result = MetadataSection.from_config(config)

        assert result.model_type == []

    def test_from_config_with_single_model_type(self):
        """Test from_config with a single model_type value."""
        config = ConfigParser()
        add_valid_config_no_parent(config, model_type='AOGCM')

        result = MetadataSection.from_config(config)

        assert result.model_type == ['AOGCM']

    def test_from_config_with_sub_experiment_id(self):
        """Test from_config correctly loads sub_experiment_id."""
        config = ConfigParser()
        add_valid_config_no_parent(config, sub_experiment_id='s1960')

        result = MetadataSection.from_config(config)

        assert result.sub_experiment_id == 's1960'

    def test_from_config_sub_experiment_id_default(self):
        """Test from_config uses 'none' as default for sub_experiment_id."""
        config = ConfigParser()
        add_valid_config_no_parent(config)

        result = MetadataSection.from_config(config)

        # Default value should be 'none' based on dataclass definition
        assert result.sub_experiment_id == 'none'


class TestMetadataSectionFromRoseSuiteInfo:
    """Test suite for MetadataSection.from_rose_suite_info static method."""

    def setup_method(self):
        """Setup mock plugin before each test."""
        PluginStore.clean_instance()
        mock_plugin = MagicMock()
        mock_plugin.license.return_value = 'Test License'
        PluginStore.instance().register_plugin(mock_plugin)

    def teardown_method(self):
        """Clean up plugin store after each test."""
        PluginStore.clean_instance()

    def test_from_rose_suite_info_returns_metadata_section(self):
        """Test from_rose_suite_info returns a MetadataSection instance."""
        suite_info = RoseSuiteInfo(data={
            'model-id': 'test_model',
            'calendar': 'gregorian',
            'experiment-id': 'historical',
            'institution': 'MOHC',
            'MIP': 'CMIP',
            'sub-experiment-id': 'none',
            'variant-id': 'r1i1p1f1',
            'source-type': 'AOGCM'
        })
        arguments = RoseSuiteArguments()

        result = MetadataSection.from_rose_suite_info(suite_info, arguments)

        assert isinstance(result, MetadataSection)

    def test_from_rose_suite_info_loads_basic_fields(self):
        """Test from_rose_suite_info correctly loads basic fields from suite_info."""
        suite_info = RoseSuiteInfo(data={
            'model-id': 'HadGEM3-GC31-LL',
            'calendar': 'gregorian',
            'experiment-id': 'historical',
            'institution': 'MOHC',
            'MIP': 'CMIP',
            'sub-experiment-id': 'none',
            'variant-id': 'r1i1p1f1',
            'source-type': 'AOGCM'
        })
        arguments = RoseSuiteArguments()

        result = MetadataSection.from_rose_suite_info(suite_info, arguments)

        assert result.model_id == 'HadGEM3-GC31-LL'
        assert result.calendar == 'gregorian'
        assert result.experiment_id == 'historical'
        assert result.institution_id == 'MOHC'
        assert result.mip == 'CMIP'
        assert result.sub_experiment_id == 'none'
        assert result.variant_label == 'r1i1p1f1'

    def test_from_rose_suite_info_parses_model_type_list(self):
        """Test from_rose_suite_info correctly splits source-type into list."""
        suite_info = RoseSuiteInfo(data={
            'model-id': 'test_model',
            'calendar': 'gregorian',
            'experiment-id': 'test_exp',
            'institution': 'MOHC',
            'MIP': 'CMIP',
            'sub-experiment-id': 'none',
            'variant-id': 'r1i1p1f1',
            'source-type': 'AOGCM,BGC'
        })
        arguments = RoseSuiteArguments()

        result = MetadataSection.from_rose_suite_info(suite_info, arguments)

        assert result.model_type == ['AOGCM', 'BGC']
        assert isinstance(result.model_type, list)

    def test_from_rose_suite_info_sets_defaults(self):
        """Test from_rose_suite_info sets default values correctly."""
        suite_info = RoseSuiteInfo(data={
            'model-id': 'test_model',
            'calendar': 'gregorian',
            'experiment-id': 'test_exp',
            'institution': 'MOHC',
            'MIP': 'CMIP',
            'sub-experiment-id': 'none',
            'variant-id': 'r1i1p1f1',
            'source-type': 'AOGCM'
        })
        arguments = RoseSuiteArguments()

        result = MetadataSection.from_rose_suite_info(suite_info, arguments)

        # Should have base_date set from defaults
        assert result.base_date == TimePoint(year=1850, month_of_year=1, day_of_month=1)
        assert result.license == 'Test License'

    def test_from_rose_suite_info_uses_suite_license(self):
        """Test from_rose_suite_info uses license from suite_info if available."""
        suite_info = RoseSuiteInfo(data={
            'model-id': 'test_model',
            'calendar': 'gregorian',
            'experiment-id': 'test_exp',
            'institution': 'MOHC',
            'MIP': 'CMIP',
            'sub-experiment-id': 'none',
            'variant-id': 'r1i1p1f1',
            'source-type': 'AOGCM',
            'license': 'Suite License'
        })
        arguments = RoseSuiteArguments()

        result = MetadataSection.from_rose_suite_info(suite_info, arguments)

        assert result.license == 'Suite License'

    def test_from_rose_suite_info_uses_default_mip_era(self):
        """Test from_rose_suite_info uses CMIP6 as default mip_era."""
        suite_info = RoseSuiteInfo(data={
            'model-id': 'test_model',
            'calendar': 'gregorian',
            'experiment-id': 'test_exp',
            'institution': 'MOHC',
            'MIP': 'CMIP',
            'sub-experiment-id': 'none',
            'variant-id': 'r1i1p1f1',
            'source-type': 'AOGCM'
        })
        arguments = RoseSuiteArguments()

        result = MetadataSection.from_rose_suite_info(suite_info, arguments)

        assert result.mip_era == 'CMIP6'

    def test_from_rose_suite_info_uses_custom_mip_era(self):
        """Test from_rose_suite_info uses custom mip_era if provided."""
        suite_info = RoseSuiteInfo(data={
            'model-id': 'test_model',
            'calendar': 'gregorian',
            'experiment-id': 'test_exp',
            'institution': 'MOHC',
            'MIP': 'CMIP',
            'mip-era': 'CMIP7',
            'sub-experiment-id': 'none',
            'variant-id': 'r1i1p1f1',
            'source-type': 'AOGCM'
        })
        arguments = RoseSuiteArguments()

        result = MetadataSection.from_rose_suite_info(suite_info, arguments)

        assert result.mip_era == 'CMIP7'

    def test_from_rose_suite_info_with_parent_sets_branch_method(self):
        """Test from_rose_suite_info sets branch_method when parent exists."""
        suite_info = RoseSuiteInfo(data={
            'model-id': 'test_model',
            'calendar': 'gregorian',
            'experiment-id': 'historical',
            'institution': 'MOHC',
            'MIP': 'CMIP',
            'sub-experiment-id': 'none',
            'variant-id': 'r1i1p1f1',
            'source-type': 'AOGCM',
            'parent-experiment-id': 'piControl',
            'parent-experiment-mip': 'CMIP',
            'parent-variant-id': 'r1i1p1f1',
            'start-date': '2020-01-01',
            'branch-date': '2019-12-31'
        })
        arguments = RoseSuiteArguments()

        result = MetadataSection.from_rose_suite_info(suite_info, arguments)

        assert result.branch_method == 'standard'

    def test_from_rose_suite_info_with_parent_sets_parent_fields(self):
        """Test from_rose_suite_info sets parent fields when parent exists."""
        suite_info = RoseSuiteInfo(data={
            'model-id': 'test_model',
            'calendar': 'gregorian',
            'experiment-id': 'historical',
            'institution': 'MOHC',
            'MIP': 'CMIP',
            'sub-experiment-id': 'none',
            'variant-id': 'r1i1p1f1',
            'source-type': 'AOGCM',
            'parent-experiment-id': 'piControl',
            'parent-experiment-mip': 'CMIP',
            'parent-variant-id': 'r1i1p1f1',
            'start-date': '2020-01-01',
            'branch-date': '2019-12-31'
        })
        arguments = RoseSuiteArguments()

        result = MetadataSection.from_rose_suite_info(suite_info, arguments)

        assert result.parent_experiment_id == 'piControl'
        assert result.parent_mip == 'CMIP'
        assert result.parent_mip_era == 'CMIP6'
        assert result.parent_model_id == 'test_model'
        assert result.parent_variant_label == 'r1i1p1f1'
        assert result.parent_time_units == 'days since 1850-01-01'
        assert result.parent_base_date == TimePoint(year=1850, month_of_year=1, day_of_month=1)

    def test_from_rose_suite_info_with_parent_sets_branch_dates(self):
        """Test from_rose_suite_info sets branch dates when parent exists."""
        suite_info = RoseSuiteInfo(data={
            'model-id': 'test_model',
            'calendar': 'gregorian',
            'experiment-id': 'historical',
            'institution': 'MOHC',
            'MIP': 'CMIP',
            'sub-experiment-id': 'none',
            'variant-id': 'r1i1p1f1',
            'source-type': 'AOGCM',
            'parent-experiment-id': 'piControl',
            'parent-experiment-mip': 'CMIP',
            'parent-variant-id': 'r1i1p1f1',
            'start-date': '2020-01-01',
            'branch-date': '2019-12-31'
        })
        arguments = RoseSuiteArguments()

        result = MetadataSection.from_rose_suite_info(suite_info, arguments)

        assert result.branch_date_in_child is not None
        assert result.branch_date_in_parent is not None
        assert isinstance(result.branch_date_in_child, TimePoint)
        assert isinstance(result.branch_date_in_parent, TimePoint)

    def test_from_rose_suite_info_without_parent_no_parent_fields(self):
        """Test from_rose_suite_info doesn't set parent fields when no parent."""
        suite_info = RoseSuiteInfo(data={
            'model-id': 'test_model',
            'calendar': 'gregorian',
            'experiment-id': 'piControl',
            'institution': 'MOHC',
            'MIP': 'CMIP',
            'sub-experiment-id': 'none',
            'variant-id': 'r1i1p1f1',
            'source-type': 'AOGCM'
        })
        arguments = RoseSuiteArguments()

        result = MetadataSection.from_rose_suite_info(suite_info, arguments)

        assert result.branch_method == 'no parent'
        # Branch dates should not be set
        assert result.branch_date_in_child is None
        assert result.branch_date_in_parent is None

    def test_from_rose_suite_info_is_staticmethod(self):
        """Test from_rose_suite_info is a staticmethod."""
        suite_info = RoseSuiteInfo(data={
            'model-id': 'test_model',
            'calendar': 'gregorian',
            'experiment-id': 'test_exp',
            'institution': 'MOHC',
            'MIP': 'CMIP',
            'sub-experiment-id': 'none',
            'variant-id': 'r1i1p1f1',
            'source-type': 'AOGCM'
        })
        arguments = RoseSuiteArguments()

        result = MetadataSection.from_rose_suite_info(suite_info, arguments)

        assert isinstance(result, MetadataSection)


class TestMetadataSectionAddToConfig:
    """Test suite for MetadataSection.add_to_config method."""

    def setup_method(self):
        """Setup mock plugin before each test."""
        PluginStore.clean_instance()
        mock_plugin = MagicMock()
        mock_plugin.license.return_value = 'Test License'
        PluginStore.instance().register_plugin(mock_plugin)

    def teardown_method(self):
        """Clean up plugin store after each test."""
        PluginStore.clean_instance()

    def test_add_to_config_creates_metadata_section(self):
        """Test add_to_config creates a metadata section in config."""
        section = MetadataSection(**get_valid_metadata_no_parent())
        config = ConfigParser()

        section.add_to_config(config)

        assert config.has_section('metadata')

    def test_add_to_config_writes_string_fields(self):
        """Test add_to_config writes string fields to config."""
        section = MetadataSection(**get_valid_metadata_standard(
            model_id='HadGEM3-GC31-LL',
            institution_id='MOHC'))
        config = ConfigParser()

        section.add_to_config(config)

        assert config.get('metadata', 'model_id') == 'HadGEM3-GC31-LL'
        assert config.get('metadata', 'branch_method') == 'standard'
        assert config.get('metadata', 'experiment_id') == 'historical'
        assert config.get('metadata', 'variant_label') == 'r1i1p1f1'
        assert config.get('metadata', 'calendar') == 'gregorian'
        assert config.get('metadata', 'institution_id') == 'MOHC'
        assert config.get('metadata', 'mip') == 'CMIP'
        assert config.get('metadata', 'mip_era') == 'CMIP6'

    def test_add_to_config_writes_list_field(self):
        """Test add_to_config writes list fields as space-separated strings."""
        section = MetadataSection(**get_valid_metadata_no_parent(model_type=['AOGCM', 'BGC']))
        config = ConfigParser()

        section.add_to_config(config)

        assert config.get('metadata', 'model_type') == 'AOGCM BGC'

    def test_add_to_config_writes_empty_list_as_empty_string(self):
        """Test add_to_config writes empty list as empty string."""
        section = MetadataSection(**get_valid_metadata_no_parent(model_type=[]))
        config = ConfigParser()

        section.add_to_config(config)

        assert config.get('metadata', 'model_type') == ''

    def test_add_to_config_writes_date_fields(self):
        """Test add_to_config writes date fields as strings."""
        base_date = TimePoint(year=1850, month_of_year=1, day_of_month=1)
        section = MetadataSection(**get_valid_metadata_no_parent(base_date=base_date))
        config = ConfigParser()

        section.add_to_config(config)

        # Date should be written as string representation
        assert config.has_option('metadata', 'base_date')
        assert config.get('metadata', 'base_date') != ''

    def test_add_to_config_uses_defaults_for_none_values(self):
        """Test add_to_config uses defaults for None values."""
        # Create with empty license to test defaults
        section = MetadataSection(**get_valid_metadata_standard(license=''))
        config = ConfigParser()

        section.add_to_config(config)

        # Should have the default license value when field is empty
        license_value = config.get('metadata', 'license')
        assert license_value == 'Test License'

    @pytest.mark.skip(reason="Empty string validation test - calendar is required")
    def test_add_to_config_empty_string_values(self):
        """Test add_to_config writes empty strings for empty field values."""
        # This test is skipped because calendar cannot be empty per validation
        section = MetadataSection(**get_valid_metadata_no_parent(calendar=''))
        config = ConfigParser()

        section.add_to_config(config)

        assert config.get('metadata', 'calendar') == ''

    def test_add_to_config_with_all_fields(self):
        """Test add_to_config with all fields populated."""
        base_date = TimePoint(year=1850, month_of_year=1, day_of_month=1)
        branch_date = TimePoint(year=2020, month_of_year=1, day_of_month=1)

        section = MetadataSection(
            branch_date_in_child=branch_date,
            branch_date_in_parent=branch_date,
            branch_method='standard',
            base_date=base_date,
            calendar='gregorian',
            experiment_id='historical',
            institution_id='MOHC',
            license='CC BY 4.0',
            mip='CMIP',
            mip_era='CMIP6',
            parent_base_date=base_date,
            parent_experiment_id='piControl',
            parent_mip='CMIP',
            parent_mip_era='CMIP6',
            parent_model_id='HadGEM3-GC31-LL',
            parent_time_units='days since 1850-01-01',
            parent_variant_label='r1i1p1f1',
            sub_experiment_id='none',
            variant_label='r1i1p1f1',
            model_id='HadGEM3-GC31-LL',
            model_type=['AOGCM']
        )
        config = ConfigParser()

        section.add_to_config(config)

        assert config.has_section('metadata')
        # Check a few key fields
        assert config.get('metadata', 'model_id') == 'HadGEM3-GC31-LL'
        assert config.get('metadata', 'experiment_id') == 'historical'
        assert config.get('metadata', 'parent_experiment_id') == 'piControl'

    def test_add_to_config_roundtrip(self):
        """Test add_to_config and from_config roundtrip preserves data."""
        section = MetadataSection(**get_valid_metadata_standard(
            institution_id='MOHC',
            model_type=['AOGCM', 'BGC']))
        config = ConfigParser()

        section.add_to_config(config)
        loaded = MetadataSection.from_config(config)

        assert loaded.model_id == section.model_id
        assert loaded.branch_method == section.branch_method
        assert loaded.experiment_id == section.experiment_id
        assert loaded.variant_label == section.variant_label
        assert loaded.calendar == section.calendar
        assert loaded.institution_id == section.institution_id
        assert loaded.mip == section.mip
        assert loaded.mip_era == section.mip_era
        assert loaded.model_type == section.model_type

    def test_add_to_config_does_not_modify_section(self):
        """Test add_to_config does not modify the section object."""
        section = MetadataSection(**get_valid_metadata_no_parent())
        original_model_id = section.model_id
        config = ConfigParser()

        section.add_to_config(config)

        assert section.model_id == original_model_id
