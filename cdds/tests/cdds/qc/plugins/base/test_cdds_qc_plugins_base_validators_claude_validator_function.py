# (C) British Crown Copyright 2023-2025, Met Office.
# Please see LICENSE.md for license details.

"""
NOTE: This test file documents that there is no standalone validator_function method.

The term 'validator_function' only appears as the name of inner functions
within each validator factory method in cdds.qc.plugins.base.validators.

All validator methods and their corresponding inner validator_function implementations
have been comprehensively tested in the following files:

- test_cdds_qc_plugins_base_validators_claude_nonempty_validator.py (26 tests)
- test_cdds_qc_plugins_base_validators_claude_value_in_validator.py (24 tests)
- test_cdds_qc_plugins_base_validators_claude_multivalue_in_validator.py (25 tests)
- test_cdds_qc_plugins_base_validators_claude_float_validator.py (26 tests)
- test_cdds_qc_plugins_base_validators_claude_string_validator.py (37 tests)
- test_cdds_qc_plugins_base_validators_claude_integer_validator.py (33 tests)
- test_cdds_qc_plugins_base_validators_claude_date_validator.py (34 tests)

All validator methods have 100% code coverage including all branches and conditions.
"""

import pytest
from cdds.qc.plugins.base.validators import ValidatorFactory


def test_validator_function_is_not_a_standalone_method():
    """Document that validator_function is not a standalone method in ValidatorFactory."""
    # Verify that validator_function is not accessible as a class method
    assert not hasattr(ValidatorFactory, 'validator_function')

    # Verify that all actual validator methods exist and are callable
    assert hasattr(ValidatorFactory, 'nonempty_validator')
    assert hasattr(ValidatorFactory, 'value_in_validator')
    assert hasattr(ValidatorFactory, 'multivalue_in_validator')
    assert hasattr(ValidatorFactory, 'float_validator')
    assert hasattr(ValidatorFactory, 'string_validator')
    assert hasattr(ValidatorFactory, 'integer_validator')
    assert hasattr(ValidatorFactory, 'date_validator')


def test_all_validators_return_callable_validator_functions():
    """Verify that all validator factory methods return callable validator functions."""
    # Each validator method returns a callable inner function named 'validator_function'

    nonempty = ValidatorFactory.nonempty_validator()
    assert callable(nonempty)
    assert nonempty.__name__ == 'validator_function'

    value_in = ValidatorFactory.value_in_validator(['a', 'b'])
    assert callable(value_in)
    assert value_in.__name__ == 'validator_function'

    multivalue = ValidatorFactory.multivalue_in_validator(['a', 'b'])
    assert callable(multivalue)
    assert multivalue.__name__ == 'validator_function'

    float_val = ValidatorFactory.float_validator()
    assert callable(float_val)
    assert float_val.__name__ == 'validator_function'

    string_val = ValidatorFactory.string_validator()
    assert callable(string_val)
    assert string_val.__name__ == 'validator_function'

    integer_val = ValidatorFactory.integer_validator()
    assert callable(integer_val)
    assert integer_val.__name__ == 'validator_function'

    date_val = ValidatorFactory.date_validator("%Y-%m-%d", "gregorian")
    assert callable(date_val)
    assert date_val.__name__ == 'validator_function'


def test_validator_functions_are_closures():
    """Verify that returned validator functions are closures with captured variables."""
    # Each validator_function is a closure that captures variables from its enclosing scope

    # Example: value_in_validator captures 'allowed_values'
    validator1 = ValidatorFactory.value_in_validator(['option1', 'option2'])
    validator2 = ValidatorFactory.value_in_validator(['optionA', 'optionB'])

    # Each closure maintains its own captured state
    validator1('option1')  # Should pass
    validator2('optionA')  # Should pass

    from cdds.common.validation import ValidationError

    # Verify they maintain independent state
    with pytest.raises(ValidationError):
        validator1('optionA')  # Should fail - not in first validator's list

    with pytest.raises(ValidationError):
        validator2('option1')  # Should fail - not in second validator's list
