# (C) British Crown Copyright 2019-2025, Met Office.
# Please see LICENSE.md for license details.
"""
The :mod:`stored_state_checks` module contains the code to check what the
current state of already stored data is.
"""
import os

from metomi.isodatetime.data import Duration

from cdds.common.plugins.plugins import PluginStore

from cdds.archive.constants import DATA_PUBLICATION_STATUS_DICT
from inspect import signature as _mutmut_signature
from typing import Annotated
from typing import Callable
from typing import ClassVar


MutantDict = Annotated[dict[str, Callable], "Mutant"]


def _mutmut_trampoline(orig, mutants, call_args, call_kwargs, self_arg = None):
    """Forward call to original or mutated function, depending on the environment"""
    import os
    mutant_under_test = os.environ['MUTANT_UNDER_TEST']
    if mutant_under_test == 'fail':
        from mutmut.__main__ import MutmutProgrammaticFailException
        raise MutmutProgrammaticFailException('Failed programmatically')      
    elif mutant_under_test == 'stats':
        from mutmut.__main__ import record_trampoline_hit
        record_trampoline_hit(orig.__module__ + '.' + orig.__name__)
        result = orig(*call_args, **call_kwargs)
        return result
    prefix = orig.__module__ + '.' + orig.__name__ + '__mutmut_'
    if not mutant_under_test.startswith(prefix):
        result = orig(*call_args, **call_kwargs)
        return result
    mutant_name = mutant_under_test.rpartition('.')[-1]
    if self_arg:
        # call to a class method where self is not bound
        result = mutants[mutant_name](self_arg, *call_args, **call_kwargs)
    else:
        result = mutants[mutant_name](*call_args, **call_kwargs)
    return result


def x_check_state_already_published__mutmut_orig(var_dict):
    """
    Use the files to archive and files already archived to
    checker if this archiving operation is attempting to
    publish files for an already published and currently
    avauilable dataset.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this |MIP output variable| required to archive the relevant
        |output netCDF files|.

    Returns
    -------
    : str
        The type of archiving operation required.
    """
    stored_data = var_dict['stored_data']
    try:
        published_data = stored_data['AVAILABLE']
    except KeyError:
        return None
    if not published_data:
        return None

    # calculate time range of data
    model_file_info = PluginStore.instance().get_plugin().model_file_info()
    file_list = [os.path.split(f1)[-1]
                 for dt, dt_list in list(published_data.items())
                 for f1 in dt_list
                 ]
    start_dt, end_dt = model_file_info.get_date_range(file_list, var_dict['frequency'])
    input_date_range = var_dict['date_range']

    # the only valid date range when there is data in the available state is
    # to be appending data, so we only need to check that the start date of
    # the new data is the same as the end date of the previously published
    # data, and that the end date of the new data is after that. No other
    # range of dates is an acceptable, and will result in a critical error for
    # this variable.
    if input_date_range[0] == end_dt and input_date_range[1] > end_dt:
        # if checks pass, then this is an append operation, which
        # will be handled by another filter.
        return None
    if input_date_range[1] == start_dt and input_date_range[0] < start_dt:
        # if checks pass, then this is a prepend operation, which
        # will be handled by another filter.
        return None
    return 'ALREADY_PUBLISHED'


def x_check_state_already_published__mutmut_1(var_dict):
    """
    Use the files to archive and files already archived to
    checker if this archiving operation is attempting to
    publish files for an already published and currently
    avauilable dataset.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this |MIP output variable| required to archive the relevant
        |output netCDF files|.

    Returns
    -------
    : str
        The type of archiving operation required.
    """
    stored_data = None
    try:
        published_data = stored_data['AVAILABLE']
    except KeyError:
        return None
    if not published_data:
        return None

    # calculate time range of data
    model_file_info = PluginStore.instance().get_plugin().model_file_info()
    file_list = [os.path.split(f1)[-1]
                 for dt, dt_list in list(published_data.items())
                 for f1 in dt_list
                 ]
    start_dt, end_dt = model_file_info.get_date_range(file_list, var_dict['frequency'])
    input_date_range = var_dict['date_range']

    # the only valid date range when there is data in the available state is
    # to be appending data, so we only need to check that the start date of
    # the new data is the same as the end date of the previously published
    # data, and that the end date of the new data is after that. No other
    # range of dates is an acceptable, and will result in a critical error for
    # this variable.
    if input_date_range[0] == end_dt and input_date_range[1] > end_dt:
        # if checks pass, then this is an append operation, which
        # will be handled by another filter.
        return None
    if input_date_range[1] == start_dt and input_date_range[0] < start_dt:
        # if checks pass, then this is a prepend operation, which
        # will be handled by another filter.
        return None
    return 'ALREADY_PUBLISHED'


def x_check_state_already_published__mutmut_2(var_dict):
    """
    Use the files to archive and files already archived to
    checker if this archiving operation is attempting to
    publish files for an already published and currently
    avauilable dataset.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this |MIP output variable| required to archive the relevant
        |output netCDF files|.

    Returns
    -------
    : str
        The type of archiving operation required.
    """
    stored_data = var_dict['XXstored_dataXX']
    try:
        published_data = stored_data['AVAILABLE']
    except KeyError:
        return None
    if not published_data:
        return None

    # calculate time range of data
    model_file_info = PluginStore.instance().get_plugin().model_file_info()
    file_list = [os.path.split(f1)[-1]
                 for dt, dt_list in list(published_data.items())
                 for f1 in dt_list
                 ]
    start_dt, end_dt = model_file_info.get_date_range(file_list, var_dict['frequency'])
    input_date_range = var_dict['date_range']

    # the only valid date range when there is data in the available state is
    # to be appending data, so we only need to check that the start date of
    # the new data is the same as the end date of the previously published
    # data, and that the end date of the new data is after that. No other
    # range of dates is an acceptable, and will result in a critical error for
    # this variable.
    if input_date_range[0] == end_dt and input_date_range[1] > end_dt:
        # if checks pass, then this is an append operation, which
        # will be handled by another filter.
        return None
    if input_date_range[1] == start_dt and input_date_range[0] < start_dt:
        # if checks pass, then this is a prepend operation, which
        # will be handled by another filter.
        return None
    return 'ALREADY_PUBLISHED'


def x_check_state_already_published__mutmut_3(var_dict):
    """
    Use the files to archive and files already archived to
    checker if this archiving operation is attempting to
    publish files for an already published and currently
    avauilable dataset.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this |MIP output variable| required to archive the relevant
        |output netCDF files|.

    Returns
    -------
    : str
        The type of archiving operation required.
    """
    stored_data = var_dict['STORED_DATA']
    try:
        published_data = stored_data['AVAILABLE']
    except KeyError:
        return None
    if not published_data:
        return None

    # calculate time range of data
    model_file_info = PluginStore.instance().get_plugin().model_file_info()
    file_list = [os.path.split(f1)[-1]
                 for dt, dt_list in list(published_data.items())
                 for f1 in dt_list
                 ]
    start_dt, end_dt = model_file_info.get_date_range(file_list, var_dict['frequency'])
    input_date_range = var_dict['date_range']

    # the only valid date range when there is data in the available state is
    # to be appending data, so we only need to check that the start date of
    # the new data is the same as the end date of the previously published
    # data, and that the end date of the new data is after that. No other
    # range of dates is an acceptable, and will result in a critical error for
    # this variable.
    if input_date_range[0] == end_dt and input_date_range[1] > end_dt:
        # if checks pass, then this is an append operation, which
        # will be handled by another filter.
        return None
    if input_date_range[1] == start_dt and input_date_range[0] < start_dt:
        # if checks pass, then this is a prepend operation, which
        # will be handled by another filter.
        return None
    return 'ALREADY_PUBLISHED'


def x_check_state_already_published__mutmut_4(var_dict):
    """
    Use the files to archive and files already archived to
    checker if this archiving operation is attempting to
    publish files for an already published and currently
    avauilable dataset.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this |MIP output variable| required to archive the relevant
        |output netCDF files|.

    Returns
    -------
    : str
        The type of archiving operation required.
    """
    stored_data = var_dict['stored_data']
    try:
        published_data = None
    except KeyError:
        return None
    if not published_data:
        return None

    # calculate time range of data
    model_file_info = PluginStore.instance().get_plugin().model_file_info()
    file_list = [os.path.split(f1)[-1]
                 for dt, dt_list in list(published_data.items())
                 for f1 in dt_list
                 ]
    start_dt, end_dt = model_file_info.get_date_range(file_list, var_dict['frequency'])
    input_date_range = var_dict['date_range']

    # the only valid date range when there is data in the available state is
    # to be appending data, so we only need to check that the start date of
    # the new data is the same as the end date of the previously published
    # data, and that the end date of the new data is after that. No other
    # range of dates is an acceptable, and will result in a critical error for
    # this variable.
    if input_date_range[0] == end_dt and input_date_range[1] > end_dt:
        # if checks pass, then this is an append operation, which
        # will be handled by another filter.
        return None
    if input_date_range[1] == start_dt and input_date_range[0] < start_dt:
        # if checks pass, then this is a prepend operation, which
        # will be handled by another filter.
        return None
    return 'ALREADY_PUBLISHED'


def x_check_state_already_published__mutmut_5(var_dict):
    """
    Use the files to archive and files already archived to
    checker if this archiving operation is attempting to
    publish files for an already published and currently
    avauilable dataset.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this |MIP output variable| required to archive the relevant
        |output netCDF files|.

    Returns
    -------
    : str
        The type of archiving operation required.
    """
    stored_data = var_dict['stored_data']
    try:
        published_data = stored_data['XXAVAILABLEXX']
    except KeyError:
        return None
    if not published_data:
        return None

    # calculate time range of data
    model_file_info = PluginStore.instance().get_plugin().model_file_info()
    file_list = [os.path.split(f1)[-1]
                 for dt, dt_list in list(published_data.items())
                 for f1 in dt_list
                 ]
    start_dt, end_dt = model_file_info.get_date_range(file_list, var_dict['frequency'])
    input_date_range = var_dict['date_range']

    # the only valid date range when there is data in the available state is
    # to be appending data, so we only need to check that the start date of
    # the new data is the same as the end date of the previously published
    # data, and that the end date of the new data is after that. No other
    # range of dates is an acceptable, and will result in a critical error for
    # this variable.
    if input_date_range[0] == end_dt and input_date_range[1] > end_dt:
        # if checks pass, then this is an append operation, which
        # will be handled by another filter.
        return None
    if input_date_range[1] == start_dt and input_date_range[0] < start_dt:
        # if checks pass, then this is a prepend operation, which
        # will be handled by another filter.
        return None
    return 'ALREADY_PUBLISHED'


def x_check_state_already_published__mutmut_6(var_dict):
    """
    Use the files to archive and files already archived to
    checker if this archiving operation is attempting to
    publish files for an already published and currently
    avauilable dataset.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this |MIP output variable| required to archive the relevant
        |output netCDF files|.

    Returns
    -------
    : str
        The type of archiving operation required.
    """
    stored_data = var_dict['stored_data']
    try:
        published_data = stored_data['available']
    except KeyError:
        return None
    if not published_data:
        return None

    # calculate time range of data
    model_file_info = PluginStore.instance().get_plugin().model_file_info()
    file_list = [os.path.split(f1)[-1]
                 for dt, dt_list in list(published_data.items())
                 for f1 in dt_list
                 ]
    start_dt, end_dt = model_file_info.get_date_range(file_list, var_dict['frequency'])
    input_date_range = var_dict['date_range']

    # the only valid date range when there is data in the available state is
    # to be appending data, so we only need to check that the start date of
    # the new data is the same as the end date of the previously published
    # data, and that the end date of the new data is after that. No other
    # range of dates is an acceptable, and will result in a critical error for
    # this variable.
    if input_date_range[0] == end_dt and input_date_range[1] > end_dt:
        # if checks pass, then this is an append operation, which
        # will be handled by another filter.
        return None
    if input_date_range[1] == start_dt and input_date_range[0] < start_dt:
        # if checks pass, then this is a prepend operation, which
        # will be handled by another filter.
        return None
    return 'ALREADY_PUBLISHED'


def x_check_state_already_published__mutmut_7(var_dict):
    """
    Use the files to archive and files already archived to
    checker if this archiving operation is attempting to
    publish files for an already published and currently
    avauilable dataset.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this |MIP output variable| required to archive the relevant
        |output netCDF files|.

    Returns
    -------
    : str
        The type of archiving operation required.
    """
    stored_data = var_dict['stored_data']
    try:
        published_data = stored_data['AVAILABLE']
    except KeyError:
        return None
    if published_data:
        return None

    # calculate time range of data
    model_file_info = PluginStore.instance().get_plugin().model_file_info()
    file_list = [os.path.split(f1)[-1]
                 for dt, dt_list in list(published_data.items())
                 for f1 in dt_list
                 ]
    start_dt, end_dt = model_file_info.get_date_range(file_list, var_dict['frequency'])
    input_date_range = var_dict['date_range']

    # the only valid date range when there is data in the available state is
    # to be appending data, so we only need to check that the start date of
    # the new data is the same as the end date of the previously published
    # data, and that the end date of the new data is after that. No other
    # range of dates is an acceptable, and will result in a critical error for
    # this variable.
    if input_date_range[0] == end_dt and input_date_range[1] > end_dt:
        # if checks pass, then this is an append operation, which
        # will be handled by another filter.
        return None
    if input_date_range[1] == start_dt and input_date_range[0] < start_dt:
        # if checks pass, then this is a prepend operation, which
        # will be handled by another filter.
        return None
    return 'ALREADY_PUBLISHED'


def x_check_state_already_published__mutmut_8(var_dict):
    """
    Use the files to archive and files already archived to
    checker if this archiving operation is attempting to
    publish files for an already published and currently
    avauilable dataset.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this |MIP output variable| required to archive the relevant
        |output netCDF files|.

    Returns
    -------
    : str
        The type of archiving operation required.
    """
    stored_data = var_dict['stored_data']
    try:
        published_data = stored_data['AVAILABLE']
    except KeyError:
        return None
    if not published_data:
        return None

    # calculate time range of data
    model_file_info = None
    file_list = [os.path.split(f1)[-1]
                 for dt, dt_list in list(published_data.items())
                 for f1 in dt_list
                 ]
    start_dt, end_dt = model_file_info.get_date_range(file_list, var_dict['frequency'])
    input_date_range = var_dict['date_range']

    # the only valid date range when there is data in the available state is
    # to be appending data, so we only need to check that the start date of
    # the new data is the same as the end date of the previously published
    # data, and that the end date of the new data is after that. No other
    # range of dates is an acceptable, and will result in a critical error for
    # this variable.
    if input_date_range[0] == end_dt and input_date_range[1] > end_dt:
        # if checks pass, then this is an append operation, which
        # will be handled by another filter.
        return None
    if input_date_range[1] == start_dt and input_date_range[0] < start_dt:
        # if checks pass, then this is a prepend operation, which
        # will be handled by another filter.
        return None
    return 'ALREADY_PUBLISHED'


def x_check_state_already_published__mutmut_9(var_dict):
    """
    Use the files to archive and files already archived to
    checker if this archiving operation is attempting to
    publish files for an already published and currently
    avauilable dataset.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this |MIP output variable| required to archive the relevant
        |output netCDF files|.

    Returns
    -------
    : str
        The type of archiving operation required.
    """
    stored_data = var_dict['stored_data']
    try:
        published_data = stored_data['AVAILABLE']
    except KeyError:
        return None
    if not published_data:
        return None

    # calculate time range of data
    model_file_info = PluginStore.instance().get_plugin().model_file_info()
    file_list = None
    start_dt, end_dt = model_file_info.get_date_range(file_list, var_dict['frequency'])
    input_date_range = var_dict['date_range']

    # the only valid date range when there is data in the available state is
    # to be appending data, so we only need to check that the start date of
    # the new data is the same as the end date of the previously published
    # data, and that the end date of the new data is after that. No other
    # range of dates is an acceptable, and will result in a critical error for
    # this variable.
    if input_date_range[0] == end_dt and input_date_range[1] > end_dt:
        # if checks pass, then this is an append operation, which
        # will be handled by another filter.
        return None
    if input_date_range[1] == start_dt and input_date_range[0] < start_dt:
        # if checks pass, then this is a prepend operation, which
        # will be handled by another filter.
        return None
    return 'ALREADY_PUBLISHED'


def x_check_state_already_published__mutmut_10(var_dict):
    """
    Use the files to archive and files already archived to
    checker if this archiving operation is attempting to
    publish files for an already published and currently
    avauilable dataset.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this |MIP output variable| required to archive the relevant
        |output netCDF files|.

    Returns
    -------
    : str
        The type of archiving operation required.
    """
    stored_data = var_dict['stored_data']
    try:
        published_data = stored_data['AVAILABLE']
    except KeyError:
        return None
    if not published_data:
        return None

    # calculate time range of data
    model_file_info = PluginStore.instance().get_plugin().model_file_info()
    file_list = [os.path.split(None)[-1]
                 for dt, dt_list in list(published_data.items())
                 for f1 in dt_list
                 ]
    start_dt, end_dt = model_file_info.get_date_range(file_list, var_dict['frequency'])
    input_date_range = var_dict['date_range']

    # the only valid date range when there is data in the available state is
    # to be appending data, so we only need to check that the start date of
    # the new data is the same as the end date of the previously published
    # data, and that the end date of the new data is after that. No other
    # range of dates is an acceptable, and will result in a critical error for
    # this variable.
    if input_date_range[0] == end_dt and input_date_range[1] > end_dt:
        # if checks pass, then this is an append operation, which
        # will be handled by another filter.
        return None
    if input_date_range[1] == start_dt and input_date_range[0] < start_dt:
        # if checks pass, then this is a prepend operation, which
        # will be handled by another filter.
        return None
    return 'ALREADY_PUBLISHED'


def x_check_state_already_published__mutmut_11(var_dict):
    """
    Use the files to archive and files already archived to
    checker if this archiving operation is attempting to
    publish files for an already published and currently
    avauilable dataset.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this |MIP output variable| required to archive the relevant
        |output netCDF files|.

    Returns
    -------
    : str
        The type of archiving operation required.
    """
    stored_data = var_dict['stored_data']
    try:
        published_data = stored_data['AVAILABLE']
    except KeyError:
        return None
    if not published_data:
        return None

    # calculate time range of data
    model_file_info = PluginStore.instance().get_plugin().model_file_info()
    file_list = [os.path.split(f1)[+1]
                 for dt, dt_list in list(published_data.items())
                 for f1 in dt_list
                 ]
    start_dt, end_dt = model_file_info.get_date_range(file_list, var_dict['frequency'])
    input_date_range = var_dict['date_range']

    # the only valid date range when there is data in the available state is
    # to be appending data, so we only need to check that the start date of
    # the new data is the same as the end date of the previously published
    # data, and that the end date of the new data is after that. No other
    # range of dates is an acceptable, and will result in a critical error for
    # this variable.
    if input_date_range[0] == end_dt and input_date_range[1] > end_dt:
        # if checks pass, then this is an append operation, which
        # will be handled by another filter.
        return None
    if input_date_range[1] == start_dt and input_date_range[0] < start_dt:
        # if checks pass, then this is a prepend operation, which
        # will be handled by another filter.
        return None
    return 'ALREADY_PUBLISHED'


def x_check_state_already_published__mutmut_12(var_dict):
    """
    Use the files to archive and files already archived to
    checker if this archiving operation is attempting to
    publish files for an already published and currently
    avauilable dataset.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this |MIP output variable| required to archive the relevant
        |output netCDF files|.

    Returns
    -------
    : str
        The type of archiving operation required.
    """
    stored_data = var_dict['stored_data']
    try:
        published_data = stored_data['AVAILABLE']
    except KeyError:
        return None
    if not published_data:
        return None

    # calculate time range of data
    model_file_info = PluginStore.instance().get_plugin().model_file_info()
    file_list = [os.path.split(f1)[-2]
                 for dt, dt_list in list(published_data.items())
                 for f1 in dt_list
                 ]
    start_dt, end_dt = model_file_info.get_date_range(file_list, var_dict['frequency'])
    input_date_range = var_dict['date_range']

    # the only valid date range when there is data in the available state is
    # to be appending data, so we only need to check that the start date of
    # the new data is the same as the end date of the previously published
    # data, and that the end date of the new data is after that. No other
    # range of dates is an acceptable, and will result in a critical error for
    # this variable.
    if input_date_range[0] == end_dt and input_date_range[1] > end_dt:
        # if checks pass, then this is an append operation, which
        # will be handled by another filter.
        return None
    if input_date_range[1] == start_dt and input_date_range[0] < start_dt:
        # if checks pass, then this is a prepend operation, which
        # will be handled by another filter.
        return None
    return 'ALREADY_PUBLISHED'


def x_check_state_already_published__mutmut_13(var_dict):
    """
    Use the files to archive and files already archived to
    checker if this archiving operation is attempting to
    publish files for an already published and currently
    avauilable dataset.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this |MIP output variable| required to archive the relevant
        |output netCDF files|.

    Returns
    -------
    : str
        The type of archiving operation required.
    """
    stored_data = var_dict['stored_data']
    try:
        published_data = stored_data['AVAILABLE']
    except KeyError:
        return None
    if not published_data:
        return None

    # calculate time range of data
    model_file_info = PluginStore.instance().get_plugin().model_file_info()
    file_list = [os.path.split(f1)[-1]
                 for dt, dt_list in list(None)
                 for f1 in dt_list
                 ]
    start_dt, end_dt = model_file_info.get_date_range(file_list, var_dict['frequency'])
    input_date_range = var_dict['date_range']

    # the only valid date range when there is data in the available state is
    # to be appending data, so we only need to check that the start date of
    # the new data is the same as the end date of the previously published
    # data, and that the end date of the new data is after that. No other
    # range of dates is an acceptable, and will result in a critical error for
    # this variable.
    if input_date_range[0] == end_dt and input_date_range[1] > end_dt:
        # if checks pass, then this is an append operation, which
        # will be handled by another filter.
        return None
    if input_date_range[1] == start_dt and input_date_range[0] < start_dt:
        # if checks pass, then this is a prepend operation, which
        # will be handled by another filter.
        return None
    return 'ALREADY_PUBLISHED'


def x_check_state_already_published__mutmut_14(var_dict):
    """
    Use the files to archive and files already archived to
    checker if this archiving operation is attempting to
    publish files for an already published and currently
    avauilable dataset.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this |MIP output variable| required to archive the relevant
        |output netCDF files|.

    Returns
    -------
    : str
        The type of archiving operation required.
    """
    stored_data = var_dict['stored_data']
    try:
        published_data = stored_data['AVAILABLE']
    except KeyError:
        return None
    if not published_data:
        return None

    # calculate time range of data
    model_file_info = PluginStore.instance().get_plugin().model_file_info()
    file_list = [os.path.split(f1)[-1]
                 for dt, dt_list in list(published_data.items())
                 for f1 in dt_list
                 ]
    start_dt, end_dt = None
    input_date_range = var_dict['date_range']

    # the only valid date range when there is data in the available state is
    # to be appending data, so we only need to check that the start date of
    # the new data is the same as the end date of the previously published
    # data, and that the end date of the new data is after that. No other
    # range of dates is an acceptable, and will result in a critical error for
    # this variable.
    if input_date_range[0] == end_dt and input_date_range[1] > end_dt:
        # if checks pass, then this is an append operation, which
        # will be handled by another filter.
        return None
    if input_date_range[1] == start_dt and input_date_range[0] < start_dt:
        # if checks pass, then this is a prepend operation, which
        # will be handled by another filter.
        return None
    return 'ALREADY_PUBLISHED'


def x_check_state_already_published__mutmut_15(var_dict):
    """
    Use the files to archive and files already archived to
    checker if this archiving operation is attempting to
    publish files for an already published and currently
    avauilable dataset.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this |MIP output variable| required to archive the relevant
        |output netCDF files|.

    Returns
    -------
    : str
        The type of archiving operation required.
    """
    stored_data = var_dict['stored_data']
    try:
        published_data = stored_data['AVAILABLE']
    except KeyError:
        return None
    if not published_data:
        return None

    # calculate time range of data
    model_file_info = PluginStore.instance().get_plugin().model_file_info()
    file_list = [os.path.split(f1)[-1]
                 for dt, dt_list in list(published_data.items())
                 for f1 in dt_list
                 ]
    start_dt, end_dt = model_file_info.get_date_range(None, var_dict['frequency'])
    input_date_range = var_dict['date_range']

    # the only valid date range when there is data in the available state is
    # to be appending data, so we only need to check that the start date of
    # the new data is the same as the end date of the previously published
    # data, and that the end date of the new data is after that. No other
    # range of dates is an acceptable, and will result in a critical error for
    # this variable.
    if input_date_range[0] == end_dt and input_date_range[1] > end_dt:
        # if checks pass, then this is an append operation, which
        # will be handled by another filter.
        return None
    if input_date_range[1] == start_dt and input_date_range[0] < start_dt:
        # if checks pass, then this is a prepend operation, which
        # will be handled by another filter.
        return None
    return 'ALREADY_PUBLISHED'


def x_check_state_already_published__mutmut_16(var_dict):
    """
    Use the files to archive and files already archived to
    checker if this archiving operation is attempting to
    publish files for an already published and currently
    avauilable dataset.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this |MIP output variable| required to archive the relevant
        |output netCDF files|.

    Returns
    -------
    : str
        The type of archiving operation required.
    """
    stored_data = var_dict['stored_data']
    try:
        published_data = stored_data['AVAILABLE']
    except KeyError:
        return None
    if not published_data:
        return None

    # calculate time range of data
    model_file_info = PluginStore.instance().get_plugin().model_file_info()
    file_list = [os.path.split(f1)[-1]
                 for dt, dt_list in list(published_data.items())
                 for f1 in dt_list
                 ]
    start_dt, end_dt = model_file_info.get_date_range(file_list, None)
    input_date_range = var_dict['date_range']

    # the only valid date range when there is data in the available state is
    # to be appending data, so we only need to check that the start date of
    # the new data is the same as the end date of the previously published
    # data, and that the end date of the new data is after that. No other
    # range of dates is an acceptable, and will result in a critical error for
    # this variable.
    if input_date_range[0] == end_dt and input_date_range[1] > end_dt:
        # if checks pass, then this is an append operation, which
        # will be handled by another filter.
        return None
    if input_date_range[1] == start_dt and input_date_range[0] < start_dt:
        # if checks pass, then this is a prepend operation, which
        # will be handled by another filter.
        return None
    return 'ALREADY_PUBLISHED'


def x_check_state_already_published__mutmut_17(var_dict):
    """
    Use the files to archive and files already archived to
    checker if this archiving operation is attempting to
    publish files for an already published and currently
    avauilable dataset.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this |MIP output variable| required to archive the relevant
        |output netCDF files|.

    Returns
    -------
    : str
        The type of archiving operation required.
    """
    stored_data = var_dict['stored_data']
    try:
        published_data = stored_data['AVAILABLE']
    except KeyError:
        return None
    if not published_data:
        return None

    # calculate time range of data
    model_file_info = PluginStore.instance().get_plugin().model_file_info()
    file_list = [os.path.split(f1)[-1]
                 for dt, dt_list in list(published_data.items())
                 for f1 in dt_list
                 ]
    start_dt, end_dt = model_file_info.get_date_range(var_dict['frequency'])
    input_date_range = var_dict['date_range']

    # the only valid date range when there is data in the available state is
    # to be appending data, so we only need to check that the start date of
    # the new data is the same as the end date of the previously published
    # data, and that the end date of the new data is after that. No other
    # range of dates is an acceptable, and will result in a critical error for
    # this variable.
    if input_date_range[0] == end_dt and input_date_range[1] > end_dt:
        # if checks pass, then this is an append operation, which
        # will be handled by another filter.
        return None
    if input_date_range[1] == start_dt and input_date_range[0] < start_dt:
        # if checks pass, then this is a prepend operation, which
        # will be handled by another filter.
        return None
    return 'ALREADY_PUBLISHED'


def x_check_state_already_published__mutmut_18(var_dict):
    """
    Use the files to archive and files already archived to
    checker if this archiving operation is attempting to
    publish files for an already published and currently
    avauilable dataset.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this |MIP output variable| required to archive the relevant
        |output netCDF files|.

    Returns
    -------
    : str
        The type of archiving operation required.
    """
    stored_data = var_dict['stored_data']
    try:
        published_data = stored_data['AVAILABLE']
    except KeyError:
        return None
    if not published_data:
        return None

    # calculate time range of data
    model_file_info = PluginStore.instance().get_plugin().model_file_info()
    file_list = [os.path.split(f1)[-1]
                 for dt, dt_list in list(published_data.items())
                 for f1 in dt_list
                 ]
    start_dt, end_dt = model_file_info.get_date_range(file_list, )
    input_date_range = var_dict['date_range']

    # the only valid date range when there is data in the available state is
    # to be appending data, so we only need to check that the start date of
    # the new data is the same as the end date of the previously published
    # data, and that the end date of the new data is after that. No other
    # range of dates is an acceptable, and will result in a critical error for
    # this variable.
    if input_date_range[0] == end_dt and input_date_range[1] > end_dt:
        # if checks pass, then this is an append operation, which
        # will be handled by another filter.
        return None
    if input_date_range[1] == start_dt and input_date_range[0] < start_dt:
        # if checks pass, then this is a prepend operation, which
        # will be handled by another filter.
        return None
    return 'ALREADY_PUBLISHED'


def x_check_state_already_published__mutmut_19(var_dict):
    """
    Use the files to archive and files already archived to
    checker if this archiving operation is attempting to
    publish files for an already published and currently
    avauilable dataset.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this |MIP output variable| required to archive the relevant
        |output netCDF files|.

    Returns
    -------
    : str
        The type of archiving operation required.
    """
    stored_data = var_dict['stored_data']
    try:
        published_data = stored_data['AVAILABLE']
    except KeyError:
        return None
    if not published_data:
        return None

    # calculate time range of data
    model_file_info = PluginStore.instance().get_plugin().model_file_info()
    file_list = [os.path.split(f1)[-1]
                 for dt, dt_list in list(published_data.items())
                 for f1 in dt_list
                 ]
    start_dt, end_dt = model_file_info.get_date_range(file_list, var_dict['XXfrequencyXX'])
    input_date_range = var_dict['date_range']

    # the only valid date range when there is data in the available state is
    # to be appending data, so we only need to check that the start date of
    # the new data is the same as the end date of the previously published
    # data, and that the end date of the new data is after that. No other
    # range of dates is an acceptable, and will result in a critical error for
    # this variable.
    if input_date_range[0] == end_dt and input_date_range[1] > end_dt:
        # if checks pass, then this is an append operation, which
        # will be handled by another filter.
        return None
    if input_date_range[1] == start_dt and input_date_range[0] < start_dt:
        # if checks pass, then this is a prepend operation, which
        # will be handled by another filter.
        return None
    return 'ALREADY_PUBLISHED'


def x_check_state_already_published__mutmut_20(var_dict):
    """
    Use the files to archive and files already archived to
    checker if this archiving operation is attempting to
    publish files for an already published and currently
    avauilable dataset.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this |MIP output variable| required to archive the relevant
        |output netCDF files|.

    Returns
    -------
    : str
        The type of archiving operation required.
    """
    stored_data = var_dict['stored_data']
    try:
        published_data = stored_data['AVAILABLE']
    except KeyError:
        return None
    if not published_data:
        return None

    # calculate time range of data
    model_file_info = PluginStore.instance().get_plugin().model_file_info()
    file_list = [os.path.split(f1)[-1]
                 for dt, dt_list in list(published_data.items())
                 for f1 in dt_list
                 ]
    start_dt, end_dt = model_file_info.get_date_range(file_list, var_dict['FREQUENCY'])
    input_date_range = var_dict['date_range']

    # the only valid date range when there is data in the available state is
    # to be appending data, so we only need to check that the start date of
    # the new data is the same as the end date of the previously published
    # data, and that the end date of the new data is after that. No other
    # range of dates is an acceptable, and will result in a critical error for
    # this variable.
    if input_date_range[0] == end_dt and input_date_range[1] > end_dt:
        # if checks pass, then this is an append operation, which
        # will be handled by another filter.
        return None
    if input_date_range[1] == start_dt and input_date_range[0] < start_dt:
        # if checks pass, then this is a prepend operation, which
        # will be handled by another filter.
        return None
    return 'ALREADY_PUBLISHED'


