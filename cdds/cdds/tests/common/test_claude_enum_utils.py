# (C) British Crown Copyright 2021-2025, Met Office.
# Please see LICENSE.md for license details.
"""
Comprehensive tests for cdds.common.enum_utils module.
"""
import pytest
from abc import abstractmethod
from enum import Enum

from cdds.common.enum_utils import ABCEnumMeta


class TestABCEnumMeta:
    """Tests for ABCEnumMeta metaclass."""

    def test_create_concrete_enum_with_no_abstract_methods(self):
        """Test creating a concrete enum with no abstract methods."""

        class ConcreteEnum(Enum, metaclass=ABCEnumMeta):
            VALUE1 = 1
            VALUE2 = 2

        # Should not raise any errors
        assert ConcreteEnum.VALUE1.value == 1
        assert ConcreteEnum.VALUE2.value == 2

    def test_create_empty_abstract_enum(self):
        """Test creating an abstract enum with no members."""

        class AbstractEnum(Enum, metaclass=ABCEnumMeta):
            @abstractmethod
            def some_method(self):
                pass

        # Should not raise because no members are defined
        assert hasattr(AbstractEnum, 'some_method')

    def test_abstract_enum_with_members_raises_error(self):
        """Test that defining members in abstract enum raises TypeError."""

        with pytest.raises(TypeError, match="cannot instantiate abstract class"):
            class AbstractEnumWithMembers(Enum, metaclass=ABCEnumMeta):
                VALUE1 = 1

                @abstractmethod
                def some_method(self):
                    pass

    def test_abstract_enum_with_multiple_abstract_methods(self):
        """Test abstract enum with multiple abstract methods."""

        with pytest.raises(TypeError, match="cannot instantiate abstract class"):
            class MultipleAbstract(Enum, metaclass=ABCEnumMeta):
                VALUE1 = 1

                @abstractmethod
                def method1(self):
                    pass

                @abstractmethod
                def method2(self):
                    pass

    def test_error_message_contains_method_name(self):
        """Test that error message contains the abstract method name."""

        with pytest.raises(TypeError, match="some_abstract_method"):
            class AbstractEnumTest(Enum, metaclass=ABCEnumMeta):
                VALUE1 = 1

                @abstractmethod
                def some_abstract_method(self):
                    pass

    def test_error_message_plural_for_multiple_methods(self):
        """Test that error message uses plural for multiple methods."""

        with pytest.raises(TypeError, match="methods"):
            class MultipleAbstractTest(Enum, metaclass=ABCEnumMeta):
                VALUE1 = 1

                @abstractmethod
                def method1(self):
                    pass

                @abstractmethod
                def method2(self):
                    pass

    def test_concrete_implementation_of_abstract_methods(self):
        """Test that concrete implementations of abstract methods work."""

        class AbstractBase(Enum, metaclass=ABCEnumMeta):
            @abstractmethod
            def compute(self):
                pass

        # This should work because we're not defining members in the abstract class
        # Define a concrete enum separately
        class ConcreteImplementation(AbstractBase):
            VALUE1 = 1
            VALUE2 = 2

            def compute(self):
                return self.value * 2

        assert ConcreteImplementation.VALUE1.compute() == 2
        assert ConcreteImplementation.VALUE2.compute() == 4

    def test_enum_with_only_concrete_methods(self):
        """Test enum with only concrete methods (no abstract)."""

        class ConcreteMethodsEnum(Enum, metaclass=ABCEnumMeta):
            VALUE1 = 1
            VALUE2 = 2

            def compute(self):
                return self.value * 2

        assert ConcreteMethodsEnum.VALUE1.compute() == 2
        assert ConcreteMethodsEnum.VALUE2.compute() == 4

    def test_enum_behavior_preserved(self):
        """Test that normal enum behavior is preserved."""

        class NormalEnum(Enum, metaclass=ABCEnumMeta):
            FIRST = 'first'
            SECOND = 'second'
            THIRD = 'third'

        # Test normal enum operations
        assert NormalEnum.FIRST.name == 'FIRST'
        assert NormalEnum.FIRST.value == 'first'
        assert list(NormalEnum) == [NormalEnum.FIRST, NormalEnum.SECOND, NormalEnum.THIRD]
        assert NormalEnum['SECOND'] == NormalEnum.SECOND

    def test_enum_with_custom_init(self):
        """Test enum with custom __init__ method."""

        class CustomInitEnum(Enum, metaclass=ABCEnumMeta):
            VALUE1 = (1, 'first')
            VALUE2 = (2, 'second')

            def __init__(self, num, name):
                self.num = num
                self.display_name = name

        assert CustomInitEnum.VALUE1.num == 1
        assert CustomInitEnum.VALUE1.display_name == 'first'
        assert CustomInitEnum.VALUE2.num == 2

    def test_member_map_exists(self):
        """Test that _member_map_ attribute exists."""

        class TestEnum(Enum, metaclass=ABCEnumMeta):
            VALUE1 = 1

        assert hasattr(TestEnum, '_member_map_')
        assert 'VALUE1' in TestEnum._member_map_

    def test_empty_enum_has_empty_member_map(self):
        """Test that enum without members has empty _member_map_."""

        class EmptyEnum(Enum, metaclass=ABCEnumMeta):
            pass

        assert hasattr(EmptyEnum, '_member_map_')
        assert len(EmptyEnum._member_map_) == 0
