# (C) British Crown Copyright 2021-2025, Met Office.
# Please see LICENSE.md for license details.
import pytest
from abc import abstractmethod
from enum import Enum
from cdds.common.enum_utils import ABCEnumMeta


class TestABCEnumMetaNew:
    """Tests for ABCEnumMeta.__new__ method"""

    def test_create_enum_without_members_no_abstract_methods(self):
        """Test creating an enum class with no members and no abstract methods"""
        # This should succeed - empty enum definition
        class EmptyEnum(Enum, metaclass=ABCEnumMeta):
            pass

        # Verify it's a proper enum class
        assert isinstance(EmptyEnum, ABCEnumMeta)
        assert len(EmptyEnum._member_map_) == 0

    def test_create_enum_with_members_no_abstract_methods(self):
        """Test creating an enum with concrete members and no abstract methods"""
        class ConcreteEnum(Enum, metaclass=ABCEnumMeta):
            VALUE1 = 1
            VALUE2 = 2
            VALUE3 = 3

        # Verify the enum was created successfully
        assert isinstance(ConcreteEnum, ABCEnumMeta)
        assert len(ConcreteEnum._member_map_) == 3
        assert ConcreteEnum.VALUE1.value == 1
        assert ConcreteEnum.VALUE2.value == 2
        assert ConcreteEnum.VALUE3.value == 3

    def test_create_enum_with_members_and_abstract_method_raises_error(self):
        """Test that creating an enum with members AND abstract methods raises TypeError"""
        with pytest.raises(TypeError) as exc_info:
            class BadEnum(Enum, metaclass=ABCEnumMeta):
                VALUE1 = 1

                @abstractmethod
                def my_method(self):
                    pass

        # Verify error message contains the class name and method name
        error_msg = str(exc_info.value)
        assert "cannot instantiate abstract class" in error_msg
        assert "BadEnum" in error_msg
        assert "my_method" in error_msg

    def test_create_enum_with_multiple_members_and_multiple_abstract_methods(self):
        """Test that enum with multiple members and multiple abstract methods raises TypeError with plural"""
        with pytest.raises(TypeError) as exc_info:
            class MultiAbstractEnum(Enum, metaclass=ABCEnumMeta):
                VALUE1 = 1
                VALUE2 = 2

                @abstractmethod
                def method_one(self):
                    pass

                @abstractmethod
                def method_two(self):
                    pass

        # Verify error message contains plural form and both method names
        error_msg = str(exc_info.value)
        assert "cannot instantiate abstract class" in error_msg
        assert "MultiAbstractEnum" in error_msg
        assert "abstract methods" in error_msg  # plural
        assert "method_one" in error_msg
        assert "method_two" in error_msg

    def test_create_enum_with_single_abstract_method_singular_error(self):
        """Test that error message uses singular 'method' for one abstract method"""
        with pytest.raises(TypeError) as exc_info:
            class SingleAbstractEnum(Enum, metaclass=ABCEnumMeta):
                VALUE1 = 1

                @abstractmethod
                def single_method(self):
                    pass

        error_msg = str(exc_info.value)
        # Should use singular "method" not "methods"
        assert "abstract method " in error_msg
        assert "single_method" in error_msg

    def test_create_abstract_enum_without_members_succeeds(self):
        """Test that abstract enum without concrete members can be created (base class pattern)"""
        # This is the pattern used in the codebase - define abstract base enum without members
        class AbstractBaseEnum(Enum, metaclass=ABCEnumMeta):
            @abstractmethod
            def my_abstract_method(self):
                pass

        # Should succeed because no members are defined (checked via _member_map_)
        assert isinstance(AbstractBaseEnum, ABCEnumMeta)
        assert len(AbstractBaseEnum._member_map_) == 0

    def test_subclass_of_abstract_enum_with_members_and_implementation(self):
        """Test that a subclass can provide concrete members if it implements abstract methods"""
        # First define the abstract base
        class AbstractBaseEnum(Enum, metaclass=ABCEnumMeta):
            @abstractmethod
            def my_method(self):
                pass

        # Now create a concrete subclass with members and implementation
        class ConcreteSubEnum(AbstractBaseEnum):
            VALUE1 = 1
            VALUE2 = 2

            def my_method(self):
                return "implemented"

        # Should succeed because abstract method is implemented
        assert len(ConcreteSubEnum._member_map_) == 2
        assert ConcreteSubEnum.VALUE1.my_method() == "implemented"

    def test_subclass_of_abstract_enum_with_members_but_no_implementation_fails(self):
        """Test that subclass with members but no implementation of abstract methods fails"""
        # First define the abstract base
        class AbstractBaseEnum(Enum, metaclass=ABCEnumMeta):
            @abstractmethod
            def required_method(self):
                pass

        # Try to create concrete subclass without implementing the abstract method
        with pytest.raises(TypeError) as exc_info:
            class IncompleteSubEnum(AbstractBaseEnum):
                VALUE1 = 1

        error_msg = str(exc_info.value)
        assert "cannot instantiate abstract class" in error_msg
        assert "IncompleteSubEnum" in error_msg
        assert "required_method" in error_msg

    def test_enum_with_members_and_concrete_methods_succeeds(self):
        """Test that enum with members and only concrete methods succeeds"""
        class EnumWithMethods(Enum, metaclass=ABCEnumMeta):
            VALUE1 = 1
            VALUE2 = 2

            def concrete_method(self):
                return self.value * 2

            @classmethod
            def class_method(cls):
                return "class method"

            @staticmethod
            def static_method():
                return "static method"

        # Should succeed - no abstract methods
        assert len(EnumWithMethods._member_map_) == 2
        assert EnumWithMethods.VALUE1.concrete_method() == 2
        assert EnumWithMethods.class_method() == "class method"
        assert EnumWithMethods.static_method() == "static method"

    def test_enum_with_abstract_classmethod(self):
        """Test enum with abstract classmethod raises appropriate error"""
        with pytest.raises(TypeError) as exc_info:
            class EnumWithAbstractClassMethod(Enum, metaclass=ABCEnumMeta):
                VALUE1 = 1

                @classmethod
                @abstractmethod
                def abstract_class_method(cls):
                    pass

        error_msg = str(exc_info.value)
        assert "cannot instantiate abstract class" in error_msg
        assert "abstract_class_method" in error_msg

    def test_enum_with_abstract_property(self):
        """Test enum with abstract property raises appropriate error"""
        with pytest.raises(TypeError) as exc_info:
            class EnumWithAbstractProperty(Enum, metaclass=ABCEnumMeta):
                VALUE1 = 1

                @property
                @abstractmethod
                def abstract_prop(self):
                    pass

        error_msg = str(exc_info.value)
        assert "cannot instantiate abstract class" in error_msg
        assert "abstract_prop" in error_msg

    def test_enum_with_custom_init_and_no_abstract_methods(self):
        """Test enum with custom __init__ and no abstract methods succeeds"""
        class EnumWithInit(Enum, metaclass=ABCEnumMeta):
            VALUE1 = (1, "first")
            VALUE2 = (2, "second")

            def __init__(self, num, desc):
                self.num = num
                self.desc = desc

        # Should succeed
        assert len(EnumWithInit._member_map_) == 2
        assert EnumWithInit.VALUE1.num == 1
        assert EnumWithInit.VALUE1.desc == "first"
        assert EnumWithInit.VALUE2.num == 2
        assert EnumWithInit.VALUE2.desc == "second"

    def test_real_world_pattern_like_gridlabel(self):
        """Test pattern similar to GridLabel from the codebase - abstract base without members"""
        # This mimics the GridLabel pattern in cdds.common.plugins.grid
        class GridLabelBase(Enum, metaclass=ABCEnumMeta):
            def __init__(self, grid_name, label, extra_info):
                self.grid_name = grid_name
                self.label = label
                self.extra_info = extra_info

            @classmethod
            @abstractmethod
            def from_name(cls, name):
                pass

        # Base class without members should succeed
        assert len(GridLabelBase._member_map_) == 0

        # Now create concrete implementation
        class ConcreteGridLabel(GridLabelBase):
            NATIVE = ("native", "gn", False)
            REGRID = ("regrid", "gr", True)

            @classmethod
            def from_name(cls, name):
                for label in cls:
                    if label.grid_name == name:
                        return label
                raise KeyError(f"Unknown grid: {name}")

        # Concrete class should succeed
        assert len(ConcreteGridLabel._member_map_) == 2
        assert ConcreteGridLabel.NATIVE.grid_name == "native"
        assert ConcreteGridLabel.from_name("native") == ConcreteGridLabel.NATIVE