def x_check_state_already_published__mutmut_21(var_dict):
    """
    Use the files to archive and files already archived to
    checker if this archiving operation is attempting to
    publish files for an already published and currently
    avauilable dataset.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this |MIP output variable| required to archive the relevant
        |output netCDF files|.

    Returns
    -------
    : str
        The type of archiving operation required.
    """
    stored_data = var_dict['stored_data']
    try:
        published_data = stored_data['AVAILABLE']
    except KeyError:
        return None
    if not published_data:
        return None

    # calculate time range of data
    model_file_info = PluginStore.instance().get_plugin().model_file_info()
    file_list = [os.path.split(f1)[-1]
                 for dt, dt_list in list(published_data.items())
                 for f1 in dt_list
                 ]
    start_dt, end_dt = model_file_info.get_date_range(file_list, var_dict['frequency'])
    input_date_range = None

    # the only valid date range when there is data in the available state is
    # to be appending data, so we only need to check that the start date of
    # the new data is the same as the end date of the previously published
    # data, and that the end date of the new data is after that. No other
    # range of dates is an acceptable, and will result in a critical error for
    # this variable.
    if input_date_range[0] == end_dt and input_date_range[1] > end_dt:
        # if checks pass, then this is an append operation, which
        # will be handled by another filter.
        return None
    if input_date_range[1] == start_dt and input_date_range[0] < start_dt:
        # if checks pass, then this is a prepend operation, which
        # will be handled by another filter.
        return None
    return 'ALREADY_PUBLISHED'


def x_check_state_already_published__mutmut_22(var_dict):
    """
    Use the files to archive and files already archived to
    checker if this archiving operation is attempting to
    publish files for an already published and currently
    avauilable dataset.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this |MIP output variable| required to archive the relevant
        |output netCDF files|.

    Returns
    -------
    : str
        The type of archiving operation required.
    """
    stored_data = var_dict['stored_data']
    try:
        published_data = stored_data['AVAILABLE']
    except KeyError:
        return None
    if not published_data:
        return None

    # calculate time range of data
    model_file_info = PluginStore.instance().get_plugin().model_file_info()
    file_list = [os.path.split(f1)[-1]
                 for dt, dt_list in list(published_data.items())
                 for f1 in dt_list
                 ]
    start_dt, end_dt = model_file_info.get_date_range(file_list, var_dict['frequency'])
    input_date_range = var_dict['XXdate_rangeXX']

    # the only valid date range when there is data in the available state is
    # to be appending data, so we only need to check that the start date of
    # the new data is the same as the end date of the previously published
    # data, and that the end date of the new data is after that. No other
    # range of dates is an acceptable, and will result in a critical error for
    # this variable.
    if input_date_range[0] == end_dt and input_date_range[1] > end_dt:
        # if checks pass, then this is an append operation, which
        # will be handled by another filter.
        return None
    if input_date_range[1] == start_dt and input_date_range[0] < start_dt:
        # if checks pass, then this is a prepend operation, which
        # will be handled by another filter.
        return None
    return 'ALREADY_PUBLISHED'


def x_check_state_already_published__mutmut_23(var_dict):
    """
    Use the files to archive and files already archived to
    checker if this archiving operation is attempting to
    publish files for an already published and currently
    avauilable dataset.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this |MIP output variable| required to archive the relevant
        |output netCDF files|.

    Returns
    -------
    : str
        The type of archiving operation required.
    """
    stored_data = var_dict['stored_data']
    try:
        published_data = stored_data['AVAILABLE']
    except KeyError:
        return None
    if not published_data:
        return None

    # calculate time range of data
    model_file_info = PluginStore.instance().get_plugin().model_file_info()
    file_list = [os.path.split(f1)[-1]
                 for dt, dt_list in list(published_data.items())
                 for f1 in dt_list
                 ]
    start_dt, end_dt = model_file_info.get_date_range(file_list, var_dict['frequency'])
    input_date_range = var_dict['DATE_RANGE']

    # the only valid date range when there is data in the available state is
    # to be appending data, so we only need to check that the start date of
    # the new data is the same as the end date of the previously published
    # data, and that the end date of the new data is after that. No other
    # range of dates is an acceptable, and will result in a critical error for
    # this variable.
    if input_date_range[0] == end_dt and input_date_range[1] > end_dt:
        # if checks pass, then this is an append operation, which
        # will be handled by another filter.
        return None
    if input_date_range[1] == start_dt and input_date_range[0] < start_dt:
        # if checks pass, then this is a prepend operation, which
        # will be handled by another filter.
        return None
    return 'ALREADY_PUBLISHED'


def x_check_state_already_published__mutmut_24(var_dict):
    """
    Use the files to archive and files already archived to
    checker if this archiving operation is attempting to
    publish files for an already published and currently
    avauilable dataset.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this |MIP output variable| required to archive the relevant
        |output netCDF files|.

    Returns
    -------
    : str
        The type of archiving operation required.
    """
    stored_data = var_dict['stored_data']
    try:
        published_data = stored_data['AVAILABLE']
    except KeyError:
        return None
    if not published_data:
        return None

    # calculate time range of data
    model_file_info = PluginStore.instance().get_plugin().model_file_info()
    file_list = [os.path.split(f1)[-1]
                 for dt, dt_list in list(published_data.items())
                 for f1 in dt_list
                 ]
    start_dt, end_dt = model_file_info.get_date_range(file_list, var_dict['frequency'])
    input_date_range = var_dict['date_range']

    # the only valid date range when there is data in the available state is
    # to be appending data, so we only need to check that the start date of
    # the new data is the same as the end date of the previously published
    # data, and that the end date of the new data is after that. No other
    # range of dates is an acceptable, and will result in a critical error for
    # this variable.
    if input_date_range[0] == end_dt or input_date_range[1] > end_dt:
        # if checks pass, then this is an append operation, which
        # will be handled by another filter.
        return None
    if input_date_range[1] == start_dt and input_date_range[0] < start_dt:
        # if checks pass, then this is a prepend operation, which
        # will be handled by another filter.
        return None
    return 'ALREADY_PUBLISHED'


def x_check_state_already_published__mutmut_25(var_dict):
    """
    Use the files to archive and files already archived to
    checker if this archiving operation is attempting to
    publish files for an already published and currently
    avauilable dataset.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this |MIP output variable| required to archive the relevant
        |output netCDF files|.

    Returns
    -------
    : str
        The type of archiving operation required.
    """
    stored_data = var_dict['stored_data']
    try:
        published_data = stored_data['AVAILABLE']
    except KeyError:
        return None
    if not published_data:
        return None

    # calculate time range of data
    model_file_info = PluginStore.instance().get_plugin().model_file_info()
    file_list = [os.path.split(f1)[-1]
                 for dt, dt_list in list(published_data.items())
                 for f1 in dt_list
                 ]
    start_dt, end_dt = model_file_info.get_date_range(file_list, var_dict['frequency'])
    input_date_range = var_dict['date_range']

    # the only valid date range when there is data in the available state is
    # to be appending data, so we only need to check that the start date of
    # the new data is the same as the end date of the previously published
    # data, and that the end date of the new data is after that. No other
    # range of dates is an acceptable, and will result in a critical error for
    # this variable.
    if input_date_range[1] == end_dt and input_date_range[1] > end_dt:
        # if checks pass, then this is an append operation, which
        # will be handled by another filter.
        return None
    if input_date_range[1] == start_dt and input_date_range[0] < start_dt:
        # if checks pass, then this is a prepend operation, which
        # will be handled by another filter.
        return None
    return 'ALREADY_PUBLISHED'


def x_check_state_already_published__mutmut_26(var_dict):
    """
    Use the files to archive and files already archived to
    checker if this archiving operation is attempting to
    publish files for an already published and currently
    avauilable dataset.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this |MIP output variable| required to archive the relevant
        |output netCDF files|.

    Returns
    -------
    : str
        The type of archiving operation required.
    """
    stored_data = var_dict['stored_data']
    try:
        published_data = stored_data['AVAILABLE']
    except KeyError:
        return None
    if not published_data:
        return None

    # calculate time range of data
    model_file_info = PluginStore.instance().get_plugin().model_file_info()
    file_list = [os.path.split(f1)[-1]
                 for dt, dt_list in list(published_data.items())
                 for f1 in dt_list
                 ]
    start_dt, end_dt = model_file_info.get_date_range(file_list, var_dict['frequency'])
    input_date_range = var_dict['date_range']

    # the only valid date range when there is data in the available state is
    # to be appending data, so we only need to check that the start date of
    # the new data is the same as the end date of the previously published
    # data, and that the end date of the new data is after that. No other
    # range of dates is an acceptable, and will result in a critical error for
    # this variable.
    if input_date_range[0] != end_dt and input_date_range[1] > end_dt:
        # if checks pass, then this is an append operation, which
        # will be handled by another filter.
        return None
    if input_date_range[1] == start_dt and input_date_range[0] < start_dt:
        # if checks pass, then this is a prepend operation, which
        # will be handled by another filter.
        return None
    return 'ALREADY_PUBLISHED'


def x_check_state_already_published__mutmut_27(var_dict):
    """
    Use the files to archive and files already archived to
    checker if this archiving operation is attempting to
    publish files for an already published and currently
    avauilable dataset.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this |MIP output variable| required to archive the relevant
        |output netCDF files|.

    Returns
    -------
    : str
        The type of archiving operation required.
    """
    stored_data = var_dict['stored_data']
    try:
        published_data = stored_data['AVAILABLE']
    except KeyError:
        return None
    if not published_data:
        return None

    # calculate time range of data
    model_file_info = PluginStore.instance().get_plugin().model_file_info()
    file_list = [os.path.split(f1)[-1]
                 for dt, dt_list in list(published_data.items())
                 for f1 in dt_list
                 ]
    start_dt, end_dt = model_file_info.get_date_range(file_list, var_dict['frequency'])
    input_date_range = var_dict['date_range']

    # the only valid date range when there is data in the available state is
    # to be appending data, so we only need to check that the start date of
    # the new data is the same as the end date of the previously published
    # data, and that the end date of the new data is after that. No other
    # range of dates is an acceptable, and will result in a critical error for
    # this variable.
    if input_date_range[0] == end_dt and input_date_range[2] > end_dt:
        # if checks pass, then this is an append operation, which
        # will be handled by another filter.
        return None
    if input_date_range[1] == start_dt and input_date_range[0] < start_dt:
        # if checks pass, then this is a prepend operation, which
        # will be handled by another filter.
        return None
    return 'ALREADY_PUBLISHED'


def x_check_state_already_published__mutmut_28(var_dict):
    """
    Use the files to archive and files already archived to
    checker if this archiving operation is attempting to
    publish files for an already published and currently
    avauilable dataset.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this |MIP output variable| required to archive the relevant
        |output netCDF files|.

    Returns
    -------
    : str
        The type of archiving operation required.
    """
    stored_data = var_dict['stored_data']
    try:
        published_data = stored_data['AVAILABLE']
    except KeyError:
        return None
    if not published_data:
        return None

    # calculate time range of data
    model_file_info = PluginStore.instance().get_plugin().model_file_info()
    file_list = [os.path.split(f1)[-1]
                 for dt, dt_list in list(published_data.items())
                 for f1 in dt_list
                 ]
    start_dt, end_dt = model_file_info.get_date_range(file_list, var_dict['frequency'])
    input_date_range = var_dict['date_range']

    # the only valid date range when there is data in the available state is
    # to be appending data, so we only need to check that the start date of
    # the new data is the same as the end date of the previously published
    # data, and that the end date of the new data is after that. No other
    # range of dates is an acceptable, and will result in a critical error for
    # this variable.
    if input_date_range[0] == end_dt and input_date_range[1] >= end_dt:
        # if checks pass, then this is an append operation, which
        # will be handled by another filter.
        return None
    if input_date_range[1] == start_dt and input_date_range[0] < start_dt:
        # if checks pass, then this is a prepend operation, which
        # will be handled by another filter.
        return None
    return 'ALREADY_PUBLISHED'


def x_check_state_already_published__mutmut_29(var_dict):
    """
    Use the files to archive and files already archived to
    checker if this archiving operation is attempting to
    publish files for an already published and currently
    avauilable dataset.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this |MIP output variable| required to archive the relevant
        |output netCDF files|.

    Returns
    -------
    : str
        The type of archiving operation required.
    """
    stored_data = var_dict['stored_data']
    try:
        published_data = stored_data['AVAILABLE']
    except KeyError:
        return None
    if not published_data:
        return None

    # calculate time range of data
    model_file_info = PluginStore.instance().get_plugin().model_file_info()
    file_list = [os.path.split(f1)[-1]
                 for dt, dt_list in list(published_data.items())
                 for f1 in dt_list
                 ]
    start_dt, end_dt = model_file_info.get_date_range(file_list, var_dict['frequency'])
    input_date_range = var_dict['date_range']

    # the only valid date range when there is data in the available state is
    # to be appending data, so we only need to check that the start date of
    # the new data is the same as the end date of the previously published
    # data, and that the end date of the new data is after that. No other
    # range of dates is an acceptable, and will result in a critical error for
    # this variable.
    if input_date_range[0] == end_dt and input_date_range[1] > end_dt:
        # if checks pass, then this is an append operation, which
        # will be handled by another filter.
        return None
    if input_date_range[1] == start_dt or input_date_range[0] < start_dt:
        # if checks pass, then this is a prepend operation, which
        # will be handled by another filter.
        return None
    return 'ALREADY_PUBLISHED'


def x_check_state_already_published__mutmut_30(var_dict):
    """
    Use the files to archive and files already archived to
    checker if this archiving operation is attempting to
    publish files for an already published and currently
    avauilable dataset.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this |MIP output variable| required to archive the relevant
        |output netCDF files|.

    Returns
    -------
    : str
        The type of archiving operation required.
    """
    stored_data = var_dict['stored_data']
    try:
        published_data = stored_data['AVAILABLE']
    except KeyError:
        return None
    if not published_data:
        return None

    # calculate time range of data
    model_file_info = PluginStore.instance().get_plugin().model_file_info()
    file_list = [os.path.split(f1)[-1]
                 for dt, dt_list in list(published_data.items())
                 for f1 in dt_list
                 ]
    start_dt, end_dt = model_file_info.get_date_range(file_list, var_dict['frequency'])
    input_date_range = var_dict['date_range']

    # the only valid date range when there is data in the available state is
    # to be appending data, so we only need to check that the start date of
    # the new data is the same as the end date of the previously published
    # data, and that the end date of the new data is after that. No other
    # range of dates is an acceptable, and will result in a critical error for
    # this variable.
    if input_date_range[0] == end_dt and input_date_range[1] > end_dt:
        # if checks pass, then this is an append operation, which
        # will be handled by another filter.
        return None
    if input_date_range[2] == start_dt and input_date_range[0] < start_dt:
        # if checks pass, then this is a prepend operation, which
        # will be handled by another filter.
        return None
    return 'ALREADY_PUBLISHED'


def x_check_state_already_published__mutmut_31(var_dict):
    """
    Use the files to archive and files already archived to
    checker if this archiving operation is attempting to
    publish files for an already published and currently
    avauilable dataset.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this |MIP output variable| required to archive the relevant
        |output netCDF files|.

    Returns
    -------
    : str
        The type of archiving operation required.
    """
    stored_data = var_dict['stored_data']
    try:
        published_data = stored_data['AVAILABLE']
    except KeyError:
        return None
    if not published_data:
        return None

    # calculate time range of data
    model_file_info = PluginStore.instance().get_plugin().model_file_info()
    file_list = [os.path.split(f1)[-1]
                 for dt, dt_list in list(published_data.items())
                 for f1 in dt_list
                 ]
    start_dt, end_dt = model_file_info.get_date_range(file_list, var_dict['frequency'])
    input_date_range = var_dict['date_range']

    # the only valid date range when there is data in the available state is
    # to be appending data, so we only need to check that the start date of
    # the new data is the same as the end date of the previously published
    # data, and that the end date of the new data is after that. No other
    # range of dates is an acceptable, and will result in a critical error for
    # this variable.
    if input_date_range[0] == end_dt and input_date_range[1] > end_dt:
        # if checks pass, then this is an append operation, which
        # will be handled by another filter.
        return None
    if input_date_range[1] != start_dt and input_date_range[0] < start_dt:
        # if checks pass, then this is a prepend operation, which
        # will be handled by another filter.
        return None
    return 'ALREADY_PUBLISHED'


def x_check_state_already_published__mutmut_32(var_dict):
    """
    Use the files to archive and files already archived to
    checker if this archiving operation is attempting to
    publish files for an already published and currently
    avauilable dataset.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this |MIP output variable| required to archive the relevant
        |output netCDF files|.

    Returns
    -------
    : str
        The type of archiving operation required.
    """
    stored_data = var_dict['stored_data']
    try:
        published_data = stored_data['AVAILABLE']
    except KeyError:
        return None
    if not published_data:
        return None

    # calculate time range of data
    model_file_info = PluginStore.instance().get_plugin().model_file_info()
    file_list = [os.path.split(f1)[-1]
                 for dt, dt_list in list(published_data.items())
                 for f1 in dt_list
                 ]
    start_dt, end_dt = model_file_info.get_date_range(file_list, var_dict['frequency'])
    input_date_range = var_dict['date_range']

    # the only valid date range when there is data in the available state is
    # to be appending data, so we only need to check that the start date of
    # the new data is the same as the end date of the previously published
    # data, and that the end date of the new data is after that. No other
    # range of dates is an acceptable, and will result in a critical error for
    # this variable.
    if input_date_range[0] == end_dt and input_date_range[1] > end_dt:
        # if checks pass, then this is an append operation, which
        # will be handled by another filter.
        return None
    if input_date_range[1] == start_dt and input_date_range[1] < start_dt:
        # if checks pass, then this is a prepend operation, which
        # will be handled by another filter.
        return None
    return 'ALREADY_PUBLISHED'


def x_check_state_already_published__mutmut_33(var_dict):
    """
    Use the files to archive and files already archived to
    checker if this archiving operation is attempting to
    publish files for an already published and currently
    avauilable dataset.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this |MIP output variable| required to archive the relevant
        |output netCDF files|.

    Returns
    -------
    : str
        The type of archiving operation required.
    """
    stored_data = var_dict['stored_data']
    try:
        published_data = stored_data['AVAILABLE']
    except KeyError:
        return None
    if not published_data:
        return None

    # calculate time range of data
    model_file_info = PluginStore.instance().get_plugin().model_file_info()
    file_list = [os.path.split(f1)[-1]
                 for dt, dt_list in list(published_data.items())
                 for f1 in dt_list
                 ]
    start_dt, end_dt = model_file_info.get_date_range(file_list, var_dict['frequency'])
    input_date_range = var_dict['date_range']

    # the only valid date range when there is data in the available state is
    # to be appending data, so we only need to check that the start date of
    # the new data is the same as the end date of the previously published
    # data, and that the end date of the new data is after that. No other
    # range of dates is an acceptable, and will result in a critical error for
    # this variable.
    if input_date_range[0] == end_dt and input_date_range[1] > end_dt:
        # if checks pass, then this is an append operation, which
        # will be handled by another filter.
        return None
    if input_date_range[1] == start_dt and input_date_range[0] <= start_dt:
        # if checks pass, then this is a prepend operation, which
        # will be handled by another filter.
        return None
    return 'ALREADY_PUBLISHED'


def x_check_state_already_published__mutmut_34(var_dict):
    """
    Use the files to archive and files already archived to
    checker if this archiving operation is attempting to
    publish files for an already published and currently
    avauilable dataset.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this |MIP output variable| required to archive the relevant
        |output netCDF files|.

    Returns
    -------
    : str
        The type of archiving operation required.
    """
    stored_data = var_dict['stored_data']
    try:
        published_data = stored_data['AVAILABLE']
    except KeyError:
        return None
    if not published_data:
        return None

    # calculate time range of data
    model_file_info = PluginStore.instance().get_plugin().model_file_info()
    file_list = [os.path.split(f1)[-1]
                 for dt, dt_list in list(published_data.items())
                 for f1 in dt_list
                 ]
    start_dt, end_dt = model_file_info.get_date_range(file_list, var_dict['frequency'])
    input_date_range = var_dict['date_range']

    # the only valid date range when there is data in the available state is
    # to be appending data, so we only need to check that the start date of
    # the new data is the same as the end date of the previously published
    # data, and that the end date of the new data is after that. No other
    # range of dates is an acceptable, and will result in a critical error for
    # this variable.
    if input_date_range[0] == end_dt and input_date_range[1] > end_dt:
        # if checks pass, then this is an append operation, which
        # will be handled by another filter.
        return None
    if input_date_range[1] == start_dt and input_date_range[0] < start_dt:
        # if checks pass, then this is a prepend operation, which
        # will be handled by another filter.
        return None
    return 'XXALREADY_PUBLISHEDXX'


def x_check_state_already_published__mutmut_35(var_dict):
    """
    Use the files to archive and files already archived to
    checker if this archiving operation is attempting to
    publish files for an already published and currently
    avauilable dataset.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this |MIP output variable| required to archive the relevant
        |output netCDF files|.

    Returns
    -------
    : str
        The type of archiving operation required.
    """
    stored_data = var_dict['stored_data']
    try:
        published_data = stored_data['AVAILABLE']
    except KeyError:
        return None
    if not published_data:
        return None

    # calculate time range of data
    model_file_info = PluginStore.instance().get_plugin().model_file_info()
    file_list = [os.path.split(f1)[-1]
                 for dt, dt_list in list(published_data.items())
                 for f1 in dt_list
                 ]
    start_dt, end_dt = model_file_info.get_date_range(file_list, var_dict['frequency'])
    input_date_range = var_dict['date_range']

    # the only valid date range when there is data in the available state is
    # to be appending data, so we only need to check that the start date of
    # the new data is the same as the end date of the previously published
    # data, and that the end date of the new data is after that. No other
    # range of dates is an acceptable, and will result in a critical error for
    # this variable.
    if input_date_range[0] == end_dt and input_date_range[1] > end_dt:
        # if checks pass, then this is an append operation, which
        # will be handled by another filter.
        return None
    if input_date_range[1] == start_dt and input_date_range[0] < start_dt:
        # if checks pass, then this is a prepend operation, which
        # will be handled by another filter.
        return None
    return 'already_published'

x_check_state_already_published__mutmut_mutants : ClassVar[MutantDict] = {
'x_check_state_already_published__mutmut_1': x_check_state_already_published__mutmut_1, 
    'x_check_state_already_published__mutmut_2': x_check_state_already_published__mutmut_2, 
    'x_check_state_already_published__mutmut_3': x_check_state_already_published__mutmut_3, 
    'x_check_state_already_published__mutmut_4': x_check_state_already_published__mutmut_4, 
    'x_check_state_already_published__mutmut_5': x_check_state_already_published__mutmut_5, 
    'x_check_state_already_published__mutmut_6': x_check_state_already_published__mutmut_6, 
    'x_check_state_already_published__mutmut_7': x_check_state_already_published__mutmut_7, 
    'x_check_state_already_published__mutmut_8': x_check_state_already_published__mutmut_8, 
    'x_check_state_already_published__mutmut_9': x_check_state_already_published__mutmut_9, 
    'x_check_state_already_published__mutmut_10': x_check_state_already_published__mutmut_10, 
    'x_check_state_already_published__mutmut_11': x_check_state_already_published__mutmut_11, 
    'x_check_state_already_published__mutmut_12': x_check_state_already_published__mutmut_12, 
    'x_check_state_already_published__mutmut_13': x_check_state_already_published__mutmut_13, 
    'x_check_state_already_published__mutmut_14': x_check_state_already_published__mutmut_14, 
    'x_check_state_already_published__mutmut_15': x_check_state_already_published__mutmut_15, 
    'x_check_state_already_published__mutmut_16': x_check_state_already_published__mutmut_16, 
    'x_check_state_already_published__mutmut_17': x_check_state_already_published__mutmut_17, 
    'x_check_state_already_published__mutmut_18': x_check_state_already_published__mutmut_18, 
    'x_check_state_already_published__mutmut_19': x_check_state_already_published__mutmut_19, 
    'x_check_state_already_published__mutmut_20': x_check_state_already_published__mutmut_20, 
    'x_check_state_already_published__mutmut_21': x_check_state_already_published__mutmut_21, 
    'x_check_state_already_published__mutmut_22': x_check_state_already_published__mutmut_22, 
    'x_check_state_already_published__mutmut_23': x_check_state_already_published__mutmut_23, 
    'x_check_state_already_published__mutmut_24': x_check_state_already_published__mutmut_24, 
    'x_check_state_already_published__mutmut_25': x_check_state_already_published__mutmut_25, 
    'x_check_state_already_published__mutmut_26': x_check_state_already_published__mutmut_26, 
    'x_check_state_already_published__mutmut_27': x_check_state_already_published__mutmut_27, 
    'x_check_state_already_published__mutmut_28': x_check_state_already_published__mutmut_28, 
    'x_check_state_already_published__mutmut_29': x_check_state_already_published__mutmut_29, 
    'x_check_state_already_published__mutmut_30': x_check_state_already_published__mutmut_30, 
    'x_check_state_already_published__mutmut_31': x_check_state_already_published__mutmut_31, 
    'x_check_state_already_published__mutmut_32': x_check_state_already_published__mutmut_32, 
    'x_check_state_already_published__mutmut_33': x_check_state_already_published__mutmut_33, 
    'x_check_state_already_published__mutmut_34': x_check_state_already_published__mutmut_34, 
    'x_check_state_already_published__mutmut_35': x_check_state_already_published__mutmut_35
}

def check_state_already_published(*args, **kwargs):
    result = _mutmut_trampoline(x_check_state_already_published__mutmut_orig, x_check_state_already_published__mutmut_mutants, args, kwargs)
    return result 

check_state_already_published.__signature__ = _mutmut_signature(x_check_state_already_published__mutmut_orig)
x_check_state_already_published__mutmut_orig.__name__ = 'x_check_state_already_published'


def x_check_state_extending_embargoed__mutmut_orig(var_dict):
    """
    Use the files to archive and files already archived to
    checker whether appending/prepending to embargoed data
    is required.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this |MIP output variable| required to archive the relevant
        |output netCDF files|.

    Returns
    -------
    : str
        The type of archiving operation required.
    """
    stored_data = var_dict['stored_data']
    try:
        unpublished_data = stored_data['EMBARGOED']
    except KeyError:
        return None
    if not unpublished_data:
        return None

    return _calculate_extending_state(var_dict, unpublished_data)


def x_check_state_extending_embargoed__mutmut_1(var_dict):
    """
    Use the files to archive and files already archived to
    checker whether appending/prepending to embargoed data
    is required.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this |MIP output variable| required to archive the relevant
        |output netCDF files|.

    Returns
    -------
    : str
        The type of archiving operation required.
    """
    stored_data = None
    try:
        unpublished_data = stored_data['EMBARGOED']
    except KeyError:
        return None
    if not unpublished_data:
        return None

    return _calculate_extending_state(var_dict, unpublished_data)


def x_check_state_extending_embargoed__mutmut_2(var_dict):
    """
    Use the files to archive and files already archived to
    checker whether appending/prepending to embargoed data
    is required.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this |MIP output variable| required to archive the relevant
        |output netCDF files|.

    Returns
    -------
    : str
        The type of archiving operation required.
    """
    stored_data = var_dict['XXstored_dataXX']
    try:
        unpublished_data = stored_data['EMBARGOED']
    except KeyError:
        return None
    if not unpublished_data:
        return None

    return _calculate_extending_state(var_dict, unpublished_data)


def x_check_state_extending_embargoed__mutmut_3(var_dict):
    """
    Use the files to archive and files already archived to
    checker whether appending/prepending to embargoed data
    is required.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this |MIP output variable| required to archive the relevant
        |output netCDF files|.

    Returns
    -------
    : str
        The type of archiving operation required.
    """
    stored_data = var_dict['STORED_DATA']
    try:
        unpublished_data = stored_data['EMBARGOED']
    except KeyError:
        return None
    if not unpublished_data:
        return None

    return _calculate_extending_state(var_dict, unpublished_data)


def x_check_state_extending_embargoed__mutmut_4(var_dict):
    """
    Use the files to archive and files already archived to
    checker whether appending/prepending to embargoed data
    is required.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this |MIP output variable| required to archive the relevant
        |output netCDF files|.

    Returns
    -------
    : str
        The type of archiving operation required.
    """
    stored_data = var_dict['stored_data']
    try:
        unpublished_data = None
    except KeyError:
        return None
    if not unpublished_data:
        return None

    return _calculate_extending_state(var_dict, unpublished_data)


def x_check_state_extending_embargoed__mutmut_5(var_dict):
    """
    Use the files to archive and files already archived to
    checker whether appending/prepending to embargoed data
    is required.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this |MIP output variable| required to archive the relevant
        |output netCDF files|.

    Returns
    -------
    : str
        The type of archiving operation required.
    """
    stored_data = var_dict['stored_data']
    try:
        unpublished_data = stored_data['XXEMBARGOEDXX']
    except KeyError:
        return None
    if not unpublished_data:
        return None

    return _calculate_extending_state(var_dict, unpublished_data)


def x_check_state_extending_embargoed__mutmut_6(var_dict):
    """
    Use the files to archive and files already archived to
    checker whether appending/prepending to embargoed data
    is required.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this |MIP output variable| required to archive the relevant
        |output netCDF files|.

    Returns
    -------
    : str
        The type of archiving operation required.
    """
    stored_data = var_dict['stored_data']
    try:
        unpublished_data = stored_data['embargoed']
    except KeyError:
        return None
    if not unpublished_data:
        return None

    return _calculate_extending_state(var_dict, unpublished_data)


def x_check_state_extending_embargoed__mutmut_7(var_dict):
    """
    Use the files to archive and files already archived to
    checker whether appending/prepending to embargoed data
    is required.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this |MIP output variable| required to archive the relevant
        |output netCDF files|.

    Returns
    -------
    : str
        The type of archiving operation required.
    """
    stored_data = var_dict['stored_data']
    try:
        unpublished_data = stored_data['EMBARGOED']
    except KeyError:
        return None
    if unpublished_data:
        return None

    return _calculate_extending_state(var_dict, unpublished_data)


def x_check_state_extending_embargoed__mutmut_8(var_dict):
    """
    Use the files to archive and files already archived to
    checker whether appending/prepending to embargoed data
    is required.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this |MIP output variable| required to archive the relevant
        |output netCDF files|.

    Returns
    -------
    : str
        The type of archiving operation required.
    """
    stored_data = var_dict['stored_data']
    try:
        unpublished_data = stored_data['EMBARGOED']
    except KeyError:
        return None
    if not unpublished_data:
        return None

    return _calculate_extending_state(None, unpublished_data)


def x_check_state_extending_embargoed__mutmut_9(var_dict):
    """
    Use the files to archive and files already archived to
    checker whether appending/prepending to embargoed data
    is required.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this |MIP output variable| required to archive the relevant
        |output netCDF files|.

    Returns
    -------
    : str
        The type of archiving operation required.
    """
    stored_data = var_dict['stored_data']
    try:
        unpublished_data = stored_data['EMBARGOED']
    except KeyError:
        return None
    if not unpublished_data:
        return None

    return _calculate_extending_state(var_dict, None)


def x_check_state_extending_embargoed__mutmut_10(var_dict):
    """
    Use the files to archive and files already archived to
    checker whether appending/prepending to embargoed data
    is required.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this |MIP output variable| required to archive the relevant
        |output netCDF files|.

    Returns
    -------
    : str
        The type of archiving operation required.
    """
    stored_data = var_dict['stored_data']
    try:
        unpublished_data = stored_data['EMBARGOED']
    except KeyError:
        return None
    if not unpublished_data:
        return None

    return _calculate_extending_state(unpublished_data)


def x_check_state_extending_embargoed__mutmut_11(var_dict):
    """
    Use the files to archive and files already archived to
    checker whether appending/prepending to embargoed data
    is required.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this |MIP output variable| required to archive the relevant
        |output netCDF files|.

    Returns
    -------
    : str
        The type of archiving operation required.
    """
    stored_data = var_dict['stored_data']
    try:
        unpublished_data = stored_data['EMBARGOED']
    except KeyError:
        return None
    if not unpublished_data:
        return None

    return _calculate_extending_state(var_dict, )

x_check_state_extending_embargoed__mutmut_mutants : ClassVar[MutantDict] = {
'x_check_state_extending_embargoed__mutmut_1': x_check_state_extending_embargoed__mutmut_1, 
    'x_check_state_extending_embargoed__mutmut_2': x_check_state_extending_embargoed__mutmut_2, 
    'x_check_state_extending_embargoed__mutmut_3': x_check_state_extending_embargoed__mutmut_3, 
    'x_check_state_extending_embargoed__mutmut_4': x_check_state_extending_embargoed__mutmut_4, 
    'x_check_state_extending_embargoed__mutmut_5': x_check_state_extending_embargoed__mutmut_5, 
    'x_check_state_extending_embargoed__mutmut_6': x_check_state_extending_embargoed__mutmut_6, 
    'x_check_state_extending_embargoed__mutmut_7': x_check_state_extending_embargoed__mutmut_7, 
    'x_check_state_extending_embargoed__mutmut_8': x_check_state_extending_embargoed__mutmut_8, 
    'x_check_state_extending_embargoed__mutmut_9': x_check_state_extending_embargoed__mutmut_9, 
    'x_check_state_extending_embargoed__mutmut_10': x_check_state_extending_embargoed__mutmut_10, 
    'x_check_state_extending_embargoed__mutmut_11': x_check_state_extending_embargoed__mutmut_11
}

def check_state_extending_embargoed(*args, **kwargs):
    result = _mutmut_trampoline(x_check_state_extending_embargoed__mutmut_orig, x_check_state_extending_embargoed__mutmut_mutants, args, kwargs)
    return result 

check_state_extending_embargoed.__signature__ = _mutmut_signature(x_check_state_extending_embargoed__mutmut_orig)
x_check_state_extending_embargoed__mutmut_orig.__name__ = 'x_check_state_extending_embargoed'


def x_check_state_extending_published__mutmut_orig(var_dict):
    """
    Use the files to archive and files already archived to
    checker whether appending/prepending to published data
    is required.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this |MIP output variable| required to archive the relevant
        |output netCDF files|.

    Returns
    -------
    : str
        The type of archiving operation required.
    """
    stored_data = var_dict['stored_data']
    try:
        published_data = stored_data['AVAILABLE']
    except KeyError:
        return None
    if not published_data:
        return None

    return _calculate_extending_state(var_dict, published_data)


def x_check_state_extending_published__mutmut_1(var_dict):
    """
    Use the files to archive and files already archived to
    checker whether appending/prepending to published data
    is required.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this |MIP output variable| required to archive the relevant
        |output netCDF files|.

    Returns
    -------
    : str
        The type of archiving operation required.
    """
    stored_data = None
    try:
        published_data = stored_data['AVAILABLE']
    except KeyError:
        return None
    if not published_data:
        return None

    return _calculate_extending_state(var_dict, published_data)


def x_check_state_extending_published__mutmut_2(var_dict):
    """
    Use the files to archive and files already archived to
    checker whether appending/prepending to published data
    is required.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this |MIP output variable| required to archive the relevant
        |output netCDF files|.

    Returns
    -------
    : str
        The type of archiving operation required.
    """
    stored_data = var_dict['XXstored_dataXX']
    try:
        published_data = stored_data['AVAILABLE']
    except KeyError:
        return None
    if not published_data:
        return None

    return _calculate_extending_state(var_dict, published_data)


def x_check_state_extending_published__mutmut_3(var_dict):
    """
    Use the files to archive and files already archived to
    checker whether appending/prepending to published data
    is required.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this |MIP output variable| required to archive the relevant
        |output netCDF files|.

    Returns
    -------
    : str
        The type of archiving operation required.
    """
    stored_data = var_dict['STORED_DATA']
    try:
        published_data = stored_data['AVAILABLE']
    except KeyError:
        return None
    if not published_data:
        return None

    return _calculate_extending_state(var_dict, published_data)


def x_check_state_extending_published__mutmut_4(var_dict):
    """
    Use the files to archive and files already archived to
    checker whether appending/prepending to published data
    is required.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this |MIP output variable| required to archive the relevant
        |output netCDF files|.

    Returns
    -------
    : str
        The type of archiving operation required.
    """
    stored_data = var_dict['stored_data']
    try:
        published_data = None
    except KeyError:
        return None
    if not published_data:
        return None

    return _calculate_extending_state(var_dict, published_data)


def x_check_state_extending_published__mutmut_5(var_dict):
    """
    Use the files to archive and files already archived to
    checker whether appending/prepending to published data
    is required.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this |MIP output variable| required to archive the relevant
        |output netCDF files|.

    Returns
    -------
    : str
        The type of archiving operation required.
    """
    stored_data = var_dict['stored_data']
    try:
        published_data = stored_data['XXAVAILABLEXX']
    except KeyError:
        return None
    if not published_data:
        return None

    return _calculate_extending_state(var_dict, published_data)


def x_check_state_extending_published__mutmut_6(var_dict):
    """
    Use the files to archive and files already archived to
    checker whether appending/prepending to published data
    is required.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this |MIP output variable| required to archive the relevant
        |output netCDF files|.

    Returns
    -------
    : str
        The type of archiving operation required.
    """
    stored_data = var_dict['stored_data']
    try:
        published_data = stored_data['available']
    except KeyError:
        return None
    if not published_data:
        return None

    return _calculate_extending_state(var_dict, published_data)


def x_check_state_extending_published__mutmut_7(var_dict):
    """
    Use the files to archive and files already archived to
    checker whether appending/prepending to published data
    is required.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this |MIP output variable| required to archive the relevant
        |output netCDF files|.

    Returns
    -------
    : str
        The type of archiving operation required.
    """
    stored_data = var_dict['stored_data']
    try:
        published_data = stored_data['AVAILABLE']
    except KeyError:
        return None
    if published_data:
        return None

    return _calculate_extending_state(var_dict, published_data)


def x_check_state_extending_published__mutmut_8(var_dict):
    """
    Use the files to archive and files already archived to
    checker whether appending/prepending to published data
    is required.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this |MIP output variable| required to archive the relevant
        |output netCDF files|.

    Returns
    -------
    : str
        The type of archiving operation required.
    """
    stored_data = var_dict['stored_data']
    try:
        published_data = stored_data['AVAILABLE']
    except KeyError:
        return None
    if not published_data:
        return None

    return _calculate_extending_state(None, published_data)


def x_check_state_extending_published__mutmut_9(var_dict):
    """
    Use the files to archive and files already archived to
    checker whether appending/prepending to published data
    is required.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this |MIP output variable| required to archive the relevant
        |output netCDF files|.

    Returns
    -------
    : str
        The type of archiving operation required.
    """
    stored_data = var_dict['stored_data']
    try:
        published_data = stored_data['AVAILABLE']
    except KeyError:
        return None
    if not published_data:
        return None

    return _calculate_extending_state(var_dict, None)


def x_check_state_extending_published__mutmut_10(var_dict):
    """
    Use the files to archive and files already archived to
    checker whether appending/prepending to published data
    is required.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this |MIP output variable| required to archive the relevant
        |output netCDF files|.

    Returns
    -------
    : str
        The type of archiving operation required.
    """
    stored_data = var_dict['stored_data']
    try:
        published_data = stored_data['AVAILABLE']
    except KeyError:
        return None
    if not published_data:
        return None

    return _calculate_extending_state(published_data)


def x_check_state_extending_published__mutmut_11(var_dict):
    """
    Use the files to archive and files already archived to
    checker whether appending/prepending to published data
    is required.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this |MIP output variable| required to archive the relevant
        |output netCDF files|.

    Returns
    -------
    : str
        The type of archiving operation required.
    """
    stored_data = var_dict['stored_data']
    try:
        published_data = stored_data['AVAILABLE']
    except KeyError:
        return None
    if not published_data:
        return None

    return _calculate_extending_state(var_dict, )

x_check_state_extending_published__mutmut_mutants : ClassVar[MutantDict] = {
'x_check_state_extending_published__mutmut_1': x_check_state_extending_published__mutmut_1, 
    'x_check_state_extending_published__mutmut_2': x_check_state_extending_published__mutmut_2, 
    'x_check_state_extending_published__mutmut_3': x_check_state_extending_published__mutmut_3, 
    'x_check_state_extending_published__mutmut_4': x_check_state_extending_published__mutmut_4, 
    'x_check_state_extending_published__mutmut_5': x_check_state_extending_published__mutmut_5, 
    'x_check_state_extending_published__mutmut_6': x_check_state_extending_published__mutmut_6, 
    'x_check_state_extending_published__mutmut_7': x_check_state_extending_published__mutmut_7, 
    'x_check_state_extending_published__mutmut_8': x_check_state_extending_published__mutmut_8, 
    'x_check_state_extending_published__mutmut_9': x_check_state_extending_published__mutmut_9, 
    'x_check_state_extending_published__mutmut_10': x_check_state_extending_published__mutmut_10, 
    'x_check_state_extending_published__mutmut_11': x_check_state_extending_published__mutmut_11
}

def check_state_extending_published(*args, **kwargs):
    result = _mutmut_trampoline(x_check_state_extending_published__mutmut_orig, x_check_state_extending_published__mutmut_mutants, args, kwargs)
    return result 

check_state_extending_published.__signature__ = _mutmut_signature(x_check_state_extending_published__mutmut_orig)
x_check_state_extending_published__mutmut_orig.__name__ = 'x_check_state_extending_published'


def x__calculate_extending_state__mutmut_orig(var_dict, archived_data):
    model_file_info = PluginStore.instance().get_plugin().model_file_info()
    file_list = [os.path.split(file_name)[-1]
                 for date, file_list in list(archived_data.items())
                 for file_name in file_list
                 ]
    start_date, end_date = model_file_info.get_date_range(file_list, var_dict['frequency'])
    new_start_date, new_end_date = var_dict['date_range']

    # To be appending, the start date of the new data must be the same as
    # the end date of the previously published data, and the end date of
    # the new data must be after that date. For time point data there will
    # be a gap of one record, so need to allow an appropriate gap.

    FREQUENCIES_WITH_ALLOWED_GAPS = {
        '6hrPt': Duration(hours=6),
        '3hrPt': Duration(hours=3),
        '1hrPt': Duration(hours=1),
    }
    default_tolerance = Duration(hours=0)
    tolerance = FREQUENCIES_WITH_ALLOWED_GAPS.get(var_dict['frequency'], default_tolerance)

    if (abs(new_start_date - end_date) <= tolerance) and new_end_date > end_date:
        # if checks pass, then this is an append operation, which
        # will be handled by another filter.
        return 'APPENDING'
    if new_end_date == start_date and new_start_date < start_date:
        return 'PREPENDING'
    return None


def x__calculate_extending_state__mutmut_1(var_dict, archived_data):
    model_file_info = None
    file_list = [os.path.split(file_name)[-1]
                 for date, file_list in list(archived_data.items())
                 for file_name in file_list
                 ]
    start_date, end_date = model_file_info.get_date_range(file_list, var_dict['frequency'])
    new_start_date, new_end_date = var_dict['date_range']

    # To be appending, the start date of the new data must be the same as
    # the end date of the previously published data, and the end date of
    # the new data must be after that date. For time point data there will
    # be a gap of one record, so need to allow an appropriate gap.

    FREQUENCIES_WITH_ALLOWED_GAPS = {
        '6hrPt': Duration(hours=6),
        '3hrPt': Duration(hours=3),
        '1hrPt': Duration(hours=1),
    }
    default_tolerance = Duration(hours=0)
    tolerance = FREQUENCIES_WITH_ALLOWED_GAPS.get(var_dict['frequency'], default_tolerance)

    if (abs(new_start_date - end_date) <= tolerance) and new_end_date > end_date:
        # if checks pass, then this is an append operation, which
        # will be handled by another filter.
        return 'APPENDING'
    if new_end_date == start_date and new_start_date < start_date:
        return 'PREPENDING'
    return None


def x__calculate_extending_state__mutmut_2(var_dict, archived_data):
    model_file_info = PluginStore.instance().get_plugin().model_file_info()
    file_list = None
    start_date, end_date = model_file_info.get_date_range(file_list, var_dict['frequency'])
    new_start_date, new_end_date = var_dict['date_range']

    # To be appending, the start date of the new data must be the same as
    # the end date of the previously published data, and the end date of
    # the new data must be after that date. For time point data there will
    # be a gap of one record, so need to allow an appropriate gap.

    FREQUENCIES_WITH_ALLOWED_GAPS = {
        '6hrPt': Duration(hours=6),
        '3hrPt': Duration(hours=3),
        '1hrPt': Duration(hours=1),
    }
    default_tolerance = Duration(hours=0)
    tolerance = FREQUENCIES_WITH_ALLOWED_GAPS.get(var_dict['frequency'], default_tolerance)

    if (abs(new_start_date - end_date) <= tolerance) and new_end_date > end_date:
        # if checks pass, then this is an append operation, which
        # will be handled by another filter.
        return 'APPENDING'
    if new_end_date == start_date and new_start_date < start_date:
        return 'PREPENDING'
    return None


def x__calculate_extending_state__mutmut_3(var_dict, archived_data):
    model_file_info = PluginStore.instance().get_plugin().model_file_info()
    file_list = [os.path.split(None)[-1]
                 for date, file_list in list(archived_data.items())
                 for file_name in file_list
                 ]
    start_date, end_date = model_file_info.get_date_range(file_list, var_dict['frequency'])
    new_start_date, new_end_date = var_dict['date_range']

    # To be appending, the start date of the new data must be the same as
    # the end date of the previously published data, and the end date of
    # the new data must be after that date. For time point data there will
    # be a gap of one record, so need to allow an appropriate gap.

    FREQUENCIES_WITH_ALLOWED_GAPS = {
        '6hrPt': Duration(hours=6),
        '3hrPt': Duration(hours=3),
        '1hrPt': Duration(hours=1),
    }
    default_tolerance = Duration(hours=0)
    tolerance = FREQUENCIES_WITH_ALLOWED_GAPS.get(var_dict['frequency'], default_tolerance)

    if (abs(new_start_date - end_date) <= tolerance) and new_end_date > end_date:
        # if checks pass, then this is an append operation, which
        # will be handled by another filter.
        return 'APPENDING'
    if new_end_date == start_date and new_start_date < start_date:
        return 'PREPENDING'
    return None


def x__calculate_extending_state__mutmut_4(var_dict, archived_data):
    model_file_info = PluginStore.instance().get_plugin().model_file_info()
    file_list = [os.path.split(file_name)[+1]
                 for date, file_list in list(archived_data.items())
                 for file_name in file_list
                 ]
    start_date, end_date = model_file_info.get_date_range(file_list, var_dict['frequency'])
    new_start_date, new_end_date = var_dict['date_range']

    # To be appending, the start date of the new data must be the same as
    # the end date of the previously published data, and the end date of
    # the new data must be after that date. For time point data there will
    # be a gap of one record, so need to allow an appropriate gap.

    FREQUENCIES_WITH_ALLOWED_GAPS = {
        '6hrPt': Duration(hours=6),
        '3hrPt': Duration(hours=3),
        '1hrPt': Duration(hours=1),
    }
    default_tolerance = Duration(hours=0)
    tolerance = FREQUENCIES_WITH_ALLOWED_GAPS.get(var_dict['frequency'], default_tolerance)

    if (abs(new_start_date - end_date) <= tolerance) and new_end_date > end_date:
        # if checks pass, then this is an append operation, which
        # will be handled by another filter.
        return 'APPENDING'
    if new_end_date == start_date and new_start_date < start_date:
        return 'PREPENDING'
    return None


def x__calculate_extending_state__mutmut_5(var_dict, archived_data):
    model_file_info = PluginStore.instance().get_plugin().model_file_info()
    file_list = [os.path.split(file_name)[-2]
                 for date, file_list in list(archived_data.items())
                 for file_name in file_list
                 ]
    start_date, end_date = model_file_info.get_date_range(file_list, var_dict['frequency'])
    new_start_date, new_end_date = var_dict['date_range']

    # To be appending, the start date of the new data must be the same as
    # the end date of the previously published data, and the end date of
    # the new data must be after that date. For time point data there will
    # be a gap of one record, so need to allow an appropriate gap.

    FREQUENCIES_WITH_ALLOWED_GAPS = {
        '6hrPt': Duration(hours=6),
        '3hrPt': Duration(hours=3),
        '1hrPt': Duration(hours=1),
    }
    default_tolerance = Duration(hours=0)
    tolerance = FREQUENCIES_WITH_ALLOWED_GAPS.get(var_dict['frequency'], default_tolerance)

    if (abs(new_start_date - end_date) <= tolerance) and new_end_date > end_date:
        # if checks pass, then this is an append operation, which
        # will be handled by another filter.
        return 'APPENDING'
    if new_end_date == start_date and new_start_date < start_date:
        return 'PREPENDING'
    return None


def x__calculate_extending_state__mutmut_6(var_dict, archived_data):
    model_file_info = PluginStore.instance().get_plugin().model_file_info()
    file_list = [os.path.split(file_name)[-1]
                 for date, file_list in list(None)
                 for file_name in file_list
                 ]
    start_date, end_date = model_file_info.get_date_range(file_list, var_dict['frequency'])
    new_start_date, new_end_date = var_dict['date_range']

    # To be appending, the start date of the new data must be the same as
    # the end date of the previously published data, and the end date of
    # the new data must be after that date. For time point data there will
    # be a gap of one record, so need to allow an appropriate gap.

    FREQUENCIES_WITH_ALLOWED_GAPS = {
        '6hrPt': Duration(hours=6),
        '3hrPt': Duration(hours=3),
        '1hrPt': Duration(hours=1),
    }
    default_tolerance = Duration(hours=0)
    tolerance = FREQUENCIES_WITH_ALLOWED_GAPS.get(var_dict['frequency'], default_tolerance)

    if (abs(new_start_date - end_date) <= tolerance) and new_end_date > end_date:
        # if checks pass, then this is an append operation, which
        # will be handled by another filter.
        return 'APPENDING'
    if new_end_date == start_date and new_start_date < start_date:
        return 'PREPENDING'
    return None


def x__calculate_extending_state__mutmut_7(var_dict, archived_data):
    model_file_info = PluginStore.instance().get_plugin().model_file_info()
    file_list = [os.path.split(file_name)[-1]
                 for date, file_list in list(archived_data.items())
                 for file_name in file_list
                 ]
    start_date, end_date = None
    new_start_date, new_end_date = var_dict['date_range']

    # To be appending, the start date of the new data must be the same as
    # the end date of the previously published data, and the end date of
    # the new data must be after that date. For time point data there will
    # be a gap of one record, so need to allow an appropriate gap.

    FREQUENCIES_WITH_ALLOWED_GAPS = {
        '6hrPt': Duration(hours=6),
        '3hrPt': Duration(hours=3),
        '1hrPt': Duration(hours=1),
    }
    default_tolerance = Duration(hours=0)
    tolerance = FREQUENCIES_WITH_ALLOWED_GAPS.get(var_dict['frequency'], default_tolerance)

    if (abs(new_start_date - end_date) <= tolerance) and new_end_date > end_date:
        # if checks pass, then this is an append operation, which
        # will be handled by another filter.
        return 'APPENDING'
    if new_end_date == start_date and new_start_date < start_date:
        return 'PREPENDING'
    return None


def x__calculate_extending_state__mutmut_8(var_dict, archived_data):
    model_file_info = PluginStore.instance().get_plugin().model_file_info()
    file_list = [os.path.split(file_name)[-1]
                 for date, file_list in list(archived_data.items())
                 for file_name in file_list
                 ]
    start_date, end_date = model_file_info.get_date_range(None, var_dict['frequency'])
    new_start_date, new_end_date = var_dict['date_range']

    # To be appending, the start date of the new data must be the same as
    # the end date of the previously published data, and the end date of
    # the new data must be after that date. For time point data there will
    # be a gap of one record, so need to allow an appropriate gap.

    FREQUENCIES_WITH_ALLOWED_GAPS = {
        '6hrPt': Duration(hours=6),
        '3hrPt': Duration(hours=3),
        '1hrPt': Duration(hours=1),
    }
    default_tolerance = Duration(hours=0)
    tolerance = FREQUENCIES_WITH_ALLOWED_GAPS.get(var_dict['frequency'], default_tolerance)

    if (abs(new_start_date - end_date) <= tolerance) and new_end_date > end_date:
        # if checks pass, then this is an append operation, which
        # will be handled by another filter.
        return 'APPENDING'
    if new_end_date == start_date and new_start_date < start_date:
        return 'PREPENDING'
    return None


def x__calculate_extending_state__mutmut_9(var_dict, archived_data):
    model_file_info = PluginStore.instance().get_plugin().model_file_info()
    file_list = [os.path.split(file_name)[-1]
                 for date, file_list in list(archived_data.items())
                 for file_name in file_list
                 ]
    start_date, end_date = model_file_info.get_date_range(file_list, None)
    new_start_date, new_end_date = var_dict['date_range']

    # To be appending, the start date of the new data must be the same as
    # the end date of the previously published data, and the end date of
    # the new data must be after that date. For time point data there will
    # be a gap of one record, so need to allow an appropriate gap.

    FREQUENCIES_WITH_ALLOWED_GAPS = {
        '6hrPt': Duration(hours=6),
        '3hrPt': Duration(hours=3),
        '1hrPt': Duration(hours=1),
    }
    default_tolerance = Duration(hours=0)
    tolerance = FREQUENCIES_WITH_ALLOWED_GAPS.get(var_dict['frequency'], default_tolerance)

    if (abs(new_start_date - end_date) <= tolerance) and new_end_date > end_date:
        # if checks pass, then this is an append operation, which
        # will be handled by another filter.
        return 'APPENDING'
    if new_end_date == start_date and new_start_date < start_date:
        return 'PREPENDING'
    return None


def x__calculate_extending_state__mutmut_10(var_dict, archived_data):
    model_file_info = PluginStore.instance().get_plugin().model_file_info()
    file_list = [os.path.split(file_name)[-1]
                 for date, file_list in list(archived_data.items())
                 for file_name in file_list
                 ]
    start_date, end_date = model_file_info.get_date_range(var_dict['frequency'])
    new_start_date, new_end_date = var_dict['date_range']

    # To be appending, the start date of the new data must be the same as
    # the end date of the previously published data, and the end date of
    # the new data must be after that date. For time point data there will
    # be a gap of one record, so need to allow an appropriate gap.

    FREQUENCIES_WITH_ALLOWED_GAPS = {
        '6hrPt': Duration(hours=6),
        '3hrPt': Duration(hours=3),
        '1hrPt': Duration(hours=1),
    }
    default_tolerance = Duration(hours=0)
    tolerance = FREQUENCIES_WITH_ALLOWED_GAPS.get(var_dict['frequency'], default_tolerance)

    if (abs(new_start_date - end_date) <= tolerance) and new_end_date > end_date:
        # if checks pass, then this is an append operation, which
        # will be handled by another filter.
        return 'APPENDING'
    if new_end_date == start_date and new_start_date < start_date:
        return 'PREPENDING'
    return None


def x__calculate_extending_state__mutmut_11(var_dict, archived_data):
    model_file_info = PluginStore.instance().get_plugin().model_file_info()
    file_list = [os.path.split(file_name)[-1]
                 for date, file_list in list(archived_data.items())
                 for file_name in file_list
                 ]
    start_date, end_date = model_file_info.get_date_range(file_list, )
    new_start_date, new_end_date = var_dict['date_range']

    # To be appending, the start date of the new data must be the same as
    # the end date of the previously published data, and the end date of
    # the new data must be after that date. For time point data there will
    # be a gap of one record, so need to allow an appropriate gap.

    FREQUENCIES_WITH_ALLOWED_GAPS = {
        '6hrPt': Duration(hours=6),
        '3hrPt': Duration(hours=3),
        '1hrPt': Duration(hours=1),
    }
    default_tolerance = Duration(hours=0)
    tolerance = FREQUENCIES_WITH_ALLOWED_GAPS.get(var_dict['frequency'], default_tolerance)

    if (abs(new_start_date - end_date) <= tolerance) and new_end_date > end_date:
        # if checks pass, then this is an append operation, which
        # will be handled by another filter.
        return 'APPENDING'
    if new_end_date == start_date and new_start_date < start_date:
        return 'PREPENDING'
    return None


def x__calculate_extending_state__mutmut_12(var_dict, archived_data):
    model_file_info = PluginStore.instance().get_plugin().model_file_info()
    file_list = [os.path.split(file_name)[-1]
                 for date, file_list in list(archived_data.items())
                 for file_name in file_list
                 ]
    start_date, end_date = model_file_info.get_date_range(file_list, var_dict['XXfrequencyXX'])
    new_start_date, new_end_date = var_dict['date_range']

    # To be appending, the start date of the new data must be the same as
    # the end date of the previously published data, and the end date of
    # the new data must be after that date. For time point data there will
    # be a gap of one record, so need to allow an appropriate gap.

    FREQUENCIES_WITH_ALLOWED_GAPS = {
        '6hrPt': Duration(hours=6),
        '3hrPt': Duration(hours=3),
        '1hrPt': Duration(hours=1),
    }
    default_tolerance = Duration(hours=0)
    tolerance = FREQUENCIES_WITH_ALLOWED_GAPS.get(var_dict['frequency'], default_tolerance)

    if (abs(new_start_date - end_date) <= tolerance) and new_end_date > end_date:
        # if checks pass, then this is an append operation, which
        # will be handled by another filter.
        return 'APPENDING'
    if new_end_date == start_date and new_start_date < start_date:
        return 'PREPENDING'
    return None


def x__calculate_extending_state__mutmut_13(var_dict, archived_data):
    model_file_info = PluginStore.instance().get_plugin().model_file_info()
    file_list = [os.path.split(file_name)[-1]
                 for date, file_list in list(archived_data.items())
                 for file_name in file_list
                 ]
    start_date, end_date = model_file_info.get_date_range(file_list, var_dict['FREQUENCY'])
    new_start_date, new_end_date = var_dict['date_range']

    # To be appending, the start date of the new data must be the same as
    # the end date of the previously published data, and the end date of
    # the new data must be after that date. For time point data there will
    # be a gap of one record, so need to allow an appropriate gap.

    FREQUENCIES_WITH_ALLOWED_GAPS = {
        '6hrPt': Duration(hours=6),
        '3hrPt': Duration(hours=3),
        '1hrPt': Duration(hours=1),
    }
    default_tolerance = Duration(hours=0)
    tolerance = FREQUENCIES_WITH_ALLOWED_GAPS.get(var_dict['frequency'], default_tolerance)

    if (abs(new_start_date - end_date) <= tolerance) and new_end_date > end_date:
        # if checks pass, then this is an append operation, which
        # will be handled by another filter.
        return 'APPENDING'
    if new_end_date == start_date and new_start_date < start_date:
        return 'PREPENDING'
    return None


def x__calculate_extending_state__mutmut_14(var_dict, archived_data):
    model_file_info = PluginStore.instance().get_plugin().model_file_info()
    file_list = [os.path.split(file_name)[-1]
                 for date, file_list in list(archived_data.items())
                 for file_name in file_list
                 ]
    start_date, end_date = model_file_info.get_date_range(file_list, var_dict['frequency'])
    new_start_date, new_end_date = None

    # To be appending, the start date of the new data must be the same as
    # the end date of the previously published data, and the end date of
    # the new data must be after that date. For time point data there will
    # be a gap of one record, so need to allow an appropriate gap.

    FREQUENCIES_WITH_ALLOWED_GAPS = {
        '6hrPt': Duration(hours=6),
        '3hrPt': Duration(hours=3),
        '1hrPt': Duration(hours=1),
    }
    default_tolerance = Duration(hours=0)
    tolerance = FREQUENCIES_WITH_ALLOWED_GAPS.get(var_dict['frequency'], default_tolerance)

    if (abs(new_start_date - end_date) <= tolerance) and new_end_date > end_date:
        # if checks pass, then this is an append operation, which
        # will be handled by another filter.
        return 'APPENDING'
    if new_end_date == start_date and new_start_date < start_date:
        return 'PREPENDING'
    return None


def x__calculate_extending_state__mutmut_15(var_dict, archived_data):
    model_file_info = PluginStore.instance().get_plugin().model_file_info()
    file_list = [os.path.split(file_name)[-1]
                 for date, file_list in list(archived_data.items())
                 for file_name in file_list
                 ]
    start_date, end_date = model_file_info.get_date_range(file_list, var_dict['frequency'])
    new_start_date, new_end_date = var_dict['XXdate_rangeXX']

    # To be appending, the start date of the new data must be the same as
    # the end date of the previously published data, and the end date of
    # the new data must be after that date. For time point data there will
    # be a gap of one record, so need to allow an appropriate gap.

    FREQUENCIES_WITH_ALLOWED_GAPS = {
        '6hrPt': Duration(hours=6),
        '3hrPt': Duration(hours=3),
        '1hrPt': Duration(hours=1),
    }
    default_tolerance = Duration(hours=0)
    tolerance = FREQUENCIES_WITH_ALLOWED_GAPS.get(var_dict['frequency'], default_tolerance)

    if (abs(new_start_date - end_date) <= tolerance) and new_end_date > end_date:
        # if checks pass, then this is an append operation, which
        # will be handled by another filter.
        return 'APPENDING'
    if new_end_date == start_date and new_start_date < start_date:
        return 'PREPENDING'
    return None


def x__calculate_extending_state__mutmut_16(var_dict, archived_data):
    model_file_info = PluginStore.instance().get_plugin().model_file_info()
    file_list = [os.path.split(file_name)[-1]
                 for date, file_list in list(archived_data.items())
                 for file_name in file_list
                 ]
    start_date, end_date = model_file_info.get_date_range(file_list, var_dict['frequency'])
    new_start_date, new_end_date = var_dict['DATE_RANGE']

    # To be appending, the start date of the new data must be the same as
    # the end date of the previously published data, and the end date of
    # the new data must be after that date. For time point data there will
    # be a gap of one record, so need to allow an appropriate gap.

    FREQUENCIES_WITH_ALLOWED_GAPS = {
        '6hrPt': Duration(hours=6),
        '3hrPt': Duration(hours=3),
        '1hrPt': Duration(hours=1),
    }
    default_tolerance = Duration(hours=0)
    tolerance = FREQUENCIES_WITH_ALLOWED_GAPS.get(var_dict['frequency'], default_tolerance)

    if (abs(new_start_date - end_date) <= tolerance) and new_end_date > end_date:
        # if checks pass, then this is an append operation, which
        # will be handled by another filter.
        return 'APPENDING'
    if new_end_date == start_date and new_start_date < start_date:
        return 'PREPENDING'
    return None


def x__calculate_extending_state__mutmut_17(var_dict, archived_data):
    model_file_info = PluginStore.instance().get_plugin().model_file_info()
    file_list = [os.path.split(file_name)[-1]
                 for date, file_list in list(archived_data.items())
                 for file_name in file_list
                 ]
    start_date, end_date = model_file_info.get_date_range(file_list, var_dict['frequency'])
    new_start_date, new_end_date = var_dict['date_range']

    # To be appending, the start date of the new data must be the same as
    # the end date of the previously published data, and the end date of
    # the new data must be after that date. For time point data there will
    # be a gap of one record, so need to allow an appropriate gap.

    FREQUENCIES_WITH_ALLOWED_GAPS = None
    default_tolerance = Duration(hours=0)
    tolerance = FREQUENCIES_WITH_ALLOWED_GAPS.get(var_dict['frequency'], default_tolerance)

    if (abs(new_start_date - end_date) <= tolerance) and new_end_date > end_date:
        # if checks pass, then this is an append operation, which
        # will be handled by another filter.
        return 'APPENDING'
    if new_end_date == start_date and new_start_date < start_date:
        return 'PREPENDING'
    return None


def x__calculate_extending_state__mutmut_18(var_dict, archived_data):
    model_file_info = PluginStore.instance().get_plugin().model_file_info()
    file_list = [os.path.split(file_name)[-1]
                 for date, file_list in list(archived_data.items())
                 for file_name in file_list
                 ]
    start_date, end_date = model_file_info.get_date_range(file_list, var_dict['frequency'])
    new_start_date, new_end_date = var_dict['date_range']

    # To be appending, the start date of the new data must be the same as
    # the end date of the previously published data, and the end date of
    # the new data must be after that date. For time point data there will
    # be a gap of one record, so need to allow an appropriate gap.

    FREQUENCIES_WITH_ALLOWED_GAPS = {
        'XX6hrPtXX': Duration(hours=6),
        '3hrPt': Duration(hours=3),
        '1hrPt': Duration(hours=1),
    }
    default_tolerance = Duration(hours=0)
    tolerance = FREQUENCIES_WITH_ALLOWED_GAPS.get(var_dict['frequency'], default_tolerance)

    if (abs(new_start_date - end_date) <= tolerance) and new_end_date > end_date:
        # if checks pass, then this is an append operation, which
        # will be handled by another filter.
        return 'APPENDING'
    if new_end_date == start_date and new_start_date < start_date:
        return 'PREPENDING'
    return None


def x__calculate_extending_state__mutmut_19(var_dict, archived_data):
    model_file_info = PluginStore.instance().get_plugin().model_file_info()
    file_list = [os.path.split(file_name)[-1]
                 for date, file_list in list(archived_data.items())
                 for file_name in file_list
                 ]
    start_date, end_date = model_file_info.get_date_range(file_list, var_dict['frequency'])
    new_start_date, new_end_date = var_dict['date_range']

    # To be appending, the start date of the new data must be the same as
    # the end date of the previously published data, and the end date of
    # the new data must be after that date. For time point data there will
    # be a gap of one record, so need to allow an appropriate gap.

    FREQUENCIES_WITH_ALLOWED_GAPS = {
        '6hrpt': Duration(hours=6),
        '3hrPt': Duration(hours=3),
        '1hrPt': Duration(hours=1),
    }
    default_tolerance = Duration(hours=0)
    tolerance = FREQUENCIES_WITH_ALLOWED_GAPS.get(var_dict['frequency'], default_tolerance)

    if (abs(new_start_date - end_date) <= tolerance) and new_end_date > end_date:
        # if checks pass, then this is an append operation, which
        # will be handled by another filter.
        return 'APPENDING'
    if new_end_date == start_date and new_start_date < start_date:
        return 'PREPENDING'
    return None


def x__calculate_extending_state__mutmut_20(var_dict, archived_data):
    model_file_info = PluginStore.instance().get_plugin().model_file_info()
    file_list = [os.path.split(file_name)[-1]
                 for date, file_list in list(archived_data.items())
                 for file_name in file_list
                 ]
    start_date, end_date = model_file_info.get_date_range(file_list, var_dict['frequency'])
    new_start_date, new_end_date = var_dict['date_range']

    # To be appending, the start date of the new data must be the same as
    # the end date of the previously published data, and the end date of
    # the new data must be after that date. For time point data there will
    # be a gap of one record, so need to allow an appropriate gap.

    FREQUENCIES_WITH_ALLOWED_GAPS = {
        '6HRPT': Duration(hours=6),
        '3hrPt': Duration(hours=3),
        '1hrPt': Duration(hours=1),
    }
    default_tolerance = Duration(hours=0)
    tolerance = FREQUENCIES_WITH_ALLOWED_GAPS.get(var_dict['frequency'], default_tolerance)

    if (abs(new_start_date - end_date) <= tolerance) and new_end_date > end_date:
        # if checks pass, then this is an append operation, which
        # will be handled by another filter.
        return 'APPENDING'
    if new_end_date == start_date and new_start_date < start_date:
        return 'PREPENDING'
    return None


def x__calculate_extending_state__mutmut_21(var_dict, archived_data):
    model_file_info = PluginStore.instance().get_plugin().model_file_info()
    file_list = [os.path.split(file_name)[-1]
                 for date, file_list in list(archived_data.items())
                 for file_name in file_list
                 ]
    start_date, end_date = model_file_info.get_date_range(file_list, var_dict['frequency'])
    new_start_date, new_end_date = var_dict['date_range']

    # To be appending, the start date of the new data must be the same as
    # the end date of the previously published data, and the end date of
    # the new data must be after that date. For time point data there will
    # be a gap of one record, so need to allow an appropriate gap.

    FREQUENCIES_WITH_ALLOWED_GAPS = {
        '6hrPt': Duration(hours=None),
        '3hrPt': Duration(hours=3),
        '1hrPt': Duration(hours=1),
    }
    default_tolerance = Duration(hours=0)
    tolerance = FREQUENCIES_WITH_ALLOWED_GAPS.get(var_dict['frequency'], default_tolerance)

    if (abs(new_start_date - end_date) <= tolerance) and new_end_date > end_date:
        # if checks pass, then this is an append operation, which
        # will be handled by another filter.
        return 'APPENDING'
    if new_end_date == start_date and new_start_date < start_date:
        return 'PREPENDING'
    return None


def x__calculate_extending_state__mutmut_22(var_dict, archived_data):
    model_file_info = PluginStore.instance().get_plugin().model_file_info()
    file_list = [os.path.split(file_name)[-1]
                 for date, file_list in list(archived_data.items())
                 for file_name in file_list
                 ]
    start_date, end_date = model_file_info.get_date_range(file_list, var_dict['frequency'])
    new_start_date, new_end_date = var_dict['date_range']

    # To be appending, the start date of the new data must be the same as
    # the end date of the previously published data, and the end date of
    # the new data must be after that date. For time point data there will
    # be a gap of one record, so need to allow an appropriate gap.

    FREQUENCIES_WITH_ALLOWED_GAPS = {
        '6hrPt': Duration(hours=7),
        '3hrPt': Duration(hours=3),
        '1hrPt': Duration(hours=1),
    }
    default_tolerance = Duration(hours=0)
    tolerance = FREQUENCIES_WITH_ALLOWED_GAPS.get(var_dict['frequency'], default_tolerance)

    if (abs(new_start_date - end_date) <= tolerance) and new_end_date > end_date:
        # if checks pass, then this is an append operation, which
        # will be handled by another filter.
        return 'APPENDING'
    if new_end_date == start_date and new_start_date < start_date:
        return 'PREPENDING'
    return None


def x__calculate_extending_state__mutmut_23(var_dict, archived_data):
    model_file_info = PluginStore.instance().get_plugin().model_file_info()
    file_list = [os.path.split(file_name)[-1]
                 for date, file_list in list(archived_data.items())
                 for file_name in file_list
                 ]
    start_date, end_date = model_file_info.get_date_range(file_list, var_dict['frequency'])
    new_start_date, new_end_date = var_dict['date_range']

    # To be appending, the start date of the new data must be the same as
    # the end date of the previously published data, and the end date of
    # the new data must be after that date. For time point data there will
    # be a gap of one record, so need to allow an appropriate gap.

    FREQUENCIES_WITH_ALLOWED_GAPS = {
        '6hrPt': Duration(hours=6),
        'XX3hrPtXX': Duration(hours=3),
        '1hrPt': Duration(hours=1),
    }
    default_tolerance = Duration(hours=0)
    tolerance = FREQUENCIES_WITH_ALLOWED_GAPS.get(var_dict['frequency'], default_tolerance)

    if (abs(new_start_date - end_date) <= tolerance) and new_end_date > end_date:
        # if checks pass, then this is an append operation, which
        # will be handled by another filter.
        return 'APPENDING'
    if new_end_date == start_date and new_start_date < start_date:
        return 'PREPENDING'
    return None


def x__calculate_extending_state__mutmut_24(var_dict, archived_data):
    model_file_info = PluginStore.instance().get_plugin().model_file_info()
    file_list = [os.path.split(file_name)[-1]
                 for date, file_list in list(archived_data.items())
                 for file_name in file_list
                 ]
    start_date, end_date = model_file_info.get_date_range(file_list, var_dict['frequency'])
    new_start_date, new_end_date = var_dict['date_range']

    # To be appending, the start date of the new data must be the same as
    # the end date of the previously published data, and the end date of
    # the new data must be after that date. For time point data there will
    # be a gap of one record, so need to allow an appropriate gap.

    FREQUENCIES_WITH_ALLOWED_GAPS = {
        '6hrPt': Duration(hours=6),
        '3hrpt': Duration(hours=3),
        '1hrPt': Duration(hours=1),
    }
    default_tolerance = Duration(hours=0)
    tolerance = FREQUENCIES_WITH_ALLOWED_GAPS.get(var_dict['frequency'], default_tolerance)

    if (abs(new_start_date - end_date) <= tolerance) and new_end_date > end_date:
        # if checks pass, then this is an append operation, which
        # will be handled by another filter.
        return 'APPENDING'
    if new_end_date == start_date and new_start_date < start_date:
        return 'PREPENDING'
    return None


def x__calculate_extending_state__mutmut_25(var_dict, archived_data):
    model_file_info = PluginStore.instance().get_plugin().model_file_info()
    file_list = [os.path.split(file_name)[-1]
                 for date, file_list in list(archived_data.items())
                 for file_name in file_list
                 ]
    start_date, end_date = model_file_info.get_date_range(file_list, var_dict['frequency'])
    new_start_date, new_end_date = var_dict['date_range']

    # To be appending, the start date of the new data must be the same as
    # the end date of the previously published data, and the end date of
    # the new data must be after that date. For time point data there will
    # be a gap of one record, so need to allow an appropriate gap.

    FREQUENCIES_WITH_ALLOWED_GAPS = {
        '6hrPt': Duration(hours=6),
        '3HRPT': Duration(hours=3),
        '1hrPt': Duration(hours=1),
    }
    default_tolerance = Duration(hours=0)
    tolerance = FREQUENCIES_WITH_ALLOWED_GAPS.get(var_dict['frequency'], default_tolerance)

    if (abs(new_start_date - end_date) <= tolerance) and new_end_date > end_date:
        # if checks pass, then this is an append operation, which
        # will be handled by another filter.
        return 'APPENDING'
    if new_end_date == start_date and new_start_date < start_date:
        return 'PREPENDING'
    return None


def x__calculate_extending_state__mutmut_26(var_dict, archived_data):
    model_file_info = PluginStore.instance().get_plugin().model_file_info()
    file_list = [os.path.split(file_name)[-1]
                 for date, file_list in list(archived_data.items())
                 for file_name in file_list
                 ]
    start_date, end_date = model_file_info.get_date_range(file_list, var_dict['frequency'])
    new_start_date, new_end_date = var_dict['date_range']

    # To be appending, the start date of the new data must be the same as
    # the end date of the previously published data, and the end date of
    # the new data must be after that date. For time point data there will
    # be a gap of one record, so need to allow an appropriate gap.

    FREQUENCIES_WITH_ALLOWED_GAPS = {
        '6hrPt': Duration(hours=6),
        '3hrPt': Duration(hours=None),
        '1hrPt': Duration(hours=1),
    }
    default_tolerance = Duration(hours=0)
    tolerance = FREQUENCIES_WITH_ALLOWED_GAPS.get(var_dict['frequency'], default_tolerance)

    if (abs(new_start_date - end_date) <= tolerance) and new_end_date > end_date:
        # if checks pass, then this is an append operation, which
        # will be handled by another filter.
        return 'APPENDING'
    if new_end_date == start_date and new_start_date < start_date:
        return 'PREPENDING'
    return None


def x__calculate_extending_state__mutmut_27(var_dict, archived_data):
    model_file_info = PluginStore.instance().get_plugin().model_file_info()
    file_list = [os.path.split(file_name)[-1]
                 for date, file_list in list(archived_data.items())
                 for file_name in file_list
                 ]
    start_date, end_date = model_file_info.get_date_range(file_list, var_dict['frequency'])
    new_start_date, new_end_date = var_dict['date_range']

    # To be appending, the start date of the new data must be the same as
    # the end date of the previously published data, and the end date of
    # the new data must be after that date. For time point data there will
    # be a gap of one record, so need to allow an appropriate gap.

    FREQUENCIES_WITH_ALLOWED_GAPS = {
        '6hrPt': Duration(hours=6),
        '3hrPt': Duration(hours=4),
        '1hrPt': Duration(hours=1),
    }
    default_tolerance = Duration(hours=0)
    tolerance = FREQUENCIES_WITH_ALLOWED_GAPS.get(var_dict['frequency'], default_tolerance)

    if (abs(new_start_date - end_date) <= tolerance) and new_end_date > end_date:
        # if checks pass, then this is an append operation, which
        # will be handled by another filter.
        return 'APPENDING'
    if new_end_date == start_date and new_start_date < start_date:
        return 'PREPENDING'
    return None


def x__calculate_extending_state__mutmut_28(var_dict, archived_data):
    model_file_info = PluginStore.instance().get_plugin().model_file_info()
    file_list = [os.path.split(file_name)[-1]
                 for date, file_list in list(archived_data.items())
                 for file_name in file_list
                 ]
    start_date, end_date = model_file_info.get_date_range(file_list, var_dict['frequency'])
    new_start_date, new_end_date = var_dict['date_range']

    # To be appending, the start date of the new data must be the same as
    # the end date of the previously published data, and the end date of
    # the new data must be after that date. For time point data there will
    # be a gap of one record, so need to allow an appropriate gap.

    FREQUENCIES_WITH_ALLOWED_GAPS = {
        '6hrPt': Duration(hours=6),
        '3hrPt': Duration(hours=3),
        'XX1hrPtXX': Duration(hours=1),
    }
    default_tolerance = Duration(hours=0)
    tolerance = FREQUENCIES_WITH_ALLOWED_GAPS.get(var_dict['frequency'], default_tolerance)

    if (abs(new_start_date - end_date) <= tolerance) and new_end_date > end_date:
        # if checks pass, then this is an append operation, which
        # will be handled by another filter.
        return 'APPENDING'
    if new_end_date == start_date and new_start_date < start_date:
        return 'PREPENDING'
    return None


def x__calculate_extending_state__mutmut_29(var_dict, archived_data):
    model_file_info = PluginStore.instance().get_plugin().model_file_info()
    file_list = [os.path.split(file_name)[-1]
                 for date, file_list in list(archived_data.items())
                 for file_name in file_list
                 ]
    start_date, end_date = model_file_info.get_date_range(file_list, var_dict['frequency'])
    new_start_date, new_end_date = var_dict['date_range']

    # To be appending, the start date of the new data must be the same as
    # the end date of the previously published data, and the end date of
    # the new data must be after that date. For time point data there will
    # be a gap of one record, so need to allow an appropriate gap.

    FREQUENCIES_WITH_ALLOWED_GAPS = {
        '6hrPt': Duration(hours=6),
        '3hrPt': Duration(hours=3),
        '1hrpt': Duration(hours=1),
    }
    default_tolerance = Duration(hours=0)
    tolerance = FREQUENCIES_WITH_ALLOWED_GAPS.get(var_dict['frequency'], default_tolerance)

    if (abs(new_start_date - end_date) <= tolerance) and new_end_date > end_date:
        # if checks pass, then this is an append operation, which
        # will be handled by another filter.
        return 'APPENDING'
    if new_end_date == start_date and new_start_date < start_date:
        return 'PREPENDING'
    return None


def x__calculate_extending_state__mutmut_30(var_dict, archived_data):
    model_file_info = PluginStore.instance().get_plugin().model_file_info()
    file_list = [os.path.split(file_name)[-1]
                 for date, file_list in list(archived_data.items())
                 for file_name in file_list
                 ]
    start_date, end_date = model_file_info.get_date_range(file_list, var_dict['frequency'])
    new_start_date, new_end_date = var_dict['date_range']

    # To be appending, the start date of the new data must be the same as
    # the end date of the previously published data, and the end date of
    # the new data must be after that date. For time point data there will
    # be a gap of one record, so need to allow an appropriate gap.

    FREQUENCIES_WITH_ALLOWED_GAPS = {
        '6hrPt': Duration(hours=6),
        '3hrPt': Duration(hours=3),
        '1HRPT': Duration(hours=1),
    }
    default_tolerance = Duration(hours=0)
    tolerance = FREQUENCIES_WITH_ALLOWED_GAPS.get(var_dict['frequency'], default_tolerance)

    if (abs(new_start_date - end_date) <= tolerance) and new_end_date > end_date:
        # if checks pass, then this is an append operation, which
        # will be handled by another filter.
        return 'APPENDING'
    if new_end_date == start_date and new_start_date < start_date:
        return 'PREPENDING'
    return None


def x__calculate_extending_state__mutmut_31(var_dict, archived_data):
    model_file_info = PluginStore.instance().get_plugin().model_file_info()
    file_list = [os.path.split(file_name)[-1]
                 for date, file_list in list(archived_data.items())
                 for file_name in file_list
                 ]
    start_date, end_date = model_file_info.get_date_range(file_list, var_dict['frequency'])
    new_start_date, new_end_date = var_dict['date_range']

    # To be appending, the start date of the new data must be the same as
    # the end date of the previously published data, and the end date of
    # the new data must be after that date. For time point data there will
    # be a gap of one record, so need to allow an appropriate gap.

    FREQUENCIES_WITH_ALLOWED_GAPS = {
        '6hrPt': Duration(hours=6),
        '3hrPt': Duration(hours=3),
        '1hrPt': Duration(hours=None),
    }
    default_tolerance = Duration(hours=0)
    tolerance = FREQUENCIES_WITH_ALLOWED_GAPS.get(var_dict['frequency'], default_tolerance)

    if (abs(new_start_date - end_date) <= tolerance) and new_end_date > end_date:
        # if checks pass, then this is an append operation, which
        # will be handled by another filter.
        return 'APPENDING'
    if new_end_date == start_date and new_start_date < start_date:
        return 'PREPENDING'
    return None


def x__calculate_extending_state__mutmut_32(var_dict, archived_data):
    model_file_info = PluginStore.instance().get_plugin().model_file_info()
    file_list = [os.path.split(file_name)[-1]
                 for date, file_list in list(archived_data.items())
                 for file_name in file_list
                 ]
    start_date, end_date = model_file_info.get_date_range(file_list, var_dict['frequency'])
    new_start_date, new_end_date = var_dict['date_range']

    # To be appending, the start date of the new data must be the same as
    # the end date of the previously published data, and the end date of
    # the new data must be after that date. For time point data there will
    # be a gap of one record, so need to allow an appropriate gap.

    FREQUENCIES_WITH_ALLOWED_GAPS = {
        '6hrPt': Duration(hours=6),
        '3hrPt': Duration(hours=3),
        '1hrPt': Duration(hours=2),
    }
    default_tolerance = Duration(hours=0)
    tolerance = FREQUENCIES_WITH_ALLOWED_GAPS.get(var_dict['frequency'], default_tolerance)

    if (abs(new_start_date - end_date) <= tolerance) and new_end_date > end_date:
        # if checks pass, then this is an append operation, which
        # will be handled by another filter.
        return 'APPENDING'
    if new_end_date == start_date and new_start_date < start_date:
        return 'PREPENDING'
    return None


def x__calculate_extending_state__mutmut_33(var_dict, archived_data):
    model_file_info = PluginStore.instance().get_plugin().model_file_info()
    file_list = [os.path.split(file_name)[-1]
                 for date, file_list in list(archived_data.items())
                 for file_name in file_list
                 ]
    start_date, end_date = model_file_info.get_date_range(file_list, var_dict['frequency'])
    new_start_date, new_end_date = var_dict['date_range']

    # To be appending, the start date of the new data must be the same as
    # the end date of the previously published data, and the end date of
    # the new data must be after that date. For time point data there will
    # be a gap of one record, so need to allow an appropriate gap.

    FREQUENCIES_WITH_ALLOWED_GAPS = {
        '6hrPt': Duration(hours=6),
        '3hrPt': Duration(hours=3),
        '1hrPt': Duration(hours=1),
    }
    default_tolerance = None
    tolerance = FREQUENCIES_WITH_ALLOWED_GAPS.get(var_dict['frequency'], default_tolerance)

    if (abs(new_start_date - end_date) <= tolerance) and new_end_date > end_date:
        # if checks pass, then this is an append operation, which
        # will be handled by another filter.
        return 'APPENDING'
    if new_end_date == start_date and new_start_date < start_date:
        return 'PREPENDING'
    return None


def x__calculate_extending_state__mutmut_34(var_dict, archived_data):
    model_file_info = PluginStore.instance().get_plugin().model_file_info()
    file_list = [os.path.split(file_name)[-1]
                 for date, file_list in list(archived_data.items())
                 for file_name in file_list
                 ]
    start_date, end_date = model_file_info.get_date_range(file_list, var_dict['frequency'])
    new_start_date, new_end_date = var_dict['date_range']

    # To be appending, the start date of the new data must be the same as
    # the end date of the previously published data, and the end date of
    # the new data must be after that date. For time point data there will
    # be a gap of one record, so need to allow an appropriate gap.

    FREQUENCIES_WITH_ALLOWED_GAPS = {
        '6hrPt': Duration(hours=6),
        '3hrPt': Duration(hours=3),
        '1hrPt': Duration(hours=1),
    }
    default_tolerance = Duration(hours=None)
    tolerance = FREQUENCIES_WITH_ALLOWED_GAPS.get(var_dict['frequency'], default_tolerance)

    if (abs(new_start_date - end_date) <= tolerance) and new_end_date > end_date:
        # if checks pass, then this is an append operation, which
        # will be handled by another filter.
        return 'APPENDING'
    if new_end_date == start_date and new_start_date < start_date:
        return 'PREPENDING'
    return None


def x__calculate_extending_state__mutmut_35(var_dict, archived_data):
    model_file_info = PluginStore.instance().get_plugin().model_file_info()
    file_list = [os.path.split(file_name)[-1]
                 for date, file_list in list(archived_data.items())
                 for file_name in file_list
                 ]
    start_date, end_date = model_file_info.get_date_range(file_list, var_dict['frequency'])
    new_start_date, new_end_date = var_dict['date_range']

    # To be appending, the start date of the new data must be the same as
    # the end date of the previously published data, and the end date of
    # the new data must be after that date. For time point data there will
    # be a gap of one record, so need to allow an appropriate gap.

    FREQUENCIES_WITH_ALLOWED_GAPS = {
        '6hrPt': Duration(hours=6),
        '3hrPt': Duration(hours=3),
        '1hrPt': Duration(hours=1),
    }
    default_tolerance = Duration(hours=1)
    tolerance = FREQUENCIES_WITH_ALLOWED_GAPS.get(var_dict['frequency'], default_tolerance)

    if (abs(new_start_date - end_date) <= tolerance) and new_end_date > end_date:
        # if checks pass, then this is an append operation, which
        # will be handled by another filter.
        return 'APPENDING'
    if new_end_date == start_date and new_start_date < start_date:
        return 'PREPENDING'
    return None


def x__calculate_extending_state__mutmut_36(var_dict, archived_data):
    model_file_info = PluginStore.instance().get_plugin().model_file_info()
    file_list = [os.path.split(file_name)[-1]
                 for date, file_list in list(archived_data.items())
                 for file_name in file_list
                 ]
    start_date, end_date = model_file_info.get_date_range(file_list, var_dict['frequency'])
    new_start_date, new_end_date = var_dict['date_range']

    # To be appending, the start date of the new data must be the same as
    # the end date of the previously published data, and the end date of
    # the new data must be after that date. For time point data there will
    # be a gap of one record, so need to allow an appropriate gap.

    FREQUENCIES_WITH_ALLOWED_GAPS = {
        '6hrPt': Duration(hours=6),
        '3hrPt': Duration(hours=3),
        '1hrPt': Duration(hours=1),
    }
    default_tolerance = Duration(hours=0)
    tolerance = None

    if (abs(new_start_date - end_date) <= tolerance) and new_end_date > end_date:
        # if checks pass, then this is an append operation, which
        # will be handled by another filter.
        return 'APPENDING'
    if new_end_date == start_date and new_start_date < start_date:
        return 'PREPENDING'
    return None


def x__calculate_extending_state__mutmut_37(var_dict, archived_data):
    model_file_info = PluginStore.instance().get_plugin().model_file_info()
    file_list = [os.path.split(file_name)[-1]
                 for date, file_list in list(archived_data.items())
                 for file_name in file_list
                 ]
    start_date, end_date = model_file_info.get_date_range(file_list, var_dict['frequency'])
    new_start_date, new_end_date = var_dict['date_range']

    # To be appending, the start date of the new data must be the same as
    # the end date of the previously published data, and the end date of
    # the new data must be after that date. For time point data there will
    # be a gap of one record, so need to allow an appropriate gap.

    FREQUENCIES_WITH_ALLOWED_GAPS = {
        '6hrPt': Duration(hours=6),
        '3hrPt': Duration(hours=3),
        '1hrPt': Duration(hours=1),
    }
    default_tolerance = Duration(hours=0)
    tolerance = FREQUENCIES_WITH_ALLOWED_GAPS.get(None, default_tolerance)

    if (abs(new_start_date - end_date) <= tolerance) and new_end_date > end_date:
        # if checks pass, then this is an append operation, which
        # will be handled by another filter.
        return 'APPENDING'
    if new_end_date == start_date and new_start_date < start_date:
        return 'PREPENDING'
    return None


def x__calculate_extending_state__mutmut_38(var_dict, archived_data):
    model_file_info = PluginStore.instance().get_plugin().model_file_info()
    file_list = [os.path.split(file_name)[-1]
                 for date, file_list in list(archived_data.items())
                 for file_name in file_list
                 ]
    start_date, end_date = model_file_info.get_date_range(file_list, var_dict['frequency'])
    new_start_date, new_end_date = var_dict['date_range']

    # To be appending, the start date of the new data must be the same as
    # the end date of the previously published data, and the end date of
    # the new data must be after that date. For time point data there will
    # be a gap of one record, so need to allow an appropriate gap.

    FREQUENCIES_WITH_ALLOWED_GAPS = {
        '6hrPt': Duration(hours=6),
        '3hrPt': Duration(hours=3),
        '1hrPt': Duration(hours=1),
    }
    default_tolerance = Duration(hours=0)
    tolerance = FREQUENCIES_WITH_ALLOWED_GAPS.get(var_dict['frequency'], None)

    if (abs(new_start_date - end_date) <= tolerance) and new_end_date > end_date:
        # if checks pass, then this is an append operation, which
        # will be handled by another filter.
        return 'APPENDING'
    if new_end_date == start_date and new_start_date < start_date:
        return 'PREPENDING'
    return None


def x__calculate_extending_state__mutmut_39(var_dict, archived_data):
    model_file_info = PluginStore.instance().get_plugin().model_file_info()
    file_list = [os.path.split(file_name)[-1]
                 for date, file_list in list(archived_data.items())
                 for file_name in file_list
                 ]
    start_date, end_date = model_file_info.get_date_range(file_list, var_dict['frequency'])
    new_start_date, new_end_date = var_dict['date_range']

    # To be appending, the start date of the new data must be the same as
    # the end date of the previously published data, and the end date of
    # the new data must be after that date. For time point data there will
    # be a gap of one record, so need to allow an appropriate gap.

    FREQUENCIES_WITH_ALLOWED_GAPS = {
        '6hrPt': Duration(hours=6),
        '3hrPt': Duration(hours=3),
        '1hrPt': Duration(hours=1),
    }
    default_tolerance = Duration(hours=0)
    tolerance = FREQUENCIES_WITH_ALLOWED_GAPS.get(default_tolerance)

    if (abs(new_start_date - end_date) <= tolerance) and new_end_date > end_date:
        # if checks pass, then this is an append operation, which
        # will be handled by another filter.
        return 'APPENDING'
    if new_end_date == start_date and new_start_date < start_date:
        return 'PREPENDING'
    return None


def x__calculate_extending_state__mutmut_40(var_dict, archived_data):
    model_file_info = PluginStore.instance().get_plugin().model_file_info()
    file_list = [os.path.split(file_name)[-1]
                 for date, file_list in list(archived_data.items())
                 for file_name in file_list
                 ]
    start_date, end_date = model_file_info.get_date_range(file_list, var_dict['frequency'])
    new_start_date, new_end_date = var_dict['date_range']

    # To be appending, the start date of the new data must be the same as
    # the end date of the previously published data, and the end date of
    # the new data must be after that date. For time point data there will
    # be a gap of one record, so need to allow an appropriate gap.

    FREQUENCIES_WITH_ALLOWED_GAPS = {
        '6hrPt': Duration(hours=6),
        '3hrPt': Duration(hours=3),
        '1hrPt': Duration(hours=1),
    }
    default_tolerance = Duration(hours=0)
    tolerance = FREQUENCIES_WITH_ALLOWED_GAPS.get(var_dict['frequency'], )

    if (abs(new_start_date - end_date) <= tolerance) and new_end_date > end_date:
        # if checks pass, then this is an append operation, which
        # will be handled by another filter.
        return 'APPENDING'
    if new_end_date == start_date and new_start_date < start_date:
        return 'PREPENDING'
    return None


def x__calculate_extending_state__mutmut_41(var_dict, archived_data):
    model_file_info = PluginStore.instance().get_plugin().model_file_info()
    file_list = [os.path.split(file_name)[-1]
                 for date, file_list in list(archived_data.items())
                 for file_name in file_list
                 ]
    start_date, end_date = model_file_info.get_date_range(file_list, var_dict['frequency'])
    new_start_date, new_end_date = var_dict['date_range']

    # To be appending, the start date of the new data must be the same as
    # the end date of the previously published data, and the end date of
    # the new data must be after that date. For time point data there will
    # be a gap of one record, so need to allow an appropriate gap.

    FREQUENCIES_WITH_ALLOWED_GAPS = {
        '6hrPt': Duration(hours=6),
        '3hrPt': Duration(hours=3),
        '1hrPt': Duration(hours=1),
    }
    default_tolerance = Duration(hours=0)
    tolerance = FREQUENCIES_WITH_ALLOWED_GAPS.get(var_dict['XXfrequencyXX'], default_tolerance)

    if (abs(new_start_date - end_date) <= tolerance) and new_end_date > end_date:
        # if checks pass, then this is an append operation, which
        # will be handled by another filter.
        return 'APPENDING'
    if new_end_date == start_date and new_start_date < start_date:
        return 'PREPENDING'
    return None


def x__calculate_extending_state__mutmut_42(var_dict, archived_data):
    model_file_info = PluginStore.instance().get_plugin().model_file_info()
    file_list = [os.path.split(file_name)[-1]
                 for date, file_list in list(archived_data.items())
                 for file_name in file_list
                 ]
    start_date, end_date = model_file_info.get_date_range(file_list, var_dict['frequency'])
    new_start_date, new_end_date = var_dict['date_range']

    # To be appending, the start date of the new data must be the same as
    # the end date of the previously published data, and the end date of
    # the new data must be after that date. For time point data there will
    # be a gap of one record, so need to allow an appropriate gap.

    FREQUENCIES_WITH_ALLOWED_GAPS = {
        '6hrPt': Duration(hours=6),
        '3hrPt': Duration(hours=3),
        '1hrPt': Duration(hours=1),
    }
    default_tolerance = Duration(hours=0)
    tolerance = FREQUENCIES_WITH_ALLOWED_GAPS.get(var_dict['FREQUENCY'], default_tolerance)

    if (abs(new_start_date - end_date) <= tolerance) and new_end_date > end_date:
        # if checks pass, then this is an append operation, which
        # will be handled by another filter.
        return 'APPENDING'
    if new_end_date == start_date and new_start_date < start_date:
        return 'PREPENDING'
    return None


def x__calculate_extending_state__mutmut_43(var_dict, archived_data):
    model_file_info = PluginStore.instance().get_plugin().model_file_info()
    file_list = [os.path.split(file_name)[-1]
                 for date, file_list in list(archived_data.items())
                 for file_name in file_list
                 ]
    start_date, end_date = model_file_info.get_date_range(file_list, var_dict['frequency'])
    new_start_date, new_end_date = var_dict['date_range']

    # To be appending, the start date of the new data must be the same as
    # the end date of the previously published data, and the end date of
    # the new data must be after that date. For time point data there will
    # be a gap of one record, so need to allow an appropriate gap.

    FREQUENCIES_WITH_ALLOWED_GAPS = {
        '6hrPt': Duration(hours=6),
        '3hrPt': Duration(hours=3),
        '1hrPt': Duration(hours=1),
    }
    default_tolerance = Duration(hours=0)
    tolerance = FREQUENCIES_WITH_ALLOWED_GAPS.get(var_dict['frequency'], default_tolerance)

    if (abs(new_start_date - end_date) <= tolerance) or new_end_date > end_date:
        # if checks pass, then this is an append operation, which
        # will be handled by another filter.
        return 'APPENDING'
    if new_end_date == start_date and new_start_date < start_date:
        return 'PREPENDING'
    return None


def x__calculate_extending_state__mutmut_44(var_dict, archived_data):
    model_file_info = PluginStore.instance().get_plugin().model_file_info()
    file_list = [os.path.split(file_name)[-1]
                 for date, file_list in list(archived_data.items())
                 for file_name in file_list
                 ]
    start_date, end_date = model_file_info.get_date_range(file_list, var_dict['frequency'])
    new_start_date, new_end_date = var_dict['date_range']

    # To be appending, the start date of the new data must be the same as
    # the end date of the previously published data, and the end date of
    # the new data must be after that date. For time point data there will
    # be a gap of one record, so need to allow an appropriate gap.

    FREQUENCIES_WITH_ALLOWED_GAPS = {
        '6hrPt': Duration(hours=6),
        '3hrPt': Duration(hours=3),
        '1hrPt': Duration(hours=1),
    }
    default_tolerance = Duration(hours=0)
    tolerance = FREQUENCIES_WITH_ALLOWED_GAPS.get(var_dict['frequency'], default_tolerance)

    if (abs(None) <= tolerance) and new_end_date > end_date:
        # if checks pass, then this is an append operation, which
        # will be handled by another filter.
        return 'APPENDING'
    if new_end_date == start_date and new_start_date < start_date:
        return 'PREPENDING'
    return None


def x__calculate_extending_state__mutmut_45(var_dict, archived_data):
    model_file_info = PluginStore.instance().get_plugin().model_file_info()
    file_list = [os.path.split(file_name)[-1]
                 for date, file_list in list(archived_data.items())
                 for file_name in file_list
                 ]
    start_date, end_date = model_file_info.get_date_range(file_list, var_dict['frequency'])
    new_start_date, new_end_date = var_dict['date_range']

    # To be appending, the start date of the new data must be the same as
    # the end date of the previously published data, and the end date of
    # the new data must be after that date. For time point data there will
    # be a gap of one record, so need to allow an appropriate gap.

    FREQUENCIES_WITH_ALLOWED_GAPS = {
        '6hrPt': Duration(hours=6),
        '3hrPt': Duration(hours=3),
        '1hrPt': Duration(hours=1),
    }
    default_tolerance = Duration(hours=0)
    tolerance = FREQUENCIES_WITH_ALLOWED_GAPS.get(var_dict['frequency'], default_tolerance)

    if (abs(new_start_date + end_date) <= tolerance) and new_end_date > end_date:
        # if checks pass, then this is an append operation, which
        # will be handled by another filter.
        return 'APPENDING'
    if new_end_date == start_date and new_start_date < start_date:
        return 'PREPENDING'
    return None


def x__calculate_extending_state__mutmut_46(var_dict, archived_data):
    model_file_info = PluginStore.instance().get_plugin().model_file_info()
    file_list = [os.path.split(file_name)[-1]
                 for date, file_list in list(archived_data.items())
                 for file_name in file_list
                 ]
    start_date, end_date = model_file_info.get_date_range(file_list, var_dict['frequency'])
    new_start_date, new_end_date = var_dict['date_range']

    # To be appending, the start date of the new data must be the same as
    # the end date of the previously published data, and the end date of
    # the new data must be after that date. For time point data there will
    # be a gap of one record, so need to allow an appropriate gap.

    FREQUENCIES_WITH_ALLOWED_GAPS = {
        '6hrPt': Duration(hours=6),
        '3hrPt': Duration(hours=3),
        '1hrPt': Duration(hours=1),
    }
    default_tolerance = Duration(hours=0)
    tolerance = FREQUENCIES_WITH_ALLOWED_GAPS.get(var_dict['frequency'], default_tolerance)

    if (abs(new_start_date - end_date) < tolerance) and new_end_date > end_date:
        # if checks pass, then this is an append operation, which
        # will be handled by another filter.
        return 'APPENDING'
    if new_end_date == start_date and new_start_date < start_date:
        return 'PREPENDING'
    return None


def x__calculate_extending_state__mutmut_47(var_dict, archived_data):
    model_file_info = PluginStore.instance().get_plugin().model_file_info()
    file_list = [os.path.split(file_name)[-1]
                 for date, file_list in list(archived_data.items())
                 for file_name in file_list
                 ]
    start_date, end_date = model_file_info.get_date_range(file_list, var_dict['frequency'])
    new_start_date, new_end_date = var_dict['date_range']

    # To be appending, the start date of the new data must be the same as
    # the end date of the previously published data, and the end date of
    # the new data must be after that date. For time point data there will
    # be a gap of one record, so need to allow an appropriate gap.

    FREQUENCIES_WITH_ALLOWED_GAPS = {
        '6hrPt': Duration(hours=6),
        '3hrPt': Duration(hours=3),
        '1hrPt': Duration(hours=1),
    }
    default_tolerance = Duration(hours=0)
    tolerance = FREQUENCIES_WITH_ALLOWED_GAPS.get(var_dict['frequency'], default_tolerance)

    if (abs(new_start_date - end_date) <= tolerance) and new_end_date >= end_date:
        # if checks pass, then this is an append operation, which
        # will be handled by another filter.
        return 'APPENDING'
    if new_end_date == start_date and new_start_date < start_date:
        return 'PREPENDING'
    return None


def x__calculate_extending_state__mutmut_48(var_dict, archived_data):
    model_file_info = PluginStore.instance().get_plugin().model_file_info()
    file_list = [os.path.split(file_name)[-1]
                 for date, file_list in list(archived_data.items())
                 for file_name in file_list
                 ]
    start_date, end_date = model_file_info.get_date_range(file_list, var_dict['frequency'])
    new_start_date, new_end_date = var_dict['date_range']

    # To be appending, the start date of the new data must be the same as
    # the end date of the previously published data, and the end date of
    # the new data must be after that date. For time point data there will
    # be a gap of one record, so need to allow an appropriate gap.

    FREQUENCIES_WITH_ALLOWED_GAPS = {
        '6hrPt': Duration(hours=6),
        '3hrPt': Duration(hours=3),
        '1hrPt': Duration(hours=1),
    }
    default_tolerance = Duration(hours=0)
    tolerance = FREQUENCIES_WITH_ALLOWED_GAPS.get(var_dict['frequency'], default_tolerance)

    if (abs(new_start_date - end_date) <= tolerance) and new_end_date > end_date:
        # if checks pass, then this is an append operation, which
        # will be handled by another filter.
        return 'XXAPPENDINGXX'
    if new_end_date == start_date and new_start_date < start_date:
        return 'PREPENDING'
    return None


def x__calculate_extending_state__mutmut_49(var_dict, archived_data):
    model_file_info = PluginStore.instance().get_plugin().model_file_info()
    file_list = [os.path.split(file_name)[-1]
                 for date, file_list in list(archived_data.items())
                 for file_name in file_list
                 ]
    start_date, end_date = model_file_info.get_date_range(file_list, var_dict['frequency'])
    new_start_date, new_end_date = var_dict['date_range']

    # To be appending, the start date of the new data must be the same as
    # the end date of the previously published data, and the end date of
    # the new data must be after that date. For time point data there will
    # be a gap of one record, so need to allow an appropriate gap.

    FREQUENCIES_WITH_ALLOWED_GAPS = {
        '6hrPt': Duration(hours=6),
        '3hrPt': Duration(hours=3),
        '1hrPt': Duration(hours=1),
    }
    default_tolerance = Duration(hours=0)
    tolerance = FREQUENCIES_WITH_ALLOWED_GAPS.get(var_dict['frequency'], default_tolerance)

    if (abs(new_start_date - end_date) <= tolerance) and new_end_date > end_date:
        # if checks pass, then this is an append operation, which
        # will be handled by another filter.
        return 'appending'
    if new_end_date == start_date and new_start_date < start_date:
        return 'PREPENDING'
    return None


def x__calculate_extending_state__mutmut_50(var_dict, archived_data):
    model_file_info = PluginStore.instance().get_plugin().model_file_info()
    file_list = [os.path.split(file_name)[-1]
                 for date, file_list in list(archived_data.items())
                 for file_name in file_list
                 ]
    start_date, end_date = model_file_info.get_date_range(file_list, var_dict['frequency'])
    new_start_date, new_end_date = var_dict['date_range']

    # To be appending, the start date of the new data must be the same as
    # the end date of the previously published data, and the end date of
    # the new data must be after that date. For time point data there will
    # be a gap of one record, so need to allow an appropriate gap.

    FREQUENCIES_WITH_ALLOWED_GAPS = {
        '6hrPt': Duration(hours=6),
        '3hrPt': Duration(hours=3),
        '1hrPt': Duration(hours=1),
    }
    default_tolerance = Duration(hours=0)
    tolerance = FREQUENCIES_WITH_ALLOWED_GAPS.get(var_dict['frequency'], default_tolerance)

    if (abs(new_start_date - end_date) <= tolerance) and new_end_date > end_date:
        # if checks pass, then this is an append operation, which
        # will be handled by another filter.
        return 'APPENDING'
    if new_end_date == start_date or new_start_date < start_date:
        return 'PREPENDING'
    return None


def x__calculate_extending_state__mutmut_51(var_dict, archived_data):
    model_file_info = PluginStore.instance().get_plugin().model_file_info()
    file_list = [os.path.split(file_name)[-1]
                 for date, file_list in list(archived_data.items())
                 for file_name in file_list
                 ]
    start_date, end_date = model_file_info.get_date_range(file_list, var_dict['frequency'])
    new_start_date, new_end_date = var_dict['date_range']

    # To be appending, the start date of the new data must be the same as
    # the end date of the previously published data, and the end date of
    # the new data must be after that date. For time point data there will
    # be a gap of one record, so need to allow an appropriate gap.

    FREQUENCIES_WITH_ALLOWED_GAPS = {
        '6hrPt': Duration(hours=6),
        '3hrPt': Duration(hours=3),
        '1hrPt': Duration(hours=1),
    }
    default_tolerance = Duration(hours=0)
    tolerance = FREQUENCIES_WITH_ALLOWED_GAPS.get(var_dict['frequency'], default_tolerance)

    if (abs(new_start_date - end_date) <= tolerance) and new_end_date > end_date:
        # if checks pass, then this is an append operation, which
        # will be handled by another filter.
        return 'APPENDING'
    if new_end_date != start_date and new_start_date < start_date:
        return 'PREPENDING'
    return None


def x__calculate_extending_state__mutmut_52(var_dict, archived_data):
    model_file_info = PluginStore.instance().get_plugin().model_file_info()
    file_list = [os.path.split(file_name)[-1]
                 for date, file_list in list(archived_data.items())
                 for file_name in file_list
                 ]
    start_date, end_date = model_file_info.get_date_range(file_list, var_dict['frequency'])
    new_start_date, new_end_date = var_dict['date_range']

    # To be appending, the start date of the new data must be the same as
    # the end date of the previously published data, and the end date of
    # the new data must be after that date. For time point data there will
    # be a gap of one record, so need to allow an appropriate gap.

    FREQUENCIES_WITH_ALLOWED_GAPS = {
        '6hrPt': Duration(hours=6),
        '3hrPt': Duration(hours=3),
        '1hrPt': Duration(hours=1),
    }
    default_tolerance = Duration(hours=0)
    tolerance = FREQUENCIES_WITH_ALLOWED_GAPS.get(var_dict['frequency'], default_tolerance)

    if (abs(new_start_date - end_date) <= tolerance) and new_end_date > end_date:
        # if checks pass, then this is an append operation, which
        # will be handled by another filter.
        return 'APPENDING'
    if new_end_date == start_date and new_start_date <= start_date:
        return 'PREPENDING'
    return None


def x__calculate_extending_state__mutmut_53(var_dict, archived_data):
    model_file_info = PluginStore.instance().get_plugin().model_file_info()
    file_list = [os.path.split(file_name)[-1]
                 for date, file_list in list(archived_data.items())
                 for file_name in file_list
                 ]
    start_date, end_date = model_file_info.get_date_range(file_list, var_dict['frequency'])
    new_start_date, new_end_date = var_dict['date_range']

    # To be appending, the start date of the new data must be the same as
    # the end date of the previously published data, and the end date of
    # the new data must be after that date. For time point data there will
    # be a gap of one record, so need to allow an appropriate gap.

    FREQUENCIES_WITH_ALLOWED_GAPS = {
        '6hrPt': Duration(hours=6),
        '3hrPt': Duration(hours=3),
        '1hrPt': Duration(hours=1),
    }
    default_tolerance = Duration(hours=0)
    tolerance = FREQUENCIES_WITH_ALLOWED_GAPS.get(var_dict['frequency'], default_tolerance)

    if (abs(new_start_date - end_date) <= tolerance) and new_end_date > end_date:
        # if checks pass, then this is an append operation, which
        # will be handled by another filter.
        return 'APPENDING'
    if new_end_date == start_date and new_start_date < start_date:
        return 'XXPREPENDINGXX'
    return None


def x__calculate_extending_state__mutmut_54(var_dict, archived_data):
    model_file_info = PluginStore.instance().get_plugin().model_file_info()
    file_list = [os.path.split(file_name)[-1]
                 for date, file_list in list(archived_data.items())
                 for file_name in file_list
                 ]
    start_date, end_date = model_file_info.get_date_range(file_list, var_dict['frequency'])
    new_start_date, new_end_date = var_dict['date_range']

    # To be appending, the start date of the new data must be the same as
    # the end date of the previously published data, and the end date of
    # the new data must be after that date. For time point data there will
    # be a gap of one record, so need to allow an appropriate gap.

    FREQUENCIES_WITH_ALLOWED_GAPS = {
        '6hrPt': Duration(hours=6),
        '3hrPt': Duration(hours=3),
        '1hrPt': Duration(hours=1),
    }
    default_tolerance = Duration(hours=0)
    tolerance = FREQUENCIES_WITH_ALLOWED_GAPS.get(var_dict['frequency'], default_tolerance)

    if (abs(new_start_date - end_date) <= tolerance) and new_end_date > end_date:
        # if checks pass, then this is an append operation, which
        # will be handled by another filter.
        return 'APPENDING'
    if new_end_date == start_date and new_start_date < start_date:
        return 'prepending'
    return None

x__calculate_extending_state__mutmut_mutants : ClassVar[MutantDict] = {
'x__calculate_extending_state__mutmut_1': x__calculate_extending_state__mutmut_1, 
    'x__calculate_extending_state__mutmut_2': x__calculate_extending_state__mutmut_2, 
    'x__calculate_extending_state__mutmut_3': x__calculate_extending_state__mutmut_3, 
    'x__calculate_extending_state__mutmut_4': x__calculate_extending_state__mutmut_4, 
    'x__calculate_extending_state__mutmut_5': x__calculate_extending_state__mutmut_5, 
    'x__calculate_extending_state__mutmut_6': x__calculate_extending_state__mutmut_6, 
    'x__calculate_extending_state__mutmut_7': x__calculate_extending_state__mutmut_7, 
    'x__calculate_extending_state__mutmut_8': x__calculate_extending_state__mutmut_8, 
    'x__calculate_extending_state__mutmut_9': x__calculate_extending_state__mutmut_9, 
    'x__calculate_extending_state__mutmut_10': x__calculate_extending_state__mutmut_10, 
    'x__calculate_extending_state__mutmut_11': x__calculate_extending_state__mutmut_11, 
    'x__calculate_extending_state__mutmut_12': x__calculate_extending_state__mutmut_12, 
    'x__calculate_extending_state__mutmut_13': x__calculate_extending_state__mutmut_13, 
    'x__calculate_extending_state__mutmut_14': x__calculate_extending_state__mutmut_14, 
    'x__calculate_extending_state__mutmut_15': x__calculate_extending_state__mutmut_15, 
    'x__calculate_extending_state__mutmut_16': x__calculate_extending_state__mutmut_16, 
    'x__calculate_extending_state__mutmut_17': x__calculate_extending_state__mutmut_17, 
    'x__calculate_extending_state__mutmut_18': x__calculate_extending_state__mutmut_18, 
    'x__calculate_extending_state__mutmut_19': x__calculate_extending_state__mutmut_19, 
    'x__calculate_extending_state__mutmut_20': x__calculate_extending_state__mutmut_20, 
    'x__calculate_extending_state__mutmut_21': x__calculate_extending_state__mutmut_21, 
    'x__calculate_extending_state__mutmut_22': x__calculate_extending_state__mutmut_22, 
    'x__calculate_extending_state__mutmut_23': x__calculate_extending_state__mutmut_23, 
    'x__calculate_extending_state__mutmut_24': x__calculate_extending_state__mutmut_24, 
    'x__calculate_extending_state__mutmut_25': x__calculate_extending_state__mutmut_25, 
    'x__calculate_extending_state__mutmut_26': x__calculate_extending_state__mutmut_26, 
    'x__calculate_extending_state__mutmut_27': x__calculate_extending_state__mutmut_27, 
    'x__calculate_extending_state__mutmut_28': x__calculate_extending_state__mutmut_28, 
    'x__calculate_extending_state__mutmut_29': x__calculate_extending_state__mutmut_29, 
    'x__calculate_extending_state__mutmut_30': x__calculate_extending_state__mutmut_30, 
    'x__calculate_extending_state__mutmut_31': x__calculate_extending_state__mutmut_31, 
    'x__calculate_extending_state__mutmut_32': x__calculate_extending_state__mutmut_32, 
    'x__calculate_extending_state__mutmut_33': x__calculate_extending_state__mutmut_33, 
    'x__calculate_extending_state__mutmut_34': x__calculate_extending_state__mutmut_34, 
    'x__calculate_extending_state__mutmut_35': x__calculate_extending_state__mutmut_35, 
    'x__calculate_extending_state__mutmut_36': x__calculate_extending_state__mutmut_36, 
    'x__calculate_extending_state__mutmut_37': x__calculate_extending_state__mutmut_37, 
    'x__calculate_extending_state__mutmut_38': x__calculate_extending_state__mutmut_38, 
    'x__calculate_extending_state__mutmut_39': x__calculate_extending_state__mutmut_39, 
    'x__calculate_extending_state__mutmut_40': x__calculate_extending_state__mutmut_40, 
    'x__calculate_extending_state__mutmut_41': x__calculate_extending_state__mutmut_41, 
    'x__calculate_extending_state__mutmut_42': x__calculate_extending_state__mutmut_42, 
    'x__calculate_extending_state__mutmut_43': x__calculate_extending_state__mutmut_43, 
    'x__calculate_extending_state__mutmut_44': x__calculate_extending_state__mutmut_44, 
    'x__calculate_extending_state__mutmut_45': x__calculate_extending_state__mutmut_45, 
    'x__calculate_extending_state__mutmut_46': x__calculate_extending_state__mutmut_46, 
    'x__calculate_extending_state__mutmut_47': x__calculate_extending_state__mutmut_47, 
    'x__calculate_extending_state__mutmut_48': x__calculate_extending_state__mutmut_48, 
    'x__calculate_extending_state__mutmut_49': x__calculate_extending_state__mutmut_49, 
    'x__calculate_extending_state__mutmut_50': x__calculate_extending_state__mutmut_50, 
    'x__calculate_extending_state__mutmut_51': x__calculate_extending_state__mutmut_51, 
    'x__calculate_extending_state__mutmut_52': x__calculate_extending_state__mutmut_52, 
    'x__calculate_extending_state__mutmut_53': x__calculate_extending_state__mutmut_53, 
    'x__calculate_extending_state__mutmut_54': x__calculate_extending_state__mutmut_54
}

def _calculate_extending_state(*args, **kwargs):
    result = _mutmut_trampoline(x__calculate_extending_state__mutmut_orig, x__calculate_extending_state__mutmut_mutants, args, kwargs)
    return result 

_calculate_extending_state.__signature__ = _mutmut_signature(x__calculate_extending_state__mutmut_orig)
x__calculate_extending_state__mutmut_orig.__name__ = 'x__calculate_extending_state'


def x_check_state_recovery_continuation__mutmut_orig(var_dict):
    """
    Use the files to archive and files already archived to
    checker whether this archiving operation is continuing from
    a previous unfinished archiving operation.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this |MIP output variable| required to archive the relevant
        |output netCDF files|.

    Returns
    -------
    : str
        The type of archiving operation required.
    """
    stored_data = var_dict['stored_data']
    try:
        unpublished_data = stored_data['EMBARGOED']
    except KeyError:
        return None
    if not unpublished_data:
        return None

    # calculate time range of data
    model_file_info = PluginStore.instance().get_plugin().model_file_info()
    file_list = [os.path.split(f1)[-1]
                 for dt, dt_list in list(unpublished_data.items())
                 for f1 in dt_list
                 ]
    if not file_list:
        return None
    start_dt, end_dt = model_file_info.get_date_range(file_list, var_dict['frequency'])
    new_data_start, new_data_end = var_dict['date_range']

    # for this to be a match to recovery mode, the data already in mass must
    # be a subset of the data to be published.
    if new_data_start <= start_dt and new_data_end >= end_dt:
        return 'PROCESSING_CONTINUATION'

    return None


def x_check_state_recovery_continuation__mutmut_1(var_dict):
    """
    Use the files to archive and files already archived to
    checker whether this archiving operation is continuing from
    a previous unfinished archiving operation.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this |MIP output variable| required to archive the relevant
        |output netCDF files|.

    Returns
    -------
    : str
        The type of archiving operation required.
    """
    stored_data = None
    try:
        unpublished_data = stored_data['EMBARGOED']
    except KeyError:
        return None
    if not unpublished_data:
        return None

    # calculate time range of data
    model_file_info = PluginStore.instance().get_plugin().model_file_info()
    file_list = [os.path.split(f1)[-1]
                 for dt, dt_list in list(unpublished_data.items())
                 for f1 in dt_list
                 ]
    if not file_list:
        return None
    start_dt, end_dt = model_file_info.get_date_range(file_list, var_dict['frequency'])
    new_data_start, new_data_end = var_dict['date_range']

    # for this to be a match to recovery mode, the data already in mass must
    # be a subset of the data to be published.
    if new_data_start <= start_dt and new_data_end >= end_dt:
        return 'PROCESSING_CONTINUATION'

    return None


def x_check_state_recovery_continuation__mutmut_2(var_dict):
    """
    Use the files to archive and files already archived to
    checker whether this archiving operation is continuing from
    a previous unfinished archiving operation.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this |MIP output variable| required to archive the relevant
        |output netCDF files|.

    Returns
    -------
    : str
        The type of archiving operation required.
    """
    stored_data = var_dict['XXstored_dataXX']
    try:
        unpublished_data = stored_data['EMBARGOED']
    except KeyError:
        return None
    if not unpublished_data:
        return None

    # calculate time range of data
    model_file_info = PluginStore.instance().get_plugin().model_file_info()
    file_list = [os.path.split(f1)[-1]
                 for dt, dt_list in list(unpublished_data.items())
                 for f1 in dt_list
                 ]
    if not file_list:
        return None
    start_dt, end_dt = model_file_info.get_date_range(file_list, var_dict['frequency'])
    new_data_start, new_data_end = var_dict['date_range']

    # for this to be a match to recovery mode, the data already in mass must
    # be a subset of the data to be published.
    if new_data_start <= start_dt and new_data_end >= end_dt:
        return 'PROCESSING_CONTINUATION'

    return None


def x_check_state_recovery_continuation__mutmut_3(var_dict):
    """
    Use the files to archive and files already archived to
    checker whether this archiving operation is continuing from
    a previous unfinished archiving operation.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this |MIP output variable| required to archive the relevant
        |output netCDF files|.

    Returns
    -------
    : str
        The type of archiving operation required.
    """
    stored_data = var_dict['STORED_DATA']
    try:
        unpublished_data = stored_data['EMBARGOED']
    except KeyError:
        return None
    if not unpublished_data:
        return None

    # calculate time range of data
    model_file_info = PluginStore.instance().get_plugin().model_file_info()
    file_list = [os.path.split(f1)[-1]
                 for dt, dt_list in list(unpublished_data.items())
                 for f1 in dt_list
                 ]
    if not file_list:
        return None
    start_dt, end_dt = model_file_info.get_date_range(file_list, var_dict['frequency'])
    new_data_start, new_data_end = var_dict['date_range']

    # for this to be a match to recovery mode, the data already in mass must
    # be a subset of the data to be published.
    if new_data_start <= start_dt and new_data_end >= end_dt:
        return 'PROCESSING_CONTINUATION'

    return None


def x_check_state_recovery_continuation__mutmut_4(var_dict):
    """
    Use the files to archive and files already archived to
    checker whether this archiving operation is continuing from
    a previous unfinished archiving operation.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this |MIP output variable| required to archive the relevant
        |output netCDF files|.

    Returns
    -------
    : str
        The type of archiving operation required.
    """
    stored_data = var_dict['stored_data']
    try:
        unpublished_data = None
    except KeyError:
        return None
    if not unpublished_data:
        return None

    # calculate time range of data
    model_file_info = PluginStore.instance().get_plugin().model_file_info()
    file_list = [os.path.split(f1)[-1]
                 for dt, dt_list in list(unpublished_data.items())
                 for f1 in dt_list
                 ]
    if not file_list:
        return None
    start_dt, end_dt = model_file_info.get_date_range(file_list, var_dict['frequency'])
    new_data_start, new_data_end = var_dict['date_range']

    # for this to be a match to recovery mode, the data already in mass must
    # be a subset of the data to be published.
    if new_data_start <= start_dt and new_data_end >= end_dt:
        return 'PROCESSING_CONTINUATION'

    return None


def x_check_state_recovery_continuation__mutmut_5(var_dict):
    """
    Use the files to archive and files already archived to
    checker whether this archiving operation is continuing from
    a previous unfinished archiving operation.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this |MIP output variable| required to archive the relevant
        |output netCDF files|.

    Returns
    -------
    : str
        The type of archiving operation required.
    """
    stored_data = var_dict['stored_data']
    try:
        unpublished_data = stored_data['XXEMBARGOEDXX']
    except KeyError:
        return None
    if not unpublished_data:
        return None

    # calculate time range of data
    model_file_info = PluginStore.instance().get_plugin().model_file_info()
    file_list = [os.path.split(f1)[-1]
                 for dt, dt_list in list(unpublished_data.items())
                 for f1 in dt_list
                 ]
    if not file_list:
        return None
    start_dt, end_dt = model_file_info.get_date_range(file_list, var_dict['frequency'])
    new_data_start, new_data_end = var_dict['date_range']

    # for this to be a match to recovery mode, the data already in mass must
    # be a subset of the data to be published.
    if new_data_start <= start_dt and new_data_end >= end_dt:
        return 'PROCESSING_CONTINUATION'

    return None


def x_check_state_recovery_continuation__mutmut_6(var_dict):
    """
    Use the files to archive and files already archived to
    checker whether this archiving operation is continuing from
    a previous unfinished archiving operation.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this |MIP output variable| required to archive the relevant
        |output netCDF files|.

    Returns
    -------
    : str
        The type of archiving operation required.
    """
    stored_data = var_dict['stored_data']
    try:
        unpublished_data = stored_data['embargoed']
    except KeyError:
        return None
    if not unpublished_data:
        return None

    # calculate time range of data
    model_file_info = PluginStore.instance().get_plugin().model_file_info()
    file_list = [os.path.split(f1)[-1]
                 for dt, dt_list in list(unpublished_data.items())
                 for f1 in dt_list
                 ]
    if not file_list:
        return None
    start_dt, end_dt = model_file_info.get_date_range(file_list, var_dict['frequency'])
    new_data_start, new_data_end = var_dict['date_range']

    # for this to be a match to recovery mode, the data already in mass must
    # be a subset of the data to be published.
    if new_data_start <= start_dt and new_data_end >= end_dt:
        return 'PROCESSING_CONTINUATION'

    return None


def x_check_state_recovery_continuation__mutmut_7(var_dict):
    """
    Use the files to archive and files already archived to
    checker whether this archiving operation is continuing from
    a previous unfinished archiving operation.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this |MIP output variable| required to archive the relevant
        |output netCDF files|.

    Returns
    -------
    : str
        The type of archiving operation required.
    """
    stored_data = var_dict['stored_data']
    try:
        unpublished_data = stored_data['EMBARGOED']
    except KeyError:
        return None
    if unpublished_data:
        return None

    # calculate time range of data
    model_file_info = PluginStore.instance().get_plugin().model_file_info()
    file_list = [os.path.split(f1)[-1]
                 for dt, dt_list in list(unpublished_data.items())
                 for f1 in dt_list
                 ]
    if not file_list:
        return None
    start_dt, end_dt = model_file_info.get_date_range(file_list, var_dict['frequency'])
    new_data_start, new_data_end = var_dict['date_range']

    # for this to be a match to recovery mode, the data already in mass must
    # be a subset of the data to be published.
    if new_data_start <= start_dt and new_data_end >= end_dt:
        return 'PROCESSING_CONTINUATION'

    return None


def x_check_state_recovery_continuation__mutmut_8(var_dict):
    """
    Use the files to archive and files already archived to
    checker whether this archiving operation is continuing from
    a previous unfinished archiving operation.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this |MIP output variable| required to archive the relevant
        |output netCDF files|.

    Returns
    -------
    : str
        The type of archiving operation required.
    """
    stored_data = var_dict['stored_data']
    try:
        unpublished_data = stored_data['EMBARGOED']
    except KeyError:
        return None
    if not unpublished_data:
        return None

    # calculate time range of data
    model_file_info = None
    file_list = [os.path.split(f1)[-1]
                 for dt, dt_list in list(unpublished_data.items())
                 for f1 in dt_list
                 ]
    if not file_list:
        return None
    start_dt, end_dt = model_file_info.get_date_range(file_list, var_dict['frequency'])
    new_data_start, new_data_end = var_dict['date_range']

    # for this to be a match to recovery mode, the data already in mass must
    # be a subset of the data to be published.
    if new_data_start <= start_dt and new_data_end >= end_dt:
        return 'PROCESSING_CONTINUATION'

    return None


def x_check_state_recovery_continuation__mutmut_9(var_dict):
    """
    Use the files to archive and files already archived to
    checker whether this archiving operation is continuing from
    a previous unfinished archiving operation.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this |MIP output variable| required to archive the relevant
        |output netCDF files|.

    Returns
    -------
    : str
        The type of archiving operation required.
    """
    stored_data = var_dict['stored_data']
    try:
        unpublished_data = stored_data['EMBARGOED']
    except KeyError:
        return None
    if not unpublished_data:
        return None

    # calculate time range of data
    model_file_info = PluginStore.instance().get_plugin().model_file_info()
    file_list = None
    if not file_list:
        return None
    start_dt, end_dt = model_file_info.get_date_range(file_list, var_dict['frequency'])
    new_data_start, new_data_end = var_dict['date_range']

    # for this to be a match to recovery mode, the data already in mass must
    # be a subset of the data to be published.
    if new_data_start <= start_dt and new_data_end >= end_dt:
        return 'PROCESSING_CONTINUATION'

    return None


def x_check_state_recovery_continuation__mutmut_10(var_dict):
    """
    Use the files to archive and files already archived to
    checker whether this archiving operation is continuing from
    a previous unfinished archiving operation.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this |MIP output variable| required to archive the relevant
        |output netCDF files|.

    Returns
    -------
    : str
        The type of archiving operation required.
    """
    stored_data = var_dict['stored_data']
    try:
        unpublished_data = stored_data['EMBARGOED']
    except KeyError:
        return None
    if not unpublished_data:
        return None

    # calculate time range of data
    model_file_info = PluginStore.instance().get_plugin().model_file_info()
    file_list = [os.path.split(None)[-1]
                 for dt, dt_list in list(unpublished_data.items())
                 for f1 in dt_list
                 ]
    if not file_list:
        return None
    start_dt, end_dt = model_file_info.get_date_range(file_list, var_dict['frequency'])
    new_data_start, new_data_end = var_dict['date_range']

    # for this to be a match to recovery mode, the data already in mass must
    # be a subset of the data to be published.
    if new_data_start <= start_dt and new_data_end >= end_dt:
        return 'PROCESSING_CONTINUATION'

    return None


def x_check_state_recovery_continuation__mutmut_11(var_dict):
    """
    Use the files to archive and files already archived to
    checker whether this archiving operation is continuing from
    a previous unfinished archiving operation.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this |MIP output variable| required to archive the relevant
        |output netCDF files|.

    Returns
    -------
    : str
        The type of archiving operation required.
    """
    stored_data = var_dict['stored_data']
    try:
        unpublished_data = stored_data['EMBARGOED']
    except KeyError:
        return None
    if not unpublished_data:
        return None

    # calculate time range of data
    model_file_info = PluginStore.instance().get_plugin().model_file_info()
    file_list = [os.path.split(f1)[+1]
                 for dt, dt_list in list(unpublished_data.items())
                 for f1 in dt_list
                 ]
    if not file_list:
        return None
    start_dt, end_dt = model_file_info.get_date_range(file_list, var_dict['frequency'])
    new_data_start, new_data_end = var_dict['date_range']

    # for this to be a match to recovery mode, the data already in mass must
    # be a subset of the data to be published.
    if new_data_start <= start_dt and new_data_end >= end_dt:
        return 'PROCESSING_CONTINUATION'

    return None


def x_check_state_recovery_continuation__mutmut_12(var_dict):
    """
    Use the files to archive and files already archived to
    checker whether this archiving operation is continuing from
    a previous unfinished archiving operation.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this |MIP output variable| required to archive the relevant
        |output netCDF files|.

    Returns
    -------
    : str
        The type of archiving operation required.
    """
    stored_data = var_dict['stored_data']
    try:
        unpublished_data = stored_data['EMBARGOED']
    except KeyError:
        return None
    if not unpublished_data:
        return None

    # calculate time range of data
    model_file_info = PluginStore.instance().get_plugin().model_file_info()
    file_list = [os.path.split(f1)[-2]
                 for dt, dt_list in list(unpublished_data.items())
                 for f1 in dt_list
                 ]
    if not file_list:
        return None
    start_dt, end_dt = model_file_info.get_date_range(file_list, var_dict['frequency'])
    new_data_start, new_data_end = var_dict['date_range']

    # for this to be a match to recovery mode, the data already in mass must
    # be a subset of the data to be published.
    if new_data_start <= start_dt and new_data_end >= end_dt:
        return 'PROCESSING_CONTINUATION'

    return None


def x_check_state_recovery_continuation__mutmut_13(var_dict):
    """
    Use the files to archive and files already archived to
    checker whether this archiving operation is continuing from
    a previous unfinished archiving operation.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this |MIP output variable| required to archive the relevant
        |output netCDF files|.

    Returns
    -------
    : str
        The type of archiving operation required.
    """
    stored_data = var_dict['stored_data']
    try:
        unpublished_data = stored_data['EMBARGOED']
    except KeyError:
        return None
    if not unpublished_data:
        return None

    # calculate time range of data
    model_file_info = PluginStore.instance().get_plugin().model_file_info()
    file_list = [os.path.split(f1)[-1]
                 for dt, dt_list in list(None)
                 for f1 in dt_list
                 ]
    if not file_list:
        return None
    start_dt, end_dt = model_file_info.get_date_range(file_list, var_dict['frequency'])
    new_data_start, new_data_end = var_dict['date_range']

    # for this to be a match to recovery mode, the data already in mass must
    # be a subset of the data to be published.
    if new_data_start <= start_dt and new_data_end >= end_dt:
        return 'PROCESSING_CONTINUATION'

    return None


def x_check_state_recovery_continuation__mutmut_14(var_dict):
    """
    Use the files to archive and files already archived to
    checker whether this archiving operation is continuing from
    a previous unfinished archiving operation.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this |MIP output variable| required to archive the relevant
        |output netCDF files|.

    Returns
    -------
    : str
        The type of archiving operation required.
    """
    stored_data = var_dict['stored_data']
    try:
        unpublished_data = stored_data['EMBARGOED']
    except KeyError:
        return None
    if not unpublished_data:
        return None

    # calculate time range of data
    model_file_info = PluginStore.instance().get_plugin().model_file_info()
    file_list = [os.path.split(f1)[-1]
                 for dt, dt_list in list(unpublished_data.items())
                 for f1 in dt_list
                 ]
    if file_list:
        return None
    start_dt, end_dt = model_file_info.get_date_range(file_list, var_dict['frequency'])
    new_data_start, new_data_end = var_dict['date_range']

    # for this to be a match to recovery mode, the data already in mass must
    # be a subset of the data to be published.
    if new_data_start <= start_dt and new_data_end >= end_dt:
        return 'PROCESSING_CONTINUATION'

    return None


def x_check_state_recovery_continuation__mutmut_15(var_dict):
    """
    Use the files to archive and files already archived to
    checker whether this archiving operation is continuing from
    a previous unfinished archiving operation.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this |MIP output variable| required to archive the relevant
        |output netCDF files|.

    Returns
    -------
    : str
        The type of archiving operation required.
    """
    stored_data = var_dict['stored_data']
    try:
        unpublished_data = stored_data['EMBARGOED']
    except KeyError:
        return None
    if not unpublished_data:
        return None

    # calculate time range of data
    model_file_info = PluginStore.instance().get_plugin().model_file_info()
    file_list = [os.path.split(f1)[-1]
                 for dt, dt_list in list(unpublished_data.items())
                 for f1 in dt_list
                 ]
    if not file_list:
        return None
    start_dt, end_dt = None
    new_data_start, new_data_end = var_dict['date_range']

    # for this to be a match to recovery mode, the data already in mass must
    # be a subset of the data to be published.
    if new_data_start <= start_dt and new_data_end >= end_dt:
        return 'PROCESSING_CONTINUATION'

    return None


def x_check_state_recovery_continuation__mutmut_16(var_dict):
    """
    Use the files to archive and files already archived to
    checker whether this archiving operation is continuing from
    a previous unfinished archiving operation.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this |MIP output variable| required to archive the relevant
        |output netCDF files|.

    Returns
    -------
    : str
        The type of archiving operation required.
    """
    stored_data = var_dict['stored_data']
    try:
        unpublished_data = stored_data['EMBARGOED']
    except KeyError:
        return None
    if not unpublished_data:
        return None

    # calculate time range of data
    model_file_info = PluginStore.instance().get_plugin().model_file_info()
    file_list = [os.path.split(f1)[-1]
                 for dt, dt_list in list(unpublished_data.items())
                 for f1 in dt_list
                 ]
    if not file_list:
        return None
    start_dt, end_dt = model_file_info.get_date_range(None, var_dict['frequency'])
    new_data_start, new_data_end = var_dict['date_range']

    # for this to be a match to recovery mode, the data already in mass must
    # be a subset of the data to be published.
    if new_data_start <= start_dt and new_data_end >= end_dt:
        return 'PROCESSING_CONTINUATION'

    return None


def x_check_state_recovery_continuation__mutmut_17(var_dict):
    """
    Use the files to archive and files already archived to
    checker whether this archiving operation is continuing from
    a previous unfinished archiving operation.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this |MIP output variable| required to archive the relevant
        |output netCDF files|.

    Returns
    -------
    : str
        The type of archiving operation required.
    """
    stored_data = var_dict['stored_data']
    try:
        unpublished_data = stored_data['EMBARGOED']
    except KeyError:
        return None
    if not unpublished_data:
        return None

    # calculate time range of data
    model_file_info = PluginStore.instance().get_plugin().model_file_info()
    file_list = [os.path.split(f1)[-1]
                 for dt, dt_list in list(unpublished_data.items())
                 for f1 in dt_list
                 ]
    if not file_list:
        return None
    start_dt, end_dt = model_file_info.get_date_range(file_list, None)
    new_data_start, new_data_end = var_dict['date_range']

    # for this to be a match to recovery mode, the data already in mass must
    # be a subset of the data to be published.
    if new_data_start <= start_dt and new_data_end >= end_dt:
        return 'PROCESSING_CONTINUATION'

    return None


def x_check_state_recovery_continuation__mutmut_18(var_dict):
    """
    Use the files to archive and files already archived to
    checker whether this archiving operation is continuing from
    a previous unfinished archiving operation.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this |MIP output variable| required to archive the relevant
        |output netCDF files|.

    Returns
    -------
    : str
        The type of archiving operation required.
    """
    stored_data = var_dict['stored_data']
    try:
        unpublished_data = stored_data['EMBARGOED']
    except KeyError:
        return None
    if not unpublished_data:
        return None

    # calculate time range of data
    model_file_info = PluginStore.instance().get_plugin().model_file_info()
    file_list = [os.path.split(f1)[-1]
                 for dt, dt_list in list(unpublished_data.items())
                 for f1 in dt_list
                 ]
    if not file_list:
        return None
    start_dt, end_dt = model_file_info.get_date_range(var_dict['frequency'])
    new_data_start, new_data_end = var_dict['date_range']

    # for this to be a match to recovery mode, the data already in mass must
    # be a subset of the data to be published.
    if new_data_start <= start_dt and new_data_end >= end_dt:
        return 'PROCESSING_CONTINUATION'

    return None


def x_check_state_recovery_continuation__mutmut_19(var_dict):
    """
    Use the files to archive and files already archived to
    checker whether this archiving operation is continuing from
    a previous unfinished archiving operation.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this |MIP output variable| required to archive the relevant
        |output netCDF files|.

    Returns
    -------
    : str
        The type of archiving operation required.
    """
    stored_data = var_dict['stored_data']
    try:
        unpublished_data = stored_data['EMBARGOED']
    except KeyError:
        return None
    if not unpublished_data:
        return None

    # calculate time range of data
    model_file_info = PluginStore.instance().get_plugin().model_file_info()
    file_list = [os.path.split(f1)[-1]
                 for dt, dt_list in list(unpublished_data.items())
                 for f1 in dt_list
                 ]
    if not file_list:
        return None
    start_dt, end_dt = model_file_info.get_date_range(file_list, )
    new_data_start, new_data_end = var_dict['date_range']

    # for this to be a match to recovery mode, the data already in mass must
    # be a subset of the data to be published.
    if new_data_start <= start_dt and new_data_end >= end_dt:
        return 'PROCESSING_CONTINUATION'

    return None


def x_check_state_recovery_continuation__mutmut_20(var_dict):
    """
    Use the files to archive and files already archived to
    checker whether this archiving operation is continuing from
    a previous unfinished archiving operation.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this |MIP output variable| required to archive the relevant
        |output netCDF files|.

    Returns
    -------
    : str
        The type of archiving operation required.
    """
    stored_data = var_dict['stored_data']
    try:
        unpublished_data = stored_data['EMBARGOED']
    except KeyError:
        return None
    if not unpublished_data:
        return None

    # calculate time range of data
    model_file_info = PluginStore.instance().get_plugin().model_file_info()
    file_list = [os.path.split(f1)[-1]
                 for dt, dt_list in list(unpublished_data.items())
                 for f1 in dt_list
                 ]
    if not file_list:
        return None
    start_dt, end_dt = model_file_info.get_date_range(file_list, var_dict['XXfrequencyXX'])
    new_data_start, new_data_end = var_dict['date_range']

    # for this to be a match to recovery mode, the data already in mass must
    # be a subset of the data to be published.
    if new_data_start <= start_dt and new_data_end >= end_dt:
        return 'PROCESSING_CONTINUATION'

    return None


def x_check_state_recovery_continuation__mutmut_21(var_dict):
    """
    Use the files to archive and files already archived to
    checker whether this archiving operation is continuing from
    a previous unfinished archiving operation.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this |MIP output variable| required to archive the relevant
        |output netCDF files|.

    Returns
    -------
    : str
        The type of archiving operation required.
    """
    stored_data = var_dict['stored_data']
    try:
        unpublished_data = stored_data['EMBARGOED']
    except KeyError:
        return None
    if not unpublished_data:
        return None

    # calculate time range of data
    model_file_info = PluginStore.instance().get_plugin().model_file_info()
    file_list = [os.path.split(f1)[-1]
                 for dt, dt_list in list(unpublished_data.items())
                 for f1 in dt_list
                 ]
    if not file_list:
        return None
    start_dt, end_dt = model_file_info.get_date_range(file_list, var_dict['FREQUENCY'])
    new_data_start, new_data_end = var_dict['date_range']

    # for this to be a match to recovery mode, the data already in mass must
    # be a subset of the data to be published.
    if new_data_start <= start_dt and new_data_end >= end_dt:
        return 'PROCESSING_CONTINUATION'

    return None


def x_check_state_recovery_continuation__mutmut_22(var_dict):
    """
    Use the files to archive and files already archived to
    checker whether this archiving operation is continuing from
    a previous unfinished archiving operation.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this |MIP output variable| required to archive the relevant
        |output netCDF files|.

    Returns
    -------
    : str
        The type of archiving operation required.
    """
    stored_data = var_dict['stored_data']
    try:
        unpublished_data = stored_data['EMBARGOED']
    except KeyError:
        return None
    if not unpublished_data:
        return None

    # calculate time range of data
    model_file_info = PluginStore.instance().get_plugin().model_file_info()
    file_list = [os.path.split(f1)[-1]
                 for dt, dt_list in list(unpublished_data.items())
                 for f1 in dt_list
                 ]
    if not file_list:
        return None
    start_dt, end_dt = model_file_info.get_date_range(file_list, var_dict['frequency'])
    new_data_start, new_data_end = None

    # for this to be a match to recovery mode, the data already in mass must
    # be a subset of the data to be published.
    if new_data_start <= start_dt and new_data_end >= end_dt:
        return 'PROCESSING_CONTINUATION'

    return None


def x_check_state_recovery_continuation__mutmut_23(var_dict):
    """
    Use the files to archive and files already archived to
    checker whether this archiving operation is continuing from
    a previous unfinished archiving operation.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this |MIP output variable| required to archive the relevant
        |output netCDF files|.

    Returns
    -------
    : str
        The type of archiving operation required.
    """
    stored_data = var_dict['stored_data']
    try:
        unpublished_data = stored_data['EMBARGOED']
    except KeyError:
        return None
    if not unpublished_data:
        return None

    # calculate time range of data
    model_file_info = PluginStore.instance().get_plugin().model_file_info()
    file_list = [os.path.split(f1)[-1]
                 for dt, dt_list in list(unpublished_data.items())
                 for f1 in dt_list
                 ]
    if not file_list:
        return None
    start_dt, end_dt = model_file_info.get_date_range(file_list, var_dict['frequency'])
    new_data_start, new_data_end = var_dict['XXdate_rangeXX']

    # for this to be a match to recovery mode, the data already in mass must
    # be a subset of the data to be published.
    if new_data_start <= start_dt and new_data_end >= end_dt:
        return 'PROCESSING_CONTINUATION'

    return None


def x_check_state_recovery_continuation__mutmut_24(var_dict):
    """
    Use the files to archive and files already archived to
    checker whether this archiving operation is continuing from
    a previous unfinished archiving operation.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this |MIP output variable| required to archive the relevant
        |output netCDF files|.

    Returns
    -------
    : str
        The type of archiving operation required.
    """
    stored_data = var_dict['stored_data']
    try:
        unpublished_data = stored_data['EMBARGOED']
    except KeyError:
        return None
    if not unpublished_data:
        return None

    # calculate time range of data
    model_file_info = PluginStore.instance().get_plugin().model_file_info()
    file_list = [os.path.split(f1)[-1]
                 for dt, dt_list in list(unpublished_data.items())
                 for f1 in dt_list
                 ]
    if not file_list:
        return None
    start_dt, end_dt = model_file_info.get_date_range(file_list, var_dict['frequency'])
    new_data_start, new_data_end = var_dict['DATE_RANGE']

    # for this to be a match to recovery mode, the data already in mass must
    # be a subset of the data to be published.
    if new_data_start <= start_dt and new_data_end >= end_dt:
        return 'PROCESSING_CONTINUATION'

    return None


def x_check_state_recovery_continuation__mutmut_25(var_dict):
    """
    Use the files to archive and files already archived to
    checker whether this archiving operation is continuing from
    a previous unfinished archiving operation.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this |MIP output variable| required to archive the relevant
        |output netCDF files|.

    Returns
    -------
    : str
        The type of archiving operation required.
    """
    stored_data = var_dict['stored_data']
    try:
        unpublished_data = stored_data['EMBARGOED']
    except KeyError:
        return None
    if not unpublished_data:
        return None

    # calculate time range of data
    model_file_info = PluginStore.instance().get_plugin().model_file_info()
    file_list = [os.path.split(f1)[-1]
                 for dt, dt_list in list(unpublished_data.items())
                 for f1 in dt_list
                 ]
    if not file_list:
        return None
    start_dt, end_dt = model_file_info.get_date_range(file_list, var_dict['frequency'])
    new_data_start, new_data_end = var_dict['date_range']

    # for this to be a match to recovery mode, the data already in mass must
    # be a subset of the data to be published.
    if new_data_start <= start_dt or new_data_end >= end_dt:
        return 'PROCESSING_CONTINUATION'

    return None


def x_check_state_recovery_continuation__mutmut_26(var_dict):
    """
    Use the files to archive and files already archived to
    checker whether this archiving operation is continuing from
    a previous unfinished archiving operation.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this |MIP output variable| required to archive the relevant
        |output netCDF files|.

    Returns
    -------
    : str
        The type of archiving operation required.
    """
    stored_data = var_dict['stored_data']
    try:
        unpublished_data = stored_data['EMBARGOED']
    except KeyError:
        return None
    if not unpublished_data:
        return None

    # calculate time range of data
    model_file_info = PluginStore.instance().get_plugin().model_file_info()
    file_list = [os.path.split(f1)[-1]
                 for dt, dt_list in list(unpublished_data.items())
                 for f1 in dt_list
                 ]
    if not file_list:
        return None
    start_dt, end_dt = model_file_info.get_date_range(file_list, var_dict['frequency'])
    new_data_start, new_data_end = var_dict['date_range']

    # for this to be a match to recovery mode, the data already in mass must
    # be a subset of the data to be published.
    if new_data_start < start_dt and new_data_end >= end_dt:
        return 'PROCESSING_CONTINUATION'

    return None


def x_check_state_recovery_continuation__mutmut_27(var_dict):
    """
    Use the files to archive and files already archived to
    checker whether this archiving operation is continuing from
    a previous unfinished archiving operation.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this |MIP output variable| required to archive the relevant
        |output netCDF files|.

    Returns
    -------
    : str
        The type of archiving operation required.
    """
    stored_data = var_dict['stored_data']
    try:
        unpublished_data = stored_data['EMBARGOED']
    except KeyError:
        return None
    if not unpublished_data:
        return None

    # calculate time range of data
    model_file_info = PluginStore.instance().get_plugin().model_file_info()
    file_list = [os.path.split(f1)[-1]
                 for dt, dt_list in list(unpublished_data.items())
                 for f1 in dt_list
                 ]
    if not file_list:
        return None
    start_dt, end_dt = model_file_info.get_date_range(file_list, var_dict['frequency'])
    new_data_start, new_data_end = var_dict['date_range']

    # for this to be a match to recovery mode, the data already in mass must
    # be a subset of the data to be published.
    if new_data_start <= start_dt and new_data_end > end_dt:
        return 'PROCESSING_CONTINUATION'

    return None


def x_check_state_recovery_continuation__mutmut_28(var_dict):
    """
    Use the files to archive and files already archived to
    checker whether this archiving operation is continuing from
    a previous unfinished archiving operation.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this |MIP output variable| required to archive the relevant
        |output netCDF files|.

    Returns
    -------
    : str
        The type of archiving operation required.
    """
    stored_data = var_dict['stored_data']
    try:
        unpublished_data = stored_data['EMBARGOED']
    except KeyError:
        return None
    if not unpublished_data:
        return None

    # calculate time range of data
    model_file_info = PluginStore.instance().get_plugin().model_file_info()
    file_list = [os.path.split(f1)[-1]
                 for dt, dt_list in list(unpublished_data.items())
                 for f1 in dt_list
                 ]
    if not file_list:
        return None
    start_dt, end_dt = model_file_info.get_date_range(file_list, var_dict['frequency'])
    new_data_start, new_data_end = var_dict['date_range']

    # for this to be a match to recovery mode, the data already in mass must
    # be a subset of the data to be published.
    if new_data_start <= start_dt and new_data_end >= end_dt:
        return 'XXPROCESSING_CONTINUATIONXX'

    return None


def x_check_state_recovery_continuation__mutmut_29(var_dict):
    """
    Use the files to archive and files already archived to
    checker whether this archiving operation is continuing from
    a previous unfinished archiving operation.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this |MIP output variable| required to archive the relevant
        |output netCDF files|.

    Returns
    -------
    : str
        The type of archiving operation required.
    """
    stored_data = var_dict['stored_data']
    try:
        unpublished_data = stored_data['EMBARGOED']
    except KeyError:
        return None
    if not unpublished_data:
        return None

    # calculate time range of data
    model_file_info = PluginStore.instance().get_plugin().model_file_info()
    file_list = [os.path.split(f1)[-1]
                 for dt, dt_list in list(unpublished_data.items())
                 for f1 in dt_list
                 ]
    if not file_list:
        return None
    start_dt, end_dt = model_file_info.get_date_range(file_list, var_dict['frequency'])
    new_data_start, new_data_end = var_dict['date_range']

    # for this to be a match to recovery mode, the data already in mass must
    # be a subset of the data to be published.
    if new_data_start <= start_dt and new_data_end >= end_dt:
        return 'processing_continuation'

    return None

x_check_state_recovery_continuation__mutmut_mutants : ClassVar[MutantDict] = {
'x_check_state_recovery_continuation__mutmut_1': x_check_state_recovery_continuation__mutmut_1, 
    'x_check_state_recovery_continuation__mutmut_2': x_check_state_recovery_continuation__mutmut_2, 
    'x_check_state_recovery_continuation__mutmut_3': x_check_state_recovery_continuation__mutmut_3, 
    'x_check_state_recovery_continuation__mutmut_4': x_check_state_recovery_continuation__mutmut_4, 
    'x_check_state_recovery_continuation__mutmut_5': x_check_state_recovery_continuation__mutmut_5, 
    'x_check_state_recovery_continuation__mutmut_6': x_check_state_recovery_continuation__mutmut_6, 
    'x_check_state_recovery_continuation__mutmut_7': x_check_state_recovery_continuation__mutmut_7, 
    'x_check_state_recovery_continuation__mutmut_8': x_check_state_recovery_continuation__mutmut_8, 
    'x_check_state_recovery_continuation__mutmut_9': x_check_state_recovery_continuation__mutmut_9, 
    'x_check_state_recovery_continuation__mutmut_10': x_check_state_recovery_continuation__mutmut_10, 
    'x_check_state_recovery_continuation__mutmut_11': x_check_state_recovery_continuation__mutmut_11, 
    'x_check_state_recovery_continuation__mutmut_12': x_check_state_recovery_continuation__mutmut_12, 
    'x_check_state_recovery_continuation__mutmut_13': x_check_state_recovery_continuation__mutmut_13, 
    'x_check_state_recovery_continuation__mutmut_14': x_check_state_recovery_continuation__mutmut_14, 
    'x_check_state_recovery_continuation__mutmut_15': x_check_state_recovery_continuation__mutmut_15, 
    'x_check_state_recovery_continuation__mutmut_16': x_check_state_recovery_continuation__mutmut_16, 
    'x_check_state_recovery_continuation__mutmut_17': x_check_state_recovery_continuation__mutmut_17, 
    'x_check_state_recovery_continuation__mutmut_18': x_check_state_recovery_continuation__mutmut_18, 
    'x_check_state_recovery_continuation__mutmut_19': x_check_state_recovery_continuation__mutmut_19, 
    'x_check_state_recovery_continuation__mutmut_20': x_check_state_recovery_continuation__mutmut_20, 
    'x_check_state_recovery_continuation__mutmut_21': x_check_state_recovery_continuation__mutmut_21, 
    'x_check_state_recovery_continuation__mutmut_22': x_check_state_recovery_continuation__mutmut_22, 
    'x_check_state_recovery_continuation__mutmut_23': x_check_state_recovery_continuation__mutmut_23, 
    'x_check_state_recovery_continuation__mutmut_24': x_check_state_recovery_continuation__mutmut_24, 
    'x_check_state_recovery_continuation__mutmut_25': x_check_state_recovery_continuation__mutmut_25, 
    'x_check_state_recovery_continuation__mutmut_26': x_check_state_recovery_continuation__mutmut_26, 
    'x_check_state_recovery_continuation__mutmut_27': x_check_state_recovery_continuation__mutmut_27, 
    'x_check_state_recovery_continuation__mutmut_28': x_check_state_recovery_continuation__mutmut_28, 
    'x_check_state_recovery_continuation__mutmut_29': x_check_state_recovery_continuation__mutmut_29
}

def check_state_recovery_continuation(*args, **kwargs):
    result = _mutmut_trampoline(x_check_state_recovery_continuation__mutmut_orig, x_check_state_recovery_continuation__mutmut_mutants, args, kwargs)
    return result 

check_state_recovery_continuation.__signature__ = _mutmut_signature(x_check_state_recovery_continuation__mutmut_orig)
x_check_state_recovery_continuation__mutmut_orig.__name__ = 'x_check_state_recovery_continuation'


def x_check_state_withdrawn__mutmut_orig(var_dict):
    """
    Use the files to archive and files already archived to
    checker whether the data being archived is replacing
    a version that was previously withdrawn.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this |MIP output variable| required to archive the relevant
        |output netCDF files|.

    Returns
    -------
    : str
        The type of archiving operation required.
    """
    status_key = 'PREVIOUSLY_WITHDRAWN'
    stored_data = var_dict['stored_data']
    if 'WITHDRAWN' not in list(stored_data.keys()):
        return None
    withdrawn_data = stored_data['WITHDRAWN']
    file_list = [os.path.split(f1)[-1]
                 for dt, dt_list in list(withdrawn_data.items())
                 for f1 in dt_list
                 ]
    if not file_list:
        return None

    return status_key


def x_check_state_withdrawn__mutmut_1(var_dict):
    """
    Use the files to archive and files already archived to
    checker whether the data being archived is replacing
    a version that was previously withdrawn.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this |MIP output variable| required to archive the relevant
        |output netCDF files|.

    Returns
    -------
    : str
        The type of archiving operation required.
    """
    status_key = None
    stored_data = var_dict['stored_data']
    if 'WITHDRAWN' not in list(stored_data.keys()):
        return None
    withdrawn_data = stored_data['WITHDRAWN']
    file_list = [os.path.split(f1)[-1]
                 for dt, dt_list in list(withdrawn_data.items())
                 for f1 in dt_list
                 ]
    if not file_list:
        return None

    return status_key


def x_check_state_withdrawn__mutmut_2(var_dict):
    """
    Use the files to archive and files already archived to
    checker whether the data being archived is replacing
    a version that was previously withdrawn.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this |MIP output variable| required to archive the relevant
        |output netCDF files|.

    Returns
    -------
    : str
        The type of archiving operation required.
    """
    status_key = 'XXPREVIOUSLY_WITHDRAWNXX'
    stored_data = var_dict['stored_data']
    if 'WITHDRAWN' not in list(stored_data.keys()):
        return None
    withdrawn_data = stored_data['WITHDRAWN']
    file_list = [os.path.split(f1)[-1]
                 for dt, dt_list in list(withdrawn_data.items())
                 for f1 in dt_list
                 ]
    if not file_list:
        return None

    return status_key


def x_check_state_withdrawn__mutmut_3(var_dict):
    """
    Use the files to archive and files already archived to
    checker whether the data being archived is replacing
    a version that was previously withdrawn.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this |MIP output variable| required to archive the relevant
        |output netCDF files|.

    Returns
    -------
    : str
        The type of archiving operation required.
    """
    status_key = 'previously_withdrawn'
    stored_data = var_dict['stored_data']
    if 'WITHDRAWN' not in list(stored_data.keys()):
        return None
    withdrawn_data = stored_data['WITHDRAWN']
    file_list = [os.path.split(f1)[-1]
                 for dt, dt_list in list(withdrawn_data.items())
                 for f1 in dt_list
                 ]
    if not file_list:
        return None

    return status_key


def x_check_state_withdrawn__mutmut_4(var_dict):
    """
    Use the files to archive and files already archived to
    checker whether the data being archived is replacing
    a version that was previously withdrawn.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this |MIP output variable| required to archive the relevant
        |output netCDF files|.

    Returns
    -------
    : str
        The type of archiving operation required.
    """
    status_key = 'PREVIOUSLY_WITHDRAWN'
    stored_data = None
    if 'WITHDRAWN' not in list(stored_data.keys()):
        return None
    withdrawn_data = stored_data['WITHDRAWN']
    file_list = [os.path.split(f1)[-1]
                 for dt, dt_list in list(withdrawn_data.items())
                 for f1 in dt_list
                 ]
    if not file_list:
        return None

    return status_key


def x_check_state_withdrawn__mutmut_5(var_dict):
    """
    Use the files to archive and files already archived to
    checker whether the data being archived is replacing
    a version that was previously withdrawn.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this |MIP output variable| required to archive the relevant
        |output netCDF files|.

    Returns
    -------
    : str
        The type of archiving operation required.
    """
    status_key = 'PREVIOUSLY_WITHDRAWN'
    stored_data = var_dict['XXstored_dataXX']
    if 'WITHDRAWN' not in list(stored_data.keys()):
        return None
    withdrawn_data = stored_data['WITHDRAWN']
    file_list = [os.path.split(f1)[-1]
                 for dt, dt_list in list(withdrawn_data.items())
                 for f1 in dt_list
                 ]
    if not file_list:
        return None

    return status_key


def x_check_state_withdrawn__mutmut_6(var_dict):
    """
    Use the files to archive and files already archived to
    checker whether the data being archived is replacing
    a version that was previously withdrawn.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this |MIP output variable| required to archive the relevant
        |output netCDF files|.

    Returns
    -------
    : str
        The type of archiving operation required.
    """
    status_key = 'PREVIOUSLY_WITHDRAWN'
    stored_data = var_dict['STORED_DATA']
    if 'WITHDRAWN' not in list(stored_data.keys()):
        return None
    withdrawn_data = stored_data['WITHDRAWN']
    file_list = [os.path.split(f1)[-1]
                 for dt, dt_list in list(withdrawn_data.items())
                 for f1 in dt_list
                 ]
    if not file_list:
        return None

    return status_key


def x_check_state_withdrawn__mutmut_7(var_dict):
    """
    Use the files to archive and files already archived to
    checker whether the data being archived is replacing
    a version that was previously withdrawn.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this |MIP output variable| required to archive the relevant
        |output netCDF files|.

    Returns
    -------
    : str
        The type of archiving operation required.
    """
    status_key = 'PREVIOUSLY_WITHDRAWN'
    stored_data = var_dict['stored_data']
    if 'XXWITHDRAWNXX' not in list(stored_data.keys()):
        return None
    withdrawn_data = stored_data['WITHDRAWN']
    file_list = [os.path.split(f1)[-1]
                 for dt, dt_list in list(withdrawn_data.items())
                 for f1 in dt_list
                 ]
    if not file_list:
        return None

    return status_key


def x_check_state_withdrawn__mutmut_8(var_dict):
    """
    Use the files to archive and files already archived to
    checker whether the data being archived is replacing
    a version that was previously withdrawn.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this |MIP output variable| required to archive the relevant
        |output netCDF files|.

    Returns
    -------
    : str
        The type of archiving operation required.
    """
    status_key = 'PREVIOUSLY_WITHDRAWN'
    stored_data = var_dict['stored_data']
    if 'withdrawn' not in list(stored_data.keys()):
        return None
    withdrawn_data = stored_data['WITHDRAWN']
    file_list = [os.path.split(f1)[-1]
                 for dt, dt_list in list(withdrawn_data.items())
                 for f1 in dt_list
                 ]
    if not file_list:
        return None

    return status_key


def x_check_state_withdrawn__mutmut_9(var_dict):
    """
    Use the files to archive and files already archived to
    checker whether the data being archived is replacing
    a version that was previously withdrawn.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this |MIP output variable| required to archive the relevant
        |output netCDF files|.

    Returns
    -------
    : str
        The type of archiving operation required.
    """
    status_key = 'PREVIOUSLY_WITHDRAWN'
    stored_data = var_dict['stored_data']
    if 'WITHDRAWN' in list(stored_data.keys()):
        return None
    withdrawn_data = stored_data['WITHDRAWN']
    file_list = [os.path.split(f1)[-1]
                 for dt, dt_list in list(withdrawn_data.items())
                 for f1 in dt_list
                 ]
    if not file_list:
        return None

    return status_key


def x_check_state_withdrawn__mutmut_10(var_dict):
    """
    Use the files to archive and files already archived to
    checker whether the data being archived is replacing
    a version that was previously withdrawn.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this |MIP output variable| required to archive the relevant
        |output netCDF files|.

    Returns
    -------
    : str
        The type of archiving operation required.
    """
    status_key = 'PREVIOUSLY_WITHDRAWN'
    stored_data = var_dict['stored_data']
    if 'WITHDRAWN' not in list(None):
        return None
    withdrawn_data = stored_data['WITHDRAWN']
    file_list = [os.path.split(f1)[-1]
                 for dt, dt_list in list(withdrawn_data.items())
                 for f1 in dt_list
                 ]
    if not file_list:
        return None

    return status_key


def x_check_state_withdrawn__mutmut_11(var_dict):
    """
    Use the files to archive and files already archived to
    checker whether the data being archived is replacing
    a version that was previously withdrawn.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this |MIP output variable| required to archive the relevant
        |output netCDF files|.

    Returns
    -------
    : str
        The type of archiving operation required.
    """
    status_key = 'PREVIOUSLY_WITHDRAWN'
    stored_data = var_dict['stored_data']
    if 'WITHDRAWN' not in list(stored_data.keys()):
        return None
    withdrawn_data = None
    file_list = [os.path.split(f1)[-1]
                 for dt, dt_list in list(withdrawn_data.items())
                 for f1 in dt_list
                 ]
    if not file_list:
        return None

    return status_key


def x_check_state_withdrawn__mutmut_12(var_dict):
    """
    Use the files to archive and files already archived to
    checker whether the data being archived is replacing
    a version that was previously withdrawn.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this |MIP output variable| required to archive the relevant
        |output netCDF files|.

    Returns
    -------
    : str
        The type of archiving operation required.
    """
    status_key = 'PREVIOUSLY_WITHDRAWN'
    stored_data = var_dict['stored_data']
    if 'WITHDRAWN' not in list(stored_data.keys()):
        return None
    withdrawn_data = stored_data['XXWITHDRAWNXX']
    file_list = [os.path.split(f1)[-1]
                 for dt, dt_list in list(withdrawn_data.items())
                 for f1 in dt_list
                 ]
    if not file_list:
        return None

    return status_key


def x_check_state_withdrawn__mutmut_13(var_dict):
    """
    Use the files to archive and files already archived to
    checker whether the data being archived is replacing
    a version that was previously withdrawn.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this |MIP output variable| required to archive the relevant
        |output netCDF files|.

    Returns
    -------
    : str
        The type of archiving operation required.
    """
    status_key = 'PREVIOUSLY_WITHDRAWN'
    stored_data = var_dict['stored_data']
    if 'WITHDRAWN' not in list(stored_data.keys()):
        return None
    withdrawn_data = stored_data['withdrawn']
    file_list = [os.path.split(f1)[-1]
                 for dt, dt_list in list(withdrawn_data.items())
                 for f1 in dt_list
                 ]
    if not file_list:
        return None

    return status_key


def x_check_state_withdrawn__mutmut_14(var_dict):
    """
    Use the files to archive and files already archived to
    checker whether the data being archived is replacing
    a version that was previously withdrawn.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this |MIP output variable| required to archive the relevant
        |output netCDF files|.

    Returns
    -------
    : str
        The type of archiving operation required.
    """
    status_key = 'PREVIOUSLY_WITHDRAWN'
    stored_data = var_dict['stored_data']
    if 'WITHDRAWN' not in list(stored_data.keys()):
        return None
    withdrawn_data = stored_data['WITHDRAWN']
    file_list = None
    if not file_list:
        return None

    return status_key


def x_check_state_withdrawn__mutmut_15(var_dict):
    """
    Use the files to archive and files already archived to
    checker whether the data being archived is replacing
    a version that was previously withdrawn.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this |MIP output variable| required to archive the relevant
        |output netCDF files|.

    Returns
    -------
    : str
        The type of archiving operation required.
    """
    status_key = 'PREVIOUSLY_WITHDRAWN'
    stored_data = var_dict['stored_data']
    if 'WITHDRAWN' not in list(stored_data.keys()):
        return None
    withdrawn_data = stored_data['WITHDRAWN']
    file_list = [os.path.split(None)[-1]
                 for dt, dt_list in list(withdrawn_data.items())
                 for f1 in dt_list
                 ]
    if not file_list:
        return None

    return status_key


def x_check_state_withdrawn__mutmut_16(var_dict):
    """
    Use the files to archive and files already archived to
    checker whether the data being archived is replacing
    a version that was previously withdrawn.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this |MIP output variable| required to archive the relevant
        |output netCDF files|.

    Returns
    -------
    : str
        The type of archiving operation required.
    """
    status_key = 'PREVIOUSLY_WITHDRAWN'
    stored_data = var_dict['stored_data']
    if 'WITHDRAWN' not in list(stored_data.keys()):
        return None
    withdrawn_data = stored_data['WITHDRAWN']
    file_list = [os.path.split(f1)[+1]
                 for dt, dt_list in list(withdrawn_data.items())
                 for f1 in dt_list
                 ]
    if not file_list:
        return None

    return status_key


def x_check_state_withdrawn__mutmut_17(var_dict):
    """
    Use the files to archive and files already archived to
    checker whether the data being archived is replacing
    a version that was previously withdrawn.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this |MIP output variable| required to archive the relevant
        |output netCDF files|.

    Returns
    -------
    : str
        The type of archiving operation required.
    """
    status_key = 'PREVIOUSLY_WITHDRAWN'
    stored_data = var_dict['stored_data']
    if 'WITHDRAWN' not in list(stored_data.keys()):
        return None
    withdrawn_data = stored_data['WITHDRAWN']
    file_list = [os.path.split(f1)[-2]
                 for dt, dt_list in list(withdrawn_data.items())
                 for f1 in dt_list
                 ]
    if not file_list:
        return None

    return status_key


def x_check_state_withdrawn__mutmut_18(var_dict):
    """
    Use the files to archive and files already archived to
    checker whether the data being archived is replacing
    a version that was previously withdrawn.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this |MIP output variable| required to archive the relevant
        |output netCDF files|.

    Returns
    -------
    : str
        The type of archiving operation required.
    """
    status_key = 'PREVIOUSLY_WITHDRAWN'
    stored_data = var_dict['stored_data']
    if 'WITHDRAWN' not in list(stored_data.keys()):
        return None
    withdrawn_data = stored_data['WITHDRAWN']
    file_list = [os.path.split(f1)[-1]
                 for dt, dt_list in list(None)
                 for f1 in dt_list
                 ]
    if not file_list:
        return None

    return status_key


def x_check_state_withdrawn__mutmut_19(var_dict):
    """
    Use the files to archive and files already archived to
    checker whether the data being archived is replacing
    a version that was previously withdrawn.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this |MIP output variable| required to archive the relevant
        |output netCDF files|.

    Returns
    -------
    : str
        The type of archiving operation required.
    """
    status_key = 'PREVIOUSLY_WITHDRAWN'
    stored_data = var_dict['stored_data']
    if 'WITHDRAWN' not in list(stored_data.keys()):
        return None
    withdrawn_data = stored_data['WITHDRAWN']
    file_list = [os.path.split(f1)[-1]
                 for dt, dt_list in list(withdrawn_data.items())
                 for f1 in dt_list
                 ]
    if file_list:
        return None

    return status_key

x_check_state_withdrawn__mutmut_mutants : ClassVar[MutantDict] = {
'x_check_state_withdrawn__mutmut_1': x_check_state_withdrawn__mutmut_1, 
    'x_check_state_withdrawn__mutmut_2': x_check_state_withdrawn__mutmut_2, 
    'x_check_state_withdrawn__mutmut_3': x_check_state_withdrawn__mutmut_3, 
    'x_check_state_withdrawn__mutmut_4': x_check_state_withdrawn__mutmut_4, 
    'x_check_state_withdrawn__mutmut_5': x_check_state_withdrawn__mutmut_5, 
    'x_check_state_withdrawn__mutmut_6': x_check_state_withdrawn__mutmut_6, 
    'x_check_state_withdrawn__mutmut_7': x_check_state_withdrawn__mutmut_7, 
    'x_check_state_withdrawn__mutmut_8': x_check_state_withdrawn__mutmut_8, 
    'x_check_state_withdrawn__mutmut_9': x_check_state_withdrawn__mutmut_9, 
    'x_check_state_withdrawn__mutmut_10': x_check_state_withdrawn__mutmut_10, 
    'x_check_state_withdrawn__mutmut_11': x_check_state_withdrawn__mutmut_11, 
    'x_check_state_withdrawn__mutmut_12': x_check_state_withdrawn__mutmut_12, 
    'x_check_state_withdrawn__mutmut_13': x_check_state_withdrawn__mutmut_13, 
    'x_check_state_withdrawn__mutmut_14': x_check_state_withdrawn__mutmut_14, 
    'x_check_state_withdrawn__mutmut_15': x_check_state_withdrawn__mutmut_15, 
    'x_check_state_withdrawn__mutmut_16': x_check_state_withdrawn__mutmut_16, 
    'x_check_state_withdrawn__mutmut_17': x_check_state_withdrawn__mutmut_17, 
    'x_check_state_withdrawn__mutmut_18': x_check_state_withdrawn__mutmut_18, 
    'x_check_state_withdrawn__mutmut_19': x_check_state_withdrawn__mutmut_19
}

def check_state_withdrawn(*args, **kwargs):
    result = _mutmut_trampoline(x_check_state_withdrawn__mutmut_orig, x_check_state_withdrawn__mutmut_mutants, args, kwargs)
    return result 

check_state_withdrawn.__signature__ = _mutmut_signature(x_check_state_withdrawn__mutmut_orig)
x_check_state_withdrawn__mutmut_orig.__name__ = 'x_check_state_withdrawn'


def x_check_state_previously_published_datestamp__mutmut_orig(var_dict):
    """
    Use the files to archive and files already archived to
    checker whether this archiving operation is trying to
    published data using a previously published datestamp
    version.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this |MIP output variable| required to archive the relevant
        |output netCDF files|.

    Returns
    -------
    : str
        The type of archiving operation required.
    """
    datestamp = var_dict['new_datestamp']
    stored_data = var_dict['stored_data']
    status_key = 'DATESTAMP_REUSE'
    published_states = list(DATA_PUBLICATION_STATUS_DICT.keys())
    published_states.remove('EMBARGOED')
    for state in published_states:
        try:
            if datestamp in list(stored_data[state].keys()):
                return status_key
        except KeyError:
            pass
    return None


def x_check_state_previously_published_datestamp__mutmut_1(var_dict):
    """
    Use the files to archive and files already archived to
    checker whether this archiving operation is trying to
    published data using a previously published datestamp
    version.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this |MIP output variable| required to archive the relevant
        |output netCDF files|.

    Returns
    -------
    : str
        The type of archiving operation required.
    """
    datestamp = None
    stored_data = var_dict['stored_data']
    status_key = 'DATESTAMP_REUSE'
    published_states = list(DATA_PUBLICATION_STATUS_DICT.keys())
    published_states.remove('EMBARGOED')
    for state in published_states:
        try:
            if datestamp in list(stored_data[state].keys()):
                return status_key
        except KeyError:
            pass
    return None


def x_check_state_previously_published_datestamp__mutmut_2(var_dict):
    """
    Use the files to archive and files already archived to
    checker whether this archiving operation is trying to
    published data using a previously published datestamp
    version.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this |MIP output variable| required to archive the relevant
        |output netCDF files|.

    Returns
    -------
    : str
        The type of archiving operation required.
    """
    datestamp = var_dict['XXnew_datestampXX']
    stored_data = var_dict['stored_data']
    status_key = 'DATESTAMP_REUSE'
    published_states = list(DATA_PUBLICATION_STATUS_DICT.keys())
    published_states.remove('EMBARGOED')
    for state in published_states:
        try:
            if datestamp in list(stored_data[state].keys()):
                return status_key
        except KeyError:
            pass
    return None


def x_check_state_previously_published_datestamp__mutmut_3(var_dict):
    """
    Use the files to archive and files already archived to
    checker whether this archiving operation is trying to
    published data using a previously published datestamp
    version.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this |MIP output variable| required to archive the relevant
        |output netCDF files|.

    Returns
    -------
    : str
        The type of archiving operation required.
    """
    datestamp = var_dict['NEW_DATESTAMP']
    stored_data = var_dict['stored_data']
    status_key = 'DATESTAMP_REUSE'
    published_states = list(DATA_PUBLICATION_STATUS_DICT.keys())
    published_states.remove('EMBARGOED')
    for state in published_states:
        try:
            if datestamp in list(stored_data[state].keys()):
                return status_key
        except KeyError:
            pass
    return None


def x_check_state_previously_published_datestamp__mutmut_4(var_dict):
    """
    Use the files to archive and files already archived to
    checker whether this archiving operation is trying to
    published data using a previously published datestamp
    version.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this |MIP output variable| required to archive the relevant
        |output netCDF files|.

    Returns
    -------
    : str
        The type of archiving operation required.
    """
    datestamp = var_dict['new_datestamp']
    stored_data = None
    status_key = 'DATESTAMP_REUSE'
    published_states = list(DATA_PUBLICATION_STATUS_DICT.keys())
    published_states.remove('EMBARGOED')
    for state in published_states:
        try:
            if datestamp in list(stored_data[state].keys()):
                return status_key
        except KeyError:
            pass
    return None


def x_check_state_previously_published_datestamp__mutmut_5(var_dict):
    """
    Use the files to archive and files already archived to
    checker whether this archiving operation is trying to
    published data using a previously published datestamp
    version.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this |MIP output variable| required to archive the relevant
        |output netCDF files|.

    Returns
    -------
    : str
        The type of archiving operation required.
    """
    datestamp = var_dict['new_datestamp']
    stored_data = var_dict['XXstored_dataXX']
    status_key = 'DATESTAMP_REUSE'
    published_states = list(DATA_PUBLICATION_STATUS_DICT.keys())
    published_states.remove('EMBARGOED')
    for state in published_states:
        try:
            if datestamp in list(stored_data[state].keys()):
                return status_key
        except KeyError:
            pass
    return None


def x_check_state_previously_published_datestamp__mutmut_6(var_dict):
    """
    Use the files to archive and files already archived to
    checker whether this archiving operation is trying to
    published data using a previously published datestamp
    version.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this |MIP output variable| required to archive the relevant
        |output netCDF files|.

    Returns
    -------
    : str
        The type of archiving operation required.
    """
    datestamp = var_dict['new_datestamp']
    stored_data = var_dict['STORED_DATA']
    status_key = 'DATESTAMP_REUSE'
    published_states = list(DATA_PUBLICATION_STATUS_DICT.keys())
    published_states.remove('EMBARGOED')
    for state in published_states:
        try:
            if datestamp in list(stored_data[state].keys()):
                return status_key
        except KeyError:
            pass
    return None


def x_check_state_previously_published_datestamp__mutmut_7(var_dict):
    """
    Use the files to archive and files already archived to
    checker whether this archiving operation is trying to
    published data using a previously published datestamp
    version.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this |MIP output variable| required to archive the relevant
        |output netCDF files|.

    Returns
    -------
    : str
        The type of archiving operation required.
    """
    datestamp = var_dict['new_datestamp']
    stored_data = var_dict['stored_data']
    status_key = None
    published_states = list(DATA_PUBLICATION_STATUS_DICT.keys())
    published_states.remove('EMBARGOED')
    for state in published_states:
        try:
            if datestamp in list(stored_data[state].keys()):
                return status_key
        except KeyError:
            pass
    return None


def x_check_state_previously_published_datestamp__mutmut_8(var_dict):
    """
    Use the files to archive and files already archived to
    checker whether this archiving operation is trying to
    published data using a previously published datestamp
    version.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this |MIP output variable| required to archive the relevant
        |output netCDF files|.

    Returns
    -------
    : str
        The type of archiving operation required.
    """
    datestamp = var_dict['new_datestamp']
    stored_data = var_dict['stored_data']
    status_key = 'XXDATESTAMP_REUSEXX'
    published_states = list(DATA_PUBLICATION_STATUS_DICT.keys())
    published_states.remove('EMBARGOED')
    for state in published_states:
        try:
            if datestamp in list(stored_data[state].keys()):
                return status_key
        except KeyError:
            pass
    return None


def x_check_state_previously_published_datestamp__mutmut_9(var_dict):
    """
    Use the files to archive and files already archived to
    checker whether this archiving operation is trying to
    published data using a previously published datestamp
    version.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this |MIP output variable| required to archive the relevant
        |output netCDF files|.

    Returns
    -------
    : str
        The type of archiving operation required.
    """
    datestamp = var_dict['new_datestamp']
    stored_data = var_dict['stored_data']
    status_key = 'datestamp_reuse'
    published_states = list(DATA_PUBLICATION_STATUS_DICT.keys())
    published_states.remove('EMBARGOED')
    for state in published_states:
        try:
            if datestamp in list(stored_data[state].keys()):
                return status_key
        except KeyError:
            pass
    return None


def x_check_state_previously_published_datestamp__mutmut_10(var_dict):
    """
    Use the files to archive and files already archived to
    checker whether this archiving operation is trying to
    published data using a previously published datestamp
    version.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this |MIP output variable| required to archive the relevant
        |output netCDF files|.

    Returns
    -------
    : str
        The type of archiving operation required.
    """
    datestamp = var_dict['new_datestamp']
    stored_data = var_dict['stored_data']
    status_key = 'DATESTAMP_REUSE'
    published_states = None
    published_states.remove('EMBARGOED')
    for state in published_states:
        try:
            if datestamp in list(stored_data[state].keys()):
                return status_key
        except KeyError:
            pass
    return None


def x_check_state_previously_published_datestamp__mutmut_11(var_dict):
    """
    Use the files to archive and files already archived to
    checker whether this archiving operation is trying to
    published data using a previously published datestamp
    version.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this |MIP output variable| required to archive the relevant
        |output netCDF files|.

    Returns
    -------
    : str
        The type of archiving operation required.
    """
    datestamp = var_dict['new_datestamp']
    stored_data = var_dict['stored_data']
    status_key = 'DATESTAMP_REUSE'
    published_states = list(None)
    published_states.remove('EMBARGOED')
    for state in published_states:
        try:
            if datestamp in list(stored_data[state].keys()):
                return status_key
        except KeyError:
            pass
    return None


def x_check_state_previously_published_datestamp__mutmut_12(var_dict):
    """
    Use the files to archive and files already archived to
    checker whether this archiving operation is trying to
    published data using a previously published datestamp
    version.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this |MIP output variable| required to archive the relevant
        |output netCDF files|.

    Returns
    -------
    : str
        The type of archiving operation required.
    """
    datestamp = var_dict['new_datestamp']
    stored_data = var_dict['stored_data']
    status_key = 'DATESTAMP_REUSE'
    published_states = list(DATA_PUBLICATION_STATUS_DICT.keys())
    published_states.remove(None)
    for state in published_states:
        try:
            if datestamp in list(stored_data[state].keys()):
                return status_key
        except KeyError:
            pass
    return None


def x_check_state_previously_published_datestamp__mutmut_13(var_dict):
    """
    Use the files to archive and files already archived to
    checker whether this archiving operation is trying to
    published data using a previously published datestamp
    version.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this |MIP output variable| required to archive the relevant
        |output netCDF files|.

    Returns
    -------
    : str
        The type of archiving operation required.
    """
    datestamp = var_dict['new_datestamp']
    stored_data = var_dict['stored_data']
    status_key = 'DATESTAMP_REUSE'
    published_states = list(DATA_PUBLICATION_STATUS_DICT.keys())
    published_states.remove('XXEMBARGOEDXX')
    for state in published_states:
        try:
            if datestamp in list(stored_data[state].keys()):
                return status_key
        except KeyError:
            pass
    return None


def x_check_state_previously_published_datestamp__mutmut_14(var_dict):
    """
    Use the files to archive and files already archived to
    checker whether this archiving operation is trying to
    published data using a previously published datestamp
    version.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this |MIP output variable| required to archive the relevant
        |output netCDF files|.

    Returns
    -------
    : str
        The type of archiving operation required.
    """
    datestamp = var_dict['new_datestamp']
    stored_data = var_dict['stored_data']
    status_key = 'DATESTAMP_REUSE'
    published_states = list(DATA_PUBLICATION_STATUS_DICT.keys())
    published_states.remove('embargoed')
    for state in published_states:
        try:
            if datestamp in list(stored_data[state].keys()):
                return status_key
        except KeyError:
            pass
    return None


def x_check_state_previously_published_datestamp__mutmut_15(var_dict):
    """
    Use the files to archive and files already archived to
    checker whether this archiving operation is trying to
    published data using a previously published datestamp
    version.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this |MIP output variable| required to archive the relevant
        |output netCDF files|.

    Returns
    -------
    : str
        The type of archiving operation required.
    """
    datestamp = var_dict['new_datestamp']
    stored_data = var_dict['stored_data']
    status_key = 'DATESTAMP_REUSE'
    published_states = list(DATA_PUBLICATION_STATUS_DICT.keys())
    published_states.remove('EMBARGOED')
    for state in published_states:
        try:
            if datestamp not in list(stored_data[state].keys()):
                return status_key
        except KeyError:
            pass
    return None


def x_check_state_previously_published_datestamp__mutmut_16(var_dict):
    """
    Use the files to archive and files already archived to
    checker whether this archiving operation is trying to
    published data using a previously published datestamp
    version.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this |MIP output variable| required to archive the relevant
        |output netCDF files|.

    Returns
    -------
    : str
        The type of archiving operation required.
    """
    datestamp = var_dict['new_datestamp']
    stored_data = var_dict['stored_data']
    status_key = 'DATESTAMP_REUSE'
    published_states = list(DATA_PUBLICATION_STATUS_DICT.keys())
    published_states.remove('EMBARGOED')
    for state in published_states:
        try:
            if datestamp in list(None):
                return status_key
        except KeyError:
            pass
    return None

x_check_state_previously_published_datestamp__mutmut_mutants : ClassVar[MutantDict] = {
'x_check_state_previously_published_datestamp__mutmut_1': x_check_state_previously_published_datestamp__mutmut_1, 
    'x_check_state_previously_published_datestamp__mutmut_2': x_check_state_previously_published_datestamp__mutmut_2, 
    'x_check_state_previously_published_datestamp__mutmut_3': x_check_state_previously_published_datestamp__mutmut_3, 
    'x_check_state_previously_published_datestamp__mutmut_4': x_check_state_previously_published_datestamp__mutmut_4, 
    'x_check_state_previously_published_datestamp__mutmut_5': x_check_state_previously_published_datestamp__mutmut_5, 
    'x_check_state_previously_published_datestamp__mutmut_6': x_check_state_previously_published_datestamp__mutmut_6, 
    'x_check_state_previously_published_datestamp__mutmut_7': x_check_state_previously_published_datestamp__mutmut_7, 
    'x_check_state_previously_published_datestamp__mutmut_8': x_check_state_previously_published_datestamp__mutmut_8, 
    'x_check_state_previously_published_datestamp__mutmut_9': x_check_state_previously_published_datestamp__mutmut_9, 
    'x_check_state_previously_published_datestamp__mutmut_10': x_check_state_previously_published_datestamp__mutmut_10, 
    'x_check_state_previously_published_datestamp__mutmut_11': x_check_state_previously_published_datestamp__mutmut_11, 
    'x_check_state_previously_published_datestamp__mutmut_12': x_check_state_previously_published_datestamp__mutmut_12, 
    'x_check_state_previously_published_datestamp__mutmut_13': x_check_state_previously_published_datestamp__mutmut_13, 
    'x_check_state_previously_published_datestamp__mutmut_14': x_check_state_previously_published_datestamp__mutmut_14, 
    'x_check_state_previously_published_datestamp__mutmut_15': x_check_state_previously_published_datestamp__mutmut_15, 
    'x_check_state_previously_published_datestamp__mutmut_16': x_check_state_previously_published_datestamp__mutmut_16
}

def check_state_previously_published_datestamp(*args, **kwargs):
    result = _mutmut_trampoline(x_check_state_previously_published_datestamp__mutmut_orig, x_check_state_previously_published_datestamp__mutmut_mutants, args, kwargs)
    return result 

check_state_previously_published_datestamp.__signature__ = _mutmut_signature(x_check_state_previously_published_datestamp__mutmut_orig)
x_check_state_previously_published_datestamp__mutmut_orig.__name__ = 'x_check_state_previously_published_datestamp'


def x_check_state_first_publication__mutmut_orig(var_dict):
    """
    If stored_data dictionary is empty, this is the first publication.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the relevant info about this variable
        for processing.

    Returns
    -------
    : str
        If this is first publication, the string FIRST_PUBLICATION will be
        returned. If not, None will be returned.
    """
    if not var_dict['stored_data']:
        return 'FIRST_PUBLICATION'
    stored_data = var_dict['stored_data']
    file_list = [os.path.split(f1)[-1]
                 for status, status_data in list(stored_data.items())
                 for dt, dt_list in list(status_data.items())
                 for f1 in dt_list
                 ]
    if not file_list:
        return 'FIRST_PUBLICATION'
    return None


def x_check_state_first_publication__mutmut_1(var_dict):
    """
    If stored_data dictionary is empty, this is the first publication.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the relevant info about this variable
        for processing.

    Returns
    -------
    : str
        If this is first publication, the string FIRST_PUBLICATION will be
        returned. If not, None will be returned.
    """
    if var_dict['stored_data']:
        return 'FIRST_PUBLICATION'
    stored_data = var_dict['stored_data']
    file_list = [os.path.split(f1)[-1]
                 for status, status_data in list(stored_data.items())
                 for dt, dt_list in list(status_data.items())
                 for f1 in dt_list
                 ]
    if not file_list:
        return 'FIRST_PUBLICATION'
    return None


def x_check_state_first_publication__mutmut_2(var_dict):
    """
    If stored_data dictionary is empty, this is the first publication.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the relevant info about this variable
        for processing.

    Returns
    -------
    : str
        If this is first publication, the string FIRST_PUBLICATION will be
        returned. If not, None will be returned.
    """
    if not var_dict['XXstored_dataXX']:
        return 'FIRST_PUBLICATION'
    stored_data = var_dict['stored_data']
    file_list = [os.path.split(f1)[-1]
                 for status, status_data in list(stored_data.items())
                 for dt, dt_list in list(status_data.items())
                 for f1 in dt_list
                 ]
    if not file_list:
        return 'FIRST_PUBLICATION'
    return None


def x_check_state_first_publication__mutmut_3(var_dict):
    """
    If stored_data dictionary is empty, this is the first publication.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the relevant info about this variable
        for processing.

    Returns
    -------
    : str
        If this is first publication, the string FIRST_PUBLICATION will be
        returned. If not, None will be returned.
    """
    if not var_dict['STORED_DATA']:
        return 'FIRST_PUBLICATION'
    stored_data = var_dict['stored_data']
    file_list = [os.path.split(f1)[-1]
                 for status, status_data in list(stored_data.items())
                 for dt, dt_list in list(status_data.items())
                 for f1 in dt_list
                 ]
    if not file_list:
        return 'FIRST_PUBLICATION'
    return None


def x_check_state_first_publication__mutmut_4(var_dict):
    """
    If stored_data dictionary is empty, this is the first publication.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the relevant info about this variable
        for processing.

    Returns
    -------
    : str
        If this is first publication, the string FIRST_PUBLICATION will be
        returned. If not, None will be returned.
    """
    if not var_dict['stored_data']:
        return 'XXFIRST_PUBLICATIONXX'
    stored_data = var_dict['stored_data']
    file_list = [os.path.split(f1)[-1]
                 for status, status_data in list(stored_data.items())
                 for dt, dt_list in list(status_data.items())
                 for f1 in dt_list
                 ]
    if not file_list:
        return 'FIRST_PUBLICATION'
    return None


def x_check_state_first_publication__mutmut_5(var_dict):
    """
    If stored_data dictionary is empty, this is the first publication.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the relevant info about this variable
        for processing.

    Returns
    -------
    : str
        If this is first publication, the string FIRST_PUBLICATION will be
        returned. If not, None will be returned.
    """
    if not var_dict['stored_data']:
        return 'first_publication'
    stored_data = var_dict['stored_data']
    file_list = [os.path.split(f1)[-1]
                 for status, status_data in list(stored_data.items())
                 for dt, dt_list in list(status_data.items())
                 for f1 in dt_list
                 ]
    if not file_list:
        return 'FIRST_PUBLICATION'
    return None


def x_check_state_first_publication__mutmut_6(var_dict):
    """
    If stored_data dictionary is empty, this is the first publication.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the relevant info about this variable
        for processing.

    Returns
    -------
    : str
        If this is first publication, the string FIRST_PUBLICATION will be
        returned. If not, None will be returned.
    """
    if not var_dict['stored_data']:
        return 'FIRST_PUBLICATION'
    stored_data = None
    file_list = [os.path.split(f1)[-1]
                 for status, status_data in list(stored_data.items())
                 for dt, dt_list in list(status_data.items())
                 for f1 in dt_list
                 ]
    if not file_list:
        return 'FIRST_PUBLICATION'
    return None


def x_check_state_first_publication__mutmut_7(var_dict):
    """
    If stored_data dictionary is empty, this is the first publication.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the relevant info about this variable
        for processing.

    Returns
    -------
    : str
        If this is first publication, the string FIRST_PUBLICATION will be
        returned. If not, None will be returned.
    """
    if not var_dict['stored_data']:
        return 'FIRST_PUBLICATION'
    stored_data = var_dict['XXstored_dataXX']
    file_list = [os.path.split(f1)[-1]
                 for status, status_data in list(stored_data.items())
                 for dt, dt_list in list(status_data.items())
                 for f1 in dt_list
                 ]
    if not file_list:
        return 'FIRST_PUBLICATION'
    return None


def x_check_state_first_publication__mutmut_8(var_dict):
    """
    If stored_data dictionary is empty, this is the first publication.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the relevant info about this variable
        for processing.

    Returns
    -------
    : str
        If this is first publication, the string FIRST_PUBLICATION will be
        returned. If not, None will be returned.
    """
    if not var_dict['stored_data']:
        return 'FIRST_PUBLICATION'
    stored_data = var_dict['STORED_DATA']
    file_list = [os.path.split(f1)[-1]
                 for status, status_data in list(stored_data.items())
                 for dt, dt_list in list(status_data.items())
                 for f1 in dt_list
                 ]
    if not file_list:
        return 'FIRST_PUBLICATION'
    return None


def x_check_state_first_publication__mutmut_9(var_dict):
    """
    If stored_data dictionary is empty, this is the first publication.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the relevant info about this variable
        for processing.

    Returns
    -------
    : str
        If this is first publication, the string FIRST_PUBLICATION will be
        returned. If not, None will be returned.
    """
    if not var_dict['stored_data']:
        return 'FIRST_PUBLICATION'
    stored_data = var_dict['stored_data']
    file_list = None
    if not file_list:
        return 'FIRST_PUBLICATION'
    return None


def x_check_state_first_publication__mutmut_10(var_dict):
    """
    If stored_data dictionary is empty, this is the first publication.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the relevant info about this variable
        for processing.

    Returns
    -------
    : str
        If this is first publication, the string FIRST_PUBLICATION will be
        returned. If not, None will be returned.
    """
    if not var_dict['stored_data']:
        return 'FIRST_PUBLICATION'
    stored_data = var_dict['stored_data']
    file_list = [os.path.split(None)[-1]
                 for status, status_data in list(stored_data.items())
                 for dt, dt_list in list(status_data.items())
                 for f1 in dt_list
                 ]
    if not file_list:
        return 'FIRST_PUBLICATION'
    return None


def x_check_state_first_publication__mutmut_11(var_dict):
    """
    If stored_data dictionary is empty, this is the first publication.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the relevant info about this variable
        for processing.

    Returns
    -------
    : str
        If this is first publication, the string FIRST_PUBLICATION will be
        returned. If not, None will be returned.
    """
    if not var_dict['stored_data']:
        return 'FIRST_PUBLICATION'
    stored_data = var_dict['stored_data']
    file_list = [os.path.split(f1)[+1]
                 for status, status_data in list(stored_data.items())
                 for dt, dt_list in list(status_data.items())
                 for f1 in dt_list
                 ]
    if not file_list:
        return 'FIRST_PUBLICATION'
    return None


def x_check_state_first_publication__mutmut_12(var_dict):
    """
    If stored_data dictionary is empty, this is the first publication.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the relevant info about this variable
        for processing.

    Returns
    -------
    : str
        If this is first publication, the string FIRST_PUBLICATION will be
        returned. If not, None will be returned.
    """
    if not var_dict['stored_data']:
        return 'FIRST_PUBLICATION'
    stored_data = var_dict['stored_data']
    file_list = [os.path.split(f1)[-2]
                 for status, status_data in list(stored_data.items())
                 for dt, dt_list in list(status_data.items())
                 for f1 in dt_list
                 ]
    if not file_list:
        return 'FIRST_PUBLICATION'
    return None


def x_check_state_first_publication__mutmut_13(var_dict):
    """
    If stored_data dictionary is empty, this is the first publication.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the relevant info about this variable
        for processing.

    Returns
    -------
    : str
        If this is first publication, the string FIRST_PUBLICATION will be
        returned. If not, None will be returned.
    """
    if not var_dict['stored_data']:
        return 'FIRST_PUBLICATION'
    stored_data = var_dict['stored_data']
    file_list = [os.path.split(f1)[-1]
                 for status, status_data in list(None)
                 for dt, dt_list in list(status_data.items())
                 for f1 in dt_list
                 ]
    if not file_list:
        return 'FIRST_PUBLICATION'
    return None


def x_check_state_first_publication__mutmut_14(var_dict):
    """
    If stored_data dictionary is empty, this is the first publication.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the relevant info about this variable
        for processing.

    Returns
    -------
    : str
        If this is first publication, the string FIRST_PUBLICATION will be
        returned. If not, None will be returned.
    """
    if not var_dict['stored_data']:
        return 'FIRST_PUBLICATION'
    stored_data = var_dict['stored_data']
    file_list = [os.path.split(f1)[-1]
                 for status, status_data in list(stored_data.items())
                 for dt, dt_list in list(None)
                 for f1 in dt_list
                 ]
    if not file_list:
        return 'FIRST_PUBLICATION'
    return None


def x_check_state_first_publication__mutmut_15(var_dict):
    """
    If stored_data dictionary is empty, this is the first publication.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the relevant info about this variable
        for processing.

    Returns
    -------
    : str
        If this is first publication, the string FIRST_PUBLICATION will be
        returned. If not, None will be returned.
    """
    if not var_dict['stored_data']:
        return 'FIRST_PUBLICATION'
    stored_data = var_dict['stored_data']
    file_list = [os.path.split(f1)[-1]
                 for status, status_data in list(stored_data.items())
                 for dt, dt_list in list(status_data.items())
                 for f1 in dt_list
                 ]
    if file_list:
        return 'FIRST_PUBLICATION'
    return None


def x_check_state_first_publication__mutmut_16(var_dict):
    """
    If stored_data dictionary is empty, this is the first publication.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the relevant info about this variable
        for processing.

    Returns
    -------
    : str
        If this is first publication, the string FIRST_PUBLICATION will be
        returned. If not, None will be returned.
    """
    if not var_dict['stored_data']:
        return 'FIRST_PUBLICATION'
    stored_data = var_dict['stored_data']
    file_list = [os.path.split(f1)[-1]
                 for status, status_data in list(stored_data.items())
                 for dt, dt_list in list(status_data.items())
                 for f1 in dt_list
                 ]
    if not file_list:
        return 'XXFIRST_PUBLICATIONXX'
    return None


def x_check_state_first_publication__mutmut_17(var_dict):
    """
    If stored_data dictionary is empty, this is the first publication.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the relevant info about this variable
        for processing.

    Returns
    -------
    : str
        If this is first publication, the string FIRST_PUBLICATION will be
        returned. If not, None will be returned.
    """
    if not var_dict['stored_data']:
        return 'FIRST_PUBLICATION'
    stored_data = var_dict['stored_data']
    file_list = [os.path.split(f1)[-1]
                 for status, status_data in list(stored_data.items())
                 for dt, dt_list in list(status_data.items())
                 for f1 in dt_list
                 ]
    if not file_list:
        return 'first_publication'
    return None

x_check_state_first_publication__mutmut_mutants : ClassVar[MutantDict] = {
'x_check_state_first_publication__mutmut_1': x_check_state_first_publication__mutmut_1, 
    'x_check_state_first_publication__mutmut_2': x_check_state_first_publication__mutmut_2, 
    'x_check_state_first_publication__mutmut_3': x_check_state_first_publication__mutmut_3, 
    'x_check_state_first_publication__mutmut_4': x_check_state_first_publication__mutmut_4, 
    'x_check_state_first_publication__mutmut_5': x_check_state_first_publication__mutmut_5, 
    'x_check_state_first_publication__mutmut_6': x_check_state_first_publication__mutmut_6, 
    'x_check_state_first_publication__mutmut_7': x_check_state_first_publication__mutmut_7, 
    'x_check_state_first_publication__mutmut_8': x_check_state_first_publication__mutmut_8, 
    'x_check_state_first_publication__mutmut_9': x_check_state_first_publication__mutmut_9, 
    'x_check_state_first_publication__mutmut_10': x_check_state_first_publication__mutmut_10, 
    'x_check_state_first_publication__mutmut_11': x_check_state_first_publication__mutmut_11, 
    'x_check_state_first_publication__mutmut_12': x_check_state_first_publication__mutmut_12, 
    'x_check_state_first_publication__mutmut_13': x_check_state_first_publication__mutmut_13, 
    'x_check_state_first_publication__mutmut_14': x_check_state_first_publication__mutmut_14, 
    'x_check_state_first_publication__mutmut_15': x_check_state_first_publication__mutmut_15, 
    'x_check_state_first_publication__mutmut_16': x_check_state_first_publication__mutmut_16, 
    'x_check_state_first_publication__mutmut_17': x_check_state_first_publication__mutmut_17
}

def check_state_first_publication(*args, **kwargs):
    result = _mutmut_trampoline(x_check_state_first_publication__mutmut_orig, x_check_state_first_publication__mutmut_mutants, args, kwargs)
    return result 

check_state_first_publication.__signature__ = _mutmut_signature(x_check_state_first_publication__mutmut_orig)
x_check_state_first_publication__mutmut_orig.__name__ = 'x_check_state_first_publication'


def x_check_state_multiple_embargoed__mutmut_orig(var_dict):
    """
    Check if there is already a datestamp in embargoed, different to the
    datestamp being published.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the relevant info about this variable
        for processing.

    Returns
    -------
    : str
        If there is already data with a different datestamp in the embargoed
        state, the string FIRST_PUBLICATION will be
        returned. If not, None will be returned.
    """
    try:
        stored_data = var_dict['stored_data']
        embargoed_data = stored_data['EMBARGOED']
    except KeyError:
        return None
    if len(embargoed_data) > 1:
        return 'MULTIPLE_EMBARGOED'
    if len(embargoed_data) == 1:
        if var_dict['new_datestamp'] not in list(embargoed_data.keys()):
            return 'MULTIPLE_EMBARGOED'
    return None


def x_check_state_multiple_embargoed__mutmut_1(var_dict):
    """
    Check if there is already a datestamp in embargoed, different to the
    datestamp being published.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the relevant info about this variable
        for processing.

    Returns
    -------
    : str
        If there is already data with a different datestamp in the embargoed
        state, the string FIRST_PUBLICATION will be
        returned. If not, None will be returned.
    """
    try:
        stored_data = None
        embargoed_data = stored_data['EMBARGOED']
    except KeyError:
        return None
    if len(embargoed_data) > 1:
        return 'MULTIPLE_EMBARGOED'
    if len(embargoed_data) == 1:
        if var_dict['new_datestamp'] not in list(embargoed_data.keys()):
            return 'MULTIPLE_EMBARGOED'
    return None


def x_check_state_multiple_embargoed__mutmut_2(var_dict):
    """
    Check if there is already a datestamp in embargoed, different to the
    datestamp being published.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the relevant info about this variable
        for processing.

    Returns
    -------
    : str
        If there is already data with a different datestamp in the embargoed
        state, the string FIRST_PUBLICATION will be
        returned. If not, None will be returned.
    """
    try:
        stored_data = var_dict['XXstored_dataXX']
        embargoed_data = stored_data['EMBARGOED']
    except KeyError:
        return None
    if len(embargoed_data) > 1:
        return 'MULTIPLE_EMBARGOED'
    if len(embargoed_data) == 1:
        if var_dict['new_datestamp'] not in list(embargoed_data.keys()):
            return 'MULTIPLE_EMBARGOED'
    return None


def x_check_state_multiple_embargoed__mutmut_3(var_dict):
    """
    Check if there is already a datestamp in embargoed, different to the
    datestamp being published.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the relevant info about this variable
        for processing.

    Returns
    -------
    : str
        If there is already data with a different datestamp in the embargoed
        state, the string FIRST_PUBLICATION will be
        returned. If not, None will be returned.
    """
    try:
        stored_data = var_dict['STORED_DATA']
        embargoed_data = stored_data['EMBARGOED']
    except KeyError:
        return None
    if len(embargoed_data) > 1:
        return 'MULTIPLE_EMBARGOED'
    if len(embargoed_data) == 1:
        if var_dict['new_datestamp'] not in list(embargoed_data.keys()):
            return 'MULTIPLE_EMBARGOED'
    return None


def x_check_state_multiple_embargoed__mutmut_4(var_dict):
    """
    Check if there is already a datestamp in embargoed, different to the
    datestamp being published.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the relevant info about this variable
        for processing.

    Returns
    -------
    : str
        If there is already data with a different datestamp in the embargoed
        state, the string FIRST_PUBLICATION will be
        returned. If not, None will be returned.
    """
    try:
        stored_data = var_dict['stored_data']
        embargoed_data = None
    except KeyError:
        return None
    if len(embargoed_data) > 1:
        return 'MULTIPLE_EMBARGOED'
    if len(embargoed_data) == 1:
        if var_dict['new_datestamp'] not in list(embargoed_data.keys()):
            return 'MULTIPLE_EMBARGOED'
    return None


def x_check_state_multiple_embargoed__mutmut_5(var_dict):
    """
    Check if there is already a datestamp in embargoed, different to the
    datestamp being published.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the relevant info about this variable
        for processing.

    Returns
    -------
    : str
        If there is already data with a different datestamp in the embargoed
        state, the string FIRST_PUBLICATION will be
        returned. If not, None will be returned.
    """
    try:
        stored_data = var_dict['stored_data']
        embargoed_data = stored_data['XXEMBARGOEDXX']
    except KeyError:
        return None
    if len(embargoed_data) > 1:
        return 'MULTIPLE_EMBARGOED'
    if len(embargoed_data) == 1:
        if var_dict['new_datestamp'] not in list(embargoed_data.keys()):
            return 'MULTIPLE_EMBARGOED'
    return None


def x_check_state_multiple_embargoed__mutmut_6(var_dict):
    """
    Check if there is already a datestamp in embargoed, different to the
    datestamp being published.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the relevant info about this variable
        for processing.

    Returns
    -------
    : str
        If there is already data with a different datestamp in the embargoed
        state, the string FIRST_PUBLICATION will be
        returned. If not, None will be returned.
    """
    try:
        stored_data = var_dict['stored_data']
        embargoed_data = stored_data['embargoed']
    except KeyError:
        return None
    if len(embargoed_data) > 1:
        return 'MULTIPLE_EMBARGOED'
    if len(embargoed_data) == 1:
        if var_dict['new_datestamp'] not in list(embargoed_data.keys()):
            return 'MULTIPLE_EMBARGOED'
    return None


def x_check_state_multiple_embargoed__mutmut_7(var_dict):
    """
    Check if there is already a datestamp in embargoed, different to the
    datestamp being published.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the relevant info about this variable
        for processing.

    Returns
    -------
    : str
        If there is already data with a different datestamp in the embargoed
        state, the string FIRST_PUBLICATION will be
        returned. If not, None will be returned.
    """
    try:
        stored_data = var_dict['stored_data']
        embargoed_data = stored_data['EMBARGOED']
    except KeyError:
        return None
    if len(embargoed_data) >= 1:
        return 'MULTIPLE_EMBARGOED'
    if len(embargoed_data) == 1:
        if var_dict['new_datestamp'] not in list(embargoed_data.keys()):
            return 'MULTIPLE_EMBARGOED'
    return None


def x_check_state_multiple_embargoed__mutmut_8(var_dict):
    """
    Check if there is already a datestamp in embargoed, different to the
    datestamp being published.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the relevant info about this variable
        for processing.

    Returns
    -------
    : str
        If there is already data with a different datestamp in the embargoed
        state, the string FIRST_PUBLICATION will be
        returned. If not, None will be returned.
    """
    try:
        stored_data = var_dict['stored_data']
        embargoed_data = stored_data['EMBARGOED']
    except KeyError:
        return None
    if len(embargoed_data) > 2:
        return 'MULTIPLE_EMBARGOED'
    if len(embargoed_data) == 1:
        if var_dict['new_datestamp'] not in list(embargoed_data.keys()):
            return 'MULTIPLE_EMBARGOED'
    return None


def x_check_state_multiple_embargoed__mutmut_9(var_dict):
    """
    Check if there is already a datestamp in embargoed, different to the
    datestamp being published.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the relevant info about this variable
        for processing.

    Returns
    -------
    : str
        If there is already data with a different datestamp in the embargoed
        state, the string FIRST_PUBLICATION will be
        returned. If not, None will be returned.
    """
    try:
        stored_data = var_dict['stored_data']
        embargoed_data = stored_data['EMBARGOED']
    except KeyError:
        return None
    if len(embargoed_data) > 1:
        return 'XXMULTIPLE_EMBARGOEDXX'
    if len(embargoed_data) == 1:
        if var_dict['new_datestamp'] not in list(embargoed_data.keys()):
            return 'MULTIPLE_EMBARGOED'
    return None


def x_check_state_multiple_embargoed__mutmut_10(var_dict):
    """
    Check if there is already a datestamp in embargoed, different to the
    datestamp being published.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the relevant info about this variable
        for processing.

    Returns
    -------
    : str
        If there is already data with a different datestamp in the embargoed
        state, the string FIRST_PUBLICATION will be
        returned. If not, None will be returned.
    """
    try:
        stored_data = var_dict['stored_data']
        embargoed_data = stored_data['EMBARGOED']
    except KeyError:
        return None
    if len(embargoed_data) > 1:
        return 'multiple_embargoed'
    if len(embargoed_data) == 1:
        if var_dict['new_datestamp'] not in list(embargoed_data.keys()):
            return 'MULTIPLE_EMBARGOED'
    return None


def x_check_state_multiple_embargoed__mutmut_11(var_dict):
    """
    Check if there is already a datestamp in embargoed, different to the
    datestamp being published.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the relevant info about this variable
        for processing.

    Returns
    -------
    : str
        If there is already data with a different datestamp in the embargoed
        state, the string FIRST_PUBLICATION will be
        returned. If not, None will be returned.
    """
    try:
        stored_data = var_dict['stored_data']
        embargoed_data = stored_data['EMBARGOED']
    except KeyError:
        return None
    if len(embargoed_data) > 1:
        return 'MULTIPLE_EMBARGOED'
    if len(embargoed_data) != 1:
        if var_dict['new_datestamp'] not in list(embargoed_data.keys()):
            return 'MULTIPLE_EMBARGOED'
    return None


def x_check_state_multiple_embargoed__mutmut_12(var_dict):
    """
    Check if there is already a datestamp in embargoed, different to the
    datestamp being published.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the relevant info about this variable
        for processing.

    Returns
    -------
    : str
        If there is already data with a different datestamp in the embargoed
        state, the string FIRST_PUBLICATION will be
        returned. If not, None will be returned.
    """
    try:
        stored_data = var_dict['stored_data']
        embargoed_data = stored_data['EMBARGOED']
    except KeyError:
        return None
    if len(embargoed_data) > 1:
        return 'MULTIPLE_EMBARGOED'
    if len(embargoed_data) == 2:
        if var_dict['new_datestamp'] not in list(embargoed_data.keys()):
            return 'MULTIPLE_EMBARGOED'
    return None


def x_check_state_multiple_embargoed__mutmut_13(var_dict):
    """
    Check if there is already a datestamp in embargoed, different to the
    datestamp being published.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the relevant info about this variable
        for processing.

    Returns
    -------
    : str
        If there is already data with a different datestamp in the embargoed
        state, the string FIRST_PUBLICATION will be
        returned. If not, None will be returned.
    """
    try:
        stored_data = var_dict['stored_data']
        embargoed_data = stored_data['EMBARGOED']
    except KeyError:
        return None
    if len(embargoed_data) > 1:
        return 'MULTIPLE_EMBARGOED'
    if len(embargoed_data) == 1:
        if var_dict['XXnew_datestampXX'] not in list(embargoed_data.keys()):
            return 'MULTIPLE_EMBARGOED'
    return None


def x_check_state_multiple_embargoed__mutmut_14(var_dict):
    """
    Check if there is already a datestamp in embargoed, different to the
    datestamp being published.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the relevant info about this variable
        for processing.

    Returns
    -------
    : str
        If there is already data with a different datestamp in the embargoed
        state, the string FIRST_PUBLICATION will be
        returned. If not, None will be returned.
    """
    try:
        stored_data = var_dict['stored_data']
        embargoed_data = stored_data['EMBARGOED']
    except KeyError:
        return None
    if len(embargoed_data) > 1:
        return 'MULTIPLE_EMBARGOED'
    if len(embargoed_data) == 1:
        if var_dict['NEW_DATESTAMP'] not in list(embargoed_data.keys()):
            return 'MULTIPLE_EMBARGOED'
    return None


def x_check_state_multiple_embargoed__mutmut_15(var_dict):
    """
    Check if there is already a datestamp in embargoed, different to the
    datestamp being published.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the relevant info about this variable
        for processing.

    Returns
    -------
    : str
        If there is already data with a different datestamp in the embargoed
        state, the string FIRST_PUBLICATION will be
        returned. If not, None will be returned.
    """
    try:
        stored_data = var_dict['stored_data']
        embargoed_data = stored_data['EMBARGOED']
    except KeyError:
        return None
    if len(embargoed_data) > 1:
        return 'MULTIPLE_EMBARGOED'
    if len(embargoed_data) == 1:
        if var_dict['new_datestamp'] in list(embargoed_data.keys()):
            return 'MULTIPLE_EMBARGOED'
    return None


def x_check_state_multiple_embargoed__mutmut_16(var_dict):
    """
    Check if there is already a datestamp in embargoed, different to the
    datestamp being published.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the relevant info about this variable
        for processing.

    Returns
    -------
    : str
        If there is already data with a different datestamp in the embargoed
        state, the string FIRST_PUBLICATION will be
        returned. If not, None will be returned.
    """
    try:
        stored_data = var_dict['stored_data']
        embargoed_data = stored_data['EMBARGOED']
    except KeyError:
        return None
    if len(embargoed_data) > 1:
        return 'MULTIPLE_EMBARGOED'
    if len(embargoed_data) == 1:
        if var_dict['new_datestamp'] not in list(None):
            return 'MULTIPLE_EMBARGOED'
    return None


def x_check_state_multiple_embargoed__mutmut_17(var_dict):
    """
    Check if there is already a datestamp in embargoed, different to the
    datestamp being published.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the relevant info about this variable
        for processing.

    Returns
    -------
    : str
        If there is already data with a different datestamp in the embargoed
        state, the string FIRST_PUBLICATION will be
        returned. If not, None will be returned.
    """
    try:
        stored_data = var_dict['stored_data']
        embargoed_data = stored_data['EMBARGOED']
    except KeyError:
        return None
    if len(embargoed_data) > 1:
        return 'MULTIPLE_EMBARGOED'
    if len(embargoed_data) == 1:
        if var_dict['new_datestamp'] not in list(embargoed_data.keys()):
            return 'XXMULTIPLE_EMBARGOEDXX'
    return None


def x_check_state_multiple_embargoed__mutmut_18(var_dict):
    """
    Check if there is already a datestamp in embargoed, different to the
    datestamp being published.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the relevant info about this variable
        for processing.

    Returns
    -------
    : str
        If there is already data with a different datestamp in the embargoed
        state, the string FIRST_PUBLICATION will be
        returned. If not, None will be returned.
    """
    try:
        stored_data = var_dict['stored_data']
        embargoed_data = stored_data['EMBARGOED']
    except KeyError:
        return None
    if len(embargoed_data) > 1:
        return 'MULTIPLE_EMBARGOED'
    if len(embargoed_data) == 1:
        if var_dict['new_datestamp'] not in list(embargoed_data.keys()):
            return 'multiple_embargoed'
    return None

x_check_state_multiple_embargoed__mutmut_mutants : ClassVar[MutantDict] = {
'x_check_state_multiple_embargoed__mutmut_1': x_check_state_multiple_embargoed__mutmut_1, 
    'x_check_state_multiple_embargoed__mutmut_2': x_check_state_multiple_embargoed__mutmut_2, 
    'x_check_state_multiple_embargoed__mutmut_3': x_check_state_multiple_embargoed__mutmut_3, 
    'x_check_state_multiple_embargoed__mutmut_4': x_check_state_multiple_embargoed__mutmut_4, 
    'x_check_state_multiple_embargoed__mutmut_5': x_check_state_multiple_embargoed__mutmut_5, 
    'x_check_state_multiple_embargoed__mutmut_6': x_check_state_multiple_embargoed__mutmut_6, 
    'x_check_state_multiple_embargoed__mutmut_7': x_check_state_multiple_embargoed__mutmut_7, 
    'x_check_state_multiple_embargoed__mutmut_8': x_check_state_multiple_embargoed__mutmut_8, 
    'x_check_state_multiple_embargoed__mutmut_9': x_check_state_multiple_embargoed__mutmut_9, 
    'x_check_state_multiple_embargoed__mutmut_10': x_check_state_multiple_embargoed__mutmut_10, 
    'x_check_state_multiple_embargoed__mutmut_11': x_check_state_multiple_embargoed__mutmut_11, 
    'x_check_state_multiple_embargoed__mutmut_12': x_check_state_multiple_embargoed__mutmut_12, 
    'x_check_state_multiple_embargoed__mutmut_13': x_check_state_multiple_embargoed__mutmut_13, 
    'x_check_state_multiple_embargoed__mutmut_14': x_check_state_multiple_embargoed__mutmut_14, 
    'x_check_state_multiple_embargoed__mutmut_15': x_check_state_multiple_embargoed__mutmut_15, 
    'x_check_state_multiple_embargoed__mutmut_16': x_check_state_multiple_embargoed__mutmut_16, 
    'x_check_state_multiple_embargoed__mutmut_17': x_check_state_multiple_embargoed__mutmut_17, 
    'x_check_state_multiple_embargoed__mutmut_18': x_check_state_multiple_embargoed__mutmut_18
}

def check_state_multiple_embargoed(*args, **kwargs):
    result = _mutmut_trampoline(x_check_state_multiple_embargoed__mutmut_orig, x_check_state_multiple_embargoed__mutmut_mutants, args, kwargs)
    return result 

check_state_multiple_embargoed.__signature__ = _mutmut_signature(x_check_state_multiple_embargoed__mutmut_orig)
x_check_state_multiple_embargoed__mutmut_orig.__name__ = 'x_check_state_multiple_embargoed'


def x_get_stored_state_checkers__mutmut_orig():
    """
    Get the list of functions to apply to the dsata for each
    |MIP output variable| dictionary to check what archiving
    operation is required based on the files to archive and
    the current files already archived.

    Returns
    -------
    : list
        A list of functions to check the stored data state.
    """
    # The order of these checkers is important
    # Make sure they are listed in the order that checks should be run
    # Checks for error states should be listed first, followed by valid
    # states
    mass_state_checkers = [
        # error state checks
        check_state_previously_published_datestamp,
        check_state_already_published,
        check_state_multiple_embargoed,
        # valid state checks
        check_state_extending_published,
        check_state_extending_embargoed,
        check_state_recovery_continuation,
        check_state_withdrawn,
        check_state_first_publication,
    ]
    return mass_state_checkers


def x_get_stored_state_checkers__mutmut_1():
    """
    Get the list of functions to apply to the dsata for each
    |MIP output variable| dictionary to check what archiving
    operation is required based on the files to archive and
    the current files already archived.

    Returns
    -------
    : list
        A list of functions to check the stored data state.
    """
    # The order of these checkers is important
    # Make sure they are listed in the order that checks should be run
    # Checks for error states should be listed first, followed by valid
    # states
    mass_state_checkers = None
    return mass_state_checkers

x_get_stored_state_checkers__mutmut_mutants : ClassVar[MutantDict] = {
'x_get_stored_state_checkers__mutmut_1': x_get_stored_state_checkers__mutmut_1
}

def get_stored_state_checkers(*args, **kwargs):
    result = _mutmut_trampoline(x_get_stored_state_checkers__mutmut_orig, x_get_stored_state_checkers__mutmut_mutants, args, kwargs)
    return result 

get_stored_state_checkers.__signature__ = _mutmut_signature(x_get_stored_state_checkers__mutmut_orig)
x_get_stored_state_checkers__mutmut_orig.__name__ = 'x_get_stored_state_checkers'


def x_get_stored_state__mutmut_orig(var_dict):
    """
    Get the archiving operation required for this |MIP output variable| based
    on the state of already stored data.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the relevant info about this variable
        for processing.

    Returns
    -------
    : str
        The state of the stored data for this variable and the type of
        archiving operation required.
    """
    checkers = get_stored_state_checkers()
    for checker in checkers:
        new_state = checker(var_dict)
        if new_state:
            return new_state

    # If we get to this state,  none of the status checkers were a match
    # so we have an error of unknown type for this variable.
    # If the state of stored seems valid, then you may need to add or edit
    # a checker to capture that particular valid which is not currently being
    # handled
    new_state = 'UNKNOWN'
    return new_state


def x_get_stored_state__mutmut_1(var_dict):
    """
    Get the archiving operation required for this |MIP output variable| based
    on the state of already stored data.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the relevant info about this variable
        for processing.

    Returns
    -------
    : str
        The state of the stored data for this variable and the type of
        archiving operation required.
    """
    checkers = None
    for checker in checkers:
        new_state = checker(var_dict)
        if new_state:
            return new_state

    # If we get to this state,  none of the status checkers were a match
    # so we have an error of unknown type for this variable.
    # If the state of stored seems valid, then you may need to add or edit
    # a checker to capture that particular valid which is not currently being
    # handled
    new_state = 'UNKNOWN'
    return new_state


def x_get_stored_state__mutmut_2(var_dict):
    """
    Get the archiving operation required for this |MIP output variable| based
    on the state of already stored data.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the relevant info about this variable
        for processing.

    Returns
    -------
    : str
        The state of the stored data for this variable and the type of
        archiving operation required.
    """
    checkers = get_stored_state_checkers()
    for checker in checkers:
        new_state = None
        if new_state:
            return new_state

    # If we get to this state,  none of the status checkers were a match
    # so we have an error of unknown type for this variable.
    # If the state of stored seems valid, then you may need to add or edit
    # a checker to capture that particular valid which is not currently being
    # handled
    new_state = 'UNKNOWN'
    return new_state


def x_get_stored_state__mutmut_3(var_dict):
    """
    Get the archiving operation required for this |MIP output variable| based
    on the state of already stored data.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the relevant info about this variable
        for processing.

    Returns
    -------
    : str
        The state of the stored data for this variable and the type of
        archiving operation required.
    """
    checkers = get_stored_state_checkers()
    for checker in checkers:
        new_state = checker(None)
        if new_state:
            return new_state

    # If we get to this state,  none of the status checkers were a match
    # so we have an error of unknown type for this variable.
    # If the state of stored seems valid, then you may need to add or edit
    # a checker to capture that particular valid which is not currently being
    # handled
    new_state = 'UNKNOWN'
    return new_state


def x_get_stored_state__mutmut_4(var_dict):
    """
    Get the archiving operation required for this |MIP output variable| based
    on the state of already stored data.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the relevant info about this variable
        for processing.

    Returns
    -------
    : str
        The state of the stored data for this variable and the type of
        archiving operation required.
    """
    checkers = get_stored_state_checkers()
    for checker in checkers:
        new_state = checker(var_dict)
        if new_state:
            return new_state

    # If we get to this state,  none of the status checkers were a match
    # so we have an error of unknown type for this variable.
    # If the state of stored seems valid, then you may need to add or edit
    # a checker to capture that particular valid which is not currently being
    # handled
    new_state = None
    return new_state


def x_get_stored_state__mutmut_5(var_dict):
    """
    Get the archiving operation required for this |MIP output variable| based
    on the state of already stored data.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the relevant info about this variable
        for processing.

    Returns
    -------
    : str
        The state of the stored data for this variable and the type of
        archiving operation required.
    """
    checkers = get_stored_state_checkers()
    for checker in checkers:
        new_state = checker(var_dict)
        if new_state:
            return new_state

    # If we get to this state,  none of the status checkers were a match
    # so we have an error of unknown type for this variable.
    # If the state of stored seems valid, then you may need to add or edit
    # a checker to capture that particular valid which is not currently being
    # handled
    new_state = 'XXUNKNOWNXX'
    return new_state


def x_get_stored_state__mutmut_6(var_dict):
    """
    Get the archiving operation required for this |MIP output variable| based
    on the state of already stored data.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the relevant info about this variable
        for processing.

    Returns
    -------
    : str
        The state of the stored data for this variable and the type of
        archiving operation required.
    """
    checkers = get_stored_state_checkers()
    for checker in checkers:
        new_state = checker(var_dict)
        if new_state:
            return new_state

    # If we get to this state,  none of the status checkers were a match
    # so we have an error of unknown type for this variable.
    # If the state of stored seems valid, then you may need to add or edit
    # a checker to capture that particular valid which is not currently being
    # handled
    new_state = 'unknown'
    return new_state

x_get_stored_state__mutmut_mutants : ClassVar[MutantDict] = {
'x_get_stored_state__mutmut_1': x_get_stored_state__mutmut_1, 
    'x_get_stored_state__mutmut_2': x_get_stored_state__mutmut_2, 
    'x_get_stored_state__mutmut_3': x_get_stored_state__mutmut_3, 
    'x_get_stored_state__mutmut_4': x_get_stored_state__mutmut_4, 
    'x_get_stored_state__mutmut_5': x_get_stored_state__mutmut_5, 
    'x_get_stored_state__mutmut_6': x_get_stored_state__mutmut_6
}

def get_stored_state(*args, **kwargs):
    result = _mutmut_trampoline(x_get_stored_state__mutmut_orig, x_get_stored_state__mutmut_mutants, args, kwargs)
    return result 

get_stored_state.__signature__ = _mutmut_signature(x_get_stored_state__mutmut_orig)
x_get_stored_state__mutmut_orig.__name__ = 'x_get_stored_state'
