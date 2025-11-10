# (C) British Crown Copyright 2019-2025, Met Office.
# Please see LICENSE.md for license details.
"""
The :mod:`mass` module contains the code required to archive
|output netCDF files| to MASS.
"""

import datetime
import logging
import os
import shutil
import tempfile

from typing import List, Dict, Tuple

from cdds.common import construct_string_from_facet_string
from cdds.common.mass import (mass_isdir, mass_mkdir, mass_move, mass_put, mass_rmdir,
                              mass_rm_empty_dirs, mass_test, mass_list_records)
from cdds.common.request.request import Request
from cdds.common.plugins.plugins import PluginStore

from cdds.archive.constants import (DATA_PUBLICATION_STATUS_DICT,
                                    MASS_STATUS_DICT,
                                    SUPERSEDED_INFO_FILE_STR)
from cdds.archive.stored_state_checks import get_stored_state
from cdds.common.constants import DATESTAMP_PARSER_STR
from cdds.common.grids import retrieve_grid_info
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


def x_construct_mass_paths__mutmut_orig(
        mip_approved_variables: List[Dict[str, str]], request: Request, mass_path_root: str,
        datestamp: str, new_status: str) -> List[Dict[str, str]]:
    """
    Construct the path where the data for each variable will be archived, and add the path to each of the
    variable dictionaries.

    :param mip_approved_variables: A list of dictionaries, each dictionary containing all the information
        specific to one |MIP output variable| required to archive the relevant |output netCDF files|.
    :type mip_approved_variables: List[Dict[str, str]]
    :param request: The information about the request being processed by this package.
    :type request: Request
    :param mass_path_root: The path to the root mass location for archiving data.
    :type mass_path_root: str
    :param datestamp: The datestamp to use as the data version for archiving. Format: vYYYYMMDD e.g. v20190526
    :type datestamp: str
    :param new_status: The status in the archive of the data after archiving. Taken from the list
        DATA_PUBLICATION_STATUS_DICT in constants.py.
    :type new_status: str
    :return: A list of dictionaries representing the variables to be processed, with the path in the archive for
        the data for this variable.
    :rtype: List[Dict[str, str]]
    """

    var_list = []
    for var_dict in mip_approved_variables:
        mass_path = get_archive_path(mass_path_root, var_dict, request)
        status_suffix = os.path.join(new_status, datestamp)
        var_dict.update({'new_datestamp': datestamp,
                         'mass_path': mass_path,
                         'mass_status_suffix': status_suffix})

        var_list += [var_dict]
    return var_list


def x_construct_mass_paths__mutmut_1(
        mip_approved_variables: List[Dict[str, str]], request: Request, mass_path_root: str,
        datestamp: str, new_status: str) -> List[Dict[str, str]]:
    """
    Construct the path where the data for each variable will be archived, and add the path to each of the
    variable dictionaries.

    :param mip_approved_variables: A list of dictionaries, each dictionary containing all the information
        specific to one |MIP output variable| required to archive the relevant |output netCDF files|.
    :type mip_approved_variables: List[Dict[str, str]]
    :param request: The information about the request being processed by this package.
    :type request: Request
    :param mass_path_root: The path to the root mass location for archiving data.
    :type mass_path_root: str
    :param datestamp: The datestamp to use as the data version for archiving. Format: vYYYYMMDD e.g. v20190526
    :type datestamp: str
    :param new_status: The status in the archive of the data after archiving. Taken from the list
        DATA_PUBLICATION_STATUS_DICT in constants.py.
    :type new_status: str
    :return: A list of dictionaries representing the variables to be processed, with the path in the archive for
        the data for this variable.
    :rtype: List[Dict[str, str]]
    """

    var_list = None
    for var_dict in mip_approved_variables:
        mass_path = get_archive_path(mass_path_root, var_dict, request)
        status_suffix = os.path.join(new_status, datestamp)
        var_dict.update({'new_datestamp': datestamp,
                         'mass_path': mass_path,
                         'mass_status_suffix': status_suffix})

        var_list += [var_dict]
    return var_list


def x_construct_mass_paths__mutmut_2(
        mip_approved_variables: List[Dict[str, str]], request: Request, mass_path_root: str,
        datestamp: str, new_status: str) -> List[Dict[str, str]]:
    """
    Construct the path where the data for each variable will be archived, and add the path to each of the
    variable dictionaries.

    :param mip_approved_variables: A list of dictionaries, each dictionary containing all the information
        specific to one |MIP output variable| required to archive the relevant |output netCDF files|.
    :type mip_approved_variables: List[Dict[str, str]]
    :param request: The information about the request being processed by this package.
    :type request: Request
    :param mass_path_root: The path to the root mass location for archiving data.
    :type mass_path_root: str
    :param datestamp: The datestamp to use as the data version for archiving. Format: vYYYYMMDD e.g. v20190526
    :type datestamp: str
    :param new_status: The status in the archive of the data after archiving. Taken from the list
        DATA_PUBLICATION_STATUS_DICT in constants.py.
    :type new_status: str
    :return: A list of dictionaries representing the variables to be processed, with the path in the archive for
        the data for this variable.
    :rtype: List[Dict[str, str]]
    """

    var_list = []
    for var_dict in mip_approved_variables:
        mass_path = None
        status_suffix = os.path.join(new_status, datestamp)
        var_dict.update({'new_datestamp': datestamp,
                         'mass_path': mass_path,
                         'mass_status_suffix': status_suffix})

        var_list += [var_dict]
    return var_list


def x_construct_mass_paths__mutmut_3(
        mip_approved_variables: List[Dict[str, str]], request: Request, mass_path_root: str,
        datestamp: str, new_status: str) -> List[Dict[str, str]]:
    """
    Construct the path where the data for each variable will be archived, and add the path to each of the
    variable dictionaries.

    :param mip_approved_variables: A list of dictionaries, each dictionary containing all the information
        specific to one |MIP output variable| required to archive the relevant |output netCDF files|.
    :type mip_approved_variables: List[Dict[str, str]]
    :param request: The information about the request being processed by this package.
    :type request: Request
    :param mass_path_root: The path to the root mass location for archiving data.
    :type mass_path_root: str
    :param datestamp: The datestamp to use as the data version for archiving. Format: vYYYYMMDD e.g. v20190526
    :type datestamp: str
    :param new_status: The status in the archive of the data after archiving. Taken from the list
        DATA_PUBLICATION_STATUS_DICT in constants.py.
    :type new_status: str
    :return: A list of dictionaries representing the variables to be processed, with the path in the archive for
        the data for this variable.
    :rtype: List[Dict[str, str]]
    """

    var_list = []
    for var_dict in mip_approved_variables:
        mass_path = get_archive_path(None, var_dict, request)
        status_suffix = os.path.join(new_status, datestamp)
        var_dict.update({'new_datestamp': datestamp,
                         'mass_path': mass_path,
                         'mass_status_suffix': status_suffix})

        var_list += [var_dict]
    return var_list


def x_construct_mass_paths__mutmut_4(
        mip_approved_variables: List[Dict[str, str]], request: Request, mass_path_root: str,
        datestamp: str, new_status: str) -> List[Dict[str, str]]:
    """
    Construct the path where the data for each variable will be archived, and add the path to each of the
    variable dictionaries.

    :param mip_approved_variables: A list of dictionaries, each dictionary containing all the information
        specific to one |MIP output variable| required to archive the relevant |output netCDF files|.
    :type mip_approved_variables: List[Dict[str, str]]
    :param request: The information about the request being processed by this package.
    :type request: Request
    :param mass_path_root: The path to the root mass location for archiving data.
    :type mass_path_root: str
    :param datestamp: The datestamp to use as the data version for archiving. Format: vYYYYMMDD e.g. v20190526
    :type datestamp: str
    :param new_status: The status in the archive of the data after archiving. Taken from the list
        DATA_PUBLICATION_STATUS_DICT in constants.py.
    :type new_status: str
    :return: A list of dictionaries representing the variables to be processed, with the path in the archive for
        the data for this variable.
    :rtype: List[Dict[str, str]]
    """

    var_list = []
    for var_dict in mip_approved_variables:
        mass_path = get_archive_path(mass_path_root, None, request)
        status_suffix = os.path.join(new_status, datestamp)
        var_dict.update({'new_datestamp': datestamp,
                         'mass_path': mass_path,
                         'mass_status_suffix': status_suffix})

        var_list += [var_dict]
    return var_list


def x_construct_mass_paths__mutmut_5(
        mip_approved_variables: List[Dict[str, str]], request: Request, mass_path_root: str,
        datestamp: str, new_status: str) -> List[Dict[str, str]]:
    """
    Construct the path where the data for each variable will be archived, and add the path to each of the
    variable dictionaries.

    :param mip_approved_variables: A list of dictionaries, each dictionary containing all the information
        specific to one |MIP output variable| required to archive the relevant |output netCDF files|.
    :type mip_approved_variables: List[Dict[str, str]]
    :param request: The information about the request being processed by this package.
    :type request: Request
    :param mass_path_root: The path to the root mass location for archiving data.
    :type mass_path_root: str
    :param datestamp: The datestamp to use as the data version for archiving. Format: vYYYYMMDD e.g. v20190526
    :type datestamp: str
    :param new_status: The status in the archive of the data after archiving. Taken from the list
        DATA_PUBLICATION_STATUS_DICT in constants.py.
    :type new_status: str
    :return: A list of dictionaries representing the variables to be processed, with the path in the archive for
        the data for this variable.
    :rtype: List[Dict[str, str]]
    """

    var_list = []
    for var_dict in mip_approved_variables:
        mass_path = get_archive_path(mass_path_root, var_dict, None)
        status_suffix = os.path.join(new_status, datestamp)
        var_dict.update({'new_datestamp': datestamp,
                         'mass_path': mass_path,
                         'mass_status_suffix': status_suffix})

        var_list += [var_dict]
    return var_list


def x_construct_mass_paths__mutmut_6(
        mip_approved_variables: List[Dict[str, str]], request: Request, mass_path_root: str,
        datestamp: str, new_status: str) -> List[Dict[str, str]]:
    """
    Construct the path where the data for each variable will be archived, and add the path to each of the
    variable dictionaries.

    :param mip_approved_variables: A list of dictionaries, each dictionary containing all the information
        specific to one |MIP output variable| required to archive the relevant |output netCDF files|.
    :type mip_approved_variables: List[Dict[str, str]]
    :param request: The information about the request being processed by this package.
    :type request: Request
    :param mass_path_root: The path to the root mass location for archiving data.
    :type mass_path_root: str
    :param datestamp: The datestamp to use as the data version for archiving. Format: vYYYYMMDD e.g. v20190526
    :type datestamp: str
    :param new_status: The status in the archive of the data after archiving. Taken from the list
        DATA_PUBLICATION_STATUS_DICT in constants.py.
    :type new_status: str
    :return: A list of dictionaries representing the variables to be processed, with the path in the archive for
        the data for this variable.
    :rtype: List[Dict[str, str]]
    """

    var_list = []
    for var_dict in mip_approved_variables:
        mass_path = get_archive_path(var_dict, request)
        status_suffix = os.path.join(new_status, datestamp)
        var_dict.update({'new_datestamp': datestamp,
                         'mass_path': mass_path,
                         'mass_status_suffix': status_suffix})

        var_list += [var_dict]
    return var_list


def x_construct_mass_paths__mutmut_7(
        mip_approved_variables: List[Dict[str, str]], request: Request, mass_path_root: str,
        datestamp: str, new_status: str) -> List[Dict[str, str]]:
    """
    Construct the path where the data for each variable will be archived, and add the path to each of the
    variable dictionaries.

    :param mip_approved_variables: A list of dictionaries, each dictionary containing all the information
        specific to one |MIP output variable| required to archive the relevant |output netCDF files|.
    :type mip_approved_variables: List[Dict[str, str]]
    :param request: The information about the request being processed by this package.
    :type request: Request
    :param mass_path_root: The path to the root mass location for archiving data.
    :type mass_path_root: str
    :param datestamp: The datestamp to use as the data version for archiving. Format: vYYYYMMDD e.g. v20190526
    :type datestamp: str
    :param new_status: The status in the archive of the data after archiving. Taken from the list
        DATA_PUBLICATION_STATUS_DICT in constants.py.
    :type new_status: str
    :return: A list of dictionaries representing the variables to be processed, with the path in the archive for
        the data for this variable.
    :rtype: List[Dict[str, str]]
    """

    var_list = []
    for var_dict in mip_approved_variables:
        mass_path = get_archive_path(mass_path_root, request)
        status_suffix = os.path.join(new_status, datestamp)
        var_dict.update({'new_datestamp': datestamp,
                         'mass_path': mass_path,
                         'mass_status_suffix': status_suffix})

        var_list += [var_dict]
    return var_list


def x_construct_mass_paths__mutmut_8(
        mip_approved_variables: List[Dict[str, str]], request: Request, mass_path_root: str,
        datestamp: str, new_status: str) -> List[Dict[str, str]]:
    """
    Construct the path where the data for each variable will be archived, and add the path to each of the
    variable dictionaries.

    :param mip_approved_variables: A list of dictionaries, each dictionary containing all the information
        specific to one |MIP output variable| required to archive the relevant |output netCDF files|.
    :type mip_approved_variables: List[Dict[str, str]]
    :param request: The information about the request being processed by this package.
    :type request: Request
    :param mass_path_root: The path to the root mass location for archiving data.
    :type mass_path_root: str
    :param datestamp: The datestamp to use as the data version for archiving. Format: vYYYYMMDD e.g. v20190526
    :type datestamp: str
    :param new_status: The status in the archive of the data after archiving. Taken from the list
        DATA_PUBLICATION_STATUS_DICT in constants.py.
    :type new_status: str
    :return: A list of dictionaries representing the variables to be processed, with the path in the archive for
        the data for this variable.
    :rtype: List[Dict[str, str]]
    """

    var_list = []
    for var_dict in mip_approved_variables:
        mass_path = get_archive_path(mass_path_root, var_dict, )
        status_suffix = os.path.join(new_status, datestamp)
        var_dict.update({'new_datestamp': datestamp,
                         'mass_path': mass_path,
                         'mass_status_suffix': status_suffix})

        var_list += [var_dict]
    return var_list


def x_construct_mass_paths__mutmut_9(
        mip_approved_variables: List[Dict[str, str]], request: Request, mass_path_root: str,
        datestamp: str, new_status: str) -> List[Dict[str, str]]:
    """
    Construct the path where the data for each variable will be archived, and add the path to each of the
    variable dictionaries.

    :param mip_approved_variables: A list of dictionaries, each dictionary containing all the information
        specific to one |MIP output variable| required to archive the relevant |output netCDF files|.
    :type mip_approved_variables: List[Dict[str, str]]
    :param request: The information about the request being processed by this package.
    :type request: Request
    :param mass_path_root: The path to the root mass location for archiving data.
    :type mass_path_root: str
    :param datestamp: The datestamp to use as the data version for archiving. Format: vYYYYMMDD e.g. v20190526
    :type datestamp: str
    :param new_status: The status in the archive of the data after archiving. Taken from the list
        DATA_PUBLICATION_STATUS_DICT in constants.py.
    :type new_status: str
    :return: A list of dictionaries representing the variables to be processed, with the path in the archive for
        the data for this variable.
    :rtype: List[Dict[str, str]]
    """

    var_list = []
    for var_dict in mip_approved_variables:
        mass_path = get_archive_path(mass_path_root, var_dict, request)
        status_suffix = None
        var_dict.update({'new_datestamp': datestamp,
                         'mass_path': mass_path,
                         'mass_status_suffix': status_suffix})

        var_list += [var_dict]
    return var_list


def x_construct_mass_paths__mutmut_10(
        mip_approved_variables: List[Dict[str, str]], request: Request, mass_path_root: str,
        datestamp: str, new_status: str) -> List[Dict[str, str]]:
    """
    Construct the path where the data for each variable will be archived, and add the path to each of the
    variable dictionaries.

    :param mip_approved_variables: A list of dictionaries, each dictionary containing all the information
        specific to one |MIP output variable| required to archive the relevant |output netCDF files|.
    :type mip_approved_variables: List[Dict[str, str]]
    :param request: The information about the request being processed by this package.
    :type request: Request
    :param mass_path_root: The path to the root mass location for archiving data.
    :type mass_path_root: str
    :param datestamp: The datestamp to use as the data version for archiving. Format: vYYYYMMDD e.g. v20190526
    :type datestamp: str
    :param new_status: The status in the archive of the data after archiving. Taken from the list
        DATA_PUBLICATION_STATUS_DICT in constants.py.
    :type new_status: str
    :return: A list of dictionaries representing the variables to be processed, with the path in the archive for
        the data for this variable.
    :rtype: List[Dict[str, str]]
    """

    var_list = []
    for var_dict in mip_approved_variables:
        mass_path = get_archive_path(mass_path_root, var_dict, request)
        status_suffix = os.path.join(None, datestamp)
        var_dict.update({'new_datestamp': datestamp,
                         'mass_path': mass_path,
                         'mass_status_suffix': status_suffix})

        var_list += [var_dict]
    return var_list


def x_construct_mass_paths__mutmut_11(
        mip_approved_variables: List[Dict[str, str]], request: Request, mass_path_root: str,
        datestamp: str, new_status: str) -> List[Dict[str, str]]:
    """
    Construct the path where the data for each variable will be archived, and add the path to each of the
    variable dictionaries.

    :param mip_approved_variables: A list of dictionaries, each dictionary containing all the information
        specific to one |MIP output variable| required to archive the relevant |output netCDF files|.
    :type mip_approved_variables: List[Dict[str, str]]
    :param request: The information about the request being processed by this package.
    :type request: Request
    :param mass_path_root: The path to the root mass location for archiving data.
    :type mass_path_root: str
    :param datestamp: The datestamp to use as the data version for archiving. Format: vYYYYMMDD e.g. v20190526
    :type datestamp: str
    :param new_status: The status in the archive of the data after archiving. Taken from the list
        DATA_PUBLICATION_STATUS_DICT in constants.py.
    :type new_status: str
    :return: A list of dictionaries representing the variables to be processed, with the path in the archive for
        the data for this variable.
    :rtype: List[Dict[str, str]]
    """

    var_list = []
    for var_dict in mip_approved_variables:
        mass_path = get_archive_path(mass_path_root, var_dict, request)
        status_suffix = os.path.join(new_status, None)
        var_dict.update({'new_datestamp': datestamp,
                         'mass_path': mass_path,
                         'mass_status_suffix': status_suffix})

        var_list += [var_dict]
    return var_list


def x_construct_mass_paths__mutmut_12(
        mip_approved_variables: List[Dict[str, str]], request: Request, mass_path_root: str,
        datestamp: str, new_status: str) -> List[Dict[str, str]]:
    """
    Construct the path where the data for each variable will be archived, and add the path to each of the
    variable dictionaries.

    :param mip_approved_variables: A list of dictionaries, each dictionary containing all the information
        specific to one |MIP output variable| required to archive the relevant |output netCDF files|.
    :type mip_approved_variables: List[Dict[str, str]]
    :param request: The information about the request being processed by this package.
    :type request: Request
    :param mass_path_root: The path to the root mass location for archiving data.
    :type mass_path_root: str
    :param datestamp: The datestamp to use as the data version for archiving. Format: vYYYYMMDD e.g. v20190526
    :type datestamp: str
    :param new_status: The status in the archive of the data after archiving. Taken from the list
        DATA_PUBLICATION_STATUS_DICT in constants.py.
    :type new_status: str
    :return: A list of dictionaries representing the variables to be processed, with the path in the archive for
        the data for this variable.
    :rtype: List[Dict[str, str]]
    """

    var_list = []
    for var_dict in mip_approved_variables:
        mass_path = get_archive_path(mass_path_root, var_dict, request)
        status_suffix = os.path.join(datestamp)
        var_dict.update({'new_datestamp': datestamp,
                         'mass_path': mass_path,
                         'mass_status_suffix': status_suffix})

        var_list += [var_dict]
    return var_list


def x_construct_mass_paths__mutmut_13(
        mip_approved_variables: List[Dict[str, str]], request: Request, mass_path_root: str,
        datestamp: str, new_status: str) -> List[Dict[str, str]]:
    """
    Construct the path where the data for each variable will be archived, and add the path to each of the
    variable dictionaries.

    :param mip_approved_variables: A list of dictionaries, each dictionary containing all the information
        specific to one |MIP output variable| required to archive the relevant |output netCDF files|.
    :type mip_approved_variables: List[Dict[str, str]]
    :param request: The information about the request being processed by this package.
    :type request: Request
    :param mass_path_root: The path to the root mass location for archiving data.
    :type mass_path_root: str
    :param datestamp: The datestamp to use as the data version for archiving. Format: vYYYYMMDD e.g. v20190526
    :type datestamp: str
    :param new_status: The status in the archive of the data after archiving. Taken from the list
        DATA_PUBLICATION_STATUS_DICT in constants.py.
    :type new_status: str
    :return: A list of dictionaries representing the variables to be processed, with the path in the archive for
        the data for this variable.
    :rtype: List[Dict[str, str]]
    """

    var_list = []
    for var_dict in mip_approved_variables:
        mass_path = get_archive_path(mass_path_root, var_dict, request)
        status_suffix = os.path.join(new_status, )
        var_dict.update({'new_datestamp': datestamp,
                         'mass_path': mass_path,
                         'mass_status_suffix': status_suffix})

        var_list += [var_dict]
    return var_list


def x_construct_mass_paths__mutmut_14(
        mip_approved_variables: List[Dict[str, str]], request: Request, mass_path_root: str,
        datestamp: str, new_status: str) -> List[Dict[str, str]]:
    """
    Construct the path where the data for each variable will be archived, and add the path to each of the
    variable dictionaries.

    :param mip_approved_variables: A list of dictionaries, each dictionary containing all the information
        specific to one |MIP output variable| required to archive the relevant |output netCDF files|.
    :type mip_approved_variables: List[Dict[str, str]]
    :param request: The information about the request being processed by this package.
    :type request: Request
    :param mass_path_root: The path to the root mass location for archiving data.
    :type mass_path_root: str
    :param datestamp: The datestamp to use as the data version for archiving. Format: vYYYYMMDD e.g. v20190526
    :type datestamp: str
    :param new_status: The status in the archive of the data after archiving. Taken from the list
        DATA_PUBLICATION_STATUS_DICT in constants.py.
    :type new_status: str
    :return: A list of dictionaries representing the variables to be processed, with the path in the archive for
        the data for this variable.
    :rtype: List[Dict[str, str]]
    """

    var_list = []
    for var_dict in mip_approved_variables:
        mass_path = get_archive_path(mass_path_root, var_dict, request)
        status_suffix = os.path.join(new_status, datestamp)
        var_dict.update(None)

        var_list += [var_dict]
    return var_list


def x_construct_mass_paths__mutmut_15(
        mip_approved_variables: List[Dict[str, str]], request: Request, mass_path_root: str,
        datestamp: str, new_status: str) -> List[Dict[str, str]]:
    """
    Construct the path where the data for each variable will be archived, and add the path to each of the
    variable dictionaries.

    :param mip_approved_variables: A list of dictionaries, each dictionary containing all the information
        specific to one |MIP output variable| required to archive the relevant |output netCDF files|.
    :type mip_approved_variables: List[Dict[str, str]]
    :param request: The information about the request being processed by this package.
    :type request: Request
    :param mass_path_root: The path to the root mass location for archiving data.
    :type mass_path_root: str
    :param datestamp: The datestamp to use as the data version for archiving. Format: vYYYYMMDD e.g. v20190526
    :type datestamp: str
    :param new_status: The status in the archive of the data after archiving. Taken from the list
        DATA_PUBLICATION_STATUS_DICT in constants.py.
    :type new_status: str
    :return: A list of dictionaries representing the variables to be processed, with the path in the archive for
        the data for this variable.
    :rtype: List[Dict[str, str]]
    """

    var_list = []
    for var_dict in mip_approved_variables:
        mass_path = get_archive_path(mass_path_root, var_dict, request)
        status_suffix = os.path.join(new_status, datestamp)
        var_dict.update({'XXnew_datestampXX': datestamp,
                         'mass_path': mass_path,
                         'mass_status_suffix': status_suffix})

        var_list += [var_dict]
    return var_list


def x_construct_mass_paths__mutmut_16(
        mip_approved_variables: List[Dict[str, str]], request: Request, mass_path_root: str,
        datestamp: str, new_status: str) -> List[Dict[str, str]]:
    """
    Construct the path where the data for each variable will be archived, and add the path to each of the
    variable dictionaries.

    :param mip_approved_variables: A list of dictionaries, each dictionary containing all the information
        specific to one |MIP output variable| required to archive the relevant |output netCDF files|.
    :type mip_approved_variables: List[Dict[str, str]]
    :param request: The information about the request being processed by this package.
    :type request: Request
    :param mass_path_root: The path to the root mass location for archiving data.
    :type mass_path_root: str
    :param datestamp: The datestamp to use as the data version for archiving. Format: vYYYYMMDD e.g. v20190526
    :type datestamp: str
    :param new_status: The status in the archive of the data after archiving. Taken from the list
        DATA_PUBLICATION_STATUS_DICT in constants.py.
    :type new_status: str
    :return: A list of dictionaries representing the variables to be processed, with the path in the archive for
        the data for this variable.
    :rtype: List[Dict[str, str]]
    """

    var_list = []
    for var_dict in mip_approved_variables:
        mass_path = get_archive_path(mass_path_root, var_dict, request)
        status_suffix = os.path.join(new_status, datestamp)
        var_dict.update({'NEW_DATESTAMP': datestamp,
                         'mass_path': mass_path,
                         'mass_status_suffix': status_suffix})

        var_list += [var_dict]
    return var_list


def x_construct_mass_paths__mutmut_17(
        mip_approved_variables: List[Dict[str, str]], request: Request, mass_path_root: str,
        datestamp: str, new_status: str) -> List[Dict[str, str]]:
    """
    Construct the path where the data for each variable will be archived, and add the path to each of the
    variable dictionaries.

    :param mip_approved_variables: A list of dictionaries, each dictionary containing all the information
        specific to one |MIP output variable| required to archive the relevant |output netCDF files|.
    :type mip_approved_variables: List[Dict[str, str]]
    :param request: The information about the request being processed by this package.
    :type request: Request
    :param mass_path_root: The path to the root mass location for archiving data.
    :type mass_path_root: str
    :param datestamp: The datestamp to use as the data version for archiving. Format: vYYYYMMDD e.g. v20190526
    :type datestamp: str
    :param new_status: The status in the archive of the data after archiving. Taken from the list
        DATA_PUBLICATION_STATUS_DICT in constants.py.
    :type new_status: str
    :return: A list of dictionaries representing the variables to be processed, with the path in the archive for
        the data for this variable.
    :rtype: List[Dict[str, str]]
    """

    var_list = []
    for var_dict in mip_approved_variables:
        mass_path = get_archive_path(mass_path_root, var_dict, request)
        status_suffix = os.path.join(new_status, datestamp)
        var_dict.update({'new_datestamp': datestamp,
                         'XXmass_pathXX': mass_path,
                         'mass_status_suffix': status_suffix})

        var_list += [var_dict]
    return var_list


def x_construct_mass_paths__mutmut_18(
        mip_approved_variables: List[Dict[str, str]], request: Request, mass_path_root: str,
        datestamp: str, new_status: str) -> List[Dict[str, str]]:
    """
    Construct the path where the data for each variable will be archived, and add the path to each of the
    variable dictionaries.

    :param mip_approved_variables: A list of dictionaries, each dictionary containing all the information
        specific to one |MIP output variable| required to archive the relevant |output netCDF files|.
    :type mip_approved_variables: List[Dict[str, str]]
    :param request: The information about the request being processed by this package.
    :type request: Request
    :param mass_path_root: The path to the root mass location for archiving data.
    :type mass_path_root: str
    :param datestamp: The datestamp to use as the data version for archiving. Format: vYYYYMMDD e.g. v20190526
    :type datestamp: str
    :param new_status: The status in the archive of the data after archiving. Taken from the list
        DATA_PUBLICATION_STATUS_DICT in constants.py.
    :type new_status: str
    :return: A list of dictionaries representing the variables to be processed, with the path in the archive for
        the data for this variable.
    :rtype: List[Dict[str, str]]
    """

    var_list = []
    for var_dict in mip_approved_variables:
        mass_path = get_archive_path(mass_path_root, var_dict, request)
        status_suffix = os.path.join(new_status, datestamp)
        var_dict.update({'new_datestamp': datestamp,
                         'MASS_PATH': mass_path,
                         'mass_status_suffix': status_suffix})

        var_list += [var_dict]
    return var_list


def x_construct_mass_paths__mutmut_19(
        mip_approved_variables: List[Dict[str, str]], request: Request, mass_path_root: str,
        datestamp: str, new_status: str) -> List[Dict[str, str]]:
    """
    Construct the path where the data for each variable will be archived, and add the path to each of the
    variable dictionaries.

    :param mip_approved_variables: A list of dictionaries, each dictionary containing all the information
        specific to one |MIP output variable| required to archive the relevant |output netCDF files|.
    :type mip_approved_variables: List[Dict[str, str]]
    :param request: The information about the request being processed by this package.
    :type request: Request
    :param mass_path_root: The path to the root mass location for archiving data.
    :type mass_path_root: str
    :param datestamp: The datestamp to use as the data version for archiving. Format: vYYYYMMDD e.g. v20190526
    :type datestamp: str
    :param new_status: The status in the archive of the data after archiving. Taken from the list
        DATA_PUBLICATION_STATUS_DICT in constants.py.
    :type new_status: str
    :return: A list of dictionaries representing the variables to be processed, with the path in the archive for
        the data for this variable.
    :rtype: List[Dict[str, str]]
    """

    var_list = []
    for var_dict in mip_approved_variables:
        mass_path = get_archive_path(mass_path_root, var_dict, request)
        status_suffix = os.path.join(new_status, datestamp)
        var_dict.update({'new_datestamp': datestamp,
                         'mass_path': mass_path,
                         'XXmass_status_suffixXX': status_suffix})

        var_list += [var_dict]
    return var_list


def x_construct_mass_paths__mutmut_20(
        mip_approved_variables: List[Dict[str, str]], request: Request, mass_path_root: str,
        datestamp: str, new_status: str) -> List[Dict[str, str]]:
    """
    Construct the path where the data for each variable will be archived, and add the path to each of the
    variable dictionaries.

    :param mip_approved_variables: A list of dictionaries, each dictionary containing all the information
        specific to one |MIP output variable| required to archive the relevant |output netCDF files|.
    :type mip_approved_variables: List[Dict[str, str]]
    :param request: The information about the request being processed by this package.
    :type request: Request
    :param mass_path_root: The path to the root mass location for archiving data.
    :type mass_path_root: str
    :param datestamp: The datestamp to use as the data version for archiving. Format: vYYYYMMDD e.g. v20190526
    :type datestamp: str
    :param new_status: The status in the archive of the data after archiving. Taken from the list
        DATA_PUBLICATION_STATUS_DICT in constants.py.
    :type new_status: str
    :return: A list of dictionaries representing the variables to be processed, with the path in the archive for
        the data for this variable.
    :rtype: List[Dict[str, str]]
    """

    var_list = []
    for var_dict in mip_approved_variables:
        mass_path = get_archive_path(mass_path_root, var_dict, request)
        status_suffix = os.path.join(new_status, datestamp)
        var_dict.update({'new_datestamp': datestamp,
                         'mass_path': mass_path,
                         'MASS_STATUS_SUFFIX': status_suffix})

        var_list += [var_dict]
    return var_list


def x_construct_mass_paths__mutmut_21(
        mip_approved_variables: List[Dict[str, str]], request: Request, mass_path_root: str,
        datestamp: str, new_status: str) -> List[Dict[str, str]]:
    """
    Construct the path where the data for each variable will be archived, and add the path to each of the
    variable dictionaries.

    :param mip_approved_variables: A list of dictionaries, each dictionary containing all the information
        specific to one |MIP output variable| required to archive the relevant |output netCDF files|.
    :type mip_approved_variables: List[Dict[str, str]]
    :param request: The information about the request being processed by this package.
    :type request: Request
    :param mass_path_root: The path to the root mass location for archiving data.
    :type mass_path_root: str
    :param datestamp: The datestamp to use as the data version for archiving. Format: vYYYYMMDD e.g. v20190526
    :type datestamp: str
    :param new_status: The status in the archive of the data after archiving. Taken from the list
        DATA_PUBLICATION_STATUS_DICT in constants.py.
    :type new_status: str
    :return: A list of dictionaries representing the variables to be processed, with the path in the archive for
        the data for this variable.
    :rtype: List[Dict[str, str]]
    """

    var_list = []
    for var_dict in mip_approved_variables:
        mass_path = get_archive_path(mass_path_root, var_dict, request)
        status_suffix = os.path.join(new_status, datestamp)
        var_dict.update({'new_datestamp': datestamp,
                         'mass_path': mass_path,
                         'mass_status_suffix': status_suffix})

        var_list = [var_dict]
    return var_list


def x_construct_mass_paths__mutmut_22(
        mip_approved_variables: List[Dict[str, str]], request: Request, mass_path_root: str,
        datestamp: str, new_status: str) -> List[Dict[str, str]]:
    """
    Construct the path where the data for each variable will be archived, and add the path to each of the
    variable dictionaries.

    :param mip_approved_variables: A list of dictionaries, each dictionary containing all the information
        specific to one |MIP output variable| required to archive the relevant |output netCDF files|.
    :type mip_approved_variables: List[Dict[str, str]]
    :param request: The information about the request being processed by this package.
    :type request: Request
    :param mass_path_root: The path to the root mass location for archiving data.
    :type mass_path_root: str
    :param datestamp: The datestamp to use as the data version for archiving. Format: vYYYYMMDD e.g. v20190526
    :type datestamp: str
    :param new_status: The status in the archive of the data after archiving. Taken from the list
        DATA_PUBLICATION_STATUS_DICT in constants.py.
    :type new_status: str
    :return: A list of dictionaries representing the variables to be processed, with the path in the archive for
        the data for this variable.
    :rtype: List[Dict[str, str]]
    """

    var_list = []
    for var_dict in mip_approved_variables:
        mass_path = get_archive_path(mass_path_root, var_dict, request)
        status_suffix = os.path.join(new_status, datestamp)
        var_dict.update({'new_datestamp': datestamp,
                         'mass_path': mass_path,
                         'mass_status_suffix': status_suffix})

        var_list -= [var_dict]
    return var_list

x_construct_mass_paths__mutmut_mutants : ClassVar[MutantDict] = {
'x_construct_mass_paths__mutmut_1': x_construct_mass_paths__mutmut_1, 
    'x_construct_mass_paths__mutmut_2': x_construct_mass_paths__mutmut_2, 
    'x_construct_mass_paths__mutmut_3': x_construct_mass_paths__mutmut_3, 
    'x_construct_mass_paths__mutmut_4': x_construct_mass_paths__mutmut_4, 
    'x_construct_mass_paths__mutmut_5': x_construct_mass_paths__mutmut_5, 
    'x_construct_mass_paths__mutmut_6': x_construct_mass_paths__mutmut_6, 
    'x_construct_mass_paths__mutmut_7': x_construct_mass_paths__mutmut_7, 
    'x_construct_mass_paths__mutmut_8': x_construct_mass_paths__mutmut_8, 
    'x_construct_mass_paths__mutmut_9': x_construct_mass_paths__mutmut_9, 
    'x_construct_mass_paths__mutmut_10': x_construct_mass_paths__mutmut_10, 
    'x_construct_mass_paths__mutmut_11': x_construct_mass_paths__mutmut_11, 
    'x_construct_mass_paths__mutmut_12': x_construct_mass_paths__mutmut_12, 
    'x_construct_mass_paths__mutmut_13': x_construct_mass_paths__mutmut_13, 
    'x_construct_mass_paths__mutmut_14': x_construct_mass_paths__mutmut_14, 
    'x_construct_mass_paths__mutmut_15': x_construct_mass_paths__mutmut_15, 
    'x_construct_mass_paths__mutmut_16': x_construct_mass_paths__mutmut_16, 
    'x_construct_mass_paths__mutmut_17': x_construct_mass_paths__mutmut_17, 
    'x_construct_mass_paths__mutmut_18': x_construct_mass_paths__mutmut_18, 
    'x_construct_mass_paths__mutmut_19': x_construct_mass_paths__mutmut_19, 
    'x_construct_mass_paths__mutmut_20': x_construct_mass_paths__mutmut_20, 
    'x_construct_mass_paths__mutmut_21': x_construct_mass_paths__mutmut_21, 
    'x_construct_mass_paths__mutmut_22': x_construct_mass_paths__mutmut_22
}

def construct_mass_paths(*args, **kwargs):
    result = _mutmut_trampoline(x_construct_mass_paths__mutmut_orig, x_construct_mass_paths__mutmut_mutants, args, kwargs)
    return result 

construct_mass_paths.__signature__ = _mutmut_signature(x_construct_mass_paths__mutmut_orig)
x_construct_mass_paths__mutmut_orig.__name__ = 'x_construct_mass_paths'


def x_construct_archive_dir_mass_path__mutmut_orig(mass_path_root: str, request: Request) -> str:
    """
    Construct the path where the data of the simulation will be archived.

    :param mass_path_root: The path to the root mass location for archiving data.
    :type mass_path_root: str
    :param request: The information about the request of the simulation being processed by this package.
    :type request: Request
    :return: The path to the archive directory in MASS for the data of the simulation.
    :rtype: str
    """
    update_memberid_if_needed(request)

    model_file_info = PluginStore.instance().get_plugin().model_file_info()
    mass_path_suffix = model_file_info.mass_root_location_suffix(request)
    return os.path.join(mass_path_root, mass_path_suffix)


def x_construct_archive_dir_mass_path__mutmut_1(mass_path_root: str, request: Request) -> str:
    """
    Construct the path where the data of the simulation will be archived.

    :param mass_path_root: The path to the root mass location for archiving data.
    :type mass_path_root: str
    :param request: The information about the request of the simulation being processed by this package.
    :type request: Request
    :return: The path to the archive directory in MASS for the data of the simulation.
    :rtype: str
    """
    update_memberid_if_needed(None)

    model_file_info = PluginStore.instance().get_plugin().model_file_info()
    mass_path_suffix = model_file_info.mass_root_location_suffix(request)
    return os.path.join(mass_path_root, mass_path_suffix)


def x_construct_archive_dir_mass_path__mutmut_2(mass_path_root: str, request: Request) -> str:
    """
    Construct the path where the data of the simulation will be archived.

    :param mass_path_root: The path to the root mass location for archiving data.
    :type mass_path_root: str
    :param request: The information about the request of the simulation being processed by this package.
    :type request: Request
    :return: The path to the archive directory in MASS for the data of the simulation.
    :rtype: str
    """
    update_memberid_if_needed(request)

    model_file_info = None
    mass_path_suffix = model_file_info.mass_root_location_suffix(request)
    return os.path.join(mass_path_root, mass_path_suffix)


def x_construct_archive_dir_mass_path__mutmut_3(mass_path_root: str, request: Request) -> str:
    """
    Construct the path where the data of the simulation will be archived.

    :param mass_path_root: The path to the root mass location for archiving data.
    :type mass_path_root: str
    :param request: The information about the request of the simulation being processed by this package.
    :type request: Request
    :return: The path to the archive directory in MASS for the data of the simulation.
    :rtype: str
    """
    update_memberid_if_needed(request)

    model_file_info = PluginStore.instance().get_plugin().model_file_info()
    mass_path_suffix = None
    return os.path.join(mass_path_root, mass_path_suffix)


def x_construct_archive_dir_mass_path__mutmut_4(mass_path_root: str, request: Request) -> str:
    """
    Construct the path where the data of the simulation will be archived.

    :param mass_path_root: The path to the root mass location for archiving data.
    :type mass_path_root: str
    :param request: The information about the request of the simulation being processed by this package.
    :type request: Request
    :return: The path to the archive directory in MASS for the data of the simulation.
    :rtype: str
    """
    update_memberid_if_needed(request)

    model_file_info = PluginStore.instance().get_plugin().model_file_info()
    mass_path_suffix = model_file_info.mass_root_location_suffix(None)
    return os.path.join(mass_path_root, mass_path_suffix)


def x_construct_archive_dir_mass_path__mutmut_5(mass_path_root: str, request: Request) -> str:
    """
    Construct the path where the data of the simulation will be archived.

    :param mass_path_root: The path to the root mass location for archiving data.
    :type mass_path_root: str
    :param request: The information about the request of the simulation being processed by this package.
    :type request: Request
    :return: The path to the archive directory in MASS for the data of the simulation.
    :rtype: str
    """
    update_memberid_if_needed(request)

    model_file_info = PluginStore.instance().get_plugin().model_file_info()
    mass_path_suffix = model_file_info.mass_root_location_suffix(request)
    return os.path.join(None, mass_path_suffix)


def x_construct_archive_dir_mass_path__mutmut_6(mass_path_root: str, request: Request) -> str:
    """
    Construct the path where the data of the simulation will be archived.

    :param mass_path_root: The path to the root mass location for archiving data.
    :type mass_path_root: str
    :param request: The information about the request of the simulation being processed by this package.
    :type request: Request
    :return: The path to the archive directory in MASS for the data of the simulation.
    :rtype: str
    """
    update_memberid_if_needed(request)

    model_file_info = PluginStore.instance().get_plugin().model_file_info()
    mass_path_suffix = model_file_info.mass_root_location_suffix(request)
    return os.path.join(mass_path_root, None)


def x_construct_archive_dir_mass_path__mutmut_7(mass_path_root: str, request: Request) -> str:
    """
    Construct the path where the data of the simulation will be archived.

    :param mass_path_root: The path to the root mass location for archiving data.
    :type mass_path_root: str
    :param request: The information about the request of the simulation being processed by this package.
    :type request: Request
    :return: The path to the archive directory in MASS for the data of the simulation.
    :rtype: str
    """
    update_memberid_if_needed(request)

    model_file_info = PluginStore.instance().get_plugin().model_file_info()
    mass_path_suffix = model_file_info.mass_root_location_suffix(request)
    return os.path.join(mass_path_suffix)


def x_construct_archive_dir_mass_path__mutmut_8(mass_path_root: str, request: Request) -> str:
    """
    Construct the path where the data of the simulation will be archived.

    :param mass_path_root: The path to the root mass location for archiving data.
    :type mass_path_root: str
    :param request: The information about the request of the simulation being processed by this package.
    :type request: Request
    :return: The path to the archive directory in MASS for the data of the simulation.
    :rtype: str
    """
    update_memberid_if_needed(request)

    model_file_info = PluginStore.instance().get_plugin().model_file_info()
    mass_path_suffix = model_file_info.mass_root_location_suffix(request)
    return os.path.join(mass_path_root, )

x_construct_archive_dir_mass_path__mutmut_mutants : ClassVar[MutantDict] = {
'x_construct_archive_dir_mass_path__mutmut_1': x_construct_archive_dir_mass_path__mutmut_1, 
    'x_construct_archive_dir_mass_path__mutmut_2': x_construct_archive_dir_mass_path__mutmut_2, 
    'x_construct_archive_dir_mass_path__mutmut_3': x_construct_archive_dir_mass_path__mutmut_3, 
    'x_construct_archive_dir_mass_path__mutmut_4': x_construct_archive_dir_mass_path__mutmut_4, 
    'x_construct_archive_dir_mass_path__mutmut_5': x_construct_archive_dir_mass_path__mutmut_5, 
    'x_construct_archive_dir_mass_path__mutmut_6': x_construct_archive_dir_mass_path__mutmut_6, 
    'x_construct_archive_dir_mass_path__mutmut_7': x_construct_archive_dir_mass_path__mutmut_7, 
    'x_construct_archive_dir_mass_path__mutmut_8': x_construct_archive_dir_mass_path__mutmut_8
}

def construct_archive_dir_mass_path(*args, **kwargs):
    result = _mutmut_trampoline(x_construct_archive_dir_mass_path__mutmut_orig, x_construct_archive_dir_mass_path__mutmut_mutants, args, kwargs)
    return result 

construct_archive_dir_mass_path.__signature__ = _mutmut_signature(x_construct_archive_dir_mass_path__mutmut_orig)
x_construct_archive_dir_mass_path__mutmut_orig.__name__ = 'x_construct_archive_dir_mass_path'


def x_update_memberid_if_needed__mutmut_orig(request: Request):
    """
    Update the facet dictionary with the correct "member id" if the
    sub experiment id is not none. The member id is the sub experiment id
    and variant label joined by "-".

    Parameters
    ----------
    request: str
        Request information containing sub experiment id and variant label
    """
    logger = logging.getLogger(__name__)
    sub_experiment_id = request.metadata.sub_experiment_id
    if sub_experiment_id != 'none' and sub_experiment_id not in request.metadata.variant_label:
        member_id = '{}-{}'.format(sub_experiment_id, request.metadata.variant_label)
        request.metadata.variant_label = member_id
        logger.debug('Updated variant_label to be complete member id "{}"'.format(member_id))


def x_update_memberid_if_needed__mutmut_1(request: Request):
    """
    Update the facet dictionary with the correct "member id" if the
    sub experiment id is not none. The member id is the sub experiment id
    and variant label joined by "-".

    Parameters
    ----------
    request: str
        Request information containing sub experiment id and variant label
    """
    logger = None
    sub_experiment_id = request.metadata.sub_experiment_id
    if sub_experiment_id != 'none' and sub_experiment_id not in request.metadata.variant_label:
        member_id = '{}-{}'.format(sub_experiment_id, request.metadata.variant_label)
        request.metadata.variant_label = member_id
        logger.debug('Updated variant_label to be complete member id "{}"'.format(member_id))


def x_update_memberid_if_needed__mutmut_2(request: Request):
    """
    Update the facet dictionary with the correct "member id" if the
    sub experiment id is not none. The member id is the sub experiment id
    and variant label joined by "-".

    Parameters
    ----------
    request: str
        Request information containing sub experiment id and variant label
    """
    logger = logging.getLogger(None)
    sub_experiment_id = request.metadata.sub_experiment_id
    if sub_experiment_id != 'none' and sub_experiment_id not in request.metadata.variant_label:
        member_id = '{}-{}'.format(sub_experiment_id, request.metadata.variant_label)
        request.metadata.variant_label = member_id
        logger.debug('Updated variant_label to be complete member id "{}"'.format(member_id))


def x_update_memberid_if_needed__mutmut_3(request: Request):
    """
    Update the facet dictionary with the correct "member id" if the
    sub experiment id is not none. The member id is the sub experiment id
    and variant label joined by "-".

    Parameters
    ----------
    request: str
        Request information containing sub experiment id and variant label
    """
    logger = logging.getLogger(__name__)
    sub_experiment_id = None
    if sub_experiment_id != 'none' and sub_experiment_id not in request.metadata.variant_label:
        member_id = '{}-{}'.format(sub_experiment_id, request.metadata.variant_label)
        request.metadata.variant_label = member_id
        logger.debug('Updated variant_label to be complete member id "{}"'.format(member_id))


def x_update_memberid_if_needed__mutmut_4(request: Request):
    """
    Update the facet dictionary with the correct "member id" if the
    sub experiment id is not none. The member id is the sub experiment id
    and variant label joined by "-".

    Parameters
    ----------
    request: str
        Request information containing sub experiment id and variant label
    """
    logger = logging.getLogger(__name__)
    sub_experiment_id = request.metadata.sub_experiment_id
    if sub_experiment_id != 'none' or sub_experiment_id not in request.metadata.variant_label:
        member_id = '{}-{}'.format(sub_experiment_id, request.metadata.variant_label)
        request.metadata.variant_label = member_id
        logger.debug('Updated variant_label to be complete member id "{}"'.format(member_id))


def x_update_memberid_if_needed__mutmut_5(request: Request):
    """
    Update the facet dictionary with the correct "member id" if the
    sub experiment id is not none. The member id is the sub experiment id
    and variant label joined by "-".

    Parameters
    ----------
    request: str
        Request information containing sub experiment id and variant label
    """
    logger = logging.getLogger(__name__)
    sub_experiment_id = request.metadata.sub_experiment_id
    if sub_experiment_id == 'none' and sub_experiment_id not in request.metadata.variant_label:
        member_id = '{}-{}'.format(sub_experiment_id, request.metadata.variant_label)
        request.metadata.variant_label = member_id
        logger.debug('Updated variant_label to be complete member id "{}"'.format(member_id))


def x_update_memberid_if_needed__mutmut_6(request: Request):
    """
    Update the facet dictionary with the correct "member id" if the
    sub experiment id is not none. The member id is the sub experiment id
    and variant label joined by "-".

    Parameters
    ----------
    request: str
        Request information containing sub experiment id and variant label
    """
    logger = logging.getLogger(__name__)
    sub_experiment_id = request.metadata.sub_experiment_id
    if sub_experiment_id != 'XXnoneXX' and sub_experiment_id not in request.metadata.variant_label:
        member_id = '{}-{}'.format(sub_experiment_id, request.metadata.variant_label)
        request.metadata.variant_label = member_id
        logger.debug('Updated variant_label to be complete member id "{}"'.format(member_id))


def x_update_memberid_if_needed__mutmut_7(request: Request):
    """
    Update the facet dictionary with the correct "member id" if the
    sub experiment id is not none. The member id is the sub experiment id
    and variant label joined by "-".

    Parameters
    ----------
    request: str
        Request information containing sub experiment id and variant label
    """
    logger = logging.getLogger(__name__)
    sub_experiment_id = request.metadata.sub_experiment_id
    if sub_experiment_id != 'NONE' and sub_experiment_id not in request.metadata.variant_label:
        member_id = '{}-{}'.format(sub_experiment_id, request.metadata.variant_label)
        request.metadata.variant_label = member_id
        logger.debug('Updated variant_label to be complete member id "{}"'.format(member_id))


def x_update_memberid_if_needed__mutmut_8(request: Request):
    """
    Update the facet dictionary with the correct "member id" if the
    sub experiment id is not none. The member id is the sub experiment id
    and variant label joined by "-".

    Parameters
    ----------
    request: str
        Request information containing sub experiment id and variant label
    """
    logger = logging.getLogger(__name__)
    sub_experiment_id = request.metadata.sub_experiment_id
    if sub_experiment_id != 'none' and sub_experiment_id in request.metadata.variant_label:
        member_id = '{}-{}'.format(sub_experiment_id, request.metadata.variant_label)
        request.metadata.variant_label = member_id
        logger.debug('Updated variant_label to be complete member id "{}"'.format(member_id))


def x_update_memberid_if_needed__mutmut_9(request: Request):
    """
    Update the facet dictionary with the correct "member id" if the
    sub experiment id is not none. The member id is the sub experiment id
    and variant label joined by "-".

    Parameters
    ----------
    request: str
        Request information containing sub experiment id and variant label
    """
    logger = logging.getLogger(__name__)
    sub_experiment_id = request.metadata.sub_experiment_id
    if sub_experiment_id != 'none' and sub_experiment_id not in request.metadata.variant_label:
        member_id = None
        request.metadata.variant_label = member_id
        logger.debug('Updated variant_label to be complete member id "{}"'.format(member_id))


def x_update_memberid_if_needed__mutmut_10(request: Request):
    """
    Update the facet dictionary with the correct "member id" if the
    sub experiment id is not none. The member id is the sub experiment id
    and variant label joined by "-".

    Parameters
    ----------
    request: str
        Request information containing sub experiment id and variant label
    """
    logger = logging.getLogger(__name__)
    sub_experiment_id = request.metadata.sub_experiment_id
    if sub_experiment_id != 'none' and sub_experiment_id not in request.metadata.variant_label:
        member_id = '{}-{}'.format(None, request.metadata.variant_label)
        request.metadata.variant_label = member_id
        logger.debug('Updated variant_label to be complete member id "{}"'.format(member_id))


def x_update_memberid_if_needed__mutmut_11(request: Request):
    """
    Update the facet dictionary with the correct "member id" if the
    sub experiment id is not none. The member id is the sub experiment id
    and variant label joined by "-".

    Parameters
    ----------
    request: str
        Request information containing sub experiment id and variant label
    """
    logger = logging.getLogger(__name__)
    sub_experiment_id = request.metadata.sub_experiment_id
    if sub_experiment_id != 'none' and sub_experiment_id not in request.metadata.variant_label:
        member_id = '{}-{}'.format(sub_experiment_id, None)
        request.metadata.variant_label = member_id
        logger.debug('Updated variant_label to be complete member id "{}"'.format(member_id))


def x_update_memberid_if_needed__mutmut_12(request: Request):
    """
    Update the facet dictionary with the correct "member id" if the
    sub experiment id is not none. The member id is the sub experiment id
    and variant label joined by "-".

    Parameters
    ----------
    request: str
        Request information containing sub experiment id and variant label
    """
    logger = logging.getLogger(__name__)
    sub_experiment_id = request.metadata.sub_experiment_id
    if sub_experiment_id != 'none' and sub_experiment_id not in request.metadata.variant_label:
        member_id = '{}-{}'.format(request.metadata.variant_label)
        request.metadata.variant_label = member_id
        logger.debug('Updated variant_label to be complete member id "{}"'.format(member_id))


def x_update_memberid_if_needed__mutmut_13(request: Request):
    """
    Update the facet dictionary with the correct "member id" if the
    sub experiment id is not none. The member id is the sub experiment id
    and variant label joined by "-".

    Parameters
    ----------
    request: str
        Request information containing sub experiment id and variant label
    """
    logger = logging.getLogger(__name__)
    sub_experiment_id = request.metadata.sub_experiment_id
    if sub_experiment_id != 'none' and sub_experiment_id not in request.metadata.variant_label:
        member_id = '{}-{}'.format(sub_experiment_id, )
        request.metadata.variant_label = member_id
        logger.debug('Updated variant_label to be complete member id "{}"'.format(member_id))


def x_update_memberid_if_needed__mutmut_14(request: Request):
    """
    Update the facet dictionary with the correct "member id" if the
    sub experiment id is not none. The member id is the sub experiment id
    and variant label joined by "-".

    Parameters
    ----------
    request: str
        Request information containing sub experiment id and variant label
    """
    logger = logging.getLogger(__name__)
    sub_experiment_id = request.metadata.sub_experiment_id
    if sub_experiment_id != 'none' and sub_experiment_id not in request.metadata.variant_label:
        member_id = 'XX{}-{}XX'.format(sub_experiment_id, request.metadata.variant_label)
        request.metadata.variant_label = member_id
        logger.debug('Updated variant_label to be complete member id "{}"'.format(member_id))


def x_update_memberid_if_needed__mutmut_15(request: Request):
    """
    Update the facet dictionary with the correct "member id" if the
    sub experiment id is not none. The member id is the sub experiment id
    and variant label joined by "-".

    Parameters
    ----------
    request: str
        Request information containing sub experiment id and variant label
    """
    logger = logging.getLogger(__name__)
    sub_experiment_id = request.metadata.sub_experiment_id
    if sub_experiment_id != 'none' and sub_experiment_id not in request.metadata.variant_label:
        member_id = '{}-{}'.format(sub_experiment_id, request.metadata.variant_label)
        request.metadata.variant_label = None
        logger.debug('Updated variant_label to be complete member id "{}"'.format(member_id))


def x_update_memberid_if_needed__mutmut_16(request: Request):
    """
    Update the facet dictionary with the correct "member id" if the
    sub experiment id is not none. The member id is the sub experiment id
    and variant label joined by "-".

    Parameters
    ----------
    request: str
        Request information containing sub experiment id and variant label
    """
    logger = logging.getLogger(__name__)
    sub_experiment_id = request.metadata.sub_experiment_id
    if sub_experiment_id != 'none' and sub_experiment_id not in request.metadata.variant_label:
        member_id = '{}-{}'.format(sub_experiment_id, request.metadata.variant_label)
        request.metadata.variant_label = member_id
        logger.debug(None)


def x_update_memberid_if_needed__mutmut_17(request: Request):
    """
    Update the facet dictionary with the correct "member id" if the
    sub experiment id is not none. The member id is the sub experiment id
    and variant label joined by "-".

    Parameters
    ----------
    request: str
        Request information containing sub experiment id and variant label
    """
    logger = logging.getLogger(__name__)
    sub_experiment_id = request.metadata.sub_experiment_id
    if sub_experiment_id != 'none' and sub_experiment_id not in request.metadata.variant_label:
        member_id = '{}-{}'.format(sub_experiment_id, request.metadata.variant_label)
        request.metadata.variant_label = member_id
        logger.debug('Updated variant_label to be complete member id "{}"'.format(None))


def x_update_memberid_if_needed__mutmut_18(request: Request):
    """
    Update the facet dictionary with the correct "member id" if the
    sub experiment id is not none. The member id is the sub experiment id
    and variant label joined by "-".

    Parameters
    ----------
    request: str
        Request information containing sub experiment id and variant label
    """
    logger = logging.getLogger(__name__)
    sub_experiment_id = request.metadata.sub_experiment_id
    if sub_experiment_id != 'none' and sub_experiment_id not in request.metadata.variant_label:
        member_id = '{}-{}'.format(sub_experiment_id, request.metadata.variant_label)
        request.metadata.variant_label = member_id
        logger.debug('XXUpdated variant_label to be complete member id "{}"XX'.format(member_id))


def x_update_memberid_if_needed__mutmut_19(request: Request):
    """
    Update the facet dictionary with the correct "member id" if the
    sub experiment id is not none. The member id is the sub experiment id
    and variant label joined by "-".

    Parameters
    ----------
    request: str
        Request information containing sub experiment id and variant label
    """
    logger = logging.getLogger(__name__)
    sub_experiment_id = request.metadata.sub_experiment_id
    if sub_experiment_id != 'none' and sub_experiment_id not in request.metadata.variant_label:
        member_id = '{}-{}'.format(sub_experiment_id, request.metadata.variant_label)
        request.metadata.variant_label = member_id
        logger.debug('updated variant_label to be complete member id "{}"'.format(member_id))


def x_update_memberid_if_needed__mutmut_20(request: Request):
    """
    Update the facet dictionary with the correct "member id" if the
    sub experiment id is not none. The member id is the sub experiment id
    and variant label joined by "-".

    Parameters
    ----------
    request: str
        Request information containing sub experiment id and variant label
    """
    logger = logging.getLogger(__name__)
    sub_experiment_id = request.metadata.sub_experiment_id
    if sub_experiment_id != 'none' and sub_experiment_id not in request.metadata.variant_label:
        member_id = '{}-{}'.format(sub_experiment_id, request.metadata.variant_label)
        request.metadata.variant_label = member_id
        logger.debug('UPDATED VARIANT_LABEL TO BE COMPLETE MEMBER ID "{}"'.format(member_id))

x_update_memberid_if_needed__mutmut_mutants : ClassVar[MutantDict] = {
'x_update_memberid_if_needed__mutmut_1': x_update_memberid_if_needed__mutmut_1, 
    'x_update_memberid_if_needed__mutmut_2': x_update_memberid_if_needed__mutmut_2, 
    'x_update_memberid_if_needed__mutmut_3': x_update_memberid_if_needed__mutmut_3, 
    'x_update_memberid_if_needed__mutmut_4': x_update_memberid_if_needed__mutmut_4, 
    'x_update_memberid_if_needed__mutmut_5': x_update_memberid_if_needed__mutmut_5, 
    'x_update_memberid_if_needed__mutmut_6': x_update_memberid_if_needed__mutmut_6, 
    'x_update_memberid_if_needed__mutmut_7': x_update_memberid_if_needed__mutmut_7, 
    'x_update_memberid_if_needed__mutmut_8': x_update_memberid_if_needed__mutmut_8, 
    'x_update_memberid_if_needed__mutmut_9': x_update_memberid_if_needed__mutmut_9, 
    'x_update_memberid_if_needed__mutmut_10': x_update_memberid_if_needed__mutmut_10, 
    'x_update_memberid_if_needed__mutmut_11': x_update_memberid_if_needed__mutmut_11, 
    'x_update_memberid_if_needed__mutmut_12': x_update_memberid_if_needed__mutmut_12, 
    'x_update_memberid_if_needed__mutmut_13': x_update_memberid_if_needed__mutmut_13, 
    'x_update_memberid_if_needed__mutmut_14': x_update_memberid_if_needed__mutmut_14, 
    'x_update_memberid_if_needed__mutmut_15': x_update_memberid_if_needed__mutmut_15, 
    'x_update_memberid_if_needed__mutmut_16': x_update_memberid_if_needed__mutmut_16, 
    'x_update_memberid_if_needed__mutmut_17': x_update_memberid_if_needed__mutmut_17, 
    'x_update_memberid_if_needed__mutmut_18': x_update_memberid_if_needed__mutmut_18, 
    'x_update_memberid_if_needed__mutmut_19': x_update_memberid_if_needed__mutmut_19, 
    'x_update_memberid_if_needed__mutmut_20': x_update_memberid_if_needed__mutmut_20
}

def update_memberid_if_needed(*args, **kwargs):
    result = _mutmut_trampoline(x_update_memberid_if_needed__mutmut_orig, x_update_memberid_if_needed__mutmut_mutants, args, kwargs)
    return result 

update_memberid_if_needed.__signature__ = _mutmut_signature(x_update_memberid_if_needed__mutmut_orig)
x_update_memberid_if_needed__mutmut_orig.__name__ = 'x_update_memberid_if_needed'


def x_get_archive_path__mutmut_orig(mass_path_root: str, var_dict: Dict[str, str], request: Request) -> str:
    """
    Get the path to where the |output netCDF files| will be stored in the archive before publication.

    :param mass_path_root: The root path in mass for storing output data.
    :type mass_path_root: str
    :param var_dict: A dictionary containing all the  information specific to this | MIP output variable| required to
        archive the relevant |output netCDF files|.
    :type var_dict: Dict[str, str]
    :param request: The information about the request being processed by this package.
    :type request: Request
    :return: The path in the archive where the |output netCDF files| will be stored for this variable.
    :rtype: str
    """
    mip_table = var_dict['mip_table_id']
    variable = var_dict['variable_id']
    frequency = var_dict['frequency']

    _, _, grid_label, _ = retrieve_grid_info(variable,
                                             mip_table,
                                             request.metadata.model_id
                                             )

    update_memberid_if_needed(request)
    model_file_info = PluginStore.instance().get_plugin().model_file_info()
    mass_path_var_core = model_file_info.mass_location_suffix(request, mip_table, variable, grid_label, frequency)
    mass_path_var = os.path.join(mass_path_root, mass_path_var_core)
    return mass_path_var


def x_get_archive_path__mutmut_1(mass_path_root: str, var_dict: Dict[str, str], request: Request) -> str:
    """
    Get the path to where the |output netCDF files| will be stored in the archive before publication.

    :param mass_path_root: The root path in mass for storing output data.
    :type mass_path_root: str
    :param var_dict: A dictionary containing all the  information specific to this | MIP output variable| required to
        archive the relevant |output netCDF files|.
    :type var_dict: Dict[str, str]
    :param request: The information about the request being processed by this package.
    :type request: Request
    :return: The path in the archive where the |output netCDF files| will be stored for this variable.
    :rtype: str
    """
    mip_table = None
    variable = var_dict['variable_id']
    frequency = var_dict['frequency']

    _, _, grid_label, _ = retrieve_grid_info(variable,
                                             mip_table,
                                             request.metadata.model_id
                                             )

    update_memberid_if_needed(request)
    model_file_info = PluginStore.instance().get_plugin().model_file_info()
    mass_path_var_core = model_file_info.mass_location_suffix(request, mip_table, variable, grid_label, frequency)
    mass_path_var = os.path.join(mass_path_root, mass_path_var_core)
    return mass_path_var


def x_get_archive_path__mutmut_2(mass_path_root: str, var_dict: Dict[str, str], request: Request) -> str:
    """
    Get the path to where the |output netCDF files| will be stored in the archive before publication.

    :param mass_path_root: The root path in mass for storing output data.
    :type mass_path_root: str
    :param var_dict: A dictionary containing all the  information specific to this | MIP output variable| required to
        archive the relevant |output netCDF files|.
    :type var_dict: Dict[str, str]
    :param request: The information about the request being processed by this package.
    :type request: Request
    :return: The path in the archive where the |output netCDF files| will be stored for this variable.
    :rtype: str
    """
    mip_table = var_dict['XXmip_table_idXX']
    variable = var_dict['variable_id']
    frequency = var_dict['frequency']

    _, _, grid_label, _ = retrieve_grid_info(variable,
                                             mip_table,
                                             request.metadata.model_id
                                             )

    update_memberid_if_needed(request)
    model_file_info = PluginStore.instance().get_plugin().model_file_info()
    mass_path_var_core = model_file_info.mass_location_suffix(request, mip_table, variable, grid_label, frequency)
    mass_path_var = os.path.join(mass_path_root, mass_path_var_core)
    return mass_path_var


def x_get_archive_path__mutmut_3(mass_path_root: str, var_dict: Dict[str, str], request: Request) -> str:
    """
    Get the path to where the |output netCDF files| will be stored in the archive before publication.

    :param mass_path_root: The root path in mass for storing output data.
    :type mass_path_root: str
    :param var_dict: A dictionary containing all the  information specific to this | MIP output variable| required to
        archive the relevant |output netCDF files|.
    :type var_dict: Dict[str, str]
    :param request: The information about the request being processed by this package.
    :type request: Request
    :return: The path in the archive where the |output netCDF files| will be stored for this variable.
    :rtype: str
    """
    mip_table = var_dict['MIP_TABLE_ID']
    variable = var_dict['variable_id']
    frequency = var_dict['frequency']

    _, _, grid_label, _ = retrieve_grid_info(variable,
                                             mip_table,
                                             request.metadata.model_id
                                             )

    update_memberid_if_needed(request)
    model_file_info = PluginStore.instance().get_plugin().model_file_info()
    mass_path_var_core = model_file_info.mass_location_suffix(request, mip_table, variable, grid_label, frequency)
    mass_path_var = os.path.join(mass_path_root, mass_path_var_core)
    return mass_path_var


def x_get_archive_path__mutmut_4(mass_path_root: str, var_dict: Dict[str, str], request: Request) -> str:
    """
    Get the path to where the |output netCDF files| will be stored in the archive before publication.

    :param mass_path_root: The root path in mass for storing output data.
    :type mass_path_root: str
    :param var_dict: A dictionary containing all the  information specific to this | MIP output variable| required to
        archive the relevant |output netCDF files|.
    :type var_dict: Dict[str, str]
    :param request: The information about the request being processed by this package.
    :type request: Request
    :return: The path in the archive where the |output netCDF files| will be stored for this variable.
    :rtype: str
    """
    mip_table = var_dict['mip_table_id']
    variable = None
    frequency = var_dict['frequency']

    _, _, grid_label, _ = retrieve_grid_info(variable,
                                             mip_table,
                                             request.metadata.model_id
                                             )

    update_memberid_if_needed(request)
    model_file_info = PluginStore.instance().get_plugin().model_file_info()
    mass_path_var_core = model_file_info.mass_location_suffix(request, mip_table, variable, grid_label, frequency)
    mass_path_var = os.path.join(mass_path_root, mass_path_var_core)
    return mass_path_var


def x_get_archive_path__mutmut_5(mass_path_root: str, var_dict: Dict[str, str], request: Request) -> str:
    """
    Get the path to where the |output netCDF files| will be stored in the archive before publication.

    :param mass_path_root: The root path in mass for storing output data.
    :type mass_path_root: str
    :param var_dict: A dictionary containing all the  information specific to this | MIP output variable| required to
        archive the relevant |output netCDF files|.
    :type var_dict: Dict[str, str]
    :param request: The information about the request being processed by this package.
    :type request: Request
    :return: The path in the archive where the |output netCDF files| will be stored for this variable.
    :rtype: str
    """
    mip_table = var_dict['mip_table_id']
    variable = var_dict['XXvariable_idXX']
    frequency = var_dict['frequency']

    _, _, grid_label, _ = retrieve_grid_info(variable,
                                             mip_table,
                                             request.metadata.model_id
                                             )

    update_memberid_if_needed(request)
    model_file_info = PluginStore.instance().get_plugin().model_file_info()
    mass_path_var_core = model_file_info.mass_location_suffix(request, mip_table, variable, grid_label, frequency)
    mass_path_var = os.path.join(mass_path_root, mass_path_var_core)
    return mass_path_var


def x_get_archive_path__mutmut_6(mass_path_root: str, var_dict: Dict[str, str], request: Request) -> str:
    """
    Get the path to where the |output netCDF files| will be stored in the archive before publication.

    :param mass_path_root: The root path in mass for storing output data.
    :type mass_path_root: str
    :param var_dict: A dictionary containing all the  information specific to this | MIP output variable| required to
        archive the relevant |output netCDF files|.
    :type var_dict: Dict[str, str]
    :param request: The information about the request being processed by this package.
    :type request: Request
    :return: The path in the archive where the |output netCDF files| will be stored for this variable.
    :rtype: str
    """
    mip_table = var_dict['mip_table_id']
    variable = var_dict['VARIABLE_ID']
    frequency = var_dict['frequency']

    _, _, grid_label, _ = retrieve_grid_info(variable,
                                             mip_table,
                                             request.metadata.model_id
                                             )

    update_memberid_if_needed(request)
    model_file_info = PluginStore.instance().get_plugin().model_file_info()
    mass_path_var_core = model_file_info.mass_location_suffix(request, mip_table, variable, grid_label, frequency)
    mass_path_var = os.path.join(mass_path_root, mass_path_var_core)
    return mass_path_var


def x_get_archive_path__mutmut_7(mass_path_root: str, var_dict: Dict[str, str], request: Request) -> str:
    """
    Get the path to where the |output netCDF files| will be stored in the archive before publication.

    :param mass_path_root: The root path in mass for storing output data.
    :type mass_path_root: str
    :param var_dict: A dictionary containing all the  information specific to this | MIP output variable| required to
        archive the relevant |output netCDF files|.
    :type var_dict: Dict[str, str]
    :param request: The information about the request being processed by this package.
    :type request: Request
    :return: The path in the archive where the |output netCDF files| will be stored for this variable.
    :rtype: str
    """
    mip_table = var_dict['mip_table_id']
    variable = var_dict['variable_id']
    frequency = None

    _, _, grid_label, _ = retrieve_grid_info(variable,
                                             mip_table,
                                             request.metadata.model_id
                                             )

    update_memberid_if_needed(request)
    model_file_info = PluginStore.instance().get_plugin().model_file_info()
    mass_path_var_core = model_file_info.mass_location_suffix(request, mip_table, variable, grid_label, frequency)
    mass_path_var = os.path.join(mass_path_root, mass_path_var_core)
    return mass_path_var


def x_get_archive_path__mutmut_8(mass_path_root: str, var_dict: Dict[str, str], request: Request) -> str:
    """
    Get the path to where the |output netCDF files| will be stored in the archive before publication.

    :param mass_path_root: The root path in mass for storing output data.
    :type mass_path_root: str
    :param var_dict: A dictionary containing all the  information specific to this | MIP output variable| required to
        archive the relevant |output netCDF files|.
    :type var_dict: Dict[str, str]
    :param request: The information about the request being processed by this package.
    :type request: Request
    :return: The path in the archive where the |output netCDF files| will be stored for this variable.
    :rtype: str
    """
    mip_table = var_dict['mip_table_id']
    variable = var_dict['variable_id']
    frequency = var_dict['XXfrequencyXX']

    _, _, grid_label, _ = retrieve_grid_info(variable,
                                             mip_table,
                                             request.metadata.model_id
                                             )

    update_memberid_if_needed(request)
    model_file_info = PluginStore.instance().get_plugin().model_file_info()
    mass_path_var_core = model_file_info.mass_location_suffix(request, mip_table, variable, grid_label, frequency)
    mass_path_var = os.path.join(mass_path_root, mass_path_var_core)
    return mass_path_var


def x_get_archive_path__mutmut_9(mass_path_root: str, var_dict: Dict[str, str], request: Request) -> str:
    """
    Get the path to where the |output netCDF files| will be stored in the archive before publication.

    :param mass_path_root: The root path in mass for storing output data.
    :type mass_path_root: str
    :param var_dict: A dictionary containing all the  information specific to this | MIP output variable| required to
        archive the relevant |output netCDF files|.
    :type var_dict: Dict[str, str]
    :param request: The information about the request being processed by this package.
    :type request: Request
    :return: The path in the archive where the |output netCDF files| will be stored for this variable.
    :rtype: str
    """
    mip_table = var_dict['mip_table_id']
    variable = var_dict['variable_id']
    frequency = var_dict['FREQUENCY']

    _, _, grid_label, _ = retrieve_grid_info(variable,
                                             mip_table,
                                             request.metadata.model_id
                                             )

    update_memberid_if_needed(request)
    model_file_info = PluginStore.instance().get_plugin().model_file_info()
    mass_path_var_core = model_file_info.mass_location_suffix(request, mip_table, variable, grid_label, frequency)
    mass_path_var = os.path.join(mass_path_root, mass_path_var_core)
    return mass_path_var


def x_get_archive_path__mutmut_10(mass_path_root: str, var_dict: Dict[str, str], request: Request) -> str:
    """
    Get the path to where the |output netCDF files| will be stored in the archive before publication.

    :param mass_path_root: The root path in mass for storing output data.
    :type mass_path_root: str
    :param var_dict: A dictionary containing all the  information specific to this | MIP output variable| required to
        archive the relevant |output netCDF files|.
    :type var_dict: Dict[str, str]
    :param request: The information about the request being processed by this package.
    :type request: Request
    :return: The path in the archive where the |output netCDF files| will be stored for this variable.
    :rtype: str
    """
    mip_table = var_dict['mip_table_id']
    variable = var_dict['variable_id']
    frequency = var_dict['frequency']

    _, _, grid_label, _ = None

    update_memberid_if_needed(request)
    model_file_info = PluginStore.instance().get_plugin().model_file_info()
    mass_path_var_core = model_file_info.mass_location_suffix(request, mip_table, variable, grid_label, frequency)
    mass_path_var = os.path.join(mass_path_root, mass_path_var_core)
    return mass_path_var


def x_get_archive_path__mutmut_11(mass_path_root: str, var_dict: Dict[str, str], request: Request) -> str:
    """
    Get the path to where the |output netCDF files| will be stored in the archive before publication.

    :param mass_path_root: The root path in mass for storing output data.
    :type mass_path_root: str
    :param var_dict: A dictionary containing all the  information specific to this | MIP output variable| required to
        archive the relevant |output netCDF files|.
    :type var_dict: Dict[str, str]
    :param request: The information about the request being processed by this package.
    :type request: Request
    :return: The path in the archive where the |output netCDF files| will be stored for this variable.
    :rtype: str
    """
    mip_table = var_dict['mip_table_id']
    variable = var_dict['variable_id']
    frequency = var_dict['frequency']

    _, _, grid_label, _ = retrieve_grid_info(None,
                                             mip_table,
                                             request.metadata.model_id
                                             )

    update_memberid_if_needed(request)
    model_file_info = PluginStore.instance().get_plugin().model_file_info()
    mass_path_var_core = model_file_info.mass_location_suffix(request, mip_table, variable, grid_label, frequency)
    mass_path_var = os.path.join(mass_path_root, mass_path_var_core)
    return mass_path_var


def x_get_archive_path__mutmut_12(mass_path_root: str, var_dict: Dict[str, str], request: Request) -> str:
    """
    Get the path to where the |output netCDF files| will be stored in the archive before publication.

    :param mass_path_root: The root path in mass for storing output data.
    :type mass_path_root: str
    :param var_dict: A dictionary containing all the  information specific to this | MIP output variable| required to
        archive the relevant |output netCDF files|.
    :type var_dict: Dict[str, str]
    :param request: The information about the request being processed by this package.
    :type request: Request
    :return: The path in the archive where the |output netCDF files| will be stored for this variable.
    :rtype: str
    """
    mip_table = var_dict['mip_table_id']
    variable = var_dict['variable_id']
    frequency = var_dict['frequency']

    _, _, grid_label, _ = retrieve_grid_info(variable,
                                             None,
                                             request.metadata.model_id
                                             )

    update_memberid_if_needed(request)
    model_file_info = PluginStore.instance().get_plugin().model_file_info()
    mass_path_var_core = model_file_info.mass_location_suffix(request, mip_table, variable, grid_label, frequency)
    mass_path_var = os.path.join(mass_path_root, mass_path_var_core)
    return mass_path_var


def x_get_archive_path__mutmut_13(mass_path_root: str, var_dict: Dict[str, str], request: Request) -> str:
    """
    Get the path to where the |output netCDF files| will be stored in the archive before publication.

    :param mass_path_root: The root path in mass for storing output data.
    :type mass_path_root: str
    :param var_dict: A dictionary containing all the  information specific to this | MIP output variable| required to
        archive the relevant |output netCDF files|.
    :type var_dict: Dict[str, str]
    :param request: The information about the request being processed by this package.
    :type request: Request
    :return: The path in the archive where the |output netCDF files| will be stored for this variable.
    :rtype: str
    """
    mip_table = var_dict['mip_table_id']
    variable = var_dict['variable_id']
    frequency = var_dict['frequency']

    _, _, grid_label, _ = retrieve_grid_info(variable,
                                             mip_table,
                                             None
                                             )

    update_memberid_if_needed(request)
    model_file_info = PluginStore.instance().get_plugin().model_file_info()
    mass_path_var_core = model_file_info.mass_location_suffix(request, mip_table, variable, grid_label, frequency)
    mass_path_var = os.path.join(mass_path_root, mass_path_var_core)
    return mass_path_var


def x_get_archive_path__mutmut_14(mass_path_root: str, var_dict: Dict[str, str], request: Request) -> str:
    """
    Get the path to where the |output netCDF files| will be stored in the archive before publication.

    :param mass_path_root: The root path in mass for storing output data.
    :type mass_path_root: str
    :param var_dict: A dictionary containing all the  information specific to this | MIP output variable| required to
        archive the relevant |output netCDF files|.
    :type var_dict: Dict[str, str]
    :param request: The information about the request being processed by this package.
    :type request: Request
    :return: The path in the archive where the |output netCDF files| will be stored for this variable.
    :rtype: str
    """
    mip_table = var_dict['mip_table_id']
    variable = var_dict['variable_id']
    frequency = var_dict['frequency']

    _, _, grid_label, _ = retrieve_grid_info(mip_table,
                                             request.metadata.model_id
                                             )

    update_memberid_if_needed(request)
    model_file_info = PluginStore.instance().get_plugin().model_file_info()
    mass_path_var_core = model_file_info.mass_location_suffix(request, mip_table, variable, grid_label, frequency)
    mass_path_var = os.path.join(mass_path_root, mass_path_var_core)
    return mass_path_var


def x_get_archive_path__mutmut_15(mass_path_root: str, var_dict: Dict[str, str], request: Request) -> str:
    """
    Get the path to where the |output netCDF files| will be stored in the archive before publication.

    :param mass_path_root: The root path in mass for storing output data.
    :type mass_path_root: str
    :param var_dict: A dictionary containing all the  information specific to this | MIP output variable| required to
        archive the relevant |output netCDF files|.
    :type var_dict: Dict[str, str]
    :param request: The information about the request being processed by this package.
    :type request: Request
    :return: The path in the archive where the |output netCDF files| will be stored for this variable.
    :rtype: str
    """
    mip_table = var_dict['mip_table_id']
    variable = var_dict['variable_id']
    frequency = var_dict['frequency']

    _, _, grid_label, _ = retrieve_grid_info(variable,
                                             request.metadata.model_id
                                             )

    update_memberid_if_needed(request)
    model_file_info = PluginStore.instance().get_plugin().model_file_info()
    mass_path_var_core = model_file_info.mass_location_suffix(request, mip_table, variable, grid_label, frequency)
    mass_path_var = os.path.join(mass_path_root, mass_path_var_core)
    return mass_path_var


def x_get_archive_path__mutmut_16(mass_path_root: str, var_dict: Dict[str, str], request: Request) -> str:
    """
    Get the path to where the |output netCDF files| will be stored in the archive before publication.

    :param mass_path_root: The root path in mass for storing output data.
    :type mass_path_root: str
    :param var_dict: A dictionary containing all the  information specific to this | MIP output variable| required to
        archive the relevant |output netCDF files|.
    :type var_dict: Dict[str, str]
    :param request: The information about the request being processed by this package.
    :type request: Request
    :return: The path in the archive where the |output netCDF files| will be stored for this variable.
    :rtype: str
    """
    mip_table = var_dict['mip_table_id']
    variable = var_dict['variable_id']
    frequency = var_dict['frequency']

    _, _, grid_label, _ = retrieve_grid_info(variable,
                                             mip_table,
                                             )

    update_memberid_if_needed(request)
    model_file_info = PluginStore.instance().get_plugin().model_file_info()
    mass_path_var_core = model_file_info.mass_location_suffix(request, mip_table, variable, grid_label, frequency)
    mass_path_var = os.path.join(mass_path_root, mass_path_var_core)
    return mass_path_var


def x_get_archive_path__mutmut_17(mass_path_root: str, var_dict: Dict[str, str], request: Request) -> str:
    """
    Get the path to where the |output netCDF files| will be stored in the archive before publication.

    :param mass_path_root: The root path in mass for storing output data.
    :type mass_path_root: str
    :param var_dict: A dictionary containing all the  information specific to this | MIP output variable| required to
        archive the relevant |output netCDF files|.
    :type var_dict: Dict[str, str]
    :param request: The information about the request being processed by this package.
    :type request: Request
    :return: The path in the archive where the |output netCDF files| will be stored for this variable.
    :rtype: str
    """
    mip_table = var_dict['mip_table_id']
    variable = var_dict['variable_id']
    frequency = var_dict['frequency']

    _, _, grid_label, _ = retrieve_grid_info(variable,
                                             mip_table,
                                             request.metadata.model_id
                                             )

    update_memberid_if_needed(None)
    model_file_info = PluginStore.instance().get_plugin().model_file_info()
    mass_path_var_core = model_file_info.mass_location_suffix(request, mip_table, variable, grid_label, frequency)
    mass_path_var = os.path.join(mass_path_root, mass_path_var_core)
    return mass_path_var


def x_get_archive_path__mutmut_18(mass_path_root: str, var_dict: Dict[str, str], request: Request) -> str:
    """
    Get the path to where the |output netCDF files| will be stored in the archive before publication.

    :param mass_path_root: The root path in mass for storing output data.
    :type mass_path_root: str
    :param var_dict: A dictionary containing all the  information specific to this | MIP output variable| required to
        archive the relevant |output netCDF files|.
    :type var_dict: Dict[str, str]
    :param request: The information about the request being processed by this package.
    :type request: Request
    :return: The path in the archive where the |output netCDF files| will be stored for this variable.
    :rtype: str
    """
    mip_table = var_dict['mip_table_id']
    variable = var_dict['variable_id']
    frequency = var_dict['frequency']

    _, _, grid_label, _ = retrieve_grid_info(variable,
                                             mip_table,
                                             request.metadata.model_id
                                             )

    update_memberid_if_needed(request)
    model_file_info = None
    mass_path_var_core = model_file_info.mass_location_suffix(request, mip_table, variable, grid_label, frequency)
    mass_path_var = os.path.join(mass_path_root, mass_path_var_core)
    return mass_path_var


def x_get_archive_path__mutmut_19(mass_path_root: str, var_dict: Dict[str, str], request: Request) -> str:
    """
    Get the path to where the |output netCDF files| will be stored in the archive before publication.

    :param mass_path_root: The root path in mass for storing output data.
    :type mass_path_root: str
    :param var_dict: A dictionary containing all the  information specific to this | MIP output variable| required to
        archive the relevant |output netCDF files|.
    :type var_dict: Dict[str, str]
    :param request: The information about the request being processed by this package.
    :type request: Request
    :return: The path in the archive where the |output netCDF files| will be stored for this variable.
    :rtype: str
    """
    mip_table = var_dict['mip_table_id']
    variable = var_dict['variable_id']
    frequency = var_dict['frequency']

    _, _, grid_label, _ = retrieve_grid_info(variable,
                                             mip_table,
                                             request.metadata.model_id
                                             )

    update_memberid_if_needed(request)
    model_file_info = PluginStore.instance().get_plugin().model_file_info()
    mass_path_var_core = None
    mass_path_var = os.path.join(mass_path_root, mass_path_var_core)
    return mass_path_var


def x_get_archive_path__mutmut_20(mass_path_root: str, var_dict: Dict[str, str], request: Request) -> str:
    """
    Get the path to where the |output netCDF files| will be stored in the archive before publication.

    :param mass_path_root: The root path in mass for storing output data.
    :type mass_path_root: str
    :param var_dict: A dictionary containing all the  information specific to this | MIP output variable| required to
        archive the relevant |output netCDF files|.
    :type var_dict: Dict[str, str]
    :param request: The information about the request being processed by this package.
    :type request: Request
    :return: The path in the archive where the |output netCDF files| will be stored for this variable.
    :rtype: str
    """
    mip_table = var_dict['mip_table_id']
    variable = var_dict['variable_id']
    frequency = var_dict['frequency']

    _, _, grid_label, _ = retrieve_grid_info(variable,
                                             mip_table,
                                             request.metadata.model_id
                                             )

    update_memberid_if_needed(request)
    model_file_info = PluginStore.instance().get_plugin().model_file_info()
    mass_path_var_core = model_file_info.mass_location_suffix(None, mip_table, variable, grid_label, frequency)
    mass_path_var = os.path.join(mass_path_root, mass_path_var_core)
    return mass_path_var


def x_get_archive_path__mutmut_21(mass_path_root: str, var_dict: Dict[str, str], request: Request) -> str:
    """
    Get the path to where the |output netCDF files| will be stored in the archive before publication.

    :param mass_path_root: The root path in mass for storing output data.
    :type mass_path_root: str
    :param var_dict: A dictionary containing all the  information specific to this | MIP output variable| required to
        archive the relevant |output netCDF files|.
    :type var_dict: Dict[str, str]
    :param request: The information about the request being processed by this package.
    :type request: Request
    :return: The path in the archive where the |output netCDF files| will be stored for this variable.
    :rtype: str
    """
    mip_table = var_dict['mip_table_id']
    variable = var_dict['variable_id']
    frequency = var_dict['frequency']

    _, _, grid_label, _ = retrieve_grid_info(variable,
                                             mip_table,
                                             request.metadata.model_id
                                             )

    update_memberid_if_needed(request)
    model_file_info = PluginStore.instance().get_plugin().model_file_info()
    mass_path_var_core = model_file_info.mass_location_suffix(request, None, variable, grid_label, frequency)
    mass_path_var = os.path.join(mass_path_root, mass_path_var_core)
    return mass_path_var


def x_get_archive_path__mutmut_22(mass_path_root: str, var_dict: Dict[str, str], request: Request) -> str:
    """
    Get the path to where the |output netCDF files| will be stored in the archive before publication.

    :param mass_path_root: The root path in mass for storing output data.
    :type mass_path_root: str
    :param var_dict: A dictionary containing all the  information specific to this | MIP output variable| required to
        archive the relevant |output netCDF files|.
    :type var_dict: Dict[str, str]
    :param request: The information about the request being processed by this package.
    :type request: Request
    :return: The path in the archive where the |output netCDF files| will be stored for this variable.
    :rtype: str
    """
    mip_table = var_dict['mip_table_id']
    variable = var_dict['variable_id']
    frequency = var_dict['frequency']

    _, _, grid_label, _ = retrieve_grid_info(variable,
                                             mip_table,
                                             request.metadata.model_id
                                             )

    update_memberid_if_needed(request)
    model_file_info = PluginStore.instance().get_plugin().model_file_info()
    mass_path_var_core = model_file_info.mass_location_suffix(request, mip_table, None, grid_label, frequency)
    mass_path_var = os.path.join(mass_path_root, mass_path_var_core)
    return mass_path_var


def x_get_archive_path__mutmut_23(mass_path_root: str, var_dict: Dict[str, str], request: Request) -> str:
    """
    Get the path to where the |output netCDF files| will be stored in the archive before publication.

    :param mass_path_root: The root path in mass for storing output data.
    :type mass_path_root: str
    :param var_dict: A dictionary containing all the  information specific to this | MIP output variable| required to
        archive the relevant |output netCDF files|.
    :type var_dict: Dict[str, str]
    :param request: The information about the request being processed by this package.
    :type request: Request
    :return: The path in the archive where the |output netCDF files| will be stored for this variable.
    :rtype: str
    """
    mip_table = var_dict['mip_table_id']
    variable = var_dict['variable_id']
    frequency = var_dict['frequency']

    _, _, grid_label, _ = retrieve_grid_info(variable,
                                             mip_table,
                                             request.metadata.model_id
                                             )

    update_memberid_if_needed(request)
    model_file_info = PluginStore.instance().get_plugin().model_file_info()
    mass_path_var_core = model_file_info.mass_location_suffix(request, mip_table, variable, None, frequency)
    mass_path_var = os.path.join(mass_path_root, mass_path_var_core)
    return mass_path_var


def x_get_archive_path__mutmut_24(mass_path_root: str, var_dict: Dict[str, str], request: Request) -> str:
    """
    Get the path to where the |output netCDF files| will be stored in the archive before publication.

    :param mass_path_root: The root path in mass for storing output data.
    :type mass_path_root: str
    :param var_dict: A dictionary containing all the  information specific to this | MIP output variable| required to
        archive the relevant |output netCDF files|.
    :type var_dict: Dict[str, str]
    :param request: The information about the request being processed by this package.
    :type request: Request
    :return: The path in the archive where the |output netCDF files| will be stored for this variable.
    :rtype: str
    """
    mip_table = var_dict['mip_table_id']
    variable = var_dict['variable_id']
    frequency = var_dict['frequency']

    _, _, grid_label, _ = retrieve_grid_info(variable,
                                             mip_table,
                                             request.metadata.model_id
                                             )

    update_memberid_if_needed(request)
    model_file_info = PluginStore.instance().get_plugin().model_file_info()
    mass_path_var_core = model_file_info.mass_location_suffix(request, mip_table, variable, grid_label, None)
    mass_path_var = os.path.join(mass_path_root, mass_path_var_core)
    return mass_path_var


def x_get_archive_path__mutmut_25(mass_path_root: str, var_dict: Dict[str, str], request: Request) -> str:
    """
    Get the path to where the |output netCDF files| will be stored in the archive before publication.

    :param mass_path_root: The root path in mass for storing output data.
    :type mass_path_root: str
    :param var_dict: A dictionary containing all the  information specific to this | MIP output variable| required to
        archive the relevant |output netCDF files|.
    :type var_dict: Dict[str, str]
    :param request: The information about the request being processed by this package.
    :type request: Request
    :return: The path in the archive where the |output netCDF files| will be stored for this variable.
    :rtype: str
    """
    mip_table = var_dict['mip_table_id']
    variable = var_dict['variable_id']
    frequency = var_dict['frequency']

    _, _, grid_label, _ = retrieve_grid_info(variable,
                                             mip_table,
                                             request.metadata.model_id
                                             )

    update_memberid_if_needed(request)
    model_file_info = PluginStore.instance().get_plugin().model_file_info()
    mass_path_var_core = model_file_info.mass_location_suffix(mip_table, variable, grid_label, frequency)
    mass_path_var = os.path.join(mass_path_root, mass_path_var_core)
    return mass_path_var


def x_get_archive_path__mutmut_26(mass_path_root: str, var_dict: Dict[str, str], request: Request) -> str:
    """
    Get the path to where the |output netCDF files| will be stored in the archive before publication.

    :param mass_path_root: The root path in mass for storing output data.
    :type mass_path_root: str
    :param var_dict: A dictionary containing all the  information specific to this | MIP output variable| required to
        archive the relevant |output netCDF files|.
    :type var_dict: Dict[str, str]
    :param request: The information about the request being processed by this package.
    :type request: Request
    :return: The path in the archive where the |output netCDF files| will be stored for this variable.
    :rtype: str
    """
    mip_table = var_dict['mip_table_id']
    variable = var_dict['variable_id']
    frequency = var_dict['frequency']

    _, _, grid_label, _ = retrieve_grid_info(variable,
                                             mip_table,
                                             request.metadata.model_id
                                             )

    update_memberid_if_needed(request)
    model_file_info = PluginStore.instance().get_plugin().model_file_info()
    mass_path_var_core = model_file_info.mass_location_suffix(request, variable, grid_label, frequency)
    mass_path_var = os.path.join(mass_path_root, mass_path_var_core)
    return mass_path_var


def x_get_archive_path__mutmut_27(mass_path_root: str, var_dict: Dict[str, str], request: Request) -> str:
    """
    Get the path to where the |output netCDF files| will be stored in the archive before publication.

    :param mass_path_root: The root path in mass for storing output data.
    :type mass_path_root: str
    :param var_dict: A dictionary containing all the  information specific to this | MIP output variable| required to
        archive the relevant |output netCDF files|.
    :type var_dict: Dict[str, str]
    :param request: The information about the request being processed by this package.
    :type request: Request
    :return: The path in the archive where the |output netCDF files| will be stored for this variable.
    :rtype: str
    """
    mip_table = var_dict['mip_table_id']
    variable = var_dict['variable_id']
    frequency = var_dict['frequency']

    _, _, grid_label, _ = retrieve_grid_info(variable,
                                             mip_table,
                                             request.metadata.model_id
                                             )

    update_memberid_if_needed(request)
    model_file_info = PluginStore.instance().get_plugin().model_file_info()
    mass_path_var_core = model_file_info.mass_location_suffix(request, mip_table, grid_label, frequency)
    mass_path_var = os.path.join(mass_path_root, mass_path_var_core)
    return mass_path_var


def x_get_archive_path__mutmut_28(mass_path_root: str, var_dict: Dict[str, str], request: Request) -> str:
    """
    Get the path to where the |output netCDF files| will be stored in the archive before publication.

    :param mass_path_root: The root path in mass for storing output data.
    :type mass_path_root: str
    :param var_dict: A dictionary containing all the  information specific to this | MIP output variable| required to
        archive the relevant |output netCDF files|.
    :type var_dict: Dict[str, str]
    :param request: The information about the request being processed by this package.
    :type request: Request
    :return: The path in the archive where the |output netCDF files| will be stored for this variable.
    :rtype: str
    """
    mip_table = var_dict['mip_table_id']
    variable = var_dict['variable_id']
    frequency = var_dict['frequency']

    _, _, grid_label, _ = retrieve_grid_info(variable,
                                             mip_table,
                                             request.metadata.model_id
                                             )

    update_memberid_if_needed(request)
    model_file_info = PluginStore.instance().get_plugin().model_file_info()
    mass_path_var_core = model_file_info.mass_location_suffix(request, mip_table, variable, frequency)
    mass_path_var = os.path.join(mass_path_root, mass_path_var_core)
    return mass_path_var


def x_get_archive_path__mutmut_29(mass_path_root: str, var_dict: Dict[str, str], request: Request) -> str:
    """
    Get the path to where the |output netCDF files| will be stored in the archive before publication.

    :param mass_path_root: The root path in mass for storing output data.
    :type mass_path_root: str
    :param var_dict: A dictionary containing all the  information specific to this | MIP output variable| required to
        archive the relevant |output netCDF files|.
    :type var_dict: Dict[str, str]
    :param request: The information about the request being processed by this package.
    :type request: Request
    :return: The path in the archive where the |output netCDF files| will be stored for this variable.
    :rtype: str
    """
    mip_table = var_dict['mip_table_id']
    variable = var_dict['variable_id']
    frequency = var_dict['frequency']

    _, _, grid_label, _ = retrieve_grid_info(variable,
                                             mip_table,
                                             request.metadata.model_id
                                             )

    update_memberid_if_needed(request)
    model_file_info = PluginStore.instance().get_plugin().model_file_info()
    mass_path_var_core = model_file_info.mass_location_suffix(request, mip_table, variable, grid_label, )
    mass_path_var = os.path.join(mass_path_root, mass_path_var_core)
    return mass_path_var


def x_get_archive_path__mutmut_30(mass_path_root: str, var_dict: Dict[str, str], request: Request) -> str:
    """
    Get the path to where the |output netCDF files| will be stored in the archive before publication.

    :param mass_path_root: The root path in mass for storing output data.
    :type mass_path_root: str
    :param var_dict: A dictionary containing all the  information specific to this | MIP output variable| required to
        archive the relevant |output netCDF files|.
    :type var_dict: Dict[str, str]
    :param request: The information about the request being processed by this package.
    :type request: Request
    :return: The path in the archive where the |output netCDF files| will be stored for this variable.
    :rtype: str
    """
    mip_table = var_dict['mip_table_id']
    variable = var_dict['variable_id']
    frequency = var_dict['frequency']

    _, _, grid_label, _ = retrieve_grid_info(variable,
                                             mip_table,
                                             request.metadata.model_id
                                             )

    update_memberid_if_needed(request)
    model_file_info = PluginStore.instance().get_plugin().model_file_info()
    mass_path_var_core = model_file_info.mass_location_suffix(request, mip_table, variable, grid_label, frequency)
    mass_path_var = None
    return mass_path_var


def x_get_archive_path__mutmut_31(mass_path_root: str, var_dict: Dict[str, str], request: Request) -> str:
    """
    Get the path to where the |output netCDF files| will be stored in the archive before publication.

    :param mass_path_root: The root path in mass for storing output data.
    :type mass_path_root: str
    :param var_dict: A dictionary containing all the  information specific to this | MIP output variable| required to
        archive the relevant |output netCDF files|.
    :type var_dict: Dict[str, str]
    :param request: The information about the request being processed by this package.
    :type request: Request
    :return: The path in the archive where the |output netCDF files| will be stored for this variable.
    :rtype: str
    """
    mip_table = var_dict['mip_table_id']
    variable = var_dict['variable_id']
    frequency = var_dict['frequency']

    _, _, grid_label, _ = retrieve_grid_info(variable,
                                             mip_table,
                                             request.metadata.model_id
                                             )

    update_memberid_if_needed(request)
    model_file_info = PluginStore.instance().get_plugin().model_file_info()
    mass_path_var_core = model_file_info.mass_location_suffix(request, mip_table, variable, grid_label, frequency)
    mass_path_var = os.path.join(None, mass_path_var_core)
    return mass_path_var


def x_get_archive_path__mutmut_32(mass_path_root: str, var_dict: Dict[str, str], request: Request) -> str:
    """
    Get the path to where the |output netCDF files| will be stored in the archive before publication.

    :param mass_path_root: The root path in mass for storing output data.
    :type mass_path_root: str
    :param var_dict: A dictionary containing all the  information specific to this | MIP output variable| required to
        archive the relevant |output netCDF files|.
    :type var_dict: Dict[str, str]
    :param request: The information about the request being processed by this package.
    :type request: Request
    :return: The path in the archive where the |output netCDF files| will be stored for this variable.
    :rtype: str
    """
    mip_table = var_dict['mip_table_id']
    variable = var_dict['variable_id']
    frequency = var_dict['frequency']

    _, _, grid_label, _ = retrieve_grid_info(variable,
                                             mip_table,
                                             request.metadata.model_id
                                             )

    update_memberid_if_needed(request)
    model_file_info = PluginStore.instance().get_plugin().model_file_info()
    mass_path_var_core = model_file_info.mass_location_suffix(request, mip_table, variable, grid_label, frequency)
    mass_path_var = os.path.join(mass_path_root, None)
    return mass_path_var


def x_get_archive_path__mutmut_33(mass_path_root: str, var_dict: Dict[str, str], request: Request) -> str:
    """
    Get the path to where the |output netCDF files| will be stored in the archive before publication.

    :param mass_path_root: The root path in mass for storing output data.
    :type mass_path_root: str
    :param var_dict: A dictionary containing all the  information specific to this | MIP output variable| required to
        archive the relevant |output netCDF files|.
    :type var_dict: Dict[str, str]
    :param request: The information about the request being processed by this package.
    :type request: Request
    :return: The path in the archive where the |output netCDF files| will be stored for this variable.
    :rtype: str
    """
    mip_table = var_dict['mip_table_id']
    variable = var_dict['variable_id']
    frequency = var_dict['frequency']

    _, _, grid_label, _ = retrieve_grid_info(variable,
                                             mip_table,
                                             request.metadata.model_id
                                             )

    update_memberid_if_needed(request)
    model_file_info = PluginStore.instance().get_plugin().model_file_info()
    mass_path_var_core = model_file_info.mass_location_suffix(request, mip_table, variable, grid_label, frequency)
    mass_path_var = os.path.join(mass_path_var_core)
    return mass_path_var


def x_get_archive_path__mutmut_34(mass_path_root: str, var_dict: Dict[str, str], request: Request) -> str:
    """
    Get the path to where the |output netCDF files| will be stored in the archive before publication.

    :param mass_path_root: The root path in mass for storing output data.
    :type mass_path_root: str
    :param var_dict: A dictionary containing all the  information specific to this | MIP output variable| required to
        archive the relevant |output netCDF files|.
    :type var_dict: Dict[str, str]
    :param request: The information about the request being processed by this package.
    :type request: Request
    :return: The path in the archive where the |output netCDF files| will be stored for this variable.
    :rtype: str
    """
    mip_table = var_dict['mip_table_id']
    variable = var_dict['variable_id']
    frequency = var_dict['frequency']

    _, _, grid_label, _ = retrieve_grid_info(variable,
                                             mip_table,
                                             request.metadata.model_id
                                             )

    update_memberid_if_needed(request)
    model_file_info = PluginStore.instance().get_plugin().model_file_info()
    mass_path_var_core = model_file_info.mass_location_suffix(request, mip_table, variable, grid_label, frequency)
    mass_path_var = os.path.join(mass_path_root, )
    return mass_path_var

x_get_archive_path__mutmut_mutants : ClassVar[MutantDict] = {
'x_get_archive_path__mutmut_1': x_get_archive_path__mutmut_1, 
    'x_get_archive_path__mutmut_2': x_get_archive_path__mutmut_2, 
    'x_get_archive_path__mutmut_3': x_get_archive_path__mutmut_3, 
    'x_get_archive_path__mutmut_4': x_get_archive_path__mutmut_4, 
    'x_get_archive_path__mutmut_5': x_get_archive_path__mutmut_5, 
    'x_get_archive_path__mutmut_6': x_get_archive_path__mutmut_6, 
    'x_get_archive_path__mutmut_7': x_get_archive_path__mutmut_7, 
    'x_get_archive_path__mutmut_8': x_get_archive_path__mutmut_8, 
    'x_get_archive_path__mutmut_9': x_get_archive_path__mutmut_9, 
    'x_get_archive_path__mutmut_10': x_get_archive_path__mutmut_10, 
    'x_get_archive_path__mutmut_11': x_get_archive_path__mutmut_11, 
    'x_get_archive_path__mutmut_12': x_get_archive_path__mutmut_12, 
    'x_get_archive_path__mutmut_13': x_get_archive_path__mutmut_13, 
    'x_get_archive_path__mutmut_14': x_get_archive_path__mutmut_14, 
    'x_get_archive_path__mutmut_15': x_get_archive_path__mutmut_15, 
    'x_get_archive_path__mutmut_16': x_get_archive_path__mutmut_16, 
    'x_get_archive_path__mutmut_17': x_get_archive_path__mutmut_17, 
    'x_get_archive_path__mutmut_18': x_get_archive_path__mutmut_18, 
    'x_get_archive_path__mutmut_19': x_get_archive_path__mutmut_19, 
    'x_get_archive_path__mutmut_20': x_get_archive_path__mutmut_20, 
    'x_get_archive_path__mutmut_21': x_get_archive_path__mutmut_21, 
    'x_get_archive_path__mutmut_22': x_get_archive_path__mutmut_22, 
    'x_get_archive_path__mutmut_23': x_get_archive_path__mutmut_23, 
    'x_get_archive_path__mutmut_24': x_get_archive_path__mutmut_24, 
    'x_get_archive_path__mutmut_25': x_get_archive_path__mutmut_25, 
    'x_get_archive_path__mutmut_26': x_get_archive_path__mutmut_26, 
    'x_get_archive_path__mutmut_27': x_get_archive_path__mutmut_27, 
    'x_get_archive_path__mutmut_28': x_get_archive_path__mutmut_28, 
    'x_get_archive_path__mutmut_29': x_get_archive_path__mutmut_29, 
    'x_get_archive_path__mutmut_30': x_get_archive_path__mutmut_30, 
    'x_get_archive_path__mutmut_31': x_get_archive_path__mutmut_31, 
    'x_get_archive_path__mutmut_32': x_get_archive_path__mutmut_32, 
    'x_get_archive_path__mutmut_33': x_get_archive_path__mutmut_33, 
    'x_get_archive_path__mutmut_34': x_get_archive_path__mutmut_34
}

def get_archive_path(*args, **kwargs):
    result = _mutmut_trampoline(x_get_archive_path__mutmut_orig, x_get_archive_path__mutmut_mutants, args, kwargs)
    return result 

get_archive_path.__signature__ = _mutmut_signature(x_get_archive_path__mutmut_orig)
x_get_archive_path__mutmut_orig.__name__ = 'x_get_archive_path'


def x_check_stored_status__mutmut_orig(
        mip_approved_variables: List[Dict[str, str]], archive_dir: str
) -> Tuple[List[Dict[str, str]], List[Dict[str, str]]]:
    """
    Check each of the datasets to be processed what the current state stored
    data it. If it is a valid state, then retain the dataset for publication.
    If it is not valid, log a critical error and remove from the processing
    list.

    Parameters
    ----------
    mip_approved_variables: list
        A list of dictionaries, each dictionary containing all the information
        specific to one | MIP output variable| required to archive the
        relevant |output netCDF files|.

    archive_dir: str
        The path to the root archive directory in MASS for the data of the simulation.

    Returns
    -------
    : list
        A filtered list of the input mip_approved_variables dictionaries,
        with only those dictionaries where the data files to be archived
        and the files already in the archive are in a valid state
        to process the archiving operation.
    : list
        A list of dictionaries with information about the invalid variables
        this is mainly used later to determine whether the issues found
        warrant a non zero exit code.
    """
    logger = logging.getLogger(__name__)
    logger.info('Checking the status of previously stored data '
                'and comparing to the data requested to be stored in '
                'this operation.')
    valid_vars = []
    invalid_vars = []
    mass_records = mass_list_records(archive_dir)
    for var_dict in mip_approved_variables:
        stored_data_dict = get_stored_data(var_dict, mass_records)
        var_dict.update({'stored_data': stored_data_dict})
        mass_status = get_stored_state(var_dict)
        var_dict.update({'mass_status': mass_status})
        if MASS_STATUS_DICT[mass_status]['valid']:
            valid_vars += [var_dict]
        else:
            invalid_vars += [var_dict]

    for invalid_var in invalid_vars:
        err_msg = ('Unable to process {mip_table_id}/{variable_id} due to '
                   'invalid mass state: '.format(**invalid_var))
        err_msg += '{description}'.format(
            **MASS_STATUS_DICT[invalid_var['mass_status']])
        logger.critical(err_msg)

    return valid_vars, invalid_vars


def x_check_stored_status__mutmut_1(
        mip_approved_variables: List[Dict[str, str]], archive_dir: str
) -> Tuple[List[Dict[str, str]], List[Dict[str, str]]]:
    """
    Check each of the datasets to be processed what the current state stored
    data it. If it is a valid state, then retain the dataset for publication.
    If it is not valid, log a critical error and remove from the processing
    list.

    Parameters
    ----------
    mip_approved_variables: list
        A list of dictionaries, each dictionary containing all the information
        specific to one | MIP output variable| required to archive the
        relevant |output netCDF files|.

    archive_dir: str
        The path to the root archive directory in MASS for the data of the simulation.

    Returns
    -------
    : list
        A filtered list of the input mip_approved_variables dictionaries,
        with only those dictionaries where the data files to be archived
        and the files already in the archive are in a valid state
        to process the archiving operation.
    : list
        A list of dictionaries with information about the invalid variables
        this is mainly used later to determine whether the issues found
        warrant a non zero exit code.
    """
    logger = None
    logger.info('Checking the status of previously stored data '
                'and comparing to the data requested to be stored in '
                'this operation.')
    valid_vars = []
    invalid_vars = []
    mass_records = mass_list_records(archive_dir)
    for var_dict in mip_approved_variables:
        stored_data_dict = get_stored_data(var_dict, mass_records)
        var_dict.update({'stored_data': stored_data_dict})
        mass_status = get_stored_state(var_dict)
        var_dict.update({'mass_status': mass_status})
        if MASS_STATUS_DICT[mass_status]['valid']:
            valid_vars += [var_dict]
        else:
            invalid_vars += [var_dict]

    for invalid_var in invalid_vars:
        err_msg = ('Unable to process {mip_table_id}/{variable_id} due to '
                   'invalid mass state: '.format(**invalid_var))
        err_msg += '{description}'.format(
            **MASS_STATUS_DICT[invalid_var['mass_status']])
        logger.critical(err_msg)

    return valid_vars, invalid_vars


def x_check_stored_status__mutmut_2(
        mip_approved_variables: List[Dict[str, str]], archive_dir: str
) -> Tuple[List[Dict[str, str]], List[Dict[str, str]]]:
    """
    Check each of the datasets to be processed what the current state stored
    data it. If it is a valid state, then retain the dataset for publication.
    If it is not valid, log a critical error and remove from the processing
    list.

    Parameters
    ----------
    mip_approved_variables: list
        A list of dictionaries, each dictionary containing all the information
        specific to one | MIP output variable| required to archive the
        relevant |output netCDF files|.

    archive_dir: str
        The path to the root archive directory in MASS for the data of the simulation.

    Returns
    -------
    : list
        A filtered list of the input mip_approved_variables dictionaries,
        with only those dictionaries where the data files to be archived
        and the files already in the archive are in a valid state
        to process the archiving operation.
    : list
        A list of dictionaries with information about the invalid variables
        this is mainly used later to determine whether the issues found
        warrant a non zero exit code.
    """
    logger = logging.getLogger(None)
    logger.info('Checking the status of previously stored data '
                'and comparing to the data requested to be stored in '
                'this operation.')
    valid_vars = []
    invalid_vars = []
    mass_records = mass_list_records(archive_dir)
    for var_dict in mip_approved_variables:
        stored_data_dict = get_stored_data(var_dict, mass_records)
        var_dict.update({'stored_data': stored_data_dict})
        mass_status = get_stored_state(var_dict)
        var_dict.update({'mass_status': mass_status})
        if MASS_STATUS_DICT[mass_status]['valid']:
            valid_vars += [var_dict]
        else:
            invalid_vars += [var_dict]

    for invalid_var in invalid_vars:
        err_msg = ('Unable to process {mip_table_id}/{variable_id} due to '
                   'invalid mass state: '.format(**invalid_var))
        err_msg += '{description}'.format(
            **MASS_STATUS_DICT[invalid_var['mass_status']])
        logger.critical(err_msg)

    return valid_vars, invalid_vars


def x_check_stored_status__mutmut_3(
        mip_approved_variables: List[Dict[str, str]], archive_dir: str
) -> Tuple[List[Dict[str, str]], List[Dict[str, str]]]:
    """
    Check each of the datasets to be processed what the current state stored
    data it. If it is a valid state, then retain the dataset for publication.
    If it is not valid, log a critical error and remove from the processing
    list.

    Parameters
    ----------
    mip_approved_variables: list
        A list of dictionaries, each dictionary containing all the information
        specific to one | MIP output variable| required to archive the
        relevant |output netCDF files|.

    archive_dir: str
        The path to the root archive directory in MASS for the data of the simulation.

    Returns
    -------
    : list
        A filtered list of the input mip_approved_variables dictionaries,
        with only those dictionaries where the data files to be archived
        and the files already in the archive are in a valid state
        to process the archiving operation.
    : list
        A list of dictionaries with information about the invalid variables
        this is mainly used later to determine whether the issues found
        warrant a non zero exit code.
    """
    logger = logging.getLogger(__name__)
    logger.info(None)
    valid_vars = []
    invalid_vars = []
    mass_records = mass_list_records(archive_dir)
    for var_dict in mip_approved_variables:
        stored_data_dict = get_stored_data(var_dict, mass_records)
        var_dict.update({'stored_data': stored_data_dict})
        mass_status = get_stored_state(var_dict)
        var_dict.update({'mass_status': mass_status})
        if MASS_STATUS_DICT[mass_status]['valid']:
            valid_vars += [var_dict]
        else:
            invalid_vars += [var_dict]

    for invalid_var in invalid_vars:
        err_msg = ('Unable to process {mip_table_id}/{variable_id} due to '
                   'invalid mass state: '.format(**invalid_var))
        err_msg += '{description}'.format(
            **MASS_STATUS_DICT[invalid_var['mass_status']])
        logger.critical(err_msg)

    return valid_vars, invalid_vars


def x_check_stored_status__mutmut_4(
        mip_approved_variables: List[Dict[str, str]], archive_dir: str
) -> Tuple[List[Dict[str, str]], List[Dict[str, str]]]:
    """
    Check each of the datasets to be processed what the current state stored
    data it. If it is a valid state, then retain the dataset for publication.
    If it is not valid, log a critical error and remove from the processing
    list.

    Parameters
    ----------
    mip_approved_variables: list
        A list of dictionaries, each dictionary containing all the information
        specific to one | MIP output variable| required to archive the
        relevant |output netCDF files|.

    archive_dir: str
        The path to the root archive directory in MASS for the data of the simulation.

    Returns
    -------
    : list
        A filtered list of the input mip_approved_variables dictionaries,
        with only those dictionaries where the data files to be archived
        and the files already in the archive are in a valid state
        to process the archiving operation.
    : list
        A list of dictionaries with information about the invalid variables
        this is mainly used later to determine whether the issues found
        warrant a non zero exit code.
    """
    logger = logging.getLogger(__name__)
    logger.info('XXChecking the status of previously stored data XX'
                'and comparing to the data requested to be stored in '
                'this operation.')
    valid_vars = []
    invalid_vars = []
    mass_records = mass_list_records(archive_dir)
    for var_dict in mip_approved_variables:
        stored_data_dict = get_stored_data(var_dict, mass_records)
        var_dict.update({'stored_data': stored_data_dict})
        mass_status = get_stored_state(var_dict)
        var_dict.update({'mass_status': mass_status})
        if MASS_STATUS_DICT[mass_status]['valid']:
            valid_vars += [var_dict]
        else:
            invalid_vars += [var_dict]

    for invalid_var in invalid_vars:
        err_msg = ('Unable to process {mip_table_id}/{variable_id} due to '
                   'invalid mass state: '.format(**invalid_var))
        err_msg += '{description}'.format(
            **MASS_STATUS_DICT[invalid_var['mass_status']])
        logger.critical(err_msg)

    return valid_vars, invalid_vars


def x_check_stored_status__mutmut_5(
        mip_approved_variables: List[Dict[str, str]], archive_dir: str
) -> Tuple[List[Dict[str, str]], List[Dict[str, str]]]:
    """
    Check each of the datasets to be processed what the current state stored
    data it. If it is a valid state, then retain the dataset for publication.
    If it is not valid, log a critical error and remove from the processing
    list.

    Parameters
    ----------
    mip_approved_variables: list
        A list of dictionaries, each dictionary containing all the information
        specific to one | MIP output variable| required to archive the
        relevant |output netCDF files|.

    archive_dir: str
        The path to the root archive directory in MASS for the data of the simulation.

    Returns
    -------
    : list
        A filtered list of the input mip_approved_variables dictionaries,
        with only those dictionaries where the data files to be archived
        and the files already in the archive are in a valid state
        to process the archiving operation.
    : list
        A list of dictionaries with information about the invalid variables
        this is mainly used later to determine whether the issues found
        warrant a non zero exit code.
    """
    logger = logging.getLogger(__name__)
    logger.info('checking the status of previously stored data '
                'and comparing to the data requested to be stored in '
                'this operation.')
    valid_vars = []
    invalid_vars = []
    mass_records = mass_list_records(archive_dir)
    for var_dict in mip_approved_variables:
        stored_data_dict = get_stored_data(var_dict, mass_records)
        var_dict.update({'stored_data': stored_data_dict})
        mass_status = get_stored_state(var_dict)
        var_dict.update({'mass_status': mass_status})
        if MASS_STATUS_DICT[mass_status]['valid']:
            valid_vars += [var_dict]
        else:
            invalid_vars += [var_dict]

    for invalid_var in invalid_vars:
        err_msg = ('Unable to process {mip_table_id}/{variable_id} due to '
                   'invalid mass state: '.format(**invalid_var))
        err_msg += '{description}'.format(
            **MASS_STATUS_DICT[invalid_var['mass_status']])
        logger.critical(err_msg)

    return valid_vars, invalid_vars


def x_check_stored_status__mutmut_6(
        mip_approved_variables: List[Dict[str, str]], archive_dir: str
) -> Tuple[List[Dict[str, str]], List[Dict[str, str]]]:
    """
    Check each of the datasets to be processed what the current state stored
    data it. If it is a valid state, then retain the dataset for publication.
    If it is not valid, log a critical error and remove from the processing
    list.

    Parameters
    ----------
    mip_approved_variables: list
        A list of dictionaries, each dictionary containing all the information
        specific to one | MIP output variable| required to archive the
        relevant |output netCDF files|.

    archive_dir: str
        The path to the root archive directory in MASS for the data of the simulation.

    Returns
    -------
    : list
        A filtered list of the input mip_approved_variables dictionaries,
        with only those dictionaries where the data files to be archived
        and the files already in the archive are in a valid state
        to process the archiving operation.
    : list
        A list of dictionaries with information about the invalid variables
        this is mainly used later to determine whether the issues found
        warrant a non zero exit code.
    """
    logger = logging.getLogger(__name__)
    logger.info('CHECKING THE STATUS OF PREVIOUSLY STORED DATA '
                'and comparing to the data requested to be stored in '
                'this operation.')
    valid_vars = []
    invalid_vars = []
    mass_records = mass_list_records(archive_dir)
    for var_dict in mip_approved_variables:
        stored_data_dict = get_stored_data(var_dict, mass_records)
        var_dict.update({'stored_data': stored_data_dict})
        mass_status = get_stored_state(var_dict)
        var_dict.update({'mass_status': mass_status})
        if MASS_STATUS_DICT[mass_status]['valid']:
            valid_vars += [var_dict]
        else:
            invalid_vars += [var_dict]

    for invalid_var in invalid_vars:
        err_msg = ('Unable to process {mip_table_id}/{variable_id} due to '
                   'invalid mass state: '.format(**invalid_var))
        err_msg += '{description}'.format(
            **MASS_STATUS_DICT[invalid_var['mass_status']])
        logger.critical(err_msg)

    return valid_vars, invalid_vars


def x_check_stored_status__mutmut_7(
        mip_approved_variables: List[Dict[str, str]], archive_dir: str
) -> Tuple[List[Dict[str, str]], List[Dict[str, str]]]:
    """
    Check each of the datasets to be processed what the current state stored
    data it. If it is a valid state, then retain the dataset for publication.
    If it is not valid, log a critical error and remove from the processing
    list.

    Parameters
    ----------
    mip_approved_variables: list
        A list of dictionaries, each dictionary containing all the information
        specific to one | MIP output variable| required to archive the
        relevant |output netCDF files|.

    archive_dir: str
        The path to the root archive directory in MASS for the data of the simulation.

    Returns
    -------
    : list
        A filtered list of the input mip_approved_variables dictionaries,
        with only those dictionaries where the data files to be archived
        and the files already in the archive are in a valid state
        to process the archiving operation.
    : list
        A list of dictionaries with information about the invalid variables
        this is mainly used later to determine whether the issues found
        warrant a non zero exit code.
    """
    logger = logging.getLogger(__name__)
    logger.info('Checking the status of previously stored data '
                'XXand comparing to the data requested to be stored in XX'
                'this operation.')
    valid_vars = []
    invalid_vars = []
    mass_records = mass_list_records(archive_dir)
    for var_dict in mip_approved_variables:
        stored_data_dict = get_stored_data(var_dict, mass_records)
        var_dict.update({'stored_data': stored_data_dict})
        mass_status = get_stored_state(var_dict)
        var_dict.update({'mass_status': mass_status})
        if MASS_STATUS_DICT[mass_status]['valid']:
            valid_vars += [var_dict]
        else:
            invalid_vars += [var_dict]

    for invalid_var in invalid_vars:
        err_msg = ('Unable to process {mip_table_id}/{variable_id} due to '
                   'invalid mass state: '.format(**invalid_var))
        err_msg += '{description}'.format(
            **MASS_STATUS_DICT[invalid_var['mass_status']])
        logger.critical(err_msg)

    return valid_vars, invalid_vars


def x_check_stored_status__mutmut_8(
        mip_approved_variables: List[Dict[str, str]], archive_dir: str
) -> Tuple[List[Dict[str, str]], List[Dict[str, str]]]:
    """
    Check each of the datasets to be processed what the current state stored
    data it. If it is a valid state, then retain the dataset for publication.
    If it is not valid, log a critical error and remove from the processing
    list.

    Parameters
    ----------
    mip_approved_variables: list
        A list of dictionaries, each dictionary containing all the information
        specific to one | MIP output variable| required to archive the
        relevant |output netCDF files|.

    archive_dir: str
        The path to the root archive directory in MASS for the data of the simulation.

    Returns
    -------
    : list
        A filtered list of the input mip_approved_variables dictionaries,
        with only those dictionaries where the data files to be archived
        and the files already in the archive are in a valid state
        to process the archiving operation.
    : list
        A list of dictionaries with information about the invalid variables
        this is mainly used later to determine whether the issues found
        warrant a non zero exit code.
    """
    logger = logging.getLogger(__name__)
    logger.info('Checking the status of previously stored data '
                'AND COMPARING TO THE DATA REQUESTED TO BE STORED IN '
                'this operation.')
    valid_vars = []
    invalid_vars = []
    mass_records = mass_list_records(archive_dir)
    for var_dict in mip_approved_variables:
        stored_data_dict = get_stored_data(var_dict, mass_records)
        var_dict.update({'stored_data': stored_data_dict})
        mass_status = get_stored_state(var_dict)
        var_dict.update({'mass_status': mass_status})
        if MASS_STATUS_DICT[mass_status]['valid']:
            valid_vars += [var_dict]
        else:
            invalid_vars += [var_dict]

    for invalid_var in invalid_vars:
        err_msg = ('Unable to process {mip_table_id}/{variable_id} due to '
                   'invalid mass state: '.format(**invalid_var))
        err_msg += '{description}'.format(
            **MASS_STATUS_DICT[invalid_var['mass_status']])
        logger.critical(err_msg)

    return valid_vars, invalid_vars


def x_check_stored_status__mutmut_9(
        mip_approved_variables: List[Dict[str, str]], archive_dir: str
) -> Tuple[List[Dict[str, str]], List[Dict[str, str]]]:
    """
    Check each of the datasets to be processed what the current state stored
    data it. If it is a valid state, then retain the dataset for publication.
    If it is not valid, log a critical error and remove from the processing
    list.

    Parameters
    ----------
    mip_approved_variables: list
        A list of dictionaries, each dictionary containing all the information
        specific to one | MIP output variable| required to archive the
        relevant |output netCDF files|.

    archive_dir: str
        The path to the root archive directory in MASS for the data of the simulation.

    Returns
    -------
    : list
        A filtered list of the input mip_approved_variables dictionaries,
        with only those dictionaries where the data files to be archived
        and the files already in the archive are in a valid state
        to process the archiving operation.
    : list
        A list of dictionaries with information about the invalid variables
        this is mainly used later to determine whether the issues found
        warrant a non zero exit code.
    """
    logger = logging.getLogger(__name__)
    logger.info('Checking the status of previously stored data '
                'and comparing to the data requested to be stored in '
                'XXthis operation.XX')
    valid_vars = []
    invalid_vars = []
    mass_records = mass_list_records(archive_dir)
    for var_dict in mip_approved_variables:
        stored_data_dict = get_stored_data(var_dict, mass_records)
        var_dict.update({'stored_data': stored_data_dict})
        mass_status = get_stored_state(var_dict)
        var_dict.update({'mass_status': mass_status})
        if MASS_STATUS_DICT[mass_status]['valid']:
            valid_vars += [var_dict]
        else:
            invalid_vars += [var_dict]

    for invalid_var in invalid_vars:
        err_msg = ('Unable to process {mip_table_id}/{variable_id} due to '
                   'invalid mass state: '.format(**invalid_var))
        err_msg += '{description}'.format(
            **MASS_STATUS_DICT[invalid_var['mass_status']])
        logger.critical(err_msg)

    return valid_vars, invalid_vars


def x_check_stored_status__mutmut_10(
        mip_approved_variables: List[Dict[str, str]], archive_dir: str
) -> Tuple[List[Dict[str, str]], List[Dict[str, str]]]:
    """
    Check each of the datasets to be processed what the current state stored
    data it. If it is a valid state, then retain the dataset for publication.
    If it is not valid, log a critical error and remove from the processing
    list.

    Parameters
    ----------
    mip_approved_variables: list
        A list of dictionaries, each dictionary containing all the information
        specific to one | MIP output variable| required to archive the
        relevant |output netCDF files|.

    archive_dir: str
        The path to the root archive directory in MASS for the data of the simulation.

    Returns
    -------
    : list
        A filtered list of the input mip_approved_variables dictionaries,
        with only those dictionaries where the data files to be archived
        and the files already in the archive are in a valid state
        to process the archiving operation.
    : list
        A list of dictionaries with information about the invalid variables
        this is mainly used later to determine whether the issues found
        warrant a non zero exit code.
    """
    logger = logging.getLogger(__name__)
    logger.info('Checking the status of previously stored data '
                'and comparing to the data requested to be stored in '
                'THIS OPERATION.')
    valid_vars = []
    invalid_vars = []
    mass_records = mass_list_records(archive_dir)
    for var_dict in mip_approved_variables:
        stored_data_dict = get_stored_data(var_dict, mass_records)
        var_dict.update({'stored_data': stored_data_dict})
        mass_status = get_stored_state(var_dict)
        var_dict.update({'mass_status': mass_status})
        if MASS_STATUS_DICT[mass_status]['valid']:
            valid_vars += [var_dict]
        else:
            invalid_vars += [var_dict]

    for invalid_var in invalid_vars:
        err_msg = ('Unable to process {mip_table_id}/{variable_id} due to '
                   'invalid mass state: '.format(**invalid_var))
        err_msg += '{description}'.format(
            **MASS_STATUS_DICT[invalid_var['mass_status']])
        logger.critical(err_msg)

    return valid_vars, invalid_vars


def x_check_stored_status__mutmut_11(
        mip_approved_variables: List[Dict[str, str]], archive_dir: str
) -> Tuple[List[Dict[str, str]], List[Dict[str, str]]]:
    """
    Check each of the datasets to be processed what the current state stored
    data it. If it is a valid state, then retain the dataset for publication.
    If it is not valid, log a critical error and remove from the processing
    list.

    Parameters
    ----------
    mip_approved_variables: list
        A list of dictionaries, each dictionary containing all the information
        specific to one | MIP output variable| required to archive the
        relevant |output netCDF files|.

    archive_dir: str
        The path to the root archive directory in MASS for the data of the simulation.

    Returns
    -------
    : list
        A filtered list of the input mip_approved_variables dictionaries,
        with only those dictionaries where the data files to be archived
        and the files already in the archive are in a valid state
        to process the archiving operation.
    : list
        A list of dictionaries with information about the invalid variables
        this is mainly used later to determine whether the issues found
        warrant a non zero exit code.
    """
    logger = logging.getLogger(__name__)
    logger.info('Checking the status of previously stored data '
                'and comparing to the data requested to be stored in '
                'this operation.')
    valid_vars = None
    invalid_vars = []
    mass_records = mass_list_records(archive_dir)
    for var_dict in mip_approved_variables:
        stored_data_dict = get_stored_data(var_dict, mass_records)
        var_dict.update({'stored_data': stored_data_dict})
        mass_status = get_stored_state(var_dict)
        var_dict.update({'mass_status': mass_status})
        if MASS_STATUS_DICT[mass_status]['valid']:
            valid_vars += [var_dict]
        else:
            invalid_vars += [var_dict]

    for invalid_var in invalid_vars:
        err_msg = ('Unable to process {mip_table_id}/{variable_id} due to '
                   'invalid mass state: '.format(**invalid_var))
        err_msg += '{description}'.format(
            **MASS_STATUS_DICT[invalid_var['mass_status']])
        logger.critical(err_msg)

    return valid_vars, invalid_vars


def x_check_stored_status__mutmut_12(
        mip_approved_variables: List[Dict[str, str]], archive_dir: str
) -> Tuple[List[Dict[str, str]], List[Dict[str, str]]]:
    """
    Check each of the datasets to be processed what the current state stored
    data it. If it is a valid state, then retain the dataset for publication.
    If it is not valid, log a critical error and remove from the processing
    list.

    Parameters
    ----------
    mip_approved_variables: list
        A list of dictionaries, each dictionary containing all the information
        specific to one | MIP output variable| required to archive the
        relevant |output netCDF files|.

    archive_dir: str
        The path to the root archive directory in MASS for the data of the simulation.

    Returns
    -------
    : list
        A filtered list of the input mip_approved_variables dictionaries,
        with only those dictionaries where the data files to be archived
        and the files already in the archive are in a valid state
        to process the archiving operation.
    : list
        A list of dictionaries with information about the invalid variables
        this is mainly used later to determine whether the issues found
        warrant a non zero exit code.
    """
    logger = logging.getLogger(__name__)
    logger.info('Checking the status of previously stored data '
                'and comparing to the data requested to be stored in '
                'this operation.')
    valid_vars = []
    invalid_vars = None
    mass_records = mass_list_records(archive_dir)
    for var_dict in mip_approved_variables:
        stored_data_dict = get_stored_data(var_dict, mass_records)
        var_dict.update({'stored_data': stored_data_dict})
        mass_status = get_stored_state(var_dict)
        var_dict.update({'mass_status': mass_status})
        if MASS_STATUS_DICT[mass_status]['valid']:
            valid_vars += [var_dict]
        else:
            invalid_vars += [var_dict]

    for invalid_var in invalid_vars:
        err_msg = ('Unable to process {mip_table_id}/{variable_id} due to '
                   'invalid mass state: '.format(**invalid_var))
        err_msg += '{description}'.format(
            **MASS_STATUS_DICT[invalid_var['mass_status']])
        logger.critical(err_msg)

    return valid_vars, invalid_vars


def x_check_stored_status__mutmut_13(
        mip_approved_variables: List[Dict[str, str]], archive_dir: str
) -> Tuple[List[Dict[str, str]], List[Dict[str, str]]]:
    """
    Check each of the datasets to be processed what the current state stored
    data it. If it is a valid state, then retain the dataset for publication.
    If it is not valid, log a critical error and remove from the processing
    list.

    Parameters
    ----------
    mip_approved_variables: list
        A list of dictionaries, each dictionary containing all the information
        specific to one | MIP output variable| required to archive the
        relevant |output netCDF files|.

    archive_dir: str
        The path to the root archive directory in MASS for the data of the simulation.

    Returns
    -------
    : list
        A filtered list of the input mip_approved_variables dictionaries,
        with only those dictionaries where the data files to be archived
        and the files already in the archive are in a valid state
        to process the archiving operation.
    : list
        A list of dictionaries with information about the invalid variables
        this is mainly used later to determine whether the issues found
        warrant a non zero exit code.
    """
    logger = logging.getLogger(__name__)
    logger.info('Checking the status of previously stored data '
                'and comparing to the data requested to be stored in '
                'this operation.')
    valid_vars = []
    invalid_vars = []
    mass_records = None
    for var_dict in mip_approved_variables:
        stored_data_dict = get_stored_data(var_dict, mass_records)
        var_dict.update({'stored_data': stored_data_dict})
        mass_status = get_stored_state(var_dict)
        var_dict.update({'mass_status': mass_status})
        if MASS_STATUS_DICT[mass_status]['valid']:
            valid_vars += [var_dict]
        else:
            invalid_vars += [var_dict]

    for invalid_var in invalid_vars:
        err_msg = ('Unable to process {mip_table_id}/{variable_id} due to '
                   'invalid mass state: '.format(**invalid_var))
        err_msg += '{description}'.format(
            **MASS_STATUS_DICT[invalid_var['mass_status']])
        logger.critical(err_msg)

    return valid_vars, invalid_vars


def x_check_stored_status__mutmut_14(
        mip_approved_variables: List[Dict[str, str]], archive_dir: str
) -> Tuple[List[Dict[str, str]], List[Dict[str, str]]]:
    """
    Check each of the datasets to be processed what the current state stored
    data it. If it is a valid state, then retain the dataset for publication.
    If it is not valid, log a critical error and remove from the processing
    list.

    Parameters
    ----------
    mip_approved_variables: list
        A list of dictionaries, each dictionary containing all the information
        specific to one | MIP output variable| required to archive the
        relevant |output netCDF files|.

    archive_dir: str
        The path to the root archive directory in MASS for the data of the simulation.

    Returns
    -------
    : list
        A filtered list of the input mip_approved_variables dictionaries,
        with only those dictionaries where the data files to be archived
        and the files already in the archive are in a valid state
        to process the archiving operation.
    : list
        A list of dictionaries with information about the invalid variables
        this is mainly used later to determine whether the issues found
        warrant a non zero exit code.
    """
    logger = logging.getLogger(__name__)
    logger.info('Checking the status of previously stored data '
                'and comparing to the data requested to be stored in '
                'this operation.')
    valid_vars = []
    invalid_vars = []
    mass_records = mass_list_records(None)
    for var_dict in mip_approved_variables:
        stored_data_dict = get_stored_data(var_dict, mass_records)
        var_dict.update({'stored_data': stored_data_dict})
        mass_status = get_stored_state(var_dict)
        var_dict.update({'mass_status': mass_status})
        if MASS_STATUS_DICT[mass_status]['valid']:
            valid_vars += [var_dict]
        else:
            invalid_vars += [var_dict]

    for invalid_var in invalid_vars:
        err_msg = ('Unable to process {mip_table_id}/{variable_id} due to '
                   'invalid mass state: '.format(**invalid_var))
        err_msg += '{description}'.format(
            **MASS_STATUS_DICT[invalid_var['mass_status']])
        logger.critical(err_msg)

    return valid_vars, invalid_vars


def x_check_stored_status__mutmut_15(
        mip_approved_variables: List[Dict[str, str]], archive_dir: str
) -> Tuple[List[Dict[str, str]], List[Dict[str, str]]]:
    """
    Check each of the datasets to be processed what the current state stored
    data it. If it is a valid state, then retain the dataset for publication.
    If it is not valid, log a critical error and remove from the processing
    list.

    Parameters
    ----------
    mip_approved_variables: list
        A list of dictionaries, each dictionary containing all the information
        specific to one | MIP output variable| required to archive the
        relevant |output netCDF files|.

    archive_dir: str
        The path to the root archive directory in MASS for the data of the simulation.

    Returns
    -------
    : list
        A filtered list of the input mip_approved_variables dictionaries,
        with only those dictionaries where the data files to be archived
        and the files already in the archive are in a valid state
        to process the archiving operation.
    : list
        A list of dictionaries with information about the invalid variables
        this is mainly used later to determine whether the issues found
        warrant a non zero exit code.
    """
    logger = logging.getLogger(__name__)
    logger.info('Checking the status of previously stored data '
                'and comparing to the data requested to be stored in '
                'this operation.')
    valid_vars = []
    invalid_vars = []
    mass_records = mass_list_records(archive_dir)
    for var_dict in mip_approved_variables:
        stored_data_dict = None
        var_dict.update({'stored_data': stored_data_dict})
        mass_status = get_stored_state(var_dict)
        var_dict.update({'mass_status': mass_status})
        if MASS_STATUS_DICT[mass_status]['valid']:
            valid_vars += [var_dict]
        else:
            invalid_vars += [var_dict]

    for invalid_var in invalid_vars:
        err_msg = ('Unable to process {mip_table_id}/{variable_id} due to '
                   'invalid mass state: '.format(**invalid_var))
        err_msg += '{description}'.format(
            **MASS_STATUS_DICT[invalid_var['mass_status']])
        logger.critical(err_msg)

    return valid_vars, invalid_vars


def x_check_stored_status__mutmut_16(
        mip_approved_variables: List[Dict[str, str]], archive_dir: str
) -> Tuple[List[Dict[str, str]], List[Dict[str, str]]]:
    """
    Check each of the datasets to be processed what the current state stored
    data it. If it is a valid state, then retain the dataset for publication.
    If it is not valid, log a critical error and remove from the processing
    list.

    Parameters
    ----------
    mip_approved_variables: list
        A list of dictionaries, each dictionary containing all the information
        specific to one | MIP output variable| required to archive the
        relevant |output netCDF files|.

    archive_dir: str
        The path to the root archive directory in MASS for the data of the simulation.

    Returns
    -------
    : list
        A filtered list of the input mip_approved_variables dictionaries,
        with only those dictionaries where the data files to be archived
        and the files already in the archive are in a valid state
        to process the archiving operation.
    : list
        A list of dictionaries with information about the invalid variables
        this is mainly used later to determine whether the issues found
        warrant a non zero exit code.
    """
    logger = logging.getLogger(__name__)
    logger.info('Checking the status of previously stored data '
                'and comparing to the data requested to be stored in '
                'this operation.')
    valid_vars = []
    invalid_vars = []
    mass_records = mass_list_records(archive_dir)
    for var_dict in mip_approved_variables:
        stored_data_dict = get_stored_data(None, mass_records)
        var_dict.update({'stored_data': stored_data_dict})
        mass_status = get_stored_state(var_dict)
        var_dict.update({'mass_status': mass_status})
        if MASS_STATUS_DICT[mass_status]['valid']:
            valid_vars += [var_dict]
        else:
            invalid_vars += [var_dict]

    for invalid_var in invalid_vars:
        err_msg = ('Unable to process {mip_table_id}/{variable_id} due to '
                   'invalid mass state: '.format(**invalid_var))
        err_msg += '{description}'.format(
            **MASS_STATUS_DICT[invalid_var['mass_status']])
        logger.critical(err_msg)

    return valid_vars, invalid_vars


def x_check_stored_status__mutmut_17(
        mip_approved_variables: List[Dict[str, str]], archive_dir: str
) -> Tuple[List[Dict[str, str]], List[Dict[str, str]]]:
    """
    Check each of the datasets to be processed what the current state stored
    data it. If it is a valid state, then retain the dataset for publication.
    If it is not valid, log a critical error and remove from the processing
    list.

    Parameters
    ----------
    mip_approved_variables: list
        A list of dictionaries, each dictionary containing all the information
        specific to one | MIP output variable| required to archive the
        relevant |output netCDF files|.

    archive_dir: str
        The path to the root archive directory in MASS for the data of the simulation.

    Returns
    -------
    : list
        A filtered list of the input mip_approved_variables dictionaries,
        with only those dictionaries where the data files to be archived
        and the files already in the archive are in a valid state
        to process the archiving operation.
    : list
        A list of dictionaries with information about the invalid variables
        this is mainly used later to determine whether the issues found
        warrant a non zero exit code.
    """
    logger = logging.getLogger(__name__)
    logger.info('Checking the status of previously stored data '
                'and comparing to the data requested to be stored in '
                'this operation.')
    valid_vars = []
    invalid_vars = []
    mass_records = mass_list_records(archive_dir)
    for var_dict in mip_approved_variables:
        stored_data_dict = get_stored_data(var_dict, None)
        var_dict.update({'stored_data': stored_data_dict})
        mass_status = get_stored_state(var_dict)
        var_dict.update({'mass_status': mass_status})
        if MASS_STATUS_DICT[mass_status]['valid']:
            valid_vars += [var_dict]
        else:
            invalid_vars += [var_dict]

    for invalid_var in invalid_vars:
        err_msg = ('Unable to process {mip_table_id}/{variable_id} due to '
                   'invalid mass state: '.format(**invalid_var))
        err_msg += '{description}'.format(
            **MASS_STATUS_DICT[invalid_var['mass_status']])
        logger.critical(err_msg)

    return valid_vars, invalid_vars


def x_check_stored_status__mutmut_18(
        mip_approved_variables: List[Dict[str, str]], archive_dir: str
) -> Tuple[List[Dict[str, str]], List[Dict[str, str]]]:
    """
    Check each of the datasets to be processed what the current state stored
    data it. If it is a valid state, then retain the dataset for publication.
    If it is not valid, log a critical error and remove from the processing
    list.

    Parameters
    ----------
    mip_approved_variables: list
        A list of dictionaries, each dictionary containing all the information
        specific to one | MIP output variable| required to archive the
        relevant |output netCDF files|.

    archive_dir: str
        The path to the root archive directory in MASS for the data of the simulation.

    Returns
    -------
    : list
        A filtered list of the input mip_approved_variables dictionaries,
        with only those dictionaries where the data files to be archived
        and the files already in the archive are in a valid state
        to process the archiving operation.
    : list
        A list of dictionaries with information about the invalid variables
        this is mainly used later to determine whether the issues found
        warrant a non zero exit code.
    """
    logger = logging.getLogger(__name__)
    logger.info('Checking the status of previously stored data '
                'and comparing to the data requested to be stored in '
                'this operation.')
    valid_vars = []
    invalid_vars = []
    mass_records = mass_list_records(archive_dir)
    for var_dict in mip_approved_variables:
        stored_data_dict = get_stored_data(mass_records)
        var_dict.update({'stored_data': stored_data_dict})
        mass_status = get_stored_state(var_dict)
        var_dict.update({'mass_status': mass_status})
        if MASS_STATUS_DICT[mass_status]['valid']:
            valid_vars += [var_dict]
        else:
            invalid_vars += [var_dict]

    for invalid_var in invalid_vars:
        err_msg = ('Unable to process {mip_table_id}/{variable_id} due to '
                   'invalid mass state: '.format(**invalid_var))
        err_msg += '{description}'.format(
            **MASS_STATUS_DICT[invalid_var['mass_status']])
        logger.critical(err_msg)

    return valid_vars, invalid_vars


def x_check_stored_status__mutmut_19(
        mip_approved_variables: List[Dict[str, str]], archive_dir: str
) -> Tuple[List[Dict[str, str]], List[Dict[str, str]]]:
    """
    Check each of the datasets to be processed what the current state stored
    data it. If it is a valid state, then retain the dataset for publication.
    If it is not valid, log a critical error and remove from the processing
    list.

    Parameters
    ----------
    mip_approved_variables: list
        A list of dictionaries, each dictionary containing all the information
        specific to one | MIP output variable| required to archive the
        relevant |output netCDF files|.

    archive_dir: str
        The path to the root archive directory in MASS for the data of the simulation.

    Returns
    -------
    : list
        A filtered list of the input mip_approved_variables dictionaries,
        with only those dictionaries where the data files to be archived
        and the files already in the archive are in a valid state
        to process the archiving operation.
    : list
        A list of dictionaries with information about the invalid variables
        this is mainly used later to determine whether the issues found
        warrant a non zero exit code.
    """
    logger = logging.getLogger(__name__)
    logger.info('Checking the status of previously stored data '
                'and comparing to the data requested to be stored in '
                'this operation.')
    valid_vars = []
    invalid_vars = []
    mass_records = mass_list_records(archive_dir)
    for var_dict in mip_approved_variables:
        stored_data_dict = get_stored_data(var_dict, )
        var_dict.update({'stored_data': stored_data_dict})
        mass_status = get_stored_state(var_dict)
        var_dict.update({'mass_status': mass_status})
        if MASS_STATUS_DICT[mass_status]['valid']:
            valid_vars += [var_dict]
        else:
            invalid_vars += [var_dict]

    for invalid_var in invalid_vars:
        err_msg = ('Unable to process {mip_table_id}/{variable_id} due to '
                   'invalid mass state: '.format(**invalid_var))
        err_msg += '{description}'.format(
            **MASS_STATUS_DICT[invalid_var['mass_status']])
        logger.critical(err_msg)

    return valid_vars, invalid_vars


def x_check_stored_status__mutmut_20(
        mip_approved_variables: List[Dict[str, str]], archive_dir: str
) -> Tuple[List[Dict[str, str]], List[Dict[str, str]]]:
    """
    Check each of the datasets to be processed what the current state stored
    data it. If it is a valid state, then retain the dataset for publication.
    If it is not valid, log a critical error and remove from the processing
    list.

    Parameters
    ----------
    mip_approved_variables: list
        A list of dictionaries, each dictionary containing all the information
        specific to one | MIP output variable| required to archive the
        relevant |output netCDF files|.

    archive_dir: str
        The path to the root archive directory in MASS for the data of the simulation.

    Returns
    -------
    : list
        A filtered list of the input mip_approved_variables dictionaries,
        with only those dictionaries where the data files to be archived
        and the files already in the archive are in a valid state
        to process the archiving operation.
    : list
        A list of dictionaries with information about the invalid variables
        this is mainly used later to determine whether the issues found
        warrant a non zero exit code.
    """
    logger = logging.getLogger(__name__)
    logger.info('Checking the status of previously stored data '
                'and comparing to the data requested to be stored in '
                'this operation.')
    valid_vars = []
    invalid_vars = []
    mass_records = mass_list_records(archive_dir)
    for var_dict in mip_approved_variables:
        stored_data_dict = get_stored_data(var_dict, mass_records)
        var_dict.update(None)
        mass_status = get_stored_state(var_dict)
        var_dict.update({'mass_status': mass_status})
        if MASS_STATUS_DICT[mass_status]['valid']:
            valid_vars += [var_dict]
        else:
            invalid_vars += [var_dict]

    for invalid_var in invalid_vars:
        err_msg = ('Unable to process {mip_table_id}/{variable_id} due to '
                   'invalid mass state: '.format(**invalid_var))
        err_msg += '{description}'.format(
            **MASS_STATUS_DICT[invalid_var['mass_status']])
        logger.critical(err_msg)

    return valid_vars, invalid_vars


def x_check_stored_status__mutmut_21(
        mip_approved_variables: List[Dict[str, str]], archive_dir: str
) -> Tuple[List[Dict[str, str]], List[Dict[str, str]]]:
    """
    Check each of the datasets to be processed what the current state stored
    data it. If it is a valid state, then retain the dataset for publication.
    If it is not valid, log a critical error and remove from the processing
    list.

    Parameters
    ----------
    mip_approved_variables: list
        A list of dictionaries, each dictionary containing all the information
        specific to one | MIP output variable| required to archive the
        relevant |output netCDF files|.

    archive_dir: str
        The path to the root archive directory in MASS for the data of the simulation.

    Returns
    -------
    : list
        A filtered list of the input mip_approved_variables dictionaries,
        with only those dictionaries where the data files to be archived
        and the files already in the archive are in a valid state
        to process the archiving operation.
    : list
        A list of dictionaries with information about the invalid variables
        this is mainly used later to determine whether the issues found
        warrant a non zero exit code.
    """
    logger = logging.getLogger(__name__)
    logger.info('Checking the status of previously stored data '
                'and comparing to the data requested to be stored in '
                'this operation.')
    valid_vars = []
    invalid_vars = []
    mass_records = mass_list_records(archive_dir)
    for var_dict in mip_approved_variables:
        stored_data_dict = get_stored_data(var_dict, mass_records)
        var_dict.update({'XXstored_dataXX': stored_data_dict})
        mass_status = get_stored_state(var_dict)
        var_dict.update({'mass_status': mass_status})
        if MASS_STATUS_DICT[mass_status]['valid']:
            valid_vars += [var_dict]
        else:
            invalid_vars += [var_dict]

    for invalid_var in invalid_vars:
        err_msg = ('Unable to process {mip_table_id}/{variable_id} due to '
                   'invalid mass state: '.format(**invalid_var))
        err_msg += '{description}'.format(
            **MASS_STATUS_DICT[invalid_var['mass_status']])
        logger.critical(err_msg)

    return valid_vars, invalid_vars


def x_check_stored_status__mutmut_22(
        mip_approved_variables: List[Dict[str, str]], archive_dir: str
) -> Tuple[List[Dict[str, str]], List[Dict[str, str]]]:
    """
    Check each of the datasets to be processed what the current state stored
    data it. If it is a valid state, then retain the dataset for publication.
    If it is not valid, log a critical error and remove from the processing
    list.

    Parameters
    ----------
    mip_approved_variables: list
        A list of dictionaries, each dictionary containing all the information
        specific to one | MIP output variable| required to archive the
        relevant |output netCDF files|.

    archive_dir: str
        The path to the root archive directory in MASS for the data of the simulation.

    Returns
    -------
    : list
        A filtered list of the input mip_approved_variables dictionaries,
        with only those dictionaries where the data files to be archived
        and the files already in the archive are in a valid state
        to process the archiving operation.
    : list
        A list of dictionaries with information about the invalid variables
        this is mainly used later to determine whether the issues found
        warrant a non zero exit code.
    """
    logger = logging.getLogger(__name__)
    logger.info('Checking the status of previously stored data '
                'and comparing to the data requested to be stored in '
                'this operation.')
    valid_vars = []
    invalid_vars = []
    mass_records = mass_list_records(archive_dir)
    for var_dict in mip_approved_variables:
        stored_data_dict = get_stored_data(var_dict, mass_records)
        var_dict.update({'STORED_DATA': stored_data_dict})
        mass_status = get_stored_state(var_dict)
        var_dict.update({'mass_status': mass_status})
        if MASS_STATUS_DICT[mass_status]['valid']:
            valid_vars += [var_dict]
        else:
            invalid_vars += [var_dict]

    for invalid_var in invalid_vars:
        err_msg = ('Unable to process {mip_table_id}/{variable_id} due to '
                   'invalid mass state: '.format(**invalid_var))
        err_msg += '{description}'.format(
            **MASS_STATUS_DICT[invalid_var['mass_status']])
        logger.critical(err_msg)

    return valid_vars, invalid_vars


def x_check_stored_status__mutmut_23(
        mip_approved_variables: List[Dict[str, str]], archive_dir: str
) -> Tuple[List[Dict[str, str]], List[Dict[str, str]]]:
    """
    Check each of the datasets to be processed what the current state stored
    data it. If it is a valid state, then retain the dataset for publication.
    If it is not valid, log a critical error and remove from the processing
    list.

    Parameters
    ----------
    mip_approved_variables: list
        A list of dictionaries, each dictionary containing all the information
        specific to one | MIP output variable| required to archive the
        relevant |output netCDF files|.

    archive_dir: str
        The path to the root archive directory in MASS for the data of the simulation.

    Returns
    -------
    : list
        A filtered list of the input mip_approved_variables dictionaries,
        with only those dictionaries where the data files to be archived
        and the files already in the archive are in a valid state
        to process the archiving operation.
    : list
        A list of dictionaries with information about the invalid variables
        this is mainly used later to determine whether the issues found
        warrant a non zero exit code.
    """
    logger = logging.getLogger(__name__)
    logger.info('Checking the status of previously stored data '
                'and comparing to the data requested to be stored in '
                'this operation.')
    valid_vars = []
    invalid_vars = []
    mass_records = mass_list_records(archive_dir)
    for var_dict in mip_approved_variables:
        stored_data_dict = get_stored_data(var_dict, mass_records)
        var_dict.update({'stored_data': stored_data_dict})
        mass_status = None
        var_dict.update({'mass_status': mass_status})
        if MASS_STATUS_DICT[mass_status]['valid']:
            valid_vars += [var_dict]
        else:
            invalid_vars += [var_dict]

    for invalid_var in invalid_vars:
        err_msg = ('Unable to process {mip_table_id}/{variable_id} due to '
                   'invalid mass state: '.format(**invalid_var))
        err_msg += '{description}'.format(
            **MASS_STATUS_DICT[invalid_var['mass_status']])
        logger.critical(err_msg)

    return valid_vars, invalid_vars


def x_check_stored_status__mutmut_24(
        mip_approved_variables: List[Dict[str, str]], archive_dir: str
) -> Tuple[List[Dict[str, str]], List[Dict[str, str]]]:
    """
    Check each of the datasets to be processed what the current state stored
    data it. If it is a valid state, then retain the dataset for publication.
    If it is not valid, log a critical error and remove from the processing
    list.

    Parameters
    ----------
    mip_approved_variables: list
        A list of dictionaries, each dictionary containing all the information
        specific to one | MIP output variable| required to archive the
        relevant |output netCDF files|.

    archive_dir: str
        The path to the root archive directory in MASS for the data of the simulation.

    Returns
    -------
    : list
        A filtered list of the input mip_approved_variables dictionaries,
        with only those dictionaries where the data files to be archived
        and the files already in the archive are in a valid state
        to process the archiving operation.
    : list
        A list of dictionaries with information about the invalid variables
        this is mainly used later to determine whether the issues found
        warrant a non zero exit code.
    """
    logger = logging.getLogger(__name__)
    logger.info('Checking the status of previously stored data '
                'and comparing to the data requested to be stored in '
                'this operation.')
    valid_vars = []
    invalid_vars = []
    mass_records = mass_list_records(archive_dir)
    for var_dict in mip_approved_variables:
        stored_data_dict = get_stored_data(var_dict, mass_records)
        var_dict.update({'stored_data': stored_data_dict})
        mass_status = get_stored_state(None)
        var_dict.update({'mass_status': mass_status})
        if MASS_STATUS_DICT[mass_status]['valid']:
            valid_vars += [var_dict]
        else:
            invalid_vars += [var_dict]

    for invalid_var in invalid_vars:
        err_msg = ('Unable to process {mip_table_id}/{variable_id} due to '
                   'invalid mass state: '.format(**invalid_var))
        err_msg += '{description}'.format(
            **MASS_STATUS_DICT[invalid_var['mass_status']])
        logger.critical(err_msg)

    return valid_vars, invalid_vars


def x_check_stored_status__mutmut_25(
        mip_approved_variables: List[Dict[str, str]], archive_dir: str
) -> Tuple[List[Dict[str, str]], List[Dict[str, str]]]:
    """
    Check each of the datasets to be processed what the current state stored
    data it. If it is a valid state, then retain the dataset for publication.
    If it is not valid, log a critical error and remove from the processing
    list.

    Parameters
    ----------
    mip_approved_variables: list
        A list of dictionaries, each dictionary containing all the information
        specific to one | MIP output variable| required to archive the
        relevant |output netCDF files|.

    archive_dir: str
        The path to the root archive directory in MASS for the data of the simulation.

    Returns
    -------
    : list
        A filtered list of the input mip_approved_variables dictionaries,
        with only those dictionaries where the data files to be archived
        and the files already in the archive are in a valid state
        to process the archiving operation.
    : list
        A list of dictionaries with information about the invalid variables
        this is mainly used later to determine whether the issues found
        warrant a non zero exit code.
    """
    logger = logging.getLogger(__name__)
    logger.info('Checking the status of previously stored data '
                'and comparing to the data requested to be stored in '
                'this operation.')
    valid_vars = []
    invalid_vars = []
    mass_records = mass_list_records(archive_dir)
    for var_dict in mip_approved_variables:
        stored_data_dict = get_stored_data(var_dict, mass_records)
        var_dict.update({'stored_data': stored_data_dict})
        mass_status = get_stored_state(var_dict)
        var_dict.update(None)
        if MASS_STATUS_DICT[mass_status]['valid']:
            valid_vars += [var_dict]
        else:
            invalid_vars += [var_dict]

    for invalid_var in invalid_vars:
        err_msg = ('Unable to process {mip_table_id}/{variable_id} due to '
                   'invalid mass state: '.format(**invalid_var))
        err_msg += '{description}'.format(
            **MASS_STATUS_DICT[invalid_var['mass_status']])
        logger.critical(err_msg)

    return valid_vars, invalid_vars


def x_check_stored_status__mutmut_26(
        mip_approved_variables: List[Dict[str, str]], archive_dir: str
) -> Tuple[List[Dict[str, str]], List[Dict[str, str]]]:
    """
    Check each of the datasets to be processed what the current state stored
    data it. If it is a valid state, then retain the dataset for publication.
    If it is not valid, log a critical error and remove from the processing
    list.

    Parameters
    ----------
    mip_approved_variables: list
        A list of dictionaries, each dictionary containing all the information
        specific to one | MIP output variable| required to archive the
        relevant |output netCDF files|.

    archive_dir: str
        The path to the root archive directory in MASS for the data of the simulation.

    Returns
    -------
    : list
        A filtered list of the input mip_approved_variables dictionaries,
        with only those dictionaries where the data files to be archived
        and the files already in the archive are in a valid state
        to process the archiving operation.
    : list
        A list of dictionaries with information about the invalid variables
        this is mainly used later to determine whether the issues found
        warrant a non zero exit code.
    """
    logger = logging.getLogger(__name__)
    logger.info('Checking the status of previously stored data '
                'and comparing to the data requested to be stored in '
                'this operation.')
    valid_vars = []
    invalid_vars = []
    mass_records = mass_list_records(archive_dir)
    for var_dict in mip_approved_variables:
        stored_data_dict = get_stored_data(var_dict, mass_records)
        var_dict.update({'stored_data': stored_data_dict})
        mass_status = get_stored_state(var_dict)
        var_dict.update({'XXmass_statusXX': mass_status})
        if MASS_STATUS_DICT[mass_status]['valid']:
            valid_vars += [var_dict]
        else:
            invalid_vars += [var_dict]

    for invalid_var in invalid_vars:
        err_msg = ('Unable to process {mip_table_id}/{variable_id} due to '
                   'invalid mass state: '.format(**invalid_var))
        err_msg += '{description}'.format(
            **MASS_STATUS_DICT[invalid_var['mass_status']])
        logger.critical(err_msg)

    return valid_vars, invalid_vars


def x_check_stored_status__mutmut_27(
        mip_approved_variables: List[Dict[str, str]], archive_dir: str
) -> Tuple[List[Dict[str, str]], List[Dict[str, str]]]:
    """
    Check each of the datasets to be processed what the current state stored
    data it. If it is a valid state, then retain the dataset for publication.
    If it is not valid, log a critical error and remove from the processing
    list.

    Parameters
    ----------
    mip_approved_variables: list
        A list of dictionaries, each dictionary containing all the information
        specific to one | MIP output variable| required to archive the
        relevant |output netCDF files|.

    archive_dir: str
        The path to the root archive directory in MASS for the data of the simulation.

    Returns
    -------
    : list
        A filtered list of the input mip_approved_variables dictionaries,
        with only those dictionaries where the data files to be archived
        and the files already in the archive are in a valid state
        to process the archiving operation.
    : list
        A list of dictionaries with information about the invalid variables
        this is mainly used later to determine whether the issues found
        warrant a non zero exit code.
    """
    logger = logging.getLogger(__name__)
    logger.info('Checking the status of previously stored data '
                'and comparing to the data requested to be stored in '
                'this operation.')
    valid_vars = []
    invalid_vars = []
    mass_records = mass_list_records(archive_dir)
    for var_dict in mip_approved_variables:
        stored_data_dict = get_stored_data(var_dict, mass_records)
        var_dict.update({'stored_data': stored_data_dict})
        mass_status = get_stored_state(var_dict)
        var_dict.update({'MASS_STATUS': mass_status})
        if MASS_STATUS_DICT[mass_status]['valid']:
            valid_vars += [var_dict]
        else:
            invalid_vars += [var_dict]

    for invalid_var in invalid_vars:
        err_msg = ('Unable to process {mip_table_id}/{variable_id} due to '
                   'invalid mass state: '.format(**invalid_var))
        err_msg += '{description}'.format(
            **MASS_STATUS_DICT[invalid_var['mass_status']])
        logger.critical(err_msg)

    return valid_vars, invalid_vars


def x_check_stored_status__mutmut_28(
        mip_approved_variables: List[Dict[str, str]], archive_dir: str
) -> Tuple[List[Dict[str, str]], List[Dict[str, str]]]:
    """
    Check each of the datasets to be processed what the current state stored
    data it. If it is a valid state, then retain the dataset for publication.
    If it is not valid, log a critical error and remove from the processing
    list.

    Parameters
    ----------
    mip_approved_variables: list
        A list of dictionaries, each dictionary containing all the information
        specific to one | MIP output variable| required to archive the
        relevant |output netCDF files|.

    archive_dir: str
        The path to the root archive directory in MASS for the data of the simulation.

    Returns
    -------
    : list
        A filtered list of the input mip_approved_variables dictionaries,
        with only those dictionaries where the data files to be archived
        and the files already in the archive are in a valid state
        to process the archiving operation.
    : list
        A list of dictionaries with information about the invalid variables
        this is mainly used later to determine whether the issues found
        warrant a non zero exit code.
    """
    logger = logging.getLogger(__name__)
    logger.info('Checking the status of previously stored data '
                'and comparing to the data requested to be stored in '
                'this operation.')
    valid_vars = []
    invalid_vars = []
    mass_records = mass_list_records(archive_dir)
    for var_dict in mip_approved_variables:
        stored_data_dict = get_stored_data(var_dict, mass_records)
        var_dict.update({'stored_data': stored_data_dict})
        mass_status = get_stored_state(var_dict)
        var_dict.update({'mass_status': mass_status})
        if MASS_STATUS_DICT[mass_status]['XXvalidXX']:
            valid_vars += [var_dict]
        else:
            invalid_vars += [var_dict]

    for invalid_var in invalid_vars:
        err_msg = ('Unable to process {mip_table_id}/{variable_id} due to '
                   'invalid mass state: '.format(**invalid_var))
        err_msg += '{description}'.format(
            **MASS_STATUS_DICT[invalid_var['mass_status']])
        logger.critical(err_msg)

    return valid_vars, invalid_vars


def x_check_stored_status__mutmut_29(
        mip_approved_variables: List[Dict[str, str]], archive_dir: str
) -> Tuple[List[Dict[str, str]], List[Dict[str, str]]]:
    """
    Check each of the datasets to be processed what the current state stored
    data it. If it is a valid state, then retain the dataset for publication.
    If it is not valid, log a critical error and remove from the processing
    list.

    Parameters
    ----------
    mip_approved_variables: list
        A list of dictionaries, each dictionary containing all the information
        specific to one | MIP output variable| required to archive the
        relevant |output netCDF files|.

    archive_dir: str
        The path to the root archive directory in MASS for the data of the simulation.

    Returns
    -------
    : list
        A filtered list of the input mip_approved_variables dictionaries,
        with only those dictionaries where the data files to be archived
        and the files already in the archive are in a valid state
        to process the archiving operation.
    : list
        A list of dictionaries with information about the invalid variables
        this is mainly used later to determine whether the issues found
        warrant a non zero exit code.
    """
    logger = logging.getLogger(__name__)
    logger.info('Checking the status of previously stored data '
                'and comparing to the data requested to be stored in '
                'this operation.')
    valid_vars = []
    invalid_vars = []
    mass_records = mass_list_records(archive_dir)
    for var_dict in mip_approved_variables:
        stored_data_dict = get_stored_data(var_dict, mass_records)
        var_dict.update({'stored_data': stored_data_dict})
        mass_status = get_stored_state(var_dict)
        var_dict.update({'mass_status': mass_status})
        if MASS_STATUS_DICT[mass_status]['VALID']:
            valid_vars += [var_dict]
        else:
            invalid_vars += [var_dict]

    for invalid_var in invalid_vars:
        err_msg = ('Unable to process {mip_table_id}/{variable_id} due to '
                   'invalid mass state: '.format(**invalid_var))
        err_msg += '{description}'.format(
            **MASS_STATUS_DICT[invalid_var['mass_status']])
        logger.critical(err_msg)

    return valid_vars, invalid_vars


def x_check_stored_status__mutmut_30(
        mip_approved_variables: List[Dict[str, str]], archive_dir: str
) -> Tuple[List[Dict[str, str]], List[Dict[str, str]]]:
    """
    Check each of the datasets to be processed what the current state stored
    data it. If it is a valid state, then retain the dataset for publication.
    If it is not valid, log a critical error and remove from the processing
    list.

    Parameters
    ----------
    mip_approved_variables: list
        A list of dictionaries, each dictionary containing all the information
        specific to one | MIP output variable| required to archive the
        relevant |output netCDF files|.

    archive_dir: str
        The path to the root archive directory in MASS for the data of the simulation.

    Returns
    -------
    : list
        A filtered list of the input mip_approved_variables dictionaries,
        with only those dictionaries where the data files to be archived
        and the files already in the archive are in a valid state
        to process the archiving operation.
    : list
        A list of dictionaries with information about the invalid variables
        this is mainly used later to determine whether the issues found
        warrant a non zero exit code.
    """
    logger = logging.getLogger(__name__)
    logger.info('Checking the status of previously stored data '
                'and comparing to the data requested to be stored in '
                'this operation.')
    valid_vars = []
    invalid_vars = []
    mass_records = mass_list_records(archive_dir)
    for var_dict in mip_approved_variables:
        stored_data_dict = get_stored_data(var_dict, mass_records)
        var_dict.update({'stored_data': stored_data_dict})
        mass_status = get_stored_state(var_dict)
        var_dict.update({'mass_status': mass_status})
        if MASS_STATUS_DICT[mass_status]['valid']:
            valid_vars = [var_dict]
        else:
            invalid_vars += [var_dict]

    for invalid_var in invalid_vars:
        err_msg = ('Unable to process {mip_table_id}/{variable_id} due to '
                   'invalid mass state: '.format(**invalid_var))
        err_msg += '{description}'.format(
            **MASS_STATUS_DICT[invalid_var['mass_status']])
        logger.critical(err_msg)

    return valid_vars, invalid_vars


def x_check_stored_status__mutmut_31(
        mip_approved_variables: List[Dict[str, str]], archive_dir: str
) -> Tuple[List[Dict[str, str]], List[Dict[str, str]]]:
    """
    Check each of the datasets to be processed what the current state stored
    data it. If it is a valid state, then retain the dataset for publication.
    If it is not valid, log a critical error and remove from the processing
    list.

    Parameters
    ----------
    mip_approved_variables: list
        A list of dictionaries, each dictionary containing all the information
        specific to one | MIP output variable| required to archive the
        relevant |output netCDF files|.

    archive_dir: str
        The path to the root archive directory in MASS for the data of the simulation.

    Returns
    -------
    : list
        A filtered list of the input mip_approved_variables dictionaries,
        with only those dictionaries where the data files to be archived
        and the files already in the archive are in a valid state
        to process the archiving operation.
    : list
        A list of dictionaries with information about the invalid variables
        this is mainly used later to determine whether the issues found
        warrant a non zero exit code.
    """
    logger = logging.getLogger(__name__)
    logger.info('Checking the status of previously stored data '
                'and comparing to the data requested to be stored in '
                'this operation.')
    valid_vars = []
    invalid_vars = []
    mass_records = mass_list_records(archive_dir)
    for var_dict in mip_approved_variables:
        stored_data_dict = get_stored_data(var_dict, mass_records)
        var_dict.update({'stored_data': stored_data_dict})
        mass_status = get_stored_state(var_dict)
        var_dict.update({'mass_status': mass_status})
        if MASS_STATUS_DICT[mass_status]['valid']:
            valid_vars -= [var_dict]
        else:
            invalid_vars += [var_dict]

    for invalid_var in invalid_vars:
        err_msg = ('Unable to process {mip_table_id}/{variable_id} due to '
                   'invalid mass state: '.format(**invalid_var))
        err_msg += '{description}'.format(
            **MASS_STATUS_DICT[invalid_var['mass_status']])
        logger.critical(err_msg)

    return valid_vars, invalid_vars


def x_check_stored_status__mutmut_32(
        mip_approved_variables: List[Dict[str, str]], archive_dir: str
) -> Tuple[List[Dict[str, str]], List[Dict[str, str]]]:
    """
    Check each of the datasets to be processed what the current state stored
    data it. If it is a valid state, then retain the dataset for publication.
    If it is not valid, log a critical error and remove from the processing
    list.

    Parameters
    ----------
    mip_approved_variables: list
        A list of dictionaries, each dictionary containing all the information
        specific to one | MIP output variable| required to archive the
        relevant |output netCDF files|.

    archive_dir: str
        The path to the root archive directory in MASS for the data of the simulation.

    Returns
    -------
    : list
        A filtered list of the input mip_approved_variables dictionaries,
        with only those dictionaries where the data files to be archived
        and the files already in the archive are in a valid state
        to process the archiving operation.
    : list
        A list of dictionaries with information about the invalid variables
        this is mainly used later to determine whether the issues found
        warrant a non zero exit code.
    """
    logger = logging.getLogger(__name__)
    logger.info('Checking the status of previously stored data '
                'and comparing to the data requested to be stored in '
                'this operation.')
    valid_vars = []
    invalid_vars = []
    mass_records = mass_list_records(archive_dir)
    for var_dict in mip_approved_variables:
        stored_data_dict = get_stored_data(var_dict, mass_records)
        var_dict.update({'stored_data': stored_data_dict})
        mass_status = get_stored_state(var_dict)
        var_dict.update({'mass_status': mass_status})
        if MASS_STATUS_DICT[mass_status]['valid']:
            valid_vars += [var_dict]
        else:
            invalid_vars = [var_dict]

    for invalid_var in invalid_vars:
        err_msg = ('Unable to process {mip_table_id}/{variable_id} due to '
                   'invalid mass state: '.format(**invalid_var))
        err_msg += '{description}'.format(
            **MASS_STATUS_DICT[invalid_var['mass_status']])
        logger.critical(err_msg)

    return valid_vars, invalid_vars


def x_check_stored_status__mutmut_33(
        mip_approved_variables: List[Dict[str, str]], archive_dir: str
) -> Tuple[List[Dict[str, str]], List[Dict[str, str]]]:
    """
    Check each of the datasets to be processed what the current state stored
    data it. If it is a valid state, then retain the dataset for publication.
    If it is not valid, log a critical error and remove from the processing
    list.

    Parameters
    ----------
    mip_approved_variables: list
        A list of dictionaries, each dictionary containing all the information
        specific to one | MIP output variable| required to archive the
        relevant |output netCDF files|.

    archive_dir: str
        The path to the root archive directory in MASS for the data of the simulation.

    Returns
    -------
    : list
        A filtered list of the input mip_approved_variables dictionaries,
        with only those dictionaries where the data files to be archived
        and the files already in the archive are in a valid state
        to process the archiving operation.
    : list
        A list of dictionaries with information about the invalid variables
        this is mainly used later to determine whether the issues found
        warrant a non zero exit code.
    """
    logger = logging.getLogger(__name__)
    logger.info('Checking the status of previously stored data '
                'and comparing to the data requested to be stored in '
                'this operation.')
    valid_vars = []
    invalid_vars = []
    mass_records = mass_list_records(archive_dir)
    for var_dict in mip_approved_variables:
        stored_data_dict = get_stored_data(var_dict, mass_records)
        var_dict.update({'stored_data': stored_data_dict})
        mass_status = get_stored_state(var_dict)
        var_dict.update({'mass_status': mass_status})
        if MASS_STATUS_DICT[mass_status]['valid']:
            valid_vars += [var_dict]
        else:
            invalid_vars -= [var_dict]

    for invalid_var in invalid_vars:
        err_msg = ('Unable to process {mip_table_id}/{variable_id} due to '
                   'invalid mass state: '.format(**invalid_var))
        err_msg += '{description}'.format(
            **MASS_STATUS_DICT[invalid_var['mass_status']])
        logger.critical(err_msg)

    return valid_vars, invalid_vars


def x_check_stored_status__mutmut_34(
        mip_approved_variables: List[Dict[str, str]], archive_dir: str
) -> Tuple[List[Dict[str, str]], List[Dict[str, str]]]:
    """
    Check each of the datasets to be processed what the current state stored
    data it. If it is a valid state, then retain the dataset for publication.
    If it is not valid, log a critical error and remove from the processing
    list.

    Parameters
    ----------
    mip_approved_variables: list
        A list of dictionaries, each dictionary containing all the information
        specific to one | MIP output variable| required to archive the
        relevant |output netCDF files|.

    archive_dir: str
        The path to the root archive directory in MASS for the data of the simulation.

    Returns
    -------
    : list
        A filtered list of the input mip_approved_variables dictionaries,
        with only those dictionaries where the data files to be archived
        and the files already in the archive are in a valid state
        to process the archiving operation.
    : list
        A list of dictionaries with information about the invalid variables
        this is mainly used later to determine whether the issues found
        warrant a non zero exit code.
    """
    logger = logging.getLogger(__name__)
    logger.info('Checking the status of previously stored data '
                'and comparing to the data requested to be stored in '
                'this operation.')
    valid_vars = []
    invalid_vars = []
    mass_records = mass_list_records(archive_dir)
    for var_dict in mip_approved_variables:
        stored_data_dict = get_stored_data(var_dict, mass_records)
        var_dict.update({'stored_data': stored_data_dict})
        mass_status = get_stored_state(var_dict)
        var_dict.update({'mass_status': mass_status})
        if MASS_STATUS_DICT[mass_status]['valid']:
            valid_vars += [var_dict]
        else:
            invalid_vars += [var_dict]

    for invalid_var in invalid_vars:
        err_msg = None
        err_msg += '{description}'.format(
            **MASS_STATUS_DICT[invalid_var['mass_status']])
        logger.critical(err_msg)

    return valid_vars, invalid_vars


def x_check_stored_status__mutmut_35(
        mip_approved_variables: List[Dict[str, str]], archive_dir: str
) -> Tuple[List[Dict[str, str]], List[Dict[str, str]]]:
    """
    Check each of the datasets to be processed what the current state stored
    data it. If it is a valid state, then retain the dataset for publication.
    If it is not valid, log a critical error and remove from the processing
    list.

    Parameters
    ----------
    mip_approved_variables: list
        A list of dictionaries, each dictionary containing all the information
        specific to one | MIP output variable| required to archive the
        relevant |output netCDF files|.

    archive_dir: str
        The path to the root archive directory in MASS for the data of the simulation.

    Returns
    -------
    : list
        A filtered list of the input mip_approved_variables dictionaries,
        with only those dictionaries where the data files to be archived
        and the files already in the archive are in a valid state
        to process the archiving operation.
    : list
        A list of dictionaries with information about the invalid variables
        this is mainly used later to determine whether the issues found
        warrant a non zero exit code.
    """
    logger = logging.getLogger(__name__)
    logger.info('Checking the status of previously stored data '
                'and comparing to the data requested to be stored in '
                'this operation.')
    valid_vars = []
    invalid_vars = []
    mass_records = mass_list_records(archive_dir)
    for var_dict in mip_approved_variables:
        stored_data_dict = get_stored_data(var_dict, mass_records)
        var_dict.update({'stored_data': stored_data_dict})
        mass_status = get_stored_state(var_dict)
        var_dict.update({'mass_status': mass_status})
        if MASS_STATUS_DICT[mass_status]['valid']:
            valid_vars += [var_dict]
        else:
            invalid_vars += [var_dict]

    for invalid_var in invalid_vars:
        err_msg = ('XXUnable to process {mip_table_id}/{variable_id} due to XX'
                   'invalid mass state: '.format(**invalid_var))
        err_msg += '{description}'.format(
            **MASS_STATUS_DICT[invalid_var['mass_status']])
        logger.critical(err_msg)

    return valid_vars, invalid_vars


def x_check_stored_status__mutmut_36(
        mip_approved_variables: List[Dict[str, str]], archive_dir: str
) -> Tuple[List[Dict[str, str]], List[Dict[str, str]]]:
    """
    Check each of the datasets to be processed what the current state stored
    data it. If it is a valid state, then retain the dataset for publication.
    If it is not valid, log a critical error and remove from the processing
    list.

    Parameters
    ----------
    mip_approved_variables: list
        A list of dictionaries, each dictionary containing all the information
        specific to one | MIP output variable| required to archive the
        relevant |output netCDF files|.

    archive_dir: str
        The path to the root archive directory in MASS for the data of the simulation.

    Returns
    -------
    : list
        A filtered list of the input mip_approved_variables dictionaries,
        with only those dictionaries where the data files to be archived
        and the files already in the archive are in a valid state
        to process the archiving operation.
    : list
        A list of dictionaries with information about the invalid variables
        this is mainly used later to determine whether the issues found
        warrant a non zero exit code.
    """
    logger = logging.getLogger(__name__)
    logger.info('Checking the status of previously stored data '
                'and comparing to the data requested to be stored in '
                'this operation.')
    valid_vars = []
    invalid_vars = []
    mass_records = mass_list_records(archive_dir)
    for var_dict in mip_approved_variables:
        stored_data_dict = get_stored_data(var_dict, mass_records)
        var_dict.update({'stored_data': stored_data_dict})
        mass_status = get_stored_state(var_dict)
        var_dict.update({'mass_status': mass_status})
        if MASS_STATUS_DICT[mass_status]['valid']:
            valid_vars += [var_dict]
        else:
            invalid_vars += [var_dict]

    for invalid_var in invalid_vars:
        err_msg = ('unable to process {mip_table_id}/{variable_id} due to '
                   'invalid mass state: '.format(**invalid_var))
        err_msg += '{description}'.format(
            **MASS_STATUS_DICT[invalid_var['mass_status']])
        logger.critical(err_msg)

    return valid_vars, invalid_vars


def x_check_stored_status__mutmut_37(
        mip_approved_variables: List[Dict[str, str]], archive_dir: str
) -> Tuple[List[Dict[str, str]], List[Dict[str, str]]]:
    """
    Check each of the datasets to be processed what the current state stored
    data it. If it is a valid state, then retain the dataset for publication.
    If it is not valid, log a critical error and remove from the processing
    list.

    Parameters
    ----------
    mip_approved_variables: list
        A list of dictionaries, each dictionary containing all the information
        specific to one | MIP output variable| required to archive the
        relevant |output netCDF files|.

    archive_dir: str
        The path to the root archive directory in MASS for the data of the simulation.

    Returns
    -------
    : list
        A filtered list of the input mip_approved_variables dictionaries,
        with only those dictionaries where the data files to be archived
        and the files already in the archive are in a valid state
        to process the archiving operation.
    : list
        A list of dictionaries with information about the invalid variables
        this is mainly used later to determine whether the issues found
        warrant a non zero exit code.
    """
    logger = logging.getLogger(__name__)
    logger.info('Checking the status of previously stored data '
                'and comparing to the data requested to be stored in '
                'this operation.')
    valid_vars = []
    invalid_vars = []
    mass_records = mass_list_records(archive_dir)
    for var_dict in mip_approved_variables:
        stored_data_dict = get_stored_data(var_dict, mass_records)
        var_dict.update({'stored_data': stored_data_dict})
        mass_status = get_stored_state(var_dict)
        var_dict.update({'mass_status': mass_status})
        if MASS_STATUS_DICT[mass_status]['valid']:
            valid_vars += [var_dict]
        else:
            invalid_vars += [var_dict]

    for invalid_var in invalid_vars:
        err_msg = ('UNABLE TO PROCESS {MIP_TABLE_ID}/{VARIABLE_ID} DUE TO '
                   'invalid mass state: '.format(**invalid_var))
        err_msg += '{description}'.format(
            **MASS_STATUS_DICT[invalid_var['mass_status']])
        logger.critical(err_msg)

    return valid_vars, invalid_vars


def x_check_stored_status__mutmut_38(
        mip_approved_variables: List[Dict[str, str]], archive_dir: str
) -> Tuple[List[Dict[str, str]], List[Dict[str, str]]]:
    """
    Check each of the datasets to be processed what the current state stored
    data it. If it is a valid state, then retain the dataset for publication.
    If it is not valid, log a critical error and remove from the processing
    list.

    Parameters
    ----------
    mip_approved_variables: list
        A list of dictionaries, each dictionary containing all the information
        specific to one | MIP output variable| required to archive the
        relevant |output netCDF files|.

    archive_dir: str
        The path to the root archive directory in MASS for the data of the simulation.

    Returns
    -------
    : list
        A filtered list of the input mip_approved_variables dictionaries,
        with only those dictionaries where the data files to be archived
        and the files already in the archive are in a valid state
        to process the archiving operation.
    : list
        A list of dictionaries with information about the invalid variables
        this is mainly used later to determine whether the issues found
        warrant a non zero exit code.
    """
    logger = logging.getLogger(__name__)
    logger.info('Checking the status of previously stored data '
                'and comparing to the data requested to be stored in '
                'this operation.')
    valid_vars = []
    invalid_vars = []
    mass_records = mass_list_records(archive_dir)
    for var_dict in mip_approved_variables:
        stored_data_dict = get_stored_data(var_dict, mass_records)
        var_dict.update({'stored_data': stored_data_dict})
        mass_status = get_stored_state(var_dict)
        var_dict.update({'mass_status': mass_status})
        if MASS_STATUS_DICT[mass_status]['valid']:
            valid_vars += [var_dict]
        else:
            invalid_vars += [var_dict]

    for invalid_var in invalid_vars:
        err_msg = ('Unable to process {mip_table_id}/{variable_id} due to '
                   'XXinvalid mass state: XX'.format(**invalid_var))
        err_msg += '{description}'.format(
            **MASS_STATUS_DICT[invalid_var['mass_status']])
        logger.critical(err_msg)

    return valid_vars, invalid_vars


def x_check_stored_status__mutmut_39(
        mip_approved_variables: List[Dict[str, str]], archive_dir: str
) -> Tuple[List[Dict[str, str]], List[Dict[str, str]]]:
    """
    Check each of the datasets to be processed what the current state stored
    data it. If it is a valid state, then retain the dataset for publication.
    If it is not valid, log a critical error and remove from the processing
    list.

    Parameters
    ----------
    mip_approved_variables: list
        A list of dictionaries, each dictionary containing all the information
        specific to one | MIP output variable| required to archive the
        relevant |output netCDF files|.

    archive_dir: str
        The path to the root archive directory in MASS for the data of the simulation.

    Returns
    -------
    : list
        A filtered list of the input mip_approved_variables dictionaries,
        with only those dictionaries where the data files to be archived
        and the files already in the archive are in a valid state
        to process the archiving operation.
    : list
        A list of dictionaries with information about the invalid variables
        this is mainly used later to determine whether the issues found
        warrant a non zero exit code.
    """
    logger = logging.getLogger(__name__)
    logger.info('Checking the status of previously stored data '
                'and comparing to the data requested to be stored in '
                'this operation.')
    valid_vars = []
    invalid_vars = []
    mass_records = mass_list_records(archive_dir)
    for var_dict in mip_approved_variables:
        stored_data_dict = get_stored_data(var_dict, mass_records)
        var_dict.update({'stored_data': stored_data_dict})
        mass_status = get_stored_state(var_dict)
        var_dict.update({'mass_status': mass_status})
        if MASS_STATUS_DICT[mass_status]['valid']:
            valid_vars += [var_dict]
        else:
            invalid_vars += [var_dict]

    for invalid_var in invalid_vars:
        err_msg = ('Unable to process {mip_table_id}/{variable_id} due to '
                   'INVALID MASS STATE: '.format(**invalid_var))
        err_msg += '{description}'.format(
            **MASS_STATUS_DICT[invalid_var['mass_status']])
        logger.critical(err_msg)

    return valid_vars, invalid_vars


def x_check_stored_status__mutmut_40(
        mip_approved_variables: List[Dict[str, str]], archive_dir: str
) -> Tuple[List[Dict[str, str]], List[Dict[str, str]]]:
    """
    Check each of the datasets to be processed what the current state stored
    data it. If it is a valid state, then retain the dataset for publication.
    If it is not valid, log a critical error and remove from the processing
    list.

    Parameters
    ----------
    mip_approved_variables: list
        A list of dictionaries, each dictionary containing all the information
        specific to one | MIP output variable| required to archive the
        relevant |output netCDF files|.

    archive_dir: str
        The path to the root archive directory in MASS for the data of the simulation.

    Returns
    -------
    : list
        A filtered list of the input mip_approved_variables dictionaries,
        with only those dictionaries where the data files to be archived
        and the files already in the archive are in a valid state
        to process the archiving operation.
    : list
        A list of dictionaries with information about the invalid variables
        this is mainly used later to determine whether the issues found
        warrant a non zero exit code.
    """
    logger = logging.getLogger(__name__)
    logger.info('Checking the status of previously stored data '
                'and comparing to the data requested to be stored in '
                'this operation.')
    valid_vars = []
    invalid_vars = []
    mass_records = mass_list_records(archive_dir)
    for var_dict in mip_approved_variables:
        stored_data_dict = get_stored_data(var_dict, mass_records)
        var_dict.update({'stored_data': stored_data_dict})
        mass_status = get_stored_state(var_dict)
        var_dict.update({'mass_status': mass_status})
        if MASS_STATUS_DICT[mass_status]['valid']:
            valid_vars += [var_dict]
        else:
            invalid_vars += [var_dict]

    for invalid_var in invalid_vars:
        err_msg = ('Unable to process {mip_table_id}/{variable_id} due to '
                   'invalid mass state: '.format(**invalid_var))
        err_msg = '{description}'.format(
            **MASS_STATUS_DICT[invalid_var['mass_status']])
        logger.critical(err_msg)

    return valid_vars, invalid_vars


def x_check_stored_status__mutmut_41(
        mip_approved_variables: List[Dict[str, str]], archive_dir: str
) -> Tuple[List[Dict[str, str]], List[Dict[str, str]]]:
    """
    Check each of the datasets to be processed what the current state stored
    data it. If it is a valid state, then retain the dataset for publication.
    If it is not valid, log a critical error and remove from the processing
    list.

    Parameters
    ----------
    mip_approved_variables: list
        A list of dictionaries, each dictionary containing all the information
        specific to one | MIP output variable| required to archive the
        relevant |output netCDF files|.

    archive_dir: str
        The path to the root archive directory in MASS for the data of the simulation.

    Returns
    -------
    : list
        A filtered list of the input mip_approved_variables dictionaries,
        with only those dictionaries where the data files to be archived
        and the files already in the archive are in a valid state
        to process the archiving operation.
    : list
        A list of dictionaries with information about the invalid variables
        this is mainly used later to determine whether the issues found
        warrant a non zero exit code.
    """
    logger = logging.getLogger(__name__)
    logger.info('Checking the status of previously stored data '
                'and comparing to the data requested to be stored in '
                'this operation.')
    valid_vars = []
    invalid_vars = []
    mass_records = mass_list_records(archive_dir)
    for var_dict in mip_approved_variables:
        stored_data_dict = get_stored_data(var_dict, mass_records)
        var_dict.update({'stored_data': stored_data_dict})
        mass_status = get_stored_state(var_dict)
        var_dict.update({'mass_status': mass_status})
        if MASS_STATUS_DICT[mass_status]['valid']:
            valid_vars += [var_dict]
        else:
            invalid_vars += [var_dict]

    for invalid_var in invalid_vars:
        err_msg = ('Unable to process {mip_table_id}/{variable_id} due to '
                   'invalid mass state: '.format(**invalid_var))
        err_msg -= '{description}'.format(
            **MASS_STATUS_DICT[invalid_var['mass_status']])
        logger.critical(err_msg)

    return valid_vars, invalid_vars


def x_check_stored_status__mutmut_42(
        mip_approved_variables: List[Dict[str, str]], archive_dir: str
) -> Tuple[List[Dict[str, str]], List[Dict[str, str]]]:
    """
    Check each of the datasets to be processed what the current state stored
    data it. If it is a valid state, then retain the dataset for publication.
    If it is not valid, log a critical error and remove from the processing
    list.

    Parameters
    ----------
    mip_approved_variables: list
        A list of dictionaries, each dictionary containing all the information
        specific to one | MIP output variable| required to archive the
        relevant |output netCDF files|.

    archive_dir: str
        The path to the root archive directory in MASS for the data of the simulation.

    Returns
    -------
    : list
        A filtered list of the input mip_approved_variables dictionaries,
        with only those dictionaries where the data files to be archived
        and the files already in the archive are in a valid state
        to process the archiving operation.
    : list
        A list of dictionaries with information about the invalid variables
        this is mainly used later to determine whether the issues found
        warrant a non zero exit code.
    """
    logger = logging.getLogger(__name__)
    logger.info('Checking the status of previously stored data '
                'and comparing to the data requested to be stored in '
                'this operation.')
    valid_vars = []
    invalid_vars = []
    mass_records = mass_list_records(archive_dir)
    for var_dict in mip_approved_variables:
        stored_data_dict = get_stored_data(var_dict, mass_records)
        var_dict.update({'stored_data': stored_data_dict})
        mass_status = get_stored_state(var_dict)
        var_dict.update({'mass_status': mass_status})
        if MASS_STATUS_DICT[mass_status]['valid']:
            valid_vars += [var_dict]
        else:
            invalid_vars += [var_dict]

    for invalid_var in invalid_vars:
        err_msg = ('Unable to process {mip_table_id}/{variable_id} due to '
                   'invalid mass state: '.format(**invalid_var))
        err_msg += 'XX{description}XX'.format(
            **MASS_STATUS_DICT[invalid_var['mass_status']])
        logger.critical(err_msg)

    return valid_vars, invalid_vars


def x_check_stored_status__mutmut_43(
        mip_approved_variables: List[Dict[str, str]], archive_dir: str
) -> Tuple[List[Dict[str, str]], List[Dict[str, str]]]:
    """
    Check each of the datasets to be processed what the current state stored
    data it. If it is a valid state, then retain the dataset for publication.
    If it is not valid, log a critical error and remove from the processing
    list.

    Parameters
    ----------
    mip_approved_variables: list
        A list of dictionaries, each dictionary containing all the information
        specific to one | MIP output variable| required to archive the
        relevant |output netCDF files|.

    archive_dir: str
        The path to the root archive directory in MASS for the data of the simulation.

    Returns
    -------
    : list
        A filtered list of the input mip_approved_variables dictionaries,
        with only those dictionaries where the data files to be archived
        and the files already in the archive are in a valid state
        to process the archiving operation.
    : list
        A list of dictionaries with information about the invalid variables
        this is mainly used later to determine whether the issues found
        warrant a non zero exit code.
    """
    logger = logging.getLogger(__name__)
    logger.info('Checking the status of previously stored data '
                'and comparing to the data requested to be stored in '
                'this operation.')
    valid_vars = []
    invalid_vars = []
    mass_records = mass_list_records(archive_dir)
    for var_dict in mip_approved_variables:
        stored_data_dict = get_stored_data(var_dict, mass_records)
        var_dict.update({'stored_data': stored_data_dict})
        mass_status = get_stored_state(var_dict)
        var_dict.update({'mass_status': mass_status})
        if MASS_STATUS_DICT[mass_status]['valid']:
            valid_vars += [var_dict]
        else:
            invalid_vars += [var_dict]

    for invalid_var in invalid_vars:
        err_msg = ('Unable to process {mip_table_id}/{variable_id} due to '
                   'invalid mass state: '.format(**invalid_var))
        err_msg += '{DESCRIPTION}'.format(
            **MASS_STATUS_DICT[invalid_var['mass_status']])
        logger.critical(err_msg)

    return valid_vars, invalid_vars


def x_check_stored_status__mutmut_44(
        mip_approved_variables: List[Dict[str, str]], archive_dir: str
) -> Tuple[List[Dict[str, str]], List[Dict[str, str]]]:
    """
    Check each of the datasets to be processed what the current state stored
    data it. If it is a valid state, then retain the dataset for publication.
    If it is not valid, log a critical error and remove from the processing
    list.

    Parameters
    ----------
    mip_approved_variables: list
        A list of dictionaries, each dictionary containing all the information
        specific to one | MIP output variable| required to archive the
        relevant |output netCDF files|.

    archive_dir: str
        The path to the root archive directory in MASS for the data of the simulation.

    Returns
    -------
    : list
        A filtered list of the input mip_approved_variables dictionaries,
        with only those dictionaries where the data files to be archived
        and the files already in the archive are in a valid state
        to process the archiving operation.
    : list
        A list of dictionaries with information about the invalid variables
        this is mainly used later to determine whether the issues found
        warrant a non zero exit code.
    """
    logger = logging.getLogger(__name__)
    logger.info('Checking the status of previously stored data '
                'and comparing to the data requested to be stored in '
                'this operation.')
    valid_vars = []
    invalid_vars = []
    mass_records = mass_list_records(archive_dir)
    for var_dict in mip_approved_variables:
        stored_data_dict = get_stored_data(var_dict, mass_records)
        var_dict.update({'stored_data': stored_data_dict})
        mass_status = get_stored_state(var_dict)
        var_dict.update({'mass_status': mass_status})
        if MASS_STATUS_DICT[mass_status]['valid']:
            valid_vars += [var_dict]
        else:
            invalid_vars += [var_dict]

    for invalid_var in invalid_vars:
        err_msg = ('Unable to process {mip_table_id}/{variable_id} due to '
                   'invalid mass state: '.format(**invalid_var))
        err_msg += '{description}'.format(
            **MASS_STATUS_DICT[invalid_var['XXmass_statusXX']])
        logger.critical(err_msg)

    return valid_vars, invalid_vars


def x_check_stored_status__mutmut_45(
        mip_approved_variables: List[Dict[str, str]], archive_dir: str
) -> Tuple[List[Dict[str, str]], List[Dict[str, str]]]:
    """
    Check each of the datasets to be processed what the current state stored
    data it. If it is a valid state, then retain the dataset for publication.
    If it is not valid, log a critical error and remove from the processing
    list.

    Parameters
    ----------
    mip_approved_variables: list
        A list of dictionaries, each dictionary containing all the information
        specific to one | MIP output variable| required to archive the
        relevant |output netCDF files|.

    archive_dir: str
        The path to the root archive directory in MASS for the data of the simulation.

    Returns
    -------
    : list
        A filtered list of the input mip_approved_variables dictionaries,
        with only those dictionaries where the data files to be archived
        and the files already in the archive are in a valid state
        to process the archiving operation.
    : list
        A list of dictionaries with information about the invalid variables
        this is mainly used later to determine whether the issues found
        warrant a non zero exit code.
    """
    logger = logging.getLogger(__name__)
    logger.info('Checking the status of previously stored data '
                'and comparing to the data requested to be stored in '
                'this operation.')
    valid_vars = []
    invalid_vars = []
    mass_records = mass_list_records(archive_dir)
    for var_dict in mip_approved_variables:
        stored_data_dict = get_stored_data(var_dict, mass_records)
        var_dict.update({'stored_data': stored_data_dict})
        mass_status = get_stored_state(var_dict)
        var_dict.update({'mass_status': mass_status})
        if MASS_STATUS_DICT[mass_status]['valid']:
            valid_vars += [var_dict]
        else:
            invalid_vars += [var_dict]

    for invalid_var in invalid_vars:
        err_msg = ('Unable to process {mip_table_id}/{variable_id} due to '
                   'invalid mass state: '.format(**invalid_var))
        err_msg += '{description}'.format(
            **MASS_STATUS_DICT[invalid_var['MASS_STATUS']])
        logger.critical(err_msg)

    return valid_vars, invalid_vars


def x_check_stored_status__mutmut_46(
        mip_approved_variables: List[Dict[str, str]], archive_dir: str
) -> Tuple[List[Dict[str, str]], List[Dict[str, str]]]:
    """
    Check each of the datasets to be processed what the current state stored
    data it. If it is a valid state, then retain the dataset for publication.
    If it is not valid, log a critical error and remove from the processing
    list.

    Parameters
    ----------
    mip_approved_variables: list
        A list of dictionaries, each dictionary containing all the information
        specific to one | MIP output variable| required to archive the
        relevant |output netCDF files|.

    archive_dir: str
        The path to the root archive directory in MASS for the data of the simulation.

    Returns
    -------
    : list
        A filtered list of the input mip_approved_variables dictionaries,
        with only those dictionaries where the data files to be archived
        and the files already in the archive are in a valid state
        to process the archiving operation.
    : list
        A list of dictionaries with information about the invalid variables
        this is mainly used later to determine whether the issues found
        warrant a non zero exit code.
    """
    logger = logging.getLogger(__name__)
    logger.info('Checking the status of previously stored data '
                'and comparing to the data requested to be stored in '
                'this operation.')
    valid_vars = []
    invalid_vars = []
    mass_records = mass_list_records(archive_dir)
    for var_dict in mip_approved_variables:
        stored_data_dict = get_stored_data(var_dict, mass_records)
        var_dict.update({'stored_data': stored_data_dict})
        mass_status = get_stored_state(var_dict)
        var_dict.update({'mass_status': mass_status})
        if MASS_STATUS_DICT[mass_status]['valid']:
            valid_vars += [var_dict]
        else:
            invalid_vars += [var_dict]

    for invalid_var in invalid_vars:
        err_msg = ('Unable to process {mip_table_id}/{variable_id} due to '
                   'invalid mass state: '.format(**invalid_var))
        err_msg += '{description}'.format(
            **MASS_STATUS_DICT[invalid_var['mass_status']])
        logger.critical(None)

    return valid_vars, invalid_vars

x_check_stored_status__mutmut_mutants : ClassVar[MutantDict] = {
'x_check_stored_status__mutmut_1': x_check_stored_status__mutmut_1, 
    'x_check_stored_status__mutmut_2': x_check_stored_status__mutmut_2, 
    'x_check_stored_status__mutmut_3': x_check_stored_status__mutmut_3, 
    'x_check_stored_status__mutmut_4': x_check_stored_status__mutmut_4, 
    'x_check_stored_status__mutmut_5': x_check_stored_status__mutmut_5, 
    'x_check_stored_status__mutmut_6': x_check_stored_status__mutmut_6, 
    'x_check_stored_status__mutmut_7': x_check_stored_status__mutmut_7, 
    'x_check_stored_status__mutmut_8': x_check_stored_status__mutmut_8, 
    'x_check_stored_status__mutmut_9': x_check_stored_status__mutmut_9, 
    'x_check_stored_status__mutmut_10': x_check_stored_status__mutmut_10, 
    'x_check_stored_status__mutmut_11': x_check_stored_status__mutmut_11, 
    'x_check_stored_status__mutmut_12': x_check_stored_status__mutmut_12, 
    'x_check_stored_status__mutmut_13': x_check_stored_status__mutmut_13, 
    'x_check_stored_status__mutmut_14': x_check_stored_status__mutmut_14, 
    'x_check_stored_status__mutmut_15': x_check_stored_status__mutmut_15, 
    'x_check_stored_status__mutmut_16': x_check_stored_status__mutmut_16, 
    'x_check_stored_status__mutmut_17': x_check_stored_status__mutmut_17, 
    'x_check_stored_status__mutmut_18': x_check_stored_status__mutmut_18, 
    'x_check_stored_status__mutmut_19': x_check_stored_status__mutmut_19, 
    'x_check_stored_status__mutmut_20': x_check_stored_status__mutmut_20, 
    'x_check_stored_status__mutmut_21': x_check_stored_status__mutmut_21, 
    'x_check_stored_status__mutmut_22': x_check_stored_status__mutmut_22, 
    'x_check_stored_status__mutmut_23': x_check_stored_status__mutmut_23, 
    'x_check_stored_status__mutmut_24': x_check_stored_status__mutmut_24, 
    'x_check_stored_status__mutmut_25': x_check_stored_status__mutmut_25, 
    'x_check_stored_status__mutmut_26': x_check_stored_status__mutmut_26, 
    'x_check_stored_status__mutmut_27': x_check_stored_status__mutmut_27, 
    'x_check_stored_status__mutmut_28': x_check_stored_status__mutmut_28, 
    'x_check_stored_status__mutmut_29': x_check_stored_status__mutmut_29, 
    'x_check_stored_status__mutmut_30': x_check_stored_status__mutmut_30, 
    'x_check_stored_status__mutmut_31': x_check_stored_status__mutmut_31, 
    'x_check_stored_status__mutmut_32': x_check_stored_status__mutmut_32, 
    'x_check_stored_status__mutmut_33': x_check_stored_status__mutmut_33, 
    'x_check_stored_status__mutmut_34': x_check_stored_status__mutmut_34, 
    'x_check_stored_status__mutmut_35': x_check_stored_status__mutmut_35, 
    'x_check_stored_status__mutmut_36': x_check_stored_status__mutmut_36, 
    'x_check_stored_status__mutmut_37': x_check_stored_status__mutmut_37, 
    'x_check_stored_status__mutmut_38': x_check_stored_status__mutmut_38, 
    'x_check_stored_status__mutmut_39': x_check_stored_status__mutmut_39, 
    'x_check_stored_status__mutmut_40': x_check_stored_status__mutmut_40, 
    'x_check_stored_status__mutmut_41': x_check_stored_status__mutmut_41, 
    'x_check_stored_status__mutmut_42': x_check_stored_status__mutmut_42, 
    'x_check_stored_status__mutmut_43': x_check_stored_status__mutmut_43, 
    'x_check_stored_status__mutmut_44': x_check_stored_status__mutmut_44, 
    'x_check_stored_status__mutmut_45': x_check_stored_status__mutmut_45, 
    'x_check_stored_status__mutmut_46': x_check_stored_status__mutmut_46
}

def check_stored_status(*args, **kwargs):
    result = _mutmut_trampoline(x_check_stored_status__mutmut_orig, x_check_stored_status__mutmut_mutants, args, kwargs)
    return result 

check_stored_status.__signature__ = _mutmut_signature(x_check_stored_status__mutmut_orig)
x_check_stored_status__mutmut_orig.__name__ = 'x_check_stored_status'


def x_get_stored_data__mutmut_orig(var_dict, mass_records):
    """
    Create a dictionary of listing what data is currently stored in the
    archive for this |MIP output variable|.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|.

    mass_records: dict
        Dictionary of mass records where keys are the record/archive paths and
        the values the corresponding MassRecord storing the properties of the
        MASS content of the respective record.

    Returns
    -------
    : dict
    A dictionary of the |output netCDF files| stored in the archive for this
    |MIP output variable|. The dictionary contains a dictionary for
    each of the states listed in DATA_PUBLICATION_STATUS_DICT. Each
    of those dictionaries has an entry for each datestamp version, which
    contains a list of the files present in the archive for that state
    and version.
    """
    stored_data_dict = {}
    root_path = var_dict['mass_path']
    for status_id, pub_status in list(DATA_PUBLICATION_STATUS_DICT.items()):
        state_path = os.path.join(root_path, pub_status)
        if state_path not in mass_records.keys():
            continue

        mass_record = mass_records[state_path]
        status_present = mass_record.is_dir
        if status_present:
            stored_data_dict[status_id] = {}
            datestamp_paths = [
                r.path for r in mass_records.values() if r.parent == state_path
            ]  # get children # mass_list_dir(state_path, False)

            for dt_path in datestamp_paths:
                try:
                    dt_str = os.path.split(dt_path)[-1]
                    dt1 = datetime.datetime.strptime(dt_str,
                                                     DATESTAMP_PARSER_STR)
                except ValueError:
                    dt_str = ''
                    dt1 = None

                if dt1:
                    data_file_paths = [
                        r.path for r in mass_records.values() if r.parent == dt_path
                    ]  # mass_list_dir(dt_path, False)
                    stored_data_dict[status_id][dt_str] = data_file_paths
    return stored_data_dict


def x_get_stored_data__mutmut_1(var_dict, mass_records):
    """
    Create a dictionary of listing what data is currently stored in the
    archive for this |MIP output variable|.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|.

    mass_records: dict
        Dictionary of mass records where keys are the record/archive paths and
        the values the corresponding MassRecord storing the properties of the
        MASS content of the respective record.

    Returns
    -------
    : dict
    A dictionary of the |output netCDF files| stored in the archive for this
    |MIP output variable|. The dictionary contains a dictionary for
    each of the states listed in DATA_PUBLICATION_STATUS_DICT. Each
    of those dictionaries has an entry for each datestamp version, which
    contains a list of the files present in the archive for that state
    and version.
    """
    stored_data_dict = None
    root_path = var_dict['mass_path']
    for status_id, pub_status in list(DATA_PUBLICATION_STATUS_DICT.items()):
        state_path = os.path.join(root_path, pub_status)
        if state_path not in mass_records.keys():
            continue

        mass_record = mass_records[state_path]
        status_present = mass_record.is_dir
        if status_present:
            stored_data_dict[status_id] = {}
            datestamp_paths = [
                r.path for r in mass_records.values() if r.parent == state_path
            ]  # get children # mass_list_dir(state_path, False)

            for dt_path in datestamp_paths:
                try:
                    dt_str = os.path.split(dt_path)[-1]
                    dt1 = datetime.datetime.strptime(dt_str,
                                                     DATESTAMP_PARSER_STR)
                except ValueError:
                    dt_str = ''
                    dt1 = None

                if dt1:
                    data_file_paths = [
                        r.path for r in mass_records.values() if r.parent == dt_path
                    ]  # mass_list_dir(dt_path, False)
                    stored_data_dict[status_id][dt_str] = data_file_paths
    return stored_data_dict


def x_get_stored_data__mutmut_2(var_dict, mass_records):
    """
    Create a dictionary of listing what data is currently stored in the
    archive for this |MIP output variable|.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|.

    mass_records: dict
        Dictionary of mass records where keys are the record/archive paths and
        the values the corresponding MassRecord storing the properties of the
        MASS content of the respective record.

    Returns
    -------
    : dict
    A dictionary of the |output netCDF files| stored in the archive for this
    |MIP output variable|. The dictionary contains a dictionary for
    each of the states listed in DATA_PUBLICATION_STATUS_DICT. Each
    of those dictionaries has an entry for each datestamp version, which
    contains a list of the files present in the archive for that state
    and version.
    """
    stored_data_dict = {}
    root_path = None
    for status_id, pub_status in list(DATA_PUBLICATION_STATUS_DICT.items()):
        state_path = os.path.join(root_path, pub_status)
        if state_path not in mass_records.keys():
            continue

        mass_record = mass_records[state_path]
        status_present = mass_record.is_dir
        if status_present:
            stored_data_dict[status_id] = {}
            datestamp_paths = [
                r.path for r in mass_records.values() if r.parent == state_path
            ]  # get children # mass_list_dir(state_path, False)

            for dt_path in datestamp_paths:
                try:
                    dt_str = os.path.split(dt_path)[-1]
                    dt1 = datetime.datetime.strptime(dt_str,
                                                     DATESTAMP_PARSER_STR)
                except ValueError:
                    dt_str = ''
                    dt1 = None

                if dt1:
                    data_file_paths = [
                        r.path for r in mass_records.values() if r.parent == dt_path
                    ]  # mass_list_dir(dt_path, False)
                    stored_data_dict[status_id][dt_str] = data_file_paths
    return stored_data_dict


def x_get_stored_data__mutmut_3(var_dict, mass_records):
    """
    Create a dictionary of listing what data is currently stored in the
    archive for this |MIP output variable|.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|.

    mass_records: dict
        Dictionary of mass records where keys are the record/archive paths and
        the values the corresponding MassRecord storing the properties of the
        MASS content of the respective record.

    Returns
    -------
    : dict
    A dictionary of the |output netCDF files| stored in the archive for this
    |MIP output variable|. The dictionary contains a dictionary for
    each of the states listed in DATA_PUBLICATION_STATUS_DICT. Each
    of those dictionaries has an entry for each datestamp version, which
    contains a list of the files present in the archive for that state
    and version.
    """
    stored_data_dict = {}
    root_path = var_dict['XXmass_pathXX']
    for status_id, pub_status in list(DATA_PUBLICATION_STATUS_DICT.items()):
        state_path = os.path.join(root_path, pub_status)
        if state_path not in mass_records.keys():
            continue

        mass_record = mass_records[state_path]
        status_present = mass_record.is_dir
        if status_present:
            stored_data_dict[status_id] = {}
            datestamp_paths = [
                r.path for r in mass_records.values() if r.parent == state_path
            ]  # get children # mass_list_dir(state_path, False)

            for dt_path in datestamp_paths:
                try:
                    dt_str = os.path.split(dt_path)[-1]
                    dt1 = datetime.datetime.strptime(dt_str,
                                                     DATESTAMP_PARSER_STR)
                except ValueError:
                    dt_str = ''
                    dt1 = None

                if dt1:
                    data_file_paths = [
                        r.path for r in mass_records.values() if r.parent == dt_path
                    ]  # mass_list_dir(dt_path, False)
                    stored_data_dict[status_id][dt_str] = data_file_paths
    return stored_data_dict


def x_get_stored_data__mutmut_4(var_dict, mass_records):
    """
    Create a dictionary of listing what data is currently stored in the
    archive for this |MIP output variable|.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|.

    mass_records: dict
        Dictionary of mass records where keys are the record/archive paths and
        the values the corresponding MassRecord storing the properties of the
        MASS content of the respective record.

    Returns
    -------
    : dict
    A dictionary of the |output netCDF files| stored in the archive for this
    |MIP output variable|. The dictionary contains a dictionary for
    each of the states listed in DATA_PUBLICATION_STATUS_DICT. Each
    of those dictionaries has an entry for each datestamp version, which
    contains a list of the files present in the archive for that state
    and version.
    """
    stored_data_dict = {}
    root_path = var_dict['MASS_PATH']
    for status_id, pub_status in list(DATA_PUBLICATION_STATUS_DICT.items()):
        state_path = os.path.join(root_path, pub_status)
        if state_path not in mass_records.keys():
            continue

        mass_record = mass_records[state_path]
        status_present = mass_record.is_dir
        if status_present:
            stored_data_dict[status_id] = {}
            datestamp_paths = [
                r.path for r in mass_records.values() if r.parent == state_path
            ]  # get children # mass_list_dir(state_path, False)

            for dt_path in datestamp_paths:
                try:
                    dt_str = os.path.split(dt_path)[-1]
                    dt1 = datetime.datetime.strptime(dt_str,
                                                     DATESTAMP_PARSER_STR)
                except ValueError:
                    dt_str = ''
                    dt1 = None

                if dt1:
                    data_file_paths = [
                        r.path for r in mass_records.values() if r.parent == dt_path
                    ]  # mass_list_dir(dt_path, False)
                    stored_data_dict[status_id][dt_str] = data_file_paths
    return stored_data_dict


def x_get_stored_data__mutmut_5(var_dict, mass_records):
    """
    Create a dictionary of listing what data is currently stored in the
    archive for this |MIP output variable|.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|.

    mass_records: dict
        Dictionary of mass records where keys are the record/archive paths and
        the values the corresponding MassRecord storing the properties of the
        MASS content of the respective record.

    Returns
    -------
    : dict
    A dictionary of the |output netCDF files| stored in the archive for this
    |MIP output variable|. The dictionary contains a dictionary for
    each of the states listed in DATA_PUBLICATION_STATUS_DICT. Each
    of those dictionaries has an entry for each datestamp version, which
    contains a list of the files present in the archive for that state
    and version.
    """
    stored_data_dict = {}
    root_path = var_dict['mass_path']
    for status_id, pub_status in list(None):
        state_path = os.path.join(root_path, pub_status)
        if state_path not in mass_records.keys():
            continue

        mass_record = mass_records[state_path]
        status_present = mass_record.is_dir
        if status_present:
            stored_data_dict[status_id] = {}
            datestamp_paths = [
                r.path for r in mass_records.values() if r.parent == state_path
            ]  # get children # mass_list_dir(state_path, False)

            for dt_path in datestamp_paths:
                try:
                    dt_str = os.path.split(dt_path)[-1]
                    dt1 = datetime.datetime.strptime(dt_str,
                                                     DATESTAMP_PARSER_STR)
                except ValueError:
                    dt_str = ''
                    dt1 = None

                if dt1:
                    data_file_paths = [
                        r.path for r in mass_records.values() if r.parent == dt_path
                    ]  # mass_list_dir(dt_path, False)
                    stored_data_dict[status_id][dt_str] = data_file_paths
    return stored_data_dict


def x_get_stored_data__mutmut_6(var_dict, mass_records):
    """
    Create a dictionary of listing what data is currently stored in the
    archive for this |MIP output variable|.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|.

    mass_records: dict
        Dictionary of mass records where keys are the record/archive paths and
        the values the corresponding MassRecord storing the properties of the
        MASS content of the respective record.

    Returns
    -------
    : dict
    A dictionary of the |output netCDF files| stored in the archive for this
    |MIP output variable|. The dictionary contains a dictionary for
    each of the states listed in DATA_PUBLICATION_STATUS_DICT. Each
    of those dictionaries has an entry for each datestamp version, which
    contains a list of the files present in the archive for that state
    and version.
    """
    stored_data_dict = {}
    root_path = var_dict['mass_path']
    for status_id, pub_status in list(DATA_PUBLICATION_STATUS_DICT.items()):
        state_path = None
        if state_path not in mass_records.keys():
            continue

        mass_record = mass_records[state_path]
        status_present = mass_record.is_dir
        if status_present:
            stored_data_dict[status_id] = {}
            datestamp_paths = [
                r.path for r in mass_records.values() if r.parent == state_path
            ]  # get children # mass_list_dir(state_path, False)

            for dt_path in datestamp_paths:
                try:
                    dt_str = os.path.split(dt_path)[-1]
                    dt1 = datetime.datetime.strptime(dt_str,
                                                     DATESTAMP_PARSER_STR)
                except ValueError:
                    dt_str = ''
                    dt1 = None

                if dt1:
                    data_file_paths = [
                        r.path for r in mass_records.values() if r.parent == dt_path
                    ]  # mass_list_dir(dt_path, False)
                    stored_data_dict[status_id][dt_str] = data_file_paths
    return stored_data_dict


def x_get_stored_data__mutmut_7(var_dict, mass_records):
    """
    Create a dictionary of listing what data is currently stored in the
    archive for this |MIP output variable|.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|.

    mass_records: dict
        Dictionary of mass records where keys are the record/archive paths and
        the values the corresponding MassRecord storing the properties of the
        MASS content of the respective record.

    Returns
    -------
    : dict
    A dictionary of the |output netCDF files| stored in the archive for this
    |MIP output variable|. The dictionary contains a dictionary for
    each of the states listed in DATA_PUBLICATION_STATUS_DICT. Each
    of those dictionaries has an entry for each datestamp version, which
    contains a list of the files present in the archive for that state
    and version.
    """
    stored_data_dict = {}
    root_path = var_dict['mass_path']
    for status_id, pub_status in list(DATA_PUBLICATION_STATUS_DICT.items()):
        state_path = os.path.join(None, pub_status)
        if state_path not in mass_records.keys():
            continue

        mass_record = mass_records[state_path]
        status_present = mass_record.is_dir
        if status_present:
            stored_data_dict[status_id] = {}
            datestamp_paths = [
                r.path for r in mass_records.values() if r.parent == state_path
            ]  # get children # mass_list_dir(state_path, False)

            for dt_path in datestamp_paths:
                try:
                    dt_str = os.path.split(dt_path)[-1]
                    dt1 = datetime.datetime.strptime(dt_str,
                                                     DATESTAMP_PARSER_STR)
                except ValueError:
                    dt_str = ''
                    dt1 = None

                if dt1:
                    data_file_paths = [
                        r.path for r in mass_records.values() if r.parent == dt_path
                    ]  # mass_list_dir(dt_path, False)
                    stored_data_dict[status_id][dt_str] = data_file_paths
    return stored_data_dict


def x_get_stored_data__mutmut_8(var_dict, mass_records):
    """
    Create a dictionary of listing what data is currently stored in the
    archive for this |MIP output variable|.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|.

    mass_records: dict
        Dictionary of mass records where keys are the record/archive paths and
        the values the corresponding MassRecord storing the properties of the
        MASS content of the respective record.

    Returns
    -------
    : dict
    A dictionary of the |output netCDF files| stored in the archive for this
    |MIP output variable|. The dictionary contains a dictionary for
    each of the states listed in DATA_PUBLICATION_STATUS_DICT. Each
    of those dictionaries has an entry for each datestamp version, which
    contains a list of the files present in the archive for that state
    and version.
    """
    stored_data_dict = {}
    root_path = var_dict['mass_path']
    for status_id, pub_status in list(DATA_PUBLICATION_STATUS_DICT.items()):
        state_path = os.path.join(root_path, None)
        if state_path not in mass_records.keys():
            continue

        mass_record = mass_records[state_path]
        status_present = mass_record.is_dir
        if status_present:
            stored_data_dict[status_id] = {}
            datestamp_paths = [
                r.path for r in mass_records.values() if r.parent == state_path
            ]  # get children # mass_list_dir(state_path, False)

            for dt_path in datestamp_paths:
                try:
                    dt_str = os.path.split(dt_path)[-1]
                    dt1 = datetime.datetime.strptime(dt_str,
                                                     DATESTAMP_PARSER_STR)
                except ValueError:
                    dt_str = ''
                    dt1 = None

                if dt1:
                    data_file_paths = [
                        r.path for r in mass_records.values() if r.parent == dt_path
                    ]  # mass_list_dir(dt_path, False)
                    stored_data_dict[status_id][dt_str] = data_file_paths
    return stored_data_dict


def x_get_stored_data__mutmut_9(var_dict, mass_records):
    """
    Create a dictionary of listing what data is currently stored in the
    archive for this |MIP output variable|.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|.

    mass_records: dict
        Dictionary of mass records where keys are the record/archive paths and
        the values the corresponding MassRecord storing the properties of the
        MASS content of the respective record.

    Returns
    -------
    : dict
    A dictionary of the |output netCDF files| stored in the archive for this
    |MIP output variable|. The dictionary contains a dictionary for
    each of the states listed in DATA_PUBLICATION_STATUS_DICT. Each
    of those dictionaries has an entry for each datestamp version, which
    contains a list of the files present in the archive for that state
    and version.
    """
    stored_data_dict = {}
    root_path = var_dict['mass_path']
    for status_id, pub_status in list(DATA_PUBLICATION_STATUS_DICT.items()):
        state_path = os.path.join(pub_status)
        if state_path not in mass_records.keys():
            continue

        mass_record = mass_records[state_path]
        status_present = mass_record.is_dir
        if status_present:
            stored_data_dict[status_id] = {}
            datestamp_paths = [
                r.path for r in mass_records.values() if r.parent == state_path
            ]  # get children # mass_list_dir(state_path, False)

            for dt_path in datestamp_paths:
                try:
                    dt_str = os.path.split(dt_path)[-1]
                    dt1 = datetime.datetime.strptime(dt_str,
                                                     DATESTAMP_PARSER_STR)
                except ValueError:
                    dt_str = ''
                    dt1 = None

                if dt1:
                    data_file_paths = [
                        r.path for r in mass_records.values() if r.parent == dt_path
                    ]  # mass_list_dir(dt_path, False)
                    stored_data_dict[status_id][dt_str] = data_file_paths
    return stored_data_dict


def x_get_stored_data__mutmut_10(var_dict, mass_records):
    """
    Create a dictionary of listing what data is currently stored in the
    archive for this |MIP output variable|.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|.

    mass_records: dict
        Dictionary of mass records where keys are the record/archive paths and
        the values the corresponding MassRecord storing the properties of the
        MASS content of the respective record.

    Returns
    -------
    : dict
    A dictionary of the |output netCDF files| stored in the archive for this
    |MIP output variable|. The dictionary contains a dictionary for
    each of the states listed in DATA_PUBLICATION_STATUS_DICT. Each
    of those dictionaries has an entry for each datestamp version, which
    contains a list of the files present in the archive for that state
    and version.
    """
    stored_data_dict = {}
    root_path = var_dict['mass_path']
    for status_id, pub_status in list(DATA_PUBLICATION_STATUS_DICT.items()):
        state_path = os.path.join(root_path, )
        if state_path not in mass_records.keys():
            continue

        mass_record = mass_records[state_path]
        status_present = mass_record.is_dir
        if status_present:
            stored_data_dict[status_id] = {}
            datestamp_paths = [
                r.path for r in mass_records.values() if r.parent == state_path
            ]  # get children # mass_list_dir(state_path, False)

            for dt_path in datestamp_paths:
                try:
                    dt_str = os.path.split(dt_path)[-1]
                    dt1 = datetime.datetime.strptime(dt_str,
                                                     DATESTAMP_PARSER_STR)
                except ValueError:
                    dt_str = ''
                    dt1 = None

                if dt1:
                    data_file_paths = [
                        r.path for r in mass_records.values() if r.parent == dt_path
                    ]  # mass_list_dir(dt_path, False)
                    stored_data_dict[status_id][dt_str] = data_file_paths
    return stored_data_dict


def x_get_stored_data__mutmut_11(var_dict, mass_records):
    """
    Create a dictionary of listing what data is currently stored in the
    archive for this |MIP output variable|.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|.

    mass_records: dict
        Dictionary of mass records where keys are the record/archive paths and
        the values the corresponding MassRecord storing the properties of the
        MASS content of the respective record.

    Returns
    -------
    : dict
    A dictionary of the |output netCDF files| stored in the archive for this
    |MIP output variable|. The dictionary contains a dictionary for
    each of the states listed in DATA_PUBLICATION_STATUS_DICT. Each
    of those dictionaries has an entry for each datestamp version, which
    contains a list of the files present in the archive for that state
    and version.
    """
    stored_data_dict = {}
    root_path = var_dict['mass_path']
    for status_id, pub_status in list(DATA_PUBLICATION_STATUS_DICT.items()):
        state_path = os.path.join(root_path, pub_status)
        if state_path in mass_records.keys():
            continue

        mass_record = mass_records[state_path]
        status_present = mass_record.is_dir
        if status_present:
            stored_data_dict[status_id] = {}
            datestamp_paths = [
                r.path for r in mass_records.values() if r.parent == state_path
            ]  # get children # mass_list_dir(state_path, False)

            for dt_path in datestamp_paths:
                try:
                    dt_str = os.path.split(dt_path)[-1]
                    dt1 = datetime.datetime.strptime(dt_str,
                                                     DATESTAMP_PARSER_STR)
                except ValueError:
                    dt_str = ''
                    dt1 = None

                if dt1:
                    data_file_paths = [
                        r.path for r in mass_records.values() if r.parent == dt_path
                    ]  # mass_list_dir(dt_path, False)
                    stored_data_dict[status_id][dt_str] = data_file_paths
    return stored_data_dict


def x_get_stored_data__mutmut_12(var_dict, mass_records):
    """
    Create a dictionary of listing what data is currently stored in the
    archive for this |MIP output variable|.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|.

    mass_records: dict
        Dictionary of mass records where keys are the record/archive paths and
        the values the corresponding MassRecord storing the properties of the
        MASS content of the respective record.

    Returns
    -------
    : dict
    A dictionary of the |output netCDF files| stored in the archive for this
    |MIP output variable|. The dictionary contains a dictionary for
    each of the states listed in DATA_PUBLICATION_STATUS_DICT. Each
    of those dictionaries has an entry for each datestamp version, which
    contains a list of the files present in the archive for that state
    and version.
    """
    stored_data_dict = {}
    root_path = var_dict['mass_path']
    for status_id, pub_status in list(DATA_PUBLICATION_STATUS_DICT.items()):
        state_path = os.path.join(root_path, pub_status)
        if state_path not in mass_records.keys():
            break

        mass_record = mass_records[state_path]
        status_present = mass_record.is_dir
        if status_present:
            stored_data_dict[status_id] = {}
            datestamp_paths = [
                r.path for r in mass_records.values() if r.parent == state_path
            ]  # get children # mass_list_dir(state_path, False)

            for dt_path in datestamp_paths:
                try:
                    dt_str = os.path.split(dt_path)[-1]
                    dt1 = datetime.datetime.strptime(dt_str,
                                                     DATESTAMP_PARSER_STR)
                except ValueError:
                    dt_str = ''
                    dt1 = None

                if dt1:
                    data_file_paths = [
                        r.path for r in mass_records.values() if r.parent == dt_path
                    ]  # mass_list_dir(dt_path, False)
                    stored_data_dict[status_id][dt_str] = data_file_paths
    return stored_data_dict


def x_get_stored_data__mutmut_13(var_dict, mass_records):
    """
    Create a dictionary of listing what data is currently stored in the
    archive for this |MIP output variable|.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|.

    mass_records: dict
        Dictionary of mass records where keys are the record/archive paths and
        the values the corresponding MassRecord storing the properties of the
        MASS content of the respective record.

    Returns
    -------
    : dict
    A dictionary of the |output netCDF files| stored in the archive for this
    |MIP output variable|. The dictionary contains a dictionary for
    each of the states listed in DATA_PUBLICATION_STATUS_DICT. Each
    of those dictionaries has an entry for each datestamp version, which
    contains a list of the files present in the archive for that state
    and version.
    """
    stored_data_dict = {}
    root_path = var_dict['mass_path']
    for status_id, pub_status in list(DATA_PUBLICATION_STATUS_DICT.items()):
        state_path = os.path.join(root_path, pub_status)
        if state_path not in mass_records.keys():
            continue

        mass_record = None
        status_present = mass_record.is_dir
        if status_present:
            stored_data_dict[status_id] = {}
            datestamp_paths = [
                r.path for r in mass_records.values() if r.parent == state_path
            ]  # get children # mass_list_dir(state_path, False)

            for dt_path in datestamp_paths:
                try:
                    dt_str = os.path.split(dt_path)[-1]
                    dt1 = datetime.datetime.strptime(dt_str,
                                                     DATESTAMP_PARSER_STR)
                except ValueError:
                    dt_str = ''
                    dt1 = None

                if dt1:
                    data_file_paths = [
                        r.path for r in mass_records.values() if r.parent == dt_path
                    ]  # mass_list_dir(dt_path, False)
                    stored_data_dict[status_id][dt_str] = data_file_paths
    return stored_data_dict


def x_get_stored_data__mutmut_14(var_dict, mass_records):
    """
    Create a dictionary of listing what data is currently stored in the
    archive for this |MIP output variable|.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|.

    mass_records: dict
        Dictionary of mass records where keys are the record/archive paths and
        the values the corresponding MassRecord storing the properties of the
        MASS content of the respective record.

    Returns
    -------
    : dict
    A dictionary of the |output netCDF files| stored in the archive for this
    |MIP output variable|. The dictionary contains a dictionary for
    each of the states listed in DATA_PUBLICATION_STATUS_DICT. Each
    of those dictionaries has an entry for each datestamp version, which
    contains a list of the files present in the archive for that state
    and version.
    """
    stored_data_dict = {}
    root_path = var_dict['mass_path']
    for status_id, pub_status in list(DATA_PUBLICATION_STATUS_DICT.items()):
        state_path = os.path.join(root_path, pub_status)
        if state_path not in mass_records.keys():
            continue

        mass_record = mass_records[state_path]
        status_present = None
        if status_present:
            stored_data_dict[status_id] = {}
            datestamp_paths = [
                r.path for r in mass_records.values() if r.parent == state_path
            ]  # get children # mass_list_dir(state_path, False)

            for dt_path in datestamp_paths:
                try:
                    dt_str = os.path.split(dt_path)[-1]
                    dt1 = datetime.datetime.strptime(dt_str,
                                                     DATESTAMP_PARSER_STR)
                except ValueError:
                    dt_str = ''
                    dt1 = None

                if dt1:
                    data_file_paths = [
                        r.path for r in mass_records.values() if r.parent == dt_path
                    ]  # mass_list_dir(dt_path, False)
                    stored_data_dict[status_id][dt_str] = data_file_paths
    return stored_data_dict


def x_get_stored_data__mutmut_15(var_dict, mass_records):
    """
    Create a dictionary of listing what data is currently stored in the
    archive for this |MIP output variable|.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|.

    mass_records: dict
        Dictionary of mass records where keys are the record/archive paths and
        the values the corresponding MassRecord storing the properties of the
        MASS content of the respective record.

    Returns
    -------
    : dict
    A dictionary of the |output netCDF files| stored in the archive for this
    |MIP output variable|. The dictionary contains a dictionary for
    each of the states listed in DATA_PUBLICATION_STATUS_DICT. Each
    of those dictionaries has an entry for each datestamp version, which
    contains a list of the files present in the archive for that state
    and version.
    """
    stored_data_dict = {}
    root_path = var_dict['mass_path']
    for status_id, pub_status in list(DATA_PUBLICATION_STATUS_DICT.items()):
        state_path = os.path.join(root_path, pub_status)
        if state_path not in mass_records.keys():
            continue

        mass_record = mass_records[state_path]
        status_present = mass_record.is_dir
        if status_present:
            stored_data_dict[status_id] = None
            datestamp_paths = [
                r.path for r in mass_records.values() if r.parent == state_path
            ]  # get children # mass_list_dir(state_path, False)

            for dt_path in datestamp_paths:
                try:
                    dt_str = os.path.split(dt_path)[-1]
                    dt1 = datetime.datetime.strptime(dt_str,
                                                     DATESTAMP_PARSER_STR)
                except ValueError:
                    dt_str = ''
                    dt1 = None

                if dt1:
                    data_file_paths = [
                        r.path for r in mass_records.values() if r.parent == dt_path
                    ]  # mass_list_dir(dt_path, False)
                    stored_data_dict[status_id][dt_str] = data_file_paths
    return stored_data_dict


def x_get_stored_data__mutmut_16(var_dict, mass_records):
    """
    Create a dictionary of listing what data is currently stored in the
    archive for this |MIP output variable|.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|.

    mass_records: dict
        Dictionary of mass records where keys are the record/archive paths and
        the values the corresponding MassRecord storing the properties of the
        MASS content of the respective record.

    Returns
    -------
    : dict
    A dictionary of the |output netCDF files| stored in the archive for this
    |MIP output variable|. The dictionary contains a dictionary for
    each of the states listed in DATA_PUBLICATION_STATUS_DICT. Each
    of those dictionaries has an entry for each datestamp version, which
    contains a list of the files present in the archive for that state
    and version.
    """
    stored_data_dict = {}
    root_path = var_dict['mass_path']
    for status_id, pub_status in list(DATA_PUBLICATION_STATUS_DICT.items()):
        state_path = os.path.join(root_path, pub_status)
        if state_path not in mass_records.keys():
            continue

        mass_record = mass_records[state_path]
        status_present = mass_record.is_dir
        if status_present:
            stored_data_dict[status_id] = {}
            datestamp_paths = None  # get children # mass_list_dir(state_path, False)

            for dt_path in datestamp_paths:
                try:
                    dt_str = os.path.split(dt_path)[-1]
                    dt1 = datetime.datetime.strptime(dt_str,
                                                     DATESTAMP_PARSER_STR)
                except ValueError:
                    dt_str = ''
                    dt1 = None

                if dt1:
                    data_file_paths = [
                        r.path for r in mass_records.values() if r.parent == dt_path
                    ]  # mass_list_dir(dt_path, False)
                    stored_data_dict[status_id][dt_str] = data_file_paths
    return stored_data_dict


def x_get_stored_data__mutmut_17(var_dict, mass_records):
    """
    Create a dictionary of listing what data is currently stored in the
    archive for this |MIP output variable|.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|.

    mass_records: dict
        Dictionary of mass records where keys are the record/archive paths and
        the values the corresponding MassRecord storing the properties of the
        MASS content of the respective record.

    Returns
    -------
    : dict
    A dictionary of the |output netCDF files| stored in the archive for this
    |MIP output variable|. The dictionary contains a dictionary for
    each of the states listed in DATA_PUBLICATION_STATUS_DICT. Each
    of those dictionaries has an entry for each datestamp version, which
    contains a list of the files present in the archive for that state
    and version.
    """
    stored_data_dict = {}
    root_path = var_dict['mass_path']
    for status_id, pub_status in list(DATA_PUBLICATION_STATUS_DICT.items()):
        state_path = os.path.join(root_path, pub_status)
        if state_path not in mass_records.keys():
            continue

        mass_record = mass_records[state_path]
        status_present = mass_record.is_dir
        if status_present:
            stored_data_dict[status_id] = {}
            datestamp_paths = [
                r.path for r in mass_records.values() if r.parent != state_path
            ]  # get children # mass_list_dir(state_path, False)

            for dt_path in datestamp_paths:
                try:
                    dt_str = os.path.split(dt_path)[-1]
                    dt1 = datetime.datetime.strptime(dt_str,
                                                     DATESTAMP_PARSER_STR)
                except ValueError:
                    dt_str = ''
                    dt1 = None

                if dt1:
                    data_file_paths = [
                        r.path for r in mass_records.values() if r.parent == dt_path
                    ]  # mass_list_dir(dt_path, False)
                    stored_data_dict[status_id][dt_str] = data_file_paths
    return stored_data_dict


def x_get_stored_data__mutmut_18(var_dict, mass_records):
    """
    Create a dictionary of listing what data is currently stored in the
    archive for this |MIP output variable|.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|.

    mass_records: dict
        Dictionary of mass records where keys are the record/archive paths and
        the values the corresponding MassRecord storing the properties of the
        MASS content of the respective record.

    Returns
    -------
    : dict
    A dictionary of the |output netCDF files| stored in the archive for this
    |MIP output variable|. The dictionary contains a dictionary for
    each of the states listed in DATA_PUBLICATION_STATUS_DICT. Each
    of those dictionaries has an entry for each datestamp version, which
    contains a list of the files present in the archive for that state
    and version.
    """
    stored_data_dict = {}
    root_path = var_dict['mass_path']
    for status_id, pub_status in list(DATA_PUBLICATION_STATUS_DICT.items()):
        state_path = os.path.join(root_path, pub_status)
        if state_path not in mass_records.keys():
            continue

        mass_record = mass_records[state_path]
        status_present = mass_record.is_dir
        if status_present:
            stored_data_dict[status_id] = {}
            datestamp_paths = [
                r.path for r in mass_records.values() if r.parent == state_path
            ]  # get children # mass_list_dir(state_path, False)

            for dt_path in datestamp_paths:
                try:
                    dt_str = None
                    dt1 = datetime.datetime.strptime(dt_str,
                                                     DATESTAMP_PARSER_STR)
                except ValueError:
                    dt_str = ''
                    dt1 = None

                if dt1:
                    data_file_paths = [
                        r.path for r in mass_records.values() if r.parent == dt_path
                    ]  # mass_list_dir(dt_path, False)
                    stored_data_dict[status_id][dt_str] = data_file_paths
    return stored_data_dict


def x_get_stored_data__mutmut_19(var_dict, mass_records):
    """
    Create a dictionary of listing what data is currently stored in the
    archive for this |MIP output variable|.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|.

    mass_records: dict
        Dictionary of mass records where keys are the record/archive paths and
        the values the corresponding MassRecord storing the properties of the
        MASS content of the respective record.

    Returns
    -------
    : dict
    A dictionary of the |output netCDF files| stored in the archive for this
    |MIP output variable|. The dictionary contains a dictionary for
    each of the states listed in DATA_PUBLICATION_STATUS_DICT. Each
    of those dictionaries has an entry for each datestamp version, which
    contains a list of the files present in the archive for that state
    and version.
    """
    stored_data_dict = {}
    root_path = var_dict['mass_path']
    for status_id, pub_status in list(DATA_PUBLICATION_STATUS_DICT.items()):
        state_path = os.path.join(root_path, pub_status)
        if state_path not in mass_records.keys():
            continue

        mass_record = mass_records[state_path]
        status_present = mass_record.is_dir
        if status_present:
            stored_data_dict[status_id] = {}
            datestamp_paths = [
                r.path for r in mass_records.values() if r.parent == state_path
            ]  # get children # mass_list_dir(state_path, False)

            for dt_path in datestamp_paths:
                try:
                    dt_str = os.path.split(None)[-1]
                    dt1 = datetime.datetime.strptime(dt_str,
                                                     DATESTAMP_PARSER_STR)
                except ValueError:
                    dt_str = ''
                    dt1 = None

                if dt1:
                    data_file_paths = [
                        r.path for r in mass_records.values() if r.parent == dt_path
                    ]  # mass_list_dir(dt_path, False)
                    stored_data_dict[status_id][dt_str] = data_file_paths
    return stored_data_dict


def x_get_stored_data__mutmut_20(var_dict, mass_records):
    """
    Create a dictionary of listing what data is currently stored in the
    archive for this |MIP output variable|.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|.

    mass_records: dict
        Dictionary of mass records where keys are the record/archive paths and
        the values the corresponding MassRecord storing the properties of the
        MASS content of the respective record.

    Returns
    -------
    : dict
    A dictionary of the |output netCDF files| stored in the archive for this
    |MIP output variable|. The dictionary contains a dictionary for
    each of the states listed in DATA_PUBLICATION_STATUS_DICT. Each
    of those dictionaries has an entry for each datestamp version, which
    contains a list of the files present in the archive for that state
    and version.
    """
    stored_data_dict = {}
    root_path = var_dict['mass_path']
    for status_id, pub_status in list(DATA_PUBLICATION_STATUS_DICT.items()):
        state_path = os.path.join(root_path, pub_status)
        if state_path not in mass_records.keys():
            continue

        mass_record = mass_records[state_path]
        status_present = mass_record.is_dir
        if status_present:
            stored_data_dict[status_id] = {}
            datestamp_paths = [
                r.path for r in mass_records.values() if r.parent == state_path
            ]  # get children # mass_list_dir(state_path, False)

            for dt_path in datestamp_paths:
                try:
                    dt_str = os.path.split(dt_path)[+1]
                    dt1 = datetime.datetime.strptime(dt_str,
                                                     DATESTAMP_PARSER_STR)
                except ValueError:
                    dt_str = ''
                    dt1 = None

                if dt1:
                    data_file_paths = [
                        r.path for r in mass_records.values() if r.parent == dt_path
                    ]  # mass_list_dir(dt_path, False)
                    stored_data_dict[status_id][dt_str] = data_file_paths
    return stored_data_dict


def x_get_stored_data__mutmut_21(var_dict, mass_records):
    """
    Create a dictionary of listing what data is currently stored in the
    archive for this |MIP output variable|.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|.

    mass_records: dict
        Dictionary of mass records where keys are the record/archive paths and
        the values the corresponding MassRecord storing the properties of the
        MASS content of the respective record.

    Returns
    -------
    : dict
    A dictionary of the |output netCDF files| stored in the archive for this
    |MIP output variable|. The dictionary contains a dictionary for
    each of the states listed in DATA_PUBLICATION_STATUS_DICT. Each
    of those dictionaries has an entry for each datestamp version, which
    contains a list of the files present in the archive for that state
    and version.
    """
    stored_data_dict = {}
    root_path = var_dict['mass_path']
    for status_id, pub_status in list(DATA_PUBLICATION_STATUS_DICT.items()):
        state_path = os.path.join(root_path, pub_status)
        if state_path not in mass_records.keys():
            continue

        mass_record = mass_records[state_path]
        status_present = mass_record.is_dir
        if status_present:
            stored_data_dict[status_id] = {}
            datestamp_paths = [
                r.path for r in mass_records.values() if r.parent == state_path
            ]  # get children # mass_list_dir(state_path, False)

            for dt_path in datestamp_paths:
                try:
                    dt_str = os.path.split(dt_path)[-2]
                    dt1 = datetime.datetime.strptime(dt_str,
                                                     DATESTAMP_PARSER_STR)
                except ValueError:
                    dt_str = ''
                    dt1 = None

                if dt1:
                    data_file_paths = [
                        r.path for r in mass_records.values() if r.parent == dt_path
                    ]  # mass_list_dir(dt_path, False)
                    stored_data_dict[status_id][dt_str] = data_file_paths
    return stored_data_dict


def x_get_stored_data__mutmut_22(var_dict, mass_records):
    """
    Create a dictionary of listing what data is currently stored in the
    archive for this |MIP output variable|.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|.

    mass_records: dict
        Dictionary of mass records where keys are the record/archive paths and
        the values the corresponding MassRecord storing the properties of the
        MASS content of the respective record.

    Returns
    -------
    : dict
    A dictionary of the |output netCDF files| stored in the archive for this
    |MIP output variable|. The dictionary contains a dictionary for
    each of the states listed in DATA_PUBLICATION_STATUS_DICT. Each
    of those dictionaries has an entry for each datestamp version, which
    contains a list of the files present in the archive for that state
    and version.
    """
    stored_data_dict = {}
    root_path = var_dict['mass_path']
    for status_id, pub_status in list(DATA_PUBLICATION_STATUS_DICT.items()):
        state_path = os.path.join(root_path, pub_status)
        if state_path not in mass_records.keys():
            continue

        mass_record = mass_records[state_path]
        status_present = mass_record.is_dir
        if status_present:
            stored_data_dict[status_id] = {}
            datestamp_paths = [
                r.path for r in mass_records.values() if r.parent == state_path
            ]  # get children # mass_list_dir(state_path, False)

            for dt_path in datestamp_paths:
                try:
                    dt_str = os.path.split(dt_path)[-1]
                    dt1 = None
                except ValueError:
                    dt_str = ''
                    dt1 = None

                if dt1:
                    data_file_paths = [
                        r.path for r in mass_records.values() if r.parent == dt_path
                    ]  # mass_list_dir(dt_path, False)
                    stored_data_dict[status_id][dt_str] = data_file_paths
    return stored_data_dict


def x_get_stored_data__mutmut_23(var_dict, mass_records):
    """
    Create a dictionary of listing what data is currently stored in the
    archive for this |MIP output variable|.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|.

    mass_records: dict
        Dictionary of mass records where keys are the record/archive paths and
        the values the corresponding MassRecord storing the properties of the
        MASS content of the respective record.

    Returns
    -------
    : dict
    A dictionary of the |output netCDF files| stored in the archive for this
    |MIP output variable|. The dictionary contains a dictionary for
    each of the states listed in DATA_PUBLICATION_STATUS_DICT. Each
    of those dictionaries has an entry for each datestamp version, which
    contains a list of the files present in the archive for that state
    and version.
    """
    stored_data_dict = {}
    root_path = var_dict['mass_path']
    for status_id, pub_status in list(DATA_PUBLICATION_STATUS_DICT.items()):
        state_path = os.path.join(root_path, pub_status)
        if state_path not in mass_records.keys():
            continue

        mass_record = mass_records[state_path]
        status_present = mass_record.is_dir
        if status_present:
            stored_data_dict[status_id] = {}
            datestamp_paths = [
                r.path for r in mass_records.values() if r.parent == state_path
            ]  # get children # mass_list_dir(state_path, False)

            for dt_path in datestamp_paths:
                try:
                    dt_str = os.path.split(dt_path)[-1]
                    dt1 = datetime.datetime.strptime(None,
                                                     DATESTAMP_PARSER_STR)
                except ValueError:
                    dt_str = ''
                    dt1 = None

                if dt1:
                    data_file_paths = [
                        r.path for r in mass_records.values() if r.parent == dt_path
                    ]  # mass_list_dir(dt_path, False)
                    stored_data_dict[status_id][dt_str] = data_file_paths
    return stored_data_dict


def x_get_stored_data__mutmut_24(var_dict, mass_records):
    """
    Create a dictionary of listing what data is currently stored in the
    archive for this |MIP output variable|.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|.

    mass_records: dict
        Dictionary of mass records where keys are the record/archive paths and
        the values the corresponding MassRecord storing the properties of the
        MASS content of the respective record.

    Returns
    -------
    : dict
    A dictionary of the |output netCDF files| stored in the archive for this
    |MIP output variable|. The dictionary contains a dictionary for
    each of the states listed in DATA_PUBLICATION_STATUS_DICT. Each
    of those dictionaries has an entry for each datestamp version, which
    contains a list of the files present in the archive for that state
    and version.
    """
    stored_data_dict = {}
    root_path = var_dict['mass_path']
    for status_id, pub_status in list(DATA_PUBLICATION_STATUS_DICT.items()):
        state_path = os.path.join(root_path, pub_status)
        if state_path not in mass_records.keys():
            continue

        mass_record = mass_records[state_path]
        status_present = mass_record.is_dir
        if status_present:
            stored_data_dict[status_id] = {}
            datestamp_paths = [
                r.path for r in mass_records.values() if r.parent == state_path
            ]  # get children # mass_list_dir(state_path, False)

            for dt_path in datestamp_paths:
                try:
                    dt_str = os.path.split(dt_path)[-1]
                    dt1 = datetime.datetime.strptime(dt_str,
                                                     None)
                except ValueError:
                    dt_str = ''
                    dt1 = None

                if dt1:
                    data_file_paths = [
                        r.path for r in mass_records.values() if r.parent == dt_path
                    ]  # mass_list_dir(dt_path, False)
                    stored_data_dict[status_id][dt_str] = data_file_paths
    return stored_data_dict


def x_get_stored_data__mutmut_25(var_dict, mass_records):
    """
    Create a dictionary of listing what data is currently stored in the
    archive for this |MIP output variable|.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|.

    mass_records: dict
        Dictionary of mass records where keys are the record/archive paths and
        the values the corresponding MassRecord storing the properties of the
        MASS content of the respective record.

    Returns
    -------
    : dict
    A dictionary of the |output netCDF files| stored in the archive for this
    |MIP output variable|. The dictionary contains a dictionary for
    each of the states listed in DATA_PUBLICATION_STATUS_DICT. Each
    of those dictionaries has an entry for each datestamp version, which
    contains a list of the files present in the archive for that state
    and version.
    """
    stored_data_dict = {}
    root_path = var_dict['mass_path']
    for status_id, pub_status in list(DATA_PUBLICATION_STATUS_DICT.items()):
        state_path = os.path.join(root_path, pub_status)
        if state_path not in mass_records.keys():
            continue

        mass_record = mass_records[state_path]
        status_present = mass_record.is_dir
        if status_present:
            stored_data_dict[status_id] = {}
            datestamp_paths = [
                r.path for r in mass_records.values() if r.parent == state_path
            ]  # get children # mass_list_dir(state_path, False)

            for dt_path in datestamp_paths:
                try:
                    dt_str = os.path.split(dt_path)[-1]
                    dt1 = datetime.datetime.strptime(DATESTAMP_PARSER_STR)
                except ValueError:
                    dt_str = ''
                    dt1 = None

                if dt1:
                    data_file_paths = [
                        r.path for r in mass_records.values() if r.parent == dt_path
                    ]  # mass_list_dir(dt_path, False)
                    stored_data_dict[status_id][dt_str] = data_file_paths
    return stored_data_dict


def x_get_stored_data__mutmut_26(var_dict, mass_records):
    """
    Create a dictionary of listing what data is currently stored in the
    archive for this |MIP output variable|.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|.

    mass_records: dict
        Dictionary of mass records where keys are the record/archive paths and
        the values the corresponding MassRecord storing the properties of the
        MASS content of the respective record.

    Returns
    -------
    : dict
    A dictionary of the |output netCDF files| stored in the archive for this
    |MIP output variable|. The dictionary contains a dictionary for
    each of the states listed in DATA_PUBLICATION_STATUS_DICT. Each
    of those dictionaries has an entry for each datestamp version, which
    contains a list of the files present in the archive for that state
    and version.
    """
    stored_data_dict = {}
    root_path = var_dict['mass_path']
    for status_id, pub_status in list(DATA_PUBLICATION_STATUS_DICT.items()):
        state_path = os.path.join(root_path, pub_status)
        if state_path not in mass_records.keys():
            continue

        mass_record = mass_records[state_path]
        status_present = mass_record.is_dir
        if status_present:
            stored_data_dict[status_id] = {}
            datestamp_paths = [
                r.path for r in mass_records.values() if r.parent == state_path
            ]  # get children # mass_list_dir(state_path, False)

            for dt_path in datestamp_paths:
                try:
                    dt_str = os.path.split(dt_path)[-1]
                    dt1 = datetime.datetime.strptime(dt_str,
                                                     )
                except ValueError:
                    dt_str = ''
                    dt1 = None

                if dt1:
                    data_file_paths = [
                        r.path for r in mass_records.values() if r.parent == dt_path
                    ]  # mass_list_dir(dt_path, False)
                    stored_data_dict[status_id][dt_str] = data_file_paths
    return stored_data_dict


def x_get_stored_data__mutmut_27(var_dict, mass_records):
    """
    Create a dictionary of listing what data is currently stored in the
    archive for this |MIP output variable|.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|.

    mass_records: dict
        Dictionary of mass records where keys are the record/archive paths and
        the values the corresponding MassRecord storing the properties of the
        MASS content of the respective record.

    Returns
    -------
    : dict
    A dictionary of the |output netCDF files| stored in the archive for this
    |MIP output variable|. The dictionary contains a dictionary for
    each of the states listed in DATA_PUBLICATION_STATUS_DICT. Each
    of those dictionaries has an entry for each datestamp version, which
    contains a list of the files present in the archive for that state
    and version.
    """
    stored_data_dict = {}
    root_path = var_dict['mass_path']
    for status_id, pub_status in list(DATA_PUBLICATION_STATUS_DICT.items()):
        state_path = os.path.join(root_path, pub_status)
        if state_path not in mass_records.keys():
            continue

        mass_record = mass_records[state_path]
        status_present = mass_record.is_dir
        if status_present:
            stored_data_dict[status_id] = {}
            datestamp_paths = [
                r.path for r in mass_records.values() if r.parent == state_path
            ]  # get children # mass_list_dir(state_path, False)

            for dt_path in datestamp_paths:
                try:
                    dt_str = os.path.split(dt_path)[-1]
                    dt1 = datetime.datetime.strptime(dt_str,
                                                     DATESTAMP_PARSER_STR)
                except ValueError:
                    dt_str = None
                    dt1 = None

                if dt1:
                    data_file_paths = [
                        r.path for r in mass_records.values() if r.parent == dt_path
                    ]  # mass_list_dir(dt_path, False)
                    stored_data_dict[status_id][dt_str] = data_file_paths
    return stored_data_dict


def x_get_stored_data__mutmut_28(var_dict, mass_records):
    """
    Create a dictionary of listing what data is currently stored in the
    archive for this |MIP output variable|.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|.

    mass_records: dict
        Dictionary of mass records where keys are the record/archive paths and
        the values the corresponding MassRecord storing the properties of the
        MASS content of the respective record.

    Returns
    -------
    : dict
    A dictionary of the |output netCDF files| stored in the archive for this
    |MIP output variable|. The dictionary contains a dictionary for
    each of the states listed in DATA_PUBLICATION_STATUS_DICT. Each
    of those dictionaries has an entry for each datestamp version, which
    contains a list of the files present in the archive for that state
    and version.
    """
    stored_data_dict = {}
    root_path = var_dict['mass_path']
    for status_id, pub_status in list(DATA_PUBLICATION_STATUS_DICT.items()):
        state_path = os.path.join(root_path, pub_status)
        if state_path not in mass_records.keys():
            continue

        mass_record = mass_records[state_path]
        status_present = mass_record.is_dir
        if status_present:
            stored_data_dict[status_id] = {}
            datestamp_paths = [
                r.path for r in mass_records.values() if r.parent == state_path
            ]  # get children # mass_list_dir(state_path, False)

            for dt_path in datestamp_paths:
                try:
                    dt_str = os.path.split(dt_path)[-1]
                    dt1 = datetime.datetime.strptime(dt_str,
                                                     DATESTAMP_PARSER_STR)
                except ValueError:
                    dt_str = 'XXXX'
                    dt1 = None

                if dt1:
                    data_file_paths = [
                        r.path for r in mass_records.values() if r.parent == dt_path
                    ]  # mass_list_dir(dt_path, False)
                    stored_data_dict[status_id][dt_str] = data_file_paths
    return stored_data_dict


def x_get_stored_data__mutmut_29(var_dict, mass_records):
    """
    Create a dictionary of listing what data is currently stored in the
    archive for this |MIP output variable|.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|.

    mass_records: dict
        Dictionary of mass records where keys are the record/archive paths and
        the values the corresponding MassRecord storing the properties of the
        MASS content of the respective record.

    Returns
    -------
    : dict
    A dictionary of the |output netCDF files| stored in the archive for this
    |MIP output variable|. The dictionary contains a dictionary for
    each of the states listed in DATA_PUBLICATION_STATUS_DICT. Each
    of those dictionaries has an entry for each datestamp version, which
    contains a list of the files present in the archive for that state
    and version.
    """
    stored_data_dict = {}
    root_path = var_dict['mass_path']
    for status_id, pub_status in list(DATA_PUBLICATION_STATUS_DICT.items()):
        state_path = os.path.join(root_path, pub_status)
        if state_path not in mass_records.keys():
            continue

        mass_record = mass_records[state_path]
        status_present = mass_record.is_dir
        if status_present:
            stored_data_dict[status_id] = {}
            datestamp_paths = [
                r.path for r in mass_records.values() if r.parent == state_path
            ]  # get children # mass_list_dir(state_path, False)

            for dt_path in datestamp_paths:
                try:
                    dt_str = os.path.split(dt_path)[-1]
                    dt1 = datetime.datetime.strptime(dt_str,
                                                     DATESTAMP_PARSER_STR)
                except ValueError:
                    dt_str = ''
                    dt1 = ""

                if dt1:
                    data_file_paths = [
                        r.path for r in mass_records.values() if r.parent == dt_path
                    ]  # mass_list_dir(dt_path, False)
                    stored_data_dict[status_id][dt_str] = data_file_paths
    return stored_data_dict


def x_get_stored_data__mutmut_30(var_dict, mass_records):
    """
    Create a dictionary of listing what data is currently stored in the
    archive for this |MIP output variable|.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|.

    mass_records: dict
        Dictionary of mass records where keys are the record/archive paths and
        the values the corresponding MassRecord storing the properties of the
        MASS content of the respective record.

    Returns
    -------
    : dict
    A dictionary of the |output netCDF files| stored in the archive for this
    |MIP output variable|. The dictionary contains a dictionary for
    each of the states listed in DATA_PUBLICATION_STATUS_DICT. Each
    of those dictionaries has an entry for each datestamp version, which
    contains a list of the files present in the archive for that state
    and version.
    """
    stored_data_dict = {}
    root_path = var_dict['mass_path']
    for status_id, pub_status in list(DATA_PUBLICATION_STATUS_DICT.items()):
        state_path = os.path.join(root_path, pub_status)
        if state_path not in mass_records.keys():
            continue

        mass_record = mass_records[state_path]
        status_present = mass_record.is_dir
        if status_present:
            stored_data_dict[status_id] = {}
            datestamp_paths = [
                r.path for r in mass_records.values() if r.parent == state_path
            ]  # get children # mass_list_dir(state_path, False)

            for dt_path in datestamp_paths:
                try:
                    dt_str = os.path.split(dt_path)[-1]
                    dt1 = datetime.datetime.strptime(dt_str,
                                                     DATESTAMP_PARSER_STR)
                except ValueError:
                    dt_str = ''
                    dt1 = None

                if dt1:
                    data_file_paths = None  # mass_list_dir(dt_path, False)
                    stored_data_dict[status_id][dt_str] = data_file_paths
    return stored_data_dict


def x_get_stored_data__mutmut_31(var_dict, mass_records):
    """
    Create a dictionary of listing what data is currently stored in the
    archive for this |MIP output variable|.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|.

    mass_records: dict
        Dictionary of mass records where keys are the record/archive paths and
        the values the corresponding MassRecord storing the properties of the
        MASS content of the respective record.

    Returns
    -------
    : dict
    A dictionary of the |output netCDF files| stored in the archive for this
    |MIP output variable|. The dictionary contains a dictionary for
    each of the states listed in DATA_PUBLICATION_STATUS_DICT. Each
    of those dictionaries has an entry for each datestamp version, which
    contains a list of the files present in the archive for that state
    and version.
    """
    stored_data_dict = {}
    root_path = var_dict['mass_path']
    for status_id, pub_status in list(DATA_PUBLICATION_STATUS_DICT.items()):
        state_path = os.path.join(root_path, pub_status)
        if state_path not in mass_records.keys():
            continue

        mass_record = mass_records[state_path]
        status_present = mass_record.is_dir
        if status_present:
            stored_data_dict[status_id] = {}
            datestamp_paths = [
                r.path for r in mass_records.values() if r.parent == state_path
            ]  # get children # mass_list_dir(state_path, False)

            for dt_path in datestamp_paths:
                try:
                    dt_str = os.path.split(dt_path)[-1]
                    dt1 = datetime.datetime.strptime(dt_str,
                                                     DATESTAMP_PARSER_STR)
                except ValueError:
                    dt_str = ''
                    dt1 = None

                if dt1:
                    data_file_paths = [
                        r.path for r in mass_records.values() if r.parent != dt_path
                    ]  # mass_list_dir(dt_path, False)
                    stored_data_dict[status_id][dt_str] = data_file_paths
    return stored_data_dict


def x_get_stored_data__mutmut_32(var_dict, mass_records):
    """
    Create a dictionary of listing what data is currently stored in the
    archive for this |MIP output variable|.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|.

    mass_records: dict
        Dictionary of mass records where keys are the record/archive paths and
        the values the corresponding MassRecord storing the properties of the
        MASS content of the respective record.

    Returns
    -------
    : dict
    A dictionary of the |output netCDF files| stored in the archive for this
    |MIP output variable|. The dictionary contains a dictionary for
    each of the states listed in DATA_PUBLICATION_STATUS_DICT. Each
    of those dictionaries has an entry for each datestamp version, which
    contains a list of the files present in the archive for that state
    and version.
    """
    stored_data_dict = {}
    root_path = var_dict['mass_path']
    for status_id, pub_status in list(DATA_PUBLICATION_STATUS_DICT.items()):
        state_path = os.path.join(root_path, pub_status)
        if state_path not in mass_records.keys():
            continue

        mass_record = mass_records[state_path]
        status_present = mass_record.is_dir
        if status_present:
            stored_data_dict[status_id] = {}
            datestamp_paths = [
                r.path for r in mass_records.values() if r.parent == state_path
            ]  # get children # mass_list_dir(state_path, False)

            for dt_path in datestamp_paths:
                try:
                    dt_str = os.path.split(dt_path)[-1]
                    dt1 = datetime.datetime.strptime(dt_str,
                                                     DATESTAMP_PARSER_STR)
                except ValueError:
                    dt_str = ''
                    dt1 = None

                if dt1:
                    data_file_paths = [
                        r.path for r in mass_records.values() if r.parent == dt_path
                    ]  # mass_list_dir(dt_path, False)
                    stored_data_dict[status_id][dt_str] = None
    return stored_data_dict

x_get_stored_data__mutmut_mutants : ClassVar[MutantDict] = {
'x_get_stored_data__mutmut_1': x_get_stored_data__mutmut_1, 
    'x_get_stored_data__mutmut_2': x_get_stored_data__mutmut_2, 
    'x_get_stored_data__mutmut_3': x_get_stored_data__mutmut_3, 
    'x_get_stored_data__mutmut_4': x_get_stored_data__mutmut_4, 
    'x_get_stored_data__mutmut_5': x_get_stored_data__mutmut_5, 
    'x_get_stored_data__mutmut_6': x_get_stored_data__mutmut_6, 
    'x_get_stored_data__mutmut_7': x_get_stored_data__mutmut_7, 
    'x_get_stored_data__mutmut_8': x_get_stored_data__mutmut_8, 
    'x_get_stored_data__mutmut_9': x_get_stored_data__mutmut_9, 
    'x_get_stored_data__mutmut_10': x_get_stored_data__mutmut_10, 
    'x_get_stored_data__mutmut_11': x_get_stored_data__mutmut_11, 
    'x_get_stored_data__mutmut_12': x_get_stored_data__mutmut_12, 
    'x_get_stored_data__mutmut_13': x_get_stored_data__mutmut_13, 
    'x_get_stored_data__mutmut_14': x_get_stored_data__mutmut_14, 
    'x_get_stored_data__mutmut_15': x_get_stored_data__mutmut_15, 
    'x_get_stored_data__mutmut_16': x_get_stored_data__mutmut_16, 
    'x_get_stored_data__mutmut_17': x_get_stored_data__mutmut_17, 
    'x_get_stored_data__mutmut_18': x_get_stored_data__mutmut_18, 
    'x_get_stored_data__mutmut_19': x_get_stored_data__mutmut_19, 
    'x_get_stored_data__mutmut_20': x_get_stored_data__mutmut_20, 
    'x_get_stored_data__mutmut_21': x_get_stored_data__mutmut_21, 
    'x_get_stored_data__mutmut_22': x_get_stored_data__mutmut_22, 
    'x_get_stored_data__mutmut_23': x_get_stored_data__mutmut_23, 
    'x_get_stored_data__mutmut_24': x_get_stored_data__mutmut_24, 
    'x_get_stored_data__mutmut_25': x_get_stored_data__mutmut_25, 
    'x_get_stored_data__mutmut_26': x_get_stored_data__mutmut_26, 
    'x_get_stored_data__mutmut_27': x_get_stored_data__mutmut_27, 
    'x_get_stored_data__mutmut_28': x_get_stored_data__mutmut_28, 
    'x_get_stored_data__mutmut_29': x_get_stored_data__mutmut_29, 
    'x_get_stored_data__mutmut_30': x_get_stored_data__mutmut_30, 
    'x_get_stored_data__mutmut_31': x_get_stored_data__mutmut_31, 
    'x_get_stored_data__mutmut_32': x_get_stored_data__mutmut_32
}

def get_stored_data(*args, **kwargs):
    result = _mutmut_trampoline(x_get_stored_data__mutmut_orig, x_get_stored_data__mutmut_mutants, args, kwargs)
    return result 

get_stored_data.__signature__ = _mutmut_signature(x_get_stored_data__mutmut_orig)
x_get_stored_data__mutmut_orig.__name__ = 'x_get_stored_data'


def x_filter_archived_files__mutmut_orig(var_dict):
    """
    Check which of the files to be archived are already present in the archive
    in the embargoed (pre-publication) state, and remove those files from the
    list of files to archive.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|.

    Returns
    -------
    : dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|, with the output files that do not need
        to be archived removed from the mip_output_files dictionary
        member.

    """
    files_to_be_stored = var_dict['mip_output_files']
    try:
        files_already_stored = var_dict['stored_data']['EMBARGOED'][
            var_dict['new_datestamp']]
        filenames_already_stored = [os.path.split(p1)[-1] for p1 in
                                    files_already_stored]

    except KeyError:
        # If files are not there where we expect, don't do any filtering.
        return var_dict
    # compare the filenames (not whole paths) of the files in the list
    # to be archived with those already in the archive.
    filtered_files = [p1 for p1 in files_to_be_stored
                      if os.path.split(p1)[-1] not in filenames_already_stored]
    var_dict['mip_output_files'] = filtered_files
    return var_dict


def x_filter_archived_files__mutmut_1(var_dict):
    """
    Check which of the files to be archived are already present in the archive
    in the embargoed (pre-publication) state, and remove those files from the
    list of files to archive.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|.

    Returns
    -------
    : dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|, with the output files that do not need
        to be archived removed from the mip_output_files dictionary
        member.

    """
    files_to_be_stored = None
    try:
        files_already_stored = var_dict['stored_data']['EMBARGOED'][
            var_dict['new_datestamp']]
        filenames_already_stored = [os.path.split(p1)[-1] for p1 in
                                    files_already_stored]

    except KeyError:
        # If files are not there where we expect, don't do any filtering.
        return var_dict
    # compare the filenames (not whole paths) of the files in the list
    # to be archived with those already in the archive.
    filtered_files = [p1 for p1 in files_to_be_stored
                      if os.path.split(p1)[-1] not in filenames_already_stored]
    var_dict['mip_output_files'] = filtered_files
    return var_dict


def x_filter_archived_files__mutmut_2(var_dict):
    """
    Check which of the files to be archived are already present in the archive
    in the embargoed (pre-publication) state, and remove those files from the
    list of files to archive.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|.

    Returns
    -------
    : dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|, with the output files that do not need
        to be archived removed from the mip_output_files dictionary
        member.

    """
    files_to_be_stored = var_dict['XXmip_output_filesXX']
    try:
        files_already_stored = var_dict['stored_data']['EMBARGOED'][
            var_dict['new_datestamp']]
        filenames_already_stored = [os.path.split(p1)[-1] for p1 in
                                    files_already_stored]

    except KeyError:
        # If files are not there where we expect, don't do any filtering.
        return var_dict
    # compare the filenames (not whole paths) of the files in the list
    # to be archived with those already in the archive.
    filtered_files = [p1 for p1 in files_to_be_stored
                      if os.path.split(p1)[-1] not in filenames_already_stored]
    var_dict['mip_output_files'] = filtered_files
    return var_dict


def x_filter_archived_files__mutmut_3(var_dict):
    """
    Check which of the files to be archived are already present in the archive
    in the embargoed (pre-publication) state, and remove those files from the
    list of files to archive.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|.

    Returns
    -------
    : dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|, with the output files that do not need
        to be archived removed from the mip_output_files dictionary
        member.

    """
    files_to_be_stored = var_dict['MIP_OUTPUT_FILES']
    try:
        files_already_stored = var_dict['stored_data']['EMBARGOED'][
            var_dict['new_datestamp']]
        filenames_already_stored = [os.path.split(p1)[-1] for p1 in
                                    files_already_stored]

    except KeyError:
        # If files are not there where we expect, don't do any filtering.
        return var_dict
    # compare the filenames (not whole paths) of the files in the list
    # to be archived with those already in the archive.
    filtered_files = [p1 for p1 in files_to_be_stored
                      if os.path.split(p1)[-1] not in filenames_already_stored]
    var_dict['mip_output_files'] = filtered_files
    return var_dict


def x_filter_archived_files__mutmut_4(var_dict):
    """
    Check which of the files to be archived are already present in the archive
    in the embargoed (pre-publication) state, and remove those files from the
    list of files to archive.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|.

    Returns
    -------
    : dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|, with the output files that do not need
        to be archived removed from the mip_output_files dictionary
        member.

    """
    files_to_be_stored = var_dict['mip_output_files']
    try:
        files_already_stored = None
        filenames_already_stored = [os.path.split(p1)[-1] for p1 in
                                    files_already_stored]

    except KeyError:
        # If files are not there where we expect, don't do any filtering.
        return var_dict
    # compare the filenames (not whole paths) of the files in the list
    # to be archived with those already in the archive.
    filtered_files = [p1 for p1 in files_to_be_stored
                      if os.path.split(p1)[-1] not in filenames_already_stored]
    var_dict['mip_output_files'] = filtered_files
    return var_dict


def x_filter_archived_files__mutmut_5(var_dict):
    """
    Check which of the files to be archived are already present in the archive
    in the embargoed (pre-publication) state, and remove those files from the
    list of files to archive.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|.

    Returns
    -------
    : dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|, with the output files that do not need
        to be archived removed from the mip_output_files dictionary
        member.

    """
    files_to_be_stored = var_dict['mip_output_files']
    try:
        files_already_stored = var_dict['XXstored_dataXX']['EMBARGOED'][
            var_dict['new_datestamp']]
        filenames_already_stored = [os.path.split(p1)[-1] for p1 in
                                    files_already_stored]

    except KeyError:
        # If files are not there where we expect, don't do any filtering.
        return var_dict
    # compare the filenames (not whole paths) of the files in the list
    # to be archived with those already in the archive.
    filtered_files = [p1 for p1 in files_to_be_stored
                      if os.path.split(p1)[-1] not in filenames_already_stored]
    var_dict['mip_output_files'] = filtered_files
    return var_dict


def x_filter_archived_files__mutmut_6(var_dict):
    """
    Check which of the files to be archived are already present in the archive
    in the embargoed (pre-publication) state, and remove those files from the
    list of files to archive.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|.

    Returns
    -------
    : dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|, with the output files that do not need
        to be archived removed from the mip_output_files dictionary
        member.

    """
    files_to_be_stored = var_dict['mip_output_files']
    try:
        files_already_stored = var_dict['STORED_DATA']['EMBARGOED'][
            var_dict['new_datestamp']]
        filenames_already_stored = [os.path.split(p1)[-1] for p1 in
                                    files_already_stored]

    except KeyError:
        # If files are not there where we expect, don't do any filtering.
        return var_dict
    # compare the filenames (not whole paths) of the files in the list
    # to be archived with those already in the archive.
    filtered_files = [p1 for p1 in files_to_be_stored
                      if os.path.split(p1)[-1] not in filenames_already_stored]
    var_dict['mip_output_files'] = filtered_files
    return var_dict


def x_filter_archived_files__mutmut_7(var_dict):
    """
    Check which of the files to be archived are already present in the archive
    in the embargoed (pre-publication) state, and remove those files from the
    list of files to archive.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|.

    Returns
    -------
    : dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|, with the output files that do not need
        to be archived removed from the mip_output_files dictionary
        member.

    """
    files_to_be_stored = var_dict['mip_output_files']
    try:
        files_already_stored = var_dict['stored_data']['XXEMBARGOEDXX'][
            var_dict['new_datestamp']]
        filenames_already_stored = [os.path.split(p1)[-1] for p1 in
                                    files_already_stored]

    except KeyError:
        # If files are not there where we expect, don't do any filtering.
        return var_dict
    # compare the filenames (not whole paths) of the files in the list
    # to be archived with those already in the archive.
    filtered_files = [p1 for p1 in files_to_be_stored
                      if os.path.split(p1)[-1] not in filenames_already_stored]
    var_dict['mip_output_files'] = filtered_files
    return var_dict


def x_filter_archived_files__mutmut_8(var_dict):
    """
    Check which of the files to be archived are already present in the archive
    in the embargoed (pre-publication) state, and remove those files from the
    list of files to archive.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|.

    Returns
    -------
    : dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|, with the output files that do not need
        to be archived removed from the mip_output_files dictionary
        member.

    """
    files_to_be_stored = var_dict['mip_output_files']
    try:
        files_already_stored = var_dict['stored_data']['embargoed'][
            var_dict['new_datestamp']]
        filenames_already_stored = [os.path.split(p1)[-1] for p1 in
                                    files_already_stored]

    except KeyError:
        # If files are not there where we expect, don't do any filtering.
        return var_dict
    # compare the filenames (not whole paths) of the files in the list
    # to be archived with those already in the archive.
    filtered_files = [p1 for p1 in files_to_be_stored
                      if os.path.split(p1)[-1] not in filenames_already_stored]
    var_dict['mip_output_files'] = filtered_files
    return var_dict


def x_filter_archived_files__mutmut_9(var_dict):
    """
    Check which of the files to be archived are already present in the archive
    in the embargoed (pre-publication) state, and remove those files from the
    list of files to archive.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|.

    Returns
    -------
    : dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|, with the output files that do not need
        to be archived removed from the mip_output_files dictionary
        member.

    """
    files_to_be_stored = var_dict['mip_output_files']
    try:
        files_already_stored = var_dict['stored_data']['EMBARGOED'][
            var_dict['XXnew_datestampXX']]
        filenames_already_stored = [os.path.split(p1)[-1] for p1 in
                                    files_already_stored]

    except KeyError:
        # If files are not there where we expect, don't do any filtering.
        return var_dict
    # compare the filenames (not whole paths) of the files in the list
    # to be archived with those already in the archive.
    filtered_files = [p1 for p1 in files_to_be_stored
                      if os.path.split(p1)[-1] not in filenames_already_stored]
    var_dict['mip_output_files'] = filtered_files
    return var_dict


def x_filter_archived_files__mutmut_10(var_dict):
    """
    Check which of the files to be archived are already present in the archive
    in the embargoed (pre-publication) state, and remove those files from the
    list of files to archive.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|.

    Returns
    -------
    : dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|, with the output files that do not need
        to be archived removed from the mip_output_files dictionary
        member.

    """
    files_to_be_stored = var_dict['mip_output_files']
    try:
        files_already_stored = var_dict['stored_data']['EMBARGOED'][
            var_dict['NEW_DATESTAMP']]
        filenames_already_stored = [os.path.split(p1)[-1] for p1 in
                                    files_already_stored]

    except KeyError:
        # If files are not there where we expect, don't do any filtering.
        return var_dict
    # compare the filenames (not whole paths) of the files in the list
    # to be archived with those already in the archive.
    filtered_files = [p1 for p1 in files_to_be_stored
                      if os.path.split(p1)[-1] not in filenames_already_stored]
    var_dict['mip_output_files'] = filtered_files
    return var_dict


def x_filter_archived_files__mutmut_11(var_dict):
    """
    Check which of the files to be archived are already present in the archive
    in the embargoed (pre-publication) state, and remove those files from the
    list of files to archive.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|.

    Returns
    -------
    : dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|, with the output files that do not need
        to be archived removed from the mip_output_files dictionary
        member.

    """
    files_to_be_stored = var_dict['mip_output_files']
    try:
        files_already_stored = var_dict['stored_data']['EMBARGOED'][
            var_dict['new_datestamp']]
        filenames_already_stored = None

    except KeyError:
        # If files are not there where we expect, don't do any filtering.
        return var_dict
    # compare the filenames (not whole paths) of the files in the list
    # to be archived with those already in the archive.
    filtered_files = [p1 for p1 in files_to_be_stored
                      if os.path.split(p1)[-1] not in filenames_already_stored]
    var_dict['mip_output_files'] = filtered_files
    return var_dict


def x_filter_archived_files__mutmut_12(var_dict):
    """
    Check which of the files to be archived are already present in the archive
    in the embargoed (pre-publication) state, and remove those files from the
    list of files to archive.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|.

    Returns
    -------
    : dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|, with the output files that do not need
        to be archived removed from the mip_output_files dictionary
        member.

    """
    files_to_be_stored = var_dict['mip_output_files']
    try:
        files_already_stored = var_dict['stored_data']['EMBARGOED'][
            var_dict['new_datestamp']]
        filenames_already_stored = [os.path.split(None)[-1] for p1 in
                                    files_already_stored]

    except KeyError:
        # If files are not there where we expect, don't do any filtering.
        return var_dict
    # compare the filenames (not whole paths) of the files in the list
    # to be archived with those already in the archive.
    filtered_files = [p1 for p1 in files_to_be_stored
                      if os.path.split(p1)[-1] not in filenames_already_stored]
    var_dict['mip_output_files'] = filtered_files
    return var_dict


def x_filter_archived_files__mutmut_13(var_dict):
    """
    Check which of the files to be archived are already present in the archive
    in the embargoed (pre-publication) state, and remove those files from the
    list of files to archive.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|.

    Returns
    -------
    : dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|, with the output files that do not need
        to be archived removed from the mip_output_files dictionary
        member.

    """
    files_to_be_stored = var_dict['mip_output_files']
    try:
        files_already_stored = var_dict['stored_data']['EMBARGOED'][
            var_dict['new_datestamp']]
        filenames_already_stored = [os.path.split(p1)[+1] for p1 in
                                    files_already_stored]

    except KeyError:
        # If files are not there where we expect, don't do any filtering.
        return var_dict
    # compare the filenames (not whole paths) of the files in the list
    # to be archived with those already in the archive.
    filtered_files = [p1 for p1 in files_to_be_stored
                      if os.path.split(p1)[-1] not in filenames_already_stored]
    var_dict['mip_output_files'] = filtered_files
    return var_dict


def x_filter_archived_files__mutmut_14(var_dict):
    """
    Check which of the files to be archived are already present in the archive
    in the embargoed (pre-publication) state, and remove those files from the
    list of files to archive.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|.

    Returns
    -------
    : dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|, with the output files that do not need
        to be archived removed from the mip_output_files dictionary
        member.

    """
    files_to_be_stored = var_dict['mip_output_files']
    try:
        files_already_stored = var_dict['stored_data']['EMBARGOED'][
            var_dict['new_datestamp']]
        filenames_already_stored = [os.path.split(p1)[-2] for p1 in
                                    files_already_stored]

    except KeyError:
        # If files are not there where we expect, don't do any filtering.
        return var_dict
    # compare the filenames (not whole paths) of the files in the list
    # to be archived with those already in the archive.
    filtered_files = [p1 for p1 in files_to_be_stored
                      if os.path.split(p1)[-1] not in filenames_already_stored]
    var_dict['mip_output_files'] = filtered_files
    return var_dict


def x_filter_archived_files__mutmut_15(var_dict):
    """
    Check which of the files to be archived are already present in the archive
    in the embargoed (pre-publication) state, and remove those files from the
    list of files to archive.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|.

    Returns
    -------
    : dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|, with the output files that do not need
        to be archived removed from the mip_output_files dictionary
        member.

    """
    files_to_be_stored = var_dict['mip_output_files']
    try:
        files_already_stored = var_dict['stored_data']['EMBARGOED'][
            var_dict['new_datestamp']]
        filenames_already_stored = [os.path.split(p1)[-1] for p1 in
                                    files_already_stored]

    except KeyError:
        # If files are not there where we expect, don't do any filtering.
        return var_dict
    # compare the filenames (not whole paths) of the files in the list
    # to be archived with those already in the archive.
    filtered_files = None
    var_dict['mip_output_files'] = filtered_files
    return var_dict


def x_filter_archived_files__mutmut_16(var_dict):
    """
    Check which of the files to be archived are already present in the archive
    in the embargoed (pre-publication) state, and remove those files from the
    list of files to archive.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|.

    Returns
    -------
    : dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|, with the output files that do not need
        to be archived removed from the mip_output_files dictionary
        member.

    """
    files_to_be_stored = var_dict['mip_output_files']
    try:
        files_already_stored = var_dict['stored_data']['EMBARGOED'][
            var_dict['new_datestamp']]
        filenames_already_stored = [os.path.split(p1)[-1] for p1 in
                                    files_already_stored]

    except KeyError:
        # If files are not there where we expect, don't do any filtering.
        return var_dict
    # compare the filenames (not whole paths) of the files in the list
    # to be archived with those already in the archive.
    filtered_files = [p1 for p1 in files_to_be_stored
                      if os.path.split(None)[-1] not in filenames_already_stored]
    var_dict['mip_output_files'] = filtered_files
    return var_dict


def x_filter_archived_files__mutmut_17(var_dict):
    """
    Check which of the files to be archived are already present in the archive
    in the embargoed (pre-publication) state, and remove those files from the
    list of files to archive.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|.

    Returns
    -------
    : dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|, with the output files that do not need
        to be archived removed from the mip_output_files dictionary
        member.

    """
    files_to_be_stored = var_dict['mip_output_files']
    try:
        files_already_stored = var_dict['stored_data']['EMBARGOED'][
            var_dict['new_datestamp']]
        filenames_already_stored = [os.path.split(p1)[-1] for p1 in
                                    files_already_stored]

    except KeyError:
        # If files are not there where we expect, don't do any filtering.
        return var_dict
    # compare the filenames (not whole paths) of the files in the list
    # to be archived with those already in the archive.
    filtered_files = [p1 for p1 in files_to_be_stored
                      if os.path.split(p1)[+1] not in filenames_already_stored]
    var_dict['mip_output_files'] = filtered_files
    return var_dict


def x_filter_archived_files__mutmut_18(var_dict):
    """
    Check which of the files to be archived are already present in the archive
    in the embargoed (pre-publication) state, and remove those files from the
    list of files to archive.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|.

    Returns
    -------
    : dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|, with the output files that do not need
        to be archived removed from the mip_output_files dictionary
        member.

    """
    files_to_be_stored = var_dict['mip_output_files']
    try:
        files_already_stored = var_dict['stored_data']['EMBARGOED'][
            var_dict['new_datestamp']]
        filenames_already_stored = [os.path.split(p1)[-1] for p1 in
                                    files_already_stored]

    except KeyError:
        # If files are not there where we expect, don't do any filtering.
        return var_dict
    # compare the filenames (not whole paths) of the files in the list
    # to be archived with those already in the archive.
    filtered_files = [p1 for p1 in files_to_be_stored
                      if os.path.split(p1)[-2] not in filenames_already_stored]
    var_dict['mip_output_files'] = filtered_files
    return var_dict


def x_filter_archived_files__mutmut_19(var_dict):
    """
    Check which of the files to be archived are already present in the archive
    in the embargoed (pre-publication) state, and remove those files from the
    list of files to archive.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|.

    Returns
    -------
    : dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|, with the output files that do not need
        to be archived removed from the mip_output_files dictionary
        member.

    """
    files_to_be_stored = var_dict['mip_output_files']
    try:
        files_already_stored = var_dict['stored_data']['EMBARGOED'][
            var_dict['new_datestamp']]
        filenames_already_stored = [os.path.split(p1)[-1] for p1 in
                                    files_already_stored]

    except KeyError:
        # If files are not there where we expect, don't do any filtering.
        return var_dict
    # compare the filenames (not whole paths) of the files in the list
    # to be archived with those already in the archive.
    filtered_files = [p1 for p1 in files_to_be_stored
                      if os.path.split(p1)[-1] in filenames_already_stored]
    var_dict['mip_output_files'] = filtered_files
    return var_dict


def x_filter_archived_files__mutmut_20(var_dict):
    """
    Check which of the files to be archived are already present in the archive
    in the embargoed (pre-publication) state, and remove those files from the
    list of files to archive.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|.

    Returns
    -------
    : dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|, with the output files that do not need
        to be archived removed from the mip_output_files dictionary
        member.

    """
    files_to_be_stored = var_dict['mip_output_files']
    try:
        files_already_stored = var_dict['stored_data']['EMBARGOED'][
            var_dict['new_datestamp']]
        filenames_already_stored = [os.path.split(p1)[-1] for p1 in
                                    files_already_stored]

    except KeyError:
        # If files are not there where we expect, don't do any filtering.
        return var_dict
    # compare the filenames (not whole paths) of the files in the list
    # to be archived with those already in the archive.
    filtered_files = [p1 for p1 in files_to_be_stored
                      if os.path.split(p1)[-1] not in filenames_already_stored]
    var_dict['mip_output_files'] = None
    return var_dict


def x_filter_archived_files__mutmut_21(var_dict):
    """
    Check which of the files to be archived are already present in the archive
    in the embargoed (pre-publication) state, and remove those files from the
    list of files to archive.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|.

    Returns
    -------
    : dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|, with the output files that do not need
        to be archived removed from the mip_output_files dictionary
        member.

    """
    files_to_be_stored = var_dict['mip_output_files']
    try:
        files_already_stored = var_dict['stored_data']['EMBARGOED'][
            var_dict['new_datestamp']]
        filenames_already_stored = [os.path.split(p1)[-1] for p1 in
                                    files_already_stored]

    except KeyError:
        # If files are not there where we expect, don't do any filtering.
        return var_dict
    # compare the filenames (not whole paths) of the files in the list
    # to be archived with those already in the archive.
    filtered_files = [p1 for p1 in files_to_be_stored
                      if os.path.split(p1)[-1] not in filenames_already_stored]
    var_dict['XXmip_output_filesXX'] = filtered_files
    return var_dict


def x_filter_archived_files__mutmut_22(var_dict):
    """
    Check which of the files to be archived are already present in the archive
    in the embargoed (pre-publication) state, and remove those files from the
    list of files to archive.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|.

    Returns
    -------
    : dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|, with the output files that do not need
        to be archived removed from the mip_output_files dictionary
        member.

    """
    files_to_be_stored = var_dict['mip_output_files']
    try:
        files_already_stored = var_dict['stored_data']['EMBARGOED'][
            var_dict['new_datestamp']]
        filenames_already_stored = [os.path.split(p1)[-1] for p1 in
                                    files_already_stored]

    except KeyError:
        # If files are not there where we expect, don't do any filtering.
        return var_dict
    # compare the filenames (not whole paths) of the files in the list
    # to be archived with those already in the archive.
    filtered_files = [p1 for p1 in files_to_be_stored
                      if os.path.split(p1)[-1] not in filenames_already_stored]
    var_dict['MIP_OUTPUT_FILES'] = filtered_files
    return var_dict

x_filter_archived_files__mutmut_mutants : ClassVar[MutantDict] = {
'x_filter_archived_files__mutmut_1': x_filter_archived_files__mutmut_1, 
    'x_filter_archived_files__mutmut_2': x_filter_archived_files__mutmut_2, 
    'x_filter_archived_files__mutmut_3': x_filter_archived_files__mutmut_3, 
    'x_filter_archived_files__mutmut_4': x_filter_archived_files__mutmut_4, 
    'x_filter_archived_files__mutmut_5': x_filter_archived_files__mutmut_5, 
    'x_filter_archived_files__mutmut_6': x_filter_archived_files__mutmut_6, 
    'x_filter_archived_files__mutmut_7': x_filter_archived_files__mutmut_7, 
    'x_filter_archived_files__mutmut_8': x_filter_archived_files__mutmut_8, 
    'x_filter_archived_files__mutmut_9': x_filter_archived_files__mutmut_9, 
    'x_filter_archived_files__mutmut_10': x_filter_archived_files__mutmut_10, 
    'x_filter_archived_files__mutmut_11': x_filter_archived_files__mutmut_11, 
    'x_filter_archived_files__mutmut_12': x_filter_archived_files__mutmut_12, 
    'x_filter_archived_files__mutmut_13': x_filter_archived_files__mutmut_13, 
    'x_filter_archived_files__mutmut_14': x_filter_archived_files__mutmut_14, 
    'x_filter_archived_files__mutmut_15': x_filter_archived_files__mutmut_15, 
    'x_filter_archived_files__mutmut_16': x_filter_archived_files__mutmut_16, 
    'x_filter_archived_files__mutmut_17': x_filter_archived_files__mutmut_17, 
    'x_filter_archived_files__mutmut_18': x_filter_archived_files__mutmut_18, 
    'x_filter_archived_files__mutmut_19': x_filter_archived_files__mutmut_19, 
    'x_filter_archived_files__mutmut_20': x_filter_archived_files__mutmut_20, 
    'x_filter_archived_files__mutmut_21': x_filter_archived_files__mutmut_21, 
    'x_filter_archived_files__mutmut_22': x_filter_archived_files__mutmut_22
}

def filter_archived_files(*args, **kwargs):
    result = _mutmut_trampoline(x_filter_archived_files__mutmut_orig, x_filter_archived_files__mutmut_mutants, args, kwargs)
    return result 

filter_archived_files.__signature__ = _mutmut_signature(x_filter_archived_files__mutmut_orig)
x_filter_archived_files__mutmut_orig.__name__ = 'x_filter_archived_files'


DATA_FILES_FILTERS = {'PROCESSING_CONTINUATION': filter_archived_files}


def x_filter_data_files__mutmut_orig(var_dict):
    """
    Apply any filter to the list of files to be processed specific to the
    type of archiving operation to be performed.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|.

    Returns
    -------
    : dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|, with the output files that do not need
        to be archived removed from the mip_output_files dictionary
        member.
    """
    try:
        preproc_cmd = DATA_FILES_FILTERS[var_dict['mass_status']]
        preproc_cmd(var_dict)
    except KeyError:
        pass  # If no command found, skip filter step
    return var_dict


def x_filter_data_files__mutmut_1(var_dict):
    """
    Apply any filter to the list of files to be processed specific to the
    type of archiving operation to be performed.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|.

    Returns
    -------
    : dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|, with the output files that do not need
        to be archived removed from the mip_output_files dictionary
        member.
    """
    try:
        preproc_cmd = None
        preproc_cmd(var_dict)
    except KeyError:
        pass  # If no command found, skip filter step
    return var_dict


def x_filter_data_files__mutmut_2(var_dict):
    """
    Apply any filter to the list of files to be processed specific to the
    type of archiving operation to be performed.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|.

    Returns
    -------
    : dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|, with the output files that do not need
        to be archived removed from the mip_output_files dictionary
        member.
    """
    try:
        preproc_cmd = DATA_FILES_FILTERS[var_dict['XXmass_statusXX']]
        preproc_cmd(var_dict)
    except KeyError:
        pass  # If no command found, skip filter step
    return var_dict


def x_filter_data_files__mutmut_3(var_dict):
    """
    Apply any filter to the list of files to be processed specific to the
    type of archiving operation to be performed.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|.

    Returns
    -------
    : dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|, with the output files that do not need
        to be archived removed from the mip_output_files dictionary
        member.
    """
    try:
        preproc_cmd = DATA_FILES_FILTERS[var_dict['MASS_STATUS']]
        preproc_cmd(var_dict)
    except KeyError:
        pass  # If no command found, skip filter step
    return var_dict


def x_filter_data_files__mutmut_4(var_dict):
    """
    Apply any filter to the list of files to be processed specific to the
    type of archiving operation to be performed.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|.

    Returns
    -------
    : dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|, with the output files that do not need
        to be archived removed from the mip_output_files dictionary
        member.
    """
    try:
        preproc_cmd = DATA_FILES_FILTERS[var_dict['mass_status']]
        preproc_cmd(None)
    except KeyError:
        pass  # If no command found, skip filter step
    return var_dict

x_filter_data_files__mutmut_mutants : ClassVar[MutantDict] = {
'x_filter_data_files__mutmut_1': x_filter_data_files__mutmut_1, 
    'x_filter_data_files__mutmut_2': x_filter_data_files__mutmut_2, 
    'x_filter_data_files__mutmut_3': x_filter_data_files__mutmut_3, 
    'x_filter_data_files__mutmut_4': x_filter_data_files__mutmut_4
}

def filter_data_files(*args, **kwargs):
    result = _mutmut_trampoline(x_filter_data_files__mutmut_orig, x_filter_data_files__mutmut_mutants, args, kwargs)
    return result 

filter_data_files.__signature__ = _mutmut_signature(x_filter_data_files__mutmut_orig)
x_filter_data_files__mutmut_orig.__name__ = 'x_filter_data_files'


def x__write_superseded_info_file__mutmut_orig(files_to_move, mass_dest, log_path):
    """
    Write out a file to a temporary directory with information about
    what files have been moved in mass as part of appending data
    to previously published data.
    """
    logger = logging.getLogger(__name__)
    output_msg = '''The following files were moved to a new datestamp when
    further data was appended to this dataset:
    Files moved:
    {data_files}
    New location:
    {mass_dest}
    '''.format(data_files='\n'.join(files_to_move),
               mass_dest=mass_dest)
    logger.debug('Contents of info file:\n')
    logger.debug(output_msg)
    with open(log_path, 'w') as log_file:
        log_file.write(output_msg)


def x__write_superseded_info_file__mutmut_1(files_to_move, mass_dest, log_path):
    """
    Write out a file to a temporary directory with information about
    what files have been moved in mass as part of appending data
    to previously published data.
    """
    logger = None
    output_msg = '''The following files were moved to a new datestamp when
    further data was appended to this dataset:
    Files moved:
    {data_files}
    New location:
    {mass_dest}
    '''.format(data_files='\n'.join(files_to_move),
               mass_dest=mass_dest)
    logger.debug('Contents of info file:\n')
    logger.debug(output_msg)
    with open(log_path, 'w') as log_file:
        log_file.write(output_msg)


def x__write_superseded_info_file__mutmut_2(files_to_move, mass_dest, log_path):
    """
    Write out a file to a temporary directory with information about
    what files have been moved in mass as part of appending data
    to previously published data.
    """
    logger = logging.getLogger(None)
    output_msg = '''The following files were moved to a new datestamp when
    further data was appended to this dataset:
    Files moved:
    {data_files}
    New location:
    {mass_dest}
    '''.format(data_files='\n'.join(files_to_move),
               mass_dest=mass_dest)
    logger.debug('Contents of info file:\n')
    logger.debug(output_msg)
    with open(log_path, 'w') as log_file:
        log_file.write(output_msg)


def x__write_superseded_info_file__mutmut_3(files_to_move, mass_dest, log_path):
    """
    Write out a file to a temporary directory with information about
    what files have been moved in mass as part of appending data
    to previously published data.
    """
    logger = logging.getLogger(__name__)
    output_msg = None
    logger.debug('Contents of info file:\n')
    logger.debug(output_msg)
    with open(log_path, 'w') as log_file:
        log_file.write(output_msg)


def x__write_superseded_info_file__mutmut_4(files_to_move, mass_dest, log_path):
    """
    Write out a file to a temporary directory with information about
    what files have been moved in mass as part of appending data
    to previously published data.
    """
    logger = logging.getLogger(__name__)
    output_msg = '''The following files were moved to a new datestamp when
    further data was appended to this dataset:
    Files moved:
    {data_files}
    New location:
    {mass_dest}
    '''.format(data_files=None,
               mass_dest=mass_dest)
    logger.debug('Contents of info file:\n')
    logger.debug(output_msg)
    with open(log_path, 'w') as log_file:
        log_file.write(output_msg)


def x__write_superseded_info_file__mutmut_5(files_to_move, mass_dest, log_path):
    """
    Write out a file to a temporary directory with information about
    what files have been moved in mass as part of appending data
    to previously published data.
    """
    logger = logging.getLogger(__name__)
    output_msg = '''The following files were moved to a new datestamp when
    further data was appended to this dataset:
    Files moved:
    {data_files}
    New location:
    {mass_dest}
    '''.format(data_files='\n'.join(files_to_move),
               mass_dest=None)
    logger.debug('Contents of info file:\n')
    logger.debug(output_msg)
    with open(log_path, 'w') as log_file:
        log_file.write(output_msg)


def x__write_superseded_info_file__mutmut_6(files_to_move, mass_dest, log_path):
    """
    Write out a file to a temporary directory with information about
    what files have been moved in mass as part of appending data
    to previously published data.
    """
    logger = logging.getLogger(__name__)
    output_msg = '''The following files were moved to a new datestamp when
    further data was appended to this dataset:
    Files moved:
    {data_files}
    New location:
    {mass_dest}
    '''.format(mass_dest=mass_dest)
    logger.debug('Contents of info file:\n')
    logger.debug(output_msg)
    with open(log_path, 'w') as log_file:
        log_file.write(output_msg)


def x__write_superseded_info_file__mutmut_7(files_to_move, mass_dest, log_path):
    """
    Write out a file to a temporary directory with information about
    what files have been moved in mass as part of appending data
    to previously published data.
    """
    logger = logging.getLogger(__name__)
    output_msg = '''The following files were moved to a new datestamp when
    further data was appended to this dataset:
    Files moved:
    {data_files}
    New location:
    {mass_dest}
    '''.format(data_files='\n'.join(files_to_move),
               )
    logger.debug('Contents of info file:\n')
    logger.debug(output_msg)
    with open(log_path, 'w') as log_file:
        log_file.write(output_msg)


def x__write_superseded_info_file__mutmut_8(files_to_move, mass_dest, log_path):
    """
    Write out a file to a temporary directory with information about
    what files have been moved in mass as part of appending data
    to previously published data.
    """
    logger = logging.getLogger(__name__)
    output_msg = '''The following files were moved to a new datestamp when
    further data was appended to this dataset:
    Files moved:
    {data_files}
    New location:
    {mass_dest}
    '''.format(data_files='\n'.join(None),
               mass_dest=mass_dest)
    logger.debug('Contents of info file:\n')
    logger.debug(output_msg)
    with open(log_path, 'w') as log_file:
        log_file.write(output_msg)


def x__write_superseded_info_file__mutmut_9(files_to_move, mass_dest, log_path):
    """
    Write out a file to a temporary directory with information about
    what files have been moved in mass as part of appending data
    to previously published data.
    """
    logger = logging.getLogger(__name__)
    output_msg = '''The following files were moved to a new datestamp when
    further data was appended to this dataset:
    Files moved:
    {data_files}
    New location:
    {mass_dest}
    '''.format(data_files='XX\nXX'.join(files_to_move),
               mass_dest=mass_dest)
    logger.debug('Contents of info file:\n')
    logger.debug(output_msg)
    with open(log_path, 'w') as log_file:
        log_file.write(output_msg)


def x__write_superseded_info_file__mutmut_10(files_to_move, mass_dest, log_path):
    """
    Write out a file to a temporary directory with information about
    what files have been moved in mass as part of appending data
    to previously published data.
    """
    logger = logging.getLogger(__name__)
    output_msg = '''The following files were moved to a new datestamp when
    further data was appended to this dataset:
    Files moved:
    {data_files}
    New location:
    {mass_dest}
    '''.format(data_files='\n'.join(files_to_move),
               mass_dest=mass_dest)
    logger.debug(None)
    logger.debug(output_msg)
    with open(log_path, 'w') as log_file:
        log_file.write(output_msg)


def x__write_superseded_info_file__mutmut_11(files_to_move, mass_dest, log_path):
    """
    Write out a file to a temporary directory with information about
    what files have been moved in mass as part of appending data
    to previously published data.
    """
    logger = logging.getLogger(__name__)
    output_msg = '''The following files were moved to a new datestamp when
    further data was appended to this dataset:
    Files moved:
    {data_files}
    New location:
    {mass_dest}
    '''.format(data_files='\n'.join(files_to_move),
               mass_dest=mass_dest)
    logger.debug('XXContents of info file:\nXX')
    logger.debug(output_msg)
    with open(log_path, 'w') as log_file:
        log_file.write(output_msg)


def x__write_superseded_info_file__mutmut_12(files_to_move, mass_dest, log_path):
    """
    Write out a file to a temporary directory with information about
    what files have been moved in mass as part of appending data
    to previously published data.
    """
    logger = logging.getLogger(__name__)
    output_msg = '''The following files were moved to a new datestamp when
    further data was appended to this dataset:
    Files moved:
    {data_files}
    New location:
    {mass_dest}
    '''.format(data_files='\n'.join(files_to_move),
               mass_dest=mass_dest)
    logger.debug('contents of info file:\n')
    logger.debug(output_msg)
    with open(log_path, 'w') as log_file:
        log_file.write(output_msg)


def x__write_superseded_info_file__mutmut_13(files_to_move, mass_dest, log_path):
    """
    Write out a file to a temporary directory with information about
    what files have been moved in mass as part of appending data
    to previously published data.
    """
    logger = logging.getLogger(__name__)
    output_msg = '''The following files were moved to a new datestamp when
    further data was appended to this dataset:
    Files moved:
    {data_files}
    New location:
    {mass_dest}
    '''.format(data_files='\n'.join(files_to_move),
               mass_dest=mass_dest)
    logger.debug('CONTENTS OF INFO FILE:\n')
    logger.debug(output_msg)
    with open(log_path, 'w') as log_file:
        log_file.write(output_msg)


def x__write_superseded_info_file__mutmut_14(files_to_move, mass_dest, log_path):
    """
    Write out a file to a temporary directory with information about
    what files have been moved in mass as part of appending data
    to previously published data.
    """
    logger = logging.getLogger(__name__)
    output_msg = '''The following files were moved to a new datestamp when
    further data was appended to this dataset:
    Files moved:
    {data_files}
    New location:
    {mass_dest}
    '''.format(data_files='\n'.join(files_to_move),
               mass_dest=mass_dest)
    logger.debug('Contents of info file:\n')
    logger.debug(None)
    with open(log_path, 'w') as log_file:
        log_file.write(output_msg)


def x__write_superseded_info_file__mutmut_15(files_to_move, mass_dest, log_path):
    """
    Write out a file to a temporary directory with information about
    what files have been moved in mass as part of appending data
    to previously published data.
    """
    logger = logging.getLogger(__name__)
    output_msg = '''The following files were moved to a new datestamp when
    further data was appended to this dataset:
    Files moved:
    {data_files}
    New location:
    {mass_dest}
    '''.format(data_files='\n'.join(files_to_move),
               mass_dest=mass_dest)
    logger.debug('Contents of info file:\n')
    logger.debug(output_msg)
    with open(None, 'w') as log_file:
        log_file.write(output_msg)


def x__write_superseded_info_file__mutmut_16(files_to_move, mass_dest, log_path):
    """
    Write out a file to a temporary directory with information about
    what files have been moved in mass as part of appending data
    to previously published data.
    """
    logger = logging.getLogger(__name__)
    output_msg = '''The following files were moved to a new datestamp when
    further data was appended to this dataset:
    Files moved:
    {data_files}
    New location:
    {mass_dest}
    '''.format(data_files='\n'.join(files_to_move),
               mass_dest=mass_dest)
    logger.debug('Contents of info file:\n')
    logger.debug(output_msg)
    with open(log_path, None) as log_file:
        log_file.write(output_msg)


def x__write_superseded_info_file__mutmut_17(files_to_move, mass_dest, log_path):
    """
    Write out a file to a temporary directory with information about
    what files have been moved in mass as part of appending data
    to previously published data.
    """
    logger = logging.getLogger(__name__)
    output_msg = '''The following files were moved to a new datestamp when
    further data was appended to this dataset:
    Files moved:
    {data_files}
    New location:
    {mass_dest}
    '''.format(data_files='\n'.join(files_to_move),
               mass_dest=mass_dest)
    logger.debug('Contents of info file:\n')
    logger.debug(output_msg)
    with open('w') as log_file:
        log_file.write(output_msg)


def x__write_superseded_info_file__mutmut_18(files_to_move, mass_dest, log_path):
    """
    Write out a file to a temporary directory with information about
    what files have been moved in mass as part of appending data
    to previously published data.
    """
    logger = logging.getLogger(__name__)
    output_msg = '''The following files were moved to a new datestamp when
    further data was appended to this dataset:
    Files moved:
    {data_files}
    New location:
    {mass_dest}
    '''.format(data_files='\n'.join(files_to_move),
               mass_dest=mass_dest)
    logger.debug('Contents of info file:\n')
    logger.debug(output_msg)
    with open(log_path, ) as log_file:
        log_file.write(output_msg)


def x__write_superseded_info_file__mutmut_19(files_to_move, mass_dest, log_path):
    """
    Write out a file to a temporary directory with information about
    what files have been moved in mass as part of appending data
    to previously published data.
    """
    logger = logging.getLogger(__name__)
    output_msg = '''The following files were moved to a new datestamp when
    further data was appended to this dataset:
    Files moved:
    {data_files}
    New location:
    {mass_dest}
    '''.format(data_files='\n'.join(files_to_move),
               mass_dest=mass_dest)
    logger.debug('Contents of info file:\n')
    logger.debug(output_msg)
    with open(log_path, 'XXwXX') as log_file:
        log_file.write(output_msg)


def x__write_superseded_info_file__mutmut_20(files_to_move, mass_dest, log_path):
    """
    Write out a file to a temporary directory with information about
    what files have been moved in mass as part of appending data
    to previously published data.
    """
    logger = logging.getLogger(__name__)
    output_msg = '''The following files were moved to a new datestamp when
    further data was appended to this dataset:
    Files moved:
    {data_files}
    New location:
    {mass_dest}
    '''.format(data_files='\n'.join(files_to_move),
               mass_dest=mass_dest)
    logger.debug('Contents of info file:\n')
    logger.debug(output_msg)
    with open(log_path, 'W') as log_file:
        log_file.write(output_msg)


def x__write_superseded_info_file__mutmut_21(files_to_move, mass_dest, log_path):
    """
    Write out a file to a temporary directory with information about
    what files have been moved in mass as part of appending data
    to previously published data.
    """
    logger = logging.getLogger(__name__)
    output_msg = '''The following files were moved to a new datestamp when
    further data was appended to this dataset:
    Files moved:
    {data_files}
    New location:
    {mass_dest}
    '''.format(data_files='\n'.join(files_to_move),
               mass_dest=mass_dest)
    logger.debug('Contents of info file:\n')
    logger.debug(output_msg)
    with open(log_path, 'w') as log_file:
        log_file.write(None)

x__write_superseded_info_file__mutmut_mutants : ClassVar[MutantDict] = {
'x__write_superseded_info_file__mutmut_1': x__write_superseded_info_file__mutmut_1, 
    'x__write_superseded_info_file__mutmut_2': x__write_superseded_info_file__mutmut_2, 
    'x__write_superseded_info_file__mutmut_3': x__write_superseded_info_file__mutmut_3, 
    'x__write_superseded_info_file__mutmut_4': x__write_superseded_info_file__mutmut_4, 
    'x__write_superseded_info_file__mutmut_5': x__write_superseded_info_file__mutmut_5, 
    'x__write_superseded_info_file__mutmut_6': x__write_superseded_info_file__mutmut_6, 
    'x__write_superseded_info_file__mutmut_7': x__write_superseded_info_file__mutmut_7, 
    'x__write_superseded_info_file__mutmut_8': x__write_superseded_info_file__mutmut_8, 
    'x__write_superseded_info_file__mutmut_9': x__write_superseded_info_file__mutmut_9, 
    'x__write_superseded_info_file__mutmut_10': x__write_superseded_info_file__mutmut_10, 
    'x__write_superseded_info_file__mutmut_11': x__write_superseded_info_file__mutmut_11, 
    'x__write_superseded_info_file__mutmut_12': x__write_superseded_info_file__mutmut_12, 
    'x__write_superseded_info_file__mutmut_13': x__write_superseded_info_file__mutmut_13, 
    'x__write_superseded_info_file__mutmut_14': x__write_superseded_info_file__mutmut_14, 
    'x__write_superseded_info_file__mutmut_15': x__write_superseded_info_file__mutmut_15, 
    'x__write_superseded_info_file__mutmut_16': x__write_superseded_info_file__mutmut_16, 
    'x__write_superseded_info_file__mutmut_17': x__write_superseded_info_file__mutmut_17, 
    'x__write_superseded_info_file__mutmut_18': x__write_superseded_info_file__mutmut_18, 
    'x__write_superseded_info_file__mutmut_19': x__write_superseded_info_file__mutmut_19, 
    'x__write_superseded_info_file__mutmut_20': x__write_superseded_info_file__mutmut_20, 
    'x__write_superseded_info_file__mutmut_21': x__write_superseded_info_file__mutmut_21
}

def _write_superseded_info_file(*args, **kwargs):
    result = _mutmut_trampoline(x__write_superseded_info_file__mutmut_orig, x__write_superseded_info_file__mutmut_mutants, args, kwargs)
    return result 

_write_superseded_info_file.__signature__ = _mutmut_signature(x__write_superseded_info_file__mutmut_orig)
x__write_superseded_info_file__mutmut_orig.__name__ = 'x__write_superseded_info_file'


def x_move_files_for_prepending_and_appending_cmd__mutmut_orig(var_dict, simulation=False):
    """
    If the state of the archive is such that we are prepending/
    appending the data to be archived to an existing dataset,
    the combined |output netCDF files| for this |MIP output variable|
    will be published with the new datestamp version. Before the new
    files are archived, the data being appended needs to be moved
    to the new datestamp version, and an info file written
    to the old version datestamp in the superseded directory to
    keep track of files that have been moved.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|.
    simulation: bool
        If true, do not execute MASS commands, but output the command that
        would be run to the log.

    Returns
    -------
    : dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|, updated the archive operations performed.

    """
    logger = logging.getLogger(__name__)
    logger.info('Moving files to new datestamp before appending new files.')
    available_files = var_dict['stored_data']['AVAILABLE']
    try:
        old_datestamp = list(available_files.keys())[0]
        files_to_move = available_files[old_datestamp]
    except IndexError:
        old_datestamp = None
        files_to_move = None

    mass_path = var_dict['mass_path']
    new_datestamp = var_dict['new_datestamp']
    mass_dest = os.path.join(mass_path,
                             DATA_PUBLICATION_STATUS_DICT['EMBARGOED'],
                             new_datestamp)
    mass_move(files_to_move, mass_dest, simulation=simulation,
              check_mass_location=True)
    mass_dir_to_delete = os.path.join(
        mass_path, DATA_PUBLICATION_STATUS_DICT['AVAILABLE'], old_datestamp)
    logger.info('Deleting old directory {0}'.format(mass_dir_to_delete))
    mass_rmdir(mass_dir_to_delete, simulation=simulation)

    mass_dir_superseded = os.path.join(
        mass_path, DATA_PUBLICATION_STATUS_DICT['SUPERSEDED'], old_datestamp)
    logger.info('Creating superseded directory with info file. \n'
                'Location: {mass_dir_superseded}\n'
                ''.format(mass_dir_superseded=mass_dir_superseded))
    log_temp_dir = tempfile.mkdtemp()
    log_fname = SUPERSEDED_INFO_FILE_STR.format(**var_dict)
    log_path = os.path.join(log_temp_dir, log_fname)
    _write_superseded_info_file(files_to_move, mass_dest, log_path)
    mass_put([log_path], mass_dir_superseded, simulation=simulation,
             check_mass_location=True)
    shutil.rmtree(log_temp_dir)


def x_move_files_for_prepending_and_appending_cmd__mutmut_1(var_dict, simulation=True):
    """
    If the state of the archive is such that we are prepending/
    appending the data to be archived to an existing dataset,
    the combined |output netCDF files| for this |MIP output variable|
    will be published with the new datestamp version. Before the new
    files are archived, the data being appended needs to be moved
    to the new datestamp version, and an info file written
    to the old version datestamp in the superseded directory to
    keep track of files that have been moved.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|.
    simulation: bool
        If true, do not execute MASS commands, but output the command that
        would be run to the log.

    Returns
    -------
    : dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|, updated the archive operations performed.

    """
    logger = logging.getLogger(__name__)
    logger.info('Moving files to new datestamp before appending new files.')
    available_files = var_dict['stored_data']['AVAILABLE']
    try:
        old_datestamp = list(available_files.keys())[0]
        files_to_move = available_files[old_datestamp]
    except IndexError:
        old_datestamp = None
        files_to_move = None

    mass_path = var_dict['mass_path']
    new_datestamp = var_dict['new_datestamp']
    mass_dest = os.path.join(mass_path,
                             DATA_PUBLICATION_STATUS_DICT['EMBARGOED'],
                             new_datestamp)
    mass_move(files_to_move, mass_dest, simulation=simulation,
              check_mass_location=True)
    mass_dir_to_delete = os.path.join(
        mass_path, DATA_PUBLICATION_STATUS_DICT['AVAILABLE'], old_datestamp)
    logger.info('Deleting old directory {0}'.format(mass_dir_to_delete))
    mass_rmdir(mass_dir_to_delete, simulation=simulation)

    mass_dir_superseded = os.path.join(
        mass_path, DATA_PUBLICATION_STATUS_DICT['SUPERSEDED'], old_datestamp)
    logger.info('Creating superseded directory with info file. \n'
                'Location: {mass_dir_superseded}\n'
                ''.format(mass_dir_superseded=mass_dir_superseded))
    log_temp_dir = tempfile.mkdtemp()
    log_fname = SUPERSEDED_INFO_FILE_STR.format(**var_dict)
    log_path = os.path.join(log_temp_dir, log_fname)
    _write_superseded_info_file(files_to_move, mass_dest, log_path)
    mass_put([log_path], mass_dir_superseded, simulation=simulation,
             check_mass_location=True)
    shutil.rmtree(log_temp_dir)


def x_move_files_for_prepending_and_appending_cmd__mutmut_2(var_dict, simulation=False):
    """
    If the state of the archive is such that we are prepending/
    appending the data to be archived to an existing dataset,
    the combined |output netCDF files| for this |MIP output variable|
    will be published with the new datestamp version. Before the new
    files are archived, the data being appended needs to be moved
    to the new datestamp version, and an info file written
    to the old version datestamp in the superseded directory to
    keep track of files that have been moved.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|.
    simulation: bool
        If true, do not execute MASS commands, but output the command that
        would be run to the log.

    Returns
    -------
    : dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|, updated the archive operations performed.

    """
    logger = None
    logger.info('Moving files to new datestamp before appending new files.')
    available_files = var_dict['stored_data']['AVAILABLE']
    try:
        old_datestamp = list(available_files.keys())[0]
        files_to_move = available_files[old_datestamp]
    except IndexError:
        old_datestamp = None
        files_to_move = None

    mass_path = var_dict['mass_path']
    new_datestamp = var_dict['new_datestamp']
    mass_dest = os.path.join(mass_path,
                             DATA_PUBLICATION_STATUS_DICT['EMBARGOED'],
                             new_datestamp)
    mass_move(files_to_move, mass_dest, simulation=simulation,
              check_mass_location=True)
    mass_dir_to_delete = os.path.join(
        mass_path, DATA_PUBLICATION_STATUS_DICT['AVAILABLE'], old_datestamp)
    logger.info('Deleting old directory {0}'.format(mass_dir_to_delete))
    mass_rmdir(mass_dir_to_delete, simulation=simulation)

    mass_dir_superseded = os.path.join(
        mass_path, DATA_PUBLICATION_STATUS_DICT['SUPERSEDED'], old_datestamp)
    logger.info('Creating superseded directory with info file. \n'
                'Location: {mass_dir_superseded}\n'
                ''.format(mass_dir_superseded=mass_dir_superseded))
    log_temp_dir = tempfile.mkdtemp()
    log_fname = SUPERSEDED_INFO_FILE_STR.format(**var_dict)
    log_path = os.path.join(log_temp_dir, log_fname)
    _write_superseded_info_file(files_to_move, mass_dest, log_path)
    mass_put([log_path], mass_dir_superseded, simulation=simulation,
             check_mass_location=True)
    shutil.rmtree(log_temp_dir)


def x_move_files_for_prepending_and_appending_cmd__mutmut_3(var_dict, simulation=False):
    """
    If the state of the archive is such that we are prepending/
    appending the data to be archived to an existing dataset,
    the combined |output netCDF files| for this |MIP output variable|
    will be published with the new datestamp version. Before the new
    files are archived, the data being appended needs to be moved
    to the new datestamp version, and an info file written
    to the old version datestamp in the superseded directory to
    keep track of files that have been moved.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|.
    simulation: bool
        If true, do not execute MASS commands, but output the command that
        would be run to the log.

    Returns
    -------
    : dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|, updated the archive operations performed.

    """
    logger = logging.getLogger(None)
    logger.info('Moving files to new datestamp before appending new files.')
    available_files = var_dict['stored_data']['AVAILABLE']
    try:
        old_datestamp = list(available_files.keys())[0]
        files_to_move = available_files[old_datestamp]
    except IndexError:
        old_datestamp = None
        files_to_move = None

    mass_path = var_dict['mass_path']
    new_datestamp = var_dict['new_datestamp']
    mass_dest = os.path.join(mass_path,
                             DATA_PUBLICATION_STATUS_DICT['EMBARGOED'],
                             new_datestamp)
    mass_move(files_to_move, mass_dest, simulation=simulation,
              check_mass_location=True)
    mass_dir_to_delete = os.path.join(
        mass_path, DATA_PUBLICATION_STATUS_DICT['AVAILABLE'], old_datestamp)
    logger.info('Deleting old directory {0}'.format(mass_dir_to_delete))
    mass_rmdir(mass_dir_to_delete, simulation=simulation)

    mass_dir_superseded = os.path.join(
        mass_path, DATA_PUBLICATION_STATUS_DICT['SUPERSEDED'], old_datestamp)
    logger.info('Creating superseded directory with info file. \n'
                'Location: {mass_dir_superseded}\n'
                ''.format(mass_dir_superseded=mass_dir_superseded))
    log_temp_dir = tempfile.mkdtemp()
    log_fname = SUPERSEDED_INFO_FILE_STR.format(**var_dict)
    log_path = os.path.join(log_temp_dir, log_fname)
    _write_superseded_info_file(files_to_move, mass_dest, log_path)
    mass_put([log_path], mass_dir_superseded, simulation=simulation,
             check_mass_location=True)
    shutil.rmtree(log_temp_dir)


def x_move_files_for_prepending_and_appending_cmd__mutmut_4(var_dict, simulation=False):
    """
    If the state of the archive is such that we are prepending/
    appending the data to be archived to an existing dataset,
    the combined |output netCDF files| for this |MIP output variable|
    will be published with the new datestamp version. Before the new
    files are archived, the data being appended needs to be moved
    to the new datestamp version, and an info file written
    to the old version datestamp in the superseded directory to
    keep track of files that have been moved.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|.
    simulation: bool
        If true, do not execute MASS commands, but output the command that
        would be run to the log.

    Returns
    -------
    : dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|, updated the archive operations performed.

    """
    logger = logging.getLogger(__name__)
    logger.info(None)
    available_files = var_dict['stored_data']['AVAILABLE']
    try:
        old_datestamp = list(available_files.keys())[0]
        files_to_move = available_files[old_datestamp]
    except IndexError:
        old_datestamp = None
        files_to_move = None

    mass_path = var_dict['mass_path']
    new_datestamp = var_dict['new_datestamp']
    mass_dest = os.path.join(mass_path,
                             DATA_PUBLICATION_STATUS_DICT['EMBARGOED'],
                             new_datestamp)
    mass_move(files_to_move, mass_dest, simulation=simulation,
              check_mass_location=True)
    mass_dir_to_delete = os.path.join(
        mass_path, DATA_PUBLICATION_STATUS_DICT['AVAILABLE'], old_datestamp)
    logger.info('Deleting old directory {0}'.format(mass_dir_to_delete))
    mass_rmdir(mass_dir_to_delete, simulation=simulation)

    mass_dir_superseded = os.path.join(
        mass_path, DATA_PUBLICATION_STATUS_DICT['SUPERSEDED'], old_datestamp)
    logger.info('Creating superseded directory with info file. \n'
                'Location: {mass_dir_superseded}\n'
                ''.format(mass_dir_superseded=mass_dir_superseded))
    log_temp_dir = tempfile.mkdtemp()
    log_fname = SUPERSEDED_INFO_FILE_STR.format(**var_dict)
    log_path = os.path.join(log_temp_dir, log_fname)
    _write_superseded_info_file(files_to_move, mass_dest, log_path)
    mass_put([log_path], mass_dir_superseded, simulation=simulation,
             check_mass_location=True)
    shutil.rmtree(log_temp_dir)


def x_move_files_for_prepending_and_appending_cmd__mutmut_5(var_dict, simulation=False):
    """
    If the state of the archive is such that we are prepending/
    appending the data to be archived to an existing dataset,
    the combined |output netCDF files| for this |MIP output variable|
    will be published with the new datestamp version. Before the new
    files are archived, the data being appended needs to be moved
    to the new datestamp version, and an info file written
    to the old version datestamp in the superseded directory to
    keep track of files that have been moved.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|.
    simulation: bool
        If true, do not execute MASS commands, but output the command that
        would be run to the log.

    Returns
    -------
    : dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|, updated the archive operations performed.

    """
    logger = logging.getLogger(__name__)
    logger.info('XXMoving files to new datestamp before appending new files.XX')
    available_files = var_dict['stored_data']['AVAILABLE']
    try:
        old_datestamp = list(available_files.keys())[0]
        files_to_move = available_files[old_datestamp]
    except IndexError:
        old_datestamp = None
        files_to_move = None

    mass_path = var_dict['mass_path']
    new_datestamp = var_dict['new_datestamp']
    mass_dest = os.path.join(mass_path,
                             DATA_PUBLICATION_STATUS_DICT['EMBARGOED'],
                             new_datestamp)
    mass_move(files_to_move, mass_dest, simulation=simulation,
              check_mass_location=True)
    mass_dir_to_delete = os.path.join(
        mass_path, DATA_PUBLICATION_STATUS_DICT['AVAILABLE'], old_datestamp)
    logger.info('Deleting old directory {0}'.format(mass_dir_to_delete))
    mass_rmdir(mass_dir_to_delete, simulation=simulation)

    mass_dir_superseded = os.path.join(
        mass_path, DATA_PUBLICATION_STATUS_DICT['SUPERSEDED'], old_datestamp)
    logger.info('Creating superseded directory with info file. \n'
                'Location: {mass_dir_superseded}\n'
                ''.format(mass_dir_superseded=mass_dir_superseded))
    log_temp_dir = tempfile.mkdtemp()
    log_fname = SUPERSEDED_INFO_FILE_STR.format(**var_dict)
    log_path = os.path.join(log_temp_dir, log_fname)
    _write_superseded_info_file(files_to_move, mass_dest, log_path)
    mass_put([log_path], mass_dir_superseded, simulation=simulation,
             check_mass_location=True)
    shutil.rmtree(log_temp_dir)


def x_move_files_for_prepending_and_appending_cmd__mutmut_6(var_dict, simulation=False):
    """
    If the state of the archive is such that we are prepending/
    appending the data to be archived to an existing dataset,
    the combined |output netCDF files| for this |MIP output variable|
    will be published with the new datestamp version. Before the new
    files are archived, the data being appended needs to be moved
    to the new datestamp version, and an info file written
    to the old version datestamp in the superseded directory to
    keep track of files that have been moved.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|.
    simulation: bool
        If true, do not execute MASS commands, but output the command that
        would be run to the log.

    Returns
    -------
    : dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|, updated the archive operations performed.

    """
    logger = logging.getLogger(__name__)
    logger.info('moving files to new datestamp before appending new files.')
    available_files = var_dict['stored_data']['AVAILABLE']
    try:
        old_datestamp = list(available_files.keys())[0]
        files_to_move = available_files[old_datestamp]
    except IndexError:
        old_datestamp = None
        files_to_move = None

    mass_path = var_dict['mass_path']
    new_datestamp = var_dict['new_datestamp']
    mass_dest = os.path.join(mass_path,
                             DATA_PUBLICATION_STATUS_DICT['EMBARGOED'],
                             new_datestamp)
    mass_move(files_to_move, mass_dest, simulation=simulation,
              check_mass_location=True)
    mass_dir_to_delete = os.path.join(
        mass_path, DATA_PUBLICATION_STATUS_DICT['AVAILABLE'], old_datestamp)
    logger.info('Deleting old directory {0}'.format(mass_dir_to_delete))
    mass_rmdir(mass_dir_to_delete, simulation=simulation)

    mass_dir_superseded = os.path.join(
        mass_path, DATA_PUBLICATION_STATUS_DICT['SUPERSEDED'], old_datestamp)
    logger.info('Creating superseded directory with info file. \n'
                'Location: {mass_dir_superseded}\n'
                ''.format(mass_dir_superseded=mass_dir_superseded))
    log_temp_dir = tempfile.mkdtemp()
    log_fname = SUPERSEDED_INFO_FILE_STR.format(**var_dict)
    log_path = os.path.join(log_temp_dir, log_fname)
    _write_superseded_info_file(files_to_move, mass_dest, log_path)
    mass_put([log_path], mass_dir_superseded, simulation=simulation,
             check_mass_location=True)
    shutil.rmtree(log_temp_dir)


def x_move_files_for_prepending_and_appending_cmd__mutmut_7(var_dict, simulation=False):
    """
    If the state of the archive is such that we are prepending/
    appending the data to be archived to an existing dataset,
    the combined |output netCDF files| for this |MIP output variable|
    will be published with the new datestamp version. Before the new
    files are archived, the data being appended needs to be moved
    to the new datestamp version, and an info file written
    to the old version datestamp in the superseded directory to
    keep track of files that have been moved.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|.
    simulation: bool
        If true, do not execute MASS commands, but output the command that
        would be run to the log.

    Returns
    -------
    : dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|, updated the archive operations performed.

    """
    logger = logging.getLogger(__name__)
    logger.info('MOVING FILES TO NEW DATESTAMP BEFORE APPENDING NEW FILES.')
    available_files = var_dict['stored_data']['AVAILABLE']
    try:
        old_datestamp = list(available_files.keys())[0]
        files_to_move = available_files[old_datestamp]
    except IndexError:
        old_datestamp = None
        files_to_move = None

    mass_path = var_dict['mass_path']
    new_datestamp = var_dict['new_datestamp']
    mass_dest = os.path.join(mass_path,
                             DATA_PUBLICATION_STATUS_DICT['EMBARGOED'],
                             new_datestamp)
    mass_move(files_to_move, mass_dest, simulation=simulation,
              check_mass_location=True)
    mass_dir_to_delete = os.path.join(
        mass_path, DATA_PUBLICATION_STATUS_DICT['AVAILABLE'], old_datestamp)
    logger.info('Deleting old directory {0}'.format(mass_dir_to_delete))
    mass_rmdir(mass_dir_to_delete, simulation=simulation)

    mass_dir_superseded = os.path.join(
        mass_path, DATA_PUBLICATION_STATUS_DICT['SUPERSEDED'], old_datestamp)
    logger.info('Creating superseded directory with info file. \n'
                'Location: {mass_dir_superseded}\n'
                ''.format(mass_dir_superseded=mass_dir_superseded))
    log_temp_dir = tempfile.mkdtemp()
    log_fname = SUPERSEDED_INFO_FILE_STR.format(**var_dict)
    log_path = os.path.join(log_temp_dir, log_fname)
    _write_superseded_info_file(files_to_move, mass_dest, log_path)
    mass_put([log_path], mass_dir_superseded, simulation=simulation,
             check_mass_location=True)
    shutil.rmtree(log_temp_dir)


def x_move_files_for_prepending_and_appending_cmd__mutmut_8(var_dict, simulation=False):
    """
    If the state of the archive is such that we are prepending/
    appending the data to be archived to an existing dataset,
    the combined |output netCDF files| for this |MIP output variable|
    will be published with the new datestamp version. Before the new
    files are archived, the data being appended needs to be moved
    to the new datestamp version, and an info file written
    to the old version datestamp in the superseded directory to
    keep track of files that have been moved.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|.
    simulation: bool
        If true, do not execute MASS commands, but output the command that
        would be run to the log.

    Returns
    -------
    : dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|, updated the archive operations performed.

    """
    logger = logging.getLogger(__name__)
    logger.info('Moving files to new datestamp before appending new files.')
    available_files = None
    try:
        old_datestamp = list(available_files.keys())[0]
        files_to_move = available_files[old_datestamp]
    except IndexError:
        old_datestamp = None
        files_to_move = None

    mass_path = var_dict['mass_path']
    new_datestamp = var_dict['new_datestamp']
    mass_dest = os.path.join(mass_path,
                             DATA_PUBLICATION_STATUS_DICT['EMBARGOED'],
                             new_datestamp)
    mass_move(files_to_move, mass_dest, simulation=simulation,
              check_mass_location=True)
    mass_dir_to_delete = os.path.join(
        mass_path, DATA_PUBLICATION_STATUS_DICT['AVAILABLE'], old_datestamp)
    logger.info('Deleting old directory {0}'.format(mass_dir_to_delete))
    mass_rmdir(mass_dir_to_delete, simulation=simulation)

    mass_dir_superseded = os.path.join(
        mass_path, DATA_PUBLICATION_STATUS_DICT['SUPERSEDED'], old_datestamp)
    logger.info('Creating superseded directory with info file. \n'
                'Location: {mass_dir_superseded}\n'
                ''.format(mass_dir_superseded=mass_dir_superseded))
    log_temp_dir = tempfile.mkdtemp()
    log_fname = SUPERSEDED_INFO_FILE_STR.format(**var_dict)
    log_path = os.path.join(log_temp_dir, log_fname)
    _write_superseded_info_file(files_to_move, mass_dest, log_path)
    mass_put([log_path], mass_dir_superseded, simulation=simulation,
             check_mass_location=True)
    shutil.rmtree(log_temp_dir)


def x_move_files_for_prepending_and_appending_cmd__mutmut_9(var_dict, simulation=False):
    """
    If the state of the archive is such that we are prepending/
    appending the data to be archived to an existing dataset,
    the combined |output netCDF files| for this |MIP output variable|
    will be published with the new datestamp version. Before the new
    files are archived, the data being appended needs to be moved
    to the new datestamp version, and an info file written
    to the old version datestamp in the superseded directory to
    keep track of files that have been moved.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|.
    simulation: bool
        If true, do not execute MASS commands, but output the command that
        would be run to the log.

    Returns
    -------
    : dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|, updated the archive operations performed.

    """
    logger = logging.getLogger(__name__)
    logger.info('Moving files to new datestamp before appending new files.')
    available_files = var_dict['XXstored_dataXX']['AVAILABLE']
    try:
        old_datestamp = list(available_files.keys())[0]
        files_to_move = available_files[old_datestamp]
    except IndexError:
        old_datestamp = None
        files_to_move = None

    mass_path = var_dict['mass_path']
    new_datestamp = var_dict['new_datestamp']
    mass_dest = os.path.join(mass_path,
                             DATA_PUBLICATION_STATUS_DICT['EMBARGOED'],
                             new_datestamp)
    mass_move(files_to_move, mass_dest, simulation=simulation,
              check_mass_location=True)
    mass_dir_to_delete = os.path.join(
        mass_path, DATA_PUBLICATION_STATUS_DICT['AVAILABLE'], old_datestamp)
    logger.info('Deleting old directory {0}'.format(mass_dir_to_delete))
    mass_rmdir(mass_dir_to_delete, simulation=simulation)

    mass_dir_superseded = os.path.join(
        mass_path, DATA_PUBLICATION_STATUS_DICT['SUPERSEDED'], old_datestamp)
    logger.info('Creating superseded directory with info file. \n'
                'Location: {mass_dir_superseded}\n'
                ''.format(mass_dir_superseded=mass_dir_superseded))
    log_temp_dir = tempfile.mkdtemp()
    log_fname = SUPERSEDED_INFO_FILE_STR.format(**var_dict)
    log_path = os.path.join(log_temp_dir, log_fname)
    _write_superseded_info_file(files_to_move, mass_dest, log_path)
    mass_put([log_path], mass_dir_superseded, simulation=simulation,
             check_mass_location=True)
    shutil.rmtree(log_temp_dir)


def x_move_files_for_prepending_and_appending_cmd__mutmut_10(var_dict, simulation=False):
    """
    If the state of the archive is such that we are prepending/
    appending the data to be archived to an existing dataset,
    the combined |output netCDF files| for this |MIP output variable|
    will be published with the new datestamp version. Before the new
    files are archived, the data being appended needs to be moved
    to the new datestamp version, and an info file written
    to the old version datestamp in the superseded directory to
    keep track of files that have been moved.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|.
    simulation: bool
        If true, do not execute MASS commands, but output the command that
        would be run to the log.

    Returns
    -------
    : dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|, updated the archive operations performed.

    """
    logger = logging.getLogger(__name__)
    logger.info('Moving files to new datestamp before appending new files.')
    available_files = var_dict['STORED_DATA']['AVAILABLE']
    try:
        old_datestamp = list(available_files.keys())[0]
        files_to_move = available_files[old_datestamp]
    except IndexError:
        old_datestamp = None
        files_to_move = None

    mass_path = var_dict['mass_path']
    new_datestamp = var_dict['new_datestamp']
    mass_dest = os.path.join(mass_path,
                             DATA_PUBLICATION_STATUS_DICT['EMBARGOED'],
                             new_datestamp)
    mass_move(files_to_move, mass_dest, simulation=simulation,
              check_mass_location=True)
    mass_dir_to_delete = os.path.join(
        mass_path, DATA_PUBLICATION_STATUS_DICT['AVAILABLE'], old_datestamp)
    logger.info('Deleting old directory {0}'.format(mass_dir_to_delete))
    mass_rmdir(mass_dir_to_delete, simulation=simulation)

    mass_dir_superseded = os.path.join(
        mass_path, DATA_PUBLICATION_STATUS_DICT['SUPERSEDED'], old_datestamp)
    logger.info('Creating superseded directory with info file. \n'
                'Location: {mass_dir_superseded}\n'
                ''.format(mass_dir_superseded=mass_dir_superseded))
    log_temp_dir = tempfile.mkdtemp()
    log_fname = SUPERSEDED_INFO_FILE_STR.format(**var_dict)
    log_path = os.path.join(log_temp_dir, log_fname)
    _write_superseded_info_file(files_to_move, mass_dest, log_path)
    mass_put([log_path], mass_dir_superseded, simulation=simulation,
             check_mass_location=True)
    shutil.rmtree(log_temp_dir)


def x_move_files_for_prepending_and_appending_cmd__mutmut_11(var_dict, simulation=False):
    """
    If the state of the archive is such that we are prepending/
    appending the data to be archived to an existing dataset,
    the combined |output netCDF files| for this |MIP output variable|
    will be published with the new datestamp version. Before the new
    files are archived, the data being appended needs to be moved
    to the new datestamp version, and an info file written
    to the old version datestamp in the superseded directory to
    keep track of files that have been moved.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|.
    simulation: bool
        If true, do not execute MASS commands, but output the command that
        would be run to the log.

    Returns
    -------
    : dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|, updated the archive operations performed.

    """
    logger = logging.getLogger(__name__)
    logger.info('Moving files to new datestamp before appending new files.')
    available_files = var_dict['stored_data']['XXAVAILABLEXX']
    try:
        old_datestamp = list(available_files.keys())[0]
        files_to_move = available_files[old_datestamp]
    except IndexError:
        old_datestamp = None
        files_to_move = None

    mass_path = var_dict['mass_path']
    new_datestamp = var_dict['new_datestamp']
    mass_dest = os.path.join(mass_path,
                             DATA_PUBLICATION_STATUS_DICT['EMBARGOED'],
                             new_datestamp)
    mass_move(files_to_move, mass_dest, simulation=simulation,
              check_mass_location=True)
    mass_dir_to_delete = os.path.join(
        mass_path, DATA_PUBLICATION_STATUS_DICT['AVAILABLE'], old_datestamp)
    logger.info('Deleting old directory {0}'.format(mass_dir_to_delete))
    mass_rmdir(mass_dir_to_delete, simulation=simulation)

    mass_dir_superseded = os.path.join(
        mass_path, DATA_PUBLICATION_STATUS_DICT['SUPERSEDED'], old_datestamp)
    logger.info('Creating superseded directory with info file. \n'
                'Location: {mass_dir_superseded}\n'
                ''.format(mass_dir_superseded=mass_dir_superseded))
    log_temp_dir = tempfile.mkdtemp()
    log_fname = SUPERSEDED_INFO_FILE_STR.format(**var_dict)
    log_path = os.path.join(log_temp_dir, log_fname)
    _write_superseded_info_file(files_to_move, mass_dest, log_path)
    mass_put([log_path], mass_dir_superseded, simulation=simulation,
             check_mass_location=True)
    shutil.rmtree(log_temp_dir)


def x_move_files_for_prepending_and_appending_cmd__mutmut_12(var_dict, simulation=False):
    """
    If the state of the archive is such that we are prepending/
    appending the data to be archived to an existing dataset,
    the combined |output netCDF files| for this |MIP output variable|
    will be published with the new datestamp version. Before the new
    files are archived, the data being appended needs to be moved
    to the new datestamp version, and an info file written
    to the old version datestamp in the superseded directory to
    keep track of files that have been moved.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|.
    simulation: bool
        If true, do not execute MASS commands, but output the command that
        would be run to the log.

    Returns
    -------
    : dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|, updated the archive operations performed.

    """
    logger = logging.getLogger(__name__)
    logger.info('Moving files to new datestamp before appending new files.')
    available_files = var_dict['stored_data']['available']
    try:
        old_datestamp = list(available_files.keys())[0]
        files_to_move = available_files[old_datestamp]
    except IndexError:
        old_datestamp = None
        files_to_move = None

    mass_path = var_dict['mass_path']
    new_datestamp = var_dict['new_datestamp']
    mass_dest = os.path.join(mass_path,
                             DATA_PUBLICATION_STATUS_DICT['EMBARGOED'],
                             new_datestamp)
    mass_move(files_to_move, mass_dest, simulation=simulation,
              check_mass_location=True)
    mass_dir_to_delete = os.path.join(
        mass_path, DATA_PUBLICATION_STATUS_DICT['AVAILABLE'], old_datestamp)
    logger.info('Deleting old directory {0}'.format(mass_dir_to_delete))
    mass_rmdir(mass_dir_to_delete, simulation=simulation)

    mass_dir_superseded = os.path.join(
        mass_path, DATA_PUBLICATION_STATUS_DICT['SUPERSEDED'], old_datestamp)
    logger.info('Creating superseded directory with info file. \n'
                'Location: {mass_dir_superseded}\n'
                ''.format(mass_dir_superseded=mass_dir_superseded))
    log_temp_dir = tempfile.mkdtemp()
    log_fname = SUPERSEDED_INFO_FILE_STR.format(**var_dict)
    log_path = os.path.join(log_temp_dir, log_fname)
    _write_superseded_info_file(files_to_move, mass_dest, log_path)
    mass_put([log_path], mass_dir_superseded, simulation=simulation,
             check_mass_location=True)
    shutil.rmtree(log_temp_dir)


def x_move_files_for_prepending_and_appending_cmd__mutmut_13(var_dict, simulation=False):
    """
    If the state of the archive is such that we are prepending/
    appending the data to be archived to an existing dataset,
    the combined |output netCDF files| for this |MIP output variable|
    will be published with the new datestamp version. Before the new
    files are archived, the data being appended needs to be moved
    to the new datestamp version, and an info file written
    to the old version datestamp in the superseded directory to
    keep track of files that have been moved.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|.
    simulation: bool
        If true, do not execute MASS commands, but output the command that
        would be run to the log.

    Returns
    -------
    : dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|, updated the archive operations performed.

    """
    logger = logging.getLogger(__name__)
    logger.info('Moving files to new datestamp before appending new files.')
    available_files = var_dict['stored_data']['AVAILABLE']
    try:
        old_datestamp = None
        files_to_move = available_files[old_datestamp]
    except IndexError:
        old_datestamp = None
        files_to_move = None

    mass_path = var_dict['mass_path']
    new_datestamp = var_dict['new_datestamp']
    mass_dest = os.path.join(mass_path,
                             DATA_PUBLICATION_STATUS_DICT['EMBARGOED'],
                             new_datestamp)
    mass_move(files_to_move, mass_dest, simulation=simulation,
              check_mass_location=True)
    mass_dir_to_delete = os.path.join(
        mass_path, DATA_PUBLICATION_STATUS_DICT['AVAILABLE'], old_datestamp)
    logger.info('Deleting old directory {0}'.format(mass_dir_to_delete))
    mass_rmdir(mass_dir_to_delete, simulation=simulation)

    mass_dir_superseded = os.path.join(
        mass_path, DATA_PUBLICATION_STATUS_DICT['SUPERSEDED'], old_datestamp)
    logger.info('Creating superseded directory with info file. \n'
                'Location: {mass_dir_superseded}\n'
                ''.format(mass_dir_superseded=mass_dir_superseded))
    log_temp_dir = tempfile.mkdtemp()
    log_fname = SUPERSEDED_INFO_FILE_STR.format(**var_dict)
    log_path = os.path.join(log_temp_dir, log_fname)
    _write_superseded_info_file(files_to_move, mass_dest, log_path)
    mass_put([log_path], mass_dir_superseded, simulation=simulation,
             check_mass_location=True)
    shutil.rmtree(log_temp_dir)


def x_move_files_for_prepending_and_appending_cmd__mutmut_14(var_dict, simulation=False):
    """
    If the state of the archive is such that we are prepending/
    appending the data to be archived to an existing dataset,
    the combined |output netCDF files| for this |MIP output variable|
    will be published with the new datestamp version. Before the new
    files are archived, the data being appended needs to be moved
    to the new datestamp version, and an info file written
    to the old version datestamp in the superseded directory to
    keep track of files that have been moved.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|.
    simulation: bool
        If true, do not execute MASS commands, but output the command that
        would be run to the log.

    Returns
    -------
    : dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|, updated the archive operations performed.

    """
    logger = logging.getLogger(__name__)
    logger.info('Moving files to new datestamp before appending new files.')
    available_files = var_dict['stored_data']['AVAILABLE']
    try:
        old_datestamp = list(None)[0]
        files_to_move = available_files[old_datestamp]
    except IndexError:
        old_datestamp = None
        files_to_move = None

    mass_path = var_dict['mass_path']
    new_datestamp = var_dict['new_datestamp']
    mass_dest = os.path.join(mass_path,
                             DATA_PUBLICATION_STATUS_DICT['EMBARGOED'],
                             new_datestamp)
    mass_move(files_to_move, mass_dest, simulation=simulation,
              check_mass_location=True)
    mass_dir_to_delete = os.path.join(
        mass_path, DATA_PUBLICATION_STATUS_DICT['AVAILABLE'], old_datestamp)
    logger.info('Deleting old directory {0}'.format(mass_dir_to_delete))
    mass_rmdir(mass_dir_to_delete, simulation=simulation)

    mass_dir_superseded = os.path.join(
        mass_path, DATA_PUBLICATION_STATUS_DICT['SUPERSEDED'], old_datestamp)
    logger.info('Creating superseded directory with info file. \n'
                'Location: {mass_dir_superseded}\n'
                ''.format(mass_dir_superseded=mass_dir_superseded))
    log_temp_dir = tempfile.mkdtemp()
    log_fname = SUPERSEDED_INFO_FILE_STR.format(**var_dict)
    log_path = os.path.join(log_temp_dir, log_fname)
    _write_superseded_info_file(files_to_move, mass_dest, log_path)
    mass_put([log_path], mass_dir_superseded, simulation=simulation,
             check_mass_location=True)
    shutil.rmtree(log_temp_dir)


def x_move_files_for_prepending_and_appending_cmd__mutmut_15(var_dict, simulation=False):
    """
    If the state of the archive is such that we are prepending/
    appending the data to be archived to an existing dataset,
    the combined |output netCDF files| for this |MIP output variable|
    will be published with the new datestamp version. Before the new
    files are archived, the data being appended needs to be moved
    to the new datestamp version, and an info file written
    to the old version datestamp in the superseded directory to
    keep track of files that have been moved.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|.
    simulation: bool
        If true, do not execute MASS commands, but output the command that
        would be run to the log.

    Returns
    -------
    : dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|, updated the archive operations performed.

    """
    logger = logging.getLogger(__name__)
    logger.info('Moving files to new datestamp before appending new files.')
    available_files = var_dict['stored_data']['AVAILABLE']
    try:
        old_datestamp = list(available_files.keys())[1]
        files_to_move = available_files[old_datestamp]
    except IndexError:
        old_datestamp = None
        files_to_move = None

    mass_path = var_dict['mass_path']
    new_datestamp = var_dict['new_datestamp']
    mass_dest = os.path.join(mass_path,
                             DATA_PUBLICATION_STATUS_DICT['EMBARGOED'],
                             new_datestamp)
    mass_move(files_to_move, mass_dest, simulation=simulation,
              check_mass_location=True)
    mass_dir_to_delete = os.path.join(
        mass_path, DATA_PUBLICATION_STATUS_DICT['AVAILABLE'], old_datestamp)
    logger.info('Deleting old directory {0}'.format(mass_dir_to_delete))
    mass_rmdir(mass_dir_to_delete, simulation=simulation)

    mass_dir_superseded = os.path.join(
        mass_path, DATA_PUBLICATION_STATUS_DICT['SUPERSEDED'], old_datestamp)
    logger.info('Creating superseded directory with info file. \n'
                'Location: {mass_dir_superseded}\n'
                ''.format(mass_dir_superseded=mass_dir_superseded))
    log_temp_dir = tempfile.mkdtemp()
    log_fname = SUPERSEDED_INFO_FILE_STR.format(**var_dict)
    log_path = os.path.join(log_temp_dir, log_fname)
    _write_superseded_info_file(files_to_move, mass_dest, log_path)
    mass_put([log_path], mass_dir_superseded, simulation=simulation,
             check_mass_location=True)
    shutil.rmtree(log_temp_dir)


def x_move_files_for_prepending_and_appending_cmd__mutmut_16(var_dict, simulation=False):
    """
    If the state of the archive is such that we are prepending/
    appending the data to be archived to an existing dataset,
    the combined |output netCDF files| for this |MIP output variable|
    will be published with the new datestamp version. Before the new
    files are archived, the data being appended needs to be moved
    to the new datestamp version, and an info file written
    to the old version datestamp in the superseded directory to
    keep track of files that have been moved.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|.
    simulation: bool
        If true, do not execute MASS commands, but output the command that
        would be run to the log.

    Returns
    -------
    : dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|, updated the archive operations performed.

    """
    logger = logging.getLogger(__name__)
    logger.info('Moving files to new datestamp before appending new files.')
    available_files = var_dict['stored_data']['AVAILABLE']
    try:
        old_datestamp = list(available_files.keys())[0]
        files_to_move = None
    except IndexError:
        old_datestamp = None
        files_to_move = None

    mass_path = var_dict['mass_path']
    new_datestamp = var_dict['new_datestamp']
    mass_dest = os.path.join(mass_path,
                             DATA_PUBLICATION_STATUS_DICT['EMBARGOED'],
                             new_datestamp)
    mass_move(files_to_move, mass_dest, simulation=simulation,
              check_mass_location=True)
    mass_dir_to_delete = os.path.join(
        mass_path, DATA_PUBLICATION_STATUS_DICT['AVAILABLE'], old_datestamp)
    logger.info('Deleting old directory {0}'.format(mass_dir_to_delete))
    mass_rmdir(mass_dir_to_delete, simulation=simulation)

    mass_dir_superseded = os.path.join(
        mass_path, DATA_PUBLICATION_STATUS_DICT['SUPERSEDED'], old_datestamp)
    logger.info('Creating superseded directory with info file. \n'
                'Location: {mass_dir_superseded}\n'
                ''.format(mass_dir_superseded=mass_dir_superseded))
    log_temp_dir = tempfile.mkdtemp()
    log_fname = SUPERSEDED_INFO_FILE_STR.format(**var_dict)
    log_path = os.path.join(log_temp_dir, log_fname)
    _write_superseded_info_file(files_to_move, mass_dest, log_path)
    mass_put([log_path], mass_dir_superseded, simulation=simulation,
             check_mass_location=True)
    shutil.rmtree(log_temp_dir)


def x_move_files_for_prepending_and_appending_cmd__mutmut_17(var_dict, simulation=False):
    """
    If the state of the archive is such that we are prepending/
    appending the data to be archived to an existing dataset,
    the combined |output netCDF files| for this |MIP output variable|
    will be published with the new datestamp version. Before the new
    files are archived, the data being appended needs to be moved
    to the new datestamp version, and an info file written
    to the old version datestamp in the superseded directory to
    keep track of files that have been moved.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|.
    simulation: bool
        If true, do not execute MASS commands, but output the command that
        would be run to the log.

    Returns
    -------
    : dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|, updated the archive operations performed.

    """
    logger = logging.getLogger(__name__)
    logger.info('Moving files to new datestamp before appending new files.')
    available_files = var_dict['stored_data']['AVAILABLE']
    try:
        old_datestamp = list(available_files.keys())[0]
        files_to_move = available_files[old_datestamp]
    except IndexError:
        old_datestamp = ""
        files_to_move = None

    mass_path = var_dict['mass_path']
    new_datestamp = var_dict['new_datestamp']
    mass_dest = os.path.join(mass_path,
                             DATA_PUBLICATION_STATUS_DICT['EMBARGOED'],
                             new_datestamp)
    mass_move(files_to_move, mass_dest, simulation=simulation,
              check_mass_location=True)
    mass_dir_to_delete = os.path.join(
        mass_path, DATA_PUBLICATION_STATUS_DICT['AVAILABLE'], old_datestamp)
    logger.info('Deleting old directory {0}'.format(mass_dir_to_delete))
    mass_rmdir(mass_dir_to_delete, simulation=simulation)

    mass_dir_superseded = os.path.join(
        mass_path, DATA_PUBLICATION_STATUS_DICT['SUPERSEDED'], old_datestamp)
    logger.info('Creating superseded directory with info file. \n'
                'Location: {mass_dir_superseded}\n'
                ''.format(mass_dir_superseded=mass_dir_superseded))
    log_temp_dir = tempfile.mkdtemp()
    log_fname = SUPERSEDED_INFO_FILE_STR.format(**var_dict)
    log_path = os.path.join(log_temp_dir, log_fname)
    _write_superseded_info_file(files_to_move, mass_dest, log_path)
    mass_put([log_path], mass_dir_superseded, simulation=simulation,
             check_mass_location=True)
    shutil.rmtree(log_temp_dir)


def x_move_files_for_prepending_and_appending_cmd__mutmut_18(var_dict, simulation=False):
    """
    If the state of the archive is such that we are prepending/
    appending the data to be archived to an existing dataset,
    the combined |output netCDF files| for this |MIP output variable|
    will be published with the new datestamp version. Before the new
    files are archived, the data being appended needs to be moved
    to the new datestamp version, and an info file written
    to the old version datestamp in the superseded directory to
    keep track of files that have been moved.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|.
    simulation: bool
        If true, do not execute MASS commands, but output the command that
        would be run to the log.

    Returns
    -------
    : dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|, updated the archive operations performed.

    """
    logger = logging.getLogger(__name__)
    logger.info('Moving files to new datestamp before appending new files.')
    available_files = var_dict['stored_data']['AVAILABLE']
    try:
        old_datestamp = list(available_files.keys())[0]
        files_to_move = available_files[old_datestamp]
    except IndexError:
        old_datestamp = None
        files_to_move = ""

    mass_path = var_dict['mass_path']
    new_datestamp = var_dict['new_datestamp']
    mass_dest = os.path.join(mass_path,
                             DATA_PUBLICATION_STATUS_DICT['EMBARGOED'],
                             new_datestamp)
    mass_move(files_to_move, mass_dest, simulation=simulation,
              check_mass_location=True)
    mass_dir_to_delete = os.path.join(
        mass_path, DATA_PUBLICATION_STATUS_DICT['AVAILABLE'], old_datestamp)
    logger.info('Deleting old directory {0}'.format(mass_dir_to_delete))
    mass_rmdir(mass_dir_to_delete, simulation=simulation)

    mass_dir_superseded = os.path.join(
        mass_path, DATA_PUBLICATION_STATUS_DICT['SUPERSEDED'], old_datestamp)
    logger.info('Creating superseded directory with info file. \n'
                'Location: {mass_dir_superseded}\n'
                ''.format(mass_dir_superseded=mass_dir_superseded))
    log_temp_dir = tempfile.mkdtemp()
    log_fname = SUPERSEDED_INFO_FILE_STR.format(**var_dict)
    log_path = os.path.join(log_temp_dir, log_fname)
    _write_superseded_info_file(files_to_move, mass_dest, log_path)
    mass_put([log_path], mass_dir_superseded, simulation=simulation,
             check_mass_location=True)
    shutil.rmtree(log_temp_dir)


def x_move_files_for_prepending_and_appending_cmd__mutmut_19(var_dict, simulation=False):
    """
    If the state of the archive is such that we are prepending/
    appending the data to be archived to an existing dataset,
    the combined |output netCDF files| for this |MIP output variable|
    will be published with the new datestamp version. Before the new
    files are archived, the data being appended needs to be moved
    to the new datestamp version, and an info file written
    to the old version datestamp in the superseded directory to
    keep track of files that have been moved.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|.
    simulation: bool
        If true, do not execute MASS commands, but output the command that
        would be run to the log.

    Returns
    -------
    : dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|, updated the archive operations performed.

    """
    logger = logging.getLogger(__name__)
    logger.info('Moving files to new datestamp before appending new files.')
    available_files = var_dict['stored_data']['AVAILABLE']
    try:
        old_datestamp = list(available_files.keys())[0]
        files_to_move = available_files[old_datestamp]
    except IndexError:
        old_datestamp = None
        files_to_move = None

    mass_path = None
    new_datestamp = var_dict['new_datestamp']
    mass_dest = os.path.join(mass_path,
                             DATA_PUBLICATION_STATUS_DICT['EMBARGOED'],
                             new_datestamp)
    mass_move(files_to_move, mass_dest, simulation=simulation,
              check_mass_location=True)
    mass_dir_to_delete = os.path.join(
        mass_path, DATA_PUBLICATION_STATUS_DICT['AVAILABLE'], old_datestamp)
    logger.info('Deleting old directory {0}'.format(mass_dir_to_delete))
    mass_rmdir(mass_dir_to_delete, simulation=simulation)

    mass_dir_superseded = os.path.join(
        mass_path, DATA_PUBLICATION_STATUS_DICT['SUPERSEDED'], old_datestamp)
    logger.info('Creating superseded directory with info file. \n'
                'Location: {mass_dir_superseded}\n'
                ''.format(mass_dir_superseded=mass_dir_superseded))
    log_temp_dir = tempfile.mkdtemp()
    log_fname = SUPERSEDED_INFO_FILE_STR.format(**var_dict)
    log_path = os.path.join(log_temp_dir, log_fname)
    _write_superseded_info_file(files_to_move, mass_dest, log_path)
    mass_put([log_path], mass_dir_superseded, simulation=simulation,
             check_mass_location=True)
    shutil.rmtree(log_temp_dir)


def x_move_files_for_prepending_and_appending_cmd__mutmut_20(var_dict, simulation=False):
    """
    If the state of the archive is such that we are prepending/
    appending the data to be archived to an existing dataset,
    the combined |output netCDF files| for this |MIP output variable|
    will be published with the new datestamp version. Before the new
    files are archived, the data being appended needs to be moved
    to the new datestamp version, and an info file written
    to the old version datestamp in the superseded directory to
    keep track of files that have been moved.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|.
    simulation: bool
        If true, do not execute MASS commands, but output the command that
        would be run to the log.

    Returns
    -------
    : dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|, updated the archive operations performed.

    """
    logger = logging.getLogger(__name__)
    logger.info('Moving files to new datestamp before appending new files.')
    available_files = var_dict['stored_data']['AVAILABLE']
    try:
        old_datestamp = list(available_files.keys())[0]
        files_to_move = available_files[old_datestamp]
    except IndexError:
        old_datestamp = None
        files_to_move = None

    mass_path = var_dict['XXmass_pathXX']
    new_datestamp = var_dict['new_datestamp']
    mass_dest = os.path.join(mass_path,
                             DATA_PUBLICATION_STATUS_DICT['EMBARGOED'],
                             new_datestamp)
    mass_move(files_to_move, mass_dest, simulation=simulation,
              check_mass_location=True)
    mass_dir_to_delete = os.path.join(
        mass_path, DATA_PUBLICATION_STATUS_DICT['AVAILABLE'], old_datestamp)
    logger.info('Deleting old directory {0}'.format(mass_dir_to_delete))
    mass_rmdir(mass_dir_to_delete, simulation=simulation)

    mass_dir_superseded = os.path.join(
        mass_path, DATA_PUBLICATION_STATUS_DICT['SUPERSEDED'], old_datestamp)
    logger.info('Creating superseded directory with info file. \n'
                'Location: {mass_dir_superseded}\n'
                ''.format(mass_dir_superseded=mass_dir_superseded))
    log_temp_dir = tempfile.mkdtemp()
    log_fname = SUPERSEDED_INFO_FILE_STR.format(**var_dict)
    log_path = os.path.join(log_temp_dir, log_fname)
    _write_superseded_info_file(files_to_move, mass_dest, log_path)
    mass_put([log_path], mass_dir_superseded, simulation=simulation,
             check_mass_location=True)
    shutil.rmtree(log_temp_dir)


def x_move_files_for_prepending_and_appending_cmd__mutmut_21(var_dict, simulation=False):
    """
    If the state of the archive is such that we are prepending/
    appending the data to be archived to an existing dataset,
    the combined |output netCDF files| for this |MIP output variable|
    will be published with the new datestamp version. Before the new
    files are archived, the data being appended needs to be moved
    to the new datestamp version, and an info file written
    to the old version datestamp in the superseded directory to
    keep track of files that have been moved.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|.
    simulation: bool
        If true, do not execute MASS commands, but output the command that
        would be run to the log.

    Returns
    -------
    : dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|, updated the archive operations performed.

    """
    logger = logging.getLogger(__name__)
    logger.info('Moving files to new datestamp before appending new files.')
    available_files = var_dict['stored_data']['AVAILABLE']
    try:
        old_datestamp = list(available_files.keys())[0]
        files_to_move = available_files[old_datestamp]
    except IndexError:
        old_datestamp = None
        files_to_move = None

    mass_path = var_dict['MASS_PATH']
    new_datestamp = var_dict['new_datestamp']
    mass_dest = os.path.join(mass_path,
                             DATA_PUBLICATION_STATUS_DICT['EMBARGOED'],
                             new_datestamp)
    mass_move(files_to_move, mass_dest, simulation=simulation,
              check_mass_location=True)
    mass_dir_to_delete = os.path.join(
        mass_path, DATA_PUBLICATION_STATUS_DICT['AVAILABLE'], old_datestamp)
    logger.info('Deleting old directory {0}'.format(mass_dir_to_delete))
    mass_rmdir(mass_dir_to_delete, simulation=simulation)

    mass_dir_superseded = os.path.join(
        mass_path, DATA_PUBLICATION_STATUS_DICT['SUPERSEDED'], old_datestamp)
    logger.info('Creating superseded directory with info file. \n'
                'Location: {mass_dir_superseded}\n'
                ''.format(mass_dir_superseded=mass_dir_superseded))
    log_temp_dir = tempfile.mkdtemp()
    log_fname = SUPERSEDED_INFO_FILE_STR.format(**var_dict)
    log_path = os.path.join(log_temp_dir, log_fname)
    _write_superseded_info_file(files_to_move, mass_dest, log_path)
    mass_put([log_path], mass_dir_superseded, simulation=simulation,
             check_mass_location=True)
    shutil.rmtree(log_temp_dir)


def x_move_files_for_prepending_and_appending_cmd__mutmut_22(var_dict, simulation=False):
    """
    If the state of the archive is such that we are prepending/
    appending the data to be archived to an existing dataset,
    the combined |output netCDF files| for this |MIP output variable|
    will be published with the new datestamp version. Before the new
    files are archived, the data being appended needs to be moved
    to the new datestamp version, and an info file written
    to the old version datestamp in the superseded directory to
    keep track of files that have been moved.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|.
    simulation: bool
        If true, do not execute MASS commands, but output the command that
        would be run to the log.

    Returns
    -------
    : dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|, updated the archive operations performed.

    """
    logger = logging.getLogger(__name__)
    logger.info('Moving files to new datestamp before appending new files.')
    available_files = var_dict['stored_data']['AVAILABLE']
    try:
        old_datestamp = list(available_files.keys())[0]
        files_to_move = available_files[old_datestamp]
    except IndexError:
        old_datestamp = None
        files_to_move = None

    mass_path = var_dict['mass_path']
    new_datestamp = None
    mass_dest = os.path.join(mass_path,
                             DATA_PUBLICATION_STATUS_DICT['EMBARGOED'],
                             new_datestamp)
    mass_move(files_to_move, mass_dest, simulation=simulation,
              check_mass_location=True)
    mass_dir_to_delete = os.path.join(
        mass_path, DATA_PUBLICATION_STATUS_DICT['AVAILABLE'], old_datestamp)
    logger.info('Deleting old directory {0}'.format(mass_dir_to_delete))
    mass_rmdir(mass_dir_to_delete, simulation=simulation)

    mass_dir_superseded = os.path.join(
        mass_path, DATA_PUBLICATION_STATUS_DICT['SUPERSEDED'], old_datestamp)
    logger.info('Creating superseded directory with info file. \n'
                'Location: {mass_dir_superseded}\n'
                ''.format(mass_dir_superseded=mass_dir_superseded))
    log_temp_dir = tempfile.mkdtemp()
    log_fname = SUPERSEDED_INFO_FILE_STR.format(**var_dict)
    log_path = os.path.join(log_temp_dir, log_fname)
    _write_superseded_info_file(files_to_move, mass_dest, log_path)
    mass_put([log_path], mass_dir_superseded, simulation=simulation,
             check_mass_location=True)
    shutil.rmtree(log_temp_dir)


def x_move_files_for_prepending_and_appending_cmd__mutmut_23(var_dict, simulation=False):
    """
    If the state of the archive is such that we are prepending/
    appending the data to be archived to an existing dataset,
    the combined |output netCDF files| for this |MIP output variable|
    will be published with the new datestamp version. Before the new
    files are archived, the data being appended needs to be moved
    to the new datestamp version, and an info file written
    to the old version datestamp in the superseded directory to
    keep track of files that have been moved.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|.
    simulation: bool
        If true, do not execute MASS commands, but output the command that
        would be run to the log.

    Returns
    -------
    : dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|, updated the archive operations performed.

    """
    logger = logging.getLogger(__name__)
    logger.info('Moving files to new datestamp before appending new files.')
    available_files = var_dict['stored_data']['AVAILABLE']
    try:
        old_datestamp = list(available_files.keys())[0]
        files_to_move = available_files[old_datestamp]
    except IndexError:
        old_datestamp = None
        files_to_move = None

    mass_path = var_dict['mass_path']
    new_datestamp = var_dict['XXnew_datestampXX']
    mass_dest = os.path.join(mass_path,
                             DATA_PUBLICATION_STATUS_DICT['EMBARGOED'],
                             new_datestamp)
    mass_move(files_to_move, mass_dest, simulation=simulation,
              check_mass_location=True)
    mass_dir_to_delete = os.path.join(
        mass_path, DATA_PUBLICATION_STATUS_DICT['AVAILABLE'], old_datestamp)
    logger.info('Deleting old directory {0}'.format(mass_dir_to_delete))
    mass_rmdir(mass_dir_to_delete, simulation=simulation)

    mass_dir_superseded = os.path.join(
        mass_path, DATA_PUBLICATION_STATUS_DICT['SUPERSEDED'], old_datestamp)
    logger.info('Creating superseded directory with info file. \n'
                'Location: {mass_dir_superseded}\n'
                ''.format(mass_dir_superseded=mass_dir_superseded))
    log_temp_dir = tempfile.mkdtemp()
    log_fname = SUPERSEDED_INFO_FILE_STR.format(**var_dict)
    log_path = os.path.join(log_temp_dir, log_fname)
    _write_superseded_info_file(files_to_move, mass_dest, log_path)
    mass_put([log_path], mass_dir_superseded, simulation=simulation,
             check_mass_location=True)
    shutil.rmtree(log_temp_dir)


def x_move_files_for_prepending_and_appending_cmd__mutmut_24(var_dict, simulation=False):
    """
    If the state of the archive is such that we are prepending/
    appending the data to be archived to an existing dataset,
    the combined |output netCDF files| for this |MIP output variable|
    will be published with the new datestamp version. Before the new
    files are archived, the data being appended needs to be moved
    to the new datestamp version, and an info file written
    to the old version datestamp in the superseded directory to
    keep track of files that have been moved.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|.
    simulation: bool
        If true, do not execute MASS commands, but output the command that
        would be run to the log.

    Returns
    -------
    : dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|, updated the archive operations performed.

    """
    logger = logging.getLogger(__name__)
    logger.info('Moving files to new datestamp before appending new files.')
    available_files = var_dict['stored_data']['AVAILABLE']
    try:
        old_datestamp = list(available_files.keys())[0]
        files_to_move = available_files[old_datestamp]
    except IndexError:
        old_datestamp = None
        files_to_move = None

    mass_path = var_dict['mass_path']
    new_datestamp = var_dict['NEW_DATESTAMP']
    mass_dest = os.path.join(mass_path,
                             DATA_PUBLICATION_STATUS_DICT['EMBARGOED'],
                             new_datestamp)
    mass_move(files_to_move, mass_dest, simulation=simulation,
              check_mass_location=True)
    mass_dir_to_delete = os.path.join(
        mass_path, DATA_PUBLICATION_STATUS_DICT['AVAILABLE'], old_datestamp)
    logger.info('Deleting old directory {0}'.format(mass_dir_to_delete))
    mass_rmdir(mass_dir_to_delete, simulation=simulation)

    mass_dir_superseded = os.path.join(
        mass_path, DATA_PUBLICATION_STATUS_DICT['SUPERSEDED'], old_datestamp)
    logger.info('Creating superseded directory with info file. \n'
                'Location: {mass_dir_superseded}\n'
                ''.format(mass_dir_superseded=mass_dir_superseded))
    log_temp_dir = tempfile.mkdtemp()
    log_fname = SUPERSEDED_INFO_FILE_STR.format(**var_dict)
    log_path = os.path.join(log_temp_dir, log_fname)
    _write_superseded_info_file(files_to_move, mass_dest, log_path)
    mass_put([log_path], mass_dir_superseded, simulation=simulation,
             check_mass_location=True)
    shutil.rmtree(log_temp_dir)


def x_move_files_for_prepending_and_appending_cmd__mutmut_25(var_dict, simulation=False):
    """
    If the state of the archive is such that we are prepending/
    appending the data to be archived to an existing dataset,
    the combined |output netCDF files| for this |MIP output variable|
    will be published with the new datestamp version. Before the new
    files are archived, the data being appended needs to be moved
    to the new datestamp version, and an info file written
    to the old version datestamp in the superseded directory to
    keep track of files that have been moved.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|.
    simulation: bool
        If true, do not execute MASS commands, but output the command that
        would be run to the log.

    Returns
    -------
    : dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|, updated the archive operations performed.

    """
    logger = logging.getLogger(__name__)
    logger.info('Moving files to new datestamp before appending new files.')
    available_files = var_dict['stored_data']['AVAILABLE']
    try:
        old_datestamp = list(available_files.keys())[0]
        files_to_move = available_files[old_datestamp]
    except IndexError:
        old_datestamp = None
        files_to_move = None

    mass_path = var_dict['mass_path']
    new_datestamp = var_dict['new_datestamp']
    mass_dest = None
    mass_move(files_to_move, mass_dest, simulation=simulation,
              check_mass_location=True)
    mass_dir_to_delete = os.path.join(
        mass_path, DATA_PUBLICATION_STATUS_DICT['AVAILABLE'], old_datestamp)
    logger.info('Deleting old directory {0}'.format(mass_dir_to_delete))
    mass_rmdir(mass_dir_to_delete, simulation=simulation)

    mass_dir_superseded = os.path.join(
        mass_path, DATA_PUBLICATION_STATUS_DICT['SUPERSEDED'], old_datestamp)
    logger.info('Creating superseded directory with info file. \n'
                'Location: {mass_dir_superseded}\n'
                ''.format(mass_dir_superseded=mass_dir_superseded))
    log_temp_dir = tempfile.mkdtemp()
    log_fname = SUPERSEDED_INFO_FILE_STR.format(**var_dict)
    log_path = os.path.join(log_temp_dir, log_fname)
    _write_superseded_info_file(files_to_move, mass_dest, log_path)
    mass_put([log_path], mass_dir_superseded, simulation=simulation,
             check_mass_location=True)
    shutil.rmtree(log_temp_dir)


def x_move_files_for_prepending_and_appending_cmd__mutmut_26(var_dict, simulation=False):
    """
    If the state of the archive is such that we are prepending/
    appending the data to be archived to an existing dataset,
    the combined |output netCDF files| for this |MIP output variable|
    will be published with the new datestamp version. Before the new
    files are archived, the data being appended needs to be moved
    to the new datestamp version, and an info file written
    to the old version datestamp in the superseded directory to
    keep track of files that have been moved.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|.
    simulation: bool
        If true, do not execute MASS commands, but output the command that
        would be run to the log.

    Returns
    -------
    : dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|, updated the archive operations performed.

    """
    logger = logging.getLogger(__name__)
    logger.info('Moving files to new datestamp before appending new files.')
    available_files = var_dict['stored_data']['AVAILABLE']
    try:
        old_datestamp = list(available_files.keys())[0]
        files_to_move = available_files[old_datestamp]
    except IndexError:
        old_datestamp = None
        files_to_move = None

    mass_path = var_dict['mass_path']
    new_datestamp = var_dict['new_datestamp']
    mass_dest = os.path.join(None,
                             DATA_PUBLICATION_STATUS_DICT['EMBARGOED'],
                             new_datestamp)
    mass_move(files_to_move, mass_dest, simulation=simulation,
              check_mass_location=True)
    mass_dir_to_delete = os.path.join(
        mass_path, DATA_PUBLICATION_STATUS_DICT['AVAILABLE'], old_datestamp)
    logger.info('Deleting old directory {0}'.format(mass_dir_to_delete))
    mass_rmdir(mass_dir_to_delete, simulation=simulation)

    mass_dir_superseded = os.path.join(
        mass_path, DATA_PUBLICATION_STATUS_DICT['SUPERSEDED'], old_datestamp)
    logger.info('Creating superseded directory with info file. \n'
                'Location: {mass_dir_superseded}\n'
                ''.format(mass_dir_superseded=mass_dir_superseded))
    log_temp_dir = tempfile.mkdtemp()
    log_fname = SUPERSEDED_INFO_FILE_STR.format(**var_dict)
    log_path = os.path.join(log_temp_dir, log_fname)
    _write_superseded_info_file(files_to_move, mass_dest, log_path)
    mass_put([log_path], mass_dir_superseded, simulation=simulation,
             check_mass_location=True)
    shutil.rmtree(log_temp_dir)


def x_move_files_for_prepending_and_appending_cmd__mutmut_27(var_dict, simulation=False):
    """
    If the state of the archive is such that we are prepending/
    appending the data to be archived to an existing dataset,
    the combined |output netCDF files| for this |MIP output variable|
    will be published with the new datestamp version. Before the new
    files are archived, the data being appended needs to be moved
    to the new datestamp version, and an info file written
    to the old version datestamp in the superseded directory to
    keep track of files that have been moved.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|.
    simulation: bool
        If true, do not execute MASS commands, but output the command that
        would be run to the log.

    Returns
    -------
    : dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|, updated the archive operations performed.

    """
    logger = logging.getLogger(__name__)
    logger.info('Moving files to new datestamp before appending new files.')
    available_files = var_dict['stored_data']['AVAILABLE']
    try:
        old_datestamp = list(available_files.keys())[0]
        files_to_move = available_files[old_datestamp]
    except IndexError:
        old_datestamp = None
        files_to_move = None

    mass_path = var_dict['mass_path']
    new_datestamp = var_dict['new_datestamp']
    mass_dest = os.path.join(mass_path,
                             None,
                             new_datestamp)
    mass_move(files_to_move, mass_dest, simulation=simulation,
              check_mass_location=True)
    mass_dir_to_delete = os.path.join(
        mass_path, DATA_PUBLICATION_STATUS_DICT['AVAILABLE'], old_datestamp)
    logger.info('Deleting old directory {0}'.format(mass_dir_to_delete))
    mass_rmdir(mass_dir_to_delete, simulation=simulation)

    mass_dir_superseded = os.path.join(
        mass_path, DATA_PUBLICATION_STATUS_DICT['SUPERSEDED'], old_datestamp)
    logger.info('Creating superseded directory with info file. \n'
                'Location: {mass_dir_superseded}\n'
                ''.format(mass_dir_superseded=mass_dir_superseded))
    log_temp_dir = tempfile.mkdtemp()
    log_fname = SUPERSEDED_INFO_FILE_STR.format(**var_dict)
    log_path = os.path.join(log_temp_dir, log_fname)
    _write_superseded_info_file(files_to_move, mass_dest, log_path)
    mass_put([log_path], mass_dir_superseded, simulation=simulation,
             check_mass_location=True)
    shutil.rmtree(log_temp_dir)


def x_move_files_for_prepending_and_appending_cmd__mutmut_28(var_dict, simulation=False):
    """
    If the state of the archive is such that we are prepending/
    appending the data to be archived to an existing dataset,
    the combined |output netCDF files| for this |MIP output variable|
    will be published with the new datestamp version. Before the new
    files are archived, the data being appended needs to be moved
    to the new datestamp version, and an info file written
    to the old version datestamp in the superseded directory to
    keep track of files that have been moved.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|.
    simulation: bool
        If true, do not execute MASS commands, but output the command that
        would be run to the log.

    Returns
    -------
    : dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|, updated the archive operations performed.

    """
    logger = logging.getLogger(__name__)
    logger.info('Moving files to new datestamp before appending new files.')
    available_files = var_dict['stored_data']['AVAILABLE']
    try:
        old_datestamp = list(available_files.keys())[0]
        files_to_move = available_files[old_datestamp]
    except IndexError:
        old_datestamp = None
        files_to_move = None

    mass_path = var_dict['mass_path']
    new_datestamp = var_dict['new_datestamp']
    mass_dest = os.path.join(mass_path,
                             DATA_PUBLICATION_STATUS_DICT['EMBARGOED'],
                             None)
    mass_move(files_to_move, mass_dest, simulation=simulation,
              check_mass_location=True)
    mass_dir_to_delete = os.path.join(
        mass_path, DATA_PUBLICATION_STATUS_DICT['AVAILABLE'], old_datestamp)
    logger.info('Deleting old directory {0}'.format(mass_dir_to_delete))
    mass_rmdir(mass_dir_to_delete, simulation=simulation)

    mass_dir_superseded = os.path.join(
        mass_path, DATA_PUBLICATION_STATUS_DICT['SUPERSEDED'], old_datestamp)
    logger.info('Creating superseded directory with info file. \n'
                'Location: {mass_dir_superseded}\n'
                ''.format(mass_dir_superseded=mass_dir_superseded))
    log_temp_dir = tempfile.mkdtemp()
    log_fname = SUPERSEDED_INFO_FILE_STR.format(**var_dict)
    log_path = os.path.join(log_temp_dir, log_fname)
    _write_superseded_info_file(files_to_move, mass_dest, log_path)
    mass_put([log_path], mass_dir_superseded, simulation=simulation,
             check_mass_location=True)
    shutil.rmtree(log_temp_dir)


def x_move_files_for_prepending_and_appending_cmd__mutmut_29(var_dict, simulation=False):
    """
    If the state of the archive is such that we are prepending/
    appending the data to be archived to an existing dataset,
    the combined |output netCDF files| for this |MIP output variable|
    will be published with the new datestamp version. Before the new
    files are archived, the data being appended needs to be moved
    to the new datestamp version, and an info file written
    to the old version datestamp in the superseded directory to
    keep track of files that have been moved.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|.
    simulation: bool
        If true, do not execute MASS commands, but output the command that
        would be run to the log.

    Returns
    -------
    : dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|, updated the archive operations performed.

    """
    logger = logging.getLogger(__name__)
    logger.info('Moving files to new datestamp before appending new files.')
    available_files = var_dict['stored_data']['AVAILABLE']
    try:
        old_datestamp = list(available_files.keys())[0]
        files_to_move = available_files[old_datestamp]
    except IndexError:
        old_datestamp = None
        files_to_move = None

    mass_path = var_dict['mass_path']
    new_datestamp = var_dict['new_datestamp']
    mass_dest = os.path.join(DATA_PUBLICATION_STATUS_DICT['EMBARGOED'],
                             new_datestamp)
    mass_move(files_to_move, mass_dest, simulation=simulation,
              check_mass_location=True)
    mass_dir_to_delete = os.path.join(
        mass_path, DATA_PUBLICATION_STATUS_DICT['AVAILABLE'], old_datestamp)
    logger.info('Deleting old directory {0}'.format(mass_dir_to_delete))
    mass_rmdir(mass_dir_to_delete, simulation=simulation)

    mass_dir_superseded = os.path.join(
        mass_path, DATA_PUBLICATION_STATUS_DICT['SUPERSEDED'], old_datestamp)
    logger.info('Creating superseded directory with info file. \n'
                'Location: {mass_dir_superseded}\n'
                ''.format(mass_dir_superseded=mass_dir_superseded))
    log_temp_dir = tempfile.mkdtemp()
    log_fname = SUPERSEDED_INFO_FILE_STR.format(**var_dict)
    log_path = os.path.join(log_temp_dir, log_fname)
    _write_superseded_info_file(files_to_move, mass_dest, log_path)
    mass_put([log_path], mass_dir_superseded, simulation=simulation,
             check_mass_location=True)
    shutil.rmtree(log_temp_dir)


def x_move_files_for_prepending_and_appending_cmd__mutmut_30(var_dict, simulation=False):
    """
    If the state of the archive is such that we are prepending/
    appending the data to be archived to an existing dataset,
    the combined |output netCDF files| for this |MIP output variable|
    will be published with the new datestamp version. Before the new
    files are archived, the data being appended needs to be moved
    to the new datestamp version, and an info file written
    to the old version datestamp in the superseded directory to
    keep track of files that have been moved.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|.
    simulation: bool
        If true, do not execute MASS commands, but output the command that
        would be run to the log.

    Returns
    -------
    : dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|, updated the archive operations performed.

    """
    logger = logging.getLogger(__name__)
    logger.info('Moving files to new datestamp before appending new files.')
    available_files = var_dict['stored_data']['AVAILABLE']
    try:
        old_datestamp = list(available_files.keys())[0]
        files_to_move = available_files[old_datestamp]
    except IndexError:
        old_datestamp = None
        files_to_move = None

    mass_path = var_dict['mass_path']
    new_datestamp = var_dict['new_datestamp']
    mass_dest = os.path.join(mass_path,
                             new_datestamp)
    mass_move(files_to_move, mass_dest, simulation=simulation,
              check_mass_location=True)
    mass_dir_to_delete = os.path.join(
        mass_path, DATA_PUBLICATION_STATUS_DICT['AVAILABLE'], old_datestamp)
    logger.info('Deleting old directory {0}'.format(mass_dir_to_delete))
    mass_rmdir(mass_dir_to_delete, simulation=simulation)

    mass_dir_superseded = os.path.join(
        mass_path, DATA_PUBLICATION_STATUS_DICT['SUPERSEDED'], old_datestamp)
    logger.info('Creating superseded directory with info file. \n'
                'Location: {mass_dir_superseded}\n'
                ''.format(mass_dir_superseded=mass_dir_superseded))
    log_temp_dir = tempfile.mkdtemp()
    log_fname = SUPERSEDED_INFO_FILE_STR.format(**var_dict)
    log_path = os.path.join(log_temp_dir, log_fname)
    _write_superseded_info_file(files_to_move, mass_dest, log_path)
    mass_put([log_path], mass_dir_superseded, simulation=simulation,
             check_mass_location=True)
    shutil.rmtree(log_temp_dir)


def x_move_files_for_prepending_and_appending_cmd__mutmut_31(var_dict, simulation=False):
    """
    If the state of the archive is such that we are prepending/
    appending the data to be archived to an existing dataset,
    the combined |output netCDF files| for this |MIP output variable|
    will be published with the new datestamp version. Before the new
    files are archived, the data being appended needs to be moved
    to the new datestamp version, and an info file written
    to the old version datestamp in the superseded directory to
    keep track of files that have been moved.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|.
    simulation: bool
        If true, do not execute MASS commands, but output the command that
        would be run to the log.

    Returns
    -------
    : dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|, updated the archive operations performed.

    """
    logger = logging.getLogger(__name__)
    logger.info('Moving files to new datestamp before appending new files.')
    available_files = var_dict['stored_data']['AVAILABLE']
    try:
        old_datestamp = list(available_files.keys())[0]
        files_to_move = available_files[old_datestamp]
    except IndexError:
        old_datestamp = None
        files_to_move = None

    mass_path = var_dict['mass_path']
    new_datestamp = var_dict['new_datestamp']
    mass_dest = os.path.join(mass_path,
                             DATA_PUBLICATION_STATUS_DICT['EMBARGOED'],
                             )
    mass_move(files_to_move, mass_dest, simulation=simulation,
              check_mass_location=True)
    mass_dir_to_delete = os.path.join(
        mass_path, DATA_PUBLICATION_STATUS_DICT['AVAILABLE'], old_datestamp)
    logger.info('Deleting old directory {0}'.format(mass_dir_to_delete))
    mass_rmdir(mass_dir_to_delete, simulation=simulation)

    mass_dir_superseded = os.path.join(
        mass_path, DATA_PUBLICATION_STATUS_DICT['SUPERSEDED'], old_datestamp)
    logger.info('Creating superseded directory with info file. \n'
                'Location: {mass_dir_superseded}\n'
                ''.format(mass_dir_superseded=mass_dir_superseded))
    log_temp_dir = tempfile.mkdtemp()
    log_fname = SUPERSEDED_INFO_FILE_STR.format(**var_dict)
    log_path = os.path.join(log_temp_dir, log_fname)
    _write_superseded_info_file(files_to_move, mass_dest, log_path)
    mass_put([log_path], mass_dir_superseded, simulation=simulation,
             check_mass_location=True)
    shutil.rmtree(log_temp_dir)


def x_move_files_for_prepending_and_appending_cmd__mutmut_32(var_dict, simulation=False):
    """
    If the state of the archive is such that we are prepending/
    appending the data to be archived to an existing dataset,
    the combined |output netCDF files| for this |MIP output variable|
    will be published with the new datestamp version. Before the new
    files are archived, the data being appended needs to be moved
    to the new datestamp version, and an info file written
    to the old version datestamp in the superseded directory to
    keep track of files that have been moved.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|.
    simulation: bool
        If true, do not execute MASS commands, but output the command that
        would be run to the log.

    Returns
    -------
    : dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|, updated the archive operations performed.

    """
    logger = logging.getLogger(__name__)
    logger.info('Moving files to new datestamp before appending new files.')
    available_files = var_dict['stored_data']['AVAILABLE']
    try:
        old_datestamp = list(available_files.keys())[0]
        files_to_move = available_files[old_datestamp]
    except IndexError:
        old_datestamp = None
        files_to_move = None

    mass_path = var_dict['mass_path']
    new_datestamp = var_dict['new_datestamp']
    mass_dest = os.path.join(mass_path,
                             DATA_PUBLICATION_STATUS_DICT['XXEMBARGOEDXX'],
                             new_datestamp)
    mass_move(files_to_move, mass_dest, simulation=simulation,
              check_mass_location=True)
    mass_dir_to_delete = os.path.join(
        mass_path, DATA_PUBLICATION_STATUS_DICT['AVAILABLE'], old_datestamp)
    logger.info('Deleting old directory {0}'.format(mass_dir_to_delete))
    mass_rmdir(mass_dir_to_delete, simulation=simulation)

    mass_dir_superseded = os.path.join(
        mass_path, DATA_PUBLICATION_STATUS_DICT['SUPERSEDED'], old_datestamp)
    logger.info('Creating superseded directory with info file. \n'
                'Location: {mass_dir_superseded}\n'
                ''.format(mass_dir_superseded=mass_dir_superseded))
    log_temp_dir = tempfile.mkdtemp()
    log_fname = SUPERSEDED_INFO_FILE_STR.format(**var_dict)
    log_path = os.path.join(log_temp_dir, log_fname)
    _write_superseded_info_file(files_to_move, mass_dest, log_path)
    mass_put([log_path], mass_dir_superseded, simulation=simulation,
             check_mass_location=True)
    shutil.rmtree(log_temp_dir)


def x_move_files_for_prepending_and_appending_cmd__mutmut_33(var_dict, simulation=False):
    """
    If the state of the archive is such that we are prepending/
    appending the data to be archived to an existing dataset,
    the combined |output netCDF files| for this |MIP output variable|
    will be published with the new datestamp version. Before the new
    files are archived, the data being appended needs to be moved
    to the new datestamp version, and an info file written
    to the old version datestamp in the superseded directory to
    keep track of files that have been moved.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|.
    simulation: bool
        If true, do not execute MASS commands, but output the command that
        would be run to the log.

    Returns
    -------
    : dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|, updated the archive operations performed.

    """
    logger = logging.getLogger(__name__)
    logger.info('Moving files to new datestamp before appending new files.')
    available_files = var_dict['stored_data']['AVAILABLE']
    try:
        old_datestamp = list(available_files.keys())[0]
        files_to_move = available_files[old_datestamp]
    except IndexError:
        old_datestamp = None
        files_to_move = None

    mass_path = var_dict['mass_path']
    new_datestamp = var_dict['new_datestamp']
    mass_dest = os.path.join(mass_path,
                             DATA_PUBLICATION_STATUS_DICT['embargoed'],
                             new_datestamp)
    mass_move(files_to_move, mass_dest, simulation=simulation,
              check_mass_location=True)
    mass_dir_to_delete = os.path.join(
        mass_path, DATA_PUBLICATION_STATUS_DICT['AVAILABLE'], old_datestamp)
    logger.info('Deleting old directory {0}'.format(mass_dir_to_delete))
    mass_rmdir(mass_dir_to_delete, simulation=simulation)

    mass_dir_superseded = os.path.join(
        mass_path, DATA_PUBLICATION_STATUS_DICT['SUPERSEDED'], old_datestamp)
    logger.info('Creating superseded directory with info file. \n'
                'Location: {mass_dir_superseded}\n'
                ''.format(mass_dir_superseded=mass_dir_superseded))
    log_temp_dir = tempfile.mkdtemp()
    log_fname = SUPERSEDED_INFO_FILE_STR.format(**var_dict)
    log_path = os.path.join(log_temp_dir, log_fname)
    _write_superseded_info_file(files_to_move, mass_dest, log_path)
    mass_put([log_path], mass_dir_superseded, simulation=simulation,
             check_mass_location=True)
    shutil.rmtree(log_temp_dir)


def x_move_files_for_prepending_and_appending_cmd__mutmut_34(var_dict, simulation=False):
    """
    If the state of the archive is such that we are prepending/
    appending the data to be archived to an existing dataset,
    the combined |output netCDF files| for this |MIP output variable|
    will be published with the new datestamp version. Before the new
    files are archived, the data being appended needs to be moved
    to the new datestamp version, and an info file written
    to the old version datestamp in the superseded directory to
    keep track of files that have been moved.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|.
    simulation: bool
        If true, do not execute MASS commands, but output the command that
        would be run to the log.

    Returns
    -------
    : dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|, updated the archive operations performed.

    """
    logger = logging.getLogger(__name__)
    logger.info('Moving files to new datestamp before appending new files.')
    available_files = var_dict['stored_data']['AVAILABLE']
    try:
        old_datestamp = list(available_files.keys())[0]
        files_to_move = available_files[old_datestamp]
    except IndexError:
        old_datestamp = None
        files_to_move = None

    mass_path = var_dict['mass_path']
    new_datestamp = var_dict['new_datestamp']
    mass_dest = os.path.join(mass_path,
                             DATA_PUBLICATION_STATUS_DICT['EMBARGOED'],
                             new_datestamp)
    mass_move(None, mass_dest, simulation=simulation,
              check_mass_location=True)
    mass_dir_to_delete = os.path.join(
        mass_path, DATA_PUBLICATION_STATUS_DICT['AVAILABLE'], old_datestamp)
    logger.info('Deleting old directory {0}'.format(mass_dir_to_delete))
    mass_rmdir(mass_dir_to_delete, simulation=simulation)

    mass_dir_superseded = os.path.join(
        mass_path, DATA_PUBLICATION_STATUS_DICT['SUPERSEDED'], old_datestamp)
    logger.info('Creating superseded directory with info file. \n'
                'Location: {mass_dir_superseded}\n'
                ''.format(mass_dir_superseded=mass_dir_superseded))
    log_temp_dir = tempfile.mkdtemp()
    log_fname = SUPERSEDED_INFO_FILE_STR.format(**var_dict)
    log_path = os.path.join(log_temp_dir, log_fname)
    _write_superseded_info_file(files_to_move, mass_dest, log_path)
    mass_put([log_path], mass_dir_superseded, simulation=simulation,
             check_mass_location=True)
    shutil.rmtree(log_temp_dir)


def x_move_files_for_prepending_and_appending_cmd__mutmut_35(var_dict, simulation=False):
    """
    If the state of the archive is such that we are prepending/
    appending the data to be archived to an existing dataset,
    the combined |output netCDF files| for this |MIP output variable|
    will be published with the new datestamp version. Before the new
    files are archived, the data being appended needs to be moved
    to the new datestamp version, and an info file written
    to the old version datestamp in the superseded directory to
    keep track of files that have been moved.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|.
    simulation: bool
        If true, do not execute MASS commands, but output the command that
        would be run to the log.

    Returns
    -------
    : dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|, updated the archive operations performed.

    """
    logger = logging.getLogger(__name__)
    logger.info('Moving files to new datestamp before appending new files.')
    available_files = var_dict['stored_data']['AVAILABLE']
    try:
        old_datestamp = list(available_files.keys())[0]
        files_to_move = available_files[old_datestamp]
    except IndexError:
        old_datestamp = None
        files_to_move = None

    mass_path = var_dict['mass_path']
    new_datestamp = var_dict['new_datestamp']
    mass_dest = os.path.join(mass_path,
                             DATA_PUBLICATION_STATUS_DICT['EMBARGOED'],
                             new_datestamp)
    mass_move(files_to_move, None, simulation=simulation,
              check_mass_location=True)
    mass_dir_to_delete = os.path.join(
        mass_path, DATA_PUBLICATION_STATUS_DICT['AVAILABLE'], old_datestamp)
    logger.info('Deleting old directory {0}'.format(mass_dir_to_delete))
    mass_rmdir(mass_dir_to_delete, simulation=simulation)

    mass_dir_superseded = os.path.join(
        mass_path, DATA_PUBLICATION_STATUS_DICT['SUPERSEDED'], old_datestamp)
    logger.info('Creating superseded directory with info file. \n'
                'Location: {mass_dir_superseded}\n'
                ''.format(mass_dir_superseded=mass_dir_superseded))
    log_temp_dir = tempfile.mkdtemp()
    log_fname = SUPERSEDED_INFO_FILE_STR.format(**var_dict)
    log_path = os.path.join(log_temp_dir, log_fname)
    _write_superseded_info_file(files_to_move, mass_dest, log_path)
    mass_put([log_path], mass_dir_superseded, simulation=simulation,
             check_mass_location=True)
    shutil.rmtree(log_temp_dir)


def x_move_files_for_prepending_and_appending_cmd__mutmut_36(var_dict, simulation=False):
    """
    If the state of the archive is such that we are prepending/
    appending the data to be archived to an existing dataset,
    the combined |output netCDF files| for this |MIP output variable|
    will be published with the new datestamp version. Before the new
    files are archived, the data being appended needs to be moved
    to the new datestamp version, and an info file written
    to the old version datestamp in the superseded directory to
    keep track of files that have been moved.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|.
    simulation: bool
        If true, do not execute MASS commands, but output the command that
        would be run to the log.

    Returns
    -------
    : dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|, updated the archive operations performed.

    """
    logger = logging.getLogger(__name__)
    logger.info('Moving files to new datestamp before appending new files.')
    available_files = var_dict['stored_data']['AVAILABLE']
    try:
        old_datestamp = list(available_files.keys())[0]
        files_to_move = available_files[old_datestamp]
    except IndexError:
        old_datestamp = None
        files_to_move = None

    mass_path = var_dict['mass_path']
    new_datestamp = var_dict['new_datestamp']
    mass_dest = os.path.join(mass_path,
                             DATA_PUBLICATION_STATUS_DICT['EMBARGOED'],
                             new_datestamp)
    mass_move(files_to_move, mass_dest, simulation=None,
              check_mass_location=True)
    mass_dir_to_delete = os.path.join(
        mass_path, DATA_PUBLICATION_STATUS_DICT['AVAILABLE'], old_datestamp)
    logger.info('Deleting old directory {0}'.format(mass_dir_to_delete))
    mass_rmdir(mass_dir_to_delete, simulation=simulation)

    mass_dir_superseded = os.path.join(
        mass_path, DATA_PUBLICATION_STATUS_DICT['SUPERSEDED'], old_datestamp)
    logger.info('Creating superseded directory with info file. \n'
                'Location: {mass_dir_superseded}\n'
                ''.format(mass_dir_superseded=mass_dir_superseded))
    log_temp_dir = tempfile.mkdtemp()
    log_fname = SUPERSEDED_INFO_FILE_STR.format(**var_dict)
    log_path = os.path.join(log_temp_dir, log_fname)
    _write_superseded_info_file(files_to_move, mass_dest, log_path)
    mass_put([log_path], mass_dir_superseded, simulation=simulation,
             check_mass_location=True)
    shutil.rmtree(log_temp_dir)


def x_move_files_for_prepending_and_appending_cmd__mutmut_37(var_dict, simulation=False):
    """
    If the state of the archive is such that we are prepending/
    appending the data to be archived to an existing dataset,
    the combined |output netCDF files| for this |MIP output variable|
    will be published with the new datestamp version. Before the new
    files are archived, the data being appended needs to be moved
    to the new datestamp version, and an info file written
    to the old version datestamp in the superseded directory to
    keep track of files that have been moved.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|.
    simulation: bool
        If true, do not execute MASS commands, but output the command that
        would be run to the log.

    Returns
    -------
    : dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|, updated the archive operations performed.

    """
    logger = logging.getLogger(__name__)
    logger.info('Moving files to new datestamp before appending new files.')
    available_files = var_dict['stored_data']['AVAILABLE']
    try:
        old_datestamp = list(available_files.keys())[0]
        files_to_move = available_files[old_datestamp]
    except IndexError:
        old_datestamp = None
        files_to_move = None

    mass_path = var_dict['mass_path']
    new_datestamp = var_dict['new_datestamp']
    mass_dest = os.path.join(mass_path,
                             DATA_PUBLICATION_STATUS_DICT['EMBARGOED'],
                             new_datestamp)
    mass_move(files_to_move, mass_dest, simulation=simulation,
              check_mass_location=None)
    mass_dir_to_delete = os.path.join(
        mass_path, DATA_PUBLICATION_STATUS_DICT['AVAILABLE'], old_datestamp)
    logger.info('Deleting old directory {0}'.format(mass_dir_to_delete))
    mass_rmdir(mass_dir_to_delete, simulation=simulation)

    mass_dir_superseded = os.path.join(
        mass_path, DATA_PUBLICATION_STATUS_DICT['SUPERSEDED'], old_datestamp)
    logger.info('Creating superseded directory with info file. \n'
                'Location: {mass_dir_superseded}\n'
                ''.format(mass_dir_superseded=mass_dir_superseded))
    log_temp_dir = tempfile.mkdtemp()
    log_fname = SUPERSEDED_INFO_FILE_STR.format(**var_dict)
    log_path = os.path.join(log_temp_dir, log_fname)
    _write_superseded_info_file(files_to_move, mass_dest, log_path)
    mass_put([log_path], mass_dir_superseded, simulation=simulation,
             check_mass_location=True)
    shutil.rmtree(log_temp_dir)


def x_move_files_for_prepending_and_appending_cmd__mutmut_38(var_dict, simulation=False):
    """
    If the state of the archive is such that we are prepending/
    appending the data to be archived to an existing dataset,
    the combined |output netCDF files| for this |MIP output variable|
    will be published with the new datestamp version. Before the new
    files are archived, the data being appended needs to be moved
    to the new datestamp version, and an info file written
    to the old version datestamp in the superseded directory to
    keep track of files that have been moved.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|.
    simulation: bool
        If true, do not execute MASS commands, but output the command that
        would be run to the log.

    Returns
    -------
    : dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|, updated the archive operations performed.

    """
    logger = logging.getLogger(__name__)
    logger.info('Moving files to new datestamp before appending new files.')
    available_files = var_dict['stored_data']['AVAILABLE']
    try:
        old_datestamp = list(available_files.keys())[0]
        files_to_move = available_files[old_datestamp]
    except IndexError:
        old_datestamp = None
        files_to_move = None

    mass_path = var_dict['mass_path']
    new_datestamp = var_dict['new_datestamp']
    mass_dest = os.path.join(mass_path,
                             DATA_PUBLICATION_STATUS_DICT['EMBARGOED'],
                             new_datestamp)
    mass_move(mass_dest, simulation=simulation,
              check_mass_location=True)
    mass_dir_to_delete = os.path.join(
        mass_path, DATA_PUBLICATION_STATUS_DICT['AVAILABLE'], old_datestamp)
    logger.info('Deleting old directory {0}'.format(mass_dir_to_delete))
    mass_rmdir(mass_dir_to_delete, simulation=simulation)

    mass_dir_superseded = os.path.join(
        mass_path, DATA_PUBLICATION_STATUS_DICT['SUPERSEDED'], old_datestamp)
    logger.info('Creating superseded directory with info file. \n'
                'Location: {mass_dir_superseded}\n'
                ''.format(mass_dir_superseded=mass_dir_superseded))
    log_temp_dir = tempfile.mkdtemp()
    log_fname = SUPERSEDED_INFO_FILE_STR.format(**var_dict)
    log_path = os.path.join(log_temp_dir, log_fname)
    _write_superseded_info_file(files_to_move, mass_dest, log_path)
    mass_put([log_path], mass_dir_superseded, simulation=simulation,
             check_mass_location=True)
    shutil.rmtree(log_temp_dir)


def x_move_files_for_prepending_and_appending_cmd__mutmut_39(var_dict, simulation=False):
    """
    If the state of the archive is such that we are prepending/
    appending the data to be archived to an existing dataset,
    the combined |output netCDF files| for this |MIP output variable|
    will be published with the new datestamp version. Before the new
    files are archived, the data being appended needs to be moved
    to the new datestamp version, and an info file written
    to the old version datestamp in the superseded directory to
    keep track of files that have been moved.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|.
    simulation: bool
        If true, do not execute MASS commands, but output the command that
        would be run to the log.

    Returns
    -------
    : dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|, updated the archive operations performed.

    """
    logger = logging.getLogger(__name__)
    logger.info('Moving files to new datestamp before appending new files.')
    available_files = var_dict['stored_data']['AVAILABLE']
    try:
        old_datestamp = list(available_files.keys())[0]
        files_to_move = available_files[old_datestamp]
    except IndexError:
        old_datestamp = None
        files_to_move = None

    mass_path = var_dict['mass_path']
    new_datestamp = var_dict['new_datestamp']
    mass_dest = os.path.join(mass_path,
                             DATA_PUBLICATION_STATUS_DICT['EMBARGOED'],
                             new_datestamp)
    mass_move(files_to_move, simulation=simulation,
              check_mass_location=True)
    mass_dir_to_delete = os.path.join(
        mass_path, DATA_PUBLICATION_STATUS_DICT['AVAILABLE'], old_datestamp)
    logger.info('Deleting old directory {0}'.format(mass_dir_to_delete))
    mass_rmdir(mass_dir_to_delete, simulation=simulation)

    mass_dir_superseded = os.path.join(
        mass_path, DATA_PUBLICATION_STATUS_DICT['SUPERSEDED'], old_datestamp)
    logger.info('Creating superseded directory with info file. \n'
                'Location: {mass_dir_superseded}\n'
                ''.format(mass_dir_superseded=mass_dir_superseded))
    log_temp_dir = tempfile.mkdtemp()
    log_fname = SUPERSEDED_INFO_FILE_STR.format(**var_dict)
    log_path = os.path.join(log_temp_dir, log_fname)
    _write_superseded_info_file(files_to_move, mass_dest, log_path)
    mass_put([log_path], mass_dir_superseded, simulation=simulation,
             check_mass_location=True)
    shutil.rmtree(log_temp_dir)


def x_move_files_for_prepending_and_appending_cmd__mutmut_40(var_dict, simulation=False):
    """
    If the state of the archive is such that we are prepending/
    appending the data to be archived to an existing dataset,
    the combined |output netCDF files| for this |MIP output variable|
    will be published with the new datestamp version. Before the new
    files are archived, the data being appended needs to be moved
    to the new datestamp version, and an info file written
    to the old version datestamp in the superseded directory to
    keep track of files that have been moved.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|.
    simulation: bool
        If true, do not execute MASS commands, but output the command that
        would be run to the log.

    Returns
    -------
    : dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|, updated the archive operations performed.

    """
    logger = logging.getLogger(__name__)
    logger.info('Moving files to new datestamp before appending new files.')
    available_files = var_dict['stored_data']['AVAILABLE']
    try:
        old_datestamp = list(available_files.keys())[0]
        files_to_move = available_files[old_datestamp]
    except IndexError:
        old_datestamp = None
        files_to_move = None

    mass_path = var_dict['mass_path']
    new_datestamp = var_dict['new_datestamp']
    mass_dest = os.path.join(mass_path,
                             DATA_PUBLICATION_STATUS_DICT['EMBARGOED'],
                             new_datestamp)
    mass_move(files_to_move, mass_dest, check_mass_location=True)
    mass_dir_to_delete = os.path.join(
        mass_path, DATA_PUBLICATION_STATUS_DICT['AVAILABLE'], old_datestamp)
    logger.info('Deleting old directory {0}'.format(mass_dir_to_delete))
    mass_rmdir(mass_dir_to_delete, simulation=simulation)

    mass_dir_superseded = os.path.join(
        mass_path, DATA_PUBLICATION_STATUS_DICT['SUPERSEDED'], old_datestamp)
    logger.info('Creating superseded directory with info file. \n'
                'Location: {mass_dir_superseded}\n'
                ''.format(mass_dir_superseded=mass_dir_superseded))
    log_temp_dir = tempfile.mkdtemp()
    log_fname = SUPERSEDED_INFO_FILE_STR.format(**var_dict)
    log_path = os.path.join(log_temp_dir, log_fname)
    _write_superseded_info_file(files_to_move, mass_dest, log_path)
    mass_put([log_path], mass_dir_superseded, simulation=simulation,
             check_mass_location=True)
    shutil.rmtree(log_temp_dir)


def x_move_files_for_prepending_and_appending_cmd__mutmut_41(var_dict, simulation=False):
    """
    If the state of the archive is such that we are prepending/
    appending the data to be archived to an existing dataset,
    the combined |output netCDF files| for this |MIP output variable|
    will be published with the new datestamp version. Before the new
    files are archived, the data being appended needs to be moved
    to the new datestamp version, and an info file written
    to the old version datestamp in the superseded directory to
    keep track of files that have been moved.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|.
    simulation: bool
        If true, do not execute MASS commands, but output the command that
        would be run to the log.

    Returns
    -------
    : dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|, updated the archive operations performed.

    """
    logger = logging.getLogger(__name__)
    logger.info('Moving files to new datestamp before appending new files.')
    available_files = var_dict['stored_data']['AVAILABLE']
    try:
        old_datestamp = list(available_files.keys())[0]
        files_to_move = available_files[old_datestamp]
    except IndexError:
        old_datestamp = None
        files_to_move = None

    mass_path = var_dict['mass_path']
    new_datestamp = var_dict['new_datestamp']
    mass_dest = os.path.join(mass_path,
                             DATA_PUBLICATION_STATUS_DICT['EMBARGOED'],
                             new_datestamp)
    mass_move(files_to_move, mass_dest, simulation=simulation,
              )
    mass_dir_to_delete = os.path.join(
        mass_path, DATA_PUBLICATION_STATUS_DICT['AVAILABLE'], old_datestamp)
    logger.info('Deleting old directory {0}'.format(mass_dir_to_delete))
    mass_rmdir(mass_dir_to_delete, simulation=simulation)

    mass_dir_superseded = os.path.join(
        mass_path, DATA_PUBLICATION_STATUS_DICT['SUPERSEDED'], old_datestamp)
    logger.info('Creating superseded directory with info file. \n'
                'Location: {mass_dir_superseded}\n'
                ''.format(mass_dir_superseded=mass_dir_superseded))
    log_temp_dir = tempfile.mkdtemp()
    log_fname = SUPERSEDED_INFO_FILE_STR.format(**var_dict)
    log_path = os.path.join(log_temp_dir, log_fname)
    _write_superseded_info_file(files_to_move, mass_dest, log_path)
    mass_put([log_path], mass_dir_superseded, simulation=simulation,
             check_mass_location=True)
    shutil.rmtree(log_temp_dir)


def x_move_files_for_prepending_and_appending_cmd__mutmut_42(var_dict, simulation=False):
    """
    If the state of the archive is such that we are prepending/
    appending the data to be archived to an existing dataset,
    the combined |output netCDF files| for this |MIP output variable|
    will be published with the new datestamp version. Before the new
    files are archived, the data being appended needs to be moved
    to the new datestamp version, and an info file written
    to the old version datestamp in the superseded directory to
    keep track of files that have been moved.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|.
    simulation: bool
        If true, do not execute MASS commands, but output the command that
        would be run to the log.

    Returns
    -------
    : dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|, updated the archive operations performed.

    """
    logger = logging.getLogger(__name__)
    logger.info('Moving files to new datestamp before appending new files.')
    available_files = var_dict['stored_data']['AVAILABLE']
    try:
        old_datestamp = list(available_files.keys())[0]
        files_to_move = available_files[old_datestamp]
    except IndexError:
        old_datestamp = None
        files_to_move = None

    mass_path = var_dict['mass_path']
    new_datestamp = var_dict['new_datestamp']
    mass_dest = os.path.join(mass_path,
                             DATA_PUBLICATION_STATUS_DICT['EMBARGOED'],
                             new_datestamp)
    mass_move(files_to_move, mass_dest, simulation=simulation,
              check_mass_location=False)
    mass_dir_to_delete = os.path.join(
        mass_path, DATA_PUBLICATION_STATUS_DICT['AVAILABLE'], old_datestamp)
    logger.info('Deleting old directory {0}'.format(mass_dir_to_delete))
    mass_rmdir(mass_dir_to_delete, simulation=simulation)

    mass_dir_superseded = os.path.join(
        mass_path, DATA_PUBLICATION_STATUS_DICT['SUPERSEDED'], old_datestamp)
    logger.info('Creating superseded directory with info file. \n'
                'Location: {mass_dir_superseded}\n'
                ''.format(mass_dir_superseded=mass_dir_superseded))
    log_temp_dir = tempfile.mkdtemp()
    log_fname = SUPERSEDED_INFO_FILE_STR.format(**var_dict)
    log_path = os.path.join(log_temp_dir, log_fname)
    _write_superseded_info_file(files_to_move, mass_dest, log_path)
    mass_put([log_path], mass_dir_superseded, simulation=simulation,
             check_mass_location=True)
    shutil.rmtree(log_temp_dir)


def x_move_files_for_prepending_and_appending_cmd__mutmut_43(var_dict, simulation=False):
    """
    If the state of the archive is such that we are prepending/
    appending the data to be archived to an existing dataset,
    the combined |output netCDF files| for this |MIP output variable|
    will be published with the new datestamp version. Before the new
    files are archived, the data being appended needs to be moved
    to the new datestamp version, and an info file written
    to the old version datestamp in the superseded directory to
    keep track of files that have been moved.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|.
    simulation: bool
        If true, do not execute MASS commands, but output the command that
        would be run to the log.

    Returns
    -------
    : dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|, updated the archive operations performed.

    """
    logger = logging.getLogger(__name__)
    logger.info('Moving files to new datestamp before appending new files.')
    available_files = var_dict['stored_data']['AVAILABLE']
    try:
        old_datestamp = list(available_files.keys())[0]
        files_to_move = available_files[old_datestamp]
    except IndexError:
        old_datestamp = None
        files_to_move = None

    mass_path = var_dict['mass_path']
    new_datestamp = var_dict['new_datestamp']
    mass_dest = os.path.join(mass_path,
                             DATA_PUBLICATION_STATUS_DICT['EMBARGOED'],
                             new_datestamp)
    mass_move(files_to_move, mass_dest, simulation=simulation,
              check_mass_location=True)
    mass_dir_to_delete = None
    logger.info('Deleting old directory {0}'.format(mass_dir_to_delete))
    mass_rmdir(mass_dir_to_delete, simulation=simulation)

    mass_dir_superseded = os.path.join(
        mass_path, DATA_PUBLICATION_STATUS_DICT['SUPERSEDED'], old_datestamp)
    logger.info('Creating superseded directory with info file. \n'
                'Location: {mass_dir_superseded}\n'
                ''.format(mass_dir_superseded=mass_dir_superseded))
    log_temp_dir = tempfile.mkdtemp()
    log_fname = SUPERSEDED_INFO_FILE_STR.format(**var_dict)
    log_path = os.path.join(log_temp_dir, log_fname)
    _write_superseded_info_file(files_to_move, mass_dest, log_path)
    mass_put([log_path], mass_dir_superseded, simulation=simulation,
             check_mass_location=True)
    shutil.rmtree(log_temp_dir)


def x_move_files_for_prepending_and_appending_cmd__mutmut_44(var_dict, simulation=False):
    """
    If the state of the archive is such that we are prepending/
    appending the data to be archived to an existing dataset,
    the combined |output netCDF files| for this |MIP output variable|
    will be published with the new datestamp version. Before the new
    files are archived, the data being appended needs to be moved
    to the new datestamp version, and an info file written
    to the old version datestamp in the superseded directory to
    keep track of files that have been moved.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|.
    simulation: bool
        If true, do not execute MASS commands, but output the command that
        would be run to the log.

    Returns
    -------
    : dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|, updated the archive operations performed.

    """
    logger = logging.getLogger(__name__)
    logger.info('Moving files to new datestamp before appending new files.')
    available_files = var_dict['stored_data']['AVAILABLE']
    try:
        old_datestamp = list(available_files.keys())[0]
        files_to_move = available_files[old_datestamp]
    except IndexError:
        old_datestamp = None
        files_to_move = None

    mass_path = var_dict['mass_path']
    new_datestamp = var_dict['new_datestamp']
    mass_dest = os.path.join(mass_path,
                             DATA_PUBLICATION_STATUS_DICT['EMBARGOED'],
                             new_datestamp)
    mass_move(files_to_move, mass_dest, simulation=simulation,
              check_mass_location=True)
    mass_dir_to_delete = os.path.join(
        None, DATA_PUBLICATION_STATUS_DICT['AVAILABLE'], old_datestamp)
    logger.info('Deleting old directory {0}'.format(mass_dir_to_delete))
    mass_rmdir(mass_dir_to_delete, simulation=simulation)

    mass_dir_superseded = os.path.join(
        mass_path, DATA_PUBLICATION_STATUS_DICT['SUPERSEDED'], old_datestamp)
    logger.info('Creating superseded directory with info file. \n'
                'Location: {mass_dir_superseded}\n'
                ''.format(mass_dir_superseded=mass_dir_superseded))
    log_temp_dir = tempfile.mkdtemp()
    log_fname = SUPERSEDED_INFO_FILE_STR.format(**var_dict)
    log_path = os.path.join(log_temp_dir, log_fname)
    _write_superseded_info_file(files_to_move, mass_dest, log_path)
    mass_put([log_path], mass_dir_superseded, simulation=simulation,
             check_mass_location=True)
    shutil.rmtree(log_temp_dir)


def x_move_files_for_prepending_and_appending_cmd__mutmut_45(var_dict, simulation=False):
    """
    If the state of the archive is such that we are prepending/
    appending the data to be archived to an existing dataset,
    the combined |output netCDF files| for this |MIP output variable|
    will be published with the new datestamp version. Before the new
    files are archived, the data being appended needs to be moved
    to the new datestamp version, and an info file written
    to the old version datestamp in the superseded directory to
    keep track of files that have been moved.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|.
    simulation: bool
        If true, do not execute MASS commands, but output the command that
        would be run to the log.

    Returns
    -------
    : dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|, updated the archive operations performed.

    """
    logger = logging.getLogger(__name__)
    logger.info('Moving files to new datestamp before appending new files.')
    available_files = var_dict['stored_data']['AVAILABLE']
    try:
        old_datestamp = list(available_files.keys())[0]
        files_to_move = available_files[old_datestamp]
    except IndexError:
        old_datestamp = None
        files_to_move = None

    mass_path = var_dict['mass_path']
    new_datestamp = var_dict['new_datestamp']
    mass_dest = os.path.join(mass_path,
                             DATA_PUBLICATION_STATUS_DICT['EMBARGOED'],
                             new_datestamp)
    mass_move(files_to_move, mass_dest, simulation=simulation,
              check_mass_location=True)
    mass_dir_to_delete = os.path.join(
        mass_path, None, old_datestamp)
    logger.info('Deleting old directory {0}'.format(mass_dir_to_delete))
    mass_rmdir(mass_dir_to_delete, simulation=simulation)

    mass_dir_superseded = os.path.join(
        mass_path, DATA_PUBLICATION_STATUS_DICT['SUPERSEDED'], old_datestamp)
    logger.info('Creating superseded directory with info file. \n'
                'Location: {mass_dir_superseded}\n'
                ''.format(mass_dir_superseded=mass_dir_superseded))
    log_temp_dir = tempfile.mkdtemp()
    log_fname = SUPERSEDED_INFO_FILE_STR.format(**var_dict)
    log_path = os.path.join(log_temp_dir, log_fname)
    _write_superseded_info_file(files_to_move, mass_dest, log_path)
    mass_put([log_path], mass_dir_superseded, simulation=simulation,
             check_mass_location=True)
    shutil.rmtree(log_temp_dir)


def x_move_files_for_prepending_and_appending_cmd__mutmut_46(var_dict, simulation=False):
    """
    If the state of the archive is such that we are prepending/
    appending the data to be archived to an existing dataset,
    the combined |output netCDF files| for this |MIP output variable|
    will be published with the new datestamp version. Before the new
    files are archived, the data being appended needs to be moved
    to the new datestamp version, and an info file written
    to the old version datestamp in the superseded directory to
    keep track of files that have been moved.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|.
    simulation: bool
        If true, do not execute MASS commands, but output the command that
        would be run to the log.

    Returns
    -------
    : dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|, updated the archive operations performed.

    """
    logger = logging.getLogger(__name__)
    logger.info('Moving files to new datestamp before appending new files.')
    available_files = var_dict['stored_data']['AVAILABLE']
    try:
        old_datestamp = list(available_files.keys())[0]
        files_to_move = available_files[old_datestamp]
    except IndexError:
        old_datestamp = None
        files_to_move = None

    mass_path = var_dict['mass_path']
    new_datestamp = var_dict['new_datestamp']
    mass_dest = os.path.join(mass_path,
                             DATA_PUBLICATION_STATUS_DICT['EMBARGOED'],
                             new_datestamp)
    mass_move(files_to_move, mass_dest, simulation=simulation,
              check_mass_location=True)
    mass_dir_to_delete = os.path.join(
        mass_path, DATA_PUBLICATION_STATUS_DICT['AVAILABLE'], None)
    logger.info('Deleting old directory {0}'.format(mass_dir_to_delete))
    mass_rmdir(mass_dir_to_delete, simulation=simulation)

    mass_dir_superseded = os.path.join(
        mass_path, DATA_PUBLICATION_STATUS_DICT['SUPERSEDED'], old_datestamp)
    logger.info('Creating superseded directory with info file. \n'
                'Location: {mass_dir_superseded}\n'
                ''.format(mass_dir_superseded=mass_dir_superseded))
    log_temp_dir = tempfile.mkdtemp()
    log_fname = SUPERSEDED_INFO_FILE_STR.format(**var_dict)
    log_path = os.path.join(log_temp_dir, log_fname)
    _write_superseded_info_file(files_to_move, mass_dest, log_path)
    mass_put([log_path], mass_dir_superseded, simulation=simulation,
             check_mass_location=True)
    shutil.rmtree(log_temp_dir)


def x_move_files_for_prepending_and_appending_cmd__mutmut_47(var_dict, simulation=False):
    """
    If the state of the archive is such that we are prepending/
    appending the data to be archived to an existing dataset,
    the combined |output netCDF files| for this |MIP output variable|
    will be published with the new datestamp version. Before the new
    files are archived, the data being appended needs to be moved
    to the new datestamp version, and an info file written
    to the old version datestamp in the superseded directory to
    keep track of files that have been moved.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|.
    simulation: bool
        If true, do not execute MASS commands, but output the command that
        would be run to the log.

    Returns
    -------
    : dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|, updated the archive operations performed.

    """
    logger = logging.getLogger(__name__)
    logger.info('Moving files to new datestamp before appending new files.')
    available_files = var_dict['stored_data']['AVAILABLE']
    try:
        old_datestamp = list(available_files.keys())[0]
        files_to_move = available_files[old_datestamp]
    except IndexError:
        old_datestamp = None
        files_to_move = None

    mass_path = var_dict['mass_path']
    new_datestamp = var_dict['new_datestamp']
    mass_dest = os.path.join(mass_path,
                             DATA_PUBLICATION_STATUS_DICT['EMBARGOED'],
                             new_datestamp)
    mass_move(files_to_move, mass_dest, simulation=simulation,
              check_mass_location=True)
    mass_dir_to_delete = os.path.join(
        DATA_PUBLICATION_STATUS_DICT['AVAILABLE'], old_datestamp)
    logger.info('Deleting old directory {0}'.format(mass_dir_to_delete))
    mass_rmdir(mass_dir_to_delete, simulation=simulation)

    mass_dir_superseded = os.path.join(
        mass_path, DATA_PUBLICATION_STATUS_DICT['SUPERSEDED'], old_datestamp)
    logger.info('Creating superseded directory with info file. \n'
                'Location: {mass_dir_superseded}\n'
                ''.format(mass_dir_superseded=mass_dir_superseded))
    log_temp_dir = tempfile.mkdtemp()
    log_fname = SUPERSEDED_INFO_FILE_STR.format(**var_dict)
    log_path = os.path.join(log_temp_dir, log_fname)
    _write_superseded_info_file(files_to_move, mass_dest, log_path)
    mass_put([log_path], mass_dir_superseded, simulation=simulation,
             check_mass_location=True)
    shutil.rmtree(log_temp_dir)


def x_move_files_for_prepending_and_appending_cmd__mutmut_48(var_dict, simulation=False):
    """
    If the state of the archive is such that we are prepending/
    appending the data to be archived to an existing dataset,
    the combined |output netCDF files| for this |MIP output variable|
    will be published with the new datestamp version. Before the new
    files are archived, the data being appended needs to be moved
    to the new datestamp version, and an info file written
    to the old version datestamp in the superseded directory to
    keep track of files that have been moved.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|.
    simulation: bool
        If true, do not execute MASS commands, but output the command that
        would be run to the log.

    Returns
    -------
    : dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|, updated the archive operations performed.

    """
    logger = logging.getLogger(__name__)
    logger.info('Moving files to new datestamp before appending new files.')
    available_files = var_dict['stored_data']['AVAILABLE']
    try:
        old_datestamp = list(available_files.keys())[0]
        files_to_move = available_files[old_datestamp]
    except IndexError:
        old_datestamp = None
        files_to_move = None

    mass_path = var_dict['mass_path']
    new_datestamp = var_dict['new_datestamp']
    mass_dest = os.path.join(mass_path,
                             DATA_PUBLICATION_STATUS_DICT['EMBARGOED'],
                             new_datestamp)
    mass_move(files_to_move, mass_dest, simulation=simulation,
              check_mass_location=True)
    mass_dir_to_delete = os.path.join(
        mass_path, old_datestamp)
    logger.info('Deleting old directory {0}'.format(mass_dir_to_delete))
    mass_rmdir(mass_dir_to_delete, simulation=simulation)

    mass_dir_superseded = os.path.join(
        mass_path, DATA_PUBLICATION_STATUS_DICT['SUPERSEDED'], old_datestamp)
    logger.info('Creating superseded directory with info file. \n'
                'Location: {mass_dir_superseded}\n'
                ''.format(mass_dir_superseded=mass_dir_superseded))
    log_temp_dir = tempfile.mkdtemp()
    log_fname = SUPERSEDED_INFO_FILE_STR.format(**var_dict)
    log_path = os.path.join(log_temp_dir, log_fname)
    _write_superseded_info_file(files_to_move, mass_dest, log_path)
    mass_put([log_path], mass_dir_superseded, simulation=simulation,
             check_mass_location=True)
    shutil.rmtree(log_temp_dir)


def x_move_files_for_prepending_and_appending_cmd__mutmut_49(var_dict, simulation=False):
    """
    If the state of the archive is such that we are prepending/
    appending the data to be archived to an existing dataset,
    the combined |output netCDF files| for this |MIP output variable|
    will be published with the new datestamp version. Before the new
    files are archived, the data being appended needs to be moved
    to the new datestamp version, and an info file written
    to the old version datestamp in the superseded directory to
    keep track of files that have been moved.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|.
    simulation: bool
        If true, do not execute MASS commands, but output the command that
        would be run to the log.

    Returns
    -------
    : dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|, updated the archive operations performed.

    """
    logger = logging.getLogger(__name__)
    logger.info('Moving files to new datestamp before appending new files.')
    available_files = var_dict['stored_data']['AVAILABLE']
    try:
        old_datestamp = list(available_files.keys())[0]
        files_to_move = available_files[old_datestamp]
    except IndexError:
        old_datestamp = None
        files_to_move = None

    mass_path = var_dict['mass_path']
    new_datestamp = var_dict['new_datestamp']
    mass_dest = os.path.join(mass_path,
                             DATA_PUBLICATION_STATUS_DICT['EMBARGOED'],
                             new_datestamp)
    mass_move(files_to_move, mass_dest, simulation=simulation,
              check_mass_location=True)
    mass_dir_to_delete = os.path.join(
        mass_path, DATA_PUBLICATION_STATUS_DICT['AVAILABLE'], )
    logger.info('Deleting old directory {0}'.format(mass_dir_to_delete))
    mass_rmdir(mass_dir_to_delete, simulation=simulation)

    mass_dir_superseded = os.path.join(
        mass_path, DATA_PUBLICATION_STATUS_DICT['SUPERSEDED'], old_datestamp)
    logger.info('Creating superseded directory with info file. \n'
                'Location: {mass_dir_superseded}\n'
                ''.format(mass_dir_superseded=mass_dir_superseded))
    log_temp_dir = tempfile.mkdtemp()
    log_fname = SUPERSEDED_INFO_FILE_STR.format(**var_dict)
    log_path = os.path.join(log_temp_dir, log_fname)
    _write_superseded_info_file(files_to_move, mass_dest, log_path)
    mass_put([log_path], mass_dir_superseded, simulation=simulation,
             check_mass_location=True)
    shutil.rmtree(log_temp_dir)


def x_move_files_for_prepending_and_appending_cmd__mutmut_50(var_dict, simulation=False):
    """
    If the state of the archive is such that we are prepending/
    appending the data to be archived to an existing dataset,
    the combined |output netCDF files| for this |MIP output variable|
    will be published with the new datestamp version. Before the new
    files are archived, the data being appended needs to be moved
    to the new datestamp version, and an info file written
    to the old version datestamp in the superseded directory to
    keep track of files that have been moved.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|.
    simulation: bool
        If true, do not execute MASS commands, but output the command that
        would be run to the log.

    Returns
    -------
    : dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|, updated the archive operations performed.

    """
    logger = logging.getLogger(__name__)
    logger.info('Moving files to new datestamp before appending new files.')
    available_files = var_dict['stored_data']['AVAILABLE']
    try:
        old_datestamp = list(available_files.keys())[0]
        files_to_move = available_files[old_datestamp]
    except IndexError:
        old_datestamp = None
        files_to_move = None

    mass_path = var_dict['mass_path']
    new_datestamp = var_dict['new_datestamp']
    mass_dest = os.path.join(mass_path,
                             DATA_PUBLICATION_STATUS_DICT['EMBARGOED'],
                             new_datestamp)
    mass_move(files_to_move, mass_dest, simulation=simulation,
              check_mass_location=True)
    mass_dir_to_delete = os.path.join(
        mass_path, DATA_PUBLICATION_STATUS_DICT['XXAVAILABLEXX'], old_datestamp)
    logger.info('Deleting old directory {0}'.format(mass_dir_to_delete))
    mass_rmdir(mass_dir_to_delete, simulation=simulation)

    mass_dir_superseded = os.path.join(
        mass_path, DATA_PUBLICATION_STATUS_DICT['SUPERSEDED'], old_datestamp)
    logger.info('Creating superseded directory with info file. \n'
                'Location: {mass_dir_superseded}\n'
                ''.format(mass_dir_superseded=mass_dir_superseded))
    log_temp_dir = tempfile.mkdtemp()
    log_fname = SUPERSEDED_INFO_FILE_STR.format(**var_dict)
    log_path = os.path.join(log_temp_dir, log_fname)
    _write_superseded_info_file(files_to_move, mass_dest, log_path)
    mass_put([log_path], mass_dir_superseded, simulation=simulation,
             check_mass_location=True)
    shutil.rmtree(log_temp_dir)


def x_move_files_for_prepending_and_appending_cmd__mutmut_51(var_dict, simulation=False):
    """
    If the state of the archive is such that we are prepending/
    appending the data to be archived to an existing dataset,
    the combined |output netCDF files| for this |MIP output variable|
    will be published with the new datestamp version. Before the new
    files are archived, the data being appended needs to be moved
    to the new datestamp version, and an info file written
    to the old version datestamp in the superseded directory to
    keep track of files that have been moved.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|.
    simulation: bool
        If true, do not execute MASS commands, but output the command that
        would be run to the log.

    Returns
    -------
    : dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|, updated the archive operations performed.

    """
    logger = logging.getLogger(__name__)
    logger.info('Moving files to new datestamp before appending new files.')
    available_files = var_dict['stored_data']['AVAILABLE']
    try:
        old_datestamp = list(available_files.keys())[0]
        files_to_move = available_files[old_datestamp]
    except IndexError:
        old_datestamp = None
        files_to_move = None

    mass_path = var_dict['mass_path']
    new_datestamp = var_dict['new_datestamp']
    mass_dest = os.path.join(mass_path,
                             DATA_PUBLICATION_STATUS_DICT['EMBARGOED'],
                             new_datestamp)
    mass_move(files_to_move, mass_dest, simulation=simulation,
              check_mass_location=True)
    mass_dir_to_delete = os.path.join(
        mass_path, DATA_PUBLICATION_STATUS_DICT['available'], old_datestamp)
    logger.info('Deleting old directory {0}'.format(mass_dir_to_delete))
    mass_rmdir(mass_dir_to_delete, simulation=simulation)

    mass_dir_superseded = os.path.join(
        mass_path, DATA_PUBLICATION_STATUS_DICT['SUPERSEDED'], old_datestamp)
    logger.info('Creating superseded directory with info file. \n'
                'Location: {mass_dir_superseded}\n'
                ''.format(mass_dir_superseded=mass_dir_superseded))
    log_temp_dir = tempfile.mkdtemp()
    log_fname = SUPERSEDED_INFO_FILE_STR.format(**var_dict)
    log_path = os.path.join(log_temp_dir, log_fname)
    _write_superseded_info_file(files_to_move, mass_dest, log_path)
    mass_put([log_path], mass_dir_superseded, simulation=simulation,
             check_mass_location=True)
    shutil.rmtree(log_temp_dir)


def x_move_files_for_prepending_and_appending_cmd__mutmut_52(var_dict, simulation=False):
    """
    If the state of the archive is such that we are prepending/
    appending the data to be archived to an existing dataset,
    the combined |output netCDF files| for this |MIP output variable|
    will be published with the new datestamp version. Before the new
    files are archived, the data being appended needs to be moved
    to the new datestamp version, and an info file written
    to the old version datestamp in the superseded directory to
    keep track of files that have been moved.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|.
    simulation: bool
        If true, do not execute MASS commands, but output the command that
        would be run to the log.

    Returns
    -------
    : dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|, updated the archive operations performed.

    """
    logger = logging.getLogger(__name__)
    logger.info('Moving files to new datestamp before appending new files.')
    available_files = var_dict['stored_data']['AVAILABLE']
    try:
        old_datestamp = list(available_files.keys())[0]
        files_to_move = available_files[old_datestamp]
    except IndexError:
        old_datestamp = None
        files_to_move = None

    mass_path = var_dict['mass_path']
    new_datestamp = var_dict['new_datestamp']
    mass_dest = os.path.join(mass_path,
                             DATA_PUBLICATION_STATUS_DICT['EMBARGOED'],
                             new_datestamp)
    mass_move(files_to_move, mass_dest, simulation=simulation,
              check_mass_location=True)
    mass_dir_to_delete = os.path.join(
        mass_path, DATA_PUBLICATION_STATUS_DICT['AVAILABLE'], old_datestamp)
    logger.info(None)
    mass_rmdir(mass_dir_to_delete, simulation=simulation)

    mass_dir_superseded = os.path.join(
        mass_path, DATA_PUBLICATION_STATUS_DICT['SUPERSEDED'], old_datestamp)
    logger.info('Creating superseded directory with info file. \n'
                'Location: {mass_dir_superseded}\n'
                ''.format(mass_dir_superseded=mass_dir_superseded))
    log_temp_dir = tempfile.mkdtemp()
    log_fname = SUPERSEDED_INFO_FILE_STR.format(**var_dict)
    log_path = os.path.join(log_temp_dir, log_fname)
    _write_superseded_info_file(files_to_move, mass_dest, log_path)
    mass_put([log_path], mass_dir_superseded, simulation=simulation,
             check_mass_location=True)
    shutil.rmtree(log_temp_dir)


def x_move_files_for_prepending_and_appending_cmd__mutmut_53(var_dict, simulation=False):
    """
    If the state of the archive is such that we are prepending/
    appending the data to be archived to an existing dataset,
    the combined |output netCDF files| for this |MIP output variable|
    will be published with the new datestamp version. Before the new
    files are archived, the data being appended needs to be moved
    to the new datestamp version, and an info file written
    to the old version datestamp in the superseded directory to
    keep track of files that have been moved.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|.
    simulation: bool
        If true, do not execute MASS commands, but output the command that
        would be run to the log.

    Returns
    -------
    : dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|, updated the archive operations performed.

    """
    logger = logging.getLogger(__name__)
    logger.info('Moving files to new datestamp before appending new files.')
    available_files = var_dict['stored_data']['AVAILABLE']
    try:
        old_datestamp = list(available_files.keys())[0]
        files_to_move = available_files[old_datestamp]
    except IndexError:
        old_datestamp = None
        files_to_move = None

    mass_path = var_dict['mass_path']
    new_datestamp = var_dict['new_datestamp']
    mass_dest = os.path.join(mass_path,
                             DATA_PUBLICATION_STATUS_DICT['EMBARGOED'],
                             new_datestamp)
    mass_move(files_to_move, mass_dest, simulation=simulation,
              check_mass_location=True)
    mass_dir_to_delete = os.path.join(
        mass_path, DATA_PUBLICATION_STATUS_DICT['AVAILABLE'], old_datestamp)
    logger.info('Deleting old directory {0}'.format(None))
    mass_rmdir(mass_dir_to_delete, simulation=simulation)

    mass_dir_superseded = os.path.join(
        mass_path, DATA_PUBLICATION_STATUS_DICT['SUPERSEDED'], old_datestamp)
    logger.info('Creating superseded directory with info file. \n'
                'Location: {mass_dir_superseded}\n'
                ''.format(mass_dir_superseded=mass_dir_superseded))
    log_temp_dir = tempfile.mkdtemp()
    log_fname = SUPERSEDED_INFO_FILE_STR.format(**var_dict)
    log_path = os.path.join(log_temp_dir, log_fname)
    _write_superseded_info_file(files_to_move, mass_dest, log_path)
    mass_put([log_path], mass_dir_superseded, simulation=simulation,
             check_mass_location=True)
    shutil.rmtree(log_temp_dir)


def x_move_files_for_prepending_and_appending_cmd__mutmut_54(var_dict, simulation=False):
    """
    If the state of the archive is such that we are prepending/
    appending the data to be archived to an existing dataset,
    the combined |output netCDF files| for this |MIP output variable|
    will be published with the new datestamp version. Before the new
    files are archived, the data being appended needs to be moved
    to the new datestamp version, and an info file written
    to the old version datestamp in the superseded directory to
    keep track of files that have been moved.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|.
    simulation: bool
        If true, do not execute MASS commands, but output the command that
        would be run to the log.

    Returns
    -------
    : dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|, updated the archive operations performed.

    """
    logger = logging.getLogger(__name__)
    logger.info('Moving files to new datestamp before appending new files.')
    available_files = var_dict['stored_data']['AVAILABLE']
    try:
        old_datestamp = list(available_files.keys())[0]
        files_to_move = available_files[old_datestamp]
    except IndexError:
        old_datestamp = None
        files_to_move = None

    mass_path = var_dict['mass_path']
    new_datestamp = var_dict['new_datestamp']
    mass_dest = os.path.join(mass_path,
                             DATA_PUBLICATION_STATUS_DICT['EMBARGOED'],
                             new_datestamp)
    mass_move(files_to_move, mass_dest, simulation=simulation,
              check_mass_location=True)
    mass_dir_to_delete = os.path.join(
        mass_path, DATA_PUBLICATION_STATUS_DICT['AVAILABLE'], old_datestamp)
    logger.info('XXDeleting old directory {0}XX'.format(mass_dir_to_delete))
    mass_rmdir(mass_dir_to_delete, simulation=simulation)

    mass_dir_superseded = os.path.join(
        mass_path, DATA_PUBLICATION_STATUS_DICT['SUPERSEDED'], old_datestamp)
    logger.info('Creating superseded directory with info file. \n'
                'Location: {mass_dir_superseded}\n'
                ''.format(mass_dir_superseded=mass_dir_superseded))
    log_temp_dir = tempfile.mkdtemp()
    log_fname = SUPERSEDED_INFO_FILE_STR.format(**var_dict)
    log_path = os.path.join(log_temp_dir, log_fname)
    _write_superseded_info_file(files_to_move, mass_dest, log_path)
    mass_put([log_path], mass_dir_superseded, simulation=simulation,
             check_mass_location=True)
    shutil.rmtree(log_temp_dir)


def x_move_files_for_prepending_and_appending_cmd__mutmut_55(var_dict, simulation=False):
    """
    If the state of the archive is such that we are prepending/
    appending the data to be archived to an existing dataset,
    the combined |output netCDF files| for this |MIP output variable|
    will be published with the new datestamp version. Before the new
    files are archived, the data being appended needs to be moved
    to the new datestamp version, and an info file written
    to the old version datestamp in the superseded directory to
    keep track of files that have been moved.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|.
    simulation: bool
        If true, do not execute MASS commands, but output the command that
        would be run to the log.

    Returns
    -------
    : dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|, updated the archive operations performed.

    """
    logger = logging.getLogger(__name__)
    logger.info('Moving files to new datestamp before appending new files.')
    available_files = var_dict['stored_data']['AVAILABLE']
    try:
        old_datestamp = list(available_files.keys())[0]
        files_to_move = available_files[old_datestamp]
    except IndexError:
        old_datestamp = None
        files_to_move = None

    mass_path = var_dict['mass_path']
    new_datestamp = var_dict['new_datestamp']
    mass_dest = os.path.join(mass_path,
                             DATA_PUBLICATION_STATUS_DICT['EMBARGOED'],
                             new_datestamp)
    mass_move(files_to_move, mass_dest, simulation=simulation,
              check_mass_location=True)
    mass_dir_to_delete = os.path.join(
        mass_path, DATA_PUBLICATION_STATUS_DICT['AVAILABLE'], old_datestamp)
    logger.info('deleting old directory {0}'.format(mass_dir_to_delete))
    mass_rmdir(mass_dir_to_delete, simulation=simulation)

    mass_dir_superseded = os.path.join(
        mass_path, DATA_PUBLICATION_STATUS_DICT['SUPERSEDED'], old_datestamp)
    logger.info('Creating superseded directory with info file. \n'
                'Location: {mass_dir_superseded}\n'
                ''.format(mass_dir_superseded=mass_dir_superseded))
    log_temp_dir = tempfile.mkdtemp()
    log_fname = SUPERSEDED_INFO_FILE_STR.format(**var_dict)
    log_path = os.path.join(log_temp_dir, log_fname)
    _write_superseded_info_file(files_to_move, mass_dest, log_path)
    mass_put([log_path], mass_dir_superseded, simulation=simulation,
             check_mass_location=True)
    shutil.rmtree(log_temp_dir)


def x_move_files_for_prepending_and_appending_cmd__mutmut_56(var_dict, simulation=False):
    """
    If the state of the archive is such that we are prepending/
    appending the data to be archived to an existing dataset,
    the combined |output netCDF files| for this |MIP output variable|
    will be published with the new datestamp version. Before the new
    files are archived, the data being appended needs to be moved
    to the new datestamp version, and an info file written
    to the old version datestamp in the superseded directory to
    keep track of files that have been moved.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|.
    simulation: bool
        If true, do not execute MASS commands, but output the command that
        would be run to the log.

    Returns
    -------
    : dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|, updated the archive operations performed.

    """
    logger = logging.getLogger(__name__)
    logger.info('Moving files to new datestamp before appending new files.')
    available_files = var_dict['stored_data']['AVAILABLE']
    try:
        old_datestamp = list(available_files.keys())[0]
        files_to_move = available_files[old_datestamp]
    except IndexError:
        old_datestamp = None
        files_to_move = None

    mass_path = var_dict['mass_path']
    new_datestamp = var_dict['new_datestamp']
    mass_dest = os.path.join(mass_path,
                             DATA_PUBLICATION_STATUS_DICT['EMBARGOED'],
                             new_datestamp)
    mass_move(files_to_move, mass_dest, simulation=simulation,
              check_mass_location=True)
    mass_dir_to_delete = os.path.join(
        mass_path, DATA_PUBLICATION_STATUS_DICT['AVAILABLE'], old_datestamp)
    logger.info('DELETING OLD DIRECTORY {0}'.format(mass_dir_to_delete))
    mass_rmdir(mass_dir_to_delete, simulation=simulation)

    mass_dir_superseded = os.path.join(
        mass_path, DATA_PUBLICATION_STATUS_DICT['SUPERSEDED'], old_datestamp)
    logger.info('Creating superseded directory with info file. \n'
                'Location: {mass_dir_superseded}\n'
                ''.format(mass_dir_superseded=mass_dir_superseded))
    log_temp_dir = tempfile.mkdtemp()
    log_fname = SUPERSEDED_INFO_FILE_STR.format(**var_dict)
    log_path = os.path.join(log_temp_dir, log_fname)
    _write_superseded_info_file(files_to_move, mass_dest, log_path)
    mass_put([log_path], mass_dir_superseded, simulation=simulation,
             check_mass_location=True)
    shutil.rmtree(log_temp_dir)


def x_move_files_for_prepending_and_appending_cmd__mutmut_57(var_dict, simulation=False):
    """
    If the state of the archive is such that we are prepending/
    appending the data to be archived to an existing dataset,
    the combined |output netCDF files| for this |MIP output variable|
    will be published with the new datestamp version. Before the new
    files are archived, the data being appended needs to be moved
    to the new datestamp version, and an info file written
    to the old version datestamp in the superseded directory to
    keep track of files that have been moved.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|.
    simulation: bool
        If true, do not execute MASS commands, but output the command that
        would be run to the log.

    Returns
    -------
    : dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|, updated the archive operations performed.

    """
    logger = logging.getLogger(__name__)
    logger.info('Moving files to new datestamp before appending new files.')
    available_files = var_dict['stored_data']['AVAILABLE']
    try:
        old_datestamp = list(available_files.keys())[0]
        files_to_move = available_files[old_datestamp]
    except IndexError:
        old_datestamp = None
        files_to_move = None

    mass_path = var_dict['mass_path']
    new_datestamp = var_dict['new_datestamp']
    mass_dest = os.path.join(mass_path,
                             DATA_PUBLICATION_STATUS_DICT['EMBARGOED'],
                             new_datestamp)
    mass_move(files_to_move, mass_dest, simulation=simulation,
              check_mass_location=True)
    mass_dir_to_delete = os.path.join(
        mass_path, DATA_PUBLICATION_STATUS_DICT['AVAILABLE'], old_datestamp)
    logger.info('Deleting old directory {0}'.format(mass_dir_to_delete))
    mass_rmdir(None, simulation=simulation)

    mass_dir_superseded = os.path.join(
        mass_path, DATA_PUBLICATION_STATUS_DICT['SUPERSEDED'], old_datestamp)
    logger.info('Creating superseded directory with info file. \n'
                'Location: {mass_dir_superseded}\n'
                ''.format(mass_dir_superseded=mass_dir_superseded))
    log_temp_dir = tempfile.mkdtemp()
    log_fname = SUPERSEDED_INFO_FILE_STR.format(**var_dict)
    log_path = os.path.join(log_temp_dir, log_fname)
    _write_superseded_info_file(files_to_move, mass_dest, log_path)
    mass_put([log_path], mass_dir_superseded, simulation=simulation,
             check_mass_location=True)
    shutil.rmtree(log_temp_dir)


def x_move_files_for_prepending_and_appending_cmd__mutmut_58(var_dict, simulation=False):
    """
    If the state of the archive is such that we are prepending/
    appending the data to be archived to an existing dataset,
    the combined |output netCDF files| for this |MIP output variable|
    will be published with the new datestamp version. Before the new
    files are archived, the data being appended needs to be moved
    to the new datestamp version, and an info file written
    to the old version datestamp in the superseded directory to
    keep track of files that have been moved.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|.
    simulation: bool
        If true, do not execute MASS commands, but output the command that
        would be run to the log.

    Returns
    -------
    : dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|, updated the archive operations performed.

    """
    logger = logging.getLogger(__name__)
    logger.info('Moving files to new datestamp before appending new files.')
    available_files = var_dict['stored_data']['AVAILABLE']
    try:
        old_datestamp = list(available_files.keys())[0]
        files_to_move = available_files[old_datestamp]
    except IndexError:
        old_datestamp = None
        files_to_move = None

    mass_path = var_dict['mass_path']
    new_datestamp = var_dict['new_datestamp']
    mass_dest = os.path.join(mass_path,
                             DATA_PUBLICATION_STATUS_DICT['EMBARGOED'],
                             new_datestamp)
    mass_move(files_to_move, mass_dest, simulation=simulation,
              check_mass_location=True)
    mass_dir_to_delete = os.path.join(
        mass_path, DATA_PUBLICATION_STATUS_DICT['AVAILABLE'], old_datestamp)
    logger.info('Deleting old directory {0}'.format(mass_dir_to_delete))
    mass_rmdir(mass_dir_to_delete, simulation=None)

    mass_dir_superseded = os.path.join(
        mass_path, DATA_PUBLICATION_STATUS_DICT['SUPERSEDED'], old_datestamp)
    logger.info('Creating superseded directory with info file. \n'
                'Location: {mass_dir_superseded}\n'
                ''.format(mass_dir_superseded=mass_dir_superseded))
    log_temp_dir = tempfile.mkdtemp()
    log_fname = SUPERSEDED_INFO_FILE_STR.format(**var_dict)
    log_path = os.path.join(log_temp_dir, log_fname)
    _write_superseded_info_file(files_to_move, mass_dest, log_path)
    mass_put([log_path], mass_dir_superseded, simulation=simulation,
             check_mass_location=True)
    shutil.rmtree(log_temp_dir)


def x_move_files_for_prepending_and_appending_cmd__mutmut_59(var_dict, simulation=False):
    """
    If the state of the archive is such that we are prepending/
    appending the data to be archived to an existing dataset,
    the combined |output netCDF files| for this |MIP output variable|
    will be published with the new datestamp version. Before the new
    files are archived, the data being appended needs to be moved
    to the new datestamp version, and an info file written
    to the old version datestamp in the superseded directory to
    keep track of files that have been moved.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|.
    simulation: bool
        If true, do not execute MASS commands, but output the command that
        would be run to the log.

    Returns
    -------
    : dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|, updated the archive operations performed.

    """
    logger = logging.getLogger(__name__)
    logger.info('Moving files to new datestamp before appending new files.')
    available_files = var_dict['stored_data']['AVAILABLE']
    try:
        old_datestamp = list(available_files.keys())[0]
        files_to_move = available_files[old_datestamp]
    except IndexError:
        old_datestamp = None
        files_to_move = None

    mass_path = var_dict['mass_path']
    new_datestamp = var_dict['new_datestamp']
    mass_dest = os.path.join(mass_path,
                             DATA_PUBLICATION_STATUS_DICT['EMBARGOED'],
                             new_datestamp)
    mass_move(files_to_move, mass_dest, simulation=simulation,
              check_mass_location=True)
    mass_dir_to_delete = os.path.join(
        mass_path, DATA_PUBLICATION_STATUS_DICT['AVAILABLE'], old_datestamp)
    logger.info('Deleting old directory {0}'.format(mass_dir_to_delete))
    mass_rmdir(simulation=simulation)

    mass_dir_superseded = os.path.join(
        mass_path, DATA_PUBLICATION_STATUS_DICT['SUPERSEDED'], old_datestamp)
    logger.info('Creating superseded directory with info file. \n'
                'Location: {mass_dir_superseded}\n'
                ''.format(mass_dir_superseded=mass_dir_superseded))
    log_temp_dir = tempfile.mkdtemp()
    log_fname = SUPERSEDED_INFO_FILE_STR.format(**var_dict)
    log_path = os.path.join(log_temp_dir, log_fname)
    _write_superseded_info_file(files_to_move, mass_dest, log_path)
    mass_put([log_path], mass_dir_superseded, simulation=simulation,
             check_mass_location=True)
    shutil.rmtree(log_temp_dir)


def x_move_files_for_prepending_and_appending_cmd__mutmut_60(var_dict, simulation=False):
    """
    If the state of the archive is such that we are prepending/
    appending the data to be archived to an existing dataset,
    the combined |output netCDF files| for this |MIP output variable|
    will be published with the new datestamp version. Before the new
    files are archived, the data being appended needs to be moved
    to the new datestamp version, and an info file written
    to the old version datestamp in the superseded directory to
    keep track of files that have been moved.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|.
    simulation: bool
        If true, do not execute MASS commands, but output the command that
        would be run to the log.

    Returns
    -------
    : dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|, updated the archive operations performed.

    """
    logger = logging.getLogger(__name__)
    logger.info('Moving files to new datestamp before appending new files.')
    available_files = var_dict['stored_data']['AVAILABLE']
    try:
        old_datestamp = list(available_files.keys())[0]
        files_to_move = available_files[old_datestamp]
    except IndexError:
        old_datestamp = None
        files_to_move = None

    mass_path = var_dict['mass_path']
    new_datestamp = var_dict['new_datestamp']
    mass_dest = os.path.join(mass_path,
                             DATA_PUBLICATION_STATUS_DICT['EMBARGOED'],
                             new_datestamp)
    mass_move(files_to_move, mass_dest, simulation=simulation,
              check_mass_location=True)
    mass_dir_to_delete = os.path.join(
        mass_path, DATA_PUBLICATION_STATUS_DICT['AVAILABLE'], old_datestamp)
    logger.info('Deleting old directory {0}'.format(mass_dir_to_delete))
    mass_rmdir(mass_dir_to_delete, )

    mass_dir_superseded = os.path.join(
        mass_path, DATA_PUBLICATION_STATUS_DICT['SUPERSEDED'], old_datestamp)
    logger.info('Creating superseded directory with info file. \n'
                'Location: {mass_dir_superseded}\n'
                ''.format(mass_dir_superseded=mass_dir_superseded))
    log_temp_dir = tempfile.mkdtemp()
    log_fname = SUPERSEDED_INFO_FILE_STR.format(**var_dict)
    log_path = os.path.join(log_temp_dir, log_fname)
    _write_superseded_info_file(files_to_move, mass_dest, log_path)
    mass_put([log_path], mass_dir_superseded, simulation=simulation,
             check_mass_location=True)
    shutil.rmtree(log_temp_dir)


def x_move_files_for_prepending_and_appending_cmd__mutmut_61(var_dict, simulation=False):
    """
    If the state of the archive is such that we are prepending/
    appending the data to be archived to an existing dataset,
    the combined |output netCDF files| for this |MIP output variable|
    will be published with the new datestamp version. Before the new
    files are archived, the data being appended needs to be moved
    to the new datestamp version, and an info file written
    to the old version datestamp in the superseded directory to
    keep track of files that have been moved.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|.
    simulation: bool
        If true, do not execute MASS commands, but output the command that
        would be run to the log.

    Returns
    -------
    : dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|, updated the archive operations performed.

    """
    logger = logging.getLogger(__name__)
    logger.info('Moving files to new datestamp before appending new files.')
    available_files = var_dict['stored_data']['AVAILABLE']
    try:
        old_datestamp = list(available_files.keys())[0]
        files_to_move = available_files[old_datestamp]
    except IndexError:
        old_datestamp = None
        files_to_move = None

    mass_path = var_dict['mass_path']
    new_datestamp = var_dict['new_datestamp']
    mass_dest = os.path.join(mass_path,
                             DATA_PUBLICATION_STATUS_DICT['EMBARGOED'],
                             new_datestamp)
    mass_move(files_to_move, mass_dest, simulation=simulation,
              check_mass_location=True)
    mass_dir_to_delete = os.path.join(
        mass_path, DATA_PUBLICATION_STATUS_DICT['AVAILABLE'], old_datestamp)
    logger.info('Deleting old directory {0}'.format(mass_dir_to_delete))
    mass_rmdir(mass_dir_to_delete, simulation=simulation)

    mass_dir_superseded = None
    logger.info('Creating superseded directory with info file. \n'
                'Location: {mass_dir_superseded}\n'
                ''.format(mass_dir_superseded=mass_dir_superseded))
    log_temp_dir = tempfile.mkdtemp()
    log_fname = SUPERSEDED_INFO_FILE_STR.format(**var_dict)
    log_path = os.path.join(log_temp_dir, log_fname)
    _write_superseded_info_file(files_to_move, mass_dest, log_path)
    mass_put([log_path], mass_dir_superseded, simulation=simulation,
             check_mass_location=True)
    shutil.rmtree(log_temp_dir)


def x_move_files_for_prepending_and_appending_cmd__mutmut_62(var_dict, simulation=False):
    """
    If the state of the archive is such that we are prepending/
    appending the data to be archived to an existing dataset,
    the combined |output netCDF files| for this |MIP output variable|
    will be published with the new datestamp version. Before the new
    files are archived, the data being appended needs to be moved
    to the new datestamp version, and an info file written
    to the old version datestamp in the superseded directory to
    keep track of files that have been moved.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|.
    simulation: bool
        If true, do not execute MASS commands, but output the command that
        would be run to the log.

    Returns
    -------
    : dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|, updated the archive operations performed.

    """
    logger = logging.getLogger(__name__)
    logger.info('Moving files to new datestamp before appending new files.')
    available_files = var_dict['stored_data']['AVAILABLE']
    try:
        old_datestamp = list(available_files.keys())[0]
        files_to_move = available_files[old_datestamp]
    except IndexError:
        old_datestamp = None
        files_to_move = None

    mass_path = var_dict['mass_path']
    new_datestamp = var_dict['new_datestamp']
    mass_dest = os.path.join(mass_path,
                             DATA_PUBLICATION_STATUS_DICT['EMBARGOED'],
                             new_datestamp)
    mass_move(files_to_move, mass_dest, simulation=simulation,
              check_mass_location=True)
    mass_dir_to_delete = os.path.join(
        mass_path, DATA_PUBLICATION_STATUS_DICT['AVAILABLE'], old_datestamp)
    logger.info('Deleting old directory {0}'.format(mass_dir_to_delete))
    mass_rmdir(mass_dir_to_delete, simulation=simulation)

    mass_dir_superseded = os.path.join(
        None, DATA_PUBLICATION_STATUS_DICT['SUPERSEDED'], old_datestamp)
    logger.info('Creating superseded directory with info file. \n'
                'Location: {mass_dir_superseded}\n'
                ''.format(mass_dir_superseded=mass_dir_superseded))
    log_temp_dir = tempfile.mkdtemp()
    log_fname = SUPERSEDED_INFO_FILE_STR.format(**var_dict)
    log_path = os.path.join(log_temp_dir, log_fname)
    _write_superseded_info_file(files_to_move, mass_dest, log_path)
    mass_put([log_path], mass_dir_superseded, simulation=simulation,
             check_mass_location=True)
    shutil.rmtree(log_temp_dir)


def x_move_files_for_prepending_and_appending_cmd__mutmut_63(var_dict, simulation=False):
    """
    If the state of the archive is such that we are prepending/
    appending the data to be archived to an existing dataset,
    the combined |output netCDF files| for this |MIP output variable|
    will be published with the new datestamp version. Before the new
    files are archived, the data being appended needs to be moved
    to the new datestamp version, and an info file written
    to the old version datestamp in the superseded directory to
    keep track of files that have been moved.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|.
    simulation: bool
        If true, do not execute MASS commands, but output the command that
        would be run to the log.

    Returns
    -------
    : dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|, updated the archive operations performed.

    """
    logger = logging.getLogger(__name__)
    logger.info('Moving files to new datestamp before appending new files.')
    available_files = var_dict['stored_data']['AVAILABLE']
    try:
        old_datestamp = list(available_files.keys())[0]
        files_to_move = available_files[old_datestamp]
    except IndexError:
        old_datestamp = None
        files_to_move = None

    mass_path = var_dict['mass_path']
    new_datestamp = var_dict['new_datestamp']
    mass_dest = os.path.join(mass_path,
                             DATA_PUBLICATION_STATUS_DICT['EMBARGOED'],
                             new_datestamp)
    mass_move(files_to_move, mass_dest, simulation=simulation,
              check_mass_location=True)
    mass_dir_to_delete = os.path.join(
        mass_path, DATA_PUBLICATION_STATUS_DICT['AVAILABLE'], old_datestamp)
    logger.info('Deleting old directory {0}'.format(mass_dir_to_delete))
    mass_rmdir(mass_dir_to_delete, simulation=simulation)

    mass_dir_superseded = os.path.join(
        mass_path, None, old_datestamp)
    logger.info('Creating superseded directory with info file. \n'
                'Location: {mass_dir_superseded}\n'
                ''.format(mass_dir_superseded=mass_dir_superseded))
    log_temp_dir = tempfile.mkdtemp()
    log_fname = SUPERSEDED_INFO_FILE_STR.format(**var_dict)
    log_path = os.path.join(log_temp_dir, log_fname)
    _write_superseded_info_file(files_to_move, mass_dest, log_path)
    mass_put([log_path], mass_dir_superseded, simulation=simulation,
             check_mass_location=True)
    shutil.rmtree(log_temp_dir)


def x_move_files_for_prepending_and_appending_cmd__mutmut_64(var_dict, simulation=False):
    """
    If the state of the archive is such that we are prepending/
    appending the data to be archived to an existing dataset,
    the combined |output netCDF files| for this |MIP output variable|
    will be published with the new datestamp version. Before the new
    files are archived, the data being appended needs to be moved
    to the new datestamp version, and an info file written
    to the old version datestamp in the superseded directory to
    keep track of files that have been moved.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|.
    simulation: bool
        If true, do not execute MASS commands, but output the command that
        would be run to the log.

    Returns
    -------
    : dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|, updated the archive operations performed.

    """
    logger = logging.getLogger(__name__)
    logger.info('Moving files to new datestamp before appending new files.')
    available_files = var_dict['stored_data']['AVAILABLE']
    try:
        old_datestamp = list(available_files.keys())[0]
        files_to_move = available_files[old_datestamp]
    except IndexError:
        old_datestamp = None
        files_to_move = None

    mass_path = var_dict['mass_path']
    new_datestamp = var_dict['new_datestamp']
    mass_dest = os.path.join(mass_path,
                             DATA_PUBLICATION_STATUS_DICT['EMBARGOED'],
                             new_datestamp)
    mass_move(files_to_move, mass_dest, simulation=simulation,
              check_mass_location=True)
    mass_dir_to_delete = os.path.join(
        mass_path, DATA_PUBLICATION_STATUS_DICT['AVAILABLE'], old_datestamp)
    logger.info('Deleting old directory {0}'.format(mass_dir_to_delete))
    mass_rmdir(mass_dir_to_delete, simulation=simulation)

    mass_dir_superseded = os.path.join(
        mass_path, DATA_PUBLICATION_STATUS_DICT['SUPERSEDED'], None)
    logger.info('Creating superseded directory with info file. \n'
                'Location: {mass_dir_superseded}\n'
                ''.format(mass_dir_superseded=mass_dir_superseded))
    log_temp_dir = tempfile.mkdtemp()
    log_fname = SUPERSEDED_INFO_FILE_STR.format(**var_dict)
    log_path = os.path.join(log_temp_dir, log_fname)
    _write_superseded_info_file(files_to_move, mass_dest, log_path)
    mass_put([log_path], mass_dir_superseded, simulation=simulation,
             check_mass_location=True)
    shutil.rmtree(log_temp_dir)


def x_move_files_for_prepending_and_appending_cmd__mutmut_65(var_dict, simulation=False):
    """
    If the state of the archive is such that we are prepending/
    appending the data to be archived to an existing dataset,
    the combined |output netCDF files| for this |MIP output variable|
    will be published with the new datestamp version. Before the new
    files are archived, the data being appended needs to be moved
    to the new datestamp version, and an info file written
    to the old version datestamp in the superseded directory to
    keep track of files that have been moved.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|.
    simulation: bool
        If true, do not execute MASS commands, but output the command that
        would be run to the log.

    Returns
    -------
    : dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|, updated the archive operations performed.

    """
    logger = logging.getLogger(__name__)
    logger.info('Moving files to new datestamp before appending new files.')
    available_files = var_dict['stored_data']['AVAILABLE']
    try:
        old_datestamp = list(available_files.keys())[0]
        files_to_move = available_files[old_datestamp]
    except IndexError:
        old_datestamp = None
        files_to_move = None

    mass_path = var_dict['mass_path']
    new_datestamp = var_dict['new_datestamp']
    mass_dest = os.path.join(mass_path,
                             DATA_PUBLICATION_STATUS_DICT['EMBARGOED'],
                             new_datestamp)
    mass_move(files_to_move, mass_dest, simulation=simulation,
              check_mass_location=True)
    mass_dir_to_delete = os.path.join(
        mass_path, DATA_PUBLICATION_STATUS_DICT['AVAILABLE'], old_datestamp)
    logger.info('Deleting old directory {0}'.format(mass_dir_to_delete))
    mass_rmdir(mass_dir_to_delete, simulation=simulation)

    mass_dir_superseded = os.path.join(
        DATA_PUBLICATION_STATUS_DICT['SUPERSEDED'], old_datestamp)
    logger.info('Creating superseded directory with info file. \n'
                'Location: {mass_dir_superseded}\n'
                ''.format(mass_dir_superseded=mass_dir_superseded))
    log_temp_dir = tempfile.mkdtemp()
    log_fname = SUPERSEDED_INFO_FILE_STR.format(**var_dict)
    log_path = os.path.join(log_temp_dir, log_fname)
    _write_superseded_info_file(files_to_move, mass_dest, log_path)
    mass_put([log_path], mass_dir_superseded, simulation=simulation,
             check_mass_location=True)
    shutil.rmtree(log_temp_dir)


def x_move_files_for_prepending_and_appending_cmd__mutmut_66(var_dict, simulation=False):
    """
    If the state of the archive is such that we are prepending/
    appending the data to be archived to an existing dataset,
    the combined |output netCDF files| for this |MIP output variable|
    will be published with the new datestamp version. Before the new
    files are archived, the data being appended needs to be moved
    to the new datestamp version, and an info file written
    to the old version datestamp in the superseded directory to
    keep track of files that have been moved.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|.
    simulation: bool
        If true, do not execute MASS commands, but output the command that
        would be run to the log.

    Returns
    -------
    : dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|, updated the archive operations performed.

    """
    logger = logging.getLogger(__name__)
    logger.info('Moving files to new datestamp before appending new files.')
    available_files = var_dict['stored_data']['AVAILABLE']
    try:
        old_datestamp = list(available_files.keys())[0]
        files_to_move = available_files[old_datestamp]
    except IndexError:
        old_datestamp = None
        files_to_move = None

    mass_path = var_dict['mass_path']
    new_datestamp = var_dict['new_datestamp']
    mass_dest = os.path.join(mass_path,
                             DATA_PUBLICATION_STATUS_DICT['EMBARGOED'],
                             new_datestamp)
    mass_move(files_to_move, mass_dest, simulation=simulation,
              check_mass_location=True)
    mass_dir_to_delete = os.path.join(
        mass_path, DATA_PUBLICATION_STATUS_DICT['AVAILABLE'], old_datestamp)
    logger.info('Deleting old directory {0}'.format(mass_dir_to_delete))
    mass_rmdir(mass_dir_to_delete, simulation=simulation)

    mass_dir_superseded = os.path.join(
        mass_path, old_datestamp)
    logger.info('Creating superseded directory with info file. \n'
                'Location: {mass_dir_superseded}\n'
                ''.format(mass_dir_superseded=mass_dir_superseded))
    log_temp_dir = tempfile.mkdtemp()
    log_fname = SUPERSEDED_INFO_FILE_STR.format(**var_dict)
    log_path = os.path.join(log_temp_dir, log_fname)
    _write_superseded_info_file(files_to_move, mass_dest, log_path)
    mass_put([log_path], mass_dir_superseded, simulation=simulation,
             check_mass_location=True)
    shutil.rmtree(log_temp_dir)


def x_move_files_for_prepending_and_appending_cmd__mutmut_67(var_dict, simulation=False):
    """
    If the state of the archive is such that we are prepending/
    appending the data to be archived to an existing dataset,
    the combined |output netCDF files| for this |MIP output variable|
    will be published with the new datestamp version. Before the new
    files are archived, the data being appended needs to be moved
    to the new datestamp version, and an info file written
    to the old version datestamp in the superseded directory to
    keep track of files that have been moved.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|.
    simulation: bool
        If true, do not execute MASS commands, but output the command that
        would be run to the log.

    Returns
    -------
    : dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|, updated the archive operations performed.

    """
    logger = logging.getLogger(__name__)
    logger.info('Moving files to new datestamp before appending new files.')
    available_files = var_dict['stored_data']['AVAILABLE']
    try:
        old_datestamp = list(available_files.keys())[0]
        files_to_move = available_files[old_datestamp]
    except IndexError:
        old_datestamp = None
        files_to_move = None

    mass_path = var_dict['mass_path']
    new_datestamp = var_dict['new_datestamp']
    mass_dest = os.path.join(mass_path,
                             DATA_PUBLICATION_STATUS_DICT['EMBARGOED'],
                             new_datestamp)
    mass_move(files_to_move, mass_dest, simulation=simulation,
              check_mass_location=True)
    mass_dir_to_delete = os.path.join(
        mass_path, DATA_PUBLICATION_STATUS_DICT['AVAILABLE'], old_datestamp)
    logger.info('Deleting old directory {0}'.format(mass_dir_to_delete))
    mass_rmdir(mass_dir_to_delete, simulation=simulation)

    mass_dir_superseded = os.path.join(
        mass_path, DATA_PUBLICATION_STATUS_DICT['SUPERSEDED'], )
    logger.info('Creating superseded directory with info file. \n'
                'Location: {mass_dir_superseded}\n'
                ''.format(mass_dir_superseded=mass_dir_superseded))
    log_temp_dir = tempfile.mkdtemp()
    log_fname = SUPERSEDED_INFO_FILE_STR.format(**var_dict)
    log_path = os.path.join(log_temp_dir, log_fname)
    _write_superseded_info_file(files_to_move, mass_dest, log_path)
    mass_put([log_path], mass_dir_superseded, simulation=simulation,
             check_mass_location=True)
    shutil.rmtree(log_temp_dir)


def x_move_files_for_prepending_and_appending_cmd__mutmut_68(var_dict, simulation=False):
    """
    If the state of the archive is such that we are prepending/
    appending the data to be archived to an existing dataset,
    the combined |output netCDF files| for this |MIP output variable|
    will be published with the new datestamp version. Before the new
    files are archived, the data being appended needs to be moved
    to the new datestamp version, and an info file written
    to the old version datestamp in the superseded directory to
    keep track of files that have been moved.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|.
    simulation: bool
        If true, do not execute MASS commands, but output the command that
        would be run to the log.

    Returns
    -------
    : dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|, updated the archive operations performed.

    """
    logger = logging.getLogger(__name__)
    logger.info('Moving files to new datestamp before appending new files.')
    available_files = var_dict['stored_data']['AVAILABLE']
    try:
        old_datestamp = list(available_files.keys())[0]
        files_to_move = available_files[old_datestamp]
    except IndexError:
        old_datestamp = None
        files_to_move = None

    mass_path = var_dict['mass_path']
    new_datestamp = var_dict['new_datestamp']
    mass_dest = os.path.join(mass_path,
                             DATA_PUBLICATION_STATUS_DICT['EMBARGOED'],
                             new_datestamp)
    mass_move(files_to_move, mass_dest, simulation=simulation,
              check_mass_location=True)
    mass_dir_to_delete = os.path.join(
        mass_path, DATA_PUBLICATION_STATUS_DICT['AVAILABLE'], old_datestamp)
    logger.info('Deleting old directory {0}'.format(mass_dir_to_delete))
    mass_rmdir(mass_dir_to_delete, simulation=simulation)

    mass_dir_superseded = os.path.join(
        mass_path, DATA_PUBLICATION_STATUS_DICT['XXSUPERSEDEDXX'], old_datestamp)
    logger.info('Creating superseded directory with info file. \n'
                'Location: {mass_dir_superseded}\n'
                ''.format(mass_dir_superseded=mass_dir_superseded))
    log_temp_dir = tempfile.mkdtemp()
    log_fname = SUPERSEDED_INFO_FILE_STR.format(**var_dict)
    log_path = os.path.join(log_temp_dir, log_fname)
    _write_superseded_info_file(files_to_move, mass_dest, log_path)
    mass_put([log_path], mass_dir_superseded, simulation=simulation,
             check_mass_location=True)
    shutil.rmtree(log_temp_dir)


def x_move_files_for_prepending_and_appending_cmd__mutmut_69(var_dict, simulation=False):
    """
    If the state of the archive is such that we are prepending/
    appending the data to be archived to an existing dataset,
    the combined |output netCDF files| for this |MIP output variable|
    will be published with the new datestamp version. Before the new
    files are archived, the data being appended needs to be moved
    to the new datestamp version, and an info file written
    to the old version datestamp in the superseded directory to
    keep track of files that have been moved.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|.
    simulation: bool
        If true, do not execute MASS commands, but output the command that
        would be run to the log.

    Returns
    -------
    : dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|, updated the archive operations performed.

    """
    logger = logging.getLogger(__name__)
    logger.info('Moving files to new datestamp before appending new files.')
    available_files = var_dict['stored_data']['AVAILABLE']
    try:
        old_datestamp = list(available_files.keys())[0]
        files_to_move = available_files[old_datestamp]
    except IndexError:
        old_datestamp = None
        files_to_move = None

    mass_path = var_dict['mass_path']
    new_datestamp = var_dict['new_datestamp']
    mass_dest = os.path.join(mass_path,
                             DATA_PUBLICATION_STATUS_DICT['EMBARGOED'],
                             new_datestamp)
    mass_move(files_to_move, mass_dest, simulation=simulation,
              check_mass_location=True)
    mass_dir_to_delete = os.path.join(
        mass_path, DATA_PUBLICATION_STATUS_DICT['AVAILABLE'], old_datestamp)
    logger.info('Deleting old directory {0}'.format(mass_dir_to_delete))
    mass_rmdir(mass_dir_to_delete, simulation=simulation)

    mass_dir_superseded = os.path.join(
        mass_path, DATA_PUBLICATION_STATUS_DICT['superseded'], old_datestamp)
    logger.info('Creating superseded directory with info file. \n'
                'Location: {mass_dir_superseded}\n'
                ''.format(mass_dir_superseded=mass_dir_superseded))
    log_temp_dir = tempfile.mkdtemp()
    log_fname = SUPERSEDED_INFO_FILE_STR.format(**var_dict)
    log_path = os.path.join(log_temp_dir, log_fname)
    _write_superseded_info_file(files_to_move, mass_dest, log_path)
    mass_put([log_path], mass_dir_superseded, simulation=simulation,
             check_mass_location=True)
    shutil.rmtree(log_temp_dir)


def x_move_files_for_prepending_and_appending_cmd__mutmut_70(var_dict, simulation=False):
    """
    If the state of the archive is such that we are prepending/
    appending the data to be archived to an existing dataset,
    the combined |output netCDF files| for this |MIP output variable|
    will be published with the new datestamp version. Before the new
    files are archived, the data being appended needs to be moved
    to the new datestamp version, and an info file written
    to the old version datestamp in the superseded directory to
    keep track of files that have been moved.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|.
    simulation: bool
        If true, do not execute MASS commands, but output the command that
        would be run to the log.

    Returns
    -------
    : dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|, updated the archive operations performed.

    """
    logger = logging.getLogger(__name__)
    logger.info('Moving files to new datestamp before appending new files.')
    available_files = var_dict['stored_data']['AVAILABLE']
    try:
        old_datestamp = list(available_files.keys())[0]
        files_to_move = available_files[old_datestamp]
    except IndexError:
        old_datestamp = None
        files_to_move = None

    mass_path = var_dict['mass_path']
    new_datestamp = var_dict['new_datestamp']
    mass_dest = os.path.join(mass_path,
                             DATA_PUBLICATION_STATUS_DICT['EMBARGOED'],
                             new_datestamp)
    mass_move(files_to_move, mass_dest, simulation=simulation,
              check_mass_location=True)
    mass_dir_to_delete = os.path.join(
        mass_path, DATA_PUBLICATION_STATUS_DICT['AVAILABLE'], old_datestamp)
    logger.info('Deleting old directory {0}'.format(mass_dir_to_delete))
    mass_rmdir(mass_dir_to_delete, simulation=simulation)

    mass_dir_superseded = os.path.join(
        mass_path, DATA_PUBLICATION_STATUS_DICT['SUPERSEDED'], old_datestamp)
    logger.info(None)
    log_temp_dir = tempfile.mkdtemp()
    log_fname = SUPERSEDED_INFO_FILE_STR.format(**var_dict)
    log_path = os.path.join(log_temp_dir, log_fname)
    _write_superseded_info_file(files_to_move, mass_dest, log_path)
    mass_put([log_path], mass_dir_superseded, simulation=simulation,
             check_mass_location=True)
    shutil.rmtree(log_temp_dir)


def x_move_files_for_prepending_and_appending_cmd__mutmut_71(var_dict, simulation=False):
    """
    If the state of the archive is such that we are prepending/
    appending the data to be archived to an existing dataset,
    the combined |output netCDF files| for this |MIP output variable|
    will be published with the new datestamp version. Before the new
    files are archived, the data being appended needs to be moved
    to the new datestamp version, and an info file written
    to the old version datestamp in the superseded directory to
    keep track of files that have been moved.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|.
    simulation: bool
        If true, do not execute MASS commands, but output the command that
        would be run to the log.

    Returns
    -------
    : dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|, updated the archive operations performed.

    """
    logger = logging.getLogger(__name__)
    logger.info('Moving files to new datestamp before appending new files.')
    available_files = var_dict['stored_data']['AVAILABLE']
    try:
        old_datestamp = list(available_files.keys())[0]
        files_to_move = available_files[old_datestamp]
    except IndexError:
        old_datestamp = None
        files_to_move = None

    mass_path = var_dict['mass_path']
    new_datestamp = var_dict['new_datestamp']
    mass_dest = os.path.join(mass_path,
                             DATA_PUBLICATION_STATUS_DICT['EMBARGOED'],
                             new_datestamp)
    mass_move(files_to_move, mass_dest, simulation=simulation,
              check_mass_location=True)
    mass_dir_to_delete = os.path.join(
        mass_path, DATA_PUBLICATION_STATUS_DICT['AVAILABLE'], old_datestamp)
    logger.info('Deleting old directory {0}'.format(mass_dir_to_delete))
    mass_rmdir(mass_dir_to_delete, simulation=simulation)

    mass_dir_superseded = os.path.join(
        mass_path, DATA_PUBLICATION_STATUS_DICT['SUPERSEDED'], old_datestamp)
    logger.info('Creating superseded directory with info file. \n'
                'Location: {mass_dir_superseded}\n'
                ''.format(mass_dir_superseded=None))
    log_temp_dir = tempfile.mkdtemp()
    log_fname = SUPERSEDED_INFO_FILE_STR.format(**var_dict)
    log_path = os.path.join(log_temp_dir, log_fname)
    _write_superseded_info_file(files_to_move, mass_dest, log_path)
    mass_put([log_path], mass_dir_superseded, simulation=simulation,
             check_mass_location=True)
    shutil.rmtree(log_temp_dir)


def x_move_files_for_prepending_and_appending_cmd__mutmut_72(var_dict, simulation=False):
    """
    If the state of the archive is such that we are prepending/
    appending the data to be archived to an existing dataset,
    the combined |output netCDF files| for this |MIP output variable|
    will be published with the new datestamp version. Before the new
    files are archived, the data being appended needs to be moved
    to the new datestamp version, and an info file written
    to the old version datestamp in the superseded directory to
    keep track of files that have been moved.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|.
    simulation: bool
        If true, do not execute MASS commands, but output the command that
        would be run to the log.

    Returns
    -------
    : dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|, updated the archive operations performed.

    """
    logger = logging.getLogger(__name__)
    logger.info('Moving files to new datestamp before appending new files.')
    available_files = var_dict['stored_data']['AVAILABLE']
    try:
        old_datestamp = list(available_files.keys())[0]
        files_to_move = available_files[old_datestamp]
    except IndexError:
        old_datestamp = None
        files_to_move = None

    mass_path = var_dict['mass_path']
    new_datestamp = var_dict['new_datestamp']
    mass_dest = os.path.join(mass_path,
                             DATA_PUBLICATION_STATUS_DICT['EMBARGOED'],
                             new_datestamp)
    mass_move(files_to_move, mass_dest, simulation=simulation,
              check_mass_location=True)
    mass_dir_to_delete = os.path.join(
        mass_path, DATA_PUBLICATION_STATUS_DICT['AVAILABLE'], old_datestamp)
    logger.info('Deleting old directory {0}'.format(mass_dir_to_delete))
    mass_rmdir(mass_dir_to_delete, simulation=simulation)

    mass_dir_superseded = os.path.join(
        mass_path, DATA_PUBLICATION_STATUS_DICT['SUPERSEDED'], old_datestamp)
    logger.info('XXCreating superseded directory with info file. \nXX'
                'Location: {mass_dir_superseded}\n'
                ''.format(mass_dir_superseded=mass_dir_superseded))
    log_temp_dir = tempfile.mkdtemp()
    log_fname = SUPERSEDED_INFO_FILE_STR.format(**var_dict)
    log_path = os.path.join(log_temp_dir, log_fname)
    _write_superseded_info_file(files_to_move, mass_dest, log_path)
    mass_put([log_path], mass_dir_superseded, simulation=simulation,
             check_mass_location=True)
    shutil.rmtree(log_temp_dir)


def x_move_files_for_prepending_and_appending_cmd__mutmut_73(var_dict, simulation=False):
    """
    If the state of the archive is such that we are prepending/
    appending the data to be archived to an existing dataset,
    the combined |output netCDF files| for this |MIP output variable|
    will be published with the new datestamp version. Before the new
    files are archived, the data being appended needs to be moved
    to the new datestamp version, and an info file written
    to the old version datestamp in the superseded directory to
    keep track of files that have been moved.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|.
    simulation: bool
        If true, do not execute MASS commands, but output the command that
        would be run to the log.

    Returns
    -------
    : dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|, updated the archive operations performed.

    """
    logger = logging.getLogger(__name__)
    logger.info('Moving files to new datestamp before appending new files.')
    available_files = var_dict['stored_data']['AVAILABLE']
    try:
        old_datestamp = list(available_files.keys())[0]
        files_to_move = available_files[old_datestamp]
    except IndexError:
        old_datestamp = None
        files_to_move = None

    mass_path = var_dict['mass_path']
    new_datestamp = var_dict['new_datestamp']
    mass_dest = os.path.join(mass_path,
                             DATA_PUBLICATION_STATUS_DICT['EMBARGOED'],
                             new_datestamp)
    mass_move(files_to_move, mass_dest, simulation=simulation,
              check_mass_location=True)
    mass_dir_to_delete = os.path.join(
        mass_path, DATA_PUBLICATION_STATUS_DICT['AVAILABLE'], old_datestamp)
    logger.info('Deleting old directory {0}'.format(mass_dir_to_delete))
    mass_rmdir(mass_dir_to_delete, simulation=simulation)

    mass_dir_superseded = os.path.join(
        mass_path, DATA_PUBLICATION_STATUS_DICT['SUPERSEDED'], old_datestamp)
    logger.info('creating superseded directory with info file. \n'
                'Location: {mass_dir_superseded}\n'
                ''.format(mass_dir_superseded=mass_dir_superseded))
    log_temp_dir = tempfile.mkdtemp()
    log_fname = SUPERSEDED_INFO_FILE_STR.format(**var_dict)
    log_path = os.path.join(log_temp_dir, log_fname)
    _write_superseded_info_file(files_to_move, mass_dest, log_path)
    mass_put([log_path], mass_dir_superseded, simulation=simulation,
             check_mass_location=True)
    shutil.rmtree(log_temp_dir)


def x_move_files_for_prepending_and_appending_cmd__mutmut_74(var_dict, simulation=False):
    """
    If the state of the archive is such that we are prepending/
    appending the data to be archived to an existing dataset,
    the combined |output netCDF files| for this |MIP output variable|
    will be published with the new datestamp version. Before the new
    files are archived, the data being appended needs to be moved
    to the new datestamp version, and an info file written
    to the old version datestamp in the superseded directory to
    keep track of files that have been moved.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|.
    simulation: bool
        If true, do not execute MASS commands, but output the command that
        would be run to the log.

    Returns
    -------
    : dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|, updated the archive operations performed.

    """
    logger = logging.getLogger(__name__)
    logger.info('Moving files to new datestamp before appending new files.')
    available_files = var_dict['stored_data']['AVAILABLE']
    try:
        old_datestamp = list(available_files.keys())[0]
        files_to_move = available_files[old_datestamp]
    except IndexError:
        old_datestamp = None
        files_to_move = None

    mass_path = var_dict['mass_path']
    new_datestamp = var_dict['new_datestamp']
    mass_dest = os.path.join(mass_path,
                             DATA_PUBLICATION_STATUS_DICT['EMBARGOED'],
                             new_datestamp)
    mass_move(files_to_move, mass_dest, simulation=simulation,
              check_mass_location=True)
    mass_dir_to_delete = os.path.join(
        mass_path, DATA_PUBLICATION_STATUS_DICT['AVAILABLE'], old_datestamp)
    logger.info('Deleting old directory {0}'.format(mass_dir_to_delete))
    mass_rmdir(mass_dir_to_delete, simulation=simulation)

    mass_dir_superseded = os.path.join(
        mass_path, DATA_PUBLICATION_STATUS_DICT['SUPERSEDED'], old_datestamp)
    logger.info('CREATING SUPERSEDED DIRECTORY WITH INFO FILE. \n'
                'Location: {mass_dir_superseded}\n'
                ''.format(mass_dir_superseded=mass_dir_superseded))
    log_temp_dir = tempfile.mkdtemp()
    log_fname = SUPERSEDED_INFO_FILE_STR.format(**var_dict)
    log_path = os.path.join(log_temp_dir, log_fname)
    _write_superseded_info_file(files_to_move, mass_dest, log_path)
    mass_put([log_path], mass_dir_superseded, simulation=simulation,
             check_mass_location=True)
    shutil.rmtree(log_temp_dir)


def x_move_files_for_prepending_and_appending_cmd__mutmut_75(var_dict, simulation=False):
    """
    If the state of the archive is such that we are prepending/
    appending the data to be archived to an existing dataset,
    the combined |output netCDF files| for this |MIP output variable|
    will be published with the new datestamp version. Before the new
    files are archived, the data being appended needs to be moved
    to the new datestamp version, and an info file written
    to the old version datestamp in the superseded directory to
    keep track of files that have been moved.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|.
    simulation: bool
        If true, do not execute MASS commands, but output the command that
        would be run to the log.

    Returns
    -------
    : dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|, updated the archive operations performed.

    """
    logger = logging.getLogger(__name__)
    logger.info('Moving files to new datestamp before appending new files.')
    available_files = var_dict['stored_data']['AVAILABLE']
    try:
        old_datestamp = list(available_files.keys())[0]
        files_to_move = available_files[old_datestamp]
    except IndexError:
        old_datestamp = None
        files_to_move = None

    mass_path = var_dict['mass_path']
    new_datestamp = var_dict['new_datestamp']
    mass_dest = os.path.join(mass_path,
                             DATA_PUBLICATION_STATUS_DICT['EMBARGOED'],
                             new_datestamp)
    mass_move(files_to_move, mass_dest, simulation=simulation,
              check_mass_location=True)
    mass_dir_to_delete = os.path.join(
        mass_path, DATA_PUBLICATION_STATUS_DICT['AVAILABLE'], old_datestamp)
    logger.info('Deleting old directory {0}'.format(mass_dir_to_delete))
    mass_rmdir(mass_dir_to_delete, simulation=simulation)

    mass_dir_superseded = os.path.join(
        mass_path, DATA_PUBLICATION_STATUS_DICT['SUPERSEDED'], old_datestamp)
    logger.info('Creating superseded directory with info file. \n'
                'XXLocation: {mass_dir_superseded}\nXX'
                ''.format(mass_dir_superseded=mass_dir_superseded))
    log_temp_dir = tempfile.mkdtemp()
    log_fname = SUPERSEDED_INFO_FILE_STR.format(**var_dict)
    log_path = os.path.join(log_temp_dir, log_fname)
    _write_superseded_info_file(files_to_move, mass_dest, log_path)
    mass_put([log_path], mass_dir_superseded, simulation=simulation,
             check_mass_location=True)
    shutil.rmtree(log_temp_dir)


def x_move_files_for_prepending_and_appending_cmd__mutmut_76(var_dict, simulation=False):
    """
    If the state of the archive is such that we are prepending/
    appending the data to be archived to an existing dataset,
    the combined |output netCDF files| for this |MIP output variable|
    will be published with the new datestamp version. Before the new
    files are archived, the data being appended needs to be moved
    to the new datestamp version, and an info file written
    to the old version datestamp in the superseded directory to
    keep track of files that have been moved.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|.
    simulation: bool
        If true, do not execute MASS commands, but output the command that
        would be run to the log.

    Returns
    -------
    : dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|, updated the archive operations performed.

    """
    logger = logging.getLogger(__name__)
    logger.info('Moving files to new datestamp before appending new files.')
    available_files = var_dict['stored_data']['AVAILABLE']
    try:
        old_datestamp = list(available_files.keys())[0]
        files_to_move = available_files[old_datestamp]
    except IndexError:
        old_datestamp = None
        files_to_move = None

    mass_path = var_dict['mass_path']
    new_datestamp = var_dict['new_datestamp']
    mass_dest = os.path.join(mass_path,
                             DATA_PUBLICATION_STATUS_DICT['EMBARGOED'],
                             new_datestamp)
    mass_move(files_to_move, mass_dest, simulation=simulation,
              check_mass_location=True)
    mass_dir_to_delete = os.path.join(
        mass_path, DATA_PUBLICATION_STATUS_DICT['AVAILABLE'], old_datestamp)
    logger.info('Deleting old directory {0}'.format(mass_dir_to_delete))
    mass_rmdir(mass_dir_to_delete, simulation=simulation)

    mass_dir_superseded = os.path.join(
        mass_path, DATA_PUBLICATION_STATUS_DICT['SUPERSEDED'], old_datestamp)
    logger.info('Creating superseded directory with info file. \n'
                'location: {mass_dir_superseded}\n'
                ''.format(mass_dir_superseded=mass_dir_superseded))
    log_temp_dir = tempfile.mkdtemp()
    log_fname = SUPERSEDED_INFO_FILE_STR.format(**var_dict)
    log_path = os.path.join(log_temp_dir, log_fname)
    _write_superseded_info_file(files_to_move, mass_dest, log_path)
    mass_put([log_path], mass_dir_superseded, simulation=simulation,
             check_mass_location=True)
    shutil.rmtree(log_temp_dir)


def x_move_files_for_prepending_and_appending_cmd__mutmut_77(var_dict, simulation=False):
    """
    If the state of the archive is such that we are prepending/
    appending the data to be archived to an existing dataset,
    the combined |output netCDF files| for this |MIP output variable|
    will be published with the new datestamp version. Before the new
    files are archived, the data being appended needs to be moved
    to the new datestamp version, and an info file written
    to the old version datestamp in the superseded directory to
    keep track of files that have been moved.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|.
    simulation: bool
        If true, do not execute MASS commands, but output the command that
        would be run to the log.

    Returns
    -------
    : dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|, updated the archive operations performed.

    """
    logger = logging.getLogger(__name__)
    logger.info('Moving files to new datestamp before appending new files.')
    available_files = var_dict['stored_data']['AVAILABLE']
    try:
        old_datestamp = list(available_files.keys())[0]
        files_to_move = available_files[old_datestamp]
    except IndexError:
        old_datestamp = None
        files_to_move = None

    mass_path = var_dict['mass_path']
    new_datestamp = var_dict['new_datestamp']
    mass_dest = os.path.join(mass_path,
                             DATA_PUBLICATION_STATUS_DICT['EMBARGOED'],
                             new_datestamp)
    mass_move(files_to_move, mass_dest, simulation=simulation,
              check_mass_location=True)
    mass_dir_to_delete = os.path.join(
        mass_path, DATA_PUBLICATION_STATUS_DICT['AVAILABLE'], old_datestamp)
    logger.info('Deleting old directory {0}'.format(mass_dir_to_delete))
    mass_rmdir(mass_dir_to_delete, simulation=simulation)

    mass_dir_superseded = os.path.join(
        mass_path, DATA_PUBLICATION_STATUS_DICT['SUPERSEDED'], old_datestamp)
    logger.info('Creating superseded directory with info file. \n'
                'LOCATION: {MASS_DIR_SUPERSEDED}\n'
                ''.format(mass_dir_superseded=mass_dir_superseded))
    log_temp_dir = tempfile.mkdtemp()
    log_fname = SUPERSEDED_INFO_FILE_STR.format(**var_dict)
    log_path = os.path.join(log_temp_dir, log_fname)
    _write_superseded_info_file(files_to_move, mass_dest, log_path)
    mass_put([log_path], mass_dir_superseded, simulation=simulation,
             check_mass_location=True)
    shutil.rmtree(log_temp_dir)


def x_move_files_for_prepending_and_appending_cmd__mutmut_78(var_dict, simulation=False):
    """
    If the state of the archive is such that we are prepending/
    appending the data to be archived to an existing dataset,
    the combined |output netCDF files| for this |MIP output variable|
    will be published with the new datestamp version. Before the new
    files are archived, the data being appended needs to be moved
    to the new datestamp version, and an info file written
    to the old version datestamp in the superseded directory to
    keep track of files that have been moved.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|.
    simulation: bool
        If true, do not execute MASS commands, but output the command that
        would be run to the log.

    Returns
    -------
    : dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|, updated the archive operations performed.

    """
    logger = logging.getLogger(__name__)
    logger.info('Moving files to new datestamp before appending new files.')
    available_files = var_dict['stored_data']['AVAILABLE']
    try:
        old_datestamp = list(available_files.keys())[0]
        files_to_move = available_files[old_datestamp]
    except IndexError:
        old_datestamp = None
        files_to_move = None

    mass_path = var_dict['mass_path']
    new_datestamp = var_dict['new_datestamp']
    mass_dest = os.path.join(mass_path,
                             DATA_PUBLICATION_STATUS_DICT['EMBARGOED'],
                             new_datestamp)
    mass_move(files_to_move, mass_dest, simulation=simulation,
              check_mass_location=True)
    mass_dir_to_delete = os.path.join(
        mass_path, DATA_PUBLICATION_STATUS_DICT['AVAILABLE'], old_datestamp)
    logger.info('Deleting old directory {0}'.format(mass_dir_to_delete))
    mass_rmdir(mass_dir_to_delete, simulation=simulation)

    mass_dir_superseded = os.path.join(
        mass_path, DATA_PUBLICATION_STATUS_DICT['SUPERSEDED'], old_datestamp)
    logger.info('Creating superseded directory with info file. \n'
                'Location: {mass_dir_superseded}\n'
                'XXXX'.format(mass_dir_superseded=mass_dir_superseded))
    log_temp_dir = tempfile.mkdtemp()
    log_fname = SUPERSEDED_INFO_FILE_STR.format(**var_dict)
    log_path = os.path.join(log_temp_dir, log_fname)
    _write_superseded_info_file(files_to_move, mass_dest, log_path)
    mass_put([log_path], mass_dir_superseded, simulation=simulation,
             check_mass_location=True)
    shutil.rmtree(log_temp_dir)


def x_move_files_for_prepending_and_appending_cmd__mutmut_79(var_dict, simulation=False):
    """
    If the state of the archive is such that we are prepending/
    appending the data to be archived to an existing dataset,
    the combined |output netCDF files| for this |MIP output variable|
    will be published with the new datestamp version. Before the new
    files are archived, the data being appended needs to be moved
    to the new datestamp version, and an info file written
    to the old version datestamp in the superseded directory to
    keep track of files that have been moved.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|.
    simulation: bool
        If true, do not execute MASS commands, but output the command that
        would be run to the log.

    Returns
    -------
    : dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|, updated the archive operations performed.

    """
    logger = logging.getLogger(__name__)
    logger.info('Moving files to new datestamp before appending new files.')
    available_files = var_dict['stored_data']['AVAILABLE']
    try:
        old_datestamp = list(available_files.keys())[0]
        files_to_move = available_files[old_datestamp]
    except IndexError:
        old_datestamp = None
        files_to_move = None

    mass_path = var_dict['mass_path']
    new_datestamp = var_dict['new_datestamp']
    mass_dest = os.path.join(mass_path,
                             DATA_PUBLICATION_STATUS_DICT['EMBARGOED'],
                             new_datestamp)
    mass_move(files_to_move, mass_dest, simulation=simulation,
              check_mass_location=True)
    mass_dir_to_delete = os.path.join(
        mass_path, DATA_PUBLICATION_STATUS_DICT['AVAILABLE'], old_datestamp)
    logger.info('Deleting old directory {0}'.format(mass_dir_to_delete))
    mass_rmdir(mass_dir_to_delete, simulation=simulation)

    mass_dir_superseded = os.path.join(
        mass_path, DATA_PUBLICATION_STATUS_DICT['SUPERSEDED'], old_datestamp)
    logger.info('Creating superseded directory with info file. \n'
                'Location: {mass_dir_superseded}\n'
                ''.format(mass_dir_superseded=mass_dir_superseded))
    log_temp_dir = None
    log_fname = SUPERSEDED_INFO_FILE_STR.format(**var_dict)
    log_path = os.path.join(log_temp_dir, log_fname)
    _write_superseded_info_file(files_to_move, mass_dest, log_path)
    mass_put([log_path], mass_dir_superseded, simulation=simulation,
             check_mass_location=True)
    shutil.rmtree(log_temp_dir)


def x_move_files_for_prepending_and_appending_cmd__mutmut_80(var_dict, simulation=False):
    """
    If the state of the archive is such that we are prepending/
    appending the data to be archived to an existing dataset,
    the combined |output netCDF files| for this |MIP output variable|
    will be published with the new datestamp version. Before the new
    files are archived, the data being appended needs to be moved
    to the new datestamp version, and an info file written
    to the old version datestamp in the superseded directory to
    keep track of files that have been moved.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|.
    simulation: bool
        If true, do not execute MASS commands, but output the command that
        would be run to the log.

    Returns
    -------
    : dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|, updated the archive operations performed.

    """
    logger = logging.getLogger(__name__)
    logger.info('Moving files to new datestamp before appending new files.')
    available_files = var_dict['stored_data']['AVAILABLE']
    try:
        old_datestamp = list(available_files.keys())[0]
        files_to_move = available_files[old_datestamp]
    except IndexError:
        old_datestamp = None
        files_to_move = None

    mass_path = var_dict['mass_path']
    new_datestamp = var_dict['new_datestamp']
    mass_dest = os.path.join(mass_path,
                             DATA_PUBLICATION_STATUS_DICT['EMBARGOED'],
                             new_datestamp)
    mass_move(files_to_move, mass_dest, simulation=simulation,
              check_mass_location=True)
    mass_dir_to_delete = os.path.join(
        mass_path, DATA_PUBLICATION_STATUS_DICT['AVAILABLE'], old_datestamp)
    logger.info('Deleting old directory {0}'.format(mass_dir_to_delete))
    mass_rmdir(mass_dir_to_delete, simulation=simulation)

    mass_dir_superseded = os.path.join(
        mass_path, DATA_PUBLICATION_STATUS_DICT['SUPERSEDED'], old_datestamp)
    logger.info('Creating superseded directory with info file. \n'
                'Location: {mass_dir_superseded}\n'
                ''.format(mass_dir_superseded=mass_dir_superseded))
    log_temp_dir = tempfile.mkdtemp()
    log_fname = None
    log_path = os.path.join(log_temp_dir, log_fname)
    _write_superseded_info_file(files_to_move, mass_dest, log_path)
    mass_put([log_path], mass_dir_superseded, simulation=simulation,
             check_mass_location=True)
    shutil.rmtree(log_temp_dir)


def x_move_files_for_prepending_and_appending_cmd__mutmut_81(var_dict, simulation=False):
    """
    If the state of the archive is such that we are prepending/
    appending the data to be archived to an existing dataset,
    the combined |output netCDF files| for this |MIP output variable|
    will be published with the new datestamp version. Before the new
    files are archived, the data being appended needs to be moved
    to the new datestamp version, and an info file written
    to the old version datestamp in the superseded directory to
    keep track of files that have been moved.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|.
    simulation: bool
        If true, do not execute MASS commands, but output the command that
        would be run to the log.

    Returns
    -------
    : dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|, updated the archive operations performed.

    """
    logger = logging.getLogger(__name__)
    logger.info('Moving files to new datestamp before appending new files.')
    available_files = var_dict['stored_data']['AVAILABLE']
    try:
        old_datestamp = list(available_files.keys())[0]
        files_to_move = available_files[old_datestamp]
    except IndexError:
        old_datestamp = None
        files_to_move = None

    mass_path = var_dict['mass_path']
    new_datestamp = var_dict['new_datestamp']
    mass_dest = os.path.join(mass_path,
                             DATA_PUBLICATION_STATUS_DICT['EMBARGOED'],
                             new_datestamp)
    mass_move(files_to_move, mass_dest, simulation=simulation,
              check_mass_location=True)
    mass_dir_to_delete = os.path.join(
        mass_path, DATA_PUBLICATION_STATUS_DICT['AVAILABLE'], old_datestamp)
    logger.info('Deleting old directory {0}'.format(mass_dir_to_delete))
    mass_rmdir(mass_dir_to_delete, simulation=simulation)

    mass_dir_superseded = os.path.join(
        mass_path, DATA_PUBLICATION_STATUS_DICT['SUPERSEDED'], old_datestamp)
    logger.info('Creating superseded directory with info file. \n'
                'Location: {mass_dir_superseded}\n'
                ''.format(mass_dir_superseded=mass_dir_superseded))
    log_temp_dir = tempfile.mkdtemp()
    log_fname = SUPERSEDED_INFO_FILE_STR.format(**var_dict)
    log_path = None
    _write_superseded_info_file(files_to_move, mass_dest, log_path)
    mass_put([log_path], mass_dir_superseded, simulation=simulation,
             check_mass_location=True)
    shutil.rmtree(log_temp_dir)


def x_move_files_for_prepending_and_appending_cmd__mutmut_82(var_dict, simulation=False):
    """
    If the state of the archive is such that we are prepending/
    appending the data to be archived to an existing dataset,
    the combined |output netCDF files| for this |MIP output variable|
    will be published with the new datestamp version. Before the new
    files are archived, the data being appended needs to be moved
    to the new datestamp version, and an info file written
    to the old version datestamp in the superseded directory to
    keep track of files that have been moved.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|.
    simulation: bool
        If true, do not execute MASS commands, but output the command that
        would be run to the log.

    Returns
    -------
    : dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|, updated the archive operations performed.

    """
    logger = logging.getLogger(__name__)
    logger.info('Moving files to new datestamp before appending new files.')
    available_files = var_dict['stored_data']['AVAILABLE']
    try:
        old_datestamp = list(available_files.keys())[0]
        files_to_move = available_files[old_datestamp]
    except IndexError:
        old_datestamp = None
        files_to_move = None

    mass_path = var_dict['mass_path']
    new_datestamp = var_dict['new_datestamp']
    mass_dest = os.path.join(mass_path,
                             DATA_PUBLICATION_STATUS_DICT['EMBARGOED'],
                             new_datestamp)
    mass_move(files_to_move, mass_dest, simulation=simulation,
              check_mass_location=True)
    mass_dir_to_delete = os.path.join(
        mass_path, DATA_PUBLICATION_STATUS_DICT['AVAILABLE'], old_datestamp)
    logger.info('Deleting old directory {0}'.format(mass_dir_to_delete))
    mass_rmdir(mass_dir_to_delete, simulation=simulation)

    mass_dir_superseded = os.path.join(
        mass_path, DATA_PUBLICATION_STATUS_DICT['SUPERSEDED'], old_datestamp)
    logger.info('Creating superseded directory with info file. \n'
                'Location: {mass_dir_superseded}\n'
                ''.format(mass_dir_superseded=mass_dir_superseded))
    log_temp_dir = tempfile.mkdtemp()
    log_fname = SUPERSEDED_INFO_FILE_STR.format(**var_dict)
    log_path = os.path.join(None, log_fname)
    _write_superseded_info_file(files_to_move, mass_dest, log_path)
    mass_put([log_path], mass_dir_superseded, simulation=simulation,
             check_mass_location=True)
    shutil.rmtree(log_temp_dir)


def x_move_files_for_prepending_and_appending_cmd__mutmut_83(var_dict, simulation=False):
    """
    If the state of the archive is such that we are prepending/
    appending the data to be archived to an existing dataset,
    the combined |output netCDF files| for this |MIP output variable|
    will be published with the new datestamp version. Before the new
    files are archived, the data being appended needs to be moved
    to the new datestamp version, and an info file written
    to the old version datestamp in the superseded directory to
    keep track of files that have been moved.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|.
    simulation: bool
        If true, do not execute MASS commands, but output the command that
        would be run to the log.

    Returns
    -------
    : dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|, updated the archive operations performed.

    """
    logger = logging.getLogger(__name__)
    logger.info('Moving files to new datestamp before appending new files.')
    available_files = var_dict['stored_data']['AVAILABLE']
    try:
        old_datestamp = list(available_files.keys())[0]
        files_to_move = available_files[old_datestamp]
    except IndexError:
        old_datestamp = None
        files_to_move = None

    mass_path = var_dict['mass_path']
    new_datestamp = var_dict['new_datestamp']
    mass_dest = os.path.join(mass_path,
                             DATA_PUBLICATION_STATUS_DICT['EMBARGOED'],
                             new_datestamp)
    mass_move(files_to_move, mass_dest, simulation=simulation,
              check_mass_location=True)
    mass_dir_to_delete = os.path.join(
        mass_path, DATA_PUBLICATION_STATUS_DICT['AVAILABLE'], old_datestamp)
    logger.info('Deleting old directory {0}'.format(mass_dir_to_delete))
    mass_rmdir(mass_dir_to_delete, simulation=simulation)

    mass_dir_superseded = os.path.join(
        mass_path, DATA_PUBLICATION_STATUS_DICT['SUPERSEDED'], old_datestamp)
    logger.info('Creating superseded directory with info file. \n'
                'Location: {mass_dir_superseded}\n'
                ''.format(mass_dir_superseded=mass_dir_superseded))
    log_temp_dir = tempfile.mkdtemp()
    log_fname = SUPERSEDED_INFO_FILE_STR.format(**var_dict)
    log_path = os.path.join(log_temp_dir, None)
    _write_superseded_info_file(files_to_move, mass_dest, log_path)
    mass_put([log_path], mass_dir_superseded, simulation=simulation,
             check_mass_location=True)
    shutil.rmtree(log_temp_dir)


def x_move_files_for_prepending_and_appending_cmd__mutmut_84(var_dict, simulation=False):
    """
    If the state of the archive is such that we are prepending/
    appending the data to be archived to an existing dataset,
    the combined |output netCDF files| for this |MIP output variable|
    will be published with the new datestamp version. Before the new
    files are archived, the data being appended needs to be moved
    to the new datestamp version, and an info file written
    to the old version datestamp in the superseded directory to
    keep track of files that have been moved.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|.
    simulation: bool
        If true, do not execute MASS commands, but output the command that
        would be run to the log.

    Returns
    -------
    : dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|, updated the archive operations performed.

    """
    logger = logging.getLogger(__name__)
    logger.info('Moving files to new datestamp before appending new files.')
    available_files = var_dict['stored_data']['AVAILABLE']
    try:
        old_datestamp = list(available_files.keys())[0]
        files_to_move = available_files[old_datestamp]
    except IndexError:
        old_datestamp = None
        files_to_move = None

    mass_path = var_dict['mass_path']
    new_datestamp = var_dict['new_datestamp']
    mass_dest = os.path.join(mass_path,
                             DATA_PUBLICATION_STATUS_DICT['EMBARGOED'],
                             new_datestamp)
    mass_move(files_to_move, mass_dest, simulation=simulation,
              check_mass_location=True)
    mass_dir_to_delete = os.path.join(
        mass_path, DATA_PUBLICATION_STATUS_DICT['AVAILABLE'], old_datestamp)
    logger.info('Deleting old directory {0}'.format(mass_dir_to_delete))
    mass_rmdir(mass_dir_to_delete, simulation=simulation)

    mass_dir_superseded = os.path.join(
        mass_path, DATA_PUBLICATION_STATUS_DICT['SUPERSEDED'], old_datestamp)
    logger.info('Creating superseded directory with info file. \n'
                'Location: {mass_dir_superseded}\n'
                ''.format(mass_dir_superseded=mass_dir_superseded))
    log_temp_dir = tempfile.mkdtemp()
    log_fname = SUPERSEDED_INFO_FILE_STR.format(**var_dict)
    log_path = os.path.join(log_fname)
    _write_superseded_info_file(files_to_move, mass_dest, log_path)
    mass_put([log_path], mass_dir_superseded, simulation=simulation,
             check_mass_location=True)
    shutil.rmtree(log_temp_dir)


def x_move_files_for_prepending_and_appending_cmd__mutmut_85(var_dict, simulation=False):
    """
    If the state of the archive is such that we are prepending/
    appending the data to be archived to an existing dataset,
    the combined |output netCDF files| for this |MIP output variable|
    will be published with the new datestamp version. Before the new
    files are archived, the data being appended needs to be moved
    to the new datestamp version, and an info file written
    to the old version datestamp in the superseded directory to
    keep track of files that have been moved.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|.
    simulation: bool
        If true, do not execute MASS commands, but output the command that
        would be run to the log.

    Returns
    -------
    : dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|, updated the archive operations performed.

    """
    logger = logging.getLogger(__name__)
    logger.info('Moving files to new datestamp before appending new files.')
    available_files = var_dict['stored_data']['AVAILABLE']
    try:
        old_datestamp = list(available_files.keys())[0]
        files_to_move = available_files[old_datestamp]
    except IndexError:
        old_datestamp = None
        files_to_move = None

    mass_path = var_dict['mass_path']
    new_datestamp = var_dict['new_datestamp']
    mass_dest = os.path.join(mass_path,
                             DATA_PUBLICATION_STATUS_DICT['EMBARGOED'],
                             new_datestamp)
    mass_move(files_to_move, mass_dest, simulation=simulation,
              check_mass_location=True)
    mass_dir_to_delete = os.path.join(
        mass_path, DATA_PUBLICATION_STATUS_DICT['AVAILABLE'], old_datestamp)
    logger.info('Deleting old directory {0}'.format(mass_dir_to_delete))
    mass_rmdir(mass_dir_to_delete, simulation=simulation)

    mass_dir_superseded = os.path.join(
        mass_path, DATA_PUBLICATION_STATUS_DICT['SUPERSEDED'], old_datestamp)
    logger.info('Creating superseded directory with info file. \n'
                'Location: {mass_dir_superseded}\n'
                ''.format(mass_dir_superseded=mass_dir_superseded))
    log_temp_dir = tempfile.mkdtemp()
    log_fname = SUPERSEDED_INFO_FILE_STR.format(**var_dict)
    log_path = os.path.join(log_temp_dir, )
    _write_superseded_info_file(files_to_move, mass_dest, log_path)
    mass_put([log_path], mass_dir_superseded, simulation=simulation,
             check_mass_location=True)
    shutil.rmtree(log_temp_dir)


def x_move_files_for_prepending_and_appending_cmd__mutmut_86(var_dict, simulation=False):
    """
    If the state of the archive is such that we are prepending/
    appending the data to be archived to an existing dataset,
    the combined |output netCDF files| for this |MIP output variable|
    will be published with the new datestamp version. Before the new
    files are archived, the data being appended needs to be moved
    to the new datestamp version, and an info file written
    to the old version datestamp in the superseded directory to
    keep track of files that have been moved.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|.
    simulation: bool
        If true, do not execute MASS commands, but output the command that
        would be run to the log.

    Returns
    -------
    : dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|, updated the archive operations performed.

    """
    logger = logging.getLogger(__name__)
    logger.info('Moving files to new datestamp before appending new files.')
    available_files = var_dict['stored_data']['AVAILABLE']
    try:
        old_datestamp = list(available_files.keys())[0]
        files_to_move = available_files[old_datestamp]
    except IndexError:
        old_datestamp = None
        files_to_move = None

    mass_path = var_dict['mass_path']
    new_datestamp = var_dict['new_datestamp']
    mass_dest = os.path.join(mass_path,
                             DATA_PUBLICATION_STATUS_DICT['EMBARGOED'],
                             new_datestamp)
    mass_move(files_to_move, mass_dest, simulation=simulation,
              check_mass_location=True)
    mass_dir_to_delete = os.path.join(
        mass_path, DATA_PUBLICATION_STATUS_DICT['AVAILABLE'], old_datestamp)
    logger.info('Deleting old directory {0}'.format(mass_dir_to_delete))
    mass_rmdir(mass_dir_to_delete, simulation=simulation)

    mass_dir_superseded = os.path.join(
        mass_path, DATA_PUBLICATION_STATUS_DICT['SUPERSEDED'], old_datestamp)
    logger.info('Creating superseded directory with info file. \n'
                'Location: {mass_dir_superseded}\n'
                ''.format(mass_dir_superseded=mass_dir_superseded))
    log_temp_dir = tempfile.mkdtemp()
    log_fname = SUPERSEDED_INFO_FILE_STR.format(**var_dict)
    log_path = os.path.join(log_temp_dir, log_fname)
    _write_superseded_info_file(None, mass_dest, log_path)
    mass_put([log_path], mass_dir_superseded, simulation=simulation,
             check_mass_location=True)
    shutil.rmtree(log_temp_dir)


def x_move_files_for_prepending_and_appending_cmd__mutmut_87(var_dict, simulation=False):
    """
    If the state of the archive is such that we are prepending/
    appending the data to be archived to an existing dataset,
    the combined |output netCDF files| for this |MIP output variable|
    will be published with the new datestamp version. Before the new
    files are archived, the data being appended needs to be moved
    to the new datestamp version, and an info file written
    to the old version datestamp in the superseded directory to
    keep track of files that have been moved.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|.
    simulation: bool
        If true, do not execute MASS commands, but output the command that
        would be run to the log.

    Returns
    -------
    : dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|, updated the archive operations performed.

    """
    logger = logging.getLogger(__name__)
    logger.info('Moving files to new datestamp before appending new files.')
    available_files = var_dict['stored_data']['AVAILABLE']
    try:
        old_datestamp = list(available_files.keys())[0]
        files_to_move = available_files[old_datestamp]
    except IndexError:
        old_datestamp = None
        files_to_move = None

    mass_path = var_dict['mass_path']
    new_datestamp = var_dict['new_datestamp']
    mass_dest = os.path.join(mass_path,
                             DATA_PUBLICATION_STATUS_DICT['EMBARGOED'],
                             new_datestamp)
    mass_move(files_to_move, mass_dest, simulation=simulation,
              check_mass_location=True)
    mass_dir_to_delete = os.path.join(
        mass_path, DATA_PUBLICATION_STATUS_DICT['AVAILABLE'], old_datestamp)
    logger.info('Deleting old directory {0}'.format(mass_dir_to_delete))
    mass_rmdir(mass_dir_to_delete, simulation=simulation)

    mass_dir_superseded = os.path.join(
        mass_path, DATA_PUBLICATION_STATUS_DICT['SUPERSEDED'], old_datestamp)
    logger.info('Creating superseded directory with info file. \n'
                'Location: {mass_dir_superseded}\n'
                ''.format(mass_dir_superseded=mass_dir_superseded))
    log_temp_dir = tempfile.mkdtemp()
    log_fname = SUPERSEDED_INFO_FILE_STR.format(**var_dict)
    log_path = os.path.join(log_temp_dir, log_fname)
    _write_superseded_info_file(files_to_move, None, log_path)
    mass_put([log_path], mass_dir_superseded, simulation=simulation,
             check_mass_location=True)
    shutil.rmtree(log_temp_dir)


def x_move_files_for_prepending_and_appending_cmd__mutmut_88(var_dict, simulation=False):
    """
    If the state of the archive is such that we are prepending/
    appending the data to be archived to an existing dataset,
    the combined |output netCDF files| for this |MIP output variable|
    will be published with the new datestamp version. Before the new
    files are archived, the data being appended needs to be moved
    to the new datestamp version, and an info file written
    to the old version datestamp in the superseded directory to
    keep track of files that have been moved.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|.
    simulation: bool
        If true, do not execute MASS commands, but output the command that
        would be run to the log.

    Returns
    -------
    : dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|, updated the archive operations performed.

    """
    logger = logging.getLogger(__name__)
    logger.info('Moving files to new datestamp before appending new files.')
    available_files = var_dict['stored_data']['AVAILABLE']
    try:
        old_datestamp = list(available_files.keys())[0]
        files_to_move = available_files[old_datestamp]
    except IndexError:
        old_datestamp = None
        files_to_move = None

    mass_path = var_dict['mass_path']
    new_datestamp = var_dict['new_datestamp']
    mass_dest = os.path.join(mass_path,
                             DATA_PUBLICATION_STATUS_DICT['EMBARGOED'],
                             new_datestamp)
    mass_move(files_to_move, mass_dest, simulation=simulation,
              check_mass_location=True)
    mass_dir_to_delete = os.path.join(
        mass_path, DATA_PUBLICATION_STATUS_DICT['AVAILABLE'], old_datestamp)
    logger.info('Deleting old directory {0}'.format(mass_dir_to_delete))
    mass_rmdir(mass_dir_to_delete, simulation=simulation)

    mass_dir_superseded = os.path.join(
        mass_path, DATA_PUBLICATION_STATUS_DICT['SUPERSEDED'], old_datestamp)
    logger.info('Creating superseded directory with info file. \n'
                'Location: {mass_dir_superseded}\n'
                ''.format(mass_dir_superseded=mass_dir_superseded))
    log_temp_dir = tempfile.mkdtemp()
    log_fname = SUPERSEDED_INFO_FILE_STR.format(**var_dict)
    log_path = os.path.join(log_temp_dir, log_fname)
    _write_superseded_info_file(files_to_move, mass_dest, None)
    mass_put([log_path], mass_dir_superseded, simulation=simulation,
             check_mass_location=True)
    shutil.rmtree(log_temp_dir)


def x_move_files_for_prepending_and_appending_cmd__mutmut_89(var_dict, simulation=False):
    """
    If the state of the archive is such that we are prepending/
    appending the data to be archived to an existing dataset,
    the combined |output netCDF files| for this |MIP output variable|
    will be published with the new datestamp version. Before the new
    files are archived, the data being appended needs to be moved
    to the new datestamp version, and an info file written
    to the old version datestamp in the superseded directory to
    keep track of files that have been moved.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|.
    simulation: bool
        If true, do not execute MASS commands, but output the command that
        would be run to the log.

    Returns
    -------
    : dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|, updated the archive operations performed.

    """
    logger = logging.getLogger(__name__)
    logger.info('Moving files to new datestamp before appending new files.')
    available_files = var_dict['stored_data']['AVAILABLE']
    try:
        old_datestamp = list(available_files.keys())[0]
        files_to_move = available_files[old_datestamp]
    except IndexError:
        old_datestamp = None
        files_to_move = None

    mass_path = var_dict['mass_path']
    new_datestamp = var_dict['new_datestamp']
    mass_dest = os.path.join(mass_path,
                             DATA_PUBLICATION_STATUS_DICT['EMBARGOED'],
                             new_datestamp)
    mass_move(files_to_move, mass_dest, simulation=simulation,
              check_mass_location=True)
    mass_dir_to_delete = os.path.join(
        mass_path, DATA_PUBLICATION_STATUS_DICT['AVAILABLE'], old_datestamp)
    logger.info('Deleting old directory {0}'.format(mass_dir_to_delete))
    mass_rmdir(mass_dir_to_delete, simulation=simulation)

    mass_dir_superseded = os.path.join(
        mass_path, DATA_PUBLICATION_STATUS_DICT['SUPERSEDED'], old_datestamp)
    logger.info('Creating superseded directory with info file. \n'
                'Location: {mass_dir_superseded}\n'
                ''.format(mass_dir_superseded=mass_dir_superseded))
    log_temp_dir = tempfile.mkdtemp()
    log_fname = SUPERSEDED_INFO_FILE_STR.format(**var_dict)
    log_path = os.path.join(log_temp_dir, log_fname)
    _write_superseded_info_file(mass_dest, log_path)
    mass_put([log_path], mass_dir_superseded, simulation=simulation,
             check_mass_location=True)
    shutil.rmtree(log_temp_dir)


def x_move_files_for_prepending_and_appending_cmd__mutmut_90(var_dict, simulation=False):
    """
    If the state of the archive is such that we are prepending/
    appending the data to be archived to an existing dataset,
    the combined |output netCDF files| for this |MIP output variable|
    will be published with the new datestamp version. Before the new
    files are archived, the data being appended needs to be moved
    to the new datestamp version, and an info file written
    to the old version datestamp in the superseded directory to
    keep track of files that have been moved.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|.
    simulation: bool
        If true, do not execute MASS commands, but output the command that
        would be run to the log.

    Returns
    -------
    : dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|, updated the archive operations performed.

    """
    logger = logging.getLogger(__name__)
    logger.info('Moving files to new datestamp before appending new files.')
    available_files = var_dict['stored_data']['AVAILABLE']
    try:
        old_datestamp = list(available_files.keys())[0]
        files_to_move = available_files[old_datestamp]
    except IndexError:
        old_datestamp = None
        files_to_move = None

    mass_path = var_dict['mass_path']
    new_datestamp = var_dict['new_datestamp']
    mass_dest = os.path.join(mass_path,
                             DATA_PUBLICATION_STATUS_DICT['EMBARGOED'],
                             new_datestamp)
    mass_move(files_to_move, mass_dest, simulation=simulation,
              check_mass_location=True)
    mass_dir_to_delete = os.path.join(
        mass_path, DATA_PUBLICATION_STATUS_DICT['AVAILABLE'], old_datestamp)
    logger.info('Deleting old directory {0}'.format(mass_dir_to_delete))
    mass_rmdir(mass_dir_to_delete, simulation=simulation)

    mass_dir_superseded = os.path.join(
        mass_path, DATA_PUBLICATION_STATUS_DICT['SUPERSEDED'], old_datestamp)
    logger.info('Creating superseded directory with info file. \n'
                'Location: {mass_dir_superseded}\n'
                ''.format(mass_dir_superseded=mass_dir_superseded))
    log_temp_dir = tempfile.mkdtemp()
    log_fname = SUPERSEDED_INFO_FILE_STR.format(**var_dict)
    log_path = os.path.join(log_temp_dir, log_fname)
    _write_superseded_info_file(files_to_move, log_path)
    mass_put([log_path], mass_dir_superseded, simulation=simulation,
             check_mass_location=True)
    shutil.rmtree(log_temp_dir)


def x_move_files_for_prepending_and_appending_cmd__mutmut_91(var_dict, simulation=False):
    """
    If the state of the archive is such that we are prepending/
    appending the data to be archived to an existing dataset,
    the combined |output netCDF files| for this |MIP output variable|
    will be published with the new datestamp version. Before the new
    files are archived, the data being appended needs to be moved
    to the new datestamp version, and an info file written
    to the old version datestamp in the superseded directory to
    keep track of files that have been moved.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|.
    simulation: bool
        If true, do not execute MASS commands, but output the command that
        would be run to the log.

    Returns
    -------
    : dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|, updated the archive operations performed.

    """
    logger = logging.getLogger(__name__)
    logger.info('Moving files to new datestamp before appending new files.')
    available_files = var_dict['stored_data']['AVAILABLE']
    try:
        old_datestamp = list(available_files.keys())[0]
        files_to_move = available_files[old_datestamp]
    except IndexError:
        old_datestamp = None
        files_to_move = None

    mass_path = var_dict['mass_path']
    new_datestamp = var_dict['new_datestamp']
    mass_dest = os.path.join(mass_path,
                             DATA_PUBLICATION_STATUS_DICT['EMBARGOED'],
                             new_datestamp)
    mass_move(files_to_move, mass_dest, simulation=simulation,
              check_mass_location=True)
    mass_dir_to_delete = os.path.join(
        mass_path, DATA_PUBLICATION_STATUS_DICT['AVAILABLE'], old_datestamp)
    logger.info('Deleting old directory {0}'.format(mass_dir_to_delete))
    mass_rmdir(mass_dir_to_delete, simulation=simulation)

    mass_dir_superseded = os.path.join(
        mass_path, DATA_PUBLICATION_STATUS_DICT['SUPERSEDED'], old_datestamp)
    logger.info('Creating superseded directory with info file. \n'
                'Location: {mass_dir_superseded}\n'
                ''.format(mass_dir_superseded=mass_dir_superseded))
    log_temp_dir = tempfile.mkdtemp()
    log_fname = SUPERSEDED_INFO_FILE_STR.format(**var_dict)
    log_path = os.path.join(log_temp_dir, log_fname)
    _write_superseded_info_file(files_to_move, mass_dest, )
    mass_put([log_path], mass_dir_superseded, simulation=simulation,
             check_mass_location=True)
    shutil.rmtree(log_temp_dir)


def x_move_files_for_prepending_and_appending_cmd__mutmut_92(var_dict, simulation=False):
    """
    If the state of the archive is such that we are prepending/
    appending the data to be archived to an existing dataset,
    the combined |output netCDF files| for this |MIP output variable|
    will be published with the new datestamp version. Before the new
    files are archived, the data being appended needs to be moved
    to the new datestamp version, and an info file written
    to the old version datestamp in the superseded directory to
    keep track of files that have been moved.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|.
    simulation: bool
        If true, do not execute MASS commands, but output the command that
        would be run to the log.

    Returns
    -------
    : dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|, updated the archive operations performed.

    """
    logger = logging.getLogger(__name__)
    logger.info('Moving files to new datestamp before appending new files.')
    available_files = var_dict['stored_data']['AVAILABLE']
    try:
        old_datestamp = list(available_files.keys())[0]
        files_to_move = available_files[old_datestamp]
    except IndexError:
        old_datestamp = None
        files_to_move = None

    mass_path = var_dict['mass_path']
    new_datestamp = var_dict['new_datestamp']
    mass_dest = os.path.join(mass_path,
                             DATA_PUBLICATION_STATUS_DICT['EMBARGOED'],
                             new_datestamp)
    mass_move(files_to_move, mass_dest, simulation=simulation,
              check_mass_location=True)
    mass_dir_to_delete = os.path.join(
        mass_path, DATA_PUBLICATION_STATUS_DICT['AVAILABLE'], old_datestamp)
    logger.info('Deleting old directory {0}'.format(mass_dir_to_delete))
    mass_rmdir(mass_dir_to_delete, simulation=simulation)

    mass_dir_superseded = os.path.join(
        mass_path, DATA_PUBLICATION_STATUS_DICT['SUPERSEDED'], old_datestamp)
    logger.info('Creating superseded directory with info file. \n'
                'Location: {mass_dir_superseded}\n'
                ''.format(mass_dir_superseded=mass_dir_superseded))
    log_temp_dir = tempfile.mkdtemp()
    log_fname = SUPERSEDED_INFO_FILE_STR.format(**var_dict)
    log_path = os.path.join(log_temp_dir, log_fname)
    _write_superseded_info_file(files_to_move, mass_dest, log_path)
    mass_put(None, mass_dir_superseded, simulation=simulation,
             check_mass_location=True)
    shutil.rmtree(log_temp_dir)


def x_move_files_for_prepending_and_appending_cmd__mutmut_93(var_dict, simulation=False):
    """
    If the state of the archive is such that we are prepending/
    appending the data to be archived to an existing dataset,
    the combined |output netCDF files| for this |MIP output variable|
    will be published with the new datestamp version. Before the new
    files are archived, the data being appended needs to be moved
    to the new datestamp version, and an info file written
    to the old version datestamp in the superseded directory to
    keep track of files that have been moved.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|.
    simulation: bool
        If true, do not execute MASS commands, but output the command that
        would be run to the log.

    Returns
    -------
    : dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|, updated the archive operations performed.

    """
    logger = logging.getLogger(__name__)
    logger.info('Moving files to new datestamp before appending new files.')
    available_files = var_dict['stored_data']['AVAILABLE']
    try:
        old_datestamp = list(available_files.keys())[0]
        files_to_move = available_files[old_datestamp]
    except IndexError:
        old_datestamp = None
        files_to_move = None

    mass_path = var_dict['mass_path']
    new_datestamp = var_dict['new_datestamp']
    mass_dest = os.path.join(mass_path,
                             DATA_PUBLICATION_STATUS_DICT['EMBARGOED'],
                             new_datestamp)
    mass_move(files_to_move, mass_dest, simulation=simulation,
              check_mass_location=True)
    mass_dir_to_delete = os.path.join(
        mass_path, DATA_PUBLICATION_STATUS_DICT['AVAILABLE'], old_datestamp)
    logger.info('Deleting old directory {0}'.format(mass_dir_to_delete))
    mass_rmdir(mass_dir_to_delete, simulation=simulation)

    mass_dir_superseded = os.path.join(
        mass_path, DATA_PUBLICATION_STATUS_DICT['SUPERSEDED'], old_datestamp)
    logger.info('Creating superseded directory with info file. \n'
                'Location: {mass_dir_superseded}\n'
                ''.format(mass_dir_superseded=mass_dir_superseded))
    log_temp_dir = tempfile.mkdtemp()
    log_fname = SUPERSEDED_INFO_FILE_STR.format(**var_dict)
    log_path = os.path.join(log_temp_dir, log_fname)
    _write_superseded_info_file(files_to_move, mass_dest, log_path)
    mass_put([log_path], None, simulation=simulation,
             check_mass_location=True)
    shutil.rmtree(log_temp_dir)


def x_move_files_for_prepending_and_appending_cmd__mutmut_94(var_dict, simulation=False):
    """
    If the state of the archive is such that we are prepending/
    appending the data to be archived to an existing dataset,
    the combined |output netCDF files| for this |MIP output variable|
    will be published with the new datestamp version. Before the new
    files are archived, the data being appended needs to be moved
    to the new datestamp version, and an info file written
    to the old version datestamp in the superseded directory to
    keep track of files that have been moved.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|.
    simulation: bool
        If true, do not execute MASS commands, but output the command that
        would be run to the log.

    Returns
    -------
    : dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|, updated the archive operations performed.

    """
    logger = logging.getLogger(__name__)
    logger.info('Moving files to new datestamp before appending new files.')
    available_files = var_dict['stored_data']['AVAILABLE']
    try:
        old_datestamp = list(available_files.keys())[0]
        files_to_move = available_files[old_datestamp]
    except IndexError:
        old_datestamp = None
        files_to_move = None

    mass_path = var_dict['mass_path']
    new_datestamp = var_dict['new_datestamp']
    mass_dest = os.path.join(mass_path,
                             DATA_PUBLICATION_STATUS_DICT['EMBARGOED'],
                             new_datestamp)
    mass_move(files_to_move, mass_dest, simulation=simulation,
              check_mass_location=True)
    mass_dir_to_delete = os.path.join(
        mass_path, DATA_PUBLICATION_STATUS_DICT['AVAILABLE'], old_datestamp)
    logger.info('Deleting old directory {0}'.format(mass_dir_to_delete))
    mass_rmdir(mass_dir_to_delete, simulation=simulation)

    mass_dir_superseded = os.path.join(
        mass_path, DATA_PUBLICATION_STATUS_DICT['SUPERSEDED'], old_datestamp)
    logger.info('Creating superseded directory with info file. \n'
                'Location: {mass_dir_superseded}\n'
                ''.format(mass_dir_superseded=mass_dir_superseded))
    log_temp_dir = tempfile.mkdtemp()
    log_fname = SUPERSEDED_INFO_FILE_STR.format(**var_dict)
    log_path = os.path.join(log_temp_dir, log_fname)
    _write_superseded_info_file(files_to_move, mass_dest, log_path)
    mass_put([log_path], mass_dir_superseded, simulation=None,
             check_mass_location=True)
    shutil.rmtree(log_temp_dir)


def x_move_files_for_prepending_and_appending_cmd__mutmut_95(var_dict, simulation=False):
    """
    If the state of the archive is such that we are prepending/
    appending the data to be archived to an existing dataset,
    the combined |output netCDF files| for this |MIP output variable|
    will be published with the new datestamp version. Before the new
    files are archived, the data being appended needs to be moved
    to the new datestamp version, and an info file written
    to the old version datestamp in the superseded directory to
    keep track of files that have been moved.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|.
    simulation: bool
        If true, do not execute MASS commands, but output the command that
        would be run to the log.

    Returns
    -------
    : dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|, updated the archive operations performed.

    """
    logger = logging.getLogger(__name__)
    logger.info('Moving files to new datestamp before appending new files.')
    available_files = var_dict['stored_data']['AVAILABLE']
    try:
        old_datestamp = list(available_files.keys())[0]
        files_to_move = available_files[old_datestamp]
    except IndexError:
        old_datestamp = None
        files_to_move = None

    mass_path = var_dict['mass_path']
    new_datestamp = var_dict['new_datestamp']
    mass_dest = os.path.join(mass_path,
                             DATA_PUBLICATION_STATUS_DICT['EMBARGOED'],
                             new_datestamp)
    mass_move(files_to_move, mass_dest, simulation=simulation,
              check_mass_location=True)
    mass_dir_to_delete = os.path.join(
        mass_path, DATA_PUBLICATION_STATUS_DICT['AVAILABLE'], old_datestamp)
    logger.info('Deleting old directory {0}'.format(mass_dir_to_delete))
    mass_rmdir(mass_dir_to_delete, simulation=simulation)

    mass_dir_superseded = os.path.join(
        mass_path, DATA_PUBLICATION_STATUS_DICT['SUPERSEDED'], old_datestamp)
    logger.info('Creating superseded directory with info file. \n'
                'Location: {mass_dir_superseded}\n'
                ''.format(mass_dir_superseded=mass_dir_superseded))
    log_temp_dir = tempfile.mkdtemp()
    log_fname = SUPERSEDED_INFO_FILE_STR.format(**var_dict)
    log_path = os.path.join(log_temp_dir, log_fname)
    _write_superseded_info_file(files_to_move, mass_dest, log_path)
    mass_put([log_path], mass_dir_superseded, simulation=simulation,
             check_mass_location=None)
    shutil.rmtree(log_temp_dir)


def x_move_files_for_prepending_and_appending_cmd__mutmut_96(var_dict, simulation=False):
    """
    If the state of the archive is such that we are prepending/
    appending the data to be archived to an existing dataset,
    the combined |output netCDF files| for this |MIP output variable|
    will be published with the new datestamp version. Before the new
    files are archived, the data being appended needs to be moved
    to the new datestamp version, and an info file written
    to the old version datestamp in the superseded directory to
    keep track of files that have been moved.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|.
    simulation: bool
        If true, do not execute MASS commands, but output the command that
        would be run to the log.

    Returns
    -------
    : dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|, updated the archive operations performed.

    """
    logger = logging.getLogger(__name__)
    logger.info('Moving files to new datestamp before appending new files.')
    available_files = var_dict['stored_data']['AVAILABLE']
    try:
        old_datestamp = list(available_files.keys())[0]
        files_to_move = available_files[old_datestamp]
    except IndexError:
        old_datestamp = None
        files_to_move = None

    mass_path = var_dict['mass_path']
    new_datestamp = var_dict['new_datestamp']
    mass_dest = os.path.join(mass_path,
                             DATA_PUBLICATION_STATUS_DICT['EMBARGOED'],
                             new_datestamp)
    mass_move(files_to_move, mass_dest, simulation=simulation,
              check_mass_location=True)
    mass_dir_to_delete = os.path.join(
        mass_path, DATA_PUBLICATION_STATUS_DICT['AVAILABLE'], old_datestamp)
    logger.info('Deleting old directory {0}'.format(mass_dir_to_delete))
    mass_rmdir(mass_dir_to_delete, simulation=simulation)

    mass_dir_superseded = os.path.join(
        mass_path, DATA_PUBLICATION_STATUS_DICT['SUPERSEDED'], old_datestamp)
    logger.info('Creating superseded directory with info file. \n'
                'Location: {mass_dir_superseded}\n'
                ''.format(mass_dir_superseded=mass_dir_superseded))
    log_temp_dir = tempfile.mkdtemp()
    log_fname = SUPERSEDED_INFO_FILE_STR.format(**var_dict)
    log_path = os.path.join(log_temp_dir, log_fname)
    _write_superseded_info_file(files_to_move, mass_dest, log_path)
    mass_put(mass_dir_superseded, simulation=simulation,
             check_mass_location=True)
    shutil.rmtree(log_temp_dir)


def x_move_files_for_prepending_and_appending_cmd__mutmut_97(var_dict, simulation=False):
    """
    If the state of the archive is such that we are prepending/
    appending the data to be archived to an existing dataset,
    the combined |output netCDF files| for this |MIP output variable|
    will be published with the new datestamp version. Before the new
    files are archived, the data being appended needs to be moved
    to the new datestamp version, and an info file written
    to the old version datestamp in the superseded directory to
    keep track of files that have been moved.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|.
    simulation: bool
        If true, do not execute MASS commands, but output the command that
        would be run to the log.

    Returns
    -------
    : dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|, updated the archive operations performed.

    """
    logger = logging.getLogger(__name__)
    logger.info('Moving files to new datestamp before appending new files.')
    available_files = var_dict['stored_data']['AVAILABLE']
    try:
        old_datestamp = list(available_files.keys())[0]
        files_to_move = available_files[old_datestamp]
    except IndexError:
        old_datestamp = None
        files_to_move = None

    mass_path = var_dict['mass_path']
    new_datestamp = var_dict['new_datestamp']
    mass_dest = os.path.join(mass_path,
                             DATA_PUBLICATION_STATUS_DICT['EMBARGOED'],
                             new_datestamp)
    mass_move(files_to_move, mass_dest, simulation=simulation,
              check_mass_location=True)
    mass_dir_to_delete = os.path.join(
        mass_path, DATA_PUBLICATION_STATUS_DICT['AVAILABLE'], old_datestamp)
    logger.info('Deleting old directory {0}'.format(mass_dir_to_delete))
    mass_rmdir(mass_dir_to_delete, simulation=simulation)

    mass_dir_superseded = os.path.join(
        mass_path, DATA_PUBLICATION_STATUS_DICT['SUPERSEDED'], old_datestamp)
    logger.info('Creating superseded directory with info file. \n'
                'Location: {mass_dir_superseded}\n'
                ''.format(mass_dir_superseded=mass_dir_superseded))
    log_temp_dir = tempfile.mkdtemp()
    log_fname = SUPERSEDED_INFO_FILE_STR.format(**var_dict)
    log_path = os.path.join(log_temp_dir, log_fname)
    _write_superseded_info_file(files_to_move, mass_dest, log_path)
    mass_put([log_path], simulation=simulation,
             check_mass_location=True)
    shutil.rmtree(log_temp_dir)


def x_move_files_for_prepending_and_appending_cmd__mutmut_98(var_dict, simulation=False):
    """
    If the state of the archive is such that we are prepending/
    appending the data to be archived to an existing dataset,
    the combined |output netCDF files| for this |MIP output variable|
    will be published with the new datestamp version. Before the new
    files are archived, the data being appended needs to be moved
    to the new datestamp version, and an info file written
    to the old version datestamp in the superseded directory to
    keep track of files that have been moved.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|.
    simulation: bool
        If true, do not execute MASS commands, but output the command that
        would be run to the log.

    Returns
    -------
    : dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|, updated the archive operations performed.

    """
    logger = logging.getLogger(__name__)
    logger.info('Moving files to new datestamp before appending new files.')
    available_files = var_dict['stored_data']['AVAILABLE']
    try:
        old_datestamp = list(available_files.keys())[0]
        files_to_move = available_files[old_datestamp]
    except IndexError:
        old_datestamp = None
        files_to_move = None

    mass_path = var_dict['mass_path']
    new_datestamp = var_dict['new_datestamp']
    mass_dest = os.path.join(mass_path,
                             DATA_PUBLICATION_STATUS_DICT['EMBARGOED'],
                             new_datestamp)
    mass_move(files_to_move, mass_dest, simulation=simulation,
              check_mass_location=True)
    mass_dir_to_delete = os.path.join(
        mass_path, DATA_PUBLICATION_STATUS_DICT['AVAILABLE'], old_datestamp)
    logger.info('Deleting old directory {0}'.format(mass_dir_to_delete))
    mass_rmdir(mass_dir_to_delete, simulation=simulation)

    mass_dir_superseded = os.path.join(
        mass_path, DATA_PUBLICATION_STATUS_DICT['SUPERSEDED'], old_datestamp)
    logger.info('Creating superseded directory with info file. \n'
                'Location: {mass_dir_superseded}\n'
                ''.format(mass_dir_superseded=mass_dir_superseded))
    log_temp_dir = tempfile.mkdtemp()
    log_fname = SUPERSEDED_INFO_FILE_STR.format(**var_dict)
    log_path = os.path.join(log_temp_dir, log_fname)
    _write_superseded_info_file(files_to_move, mass_dest, log_path)
    mass_put([log_path], mass_dir_superseded, check_mass_location=True)
    shutil.rmtree(log_temp_dir)


def x_move_files_for_prepending_and_appending_cmd__mutmut_99(var_dict, simulation=False):
    """
    If the state of the archive is such that we are prepending/
    appending the data to be archived to an existing dataset,
    the combined |output netCDF files| for this |MIP output variable|
    will be published with the new datestamp version. Before the new
    files are archived, the data being appended needs to be moved
    to the new datestamp version, and an info file written
    to the old version datestamp in the superseded directory to
    keep track of files that have been moved.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|.
    simulation: bool
        If true, do not execute MASS commands, but output the command that
        would be run to the log.

    Returns
    -------
    : dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|, updated the archive operations performed.

    """
    logger = logging.getLogger(__name__)
    logger.info('Moving files to new datestamp before appending new files.')
    available_files = var_dict['stored_data']['AVAILABLE']
    try:
        old_datestamp = list(available_files.keys())[0]
        files_to_move = available_files[old_datestamp]
    except IndexError:
        old_datestamp = None
        files_to_move = None

    mass_path = var_dict['mass_path']
    new_datestamp = var_dict['new_datestamp']
    mass_dest = os.path.join(mass_path,
                             DATA_PUBLICATION_STATUS_DICT['EMBARGOED'],
                             new_datestamp)
    mass_move(files_to_move, mass_dest, simulation=simulation,
              check_mass_location=True)
    mass_dir_to_delete = os.path.join(
        mass_path, DATA_PUBLICATION_STATUS_DICT['AVAILABLE'], old_datestamp)
    logger.info('Deleting old directory {0}'.format(mass_dir_to_delete))
    mass_rmdir(mass_dir_to_delete, simulation=simulation)

    mass_dir_superseded = os.path.join(
        mass_path, DATA_PUBLICATION_STATUS_DICT['SUPERSEDED'], old_datestamp)
    logger.info('Creating superseded directory with info file. \n'
                'Location: {mass_dir_superseded}\n'
                ''.format(mass_dir_superseded=mass_dir_superseded))
    log_temp_dir = tempfile.mkdtemp()
    log_fname = SUPERSEDED_INFO_FILE_STR.format(**var_dict)
    log_path = os.path.join(log_temp_dir, log_fname)
    _write_superseded_info_file(files_to_move, mass_dest, log_path)
    mass_put([log_path], mass_dir_superseded, simulation=simulation,
             )
    shutil.rmtree(log_temp_dir)


def x_move_files_for_prepending_and_appending_cmd__mutmut_100(var_dict, simulation=False):
    """
    If the state of the archive is such that we are prepending/
    appending the data to be archived to an existing dataset,
    the combined |output netCDF files| for this |MIP output variable|
    will be published with the new datestamp version. Before the new
    files are archived, the data being appended needs to be moved
    to the new datestamp version, and an info file written
    to the old version datestamp in the superseded directory to
    keep track of files that have been moved.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|.
    simulation: bool
        If true, do not execute MASS commands, but output the command that
        would be run to the log.

    Returns
    -------
    : dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|, updated the archive operations performed.

    """
    logger = logging.getLogger(__name__)
    logger.info('Moving files to new datestamp before appending new files.')
    available_files = var_dict['stored_data']['AVAILABLE']
    try:
        old_datestamp = list(available_files.keys())[0]
        files_to_move = available_files[old_datestamp]
    except IndexError:
        old_datestamp = None
        files_to_move = None

    mass_path = var_dict['mass_path']
    new_datestamp = var_dict['new_datestamp']
    mass_dest = os.path.join(mass_path,
                             DATA_PUBLICATION_STATUS_DICT['EMBARGOED'],
                             new_datestamp)
    mass_move(files_to_move, mass_dest, simulation=simulation,
              check_mass_location=True)
    mass_dir_to_delete = os.path.join(
        mass_path, DATA_PUBLICATION_STATUS_DICT['AVAILABLE'], old_datestamp)
    logger.info('Deleting old directory {0}'.format(mass_dir_to_delete))
    mass_rmdir(mass_dir_to_delete, simulation=simulation)

    mass_dir_superseded = os.path.join(
        mass_path, DATA_PUBLICATION_STATUS_DICT['SUPERSEDED'], old_datestamp)
    logger.info('Creating superseded directory with info file. \n'
                'Location: {mass_dir_superseded}\n'
                ''.format(mass_dir_superseded=mass_dir_superseded))
    log_temp_dir = tempfile.mkdtemp()
    log_fname = SUPERSEDED_INFO_FILE_STR.format(**var_dict)
    log_path = os.path.join(log_temp_dir, log_fname)
    _write_superseded_info_file(files_to_move, mass_dest, log_path)
    mass_put([log_path], mass_dir_superseded, simulation=simulation,
             check_mass_location=False)
    shutil.rmtree(log_temp_dir)


def x_move_files_for_prepending_and_appending_cmd__mutmut_101(var_dict, simulation=False):
    """
    If the state of the archive is such that we are prepending/
    appending the data to be archived to an existing dataset,
    the combined |output netCDF files| for this |MIP output variable|
    will be published with the new datestamp version. Before the new
    files are archived, the data being appended needs to be moved
    to the new datestamp version, and an info file written
    to the old version datestamp in the superseded directory to
    keep track of files that have been moved.

    Parameters
    ----------
    var_dict: dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|.
    simulation: bool
        If true, do not execute MASS commands, but output the command that
        would be run to the log.

    Returns
    -------
    : dict
        A dictionary containing all the  information specific to
        this | MIP output variable| required to archive the relevant
        |output netCDF files|, updated the archive operations performed.

    """
    logger = logging.getLogger(__name__)
    logger.info('Moving files to new datestamp before appending new files.')
    available_files = var_dict['stored_data']['AVAILABLE']
    try:
        old_datestamp = list(available_files.keys())[0]
        files_to_move = available_files[old_datestamp]
    except IndexError:
        old_datestamp = None
        files_to_move = None

    mass_path = var_dict['mass_path']
    new_datestamp = var_dict['new_datestamp']
    mass_dest = os.path.join(mass_path,
                             DATA_PUBLICATION_STATUS_DICT['EMBARGOED'],
                             new_datestamp)
    mass_move(files_to_move, mass_dest, simulation=simulation,
              check_mass_location=True)
    mass_dir_to_delete = os.path.join(
        mass_path, DATA_PUBLICATION_STATUS_DICT['AVAILABLE'], old_datestamp)
    logger.info('Deleting old directory {0}'.format(mass_dir_to_delete))
    mass_rmdir(mass_dir_to_delete, simulation=simulation)

    mass_dir_superseded = os.path.join(
        mass_path, DATA_PUBLICATION_STATUS_DICT['SUPERSEDED'], old_datestamp)
    logger.info('Creating superseded directory with info file. \n'
                'Location: {mass_dir_superseded}\n'
                ''.format(mass_dir_superseded=mass_dir_superseded))
    log_temp_dir = tempfile.mkdtemp()
    log_fname = SUPERSEDED_INFO_FILE_STR.format(**var_dict)
    log_path = os.path.join(log_temp_dir, log_fname)
    _write_superseded_info_file(files_to_move, mass_dest, log_path)
    mass_put([log_path], mass_dir_superseded, simulation=simulation,
             check_mass_location=True)
    shutil.rmtree(None)

x_move_files_for_prepending_and_appending_cmd__mutmut_mutants : ClassVar[MutantDict] = {
'x_move_files_for_prepending_and_appending_cmd__mutmut_1': x_move_files_for_prepending_and_appending_cmd__mutmut_1, 
    'x_move_files_for_prepending_and_appending_cmd__mutmut_2': x_move_files_for_prepending_and_appending_cmd__mutmut_2, 
    'x_move_files_for_prepending_and_appending_cmd__mutmut_3': x_move_files_for_prepending_and_appending_cmd__mutmut_3, 
    'x_move_files_for_prepending_and_appending_cmd__mutmut_4': x_move_files_for_prepending_and_appending_cmd__mutmut_4, 
    'x_move_files_for_prepending_and_appending_cmd__mutmut_5': x_move_files_for_prepending_and_appending_cmd__mutmut_5, 
    'x_move_files_for_prepending_and_appending_cmd__mutmut_6': x_move_files_for_prepending_and_appending_cmd__mutmut_6, 
    'x_move_files_for_prepending_and_appending_cmd__mutmut_7': x_move_files_for_prepending_and_appending_cmd__mutmut_7, 
    'x_move_files_for_prepending_and_appending_cmd__mutmut_8': x_move_files_for_prepending_and_appending_cmd__mutmut_8, 
    'x_move_files_for_prepending_and_appending_cmd__mutmut_9': x_move_files_for_prepending_and_appending_cmd__mutmut_9, 
    'x_move_files_for_prepending_and_appending_cmd__mutmut_10': x_move_files_for_prepending_and_appending_cmd__mutmut_10, 
    'x_move_files_for_prepending_and_appending_cmd__mutmut_11': x_move_files_for_prepending_and_appending_cmd__mutmut_11, 
    'x_move_files_for_prepending_and_appending_cmd__mutmut_12': x_move_files_for_prepending_and_appending_cmd__mutmut_12, 
    'x_move_files_for_prepending_and_appending_cmd__mutmut_13': x_move_files_for_prepending_and_appending_cmd__mutmut_13, 
    'x_move_files_for_prepending_and_appending_cmd__mutmut_14': x_move_files_for_prepending_and_appending_cmd__mutmut_14, 
    'x_move_files_for_prepending_and_appending_cmd__mutmut_15': x_move_files_for_prepending_and_appending_cmd__mutmut_15, 
    'x_move_files_for_prepending_and_appending_cmd__mutmut_16': x_move_files_for_prepending_and_appending_cmd__mutmut_16, 
    'x_move_files_for_prepending_and_appending_cmd__mutmut_17': x_move_files_for_prepending_and_appending_cmd__mutmut_17, 
    'x_move_files_for_prepending_and_appending_cmd__mutmut_18': x_move_files_for_prepending_and_appending_cmd__mutmut_18, 
    'x_move_files_for_prepending_and_appending_cmd__mutmut_19': x_move_files_for_prepending_and_appending_cmd__mutmut_19, 
    'x_move_files_for_prepending_and_appending_cmd__mutmut_20': x_move_files_for_prepending_and_appending_cmd__mutmut_20, 
    'x_move_files_for_prepending_and_appending_cmd__mutmut_21': x_move_files_for_prepending_and_appending_cmd__mutmut_21, 
    'x_move_files_for_prepending_and_appending_cmd__mutmut_22': x_move_files_for_prepending_and_appending_cmd__mutmut_22, 
    'x_move_files_for_prepending_and_appending_cmd__mutmut_23': x_move_files_for_prepending_and_appending_cmd__mutmut_23, 
    'x_move_files_for_prepending_and_appending_cmd__mutmut_24': x_move_files_for_prepending_and_appending_cmd__mutmut_24, 
    'x_move_files_for_prepending_and_appending_cmd__mutmut_25': x_move_files_for_prepending_and_appending_cmd__mutmut_25, 
    'x_move_files_for_prepending_and_appending_cmd__mutmut_26': x_move_files_for_prepending_and_appending_cmd__mutmut_26, 
    'x_move_files_for_prepending_and_appending_cmd__mutmut_27': x_move_files_for_prepending_and_appending_cmd__mutmut_27, 
    'x_move_files_for_prepending_and_appending_cmd__mutmut_28': x_move_files_for_prepending_and_appending_cmd__mutmut_28, 
    'x_move_files_for_prepending_and_appending_cmd__mutmut_29': x_move_files_for_prepending_and_appending_cmd__mutmut_29, 
    'x_move_files_for_prepending_and_appending_cmd__mutmut_30': x_move_files_for_prepending_and_appending_cmd__mutmut_30, 
    'x_move_files_for_prepending_and_appending_cmd__mutmut_31': x_move_files_for_prepending_and_appending_cmd__mutmut_31, 
    'x_move_files_for_prepending_and_appending_cmd__mutmut_32': x_move_files_for_prepending_and_appending_cmd__mutmut_32, 
    'x_move_files_for_prepending_and_appending_cmd__mutmut_33': x_move_files_for_prepending_and_appending_cmd__mutmut_33, 
    'x_move_files_for_prepending_and_appending_cmd__mutmut_34': x_move_files_for_prepending_and_appending_cmd__mutmut_34, 
    'x_move_files_for_prepending_and_appending_cmd__mutmut_35': x_move_files_for_prepending_and_appending_cmd__mutmut_35, 
    'x_move_files_for_prepending_and_appending_cmd__mutmut_36': x_move_files_for_prepending_and_appending_cmd__mutmut_36, 
    'x_move_files_for_prepending_and_appending_cmd__mutmut_37': x_move_files_for_prepending_and_appending_cmd__mutmut_37, 
    'x_move_files_for_prepending_and_appending_cmd__mutmut_38': x_move_files_for_prepending_and_appending_cmd__mutmut_38, 
    'x_move_files_for_prepending_and_appending_cmd__mutmut_39': x_move_files_for_prepending_and_appending_cmd__mutmut_39, 
    'x_move_files_for_prepending_and_appending_cmd__mutmut_40': x_move_files_for_prepending_and_appending_cmd__mutmut_40, 
    'x_move_files_for_prepending_and_appending_cmd__mutmut_41': x_move_files_for_prepending_and_appending_cmd__mutmut_41, 
    'x_move_files_for_prepending_and_appending_cmd__mutmut_42': x_move_files_for_prepending_and_appending_cmd__mutmut_42, 
    'x_move_files_for_prepending_and_appending_cmd__mutmut_43': x_move_files_for_prepending_and_appending_cmd__mutmut_43, 
    'x_move_files_for_prepending_and_appending_cmd__mutmut_44': x_move_files_for_prepending_and_appending_cmd__mutmut_44, 
    'x_move_files_for_prepending_and_appending_cmd__mutmut_45': x_move_files_for_prepending_and_appending_cmd__mutmut_45, 
    'x_move_files_for_prepending_and_appending_cmd__mutmut_46': x_move_files_for_prepending_and_appending_cmd__mutmut_46, 
    'x_move_files_for_prepending_and_appending_cmd__mutmut_47': x_move_files_for_prepending_and_appending_cmd__mutmut_47, 
    'x_move_files_for_prepending_and_appending_cmd__mutmut_48': x_move_files_for_prepending_and_appending_cmd__mutmut_48, 
    'x_move_files_for_prepending_and_appending_cmd__mutmut_49': x_move_files_for_prepending_and_appending_cmd__mutmut_49, 
    'x_move_files_for_prepending_and_appending_cmd__mutmut_50': x_move_files_for_prepending_and_appending_cmd__mutmut_50, 
    'x_move_files_for_prepending_and_appending_cmd__mutmut_51': x_move_files_for_prepending_and_appending_cmd__mutmut_51, 
    'x_move_files_for_prepending_and_appending_cmd__mutmut_52': x_move_files_for_prepending_and_appending_cmd__mutmut_52, 
    'x_move_files_for_prepending_and_appending_cmd__mutmut_53': x_move_files_for_prepending_and_appending_cmd__mutmut_53, 
    'x_move_files_for_prepending_and_appending_cmd__mutmut_54': x_move_files_for_prepending_and_appending_cmd__mutmut_54, 
    'x_move_files_for_prepending_and_appending_cmd__mutmut_55': x_move_files_for_prepending_and_appending_cmd__mutmut_55, 
    'x_move_files_for_prepending_and_appending_cmd__mutmut_56': x_move_files_for_prepending_and_appending_cmd__mutmut_56, 
    'x_move_files_for_prepending_and_appending_cmd__mutmut_57': x_move_files_for_prepending_and_appending_cmd__mutmut_57, 
    'x_move_files_for_prepending_and_appending_cmd__mutmut_58': x_move_files_for_prepending_and_appending_cmd__mutmut_58, 
    'x_move_files_for_prepending_and_appending_cmd__mutmut_59': x_move_files_for_prepending_and_appending_cmd__mutmut_59, 
    'x_move_files_for_prepending_and_appending_cmd__mutmut_60': x_move_files_for_prepending_and_appending_cmd__mutmut_60, 
    'x_move_files_for_prepending_and_appending_cmd__mutmut_61': x_move_files_for_prepending_and_appending_cmd__mutmut_61, 
    'x_move_files_for_prepending_and_appending_cmd__mutmut_62': x_move_files_for_prepending_and_appending_cmd__mutmut_62, 
    'x_move_files_for_prepending_and_appending_cmd__mutmut_63': x_move_files_for_prepending_and_appending_cmd__mutmut_63, 
    'x_move_files_for_prepending_and_appending_cmd__mutmut_64': x_move_files_for_prepending_and_appending_cmd__mutmut_64, 
    'x_move_files_for_prepending_and_appending_cmd__mutmut_65': x_move_files_for_prepending_and_appending_cmd__mutmut_65, 
    'x_move_files_for_prepending_and_appending_cmd__mutmut_66': x_move_files_for_prepending_and_appending_cmd__mutmut_66, 
    'x_move_files_for_prepending_and_appending_cmd__mutmut_67': x_move_files_for_prepending_and_appending_cmd__mutmut_67, 
    'x_move_files_for_prepending_and_appending_cmd__mutmut_68': x_move_files_for_prepending_and_appending_cmd__mutmut_68, 
    'x_move_files_for_prepending_and_appending_cmd__mutmut_69': x_move_files_for_prepending_and_appending_cmd__mutmut_69, 
    'x_move_files_for_prepending_and_appending_cmd__mutmut_70': x_move_files_for_prepending_and_appending_cmd__mutmut_70, 
    'x_move_files_for_prepending_and_appending_cmd__mutmut_71': x_move_files_for_prepending_and_appending_cmd__mutmut_71, 
    'x_move_files_for_prepending_and_appending_cmd__mutmut_72': x_move_files_for_prepending_and_appending_cmd__mutmut_72, 
    'x_move_files_for_prepending_and_appending_cmd__mutmut_73': x_move_files_for_prepending_and_appending_cmd__mutmut_73, 
    'x_move_files_for_prepending_and_appending_cmd__mutmut_74': x_move_files_for_prepending_and_appending_cmd__mutmut_74, 
    'x_move_files_for_prepending_and_appending_cmd__mutmut_75': x_move_files_for_prepending_and_appending_cmd__mutmut_75, 
    'x_move_files_for_prepending_and_appending_cmd__mutmut_76': x_move_files_for_prepending_and_appending_cmd__mutmut_76, 
    'x_move_files_for_prepending_and_appending_cmd__mutmut_77': x_move_files_for_prepending_and_appending_cmd__mutmut_77, 
    'x_move_files_for_prepending_and_appending_cmd__mutmut_78': x_move_files_for_prepending_and_appending_cmd__mutmut_78, 
    'x_move_files_for_prepending_and_appending_cmd__mutmut_79': x_move_files_for_prepending_and_appending_cmd__mutmut_79, 
    'x_move_files_for_prepending_and_appending_cmd__mutmut_80': x_move_files_for_prepending_and_appending_cmd__mutmut_80, 
    'x_move_files_for_prepending_and_appending_cmd__mutmut_81': x_move_files_for_prepending_and_appending_cmd__mutmut_81, 
    'x_move_files_for_prepending_and_appending_cmd__mutmut_82': x_move_files_for_prepending_and_appending_cmd__mutmut_82, 
    'x_move_files_for_prepending_and_appending_cmd__mutmut_83': x_move_files_for_prepending_and_appending_cmd__mutmut_83, 
    'x_move_files_for_prepending_and_appending_cmd__mutmut_84': x_move_files_for_prepending_and_appending_cmd__mutmut_84, 
    'x_move_files_for_prepending_and_appending_cmd__mutmut_85': x_move_files_for_prepending_and_appending_cmd__mutmut_85, 
    'x_move_files_for_prepending_and_appending_cmd__mutmut_86': x_move_files_for_prepending_and_appending_cmd__mutmut_86, 
    'x_move_files_for_prepending_and_appending_cmd__mutmut_87': x_move_files_for_prepending_and_appending_cmd__mutmut_87, 
    'x_move_files_for_prepending_and_appending_cmd__mutmut_88': x_move_files_for_prepending_and_appending_cmd__mutmut_88, 
    'x_move_files_for_prepending_and_appending_cmd__mutmut_89': x_move_files_for_prepending_and_appending_cmd__mutmut_89, 
    'x_move_files_for_prepending_and_appending_cmd__mutmut_90': x_move_files_for_prepending_and_appending_cmd__mutmut_90, 
    'x_move_files_for_prepending_and_appending_cmd__mutmut_91': x_move_files_for_prepending_and_appending_cmd__mutmut_91, 
    'x_move_files_for_prepending_and_appending_cmd__mutmut_92': x_move_files_for_prepending_and_appending_cmd__mutmut_92, 
    'x_move_files_for_prepending_and_appending_cmd__mutmut_93': x_move_files_for_prepending_and_appending_cmd__mutmut_93, 
    'x_move_files_for_prepending_and_appending_cmd__mutmut_94': x_move_files_for_prepending_and_appending_cmd__mutmut_94, 
    'x_move_files_for_prepending_and_appending_cmd__mutmut_95': x_move_files_for_prepending_and_appending_cmd__mutmut_95, 
    'x_move_files_for_prepending_and_appending_cmd__mutmut_96': x_move_files_for_prepending_and_appending_cmd__mutmut_96, 
    'x_move_files_for_prepending_and_appending_cmd__mutmut_97': x_move_files_for_prepending_and_appending_cmd__mutmut_97, 
    'x_move_files_for_prepending_and_appending_cmd__mutmut_98': x_move_files_for_prepending_and_appending_cmd__mutmut_98, 
    'x_move_files_for_prepending_and_appending_cmd__mutmut_99': x_move_files_for_prepending_and_appending_cmd__mutmut_99, 
    'x_move_files_for_prepending_and_appending_cmd__mutmut_100': x_move_files_for_prepending_and_appending_cmd__mutmut_100, 
    'x_move_files_for_prepending_and_appending_cmd__mutmut_101': x_move_files_for_prepending_and_appending_cmd__mutmut_101
}

def move_files_for_prepending_and_appending_cmd(*args, **kwargs):
    result = _mutmut_trampoline(x_move_files_for_prepending_and_appending_cmd__mutmut_orig, x_move_files_for_prepending_and_appending_cmd__mutmut_mutants, args, kwargs)
    return result 

move_files_for_prepending_and_appending_cmd.__signature__ = _mutmut_signature(x_move_files_for_prepending_and_appending_cmd__mutmut_orig)
x_move_files_for_prepending_and_appending_cmd__mutmut_orig.__name__ = 'x_move_files_for_prepending_and_appending_cmd'


MASS_PREPROC_CMD = {
    'APPENDING': move_files_for_prepending_and_appending_cmd,
    'PREPENDING': move_files_for_prepending_and_appending_cmd
}


def x_run_archiving_commands__mutmut_orig(var_dict: Dict[str, str], simulation: bool) -> None:
    """
    Run all required archiving commands for this |MIP output variable|.

    :param var_dict: A dictionary containing all the  information specific to this | MIP output variable| required to
        archive the relevant |output netCDF files|.
    :type var_dict: Dict[str, str]
    :param simulation: If true, do not execute MASS commands, but output the command that would be run to the log.
    :type simulation: bool
    """
    logger = logging.getLogger(__name__)

    try:
        preproc_mass_cmd = MASS_PREPROC_CMD[var_dict['mass_status']]
        ret_val = preproc_mass_cmd(var_dict, simulation)
        logger.debug('mass preprocessing for variable'
                     '{mip_table_id}/{variable_id}'.format(**var_dict))
        logger.debug('command: {cmd}'.format(cmd=preproc_mass_cmd))
        logger.debug('output:\n{out}'.format(out=ret_val))
    except KeyError:
        logger.debug('No Mass Preprocessing command required for variable '
                     '{mip_table_id}/{variable_id}'.format(**var_dict))

    msg = ('Running archive command for variable {mip_table_id}/{variable_id}'
           ''.format(**var_dict))
    logger.info(msg)
    mass_dest = get_mass_path(var_dict)
    mass_mkdir(mass_dest, simulation=simulation, create_parents=True, exist_ok=True)
    if var_dict['mip_output_files']:
        mass_put(var_dict['mip_output_files'], mass_dest,
                 simulation=simulation,
                 check_mass_location=False)
    else:
        logger.info('All files already found in MASS.')


def x_run_archiving_commands__mutmut_1(var_dict: Dict[str, str], simulation: bool) -> None:
    """
    Run all required archiving commands for this |MIP output variable|.

    :param var_dict: A dictionary containing all the  information specific to this | MIP output variable| required to
        archive the relevant |output netCDF files|.
    :type var_dict: Dict[str, str]
    :param simulation: If true, do not execute MASS commands, but output the command that would be run to the log.
    :type simulation: bool
    """
    logger = None

    try:
        preproc_mass_cmd = MASS_PREPROC_CMD[var_dict['mass_status']]
        ret_val = preproc_mass_cmd(var_dict, simulation)
        logger.debug('mass preprocessing for variable'
                     '{mip_table_id}/{variable_id}'.format(**var_dict))
        logger.debug('command: {cmd}'.format(cmd=preproc_mass_cmd))
        logger.debug('output:\n{out}'.format(out=ret_val))
    except KeyError:
        logger.debug('No Mass Preprocessing command required for variable '
                     '{mip_table_id}/{variable_id}'.format(**var_dict))

    msg = ('Running archive command for variable {mip_table_id}/{variable_id}'
           ''.format(**var_dict))
    logger.info(msg)
    mass_dest = get_mass_path(var_dict)
    mass_mkdir(mass_dest, simulation=simulation, create_parents=True, exist_ok=True)
    if var_dict['mip_output_files']:
        mass_put(var_dict['mip_output_files'], mass_dest,
                 simulation=simulation,
                 check_mass_location=False)
    else:
        logger.info('All files already found in MASS.')


def x_run_archiving_commands__mutmut_2(var_dict: Dict[str, str], simulation: bool) -> None:
    """
    Run all required archiving commands for this |MIP output variable|.

    :param var_dict: A dictionary containing all the  information specific to this | MIP output variable| required to
        archive the relevant |output netCDF files|.
    :type var_dict: Dict[str, str]
    :param simulation: If true, do not execute MASS commands, but output the command that would be run to the log.
    :type simulation: bool
    """
    logger = logging.getLogger(None)

    try:
        preproc_mass_cmd = MASS_PREPROC_CMD[var_dict['mass_status']]
        ret_val = preproc_mass_cmd(var_dict, simulation)
        logger.debug('mass preprocessing for variable'
                     '{mip_table_id}/{variable_id}'.format(**var_dict))
        logger.debug('command: {cmd}'.format(cmd=preproc_mass_cmd))
        logger.debug('output:\n{out}'.format(out=ret_val))
    except KeyError:
        logger.debug('No Mass Preprocessing command required for variable '
                     '{mip_table_id}/{variable_id}'.format(**var_dict))

    msg = ('Running archive command for variable {mip_table_id}/{variable_id}'
           ''.format(**var_dict))
    logger.info(msg)
    mass_dest = get_mass_path(var_dict)
    mass_mkdir(mass_dest, simulation=simulation, create_parents=True, exist_ok=True)
    if var_dict['mip_output_files']:
        mass_put(var_dict['mip_output_files'], mass_dest,
                 simulation=simulation,
                 check_mass_location=False)
    else:
        logger.info('All files already found in MASS.')


def x_run_archiving_commands__mutmut_3(var_dict: Dict[str, str], simulation: bool) -> None:
    """
    Run all required archiving commands for this |MIP output variable|.

    :param var_dict: A dictionary containing all the  information specific to this | MIP output variable| required to
        archive the relevant |output netCDF files|.
    :type var_dict: Dict[str, str]
    :param simulation: If true, do not execute MASS commands, but output the command that would be run to the log.
    :type simulation: bool
    """
    logger = logging.getLogger(__name__)

    try:
        preproc_mass_cmd = None
        ret_val = preproc_mass_cmd(var_dict, simulation)
        logger.debug('mass preprocessing for variable'
                     '{mip_table_id}/{variable_id}'.format(**var_dict))
        logger.debug('command: {cmd}'.format(cmd=preproc_mass_cmd))
        logger.debug('output:\n{out}'.format(out=ret_val))
    except KeyError:
        logger.debug('No Mass Preprocessing command required for variable '
                     '{mip_table_id}/{variable_id}'.format(**var_dict))

    msg = ('Running archive command for variable {mip_table_id}/{variable_id}'
           ''.format(**var_dict))
    logger.info(msg)
    mass_dest = get_mass_path(var_dict)
    mass_mkdir(mass_dest, simulation=simulation, create_parents=True, exist_ok=True)
    if var_dict['mip_output_files']:
        mass_put(var_dict['mip_output_files'], mass_dest,
                 simulation=simulation,
                 check_mass_location=False)
    else:
        logger.info('All files already found in MASS.')


def x_run_archiving_commands__mutmut_4(var_dict: Dict[str, str], simulation: bool) -> None:
    """
    Run all required archiving commands for this |MIP output variable|.

    :param var_dict: A dictionary containing all the  information specific to this | MIP output variable| required to
        archive the relevant |output netCDF files|.
    :type var_dict: Dict[str, str]
    :param simulation: If true, do not execute MASS commands, but output the command that would be run to the log.
    :type simulation: bool
    """
    logger = logging.getLogger(__name__)

    try:
        preproc_mass_cmd = MASS_PREPROC_CMD[var_dict['XXmass_statusXX']]
        ret_val = preproc_mass_cmd(var_dict, simulation)
        logger.debug('mass preprocessing for variable'
                     '{mip_table_id}/{variable_id}'.format(**var_dict))
        logger.debug('command: {cmd}'.format(cmd=preproc_mass_cmd))
        logger.debug('output:\n{out}'.format(out=ret_val))
    except KeyError:
        logger.debug('No Mass Preprocessing command required for variable '
                     '{mip_table_id}/{variable_id}'.format(**var_dict))

    msg = ('Running archive command for variable {mip_table_id}/{variable_id}'
           ''.format(**var_dict))
    logger.info(msg)
    mass_dest = get_mass_path(var_dict)
    mass_mkdir(mass_dest, simulation=simulation, create_parents=True, exist_ok=True)
    if var_dict['mip_output_files']:
        mass_put(var_dict['mip_output_files'], mass_dest,
                 simulation=simulation,
                 check_mass_location=False)
    else:
        logger.info('All files already found in MASS.')


def x_run_archiving_commands__mutmut_5(var_dict: Dict[str, str], simulation: bool) -> None:
    """
    Run all required archiving commands for this |MIP output variable|.

    :param var_dict: A dictionary containing all the  information specific to this | MIP output variable| required to
        archive the relevant |output netCDF files|.
    :type var_dict: Dict[str, str]
    :param simulation: If true, do not execute MASS commands, but output the command that would be run to the log.
    :type simulation: bool
    """
    logger = logging.getLogger(__name__)

    try:
        preproc_mass_cmd = MASS_PREPROC_CMD[var_dict['MASS_STATUS']]
        ret_val = preproc_mass_cmd(var_dict, simulation)
        logger.debug('mass preprocessing for variable'
                     '{mip_table_id}/{variable_id}'.format(**var_dict))
        logger.debug('command: {cmd}'.format(cmd=preproc_mass_cmd))
        logger.debug('output:\n{out}'.format(out=ret_val))
    except KeyError:
        logger.debug('No Mass Preprocessing command required for variable '
                     '{mip_table_id}/{variable_id}'.format(**var_dict))

    msg = ('Running archive command for variable {mip_table_id}/{variable_id}'
           ''.format(**var_dict))
    logger.info(msg)
    mass_dest = get_mass_path(var_dict)
    mass_mkdir(mass_dest, simulation=simulation, create_parents=True, exist_ok=True)
    if var_dict['mip_output_files']:
        mass_put(var_dict['mip_output_files'], mass_dest,
                 simulation=simulation,
                 check_mass_location=False)
    else:
        logger.info('All files already found in MASS.')


def x_run_archiving_commands__mutmut_6(var_dict: Dict[str, str], simulation: bool) -> None:
    """
    Run all required archiving commands for this |MIP output variable|.

    :param var_dict: A dictionary containing all the  information specific to this | MIP output variable| required to
        archive the relevant |output netCDF files|.
    :type var_dict: Dict[str, str]
    :param simulation: If true, do not execute MASS commands, but output the command that would be run to the log.
    :type simulation: bool
    """
    logger = logging.getLogger(__name__)

    try:
        preproc_mass_cmd = MASS_PREPROC_CMD[var_dict['mass_status']]
        ret_val = None
        logger.debug('mass preprocessing for variable'
                     '{mip_table_id}/{variable_id}'.format(**var_dict))
        logger.debug('command: {cmd}'.format(cmd=preproc_mass_cmd))
        logger.debug('output:\n{out}'.format(out=ret_val))
    except KeyError:
        logger.debug('No Mass Preprocessing command required for variable '
                     '{mip_table_id}/{variable_id}'.format(**var_dict))

    msg = ('Running archive command for variable {mip_table_id}/{variable_id}'
           ''.format(**var_dict))
    logger.info(msg)
    mass_dest = get_mass_path(var_dict)
    mass_mkdir(mass_dest, simulation=simulation, create_parents=True, exist_ok=True)
    if var_dict['mip_output_files']:
        mass_put(var_dict['mip_output_files'], mass_dest,
                 simulation=simulation,
                 check_mass_location=False)
    else:
        logger.info('All files already found in MASS.')


def x_run_archiving_commands__mutmut_7(var_dict: Dict[str, str], simulation: bool) -> None:
    """
    Run all required archiving commands for this |MIP output variable|.

    :param var_dict: A dictionary containing all the  information specific to this | MIP output variable| required to
        archive the relevant |output netCDF files|.
    :type var_dict: Dict[str, str]
    :param simulation: If true, do not execute MASS commands, but output the command that would be run to the log.
    :type simulation: bool
    """
    logger = logging.getLogger(__name__)

    try:
        preproc_mass_cmd = MASS_PREPROC_CMD[var_dict['mass_status']]
        ret_val = preproc_mass_cmd(None, simulation)
        logger.debug('mass preprocessing for variable'
                     '{mip_table_id}/{variable_id}'.format(**var_dict))
        logger.debug('command: {cmd}'.format(cmd=preproc_mass_cmd))
        logger.debug('output:\n{out}'.format(out=ret_val))
    except KeyError:
        logger.debug('No Mass Preprocessing command required for variable '
                     '{mip_table_id}/{variable_id}'.format(**var_dict))

    msg = ('Running archive command for variable {mip_table_id}/{variable_id}'
           ''.format(**var_dict))
    logger.info(msg)
    mass_dest = get_mass_path(var_dict)
    mass_mkdir(mass_dest, simulation=simulation, create_parents=True, exist_ok=True)
    if var_dict['mip_output_files']:
        mass_put(var_dict['mip_output_files'], mass_dest,
                 simulation=simulation,
                 check_mass_location=False)
    else:
        logger.info('All files already found in MASS.')


def x_run_archiving_commands__mutmut_8(var_dict: Dict[str, str], simulation: bool) -> None:
    """
    Run all required archiving commands for this |MIP output variable|.

    :param var_dict: A dictionary containing all the  information specific to this | MIP output variable| required to
        archive the relevant |output netCDF files|.
    :type var_dict: Dict[str, str]
    :param simulation: If true, do not execute MASS commands, but output the command that would be run to the log.
    :type simulation: bool
    """
    logger = logging.getLogger(__name__)

    try:
        preproc_mass_cmd = MASS_PREPROC_CMD[var_dict['mass_status']]
        ret_val = preproc_mass_cmd(var_dict, None)
        logger.debug('mass preprocessing for variable'
                     '{mip_table_id}/{variable_id}'.format(**var_dict))
        logger.debug('command: {cmd}'.format(cmd=preproc_mass_cmd))
        logger.debug('output:\n{out}'.format(out=ret_val))
    except KeyError:
        logger.debug('No Mass Preprocessing command required for variable '
                     '{mip_table_id}/{variable_id}'.format(**var_dict))

    msg = ('Running archive command for variable {mip_table_id}/{variable_id}'
           ''.format(**var_dict))
    logger.info(msg)
    mass_dest = get_mass_path(var_dict)
    mass_mkdir(mass_dest, simulation=simulation, create_parents=True, exist_ok=True)
    if var_dict['mip_output_files']:
        mass_put(var_dict['mip_output_files'], mass_dest,
                 simulation=simulation,
                 check_mass_location=False)
    else:
        logger.info('All files already found in MASS.')


def x_run_archiving_commands__mutmut_9(var_dict: Dict[str, str], simulation: bool) -> None:
    """
    Run all required archiving commands for this |MIP output variable|.

    :param var_dict: A dictionary containing all the  information specific to this | MIP output variable| required to
        archive the relevant |output netCDF files|.
    :type var_dict: Dict[str, str]
    :param simulation: If true, do not execute MASS commands, but output the command that would be run to the log.
    :type simulation: bool
    """
    logger = logging.getLogger(__name__)

    try:
        preproc_mass_cmd = MASS_PREPROC_CMD[var_dict['mass_status']]
        ret_val = preproc_mass_cmd(simulation)
        logger.debug('mass preprocessing for variable'
                     '{mip_table_id}/{variable_id}'.format(**var_dict))
        logger.debug('command: {cmd}'.format(cmd=preproc_mass_cmd))
        logger.debug('output:\n{out}'.format(out=ret_val))
    except KeyError:
        logger.debug('No Mass Preprocessing command required for variable '
                     '{mip_table_id}/{variable_id}'.format(**var_dict))

    msg = ('Running archive command for variable {mip_table_id}/{variable_id}'
           ''.format(**var_dict))
    logger.info(msg)
    mass_dest = get_mass_path(var_dict)
    mass_mkdir(mass_dest, simulation=simulation, create_parents=True, exist_ok=True)
    if var_dict['mip_output_files']:
        mass_put(var_dict['mip_output_files'], mass_dest,
                 simulation=simulation,
                 check_mass_location=False)
    else:
        logger.info('All files already found in MASS.')


def x_run_archiving_commands__mutmut_10(var_dict: Dict[str, str], simulation: bool) -> None:
    """
    Run all required archiving commands for this |MIP output variable|.

    :param var_dict: A dictionary containing all the  information specific to this | MIP output variable| required to
        archive the relevant |output netCDF files|.
    :type var_dict: Dict[str, str]
    :param simulation: If true, do not execute MASS commands, but output the command that would be run to the log.
    :type simulation: bool
    """
    logger = logging.getLogger(__name__)

    try:
        preproc_mass_cmd = MASS_PREPROC_CMD[var_dict['mass_status']]
        ret_val = preproc_mass_cmd(var_dict, )
        logger.debug('mass preprocessing for variable'
                     '{mip_table_id}/{variable_id}'.format(**var_dict))
        logger.debug('command: {cmd}'.format(cmd=preproc_mass_cmd))
        logger.debug('output:\n{out}'.format(out=ret_val))
    except KeyError:
        logger.debug('No Mass Preprocessing command required for variable '
                     '{mip_table_id}/{variable_id}'.format(**var_dict))

    msg = ('Running archive command for variable {mip_table_id}/{variable_id}'
           ''.format(**var_dict))
    logger.info(msg)
    mass_dest = get_mass_path(var_dict)
    mass_mkdir(mass_dest, simulation=simulation, create_parents=True, exist_ok=True)
    if var_dict['mip_output_files']:
        mass_put(var_dict['mip_output_files'], mass_dest,
                 simulation=simulation,
                 check_mass_location=False)
    else:
        logger.info('All files already found in MASS.')


def x_run_archiving_commands__mutmut_11(var_dict: Dict[str, str], simulation: bool) -> None:
    """
    Run all required archiving commands for this |MIP output variable|.

    :param var_dict: A dictionary containing all the  information specific to this | MIP output variable| required to
        archive the relevant |output netCDF files|.
    :type var_dict: Dict[str, str]
    :param simulation: If true, do not execute MASS commands, but output the command that would be run to the log.
    :type simulation: bool
    """
    logger = logging.getLogger(__name__)

    try:
        preproc_mass_cmd = MASS_PREPROC_CMD[var_dict['mass_status']]
        ret_val = preproc_mass_cmd(var_dict, simulation)
        logger.debug(None)
        logger.debug('command: {cmd}'.format(cmd=preproc_mass_cmd))
        logger.debug('output:\n{out}'.format(out=ret_val))
    except KeyError:
        logger.debug('No Mass Preprocessing command required for variable '
                     '{mip_table_id}/{variable_id}'.format(**var_dict))

    msg = ('Running archive command for variable {mip_table_id}/{variable_id}'
           ''.format(**var_dict))
    logger.info(msg)
    mass_dest = get_mass_path(var_dict)
    mass_mkdir(mass_dest, simulation=simulation, create_parents=True, exist_ok=True)
    if var_dict['mip_output_files']:
        mass_put(var_dict['mip_output_files'], mass_dest,
                 simulation=simulation,
                 check_mass_location=False)
    else:
        logger.info('All files already found in MASS.')


def x_run_archiving_commands__mutmut_12(var_dict: Dict[str, str], simulation: bool) -> None:
    """
    Run all required archiving commands for this |MIP output variable|.

    :param var_dict: A dictionary containing all the  information specific to this | MIP output variable| required to
        archive the relevant |output netCDF files|.
    :type var_dict: Dict[str, str]
    :param simulation: If true, do not execute MASS commands, but output the command that would be run to the log.
    :type simulation: bool
    """
    logger = logging.getLogger(__name__)

    try:
        preproc_mass_cmd = MASS_PREPROC_CMD[var_dict['mass_status']]
        ret_val = preproc_mass_cmd(var_dict, simulation)
        logger.debug('XXmass preprocessing for variableXX'
                     '{mip_table_id}/{variable_id}'.format(**var_dict))
        logger.debug('command: {cmd}'.format(cmd=preproc_mass_cmd))
        logger.debug('output:\n{out}'.format(out=ret_val))
    except KeyError:
        logger.debug('No Mass Preprocessing command required for variable '
                     '{mip_table_id}/{variable_id}'.format(**var_dict))

    msg = ('Running archive command for variable {mip_table_id}/{variable_id}'
           ''.format(**var_dict))
    logger.info(msg)
    mass_dest = get_mass_path(var_dict)
    mass_mkdir(mass_dest, simulation=simulation, create_parents=True, exist_ok=True)
    if var_dict['mip_output_files']:
        mass_put(var_dict['mip_output_files'], mass_dest,
                 simulation=simulation,
                 check_mass_location=False)
    else:
        logger.info('All files already found in MASS.')


def x_run_archiving_commands__mutmut_13(var_dict: Dict[str, str], simulation: bool) -> None:
    """
    Run all required archiving commands for this |MIP output variable|.

    :param var_dict: A dictionary containing all the  information specific to this | MIP output variable| required to
        archive the relevant |output netCDF files|.
    :type var_dict: Dict[str, str]
    :param simulation: If true, do not execute MASS commands, but output the command that would be run to the log.
    :type simulation: bool
    """
    logger = logging.getLogger(__name__)

    try:
        preproc_mass_cmd = MASS_PREPROC_CMD[var_dict['mass_status']]
        ret_val = preproc_mass_cmd(var_dict, simulation)
        logger.debug('MASS PREPROCESSING FOR VARIABLE'
                     '{mip_table_id}/{variable_id}'.format(**var_dict))
        logger.debug('command: {cmd}'.format(cmd=preproc_mass_cmd))
        logger.debug('output:\n{out}'.format(out=ret_val))
    except KeyError:
        logger.debug('No Mass Preprocessing command required for variable '
                     '{mip_table_id}/{variable_id}'.format(**var_dict))

    msg = ('Running archive command for variable {mip_table_id}/{variable_id}'
           ''.format(**var_dict))
    logger.info(msg)
    mass_dest = get_mass_path(var_dict)
    mass_mkdir(mass_dest, simulation=simulation, create_parents=True, exist_ok=True)
    if var_dict['mip_output_files']:
        mass_put(var_dict['mip_output_files'], mass_dest,
                 simulation=simulation,
                 check_mass_location=False)
    else:
        logger.info('All files already found in MASS.')


def x_run_archiving_commands__mutmut_14(var_dict: Dict[str, str], simulation: bool) -> None:
    """
    Run all required archiving commands for this |MIP output variable|.

    :param var_dict: A dictionary containing all the  information specific to this | MIP output variable| required to
        archive the relevant |output netCDF files|.
    :type var_dict: Dict[str, str]
    :param simulation: If true, do not execute MASS commands, but output the command that would be run to the log.
    :type simulation: bool
    """
    logger = logging.getLogger(__name__)

    try:
        preproc_mass_cmd = MASS_PREPROC_CMD[var_dict['mass_status']]
        ret_val = preproc_mass_cmd(var_dict, simulation)
        logger.debug('mass preprocessing for variable'
                     'XX{mip_table_id}/{variable_id}XX'.format(**var_dict))
        logger.debug('command: {cmd}'.format(cmd=preproc_mass_cmd))
        logger.debug('output:\n{out}'.format(out=ret_val))
    except KeyError:
        logger.debug('No Mass Preprocessing command required for variable '
                     '{mip_table_id}/{variable_id}'.format(**var_dict))

    msg = ('Running archive command for variable {mip_table_id}/{variable_id}'
           ''.format(**var_dict))
    logger.info(msg)
    mass_dest = get_mass_path(var_dict)
    mass_mkdir(mass_dest, simulation=simulation, create_parents=True, exist_ok=True)
    if var_dict['mip_output_files']:
        mass_put(var_dict['mip_output_files'], mass_dest,
                 simulation=simulation,
                 check_mass_location=False)
    else:
        logger.info('All files already found in MASS.')


def x_run_archiving_commands__mutmut_15(var_dict: Dict[str, str], simulation: bool) -> None:
    """
    Run all required archiving commands for this |MIP output variable|.

    :param var_dict: A dictionary containing all the  information specific to this | MIP output variable| required to
        archive the relevant |output netCDF files|.
    :type var_dict: Dict[str, str]
    :param simulation: If true, do not execute MASS commands, but output the command that would be run to the log.
    :type simulation: bool
    """
    logger = logging.getLogger(__name__)

    try:
        preproc_mass_cmd = MASS_PREPROC_CMD[var_dict['mass_status']]
        ret_val = preproc_mass_cmd(var_dict, simulation)
        logger.debug('mass preprocessing for variable'
                     '{MIP_TABLE_ID}/{VARIABLE_ID}'.format(**var_dict))
        logger.debug('command: {cmd}'.format(cmd=preproc_mass_cmd))
        logger.debug('output:\n{out}'.format(out=ret_val))
    except KeyError:
        logger.debug('No Mass Preprocessing command required for variable '
                     '{mip_table_id}/{variable_id}'.format(**var_dict))

    msg = ('Running archive command for variable {mip_table_id}/{variable_id}'
           ''.format(**var_dict))
    logger.info(msg)
    mass_dest = get_mass_path(var_dict)
    mass_mkdir(mass_dest, simulation=simulation, create_parents=True, exist_ok=True)
    if var_dict['mip_output_files']:
        mass_put(var_dict['mip_output_files'], mass_dest,
                 simulation=simulation,
                 check_mass_location=False)
    else:
        logger.info('All files already found in MASS.')


def x_run_archiving_commands__mutmut_16(var_dict: Dict[str, str], simulation: bool) -> None:
    """
    Run all required archiving commands for this |MIP output variable|.

    :param var_dict: A dictionary containing all the  information specific to this | MIP output variable| required to
        archive the relevant |output netCDF files|.
    :type var_dict: Dict[str, str]
    :param simulation: If true, do not execute MASS commands, but output the command that would be run to the log.
    :type simulation: bool
    """
    logger = logging.getLogger(__name__)

    try:
        preproc_mass_cmd = MASS_PREPROC_CMD[var_dict['mass_status']]
        ret_val = preproc_mass_cmd(var_dict, simulation)
        logger.debug('mass preprocessing for variable'
                     '{mip_table_id}/{variable_id}'.format(**var_dict))
        logger.debug(None)
        logger.debug('output:\n{out}'.format(out=ret_val))
    except KeyError:
        logger.debug('No Mass Preprocessing command required for variable '
                     '{mip_table_id}/{variable_id}'.format(**var_dict))

    msg = ('Running archive command for variable {mip_table_id}/{variable_id}'
           ''.format(**var_dict))
    logger.info(msg)
    mass_dest = get_mass_path(var_dict)
    mass_mkdir(mass_dest, simulation=simulation, create_parents=True, exist_ok=True)
    if var_dict['mip_output_files']:
        mass_put(var_dict['mip_output_files'], mass_dest,
                 simulation=simulation,
                 check_mass_location=False)
    else:
        logger.info('All files already found in MASS.')


def x_run_archiving_commands__mutmut_17(var_dict: Dict[str, str], simulation: bool) -> None:
    """
    Run all required archiving commands for this |MIP output variable|.

    :param var_dict: A dictionary containing all the  information specific to this | MIP output variable| required to
        archive the relevant |output netCDF files|.
    :type var_dict: Dict[str, str]
    :param simulation: If true, do not execute MASS commands, but output the command that would be run to the log.
    :type simulation: bool
    """
    logger = logging.getLogger(__name__)

    try:
        preproc_mass_cmd = MASS_PREPROC_CMD[var_dict['mass_status']]
        ret_val = preproc_mass_cmd(var_dict, simulation)
        logger.debug('mass preprocessing for variable'
                     '{mip_table_id}/{variable_id}'.format(**var_dict))
        logger.debug('command: {cmd}'.format(cmd=None))
        logger.debug('output:\n{out}'.format(out=ret_val))
    except KeyError:
        logger.debug('No Mass Preprocessing command required for variable '
                     '{mip_table_id}/{variable_id}'.format(**var_dict))

    msg = ('Running archive command for variable {mip_table_id}/{variable_id}'
           ''.format(**var_dict))
    logger.info(msg)
    mass_dest = get_mass_path(var_dict)
    mass_mkdir(mass_dest, simulation=simulation, create_parents=True, exist_ok=True)
    if var_dict['mip_output_files']:
        mass_put(var_dict['mip_output_files'], mass_dest,
                 simulation=simulation,
                 check_mass_location=False)
    else:
        logger.info('All files already found in MASS.')


def x_run_archiving_commands__mutmut_18(var_dict: Dict[str, str], simulation: bool) -> None:
    """
    Run all required archiving commands for this |MIP output variable|.

    :param var_dict: A dictionary containing all the  information specific to this | MIP output variable| required to
        archive the relevant |output netCDF files|.
    :type var_dict: Dict[str, str]
    :param simulation: If true, do not execute MASS commands, but output the command that would be run to the log.
    :type simulation: bool
    """
    logger = logging.getLogger(__name__)

    try:
        preproc_mass_cmd = MASS_PREPROC_CMD[var_dict['mass_status']]
        ret_val = preproc_mass_cmd(var_dict, simulation)
        logger.debug('mass preprocessing for variable'
                     '{mip_table_id}/{variable_id}'.format(**var_dict))
        logger.debug('XXcommand: {cmd}XX'.format(cmd=preproc_mass_cmd))
        logger.debug('output:\n{out}'.format(out=ret_val))
    except KeyError:
        logger.debug('No Mass Preprocessing command required for variable '
                     '{mip_table_id}/{variable_id}'.format(**var_dict))

    msg = ('Running archive command for variable {mip_table_id}/{variable_id}'
           ''.format(**var_dict))
    logger.info(msg)
    mass_dest = get_mass_path(var_dict)
    mass_mkdir(mass_dest, simulation=simulation, create_parents=True, exist_ok=True)
    if var_dict['mip_output_files']:
        mass_put(var_dict['mip_output_files'], mass_dest,
                 simulation=simulation,
                 check_mass_location=False)
    else:
        logger.info('All files already found in MASS.')


def x_run_archiving_commands__mutmut_19(var_dict: Dict[str, str], simulation: bool) -> None:
    """
    Run all required archiving commands for this |MIP output variable|.

    :param var_dict: A dictionary containing all the  information specific to this | MIP output variable| required to
        archive the relevant |output netCDF files|.
    :type var_dict: Dict[str, str]
    :param simulation: If true, do not execute MASS commands, but output the command that would be run to the log.
    :type simulation: bool
    """
    logger = logging.getLogger(__name__)

    try:
        preproc_mass_cmd = MASS_PREPROC_CMD[var_dict['mass_status']]
        ret_val = preproc_mass_cmd(var_dict, simulation)
        logger.debug('mass preprocessing for variable'
                     '{mip_table_id}/{variable_id}'.format(**var_dict))
        logger.debug('COMMAND: {CMD}'.format(cmd=preproc_mass_cmd))
        logger.debug('output:\n{out}'.format(out=ret_val))
    except KeyError:
        logger.debug('No Mass Preprocessing command required for variable '
                     '{mip_table_id}/{variable_id}'.format(**var_dict))

    msg = ('Running archive command for variable {mip_table_id}/{variable_id}'
           ''.format(**var_dict))
    logger.info(msg)
    mass_dest = get_mass_path(var_dict)
    mass_mkdir(mass_dest, simulation=simulation, create_parents=True, exist_ok=True)
    if var_dict['mip_output_files']:
        mass_put(var_dict['mip_output_files'], mass_dest,
                 simulation=simulation,
                 check_mass_location=False)
    else:
        logger.info('All files already found in MASS.')


def x_run_archiving_commands__mutmut_20(var_dict: Dict[str, str], simulation: bool) -> None:
    """
    Run all required archiving commands for this |MIP output variable|.

    :param var_dict: A dictionary containing all the  information specific to this | MIP output variable| required to
        archive the relevant |output netCDF files|.
    :type var_dict: Dict[str, str]
    :param simulation: If true, do not execute MASS commands, but output the command that would be run to the log.
    :type simulation: bool
    """
    logger = logging.getLogger(__name__)

    try:
        preproc_mass_cmd = MASS_PREPROC_CMD[var_dict['mass_status']]
        ret_val = preproc_mass_cmd(var_dict, simulation)
        logger.debug('mass preprocessing for variable'
                     '{mip_table_id}/{variable_id}'.format(**var_dict))
        logger.debug('command: {cmd}'.format(cmd=preproc_mass_cmd))
        logger.debug(None)
    except KeyError:
        logger.debug('No Mass Preprocessing command required for variable '
                     '{mip_table_id}/{variable_id}'.format(**var_dict))

    msg = ('Running archive command for variable {mip_table_id}/{variable_id}'
           ''.format(**var_dict))
    logger.info(msg)
    mass_dest = get_mass_path(var_dict)
    mass_mkdir(mass_dest, simulation=simulation, create_parents=True, exist_ok=True)
    if var_dict['mip_output_files']:
        mass_put(var_dict['mip_output_files'], mass_dest,
                 simulation=simulation,
                 check_mass_location=False)
    else:
        logger.info('All files already found in MASS.')


def x_run_archiving_commands__mutmut_21(var_dict: Dict[str, str], simulation: bool) -> None:
    """
    Run all required archiving commands for this |MIP output variable|.

    :param var_dict: A dictionary containing all the  information specific to this | MIP output variable| required to
        archive the relevant |output netCDF files|.
    :type var_dict: Dict[str, str]
    :param simulation: If true, do not execute MASS commands, but output the command that would be run to the log.
    :type simulation: bool
    """
    logger = logging.getLogger(__name__)

    try:
        preproc_mass_cmd = MASS_PREPROC_CMD[var_dict['mass_status']]
        ret_val = preproc_mass_cmd(var_dict, simulation)
        logger.debug('mass preprocessing for variable'
                     '{mip_table_id}/{variable_id}'.format(**var_dict))
        logger.debug('command: {cmd}'.format(cmd=preproc_mass_cmd))
        logger.debug('output:\n{out}'.format(out=None))
    except KeyError:
        logger.debug('No Mass Preprocessing command required for variable '
                     '{mip_table_id}/{variable_id}'.format(**var_dict))

    msg = ('Running archive command for variable {mip_table_id}/{variable_id}'
           ''.format(**var_dict))
    logger.info(msg)
    mass_dest = get_mass_path(var_dict)
    mass_mkdir(mass_dest, simulation=simulation, create_parents=True, exist_ok=True)
    if var_dict['mip_output_files']:
        mass_put(var_dict['mip_output_files'], mass_dest,
                 simulation=simulation,
                 check_mass_location=False)
    else:
        logger.info('All files already found in MASS.')


def x_run_archiving_commands__mutmut_22(var_dict: Dict[str, str], simulation: bool) -> None:
    """
    Run all required archiving commands for this |MIP output variable|.

    :param var_dict: A dictionary containing all the  information specific to this | MIP output variable| required to
        archive the relevant |output netCDF files|.
    :type var_dict: Dict[str, str]
    :param simulation: If true, do not execute MASS commands, but output the command that would be run to the log.
    :type simulation: bool
    """
    logger = logging.getLogger(__name__)

    try:
        preproc_mass_cmd = MASS_PREPROC_CMD[var_dict['mass_status']]
        ret_val = preproc_mass_cmd(var_dict, simulation)
        logger.debug('mass preprocessing for variable'
                     '{mip_table_id}/{variable_id}'.format(**var_dict))
        logger.debug('command: {cmd}'.format(cmd=preproc_mass_cmd))
        logger.debug('XXoutput:\n{out}XX'.format(out=ret_val))
    except KeyError:
        logger.debug('No Mass Preprocessing command required for variable '
                     '{mip_table_id}/{variable_id}'.format(**var_dict))

    msg = ('Running archive command for variable {mip_table_id}/{variable_id}'
           ''.format(**var_dict))
    logger.info(msg)
    mass_dest = get_mass_path(var_dict)
    mass_mkdir(mass_dest, simulation=simulation, create_parents=True, exist_ok=True)
    if var_dict['mip_output_files']:
        mass_put(var_dict['mip_output_files'], mass_dest,
                 simulation=simulation,
                 check_mass_location=False)
    else:
        logger.info('All files already found in MASS.')


def x_run_archiving_commands__mutmut_23(var_dict: Dict[str, str], simulation: bool) -> None:
    """
    Run all required archiving commands for this |MIP output variable|.

    :param var_dict: A dictionary containing all the  information specific to this | MIP output variable| required to
        archive the relevant |output netCDF files|.
    :type var_dict: Dict[str, str]
    :param simulation: If true, do not execute MASS commands, but output the command that would be run to the log.
    :type simulation: bool
    """
    logger = logging.getLogger(__name__)

    try:
        preproc_mass_cmd = MASS_PREPROC_CMD[var_dict['mass_status']]
        ret_val = preproc_mass_cmd(var_dict, simulation)
        logger.debug('mass preprocessing for variable'
                     '{mip_table_id}/{variable_id}'.format(**var_dict))
        logger.debug('command: {cmd}'.format(cmd=preproc_mass_cmd))
        logger.debug('OUTPUT:\n{OUT}'.format(out=ret_val))
    except KeyError:
        logger.debug('No Mass Preprocessing command required for variable '
                     '{mip_table_id}/{variable_id}'.format(**var_dict))

    msg = ('Running archive command for variable {mip_table_id}/{variable_id}'
           ''.format(**var_dict))
    logger.info(msg)
    mass_dest = get_mass_path(var_dict)
    mass_mkdir(mass_dest, simulation=simulation, create_parents=True, exist_ok=True)
    if var_dict['mip_output_files']:
        mass_put(var_dict['mip_output_files'], mass_dest,
                 simulation=simulation,
                 check_mass_location=False)
    else:
        logger.info('All files already found in MASS.')


def x_run_archiving_commands__mutmut_24(var_dict: Dict[str, str], simulation: bool) -> None:
    """
    Run all required archiving commands for this |MIP output variable|.

    :param var_dict: A dictionary containing all the  information specific to this | MIP output variable| required to
        archive the relevant |output netCDF files|.
    :type var_dict: Dict[str, str]
    :param simulation: If true, do not execute MASS commands, but output the command that would be run to the log.
    :type simulation: bool
    """
    logger = logging.getLogger(__name__)

    try:
        preproc_mass_cmd = MASS_PREPROC_CMD[var_dict['mass_status']]
        ret_val = preproc_mass_cmd(var_dict, simulation)
        logger.debug('mass preprocessing for variable'
                     '{mip_table_id}/{variable_id}'.format(**var_dict))
        logger.debug('command: {cmd}'.format(cmd=preproc_mass_cmd))
        logger.debug('output:\n{out}'.format(out=ret_val))
    except KeyError:
        logger.debug(None)

    msg = ('Running archive command for variable {mip_table_id}/{variable_id}'
           ''.format(**var_dict))
    logger.info(msg)
    mass_dest = get_mass_path(var_dict)
    mass_mkdir(mass_dest, simulation=simulation, create_parents=True, exist_ok=True)
    if var_dict['mip_output_files']:
        mass_put(var_dict['mip_output_files'], mass_dest,
                 simulation=simulation,
                 check_mass_location=False)
    else:
        logger.info('All files already found in MASS.')


def x_run_archiving_commands__mutmut_25(var_dict: Dict[str, str], simulation: bool) -> None:
    """
    Run all required archiving commands for this |MIP output variable|.

    :param var_dict: A dictionary containing all the  information specific to this | MIP output variable| required to
        archive the relevant |output netCDF files|.
    :type var_dict: Dict[str, str]
    :param simulation: If true, do not execute MASS commands, but output the command that would be run to the log.
    :type simulation: bool
    """
    logger = logging.getLogger(__name__)

    try:
        preproc_mass_cmd = MASS_PREPROC_CMD[var_dict['mass_status']]
        ret_val = preproc_mass_cmd(var_dict, simulation)
        logger.debug('mass preprocessing for variable'
                     '{mip_table_id}/{variable_id}'.format(**var_dict))
        logger.debug('command: {cmd}'.format(cmd=preproc_mass_cmd))
        logger.debug('output:\n{out}'.format(out=ret_val))
    except KeyError:
        logger.debug('XXNo Mass Preprocessing command required for variable XX'
                     '{mip_table_id}/{variable_id}'.format(**var_dict))

    msg = ('Running archive command for variable {mip_table_id}/{variable_id}'
           ''.format(**var_dict))
    logger.info(msg)
    mass_dest = get_mass_path(var_dict)
    mass_mkdir(mass_dest, simulation=simulation, create_parents=True, exist_ok=True)
    if var_dict['mip_output_files']:
        mass_put(var_dict['mip_output_files'], mass_dest,
                 simulation=simulation,
                 check_mass_location=False)
    else:
        logger.info('All files already found in MASS.')


def x_run_archiving_commands__mutmut_26(var_dict: Dict[str, str], simulation: bool) -> None:
    """
    Run all required archiving commands for this |MIP output variable|.

    :param var_dict: A dictionary containing all the  information specific to this | MIP output variable| required to
        archive the relevant |output netCDF files|.
    :type var_dict: Dict[str, str]
    :param simulation: If true, do not execute MASS commands, but output the command that would be run to the log.
    :type simulation: bool
    """
    logger = logging.getLogger(__name__)

    try:
        preproc_mass_cmd = MASS_PREPROC_CMD[var_dict['mass_status']]
        ret_val = preproc_mass_cmd(var_dict, simulation)
        logger.debug('mass preprocessing for variable'
                     '{mip_table_id}/{variable_id}'.format(**var_dict))
        logger.debug('command: {cmd}'.format(cmd=preproc_mass_cmd))
        logger.debug('output:\n{out}'.format(out=ret_val))
    except KeyError:
        logger.debug('no mass preprocessing command required for variable '
                     '{mip_table_id}/{variable_id}'.format(**var_dict))

    msg = ('Running archive command for variable {mip_table_id}/{variable_id}'
           ''.format(**var_dict))
    logger.info(msg)
    mass_dest = get_mass_path(var_dict)
    mass_mkdir(mass_dest, simulation=simulation, create_parents=True, exist_ok=True)
    if var_dict['mip_output_files']:
        mass_put(var_dict['mip_output_files'], mass_dest,
                 simulation=simulation,
                 check_mass_location=False)
    else:
        logger.info('All files already found in MASS.')


def x_run_archiving_commands__mutmut_27(var_dict: Dict[str, str], simulation: bool) -> None:
    """
    Run all required archiving commands for this |MIP output variable|.

    :param var_dict: A dictionary containing all the  information specific to this | MIP output variable| required to
        archive the relevant |output netCDF files|.
    :type var_dict: Dict[str, str]
    :param simulation: If true, do not execute MASS commands, but output the command that would be run to the log.
    :type simulation: bool
    """
    logger = logging.getLogger(__name__)

    try:
        preproc_mass_cmd = MASS_PREPROC_CMD[var_dict['mass_status']]
        ret_val = preproc_mass_cmd(var_dict, simulation)
        logger.debug('mass preprocessing for variable'
                     '{mip_table_id}/{variable_id}'.format(**var_dict))
        logger.debug('command: {cmd}'.format(cmd=preproc_mass_cmd))
        logger.debug('output:\n{out}'.format(out=ret_val))
    except KeyError:
        logger.debug('NO MASS PREPROCESSING COMMAND REQUIRED FOR VARIABLE '
                     '{mip_table_id}/{variable_id}'.format(**var_dict))

    msg = ('Running archive command for variable {mip_table_id}/{variable_id}'
           ''.format(**var_dict))
    logger.info(msg)
    mass_dest = get_mass_path(var_dict)
    mass_mkdir(mass_dest, simulation=simulation, create_parents=True, exist_ok=True)
    if var_dict['mip_output_files']:
        mass_put(var_dict['mip_output_files'], mass_dest,
                 simulation=simulation,
                 check_mass_location=False)
    else:
        logger.info('All files already found in MASS.')


def x_run_archiving_commands__mutmut_28(var_dict: Dict[str, str], simulation: bool) -> None:
    """
    Run all required archiving commands for this |MIP output variable|.

    :param var_dict: A dictionary containing all the  information specific to this | MIP output variable| required to
        archive the relevant |output netCDF files|.
    :type var_dict: Dict[str, str]
    :param simulation: If true, do not execute MASS commands, but output the command that would be run to the log.
    :type simulation: bool
    """
    logger = logging.getLogger(__name__)

    try:
        preproc_mass_cmd = MASS_PREPROC_CMD[var_dict['mass_status']]
        ret_val = preproc_mass_cmd(var_dict, simulation)
        logger.debug('mass preprocessing for variable'
                     '{mip_table_id}/{variable_id}'.format(**var_dict))
        logger.debug('command: {cmd}'.format(cmd=preproc_mass_cmd))
        logger.debug('output:\n{out}'.format(out=ret_val))
    except KeyError:
        logger.debug('No Mass Preprocessing command required for variable '
                     'XX{mip_table_id}/{variable_id}XX'.format(**var_dict))

    msg = ('Running archive command for variable {mip_table_id}/{variable_id}'
           ''.format(**var_dict))
    logger.info(msg)
    mass_dest = get_mass_path(var_dict)
    mass_mkdir(mass_dest, simulation=simulation, create_parents=True, exist_ok=True)
    if var_dict['mip_output_files']:
        mass_put(var_dict['mip_output_files'], mass_dest,
                 simulation=simulation,
                 check_mass_location=False)
    else:
        logger.info('All files already found in MASS.')


def x_run_archiving_commands__mutmut_29(var_dict: Dict[str, str], simulation: bool) -> None:
    """
    Run all required archiving commands for this |MIP output variable|.

    :param var_dict: A dictionary containing all the  information specific to this | MIP output variable| required to
        archive the relevant |output netCDF files|.
    :type var_dict: Dict[str, str]
    :param simulation: If true, do not execute MASS commands, but output the command that would be run to the log.
    :type simulation: bool
    """
    logger = logging.getLogger(__name__)

    try:
        preproc_mass_cmd = MASS_PREPROC_CMD[var_dict['mass_status']]
        ret_val = preproc_mass_cmd(var_dict, simulation)
        logger.debug('mass preprocessing for variable'
                     '{mip_table_id}/{variable_id}'.format(**var_dict))
        logger.debug('command: {cmd}'.format(cmd=preproc_mass_cmd))
        logger.debug('output:\n{out}'.format(out=ret_val))
    except KeyError:
        logger.debug('No Mass Preprocessing command required for variable '
                     '{MIP_TABLE_ID}/{VARIABLE_ID}'.format(**var_dict))

    msg = ('Running archive command for variable {mip_table_id}/{variable_id}'
           ''.format(**var_dict))
    logger.info(msg)
    mass_dest = get_mass_path(var_dict)
    mass_mkdir(mass_dest, simulation=simulation, create_parents=True, exist_ok=True)
    if var_dict['mip_output_files']:
        mass_put(var_dict['mip_output_files'], mass_dest,
                 simulation=simulation,
                 check_mass_location=False)
    else:
        logger.info('All files already found in MASS.')


def x_run_archiving_commands__mutmut_30(var_dict: Dict[str, str], simulation: bool) -> None:
    """
    Run all required archiving commands for this |MIP output variable|.

    :param var_dict: A dictionary containing all the  information specific to this | MIP output variable| required to
        archive the relevant |output netCDF files|.
    :type var_dict: Dict[str, str]
    :param simulation: If true, do not execute MASS commands, but output the command that would be run to the log.
    :type simulation: bool
    """
    logger = logging.getLogger(__name__)

    try:
        preproc_mass_cmd = MASS_PREPROC_CMD[var_dict['mass_status']]
        ret_val = preproc_mass_cmd(var_dict, simulation)
        logger.debug('mass preprocessing for variable'
                     '{mip_table_id}/{variable_id}'.format(**var_dict))
        logger.debug('command: {cmd}'.format(cmd=preproc_mass_cmd))
        logger.debug('output:\n{out}'.format(out=ret_val))
    except KeyError:
        logger.debug('No Mass Preprocessing command required for variable '
                     '{mip_table_id}/{variable_id}'.format(**var_dict))

    msg = None
    logger.info(msg)
    mass_dest = get_mass_path(var_dict)
    mass_mkdir(mass_dest, simulation=simulation, create_parents=True, exist_ok=True)
    if var_dict['mip_output_files']:
        mass_put(var_dict['mip_output_files'], mass_dest,
                 simulation=simulation,
                 check_mass_location=False)
    else:
        logger.info('All files already found in MASS.')


def x_run_archiving_commands__mutmut_31(var_dict: Dict[str, str], simulation: bool) -> None:
    """
    Run all required archiving commands for this |MIP output variable|.

    :param var_dict: A dictionary containing all the  information specific to this | MIP output variable| required to
        archive the relevant |output netCDF files|.
    :type var_dict: Dict[str, str]
    :param simulation: If true, do not execute MASS commands, but output the command that would be run to the log.
    :type simulation: bool
    """
    logger = logging.getLogger(__name__)

    try:
        preproc_mass_cmd = MASS_PREPROC_CMD[var_dict['mass_status']]
        ret_val = preproc_mass_cmd(var_dict, simulation)
        logger.debug('mass preprocessing for variable'
                     '{mip_table_id}/{variable_id}'.format(**var_dict))
        logger.debug('command: {cmd}'.format(cmd=preproc_mass_cmd))
        logger.debug('output:\n{out}'.format(out=ret_val))
    except KeyError:
        logger.debug('No Mass Preprocessing command required for variable '
                     '{mip_table_id}/{variable_id}'.format(**var_dict))

    msg = ('XXRunning archive command for variable {mip_table_id}/{variable_id}XX'
           ''.format(**var_dict))
    logger.info(msg)
    mass_dest = get_mass_path(var_dict)
    mass_mkdir(mass_dest, simulation=simulation, create_parents=True, exist_ok=True)
    if var_dict['mip_output_files']:
        mass_put(var_dict['mip_output_files'], mass_dest,
                 simulation=simulation,
                 check_mass_location=False)
    else:
        logger.info('All files already found in MASS.')


def x_run_archiving_commands__mutmut_32(var_dict: Dict[str, str], simulation: bool) -> None:
    """
    Run all required archiving commands for this |MIP output variable|.

    :param var_dict: A dictionary containing all the  information specific to this | MIP output variable| required to
        archive the relevant |output netCDF files|.
    :type var_dict: Dict[str, str]
    :param simulation: If true, do not execute MASS commands, but output the command that would be run to the log.
    :type simulation: bool
    """
    logger = logging.getLogger(__name__)

    try:
        preproc_mass_cmd = MASS_PREPROC_CMD[var_dict['mass_status']]
        ret_val = preproc_mass_cmd(var_dict, simulation)
        logger.debug('mass preprocessing for variable'
                     '{mip_table_id}/{variable_id}'.format(**var_dict))
        logger.debug('command: {cmd}'.format(cmd=preproc_mass_cmd))
        logger.debug('output:\n{out}'.format(out=ret_val))
    except KeyError:
        logger.debug('No Mass Preprocessing command required for variable '
                     '{mip_table_id}/{variable_id}'.format(**var_dict))

    msg = ('running archive command for variable {mip_table_id}/{variable_id}'
           ''.format(**var_dict))
    logger.info(msg)
    mass_dest = get_mass_path(var_dict)
    mass_mkdir(mass_dest, simulation=simulation, create_parents=True, exist_ok=True)
    if var_dict['mip_output_files']:
        mass_put(var_dict['mip_output_files'], mass_dest,
                 simulation=simulation,
                 check_mass_location=False)
    else:
        logger.info('All files already found in MASS.')


def x_run_archiving_commands__mutmut_33(var_dict: Dict[str, str], simulation: bool) -> None:
    """
    Run all required archiving commands for this |MIP output variable|.

    :param var_dict: A dictionary containing all the  information specific to this | MIP output variable| required to
        archive the relevant |output netCDF files|.
    :type var_dict: Dict[str, str]
    :param simulation: If true, do not execute MASS commands, but output the command that would be run to the log.
    :type simulation: bool
    """
    logger = logging.getLogger(__name__)

    try:
        preproc_mass_cmd = MASS_PREPROC_CMD[var_dict['mass_status']]
        ret_val = preproc_mass_cmd(var_dict, simulation)
        logger.debug('mass preprocessing for variable'
                     '{mip_table_id}/{variable_id}'.format(**var_dict))
        logger.debug('command: {cmd}'.format(cmd=preproc_mass_cmd))
        logger.debug('output:\n{out}'.format(out=ret_val))
    except KeyError:
        logger.debug('No Mass Preprocessing command required for variable '
                     '{mip_table_id}/{variable_id}'.format(**var_dict))

    msg = ('RUNNING ARCHIVE COMMAND FOR VARIABLE {MIP_TABLE_ID}/{VARIABLE_ID}'
           ''.format(**var_dict))
    logger.info(msg)
    mass_dest = get_mass_path(var_dict)
    mass_mkdir(mass_dest, simulation=simulation, create_parents=True, exist_ok=True)
    if var_dict['mip_output_files']:
        mass_put(var_dict['mip_output_files'], mass_dest,
                 simulation=simulation,
                 check_mass_location=False)
    else:
        logger.info('All files already found in MASS.')


def x_run_archiving_commands__mutmut_34(var_dict: Dict[str, str], simulation: bool) -> None:
    """
    Run all required archiving commands for this |MIP output variable|.

    :param var_dict: A dictionary containing all the  information specific to this | MIP output variable| required to
        archive the relevant |output netCDF files|.
    :type var_dict: Dict[str, str]
    :param simulation: If true, do not execute MASS commands, but output the command that would be run to the log.
    :type simulation: bool
    """
    logger = logging.getLogger(__name__)

    try:
        preproc_mass_cmd = MASS_PREPROC_CMD[var_dict['mass_status']]
        ret_val = preproc_mass_cmd(var_dict, simulation)
        logger.debug('mass preprocessing for variable'
                     '{mip_table_id}/{variable_id}'.format(**var_dict))
        logger.debug('command: {cmd}'.format(cmd=preproc_mass_cmd))
        logger.debug('output:\n{out}'.format(out=ret_val))
    except KeyError:
        logger.debug('No Mass Preprocessing command required for variable '
                     '{mip_table_id}/{variable_id}'.format(**var_dict))

    msg = ('Running archive command for variable {mip_table_id}/{variable_id}'
           'XXXX'.format(**var_dict))
    logger.info(msg)
    mass_dest = get_mass_path(var_dict)
    mass_mkdir(mass_dest, simulation=simulation, create_parents=True, exist_ok=True)
    if var_dict['mip_output_files']:
        mass_put(var_dict['mip_output_files'], mass_dest,
                 simulation=simulation,
                 check_mass_location=False)
    else:
        logger.info('All files already found in MASS.')


def x_run_archiving_commands__mutmut_35(var_dict: Dict[str, str], simulation: bool) -> None:
    """
    Run all required archiving commands for this |MIP output variable|.

    :param var_dict: A dictionary containing all the  information specific to this | MIP output variable| required to
        archive the relevant |output netCDF files|.
    :type var_dict: Dict[str, str]
    :param simulation: If true, do not execute MASS commands, but output the command that would be run to the log.
    :type simulation: bool
    """
    logger = logging.getLogger(__name__)

    try:
        preproc_mass_cmd = MASS_PREPROC_CMD[var_dict['mass_status']]
        ret_val = preproc_mass_cmd(var_dict, simulation)
        logger.debug('mass preprocessing for variable'
                     '{mip_table_id}/{variable_id}'.format(**var_dict))
        logger.debug('command: {cmd}'.format(cmd=preproc_mass_cmd))
        logger.debug('output:\n{out}'.format(out=ret_val))
    except KeyError:
        logger.debug('No Mass Preprocessing command required for variable '
                     '{mip_table_id}/{variable_id}'.format(**var_dict))

    msg = ('Running archive command for variable {mip_table_id}/{variable_id}'
           ''.format(**var_dict))
    logger.info(None)
    mass_dest = get_mass_path(var_dict)
    mass_mkdir(mass_dest, simulation=simulation, create_parents=True, exist_ok=True)
    if var_dict['mip_output_files']:
        mass_put(var_dict['mip_output_files'], mass_dest,
                 simulation=simulation,
                 check_mass_location=False)
    else:
        logger.info('All files already found in MASS.')


def x_run_archiving_commands__mutmut_36(var_dict: Dict[str, str], simulation: bool) -> None:
    """
    Run all required archiving commands for this |MIP output variable|.

    :param var_dict: A dictionary containing all the  information specific to this | MIP output variable| required to
        archive the relevant |output netCDF files|.
    :type var_dict: Dict[str, str]
    :param simulation: If true, do not execute MASS commands, but output the command that would be run to the log.
    :type simulation: bool
    """
    logger = logging.getLogger(__name__)

    try:
        preproc_mass_cmd = MASS_PREPROC_CMD[var_dict['mass_status']]
        ret_val = preproc_mass_cmd(var_dict, simulation)
        logger.debug('mass preprocessing for variable'
                     '{mip_table_id}/{variable_id}'.format(**var_dict))
        logger.debug('command: {cmd}'.format(cmd=preproc_mass_cmd))
        logger.debug('output:\n{out}'.format(out=ret_val))
    except KeyError:
        logger.debug('No Mass Preprocessing command required for variable '
                     '{mip_table_id}/{variable_id}'.format(**var_dict))

    msg = ('Running archive command for variable {mip_table_id}/{variable_id}'
           ''.format(**var_dict))
    logger.info(msg)
    mass_dest = None
    mass_mkdir(mass_dest, simulation=simulation, create_parents=True, exist_ok=True)
    if var_dict['mip_output_files']:
        mass_put(var_dict['mip_output_files'], mass_dest,
                 simulation=simulation,
                 check_mass_location=False)
    else:
        logger.info('All files already found in MASS.')


def x_run_archiving_commands__mutmut_37(var_dict: Dict[str, str], simulation: bool) -> None:
    """
    Run all required archiving commands for this |MIP output variable|.

    :param var_dict: A dictionary containing all the  information specific to this | MIP output variable| required to
        archive the relevant |output netCDF files|.
    :type var_dict: Dict[str, str]
    :param simulation: If true, do not execute MASS commands, but output the command that would be run to the log.
    :type simulation: bool
    """
    logger = logging.getLogger(__name__)

    try:
        preproc_mass_cmd = MASS_PREPROC_CMD[var_dict['mass_status']]
        ret_val = preproc_mass_cmd(var_dict, simulation)
        logger.debug('mass preprocessing for variable'
                     '{mip_table_id}/{variable_id}'.format(**var_dict))
        logger.debug('command: {cmd}'.format(cmd=preproc_mass_cmd))
        logger.debug('output:\n{out}'.format(out=ret_val))
    except KeyError:
        logger.debug('No Mass Preprocessing command required for variable '
                     '{mip_table_id}/{variable_id}'.format(**var_dict))

    msg = ('Running archive command for variable {mip_table_id}/{variable_id}'
           ''.format(**var_dict))
    logger.info(msg)
    mass_dest = get_mass_path(None)
    mass_mkdir(mass_dest, simulation=simulation, create_parents=True, exist_ok=True)
    if var_dict['mip_output_files']:
        mass_put(var_dict['mip_output_files'], mass_dest,
                 simulation=simulation,
                 check_mass_location=False)
    else:
        logger.info('All files already found in MASS.')


def x_run_archiving_commands__mutmut_38(var_dict: Dict[str, str], simulation: bool) -> None:
    """
    Run all required archiving commands for this |MIP output variable|.

    :param var_dict: A dictionary containing all the  information specific to this | MIP output variable| required to
        archive the relevant |output netCDF files|.
    :type var_dict: Dict[str, str]
    :param simulation: If true, do not execute MASS commands, but output the command that would be run to the log.
    :type simulation: bool
    """
    logger = logging.getLogger(__name__)

    try:
        preproc_mass_cmd = MASS_PREPROC_CMD[var_dict['mass_status']]
        ret_val = preproc_mass_cmd(var_dict, simulation)
        logger.debug('mass preprocessing for variable'
                     '{mip_table_id}/{variable_id}'.format(**var_dict))
        logger.debug('command: {cmd}'.format(cmd=preproc_mass_cmd))
        logger.debug('output:\n{out}'.format(out=ret_val))
    except KeyError:
        logger.debug('No Mass Preprocessing command required for variable '
                     '{mip_table_id}/{variable_id}'.format(**var_dict))

    msg = ('Running archive command for variable {mip_table_id}/{variable_id}'
           ''.format(**var_dict))
    logger.info(msg)
    mass_dest = get_mass_path(var_dict)
    mass_mkdir(None, simulation=simulation, create_parents=True, exist_ok=True)
    if var_dict['mip_output_files']:
        mass_put(var_dict['mip_output_files'], mass_dest,
                 simulation=simulation,
                 check_mass_location=False)
    else:
        logger.info('All files already found in MASS.')


def x_run_archiving_commands__mutmut_39(var_dict: Dict[str, str], simulation: bool) -> None:
    """
    Run all required archiving commands for this |MIP output variable|.

    :param var_dict: A dictionary containing all the  information specific to this | MIP output variable| required to
        archive the relevant |output netCDF files|.
    :type var_dict: Dict[str, str]
    :param simulation: If true, do not execute MASS commands, but output the command that would be run to the log.
    :type simulation: bool
    """
    logger = logging.getLogger(__name__)

    try:
        preproc_mass_cmd = MASS_PREPROC_CMD[var_dict['mass_status']]
        ret_val = preproc_mass_cmd(var_dict, simulation)
        logger.debug('mass preprocessing for variable'
                     '{mip_table_id}/{variable_id}'.format(**var_dict))
        logger.debug('command: {cmd}'.format(cmd=preproc_mass_cmd))
        logger.debug('output:\n{out}'.format(out=ret_val))
    except KeyError:
        logger.debug('No Mass Preprocessing command required for variable '
                     '{mip_table_id}/{variable_id}'.format(**var_dict))

    msg = ('Running archive command for variable {mip_table_id}/{variable_id}'
           ''.format(**var_dict))
    logger.info(msg)
    mass_dest = get_mass_path(var_dict)
    mass_mkdir(mass_dest, simulation=None, create_parents=True, exist_ok=True)
    if var_dict['mip_output_files']:
        mass_put(var_dict['mip_output_files'], mass_dest,
                 simulation=simulation,
                 check_mass_location=False)
    else:
        logger.info('All files already found in MASS.')


def x_run_archiving_commands__mutmut_40(var_dict: Dict[str, str], simulation: bool) -> None:
    """
    Run all required archiving commands for this |MIP output variable|.

    :param var_dict: A dictionary containing all the  information specific to this | MIP output variable| required to
        archive the relevant |output netCDF files|.
    :type var_dict: Dict[str, str]
    :param simulation: If true, do not execute MASS commands, but output the command that would be run to the log.
    :type simulation: bool
    """
    logger = logging.getLogger(__name__)

    try:
        preproc_mass_cmd = MASS_PREPROC_CMD[var_dict['mass_status']]
        ret_val = preproc_mass_cmd(var_dict, simulation)
        logger.debug('mass preprocessing for variable'
                     '{mip_table_id}/{variable_id}'.format(**var_dict))
        logger.debug('command: {cmd}'.format(cmd=preproc_mass_cmd))
        logger.debug('output:\n{out}'.format(out=ret_val))
    except KeyError:
        logger.debug('No Mass Preprocessing command required for variable '
                     '{mip_table_id}/{variable_id}'.format(**var_dict))

    msg = ('Running archive command for variable {mip_table_id}/{variable_id}'
           ''.format(**var_dict))
    logger.info(msg)
    mass_dest = get_mass_path(var_dict)
    mass_mkdir(mass_dest, simulation=simulation, create_parents=None, exist_ok=True)
    if var_dict['mip_output_files']:
        mass_put(var_dict['mip_output_files'], mass_dest,
                 simulation=simulation,
                 check_mass_location=False)
    else:
        logger.info('All files already found in MASS.')


def x_run_archiving_commands__mutmut_41(var_dict: Dict[str, str], simulation: bool) -> None:
    """
    Run all required archiving commands for this |MIP output variable|.

    :param var_dict: A dictionary containing all the  information specific to this | MIP output variable| required to
        archive the relevant |output netCDF files|.
    :type var_dict: Dict[str, str]
    :param simulation: If true, do not execute MASS commands, but output the command that would be run to the log.
    :type simulation: bool
    """
    logger = logging.getLogger(__name__)

    try:
        preproc_mass_cmd = MASS_PREPROC_CMD[var_dict['mass_status']]
        ret_val = preproc_mass_cmd(var_dict, simulation)
        logger.debug('mass preprocessing for variable'
                     '{mip_table_id}/{variable_id}'.format(**var_dict))
        logger.debug('command: {cmd}'.format(cmd=preproc_mass_cmd))
        logger.debug('output:\n{out}'.format(out=ret_val))
    except KeyError:
        logger.debug('No Mass Preprocessing command required for variable '
                     '{mip_table_id}/{variable_id}'.format(**var_dict))

    msg = ('Running archive command for variable {mip_table_id}/{variable_id}'
           ''.format(**var_dict))
    logger.info(msg)
    mass_dest = get_mass_path(var_dict)
    mass_mkdir(mass_dest, simulation=simulation, create_parents=True, exist_ok=None)
    if var_dict['mip_output_files']:
        mass_put(var_dict['mip_output_files'], mass_dest,
                 simulation=simulation,
                 check_mass_location=False)
    else:
        logger.info('All files already found in MASS.')


def x_run_archiving_commands__mutmut_42(var_dict: Dict[str, str], simulation: bool) -> None:
    """
    Run all required archiving commands for this |MIP output variable|.

    :param var_dict: A dictionary containing all the  information specific to this | MIP output variable| required to
        archive the relevant |output netCDF files|.
    :type var_dict: Dict[str, str]
    :param simulation: If true, do not execute MASS commands, but output the command that would be run to the log.
    :type simulation: bool
    """
    logger = logging.getLogger(__name__)

    try:
        preproc_mass_cmd = MASS_PREPROC_CMD[var_dict['mass_status']]
        ret_val = preproc_mass_cmd(var_dict, simulation)
        logger.debug('mass preprocessing for variable'
                     '{mip_table_id}/{variable_id}'.format(**var_dict))
        logger.debug('command: {cmd}'.format(cmd=preproc_mass_cmd))
        logger.debug('output:\n{out}'.format(out=ret_val))
    except KeyError:
        logger.debug('No Mass Preprocessing command required for variable '
                     '{mip_table_id}/{variable_id}'.format(**var_dict))

    msg = ('Running archive command for variable {mip_table_id}/{variable_id}'
           ''.format(**var_dict))
    logger.info(msg)
    mass_dest = get_mass_path(var_dict)
    mass_mkdir(simulation=simulation, create_parents=True, exist_ok=True)
    if var_dict['mip_output_files']:
        mass_put(var_dict['mip_output_files'], mass_dest,
                 simulation=simulation,
                 check_mass_location=False)
    else:
        logger.info('All files already found in MASS.')


def x_run_archiving_commands__mutmut_43(var_dict: Dict[str, str], simulation: bool) -> None:
    """
    Run all required archiving commands for this |MIP output variable|.

    :param var_dict: A dictionary containing all the  information specific to this | MIP output variable| required to
        archive the relevant |output netCDF files|.
    :type var_dict: Dict[str, str]
    :param simulation: If true, do not execute MASS commands, but output the command that would be run to the log.
    :type simulation: bool
    """
    logger = logging.getLogger(__name__)

    try:
        preproc_mass_cmd = MASS_PREPROC_CMD[var_dict['mass_status']]
        ret_val = preproc_mass_cmd(var_dict, simulation)
        logger.debug('mass preprocessing for variable'
                     '{mip_table_id}/{variable_id}'.format(**var_dict))
        logger.debug('command: {cmd}'.format(cmd=preproc_mass_cmd))
        logger.debug('output:\n{out}'.format(out=ret_val))
    except KeyError:
        logger.debug('No Mass Preprocessing command required for variable '
                     '{mip_table_id}/{variable_id}'.format(**var_dict))

    msg = ('Running archive command for variable {mip_table_id}/{variable_id}'
           ''.format(**var_dict))
    logger.info(msg)
    mass_dest = get_mass_path(var_dict)
    mass_mkdir(mass_dest, create_parents=True, exist_ok=True)
    if var_dict['mip_output_files']:
        mass_put(var_dict['mip_output_files'], mass_dest,
                 simulation=simulation,
                 check_mass_location=False)
    else:
        logger.info('All files already found in MASS.')


def x_run_archiving_commands__mutmut_44(var_dict: Dict[str, str], simulation: bool) -> None:
    """
    Run all required archiving commands for this |MIP output variable|.

    :param var_dict: A dictionary containing all the  information specific to this | MIP output variable| required to
        archive the relevant |output netCDF files|.
    :type var_dict: Dict[str, str]
    :param simulation: If true, do not execute MASS commands, but output the command that would be run to the log.
    :type simulation: bool
    """
    logger = logging.getLogger(__name__)

    try:
        preproc_mass_cmd = MASS_PREPROC_CMD[var_dict['mass_status']]
        ret_val = preproc_mass_cmd(var_dict, simulation)
        logger.debug('mass preprocessing for variable'
                     '{mip_table_id}/{variable_id}'.format(**var_dict))
        logger.debug('command: {cmd}'.format(cmd=preproc_mass_cmd))
        logger.debug('output:\n{out}'.format(out=ret_val))
    except KeyError:
        logger.debug('No Mass Preprocessing command required for variable '
                     '{mip_table_id}/{variable_id}'.format(**var_dict))

    msg = ('Running archive command for variable {mip_table_id}/{variable_id}'
           ''.format(**var_dict))
    logger.info(msg)
    mass_dest = get_mass_path(var_dict)
    mass_mkdir(mass_dest, simulation=simulation, exist_ok=True)
    if var_dict['mip_output_files']:
        mass_put(var_dict['mip_output_files'], mass_dest,
                 simulation=simulation,
                 check_mass_location=False)
    else:
        logger.info('All files already found in MASS.')


def x_run_archiving_commands__mutmut_45(var_dict: Dict[str, str], simulation: bool) -> None:
    """
    Run all required archiving commands for this |MIP output variable|.

    :param var_dict: A dictionary containing all the  information specific to this | MIP output variable| required to
        archive the relevant |output netCDF files|.
    :type var_dict: Dict[str, str]
    :param simulation: If true, do not execute MASS commands, but output the command that would be run to the log.
    :type simulation: bool
    """
    logger = logging.getLogger(__name__)

    try:
        preproc_mass_cmd = MASS_PREPROC_CMD[var_dict['mass_status']]
        ret_val = preproc_mass_cmd(var_dict, simulation)
        logger.debug('mass preprocessing for variable'
                     '{mip_table_id}/{variable_id}'.format(**var_dict))
        logger.debug('command: {cmd}'.format(cmd=preproc_mass_cmd))
        logger.debug('output:\n{out}'.format(out=ret_val))
    except KeyError:
        logger.debug('No Mass Preprocessing command required for variable '
                     '{mip_table_id}/{variable_id}'.format(**var_dict))

    msg = ('Running archive command for variable {mip_table_id}/{variable_id}'
           ''.format(**var_dict))
    logger.info(msg)
    mass_dest = get_mass_path(var_dict)
    mass_mkdir(mass_dest, simulation=simulation, create_parents=True, )
    if var_dict['mip_output_files']:
        mass_put(var_dict['mip_output_files'], mass_dest,
                 simulation=simulation,
                 check_mass_location=False)
    else:
        logger.info('All files already found in MASS.')


def x_run_archiving_commands__mutmut_46(var_dict: Dict[str, str], simulation: bool) -> None:
    """
    Run all required archiving commands for this |MIP output variable|.

    :param var_dict: A dictionary containing all the  information specific to this | MIP output variable| required to
        archive the relevant |output netCDF files|.
    :type var_dict: Dict[str, str]
    :param simulation: If true, do not execute MASS commands, but output the command that would be run to the log.
    :type simulation: bool
    """
    logger = logging.getLogger(__name__)

    try:
        preproc_mass_cmd = MASS_PREPROC_CMD[var_dict['mass_status']]
        ret_val = preproc_mass_cmd(var_dict, simulation)
        logger.debug('mass preprocessing for variable'
                     '{mip_table_id}/{variable_id}'.format(**var_dict))
        logger.debug('command: {cmd}'.format(cmd=preproc_mass_cmd))
        logger.debug('output:\n{out}'.format(out=ret_val))
    except KeyError:
        logger.debug('No Mass Preprocessing command required for variable '
                     '{mip_table_id}/{variable_id}'.format(**var_dict))

    msg = ('Running archive command for variable {mip_table_id}/{variable_id}'
           ''.format(**var_dict))
    logger.info(msg)
    mass_dest = get_mass_path(var_dict)
    mass_mkdir(mass_dest, simulation=simulation, create_parents=False, exist_ok=True)
    if var_dict['mip_output_files']:
        mass_put(var_dict['mip_output_files'], mass_dest,
                 simulation=simulation,
                 check_mass_location=False)
    else:
        logger.info('All files already found in MASS.')


def x_run_archiving_commands__mutmut_47(var_dict: Dict[str, str], simulation: bool) -> None:
    """
    Run all required archiving commands for this |MIP output variable|.

    :param var_dict: A dictionary containing all the  information specific to this | MIP output variable| required to
        archive the relevant |output netCDF files|.
    :type var_dict: Dict[str, str]
    :param simulation: If true, do not execute MASS commands, but output the command that would be run to the log.
    :type simulation: bool
    """
    logger = logging.getLogger(__name__)

    try:
        preproc_mass_cmd = MASS_PREPROC_CMD[var_dict['mass_status']]
        ret_val = preproc_mass_cmd(var_dict, simulation)
        logger.debug('mass preprocessing for variable'
                     '{mip_table_id}/{variable_id}'.format(**var_dict))
        logger.debug('command: {cmd}'.format(cmd=preproc_mass_cmd))
        logger.debug('output:\n{out}'.format(out=ret_val))
    except KeyError:
        logger.debug('No Mass Preprocessing command required for variable '
                     '{mip_table_id}/{variable_id}'.format(**var_dict))

    msg = ('Running archive command for variable {mip_table_id}/{variable_id}'
           ''.format(**var_dict))
    logger.info(msg)
    mass_dest = get_mass_path(var_dict)
    mass_mkdir(mass_dest, simulation=simulation, create_parents=True, exist_ok=False)
    if var_dict['mip_output_files']:
        mass_put(var_dict['mip_output_files'], mass_dest,
                 simulation=simulation,
                 check_mass_location=False)
    else:
        logger.info('All files already found in MASS.')


def x_run_archiving_commands__mutmut_48(var_dict: Dict[str, str], simulation: bool) -> None:
    """
    Run all required archiving commands for this |MIP output variable|.

    :param var_dict: A dictionary containing all the  information specific to this | MIP output variable| required to
        archive the relevant |output netCDF files|.
    :type var_dict: Dict[str, str]
    :param simulation: If true, do not execute MASS commands, but output the command that would be run to the log.
    :type simulation: bool
    """
    logger = logging.getLogger(__name__)

    try:
        preproc_mass_cmd = MASS_PREPROC_CMD[var_dict['mass_status']]
        ret_val = preproc_mass_cmd(var_dict, simulation)
        logger.debug('mass preprocessing for variable'
                     '{mip_table_id}/{variable_id}'.format(**var_dict))
        logger.debug('command: {cmd}'.format(cmd=preproc_mass_cmd))
        logger.debug('output:\n{out}'.format(out=ret_val))
    except KeyError:
        logger.debug('No Mass Preprocessing command required for variable '
                     '{mip_table_id}/{variable_id}'.format(**var_dict))

    msg = ('Running archive command for variable {mip_table_id}/{variable_id}'
           ''.format(**var_dict))
    logger.info(msg)
    mass_dest = get_mass_path(var_dict)
    mass_mkdir(mass_dest, simulation=simulation, create_parents=True, exist_ok=True)
    if var_dict['XXmip_output_filesXX']:
        mass_put(var_dict['mip_output_files'], mass_dest,
                 simulation=simulation,
                 check_mass_location=False)
    else:
        logger.info('All files already found in MASS.')


def x_run_archiving_commands__mutmut_49(var_dict: Dict[str, str], simulation: bool) -> None:
    """
    Run all required archiving commands for this |MIP output variable|.

    :param var_dict: A dictionary containing all the  information specific to this | MIP output variable| required to
        archive the relevant |output netCDF files|.
    :type var_dict: Dict[str, str]
    :param simulation: If true, do not execute MASS commands, but output the command that would be run to the log.
    :type simulation: bool
    """
    logger = logging.getLogger(__name__)

    try:
        preproc_mass_cmd = MASS_PREPROC_CMD[var_dict['mass_status']]
        ret_val = preproc_mass_cmd(var_dict, simulation)
        logger.debug('mass preprocessing for variable'
                     '{mip_table_id}/{variable_id}'.format(**var_dict))
        logger.debug('command: {cmd}'.format(cmd=preproc_mass_cmd))
        logger.debug('output:\n{out}'.format(out=ret_val))
    except KeyError:
        logger.debug('No Mass Preprocessing command required for variable '
                     '{mip_table_id}/{variable_id}'.format(**var_dict))

    msg = ('Running archive command for variable {mip_table_id}/{variable_id}'
           ''.format(**var_dict))
    logger.info(msg)
    mass_dest = get_mass_path(var_dict)
    mass_mkdir(mass_dest, simulation=simulation, create_parents=True, exist_ok=True)
    if var_dict['MIP_OUTPUT_FILES']:
        mass_put(var_dict['mip_output_files'], mass_dest,
                 simulation=simulation,
                 check_mass_location=False)
    else:
        logger.info('All files already found in MASS.')


def x_run_archiving_commands__mutmut_50(var_dict: Dict[str, str], simulation: bool) -> None:
    """
    Run all required archiving commands for this |MIP output variable|.

    :param var_dict: A dictionary containing all the  information specific to this | MIP output variable| required to
        archive the relevant |output netCDF files|.
    :type var_dict: Dict[str, str]
    :param simulation: If true, do not execute MASS commands, but output the command that would be run to the log.
    :type simulation: bool
    """
    logger = logging.getLogger(__name__)

    try:
        preproc_mass_cmd = MASS_PREPROC_CMD[var_dict['mass_status']]
        ret_val = preproc_mass_cmd(var_dict, simulation)
        logger.debug('mass preprocessing for variable'
                     '{mip_table_id}/{variable_id}'.format(**var_dict))
        logger.debug('command: {cmd}'.format(cmd=preproc_mass_cmd))
        logger.debug('output:\n{out}'.format(out=ret_val))
    except KeyError:
        logger.debug('No Mass Preprocessing command required for variable '
                     '{mip_table_id}/{variable_id}'.format(**var_dict))

    msg = ('Running archive command for variable {mip_table_id}/{variable_id}'
           ''.format(**var_dict))
    logger.info(msg)
    mass_dest = get_mass_path(var_dict)
    mass_mkdir(mass_dest, simulation=simulation, create_parents=True, exist_ok=True)
    if var_dict['mip_output_files']:
        mass_put(None, mass_dest,
                 simulation=simulation,
                 check_mass_location=False)
    else:
        logger.info('All files already found in MASS.')


def x_run_archiving_commands__mutmut_51(var_dict: Dict[str, str], simulation: bool) -> None:
    """
    Run all required archiving commands for this |MIP output variable|.

    :param var_dict: A dictionary containing all the  information specific to this | MIP output variable| required to
        archive the relevant |output netCDF files|.
    :type var_dict: Dict[str, str]
    :param simulation: If true, do not execute MASS commands, but output the command that would be run to the log.
    :type simulation: bool
    """
    logger = logging.getLogger(__name__)

    try:
        preproc_mass_cmd = MASS_PREPROC_CMD[var_dict['mass_status']]
        ret_val = preproc_mass_cmd(var_dict, simulation)
        logger.debug('mass preprocessing for variable'
                     '{mip_table_id}/{variable_id}'.format(**var_dict))
        logger.debug('command: {cmd}'.format(cmd=preproc_mass_cmd))
        logger.debug('output:\n{out}'.format(out=ret_val))
    except KeyError:
        logger.debug('No Mass Preprocessing command required for variable '
                     '{mip_table_id}/{variable_id}'.format(**var_dict))

    msg = ('Running archive command for variable {mip_table_id}/{variable_id}'
           ''.format(**var_dict))
    logger.info(msg)
    mass_dest = get_mass_path(var_dict)
    mass_mkdir(mass_dest, simulation=simulation, create_parents=True, exist_ok=True)
    if var_dict['mip_output_files']:
        mass_put(var_dict['mip_output_files'], None,
                 simulation=simulation,
                 check_mass_location=False)
    else:
        logger.info('All files already found in MASS.')


def x_run_archiving_commands__mutmut_52(var_dict: Dict[str, str], simulation: bool) -> None:
    """
    Run all required archiving commands for this |MIP output variable|.

    :param var_dict: A dictionary containing all the  information specific to this | MIP output variable| required to
        archive the relevant |output netCDF files|.
    :type var_dict: Dict[str, str]
    :param simulation: If true, do not execute MASS commands, but output the command that would be run to the log.
    :type simulation: bool
    """
    logger = logging.getLogger(__name__)

    try:
        preproc_mass_cmd = MASS_PREPROC_CMD[var_dict['mass_status']]
        ret_val = preproc_mass_cmd(var_dict, simulation)
        logger.debug('mass preprocessing for variable'
                     '{mip_table_id}/{variable_id}'.format(**var_dict))
        logger.debug('command: {cmd}'.format(cmd=preproc_mass_cmd))
        logger.debug('output:\n{out}'.format(out=ret_val))
    except KeyError:
        logger.debug('No Mass Preprocessing command required for variable '
                     '{mip_table_id}/{variable_id}'.format(**var_dict))

    msg = ('Running archive command for variable {mip_table_id}/{variable_id}'
           ''.format(**var_dict))
    logger.info(msg)
    mass_dest = get_mass_path(var_dict)
    mass_mkdir(mass_dest, simulation=simulation, create_parents=True, exist_ok=True)
    if var_dict['mip_output_files']:
        mass_put(var_dict['mip_output_files'], mass_dest,
                 simulation=None,
                 check_mass_location=False)
    else:
        logger.info('All files already found in MASS.')


def x_run_archiving_commands__mutmut_53(var_dict: Dict[str, str], simulation: bool) -> None:
    """
    Run all required archiving commands for this |MIP output variable|.

    :param var_dict: A dictionary containing all the  information specific to this | MIP output variable| required to
        archive the relevant |output netCDF files|.
    :type var_dict: Dict[str, str]
    :param simulation: If true, do not execute MASS commands, but output the command that would be run to the log.
    :type simulation: bool
    """
    logger = logging.getLogger(__name__)

    try:
        preproc_mass_cmd = MASS_PREPROC_CMD[var_dict['mass_status']]
        ret_val = preproc_mass_cmd(var_dict, simulation)
        logger.debug('mass preprocessing for variable'
                     '{mip_table_id}/{variable_id}'.format(**var_dict))
        logger.debug('command: {cmd}'.format(cmd=preproc_mass_cmd))
        logger.debug('output:\n{out}'.format(out=ret_val))
    except KeyError:
        logger.debug('No Mass Preprocessing command required for variable '
                     '{mip_table_id}/{variable_id}'.format(**var_dict))

    msg = ('Running archive command for variable {mip_table_id}/{variable_id}'
           ''.format(**var_dict))
    logger.info(msg)
    mass_dest = get_mass_path(var_dict)
    mass_mkdir(mass_dest, simulation=simulation, create_parents=True, exist_ok=True)
    if var_dict['mip_output_files']:
        mass_put(var_dict['mip_output_files'], mass_dest,
                 simulation=simulation,
                 check_mass_location=None)
    else:
        logger.info('All files already found in MASS.')


def x_run_archiving_commands__mutmut_54(var_dict: Dict[str, str], simulation: bool) -> None:
    """
    Run all required archiving commands for this |MIP output variable|.

    :param var_dict: A dictionary containing all the  information specific to this | MIP output variable| required to
        archive the relevant |output netCDF files|.
    :type var_dict: Dict[str, str]
    :param simulation: If true, do not execute MASS commands, but output the command that would be run to the log.
    :type simulation: bool
    """
    logger = logging.getLogger(__name__)

    try:
        preproc_mass_cmd = MASS_PREPROC_CMD[var_dict['mass_status']]
        ret_val = preproc_mass_cmd(var_dict, simulation)
        logger.debug('mass preprocessing for variable'
                     '{mip_table_id}/{variable_id}'.format(**var_dict))
        logger.debug('command: {cmd}'.format(cmd=preproc_mass_cmd))
        logger.debug('output:\n{out}'.format(out=ret_val))
    except KeyError:
        logger.debug('No Mass Preprocessing command required for variable '
                     '{mip_table_id}/{variable_id}'.format(**var_dict))

    msg = ('Running archive command for variable {mip_table_id}/{variable_id}'
           ''.format(**var_dict))
    logger.info(msg)
    mass_dest = get_mass_path(var_dict)
    mass_mkdir(mass_dest, simulation=simulation, create_parents=True, exist_ok=True)
    if var_dict['mip_output_files']:
        mass_put(mass_dest,
                 simulation=simulation,
                 check_mass_location=False)
    else:
        logger.info('All files already found in MASS.')


def x_run_archiving_commands__mutmut_55(var_dict: Dict[str, str], simulation: bool) -> None:
    """
    Run all required archiving commands for this |MIP output variable|.

    :param var_dict: A dictionary containing all the  information specific to this | MIP output variable| required to
        archive the relevant |output netCDF files|.
    :type var_dict: Dict[str, str]
    :param simulation: If true, do not execute MASS commands, but output the command that would be run to the log.
    :type simulation: bool
    """
    logger = logging.getLogger(__name__)

    try:
        preproc_mass_cmd = MASS_PREPROC_CMD[var_dict['mass_status']]
        ret_val = preproc_mass_cmd(var_dict, simulation)
        logger.debug('mass preprocessing for variable'
                     '{mip_table_id}/{variable_id}'.format(**var_dict))
        logger.debug('command: {cmd}'.format(cmd=preproc_mass_cmd))
        logger.debug('output:\n{out}'.format(out=ret_val))
    except KeyError:
        logger.debug('No Mass Preprocessing command required for variable '
                     '{mip_table_id}/{variable_id}'.format(**var_dict))

    msg = ('Running archive command for variable {mip_table_id}/{variable_id}'
           ''.format(**var_dict))
    logger.info(msg)
    mass_dest = get_mass_path(var_dict)
    mass_mkdir(mass_dest, simulation=simulation, create_parents=True, exist_ok=True)
    if var_dict['mip_output_files']:
        mass_put(var_dict['mip_output_files'], simulation=simulation,
                 check_mass_location=False)
    else:
        logger.info('All files already found in MASS.')


def x_run_archiving_commands__mutmut_56(var_dict: Dict[str, str], simulation: bool) -> None:
    """
    Run all required archiving commands for this |MIP output variable|.

    :param var_dict: A dictionary containing all the  information specific to this | MIP output variable| required to
        archive the relevant |output netCDF files|.
    :type var_dict: Dict[str, str]
    :param simulation: If true, do not execute MASS commands, but output the command that would be run to the log.
    :type simulation: bool
    """
    logger = logging.getLogger(__name__)

    try:
        preproc_mass_cmd = MASS_PREPROC_CMD[var_dict['mass_status']]
        ret_val = preproc_mass_cmd(var_dict, simulation)
        logger.debug('mass preprocessing for variable'
                     '{mip_table_id}/{variable_id}'.format(**var_dict))
        logger.debug('command: {cmd}'.format(cmd=preproc_mass_cmd))
        logger.debug('output:\n{out}'.format(out=ret_val))
    except KeyError:
        logger.debug('No Mass Preprocessing command required for variable '
                     '{mip_table_id}/{variable_id}'.format(**var_dict))

    msg = ('Running archive command for variable {mip_table_id}/{variable_id}'
           ''.format(**var_dict))
    logger.info(msg)
    mass_dest = get_mass_path(var_dict)
    mass_mkdir(mass_dest, simulation=simulation, create_parents=True, exist_ok=True)
    if var_dict['mip_output_files']:
        mass_put(var_dict['mip_output_files'], mass_dest,
                 check_mass_location=False)
    else:
        logger.info('All files already found in MASS.')


def x_run_archiving_commands__mutmut_57(var_dict: Dict[str, str], simulation: bool) -> None:
    """
    Run all required archiving commands for this |MIP output variable|.

    :param var_dict: A dictionary containing all the  information specific to this | MIP output variable| required to
        archive the relevant |output netCDF files|.
    :type var_dict: Dict[str, str]
    :param simulation: If true, do not execute MASS commands, but output the command that would be run to the log.
    :type simulation: bool
    """
    logger = logging.getLogger(__name__)

    try:
        preproc_mass_cmd = MASS_PREPROC_CMD[var_dict['mass_status']]
        ret_val = preproc_mass_cmd(var_dict, simulation)
        logger.debug('mass preprocessing for variable'
                     '{mip_table_id}/{variable_id}'.format(**var_dict))
        logger.debug('command: {cmd}'.format(cmd=preproc_mass_cmd))
        logger.debug('output:\n{out}'.format(out=ret_val))
    except KeyError:
        logger.debug('No Mass Preprocessing command required for variable '
                     '{mip_table_id}/{variable_id}'.format(**var_dict))

    msg = ('Running archive command for variable {mip_table_id}/{variable_id}'
           ''.format(**var_dict))
    logger.info(msg)
    mass_dest = get_mass_path(var_dict)
    mass_mkdir(mass_dest, simulation=simulation, create_parents=True, exist_ok=True)
    if var_dict['mip_output_files']:
        mass_put(var_dict['mip_output_files'], mass_dest,
                 simulation=simulation,
                 )
    else:
        logger.info('All files already found in MASS.')


def x_run_archiving_commands__mutmut_58(var_dict: Dict[str, str], simulation: bool) -> None:
    """
    Run all required archiving commands for this |MIP output variable|.

    :param var_dict: A dictionary containing all the  information specific to this | MIP output variable| required to
        archive the relevant |output netCDF files|.
    :type var_dict: Dict[str, str]
    :param simulation: If true, do not execute MASS commands, but output the command that would be run to the log.
    :type simulation: bool
    """
    logger = logging.getLogger(__name__)

    try:
        preproc_mass_cmd = MASS_PREPROC_CMD[var_dict['mass_status']]
        ret_val = preproc_mass_cmd(var_dict, simulation)
        logger.debug('mass preprocessing for variable'
                     '{mip_table_id}/{variable_id}'.format(**var_dict))
        logger.debug('command: {cmd}'.format(cmd=preproc_mass_cmd))
        logger.debug('output:\n{out}'.format(out=ret_val))
    except KeyError:
        logger.debug('No Mass Preprocessing command required for variable '
                     '{mip_table_id}/{variable_id}'.format(**var_dict))

    msg = ('Running archive command for variable {mip_table_id}/{variable_id}'
           ''.format(**var_dict))
    logger.info(msg)
    mass_dest = get_mass_path(var_dict)
    mass_mkdir(mass_dest, simulation=simulation, create_parents=True, exist_ok=True)
    if var_dict['mip_output_files']:
        mass_put(var_dict['XXmip_output_filesXX'], mass_dest,
                 simulation=simulation,
                 check_mass_location=False)
    else:
        logger.info('All files already found in MASS.')


def x_run_archiving_commands__mutmut_59(var_dict: Dict[str, str], simulation: bool) -> None:
    """
    Run all required archiving commands for this |MIP output variable|.

    :param var_dict: A dictionary containing all the  information specific to this | MIP output variable| required to
        archive the relevant |output netCDF files|.
    :type var_dict: Dict[str, str]
    :param simulation: If true, do not execute MASS commands, but output the command that would be run to the log.
    :type simulation: bool
    """
    logger = logging.getLogger(__name__)

    try:
        preproc_mass_cmd = MASS_PREPROC_CMD[var_dict['mass_status']]
        ret_val = preproc_mass_cmd(var_dict, simulation)
        logger.debug('mass preprocessing for variable'
                     '{mip_table_id}/{variable_id}'.format(**var_dict))
        logger.debug('command: {cmd}'.format(cmd=preproc_mass_cmd))
        logger.debug('output:\n{out}'.format(out=ret_val))
    except KeyError:
        logger.debug('No Mass Preprocessing command required for variable '
                     '{mip_table_id}/{variable_id}'.format(**var_dict))

    msg = ('Running archive command for variable {mip_table_id}/{variable_id}'
           ''.format(**var_dict))
    logger.info(msg)
    mass_dest = get_mass_path(var_dict)
    mass_mkdir(mass_dest, simulation=simulation, create_parents=True, exist_ok=True)
    if var_dict['mip_output_files']:
        mass_put(var_dict['MIP_OUTPUT_FILES'], mass_dest,
                 simulation=simulation,
                 check_mass_location=False)
    else:
        logger.info('All files already found in MASS.')


def x_run_archiving_commands__mutmut_60(var_dict: Dict[str, str], simulation: bool) -> None:
    """
    Run all required archiving commands for this |MIP output variable|.

    :param var_dict: A dictionary containing all the  information specific to this | MIP output variable| required to
        archive the relevant |output netCDF files|.
    :type var_dict: Dict[str, str]
    :param simulation: If true, do not execute MASS commands, but output the command that would be run to the log.
    :type simulation: bool
    """
    logger = logging.getLogger(__name__)

    try:
        preproc_mass_cmd = MASS_PREPROC_CMD[var_dict['mass_status']]
        ret_val = preproc_mass_cmd(var_dict, simulation)
        logger.debug('mass preprocessing for variable'
                     '{mip_table_id}/{variable_id}'.format(**var_dict))
        logger.debug('command: {cmd}'.format(cmd=preproc_mass_cmd))
        logger.debug('output:\n{out}'.format(out=ret_val))
    except KeyError:
        logger.debug('No Mass Preprocessing command required for variable '
                     '{mip_table_id}/{variable_id}'.format(**var_dict))

    msg = ('Running archive command for variable {mip_table_id}/{variable_id}'
           ''.format(**var_dict))
    logger.info(msg)
    mass_dest = get_mass_path(var_dict)
    mass_mkdir(mass_dest, simulation=simulation, create_parents=True, exist_ok=True)
    if var_dict['mip_output_files']:
        mass_put(var_dict['mip_output_files'], mass_dest,
                 simulation=simulation,
                 check_mass_location=True)
    else:
        logger.info('All files already found in MASS.')


def x_run_archiving_commands__mutmut_61(var_dict: Dict[str, str], simulation: bool) -> None:
    """
    Run all required archiving commands for this |MIP output variable|.

    :param var_dict: A dictionary containing all the  information specific to this | MIP output variable| required to
        archive the relevant |output netCDF files|.
    :type var_dict: Dict[str, str]
    :param simulation: If true, do not execute MASS commands, but output the command that would be run to the log.
    :type simulation: bool
    """
    logger = logging.getLogger(__name__)

    try:
        preproc_mass_cmd = MASS_PREPROC_CMD[var_dict['mass_status']]
        ret_val = preproc_mass_cmd(var_dict, simulation)
        logger.debug('mass preprocessing for variable'
                     '{mip_table_id}/{variable_id}'.format(**var_dict))
        logger.debug('command: {cmd}'.format(cmd=preproc_mass_cmd))
        logger.debug('output:\n{out}'.format(out=ret_val))
    except KeyError:
        logger.debug('No Mass Preprocessing command required for variable '
                     '{mip_table_id}/{variable_id}'.format(**var_dict))

    msg = ('Running archive command for variable {mip_table_id}/{variable_id}'
           ''.format(**var_dict))
    logger.info(msg)
    mass_dest = get_mass_path(var_dict)
    mass_mkdir(mass_dest, simulation=simulation, create_parents=True, exist_ok=True)
    if var_dict['mip_output_files']:
        mass_put(var_dict['mip_output_files'], mass_dest,
                 simulation=simulation,
                 check_mass_location=False)
    else:
        logger.info(None)


def x_run_archiving_commands__mutmut_62(var_dict: Dict[str, str], simulation: bool) -> None:
    """
    Run all required archiving commands for this |MIP output variable|.

    :param var_dict: A dictionary containing all the  information specific to this | MIP output variable| required to
        archive the relevant |output netCDF files|.
    :type var_dict: Dict[str, str]
    :param simulation: If true, do not execute MASS commands, but output the command that would be run to the log.
    :type simulation: bool
    """
    logger = logging.getLogger(__name__)

    try:
        preproc_mass_cmd = MASS_PREPROC_CMD[var_dict['mass_status']]
        ret_val = preproc_mass_cmd(var_dict, simulation)
        logger.debug('mass preprocessing for variable'
                     '{mip_table_id}/{variable_id}'.format(**var_dict))
        logger.debug('command: {cmd}'.format(cmd=preproc_mass_cmd))
        logger.debug('output:\n{out}'.format(out=ret_val))
    except KeyError:
        logger.debug('No Mass Preprocessing command required for variable '
                     '{mip_table_id}/{variable_id}'.format(**var_dict))

    msg = ('Running archive command for variable {mip_table_id}/{variable_id}'
           ''.format(**var_dict))
    logger.info(msg)
    mass_dest = get_mass_path(var_dict)
    mass_mkdir(mass_dest, simulation=simulation, create_parents=True, exist_ok=True)
    if var_dict['mip_output_files']:
        mass_put(var_dict['mip_output_files'], mass_dest,
                 simulation=simulation,
                 check_mass_location=False)
    else:
        logger.info('XXAll files already found in MASS.XX')


def x_run_archiving_commands__mutmut_63(var_dict: Dict[str, str], simulation: bool) -> None:
    """
    Run all required archiving commands for this |MIP output variable|.

    :param var_dict: A dictionary containing all the  information specific to this | MIP output variable| required to
        archive the relevant |output netCDF files|.
    :type var_dict: Dict[str, str]
    :param simulation: If true, do not execute MASS commands, but output the command that would be run to the log.
    :type simulation: bool
    """
    logger = logging.getLogger(__name__)

    try:
        preproc_mass_cmd = MASS_PREPROC_CMD[var_dict['mass_status']]
        ret_val = preproc_mass_cmd(var_dict, simulation)
        logger.debug('mass preprocessing for variable'
                     '{mip_table_id}/{variable_id}'.format(**var_dict))
        logger.debug('command: {cmd}'.format(cmd=preproc_mass_cmd))
        logger.debug('output:\n{out}'.format(out=ret_val))
    except KeyError:
        logger.debug('No Mass Preprocessing command required for variable '
                     '{mip_table_id}/{variable_id}'.format(**var_dict))

    msg = ('Running archive command for variable {mip_table_id}/{variable_id}'
           ''.format(**var_dict))
    logger.info(msg)
    mass_dest = get_mass_path(var_dict)
    mass_mkdir(mass_dest, simulation=simulation, create_parents=True, exist_ok=True)
    if var_dict['mip_output_files']:
        mass_put(var_dict['mip_output_files'], mass_dest,
                 simulation=simulation,
                 check_mass_location=False)
    else:
        logger.info('all files already found in mass.')


def x_run_archiving_commands__mutmut_64(var_dict: Dict[str, str], simulation: bool) -> None:
    """
    Run all required archiving commands for this |MIP output variable|.

    :param var_dict: A dictionary containing all the  information specific to this | MIP output variable| required to
        archive the relevant |output netCDF files|.
    :type var_dict: Dict[str, str]
    :param simulation: If true, do not execute MASS commands, but output the command that would be run to the log.
    :type simulation: bool
    """
    logger = logging.getLogger(__name__)

    try:
        preproc_mass_cmd = MASS_PREPROC_CMD[var_dict['mass_status']]
        ret_val = preproc_mass_cmd(var_dict, simulation)
        logger.debug('mass preprocessing for variable'
                     '{mip_table_id}/{variable_id}'.format(**var_dict))
        logger.debug('command: {cmd}'.format(cmd=preproc_mass_cmd))
        logger.debug('output:\n{out}'.format(out=ret_val))
    except KeyError:
        logger.debug('No Mass Preprocessing command required for variable '
                     '{mip_table_id}/{variable_id}'.format(**var_dict))

    msg = ('Running archive command for variable {mip_table_id}/{variable_id}'
           ''.format(**var_dict))
    logger.info(msg)
    mass_dest = get_mass_path(var_dict)
    mass_mkdir(mass_dest, simulation=simulation, create_parents=True, exist_ok=True)
    if var_dict['mip_output_files']:
        mass_put(var_dict['mip_output_files'], mass_dest,
                 simulation=simulation,
                 check_mass_location=False)
    else:
        logger.info('ALL FILES ALREADY FOUND IN MASS.')

x_run_archiving_commands__mutmut_mutants : ClassVar[MutantDict] = {
'x_run_archiving_commands__mutmut_1': x_run_archiving_commands__mutmut_1, 
    'x_run_archiving_commands__mutmut_2': x_run_archiving_commands__mutmut_2, 
    'x_run_archiving_commands__mutmut_3': x_run_archiving_commands__mutmut_3, 
    'x_run_archiving_commands__mutmut_4': x_run_archiving_commands__mutmut_4, 
    'x_run_archiving_commands__mutmut_5': x_run_archiving_commands__mutmut_5, 
    'x_run_archiving_commands__mutmut_6': x_run_archiving_commands__mutmut_6, 
    'x_run_archiving_commands__mutmut_7': x_run_archiving_commands__mutmut_7, 
    'x_run_archiving_commands__mutmut_8': x_run_archiving_commands__mutmut_8, 
    'x_run_archiving_commands__mutmut_9': x_run_archiving_commands__mutmut_9, 
    'x_run_archiving_commands__mutmut_10': x_run_archiving_commands__mutmut_10, 
    'x_run_archiving_commands__mutmut_11': x_run_archiving_commands__mutmut_11, 
    'x_run_archiving_commands__mutmut_12': x_run_archiving_commands__mutmut_12, 
    'x_run_archiving_commands__mutmut_13': x_run_archiving_commands__mutmut_13, 
    'x_run_archiving_commands__mutmut_14': x_run_archiving_commands__mutmut_14, 
    'x_run_archiving_commands__mutmut_15': x_run_archiving_commands__mutmut_15, 
    'x_run_archiving_commands__mutmut_16': x_run_archiving_commands__mutmut_16, 
    'x_run_archiving_commands__mutmut_17': x_run_archiving_commands__mutmut_17, 
    'x_run_archiving_commands__mutmut_18': x_run_archiving_commands__mutmut_18, 
    'x_run_archiving_commands__mutmut_19': x_run_archiving_commands__mutmut_19, 
    'x_run_archiving_commands__mutmut_20': x_run_archiving_commands__mutmut_20, 
    'x_run_archiving_commands__mutmut_21': x_run_archiving_commands__mutmut_21, 
    'x_run_archiving_commands__mutmut_22': x_run_archiving_commands__mutmut_22, 
    'x_run_archiving_commands__mutmut_23': x_run_archiving_commands__mutmut_23, 
    'x_run_archiving_commands__mutmut_24': x_run_archiving_commands__mutmut_24, 
    'x_run_archiving_commands__mutmut_25': x_run_archiving_commands__mutmut_25, 
    'x_run_archiving_commands__mutmut_26': x_run_archiving_commands__mutmut_26, 
    'x_run_archiving_commands__mutmut_27': x_run_archiving_commands__mutmut_27, 
    'x_run_archiving_commands__mutmut_28': x_run_archiving_commands__mutmut_28, 
    'x_run_archiving_commands__mutmut_29': x_run_archiving_commands__mutmut_29, 
    'x_run_archiving_commands__mutmut_30': x_run_archiving_commands__mutmut_30, 
    'x_run_archiving_commands__mutmut_31': x_run_archiving_commands__mutmut_31, 
    'x_run_archiving_commands__mutmut_32': x_run_archiving_commands__mutmut_32, 
    'x_run_archiving_commands__mutmut_33': x_run_archiving_commands__mutmut_33, 
    'x_run_archiving_commands__mutmut_34': x_run_archiving_commands__mutmut_34, 
    'x_run_archiving_commands__mutmut_35': x_run_archiving_commands__mutmut_35, 
    'x_run_archiving_commands__mutmut_36': x_run_archiving_commands__mutmut_36, 
    'x_run_archiving_commands__mutmut_37': x_run_archiving_commands__mutmut_37, 
    'x_run_archiving_commands__mutmut_38': x_run_archiving_commands__mutmut_38, 
    'x_run_archiving_commands__mutmut_39': x_run_archiving_commands__mutmut_39, 
    'x_run_archiving_commands__mutmut_40': x_run_archiving_commands__mutmut_40, 
    'x_run_archiving_commands__mutmut_41': x_run_archiving_commands__mutmut_41, 
    'x_run_archiving_commands__mutmut_42': x_run_archiving_commands__mutmut_42, 
    'x_run_archiving_commands__mutmut_43': x_run_archiving_commands__mutmut_43, 
    'x_run_archiving_commands__mutmut_44': x_run_archiving_commands__mutmut_44, 
    'x_run_archiving_commands__mutmut_45': x_run_archiving_commands__mutmut_45, 
    'x_run_archiving_commands__mutmut_46': x_run_archiving_commands__mutmut_46, 
    'x_run_archiving_commands__mutmut_47': x_run_archiving_commands__mutmut_47, 
    'x_run_archiving_commands__mutmut_48': x_run_archiving_commands__mutmut_48, 
    'x_run_archiving_commands__mutmut_49': x_run_archiving_commands__mutmut_49, 
    'x_run_archiving_commands__mutmut_50': x_run_archiving_commands__mutmut_50, 
    'x_run_archiving_commands__mutmut_51': x_run_archiving_commands__mutmut_51, 
    'x_run_archiving_commands__mutmut_52': x_run_archiving_commands__mutmut_52, 
    'x_run_archiving_commands__mutmut_53': x_run_archiving_commands__mutmut_53, 
    'x_run_archiving_commands__mutmut_54': x_run_archiving_commands__mutmut_54, 
    'x_run_archiving_commands__mutmut_55': x_run_archiving_commands__mutmut_55, 
    'x_run_archiving_commands__mutmut_56': x_run_archiving_commands__mutmut_56, 
    'x_run_archiving_commands__mutmut_57': x_run_archiving_commands__mutmut_57, 
    'x_run_archiving_commands__mutmut_58': x_run_archiving_commands__mutmut_58, 
    'x_run_archiving_commands__mutmut_59': x_run_archiving_commands__mutmut_59, 
    'x_run_archiving_commands__mutmut_60': x_run_archiving_commands__mutmut_60, 
    'x_run_archiving_commands__mutmut_61': x_run_archiving_commands__mutmut_61, 
    'x_run_archiving_commands__mutmut_62': x_run_archiving_commands__mutmut_62, 
    'x_run_archiving_commands__mutmut_63': x_run_archiving_commands__mutmut_63, 
    'x_run_archiving_commands__mutmut_64': x_run_archiving_commands__mutmut_64
}

def run_archiving_commands(*args, **kwargs):
    result = _mutmut_trampoline(x_run_archiving_commands__mutmut_orig, x_run_archiving_commands__mutmut_mutants, args, kwargs)
    return result 

run_archiving_commands.__signature__ = _mutmut_signature(x_run_archiving_commands__mutmut_orig)
x_run_archiving_commands__mutmut_orig.__name__ = 'x_run_archiving_commands'


def x_archive_files__mutmut_orig(mip_approved_variables: List[Dict[str, str]], simulation: bool) -> None:
    """
    Archive the files specified by ``mip_approved_variables`` in MASS.

    :param mip_approved_variables: A list of dictionaries, each dictionary containing all the information
        specific to one | MIP output variable| required to archive the relevant |output netCDF files|.
    :type mip_approved_variables: List[Dict[str, str]]
    :param simulation: If true, do not execute MASS commands, but output the command that would be run to the log.
    :type simulation: bool
    """
    logger = logging.getLogger(__name__)
    for var_dict in mip_approved_variables:
        logger.info('\nProcessing variable {mip_table_id}/{variable_id}'
                    ''.format(**var_dict))
        logger.info('Archiving mode: {0}'.format(
            MASS_STATUS_DICT[var_dict['mass_status']]['description']))
        var_dict = filter_data_files(var_dict)
        run_archiving_commands(var_dict, simulation)
    num_vars_archived = len(mip_approved_variables)
    if simulation:
        logger.info('Dataset archiving simulated for {num_vars} variables.'
                    ''.format(num_vars=num_vars_archived))
        logger.info('Archiving simulation complete.')
    else:
        logger.info('Datasets archived for {num_vars} variables.'
                    ''.format(num_vars=num_vars_archived))
        logger.info('Archiving complete.')


def x_archive_files__mutmut_1(mip_approved_variables: List[Dict[str, str]], simulation: bool) -> None:
    """
    Archive the files specified by ``mip_approved_variables`` in MASS.

    :param mip_approved_variables: A list of dictionaries, each dictionary containing all the information
        specific to one | MIP output variable| required to archive the relevant |output netCDF files|.
    :type mip_approved_variables: List[Dict[str, str]]
    :param simulation: If true, do not execute MASS commands, but output the command that would be run to the log.
    :type simulation: bool
    """
    logger = None
    for var_dict in mip_approved_variables:
        logger.info('\nProcessing variable {mip_table_id}/{variable_id}'
                    ''.format(**var_dict))
        logger.info('Archiving mode: {0}'.format(
            MASS_STATUS_DICT[var_dict['mass_status']]['description']))
        var_dict = filter_data_files(var_dict)
        run_archiving_commands(var_dict, simulation)
    num_vars_archived = len(mip_approved_variables)
    if simulation:
        logger.info('Dataset archiving simulated for {num_vars} variables.'
                    ''.format(num_vars=num_vars_archived))
        logger.info('Archiving simulation complete.')
    else:
        logger.info('Datasets archived for {num_vars} variables.'
                    ''.format(num_vars=num_vars_archived))
        logger.info('Archiving complete.')


def x_archive_files__mutmut_2(mip_approved_variables: List[Dict[str, str]], simulation: bool) -> None:
    """
    Archive the files specified by ``mip_approved_variables`` in MASS.

    :param mip_approved_variables: A list of dictionaries, each dictionary containing all the information
        specific to one | MIP output variable| required to archive the relevant |output netCDF files|.
    :type mip_approved_variables: List[Dict[str, str]]
    :param simulation: If true, do not execute MASS commands, but output the command that would be run to the log.
    :type simulation: bool
    """
    logger = logging.getLogger(None)
    for var_dict in mip_approved_variables:
        logger.info('\nProcessing variable {mip_table_id}/{variable_id}'
                    ''.format(**var_dict))
        logger.info('Archiving mode: {0}'.format(
            MASS_STATUS_DICT[var_dict['mass_status']]['description']))
        var_dict = filter_data_files(var_dict)
        run_archiving_commands(var_dict, simulation)
    num_vars_archived = len(mip_approved_variables)
    if simulation:
        logger.info('Dataset archiving simulated for {num_vars} variables.'
                    ''.format(num_vars=num_vars_archived))
        logger.info('Archiving simulation complete.')
    else:
        logger.info('Datasets archived for {num_vars} variables.'
                    ''.format(num_vars=num_vars_archived))
        logger.info('Archiving complete.')


def x_archive_files__mutmut_3(mip_approved_variables: List[Dict[str, str]], simulation: bool) -> None:
    """
    Archive the files specified by ``mip_approved_variables`` in MASS.

    :param mip_approved_variables: A list of dictionaries, each dictionary containing all the information
        specific to one | MIP output variable| required to archive the relevant |output netCDF files|.
    :type mip_approved_variables: List[Dict[str, str]]
    :param simulation: If true, do not execute MASS commands, but output the command that would be run to the log.
    :type simulation: bool
    """
    logger = logging.getLogger(__name__)
    for var_dict in mip_approved_variables:
        logger.info(None)
        logger.info('Archiving mode: {0}'.format(
            MASS_STATUS_DICT[var_dict['mass_status']]['description']))
        var_dict = filter_data_files(var_dict)
        run_archiving_commands(var_dict, simulation)
    num_vars_archived = len(mip_approved_variables)
    if simulation:
        logger.info('Dataset archiving simulated for {num_vars} variables.'
                    ''.format(num_vars=num_vars_archived))
        logger.info('Archiving simulation complete.')
    else:
        logger.info('Datasets archived for {num_vars} variables.'
                    ''.format(num_vars=num_vars_archived))
        logger.info('Archiving complete.')


def x_archive_files__mutmut_4(mip_approved_variables: List[Dict[str, str]], simulation: bool) -> None:
    """
    Archive the files specified by ``mip_approved_variables`` in MASS.

    :param mip_approved_variables: A list of dictionaries, each dictionary containing all the information
        specific to one | MIP output variable| required to archive the relevant |output netCDF files|.
    :type mip_approved_variables: List[Dict[str, str]]
    :param simulation: If true, do not execute MASS commands, but output the command that would be run to the log.
    :type simulation: bool
    """
    logger = logging.getLogger(__name__)
    for var_dict in mip_approved_variables:
        logger.info('XX\nProcessing variable {mip_table_id}/{variable_id}XX'
                    ''.format(**var_dict))
        logger.info('Archiving mode: {0}'.format(
            MASS_STATUS_DICT[var_dict['mass_status']]['description']))
        var_dict = filter_data_files(var_dict)
        run_archiving_commands(var_dict, simulation)
    num_vars_archived = len(mip_approved_variables)
    if simulation:
        logger.info('Dataset archiving simulated for {num_vars} variables.'
                    ''.format(num_vars=num_vars_archived))
        logger.info('Archiving simulation complete.')
    else:
        logger.info('Datasets archived for {num_vars} variables.'
                    ''.format(num_vars=num_vars_archived))
        logger.info('Archiving complete.')


def x_archive_files__mutmut_5(mip_approved_variables: List[Dict[str, str]], simulation: bool) -> None:
    """
    Archive the files specified by ``mip_approved_variables`` in MASS.

    :param mip_approved_variables: A list of dictionaries, each dictionary containing all the information
        specific to one | MIP output variable| required to archive the relevant |output netCDF files|.
    :type mip_approved_variables: List[Dict[str, str]]
    :param simulation: If true, do not execute MASS commands, but output the command that would be run to the log.
    :type simulation: bool
    """
    logger = logging.getLogger(__name__)
    for var_dict in mip_approved_variables:
        logger.info('\nprocessing variable {mip_table_id}/{variable_id}'
                    ''.format(**var_dict))
        logger.info('Archiving mode: {0}'.format(
            MASS_STATUS_DICT[var_dict['mass_status']]['description']))
        var_dict = filter_data_files(var_dict)
        run_archiving_commands(var_dict, simulation)
    num_vars_archived = len(mip_approved_variables)
    if simulation:
        logger.info('Dataset archiving simulated for {num_vars} variables.'
                    ''.format(num_vars=num_vars_archived))
        logger.info('Archiving simulation complete.')
    else:
        logger.info('Datasets archived for {num_vars} variables.'
                    ''.format(num_vars=num_vars_archived))
        logger.info('Archiving complete.')


def x_archive_files__mutmut_6(mip_approved_variables: List[Dict[str, str]], simulation: bool) -> None:
    """
    Archive the files specified by ``mip_approved_variables`` in MASS.

    :param mip_approved_variables: A list of dictionaries, each dictionary containing all the information
        specific to one | MIP output variable| required to archive the relevant |output netCDF files|.
    :type mip_approved_variables: List[Dict[str, str]]
    :param simulation: If true, do not execute MASS commands, but output the command that would be run to the log.
    :type simulation: bool
    """
    logger = logging.getLogger(__name__)
    for var_dict in mip_approved_variables:
        logger.info('\nPROCESSING VARIABLE {MIP_TABLE_ID}/{VARIABLE_ID}'
                    ''.format(**var_dict))
        logger.info('Archiving mode: {0}'.format(
            MASS_STATUS_DICT[var_dict['mass_status']]['description']))
        var_dict = filter_data_files(var_dict)
        run_archiving_commands(var_dict, simulation)
    num_vars_archived = len(mip_approved_variables)
    if simulation:
        logger.info('Dataset archiving simulated for {num_vars} variables.'
                    ''.format(num_vars=num_vars_archived))
        logger.info('Archiving simulation complete.')
    else:
        logger.info('Datasets archived for {num_vars} variables.'
                    ''.format(num_vars=num_vars_archived))
        logger.info('Archiving complete.')


def x_archive_files__mutmut_7(mip_approved_variables: List[Dict[str, str]], simulation: bool) -> None:
    """
    Archive the files specified by ``mip_approved_variables`` in MASS.

    :param mip_approved_variables: A list of dictionaries, each dictionary containing all the information
        specific to one | MIP output variable| required to archive the relevant |output netCDF files|.
    :type mip_approved_variables: List[Dict[str, str]]
    :param simulation: If true, do not execute MASS commands, but output the command that would be run to the log.
    :type simulation: bool
    """
    logger = logging.getLogger(__name__)
    for var_dict in mip_approved_variables:
        logger.info('\nProcessing variable {mip_table_id}/{variable_id}'
                    'XXXX'.format(**var_dict))
        logger.info('Archiving mode: {0}'.format(
            MASS_STATUS_DICT[var_dict['mass_status']]['description']))
        var_dict = filter_data_files(var_dict)
        run_archiving_commands(var_dict, simulation)
    num_vars_archived = len(mip_approved_variables)
    if simulation:
        logger.info('Dataset archiving simulated for {num_vars} variables.'
                    ''.format(num_vars=num_vars_archived))
        logger.info('Archiving simulation complete.')
    else:
        logger.info('Datasets archived for {num_vars} variables.'
                    ''.format(num_vars=num_vars_archived))
        logger.info('Archiving complete.')


def x_archive_files__mutmut_8(mip_approved_variables: List[Dict[str, str]], simulation: bool) -> None:
    """
    Archive the files specified by ``mip_approved_variables`` in MASS.

    :param mip_approved_variables: A list of dictionaries, each dictionary containing all the information
        specific to one | MIP output variable| required to archive the relevant |output netCDF files|.
    :type mip_approved_variables: List[Dict[str, str]]
    :param simulation: If true, do not execute MASS commands, but output the command that would be run to the log.
    :type simulation: bool
    """
    logger = logging.getLogger(__name__)
    for var_dict in mip_approved_variables:
        logger.info('\nProcessing variable {mip_table_id}/{variable_id}'
                    ''.format(**var_dict))
        logger.info(None)
        var_dict = filter_data_files(var_dict)
        run_archiving_commands(var_dict, simulation)
    num_vars_archived = len(mip_approved_variables)
    if simulation:
        logger.info('Dataset archiving simulated for {num_vars} variables.'
                    ''.format(num_vars=num_vars_archived))
        logger.info('Archiving simulation complete.')
    else:
        logger.info('Datasets archived for {num_vars} variables.'
                    ''.format(num_vars=num_vars_archived))
        logger.info('Archiving complete.')


def x_archive_files__mutmut_9(mip_approved_variables: List[Dict[str, str]], simulation: bool) -> None:
    """
    Archive the files specified by ``mip_approved_variables`` in MASS.

    :param mip_approved_variables: A list of dictionaries, each dictionary containing all the information
        specific to one | MIP output variable| required to archive the relevant |output netCDF files|.
    :type mip_approved_variables: List[Dict[str, str]]
    :param simulation: If true, do not execute MASS commands, but output the command that would be run to the log.
    :type simulation: bool
    """
    logger = logging.getLogger(__name__)
    for var_dict in mip_approved_variables:
        logger.info('\nProcessing variable {mip_table_id}/{variable_id}'
                    ''.format(**var_dict))
        logger.info('Archiving mode: {0}'.format(
            None))
        var_dict = filter_data_files(var_dict)
        run_archiving_commands(var_dict, simulation)
    num_vars_archived = len(mip_approved_variables)
    if simulation:
        logger.info('Dataset archiving simulated for {num_vars} variables.'
                    ''.format(num_vars=num_vars_archived))
        logger.info('Archiving simulation complete.')
    else:
        logger.info('Datasets archived for {num_vars} variables.'
                    ''.format(num_vars=num_vars_archived))
        logger.info('Archiving complete.')


def x_archive_files__mutmut_10(mip_approved_variables: List[Dict[str, str]], simulation: bool) -> None:
    """
    Archive the files specified by ``mip_approved_variables`` in MASS.

    :param mip_approved_variables: A list of dictionaries, each dictionary containing all the information
        specific to one | MIP output variable| required to archive the relevant |output netCDF files|.
    :type mip_approved_variables: List[Dict[str, str]]
    :param simulation: If true, do not execute MASS commands, but output the command that would be run to the log.
    :type simulation: bool
    """
    logger = logging.getLogger(__name__)
    for var_dict in mip_approved_variables:
        logger.info('\nProcessing variable {mip_table_id}/{variable_id}'
                    ''.format(**var_dict))
        logger.info('XXArchiving mode: {0}XX'.format(
            MASS_STATUS_DICT[var_dict['mass_status']]['description']))
        var_dict = filter_data_files(var_dict)
        run_archiving_commands(var_dict, simulation)
    num_vars_archived = len(mip_approved_variables)
    if simulation:
        logger.info('Dataset archiving simulated for {num_vars} variables.'
                    ''.format(num_vars=num_vars_archived))
        logger.info('Archiving simulation complete.')
    else:
        logger.info('Datasets archived for {num_vars} variables.'
                    ''.format(num_vars=num_vars_archived))
        logger.info('Archiving complete.')


def x_archive_files__mutmut_11(mip_approved_variables: List[Dict[str, str]], simulation: bool) -> None:
    """
    Archive the files specified by ``mip_approved_variables`` in MASS.

    :param mip_approved_variables: A list of dictionaries, each dictionary containing all the information
        specific to one | MIP output variable| required to archive the relevant |output netCDF files|.
    :type mip_approved_variables: List[Dict[str, str]]
    :param simulation: If true, do not execute MASS commands, but output the command that would be run to the log.
    :type simulation: bool
    """
    logger = logging.getLogger(__name__)
    for var_dict in mip_approved_variables:
        logger.info('\nProcessing variable {mip_table_id}/{variable_id}'
                    ''.format(**var_dict))
        logger.info('archiving mode: {0}'.format(
            MASS_STATUS_DICT[var_dict['mass_status']]['description']))
        var_dict = filter_data_files(var_dict)
        run_archiving_commands(var_dict, simulation)
    num_vars_archived = len(mip_approved_variables)
    if simulation:
        logger.info('Dataset archiving simulated for {num_vars} variables.'
                    ''.format(num_vars=num_vars_archived))
        logger.info('Archiving simulation complete.')
    else:
        logger.info('Datasets archived for {num_vars} variables.'
                    ''.format(num_vars=num_vars_archived))
        logger.info('Archiving complete.')


def x_archive_files__mutmut_12(mip_approved_variables: List[Dict[str, str]], simulation: bool) -> None:
    """
    Archive the files specified by ``mip_approved_variables`` in MASS.

    :param mip_approved_variables: A list of dictionaries, each dictionary containing all the information
        specific to one | MIP output variable| required to archive the relevant |output netCDF files|.
    :type mip_approved_variables: List[Dict[str, str]]
    :param simulation: If true, do not execute MASS commands, but output the command that would be run to the log.
    :type simulation: bool
    """
    logger = logging.getLogger(__name__)
    for var_dict in mip_approved_variables:
        logger.info('\nProcessing variable {mip_table_id}/{variable_id}'
                    ''.format(**var_dict))
        logger.info('ARCHIVING MODE: {0}'.format(
            MASS_STATUS_DICT[var_dict['mass_status']]['description']))
        var_dict = filter_data_files(var_dict)
        run_archiving_commands(var_dict, simulation)
    num_vars_archived = len(mip_approved_variables)
    if simulation:
        logger.info('Dataset archiving simulated for {num_vars} variables.'
                    ''.format(num_vars=num_vars_archived))
        logger.info('Archiving simulation complete.')
    else:
        logger.info('Datasets archived for {num_vars} variables.'
                    ''.format(num_vars=num_vars_archived))
        logger.info('Archiving complete.')


def x_archive_files__mutmut_13(mip_approved_variables: List[Dict[str, str]], simulation: bool) -> None:
    """
    Archive the files specified by ``mip_approved_variables`` in MASS.

    :param mip_approved_variables: A list of dictionaries, each dictionary containing all the information
        specific to one | MIP output variable| required to archive the relevant |output netCDF files|.
    :type mip_approved_variables: List[Dict[str, str]]
    :param simulation: If true, do not execute MASS commands, but output the command that would be run to the log.
    :type simulation: bool
    """
    logger = logging.getLogger(__name__)
    for var_dict in mip_approved_variables:
        logger.info('\nProcessing variable {mip_table_id}/{variable_id}'
                    ''.format(**var_dict))
        logger.info('Archiving mode: {0}'.format(
            MASS_STATUS_DICT[var_dict['XXmass_statusXX']]['description']))
        var_dict = filter_data_files(var_dict)
        run_archiving_commands(var_dict, simulation)
    num_vars_archived = len(mip_approved_variables)
    if simulation:
        logger.info('Dataset archiving simulated for {num_vars} variables.'
                    ''.format(num_vars=num_vars_archived))
        logger.info('Archiving simulation complete.')
    else:
        logger.info('Datasets archived for {num_vars} variables.'
                    ''.format(num_vars=num_vars_archived))
        logger.info('Archiving complete.')


def x_archive_files__mutmut_14(mip_approved_variables: List[Dict[str, str]], simulation: bool) -> None:
    """
    Archive the files specified by ``mip_approved_variables`` in MASS.

    :param mip_approved_variables: A list of dictionaries, each dictionary containing all the information
        specific to one | MIP output variable| required to archive the relevant |output netCDF files|.
    :type mip_approved_variables: List[Dict[str, str]]
    :param simulation: If true, do not execute MASS commands, but output the command that would be run to the log.
    :type simulation: bool
    """
    logger = logging.getLogger(__name__)
    for var_dict in mip_approved_variables:
        logger.info('\nProcessing variable {mip_table_id}/{variable_id}'
                    ''.format(**var_dict))
        logger.info('Archiving mode: {0}'.format(
            MASS_STATUS_DICT[var_dict['MASS_STATUS']]['description']))
        var_dict = filter_data_files(var_dict)
        run_archiving_commands(var_dict, simulation)
    num_vars_archived = len(mip_approved_variables)
    if simulation:
        logger.info('Dataset archiving simulated for {num_vars} variables.'
                    ''.format(num_vars=num_vars_archived))
        logger.info('Archiving simulation complete.')
    else:
        logger.info('Datasets archived for {num_vars} variables.'
                    ''.format(num_vars=num_vars_archived))
        logger.info('Archiving complete.')


def x_archive_files__mutmut_15(mip_approved_variables: List[Dict[str, str]], simulation: bool) -> None:
    """
    Archive the files specified by ``mip_approved_variables`` in MASS.

    :param mip_approved_variables: A list of dictionaries, each dictionary containing all the information
        specific to one | MIP output variable| required to archive the relevant |output netCDF files|.
    :type mip_approved_variables: List[Dict[str, str]]
    :param simulation: If true, do not execute MASS commands, but output the command that would be run to the log.
    :type simulation: bool
    """
    logger = logging.getLogger(__name__)
    for var_dict in mip_approved_variables:
        logger.info('\nProcessing variable {mip_table_id}/{variable_id}'
                    ''.format(**var_dict))
        logger.info('Archiving mode: {0}'.format(
            MASS_STATUS_DICT[var_dict['mass_status']]['XXdescriptionXX']))
        var_dict = filter_data_files(var_dict)
        run_archiving_commands(var_dict, simulation)
    num_vars_archived = len(mip_approved_variables)
    if simulation:
        logger.info('Dataset archiving simulated for {num_vars} variables.'
                    ''.format(num_vars=num_vars_archived))
        logger.info('Archiving simulation complete.')
    else:
        logger.info('Datasets archived for {num_vars} variables.'
                    ''.format(num_vars=num_vars_archived))
        logger.info('Archiving complete.')


def x_archive_files__mutmut_16(mip_approved_variables: List[Dict[str, str]], simulation: bool) -> None:
    """
    Archive the files specified by ``mip_approved_variables`` in MASS.

    :param mip_approved_variables: A list of dictionaries, each dictionary containing all the information
        specific to one | MIP output variable| required to archive the relevant |output netCDF files|.
    :type mip_approved_variables: List[Dict[str, str]]
    :param simulation: If true, do not execute MASS commands, but output the command that would be run to the log.
    :type simulation: bool
    """
    logger = logging.getLogger(__name__)
    for var_dict in mip_approved_variables:
        logger.info('\nProcessing variable {mip_table_id}/{variable_id}'
                    ''.format(**var_dict))
        logger.info('Archiving mode: {0}'.format(
            MASS_STATUS_DICT[var_dict['mass_status']]['DESCRIPTION']))
        var_dict = filter_data_files(var_dict)
        run_archiving_commands(var_dict, simulation)
    num_vars_archived = len(mip_approved_variables)
    if simulation:
        logger.info('Dataset archiving simulated for {num_vars} variables.'
                    ''.format(num_vars=num_vars_archived))
        logger.info('Archiving simulation complete.')
    else:
        logger.info('Datasets archived for {num_vars} variables.'
                    ''.format(num_vars=num_vars_archived))
        logger.info('Archiving complete.')


def x_archive_files__mutmut_17(mip_approved_variables: List[Dict[str, str]], simulation: bool) -> None:
    """
    Archive the files specified by ``mip_approved_variables`` in MASS.

    :param mip_approved_variables: A list of dictionaries, each dictionary containing all the information
        specific to one | MIP output variable| required to archive the relevant |output netCDF files|.
    :type mip_approved_variables: List[Dict[str, str]]
    :param simulation: If true, do not execute MASS commands, but output the command that would be run to the log.
    :type simulation: bool
    """
    logger = logging.getLogger(__name__)
    for var_dict in mip_approved_variables:
        logger.info('\nProcessing variable {mip_table_id}/{variable_id}'
                    ''.format(**var_dict))
        logger.info('Archiving mode: {0}'.format(
            MASS_STATUS_DICT[var_dict['mass_status']]['description']))
        var_dict = None
        run_archiving_commands(var_dict, simulation)
    num_vars_archived = len(mip_approved_variables)
    if simulation:
        logger.info('Dataset archiving simulated for {num_vars} variables.'
                    ''.format(num_vars=num_vars_archived))
        logger.info('Archiving simulation complete.')
    else:
        logger.info('Datasets archived for {num_vars} variables.'
                    ''.format(num_vars=num_vars_archived))
        logger.info('Archiving complete.')


def x_archive_files__mutmut_18(mip_approved_variables: List[Dict[str, str]], simulation: bool) -> None:
    """
    Archive the files specified by ``mip_approved_variables`` in MASS.

    :param mip_approved_variables: A list of dictionaries, each dictionary containing all the information
        specific to one | MIP output variable| required to archive the relevant |output netCDF files|.
    :type mip_approved_variables: List[Dict[str, str]]
    :param simulation: If true, do not execute MASS commands, but output the command that would be run to the log.
    :type simulation: bool
    """
    logger = logging.getLogger(__name__)
    for var_dict in mip_approved_variables:
        logger.info('\nProcessing variable {mip_table_id}/{variable_id}'
                    ''.format(**var_dict))
        logger.info('Archiving mode: {0}'.format(
            MASS_STATUS_DICT[var_dict['mass_status']]['description']))
        var_dict = filter_data_files(None)
        run_archiving_commands(var_dict, simulation)
    num_vars_archived = len(mip_approved_variables)
    if simulation:
        logger.info('Dataset archiving simulated for {num_vars} variables.'
                    ''.format(num_vars=num_vars_archived))
        logger.info('Archiving simulation complete.')
    else:
        logger.info('Datasets archived for {num_vars} variables.'
                    ''.format(num_vars=num_vars_archived))
        logger.info('Archiving complete.')


def x_archive_files__mutmut_19(mip_approved_variables: List[Dict[str, str]], simulation: bool) -> None:
    """
    Archive the files specified by ``mip_approved_variables`` in MASS.

    :param mip_approved_variables: A list of dictionaries, each dictionary containing all the information
        specific to one | MIP output variable| required to archive the relevant |output netCDF files|.
    :type mip_approved_variables: List[Dict[str, str]]
    :param simulation: If true, do not execute MASS commands, but output the command that would be run to the log.
    :type simulation: bool
    """
    logger = logging.getLogger(__name__)
    for var_dict in mip_approved_variables:
        logger.info('\nProcessing variable {mip_table_id}/{variable_id}'
                    ''.format(**var_dict))
        logger.info('Archiving mode: {0}'.format(
            MASS_STATUS_DICT[var_dict['mass_status']]['description']))
        var_dict = filter_data_files(var_dict)
        run_archiving_commands(None, simulation)
    num_vars_archived = len(mip_approved_variables)
    if simulation:
        logger.info('Dataset archiving simulated for {num_vars} variables.'
                    ''.format(num_vars=num_vars_archived))
        logger.info('Archiving simulation complete.')
    else:
        logger.info('Datasets archived for {num_vars} variables.'
                    ''.format(num_vars=num_vars_archived))
        logger.info('Archiving complete.')


def x_archive_files__mutmut_20(mip_approved_variables: List[Dict[str, str]], simulation: bool) -> None:
    """
    Archive the files specified by ``mip_approved_variables`` in MASS.

    :param mip_approved_variables: A list of dictionaries, each dictionary containing all the information
        specific to one | MIP output variable| required to archive the relevant |output netCDF files|.
    :type mip_approved_variables: List[Dict[str, str]]
    :param simulation: If true, do not execute MASS commands, but output the command that would be run to the log.
    :type simulation: bool
    """
    logger = logging.getLogger(__name__)
    for var_dict in mip_approved_variables:
        logger.info('\nProcessing variable {mip_table_id}/{variable_id}'
                    ''.format(**var_dict))
        logger.info('Archiving mode: {0}'.format(
            MASS_STATUS_DICT[var_dict['mass_status']]['description']))
        var_dict = filter_data_files(var_dict)
        run_archiving_commands(var_dict, None)
    num_vars_archived = len(mip_approved_variables)
    if simulation:
        logger.info('Dataset archiving simulated for {num_vars} variables.'
                    ''.format(num_vars=num_vars_archived))
        logger.info('Archiving simulation complete.')
    else:
        logger.info('Datasets archived for {num_vars} variables.'
                    ''.format(num_vars=num_vars_archived))
        logger.info('Archiving complete.')


def x_archive_files__mutmut_21(mip_approved_variables: List[Dict[str, str]], simulation: bool) -> None:
    """
    Archive the files specified by ``mip_approved_variables`` in MASS.

    :param mip_approved_variables: A list of dictionaries, each dictionary containing all the information
        specific to one | MIP output variable| required to archive the relevant |output netCDF files|.
    :type mip_approved_variables: List[Dict[str, str]]
    :param simulation: If true, do not execute MASS commands, but output the command that would be run to the log.
    :type simulation: bool
    """
    logger = logging.getLogger(__name__)
    for var_dict in mip_approved_variables:
        logger.info('\nProcessing variable {mip_table_id}/{variable_id}'
                    ''.format(**var_dict))
        logger.info('Archiving mode: {0}'.format(
            MASS_STATUS_DICT[var_dict['mass_status']]['description']))
        var_dict = filter_data_files(var_dict)
        run_archiving_commands(simulation)
    num_vars_archived = len(mip_approved_variables)
    if simulation:
        logger.info('Dataset archiving simulated for {num_vars} variables.'
                    ''.format(num_vars=num_vars_archived))
        logger.info('Archiving simulation complete.')
    else:
        logger.info('Datasets archived for {num_vars} variables.'
                    ''.format(num_vars=num_vars_archived))
        logger.info('Archiving complete.')


def x_archive_files__mutmut_22(mip_approved_variables: List[Dict[str, str]], simulation: bool) -> None:
    """
    Archive the files specified by ``mip_approved_variables`` in MASS.

    :param mip_approved_variables: A list of dictionaries, each dictionary containing all the information
        specific to one | MIP output variable| required to archive the relevant |output netCDF files|.
    :type mip_approved_variables: List[Dict[str, str]]
    :param simulation: If true, do not execute MASS commands, but output the command that would be run to the log.
    :type simulation: bool
    """
    logger = logging.getLogger(__name__)
    for var_dict in mip_approved_variables:
        logger.info('\nProcessing variable {mip_table_id}/{variable_id}'
                    ''.format(**var_dict))
        logger.info('Archiving mode: {0}'.format(
            MASS_STATUS_DICT[var_dict['mass_status']]['description']))
        var_dict = filter_data_files(var_dict)
        run_archiving_commands(var_dict, )
    num_vars_archived = len(mip_approved_variables)
    if simulation:
        logger.info('Dataset archiving simulated for {num_vars} variables.'
                    ''.format(num_vars=num_vars_archived))
        logger.info('Archiving simulation complete.')
    else:
        logger.info('Datasets archived for {num_vars} variables.'
                    ''.format(num_vars=num_vars_archived))
        logger.info('Archiving complete.')


def x_archive_files__mutmut_23(mip_approved_variables: List[Dict[str, str]], simulation: bool) -> None:
    """
    Archive the files specified by ``mip_approved_variables`` in MASS.

    :param mip_approved_variables: A list of dictionaries, each dictionary containing all the information
        specific to one | MIP output variable| required to archive the relevant |output netCDF files|.
    :type mip_approved_variables: List[Dict[str, str]]
    :param simulation: If true, do not execute MASS commands, but output the command that would be run to the log.
    :type simulation: bool
    """
    logger = logging.getLogger(__name__)
    for var_dict in mip_approved_variables:
        logger.info('\nProcessing variable {mip_table_id}/{variable_id}'
                    ''.format(**var_dict))
        logger.info('Archiving mode: {0}'.format(
            MASS_STATUS_DICT[var_dict['mass_status']]['description']))
        var_dict = filter_data_files(var_dict)
        run_archiving_commands(var_dict, simulation)
    num_vars_archived = None
    if simulation:
        logger.info('Dataset archiving simulated for {num_vars} variables.'
                    ''.format(num_vars=num_vars_archived))
        logger.info('Archiving simulation complete.')
    else:
        logger.info('Datasets archived for {num_vars} variables.'
                    ''.format(num_vars=num_vars_archived))
        logger.info('Archiving complete.')


def x_archive_files__mutmut_24(mip_approved_variables: List[Dict[str, str]], simulation: bool) -> None:
    """
    Archive the files specified by ``mip_approved_variables`` in MASS.

    :param mip_approved_variables: A list of dictionaries, each dictionary containing all the information
        specific to one | MIP output variable| required to archive the relevant |output netCDF files|.
    :type mip_approved_variables: List[Dict[str, str]]
    :param simulation: If true, do not execute MASS commands, but output the command that would be run to the log.
    :type simulation: bool
    """
    logger = logging.getLogger(__name__)
    for var_dict in mip_approved_variables:
        logger.info('\nProcessing variable {mip_table_id}/{variable_id}'
                    ''.format(**var_dict))
        logger.info('Archiving mode: {0}'.format(
            MASS_STATUS_DICT[var_dict['mass_status']]['description']))
        var_dict = filter_data_files(var_dict)
        run_archiving_commands(var_dict, simulation)
    num_vars_archived = len(mip_approved_variables)
    if simulation:
        logger.info(None)
        logger.info('Archiving simulation complete.')
    else:
        logger.info('Datasets archived for {num_vars} variables.'
                    ''.format(num_vars=num_vars_archived))
        logger.info('Archiving complete.')


def x_archive_files__mutmut_25(mip_approved_variables: List[Dict[str, str]], simulation: bool) -> None:
    """
    Archive the files specified by ``mip_approved_variables`` in MASS.

    :param mip_approved_variables: A list of dictionaries, each dictionary containing all the information
        specific to one | MIP output variable| required to archive the relevant |output netCDF files|.
    :type mip_approved_variables: List[Dict[str, str]]
    :param simulation: If true, do not execute MASS commands, but output the command that would be run to the log.
    :type simulation: bool
    """
    logger = logging.getLogger(__name__)
    for var_dict in mip_approved_variables:
        logger.info('\nProcessing variable {mip_table_id}/{variable_id}'
                    ''.format(**var_dict))
        logger.info('Archiving mode: {0}'.format(
            MASS_STATUS_DICT[var_dict['mass_status']]['description']))
        var_dict = filter_data_files(var_dict)
        run_archiving_commands(var_dict, simulation)
    num_vars_archived = len(mip_approved_variables)
    if simulation:
        logger.info('Dataset archiving simulated for {num_vars} variables.'
                    ''.format(num_vars=None))
        logger.info('Archiving simulation complete.')
    else:
        logger.info('Datasets archived for {num_vars} variables.'
                    ''.format(num_vars=num_vars_archived))
        logger.info('Archiving complete.')


def x_archive_files__mutmut_26(mip_approved_variables: List[Dict[str, str]], simulation: bool) -> None:
    """
    Archive the files specified by ``mip_approved_variables`` in MASS.

    :param mip_approved_variables: A list of dictionaries, each dictionary containing all the information
        specific to one | MIP output variable| required to archive the relevant |output netCDF files|.
    :type mip_approved_variables: List[Dict[str, str]]
    :param simulation: If true, do not execute MASS commands, but output the command that would be run to the log.
    :type simulation: bool
    """
    logger = logging.getLogger(__name__)
    for var_dict in mip_approved_variables:
        logger.info('\nProcessing variable {mip_table_id}/{variable_id}'
                    ''.format(**var_dict))
        logger.info('Archiving mode: {0}'.format(
            MASS_STATUS_DICT[var_dict['mass_status']]['description']))
        var_dict = filter_data_files(var_dict)
        run_archiving_commands(var_dict, simulation)
    num_vars_archived = len(mip_approved_variables)
    if simulation:
        logger.info('XXDataset archiving simulated for {num_vars} variables.XX'
                    ''.format(num_vars=num_vars_archived))
        logger.info('Archiving simulation complete.')
    else:
        logger.info('Datasets archived for {num_vars} variables.'
                    ''.format(num_vars=num_vars_archived))
        logger.info('Archiving complete.')


def x_archive_files__mutmut_27(mip_approved_variables: List[Dict[str, str]], simulation: bool) -> None:
    """
    Archive the files specified by ``mip_approved_variables`` in MASS.

    :param mip_approved_variables: A list of dictionaries, each dictionary containing all the information
        specific to one | MIP output variable| required to archive the relevant |output netCDF files|.
    :type mip_approved_variables: List[Dict[str, str]]
    :param simulation: If true, do not execute MASS commands, but output the command that would be run to the log.
    :type simulation: bool
    """
    logger = logging.getLogger(__name__)
    for var_dict in mip_approved_variables:
        logger.info('\nProcessing variable {mip_table_id}/{variable_id}'
                    ''.format(**var_dict))
        logger.info('Archiving mode: {0}'.format(
            MASS_STATUS_DICT[var_dict['mass_status']]['description']))
        var_dict = filter_data_files(var_dict)
        run_archiving_commands(var_dict, simulation)
    num_vars_archived = len(mip_approved_variables)
    if simulation:
        logger.info('dataset archiving simulated for {num_vars} variables.'
                    ''.format(num_vars=num_vars_archived))
        logger.info('Archiving simulation complete.')
    else:
        logger.info('Datasets archived for {num_vars} variables.'
                    ''.format(num_vars=num_vars_archived))
        logger.info('Archiving complete.')


def x_archive_files__mutmut_28(mip_approved_variables: List[Dict[str, str]], simulation: bool) -> None:
    """
    Archive the files specified by ``mip_approved_variables`` in MASS.

    :param mip_approved_variables: A list of dictionaries, each dictionary containing all the information
        specific to one | MIP output variable| required to archive the relevant |output netCDF files|.
    :type mip_approved_variables: List[Dict[str, str]]
    :param simulation: If true, do not execute MASS commands, but output the command that would be run to the log.
    :type simulation: bool
    """
    logger = logging.getLogger(__name__)
    for var_dict in mip_approved_variables:
        logger.info('\nProcessing variable {mip_table_id}/{variable_id}'
                    ''.format(**var_dict))
        logger.info('Archiving mode: {0}'.format(
            MASS_STATUS_DICT[var_dict['mass_status']]['description']))
        var_dict = filter_data_files(var_dict)
        run_archiving_commands(var_dict, simulation)
    num_vars_archived = len(mip_approved_variables)
    if simulation:
        logger.info('DATASET ARCHIVING SIMULATED FOR {NUM_VARS} VARIABLES.'
                    ''.format(num_vars=num_vars_archived))
        logger.info('Archiving simulation complete.')
    else:
        logger.info('Datasets archived for {num_vars} variables.'
                    ''.format(num_vars=num_vars_archived))
        logger.info('Archiving complete.')


def x_archive_files__mutmut_29(mip_approved_variables: List[Dict[str, str]], simulation: bool) -> None:
    """
    Archive the files specified by ``mip_approved_variables`` in MASS.

    :param mip_approved_variables: A list of dictionaries, each dictionary containing all the information
        specific to one | MIP output variable| required to archive the relevant |output netCDF files|.
    :type mip_approved_variables: List[Dict[str, str]]
    :param simulation: If true, do not execute MASS commands, but output the command that would be run to the log.
    :type simulation: bool
    """
    logger = logging.getLogger(__name__)
    for var_dict in mip_approved_variables:
        logger.info('\nProcessing variable {mip_table_id}/{variable_id}'
                    ''.format(**var_dict))
        logger.info('Archiving mode: {0}'.format(
            MASS_STATUS_DICT[var_dict['mass_status']]['description']))
        var_dict = filter_data_files(var_dict)
        run_archiving_commands(var_dict, simulation)
    num_vars_archived = len(mip_approved_variables)
    if simulation:
        logger.info('Dataset archiving simulated for {num_vars} variables.'
                    'XXXX'.format(num_vars=num_vars_archived))
        logger.info('Archiving simulation complete.')
    else:
        logger.info('Datasets archived for {num_vars} variables.'
                    ''.format(num_vars=num_vars_archived))
        logger.info('Archiving complete.')


def x_archive_files__mutmut_30(mip_approved_variables: List[Dict[str, str]], simulation: bool) -> None:
    """
    Archive the files specified by ``mip_approved_variables`` in MASS.

    :param mip_approved_variables: A list of dictionaries, each dictionary containing all the information
        specific to one | MIP output variable| required to archive the relevant |output netCDF files|.
    :type mip_approved_variables: List[Dict[str, str]]
    :param simulation: If true, do not execute MASS commands, but output the command that would be run to the log.
    :type simulation: bool
    """
    logger = logging.getLogger(__name__)
    for var_dict in mip_approved_variables:
        logger.info('\nProcessing variable {mip_table_id}/{variable_id}'
                    ''.format(**var_dict))
        logger.info('Archiving mode: {0}'.format(
            MASS_STATUS_DICT[var_dict['mass_status']]['description']))
        var_dict = filter_data_files(var_dict)
        run_archiving_commands(var_dict, simulation)
    num_vars_archived = len(mip_approved_variables)
    if simulation:
        logger.info('Dataset archiving simulated for {num_vars} variables.'
                    ''.format(num_vars=num_vars_archived))
        logger.info(None)
    else:
        logger.info('Datasets archived for {num_vars} variables.'
                    ''.format(num_vars=num_vars_archived))
        logger.info('Archiving complete.')


def x_archive_files__mutmut_31(mip_approved_variables: List[Dict[str, str]], simulation: bool) -> None:
    """
    Archive the files specified by ``mip_approved_variables`` in MASS.

    :param mip_approved_variables: A list of dictionaries, each dictionary containing all the information
        specific to one | MIP output variable| required to archive the relevant |output netCDF files|.
    :type mip_approved_variables: List[Dict[str, str]]
    :param simulation: If true, do not execute MASS commands, but output the command that would be run to the log.
    :type simulation: bool
    """
    logger = logging.getLogger(__name__)
    for var_dict in mip_approved_variables:
        logger.info('\nProcessing variable {mip_table_id}/{variable_id}'
                    ''.format(**var_dict))
        logger.info('Archiving mode: {0}'.format(
            MASS_STATUS_DICT[var_dict['mass_status']]['description']))
        var_dict = filter_data_files(var_dict)
        run_archiving_commands(var_dict, simulation)
    num_vars_archived = len(mip_approved_variables)
    if simulation:
        logger.info('Dataset archiving simulated for {num_vars} variables.'
                    ''.format(num_vars=num_vars_archived))
        logger.info('XXArchiving simulation complete.XX')
    else:
        logger.info('Datasets archived for {num_vars} variables.'
                    ''.format(num_vars=num_vars_archived))
        logger.info('Archiving complete.')


def x_archive_files__mutmut_32(mip_approved_variables: List[Dict[str, str]], simulation: bool) -> None:
    """
    Archive the files specified by ``mip_approved_variables`` in MASS.

    :param mip_approved_variables: A list of dictionaries, each dictionary containing all the information
        specific to one | MIP output variable| required to archive the relevant |output netCDF files|.
    :type mip_approved_variables: List[Dict[str, str]]
    :param simulation: If true, do not execute MASS commands, but output the command that would be run to the log.
    :type simulation: bool
    """
    logger = logging.getLogger(__name__)
    for var_dict in mip_approved_variables:
        logger.info('\nProcessing variable {mip_table_id}/{variable_id}'
                    ''.format(**var_dict))
        logger.info('Archiving mode: {0}'.format(
            MASS_STATUS_DICT[var_dict['mass_status']]['description']))
        var_dict = filter_data_files(var_dict)
        run_archiving_commands(var_dict, simulation)
    num_vars_archived = len(mip_approved_variables)
    if simulation:
        logger.info('Dataset archiving simulated for {num_vars} variables.'
                    ''.format(num_vars=num_vars_archived))
        logger.info('archiving simulation complete.')
    else:
        logger.info('Datasets archived for {num_vars} variables.'
                    ''.format(num_vars=num_vars_archived))
        logger.info('Archiving complete.')


def x_archive_files__mutmut_33(mip_approved_variables: List[Dict[str, str]], simulation: bool) -> None:
    """
    Archive the files specified by ``mip_approved_variables`` in MASS.

    :param mip_approved_variables: A list of dictionaries, each dictionary containing all the information
        specific to one | MIP output variable| required to archive the relevant |output netCDF files|.
    :type mip_approved_variables: List[Dict[str, str]]
    :param simulation: If true, do not execute MASS commands, but output the command that would be run to the log.
    :type simulation: bool
    """
    logger = logging.getLogger(__name__)
    for var_dict in mip_approved_variables:
        logger.info('\nProcessing variable {mip_table_id}/{variable_id}'
                    ''.format(**var_dict))
        logger.info('Archiving mode: {0}'.format(
            MASS_STATUS_DICT[var_dict['mass_status']]['description']))
        var_dict = filter_data_files(var_dict)
        run_archiving_commands(var_dict, simulation)
    num_vars_archived = len(mip_approved_variables)
    if simulation:
        logger.info('Dataset archiving simulated for {num_vars} variables.'
                    ''.format(num_vars=num_vars_archived))
        logger.info('ARCHIVING SIMULATION COMPLETE.')
    else:
        logger.info('Datasets archived for {num_vars} variables.'
                    ''.format(num_vars=num_vars_archived))
        logger.info('Archiving complete.')


def x_archive_files__mutmut_34(mip_approved_variables: List[Dict[str, str]], simulation: bool) -> None:
    """
    Archive the files specified by ``mip_approved_variables`` in MASS.

    :param mip_approved_variables: A list of dictionaries, each dictionary containing all the information
        specific to one | MIP output variable| required to archive the relevant |output netCDF files|.
    :type mip_approved_variables: List[Dict[str, str]]
    :param simulation: If true, do not execute MASS commands, but output the command that would be run to the log.
    :type simulation: bool
    """
    logger = logging.getLogger(__name__)
    for var_dict in mip_approved_variables:
        logger.info('\nProcessing variable {mip_table_id}/{variable_id}'
                    ''.format(**var_dict))
        logger.info('Archiving mode: {0}'.format(
            MASS_STATUS_DICT[var_dict['mass_status']]['description']))
        var_dict = filter_data_files(var_dict)
        run_archiving_commands(var_dict, simulation)
    num_vars_archived = len(mip_approved_variables)
    if simulation:
        logger.info('Dataset archiving simulated for {num_vars} variables.'
                    ''.format(num_vars=num_vars_archived))
        logger.info('Archiving simulation complete.')
    else:
        logger.info(None)
        logger.info('Archiving complete.')


def x_archive_files__mutmut_35(mip_approved_variables: List[Dict[str, str]], simulation: bool) -> None:
    """
    Archive the files specified by ``mip_approved_variables`` in MASS.

    :param mip_approved_variables: A list of dictionaries, each dictionary containing all the information
        specific to one | MIP output variable| required to archive the relevant |output netCDF files|.
    :type mip_approved_variables: List[Dict[str, str]]
    :param simulation: If true, do not execute MASS commands, but output the command that would be run to the log.
    :type simulation: bool
    """
    logger = logging.getLogger(__name__)
    for var_dict in mip_approved_variables:
        logger.info('\nProcessing variable {mip_table_id}/{variable_id}'
                    ''.format(**var_dict))
        logger.info('Archiving mode: {0}'.format(
            MASS_STATUS_DICT[var_dict['mass_status']]['description']))
        var_dict = filter_data_files(var_dict)
        run_archiving_commands(var_dict, simulation)
    num_vars_archived = len(mip_approved_variables)
    if simulation:
        logger.info('Dataset archiving simulated for {num_vars} variables.'
                    ''.format(num_vars=num_vars_archived))
        logger.info('Archiving simulation complete.')
    else:
        logger.info('Datasets archived for {num_vars} variables.'
                    ''.format(num_vars=None))
        logger.info('Archiving complete.')


def x_archive_files__mutmut_36(mip_approved_variables: List[Dict[str, str]], simulation: bool) -> None:
    """
    Archive the files specified by ``mip_approved_variables`` in MASS.

    :param mip_approved_variables: A list of dictionaries, each dictionary containing all the information
        specific to one | MIP output variable| required to archive the relevant |output netCDF files|.
    :type mip_approved_variables: List[Dict[str, str]]
    :param simulation: If true, do not execute MASS commands, but output the command that would be run to the log.
    :type simulation: bool
    """
    logger = logging.getLogger(__name__)
    for var_dict in mip_approved_variables:
        logger.info('\nProcessing variable {mip_table_id}/{variable_id}'
                    ''.format(**var_dict))
        logger.info('Archiving mode: {0}'.format(
            MASS_STATUS_DICT[var_dict['mass_status']]['description']))
        var_dict = filter_data_files(var_dict)
        run_archiving_commands(var_dict, simulation)
    num_vars_archived = len(mip_approved_variables)
    if simulation:
        logger.info('Dataset archiving simulated for {num_vars} variables.'
                    ''.format(num_vars=num_vars_archived))
        logger.info('Archiving simulation complete.')
    else:
        logger.info('XXDatasets archived for {num_vars} variables.XX'
                    ''.format(num_vars=num_vars_archived))
        logger.info('Archiving complete.')


def x_archive_files__mutmut_37(mip_approved_variables: List[Dict[str, str]], simulation: bool) -> None:
    """
    Archive the files specified by ``mip_approved_variables`` in MASS.

    :param mip_approved_variables: A list of dictionaries, each dictionary containing all the information
        specific to one | MIP output variable| required to archive the relevant |output netCDF files|.
    :type mip_approved_variables: List[Dict[str, str]]
    :param simulation: If true, do not execute MASS commands, but output the command that would be run to the log.
    :type simulation: bool
    """
    logger = logging.getLogger(__name__)
    for var_dict in mip_approved_variables:
        logger.info('\nProcessing variable {mip_table_id}/{variable_id}'
                    ''.format(**var_dict))
        logger.info('Archiving mode: {0}'.format(
            MASS_STATUS_DICT[var_dict['mass_status']]['description']))
        var_dict = filter_data_files(var_dict)
        run_archiving_commands(var_dict, simulation)
    num_vars_archived = len(mip_approved_variables)
    if simulation:
        logger.info('Dataset archiving simulated for {num_vars} variables.'
                    ''.format(num_vars=num_vars_archived))
        logger.info('Archiving simulation complete.')
    else:
        logger.info('datasets archived for {num_vars} variables.'
                    ''.format(num_vars=num_vars_archived))
        logger.info('Archiving complete.')


def x_archive_files__mutmut_38(mip_approved_variables: List[Dict[str, str]], simulation: bool) -> None:
    """
    Archive the files specified by ``mip_approved_variables`` in MASS.

    :param mip_approved_variables: A list of dictionaries, each dictionary containing all the information
        specific to one | MIP output variable| required to archive the relevant |output netCDF files|.
    :type mip_approved_variables: List[Dict[str, str]]
    :param simulation: If true, do not execute MASS commands, but output the command that would be run to the log.
    :type simulation: bool
    """
    logger = logging.getLogger(__name__)
    for var_dict in mip_approved_variables:
        logger.info('\nProcessing variable {mip_table_id}/{variable_id}'
                    ''.format(**var_dict))
        logger.info('Archiving mode: {0}'.format(
            MASS_STATUS_DICT[var_dict['mass_status']]['description']))
        var_dict = filter_data_files(var_dict)
        run_archiving_commands(var_dict, simulation)
    num_vars_archived = len(mip_approved_variables)
    if simulation:
        logger.info('Dataset archiving simulated for {num_vars} variables.'
                    ''.format(num_vars=num_vars_archived))
        logger.info('Archiving simulation complete.')
    else:
        logger.info('DATASETS ARCHIVED FOR {NUM_VARS} VARIABLES.'
                    ''.format(num_vars=num_vars_archived))
        logger.info('Archiving complete.')


def x_archive_files__mutmut_39(mip_approved_variables: List[Dict[str, str]], simulation: bool) -> None:
    """
    Archive the files specified by ``mip_approved_variables`` in MASS.

    :param mip_approved_variables: A list of dictionaries, each dictionary containing all the information
        specific to one | MIP output variable| required to archive the relevant |output netCDF files|.
    :type mip_approved_variables: List[Dict[str, str]]
    :param simulation: If true, do not execute MASS commands, but output the command that would be run to the log.
    :type simulation: bool
    """
    logger = logging.getLogger(__name__)
    for var_dict in mip_approved_variables:
        logger.info('\nProcessing variable {mip_table_id}/{variable_id}'
                    ''.format(**var_dict))
        logger.info('Archiving mode: {0}'.format(
            MASS_STATUS_DICT[var_dict['mass_status']]['description']))
        var_dict = filter_data_files(var_dict)
        run_archiving_commands(var_dict, simulation)
    num_vars_archived = len(mip_approved_variables)
    if simulation:
        logger.info('Dataset archiving simulated for {num_vars} variables.'
                    ''.format(num_vars=num_vars_archived))
        logger.info('Archiving simulation complete.')
    else:
        logger.info('Datasets archived for {num_vars} variables.'
                    'XXXX'.format(num_vars=num_vars_archived))
        logger.info('Archiving complete.')


def x_archive_files__mutmut_40(mip_approved_variables: List[Dict[str, str]], simulation: bool) -> None:
    """
    Archive the files specified by ``mip_approved_variables`` in MASS.

    :param mip_approved_variables: A list of dictionaries, each dictionary containing all the information
        specific to one | MIP output variable| required to archive the relevant |output netCDF files|.
    :type mip_approved_variables: List[Dict[str, str]]
    :param simulation: If true, do not execute MASS commands, but output the command that would be run to the log.
    :type simulation: bool
    """
    logger = logging.getLogger(__name__)
    for var_dict in mip_approved_variables:
        logger.info('\nProcessing variable {mip_table_id}/{variable_id}'
                    ''.format(**var_dict))
        logger.info('Archiving mode: {0}'.format(
            MASS_STATUS_DICT[var_dict['mass_status']]['description']))
        var_dict = filter_data_files(var_dict)
        run_archiving_commands(var_dict, simulation)
    num_vars_archived = len(mip_approved_variables)
    if simulation:
        logger.info('Dataset archiving simulated for {num_vars} variables.'
                    ''.format(num_vars=num_vars_archived))
        logger.info('Archiving simulation complete.')
    else:
        logger.info('Datasets archived for {num_vars} variables.'
                    ''.format(num_vars=num_vars_archived))
        logger.info(None)


def x_archive_files__mutmut_41(mip_approved_variables: List[Dict[str, str]], simulation: bool) -> None:
    """
    Archive the files specified by ``mip_approved_variables`` in MASS.

    :param mip_approved_variables: A list of dictionaries, each dictionary containing all the information
        specific to one | MIP output variable| required to archive the relevant |output netCDF files|.
    :type mip_approved_variables: List[Dict[str, str]]
    :param simulation: If true, do not execute MASS commands, but output the command that would be run to the log.
    :type simulation: bool
    """
    logger = logging.getLogger(__name__)
    for var_dict in mip_approved_variables:
        logger.info('\nProcessing variable {mip_table_id}/{variable_id}'
                    ''.format(**var_dict))
        logger.info('Archiving mode: {0}'.format(
            MASS_STATUS_DICT[var_dict['mass_status']]['description']))
        var_dict = filter_data_files(var_dict)
        run_archiving_commands(var_dict, simulation)
    num_vars_archived = len(mip_approved_variables)
    if simulation:
        logger.info('Dataset archiving simulated for {num_vars} variables.'
                    ''.format(num_vars=num_vars_archived))
        logger.info('Archiving simulation complete.')
    else:
        logger.info('Datasets archived for {num_vars} variables.'
                    ''.format(num_vars=num_vars_archived))
        logger.info('XXArchiving complete.XX')


def x_archive_files__mutmut_42(mip_approved_variables: List[Dict[str, str]], simulation: bool) -> None:
    """
    Archive the files specified by ``mip_approved_variables`` in MASS.

    :param mip_approved_variables: A list of dictionaries, each dictionary containing all the information
        specific to one | MIP output variable| required to archive the relevant |output netCDF files|.
    :type mip_approved_variables: List[Dict[str, str]]
    :param simulation: If true, do not execute MASS commands, but output the command that would be run to the log.
    :type simulation: bool
    """
    logger = logging.getLogger(__name__)
    for var_dict in mip_approved_variables:
        logger.info('\nProcessing variable {mip_table_id}/{variable_id}'
                    ''.format(**var_dict))
        logger.info('Archiving mode: {0}'.format(
            MASS_STATUS_DICT[var_dict['mass_status']]['description']))
        var_dict = filter_data_files(var_dict)
        run_archiving_commands(var_dict, simulation)
    num_vars_archived = len(mip_approved_variables)
    if simulation:
        logger.info('Dataset archiving simulated for {num_vars} variables.'
                    ''.format(num_vars=num_vars_archived))
        logger.info('Archiving simulation complete.')
    else:
        logger.info('Datasets archived for {num_vars} variables.'
                    ''.format(num_vars=num_vars_archived))
        logger.info('archiving complete.')


def x_archive_files__mutmut_43(mip_approved_variables: List[Dict[str, str]], simulation: bool) -> None:
    """
    Archive the files specified by ``mip_approved_variables`` in MASS.

    :param mip_approved_variables: A list of dictionaries, each dictionary containing all the information
        specific to one | MIP output variable| required to archive the relevant |output netCDF files|.
    :type mip_approved_variables: List[Dict[str, str]]
    :param simulation: If true, do not execute MASS commands, but output the command that would be run to the log.
    :type simulation: bool
    """
    logger = logging.getLogger(__name__)
    for var_dict in mip_approved_variables:
        logger.info('\nProcessing variable {mip_table_id}/{variable_id}'
                    ''.format(**var_dict))
        logger.info('Archiving mode: {0}'.format(
            MASS_STATUS_DICT[var_dict['mass_status']]['description']))
        var_dict = filter_data_files(var_dict)
        run_archiving_commands(var_dict, simulation)
    num_vars_archived = len(mip_approved_variables)
    if simulation:
        logger.info('Dataset archiving simulated for {num_vars} variables.'
                    ''.format(num_vars=num_vars_archived))
        logger.info('Archiving simulation complete.')
    else:
        logger.info('Datasets archived for {num_vars} variables.'
                    ''.format(num_vars=num_vars_archived))
        logger.info('ARCHIVING COMPLETE.')

x_archive_files__mutmut_mutants : ClassVar[MutantDict] = {
'x_archive_files__mutmut_1': x_archive_files__mutmut_1, 
    'x_archive_files__mutmut_2': x_archive_files__mutmut_2, 
    'x_archive_files__mutmut_3': x_archive_files__mutmut_3, 
    'x_archive_files__mutmut_4': x_archive_files__mutmut_4, 
    'x_archive_files__mutmut_5': x_archive_files__mutmut_5, 
    'x_archive_files__mutmut_6': x_archive_files__mutmut_6, 
    'x_archive_files__mutmut_7': x_archive_files__mutmut_7, 
    'x_archive_files__mutmut_8': x_archive_files__mutmut_8, 
    'x_archive_files__mutmut_9': x_archive_files__mutmut_9, 
    'x_archive_files__mutmut_10': x_archive_files__mutmut_10, 
    'x_archive_files__mutmut_11': x_archive_files__mutmut_11, 
    'x_archive_files__mutmut_12': x_archive_files__mutmut_12, 
    'x_archive_files__mutmut_13': x_archive_files__mutmut_13, 
    'x_archive_files__mutmut_14': x_archive_files__mutmut_14, 
    'x_archive_files__mutmut_15': x_archive_files__mutmut_15, 
    'x_archive_files__mutmut_16': x_archive_files__mutmut_16, 
    'x_archive_files__mutmut_17': x_archive_files__mutmut_17, 
    'x_archive_files__mutmut_18': x_archive_files__mutmut_18, 
    'x_archive_files__mutmut_19': x_archive_files__mutmut_19, 
    'x_archive_files__mutmut_20': x_archive_files__mutmut_20, 
    'x_archive_files__mutmut_21': x_archive_files__mutmut_21, 
    'x_archive_files__mutmut_22': x_archive_files__mutmut_22, 
    'x_archive_files__mutmut_23': x_archive_files__mutmut_23, 
    'x_archive_files__mutmut_24': x_archive_files__mutmut_24, 
    'x_archive_files__mutmut_25': x_archive_files__mutmut_25, 
    'x_archive_files__mutmut_26': x_archive_files__mutmut_26, 
    'x_archive_files__mutmut_27': x_archive_files__mutmut_27, 
    'x_archive_files__mutmut_28': x_archive_files__mutmut_28, 
    'x_archive_files__mutmut_29': x_archive_files__mutmut_29, 
    'x_archive_files__mutmut_30': x_archive_files__mutmut_30, 
    'x_archive_files__mutmut_31': x_archive_files__mutmut_31, 
    'x_archive_files__mutmut_32': x_archive_files__mutmut_32, 
    'x_archive_files__mutmut_33': x_archive_files__mutmut_33, 
    'x_archive_files__mutmut_34': x_archive_files__mutmut_34, 
    'x_archive_files__mutmut_35': x_archive_files__mutmut_35, 
    'x_archive_files__mutmut_36': x_archive_files__mutmut_36, 
    'x_archive_files__mutmut_37': x_archive_files__mutmut_37, 
    'x_archive_files__mutmut_38': x_archive_files__mutmut_38, 
    'x_archive_files__mutmut_39': x_archive_files__mutmut_39, 
    'x_archive_files__mutmut_40': x_archive_files__mutmut_40, 
    'x_archive_files__mutmut_41': x_archive_files__mutmut_41, 
    'x_archive_files__mutmut_42': x_archive_files__mutmut_42, 
    'x_archive_files__mutmut_43': x_archive_files__mutmut_43
}

def archive_files(*args, **kwargs):
    result = _mutmut_trampoline(x_archive_files__mutmut_orig, x_archive_files__mutmut_mutants, args, kwargs)
    return result 

archive_files.__signature__ = _mutmut_signature(x_archive_files__mutmut_orig)
x_archive_files__mutmut_orig.__name__ = 'x_archive_files'


def x_cleanup_archive_dir__mutmut_orig(archive_root_dir: str, mip_approved_variables: List[Dict[str, str]], simulation: bool) -> None:
    """
    Clean up the archived files specified by ``mip_approved_variables`` in MASS by removing all empty directories.

    :param archive_root_dir: A dictionary path in MASS.
    :type archive_root_dir: str
    :param mip_approved_variables: A list of dictionaries, each dictionary containing all the information specific to
        one |MIP output variable| required to specify which directories in the archive root directory need to be cleaned
    :type mip_approved_variables: List[Dict[str, str]]
    :param simulation:
    :type simulation:
    """
    logger = logging.getLogger(__name__)
    logger.info('Clean up archive directory "{}" in MASS.'.format(archive_root_dir))

    search_paths = list(map(get_mass_path, mip_approved_variables))

    logger.info('Removing all empty directories (recursively) in "{}".'.format(archive_root_dir))
    removed_dirs = mass_rm_empty_dirs(archive_root_dir, search_paths, simulation)
    logger.info('Remove following directories: {}'.format(', '.join(removed_dirs)))

    if simulation:
        logger.info('Clean up simulation complete.')
    else:
        logger.info('Clean up complete.')


def x_cleanup_archive_dir__mutmut_1(archive_root_dir: str, mip_approved_variables: List[Dict[str, str]], simulation: bool) -> None:
    """
    Clean up the archived files specified by ``mip_approved_variables`` in MASS by removing all empty directories.

    :param archive_root_dir: A dictionary path in MASS.
    :type archive_root_dir: str
    :param mip_approved_variables: A list of dictionaries, each dictionary containing all the information specific to
        one |MIP output variable| required to specify which directories in the archive root directory need to be cleaned
    :type mip_approved_variables: List[Dict[str, str]]
    :param simulation:
    :type simulation:
    """
    logger = None
    logger.info('Clean up archive directory "{}" in MASS.'.format(archive_root_dir))

    search_paths = list(map(get_mass_path, mip_approved_variables))

    logger.info('Removing all empty directories (recursively) in "{}".'.format(archive_root_dir))
    removed_dirs = mass_rm_empty_dirs(archive_root_dir, search_paths, simulation)
    logger.info('Remove following directories: {}'.format(', '.join(removed_dirs)))

    if simulation:
        logger.info('Clean up simulation complete.')
    else:
        logger.info('Clean up complete.')


def x_cleanup_archive_dir__mutmut_2(archive_root_dir: str, mip_approved_variables: List[Dict[str, str]], simulation: bool) -> None:
    """
    Clean up the archived files specified by ``mip_approved_variables`` in MASS by removing all empty directories.

    :param archive_root_dir: A dictionary path in MASS.
    :type archive_root_dir: str
    :param mip_approved_variables: A list of dictionaries, each dictionary containing all the information specific to
        one |MIP output variable| required to specify which directories in the archive root directory need to be cleaned
    :type mip_approved_variables: List[Dict[str, str]]
    :param simulation:
    :type simulation:
    """
    logger = logging.getLogger(None)
    logger.info('Clean up archive directory "{}" in MASS.'.format(archive_root_dir))

    search_paths = list(map(get_mass_path, mip_approved_variables))

    logger.info('Removing all empty directories (recursively) in "{}".'.format(archive_root_dir))
    removed_dirs = mass_rm_empty_dirs(archive_root_dir, search_paths, simulation)
    logger.info('Remove following directories: {}'.format(', '.join(removed_dirs)))

    if simulation:
        logger.info('Clean up simulation complete.')
    else:
        logger.info('Clean up complete.')


def x_cleanup_archive_dir__mutmut_3(archive_root_dir: str, mip_approved_variables: List[Dict[str, str]], simulation: bool) -> None:
    """
    Clean up the archived files specified by ``mip_approved_variables`` in MASS by removing all empty directories.

    :param archive_root_dir: A dictionary path in MASS.
    :type archive_root_dir: str
    :param mip_approved_variables: A list of dictionaries, each dictionary containing all the information specific to
        one |MIP output variable| required to specify which directories in the archive root directory need to be cleaned
    :type mip_approved_variables: List[Dict[str, str]]
    :param simulation:
    :type simulation:
    """
    logger = logging.getLogger(__name__)
    logger.info(None)

    search_paths = list(map(get_mass_path, mip_approved_variables))

    logger.info('Removing all empty directories (recursively) in "{}".'.format(archive_root_dir))
    removed_dirs = mass_rm_empty_dirs(archive_root_dir, search_paths, simulation)
    logger.info('Remove following directories: {}'.format(', '.join(removed_dirs)))

    if simulation:
        logger.info('Clean up simulation complete.')
    else:
        logger.info('Clean up complete.')


def x_cleanup_archive_dir__mutmut_4(archive_root_dir: str, mip_approved_variables: List[Dict[str, str]], simulation: bool) -> None:
    """
    Clean up the archived files specified by ``mip_approved_variables`` in MASS by removing all empty directories.

    :param archive_root_dir: A dictionary path in MASS.
    :type archive_root_dir: str
    :param mip_approved_variables: A list of dictionaries, each dictionary containing all the information specific to
        one |MIP output variable| required to specify which directories in the archive root directory need to be cleaned
    :type mip_approved_variables: List[Dict[str, str]]
    :param simulation:
    :type simulation:
    """
    logger = logging.getLogger(__name__)
    logger.info('Clean up archive directory "{}" in MASS.'.format(None))

    search_paths = list(map(get_mass_path, mip_approved_variables))

    logger.info('Removing all empty directories (recursively) in "{}".'.format(archive_root_dir))
    removed_dirs = mass_rm_empty_dirs(archive_root_dir, search_paths, simulation)
    logger.info('Remove following directories: {}'.format(', '.join(removed_dirs)))

    if simulation:
        logger.info('Clean up simulation complete.')
    else:
        logger.info('Clean up complete.')


def x_cleanup_archive_dir__mutmut_5(archive_root_dir: str, mip_approved_variables: List[Dict[str, str]], simulation: bool) -> None:
    """
    Clean up the archived files specified by ``mip_approved_variables`` in MASS by removing all empty directories.

    :param archive_root_dir: A dictionary path in MASS.
    :type archive_root_dir: str
    :param mip_approved_variables: A list of dictionaries, each dictionary containing all the information specific to
        one |MIP output variable| required to specify which directories in the archive root directory need to be cleaned
    :type mip_approved_variables: List[Dict[str, str]]
    :param simulation:
    :type simulation:
    """
    logger = logging.getLogger(__name__)
    logger.info('XXClean up archive directory "{}" in MASS.XX'.format(archive_root_dir))

    search_paths = list(map(get_mass_path, mip_approved_variables))

    logger.info('Removing all empty directories (recursively) in "{}".'.format(archive_root_dir))
    removed_dirs = mass_rm_empty_dirs(archive_root_dir, search_paths, simulation)
    logger.info('Remove following directories: {}'.format(', '.join(removed_dirs)))

    if simulation:
        logger.info('Clean up simulation complete.')
    else:
        logger.info('Clean up complete.')


def x_cleanup_archive_dir__mutmut_6(archive_root_dir: str, mip_approved_variables: List[Dict[str, str]], simulation: bool) -> None:
    """
    Clean up the archived files specified by ``mip_approved_variables`` in MASS by removing all empty directories.

    :param archive_root_dir: A dictionary path in MASS.
    :type archive_root_dir: str
    :param mip_approved_variables: A list of dictionaries, each dictionary containing all the information specific to
        one |MIP output variable| required to specify which directories in the archive root directory need to be cleaned
    :type mip_approved_variables: List[Dict[str, str]]
    :param simulation:
    :type simulation:
    """
    logger = logging.getLogger(__name__)
    logger.info('clean up archive directory "{}" in mass.'.format(archive_root_dir))

    search_paths = list(map(get_mass_path, mip_approved_variables))

    logger.info('Removing all empty directories (recursively) in "{}".'.format(archive_root_dir))
    removed_dirs = mass_rm_empty_dirs(archive_root_dir, search_paths, simulation)
    logger.info('Remove following directories: {}'.format(', '.join(removed_dirs)))

    if simulation:
        logger.info('Clean up simulation complete.')
    else:
        logger.info('Clean up complete.')


def x_cleanup_archive_dir__mutmut_7(archive_root_dir: str, mip_approved_variables: List[Dict[str, str]], simulation: bool) -> None:
    """
    Clean up the archived files specified by ``mip_approved_variables`` in MASS by removing all empty directories.

    :param archive_root_dir: A dictionary path in MASS.
    :type archive_root_dir: str
    :param mip_approved_variables: A list of dictionaries, each dictionary containing all the information specific to
        one |MIP output variable| required to specify which directories in the archive root directory need to be cleaned
    :type mip_approved_variables: List[Dict[str, str]]
    :param simulation:
    :type simulation:
    """
    logger = logging.getLogger(__name__)
    logger.info('CLEAN UP ARCHIVE DIRECTORY "{}" IN MASS.'.format(archive_root_dir))

    search_paths = list(map(get_mass_path, mip_approved_variables))

    logger.info('Removing all empty directories (recursively) in "{}".'.format(archive_root_dir))
    removed_dirs = mass_rm_empty_dirs(archive_root_dir, search_paths, simulation)
    logger.info('Remove following directories: {}'.format(', '.join(removed_dirs)))

    if simulation:
        logger.info('Clean up simulation complete.')
    else:
        logger.info('Clean up complete.')


def x_cleanup_archive_dir__mutmut_8(archive_root_dir: str, mip_approved_variables: List[Dict[str, str]], simulation: bool) -> None:
    """
    Clean up the archived files specified by ``mip_approved_variables`` in MASS by removing all empty directories.

    :param archive_root_dir: A dictionary path in MASS.
    :type archive_root_dir: str
    :param mip_approved_variables: A list of dictionaries, each dictionary containing all the information specific to
        one |MIP output variable| required to specify which directories in the archive root directory need to be cleaned
    :type mip_approved_variables: List[Dict[str, str]]
    :param simulation:
    :type simulation:
    """
    logger = logging.getLogger(__name__)
    logger.info('Clean up archive directory "{}" in MASS.'.format(archive_root_dir))

    search_paths = None

    logger.info('Removing all empty directories (recursively) in "{}".'.format(archive_root_dir))
    removed_dirs = mass_rm_empty_dirs(archive_root_dir, search_paths, simulation)
    logger.info('Remove following directories: {}'.format(', '.join(removed_dirs)))

    if simulation:
        logger.info('Clean up simulation complete.')
    else:
        logger.info('Clean up complete.')


def x_cleanup_archive_dir__mutmut_9(archive_root_dir: str, mip_approved_variables: List[Dict[str, str]], simulation: bool) -> None:
    """
    Clean up the archived files specified by ``mip_approved_variables`` in MASS by removing all empty directories.

    :param archive_root_dir: A dictionary path in MASS.
    :type archive_root_dir: str
    :param mip_approved_variables: A list of dictionaries, each dictionary containing all the information specific to
        one |MIP output variable| required to specify which directories in the archive root directory need to be cleaned
    :type mip_approved_variables: List[Dict[str, str]]
    :param simulation:
    :type simulation:
    """
    logger = logging.getLogger(__name__)
    logger.info('Clean up archive directory "{}" in MASS.'.format(archive_root_dir))

    search_paths = list(None)

    logger.info('Removing all empty directories (recursively) in "{}".'.format(archive_root_dir))
    removed_dirs = mass_rm_empty_dirs(archive_root_dir, search_paths, simulation)
    logger.info('Remove following directories: {}'.format(', '.join(removed_dirs)))

    if simulation:
        logger.info('Clean up simulation complete.')
    else:
        logger.info('Clean up complete.')


def x_cleanup_archive_dir__mutmut_10(archive_root_dir: str, mip_approved_variables: List[Dict[str, str]], simulation: bool) -> None:
    """
    Clean up the archived files specified by ``mip_approved_variables`` in MASS by removing all empty directories.

    :param archive_root_dir: A dictionary path in MASS.
    :type archive_root_dir: str
    :param mip_approved_variables: A list of dictionaries, each dictionary containing all the information specific to
        one |MIP output variable| required to specify which directories in the archive root directory need to be cleaned
    :type mip_approved_variables: List[Dict[str, str]]
    :param simulation:
    :type simulation:
    """
    logger = logging.getLogger(__name__)
    logger.info('Clean up archive directory "{}" in MASS.'.format(archive_root_dir))

    search_paths = list(map(None, mip_approved_variables))

    logger.info('Removing all empty directories (recursively) in "{}".'.format(archive_root_dir))
    removed_dirs = mass_rm_empty_dirs(archive_root_dir, search_paths, simulation)
    logger.info('Remove following directories: {}'.format(', '.join(removed_dirs)))

    if simulation:
        logger.info('Clean up simulation complete.')
    else:
        logger.info('Clean up complete.')


def x_cleanup_archive_dir__mutmut_11(archive_root_dir: str, mip_approved_variables: List[Dict[str, str]], simulation: bool) -> None:
    """
    Clean up the archived files specified by ``mip_approved_variables`` in MASS by removing all empty directories.

    :param archive_root_dir: A dictionary path in MASS.
    :type archive_root_dir: str
    :param mip_approved_variables: A list of dictionaries, each dictionary containing all the information specific to
        one |MIP output variable| required to specify which directories in the archive root directory need to be cleaned
    :type mip_approved_variables: List[Dict[str, str]]
    :param simulation:
    :type simulation:
    """
    logger = logging.getLogger(__name__)
    logger.info('Clean up archive directory "{}" in MASS.'.format(archive_root_dir))

    search_paths = list(map(get_mass_path, None))

    logger.info('Removing all empty directories (recursively) in "{}".'.format(archive_root_dir))
    removed_dirs = mass_rm_empty_dirs(archive_root_dir, search_paths, simulation)
    logger.info('Remove following directories: {}'.format(', '.join(removed_dirs)))

    if simulation:
        logger.info('Clean up simulation complete.')
    else:
        logger.info('Clean up complete.')


def x_cleanup_archive_dir__mutmut_12(archive_root_dir: str, mip_approved_variables: List[Dict[str, str]], simulation: bool) -> None:
    """
    Clean up the archived files specified by ``mip_approved_variables`` in MASS by removing all empty directories.

    :param archive_root_dir: A dictionary path in MASS.
    :type archive_root_dir: str
    :param mip_approved_variables: A list of dictionaries, each dictionary containing all the information specific to
        one |MIP output variable| required to specify which directories in the archive root directory need to be cleaned
    :type mip_approved_variables: List[Dict[str, str]]
    :param simulation:
    :type simulation:
    """
    logger = logging.getLogger(__name__)
    logger.info('Clean up archive directory "{}" in MASS.'.format(archive_root_dir))

    search_paths = list(map(mip_approved_variables))

    logger.info('Removing all empty directories (recursively) in "{}".'.format(archive_root_dir))
    removed_dirs = mass_rm_empty_dirs(archive_root_dir, search_paths, simulation)
    logger.info('Remove following directories: {}'.format(', '.join(removed_dirs)))

    if simulation:
        logger.info('Clean up simulation complete.')
    else:
        logger.info('Clean up complete.')


def x_cleanup_archive_dir__mutmut_13(archive_root_dir: str, mip_approved_variables: List[Dict[str, str]], simulation: bool) -> None:
    """
    Clean up the archived files specified by ``mip_approved_variables`` in MASS by removing all empty directories.

    :param archive_root_dir: A dictionary path in MASS.
    :type archive_root_dir: str
    :param mip_approved_variables: A list of dictionaries, each dictionary containing all the information specific to
        one |MIP output variable| required to specify which directories in the archive root directory need to be cleaned
    :type mip_approved_variables: List[Dict[str, str]]
    :param simulation:
    :type simulation:
    """
    logger = logging.getLogger(__name__)
    logger.info('Clean up archive directory "{}" in MASS.'.format(archive_root_dir))

    search_paths = list(map(get_mass_path, ))

    logger.info('Removing all empty directories (recursively) in "{}".'.format(archive_root_dir))
    removed_dirs = mass_rm_empty_dirs(archive_root_dir, search_paths, simulation)
    logger.info('Remove following directories: {}'.format(', '.join(removed_dirs)))

    if simulation:
        logger.info('Clean up simulation complete.')
    else:
        logger.info('Clean up complete.')


def x_cleanup_archive_dir__mutmut_14(archive_root_dir: str, mip_approved_variables: List[Dict[str, str]], simulation: bool) -> None:
    """
    Clean up the archived files specified by ``mip_approved_variables`` in MASS by removing all empty directories.

    :param archive_root_dir: A dictionary path in MASS.
    :type archive_root_dir: str
    :param mip_approved_variables: A list of dictionaries, each dictionary containing all the information specific to
        one |MIP output variable| required to specify which directories in the archive root directory need to be cleaned
    :type mip_approved_variables: List[Dict[str, str]]
    :param simulation:
    :type simulation:
    """
    logger = logging.getLogger(__name__)
    logger.info('Clean up archive directory "{}" in MASS.'.format(archive_root_dir))

    search_paths = list(map(get_mass_path, mip_approved_variables))

    logger.info(None)
    removed_dirs = mass_rm_empty_dirs(archive_root_dir, search_paths, simulation)
    logger.info('Remove following directories: {}'.format(', '.join(removed_dirs)))

    if simulation:
        logger.info('Clean up simulation complete.')
    else:
        logger.info('Clean up complete.')


def x_cleanup_archive_dir__mutmut_15(archive_root_dir: str, mip_approved_variables: List[Dict[str, str]], simulation: bool) -> None:
    """
    Clean up the archived files specified by ``mip_approved_variables`` in MASS by removing all empty directories.

    :param archive_root_dir: A dictionary path in MASS.
    :type archive_root_dir: str
    :param mip_approved_variables: A list of dictionaries, each dictionary containing all the information specific to
        one |MIP output variable| required to specify which directories in the archive root directory need to be cleaned
    :type mip_approved_variables: List[Dict[str, str]]
    :param simulation:
    :type simulation:
    """
    logger = logging.getLogger(__name__)
    logger.info('Clean up archive directory "{}" in MASS.'.format(archive_root_dir))

    search_paths = list(map(get_mass_path, mip_approved_variables))

    logger.info('Removing all empty directories (recursively) in "{}".'.format(None))
    removed_dirs = mass_rm_empty_dirs(archive_root_dir, search_paths, simulation)
    logger.info('Remove following directories: {}'.format(', '.join(removed_dirs)))

    if simulation:
        logger.info('Clean up simulation complete.')
    else:
        logger.info('Clean up complete.')


def x_cleanup_archive_dir__mutmut_16(archive_root_dir: str, mip_approved_variables: List[Dict[str, str]], simulation: bool) -> None:
    """
    Clean up the archived files specified by ``mip_approved_variables`` in MASS by removing all empty directories.

    :param archive_root_dir: A dictionary path in MASS.
    :type archive_root_dir: str
    :param mip_approved_variables: A list of dictionaries, each dictionary containing all the information specific to
        one |MIP output variable| required to specify which directories in the archive root directory need to be cleaned
    :type mip_approved_variables: List[Dict[str, str]]
    :param simulation:
    :type simulation:
    """
    logger = logging.getLogger(__name__)
    logger.info('Clean up archive directory "{}" in MASS.'.format(archive_root_dir))

    search_paths = list(map(get_mass_path, mip_approved_variables))

    logger.info('XXRemoving all empty directories (recursively) in "{}".XX'.format(archive_root_dir))
    removed_dirs = mass_rm_empty_dirs(archive_root_dir, search_paths, simulation)
    logger.info('Remove following directories: {}'.format(', '.join(removed_dirs)))

    if simulation:
        logger.info('Clean up simulation complete.')
    else:
        logger.info('Clean up complete.')


def x_cleanup_archive_dir__mutmut_17(archive_root_dir: str, mip_approved_variables: List[Dict[str, str]], simulation: bool) -> None:
    """
    Clean up the archived files specified by ``mip_approved_variables`` in MASS by removing all empty directories.

    :param archive_root_dir: A dictionary path in MASS.
    :type archive_root_dir: str
    :param mip_approved_variables: A list of dictionaries, each dictionary containing all the information specific to
        one |MIP output variable| required to specify which directories in the archive root directory need to be cleaned
    :type mip_approved_variables: List[Dict[str, str]]
    :param simulation:
    :type simulation:
    """
    logger = logging.getLogger(__name__)
    logger.info('Clean up archive directory "{}" in MASS.'.format(archive_root_dir))

    search_paths = list(map(get_mass_path, mip_approved_variables))

    logger.info('removing all empty directories (recursively) in "{}".'.format(archive_root_dir))
    removed_dirs = mass_rm_empty_dirs(archive_root_dir, search_paths, simulation)
    logger.info('Remove following directories: {}'.format(', '.join(removed_dirs)))

    if simulation:
        logger.info('Clean up simulation complete.')
    else:
        logger.info('Clean up complete.')


def x_cleanup_archive_dir__mutmut_18(archive_root_dir: str, mip_approved_variables: List[Dict[str, str]], simulation: bool) -> None:
    """
    Clean up the archived files specified by ``mip_approved_variables`` in MASS by removing all empty directories.

    :param archive_root_dir: A dictionary path in MASS.
    :type archive_root_dir: str
    :param mip_approved_variables: A list of dictionaries, each dictionary containing all the information specific to
        one |MIP output variable| required to specify which directories in the archive root directory need to be cleaned
    :type mip_approved_variables: List[Dict[str, str]]
    :param simulation:
    :type simulation:
    """
    logger = logging.getLogger(__name__)
    logger.info('Clean up archive directory "{}" in MASS.'.format(archive_root_dir))

    search_paths = list(map(get_mass_path, mip_approved_variables))

    logger.info('REMOVING ALL EMPTY DIRECTORIES (RECURSIVELY) IN "{}".'.format(archive_root_dir))
    removed_dirs = mass_rm_empty_dirs(archive_root_dir, search_paths, simulation)
    logger.info('Remove following directories: {}'.format(', '.join(removed_dirs)))

    if simulation:
        logger.info('Clean up simulation complete.')
    else:
        logger.info('Clean up complete.')


def x_cleanup_archive_dir__mutmut_19(archive_root_dir: str, mip_approved_variables: List[Dict[str, str]], simulation: bool) -> None:
    """
    Clean up the archived files specified by ``mip_approved_variables`` in MASS by removing all empty directories.

    :param archive_root_dir: A dictionary path in MASS.
    :type archive_root_dir: str
    :param mip_approved_variables: A list of dictionaries, each dictionary containing all the information specific to
        one |MIP output variable| required to specify which directories in the archive root directory need to be cleaned
    :type mip_approved_variables: List[Dict[str, str]]
    :param simulation:
    :type simulation:
    """
    logger = logging.getLogger(__name__)
    logger.info('Clean up archive directory "{}" in MASS.'.format(archive_root_dir))

    search_paths = list(map(get_mass_path, mip_approved_variables))

    logger.info('Removing all empty directories (recursively) in "{}".'.format(archive_root_dir))
    removed_dirs = None
    logger.info('Remove following directories: {}'.format(', '.join(removed_dirs)))

    if simulation:
        logger.info('Clean up simulation complete.')
    else:
        logger.info('Clean up complete.')


def x_cleanup_archive_dir__mutmut_20(archive_root_dir: str, mip_approved_variables: List[Dict[str, str]], simulation: bool) -> None:
    """
    Clean up the archived files specified by ``mip_approved_variables`` in MASS by removing all empty directories.

    :param archive_root_dir: A dictionary path in MASS.
    :type archive_root_dir: str
    :param mip_approved_variables: A list of dictionaries, each dictionary containing all the information specific to
        one |MIP output variable| required to specify which directories in the archive root directory need to be cleaned
    :type mip_approved_variables: List[Dict[str, str]]
    :param simulation:
    :type simulation:
    """
    logger = logging.getLogger(__name__)
    logger.info('Clean up archive directory "{}" in MASS.'.format(archive_root_dir))

    search_paths = list(map(get_mass_path, mip_approved_variables))

    logger.info('Removing all empty directories (recursively) in "{}".'.format(archive_root_dir))
    removed_dirs = mass_rm_empty_dirs(None, search_paths, simulation)
    logger.info('Remove following directories: {}'.format(', '.join(removed_dirs)))

    if simulation:
        logger.info('Clean up simulation complete.')
    else:
        logger.info('Clean up complete.')


def x_cleanup_archive_dir__mutmut_21(archive_root_dir: str, mip_approved_variables: List[Dict[str, str]], simulation: bool) -> None:
    """
    Clean up the archived files specified by ``mip_approved_variables`` in MASS by removing all empty directories.

    :param archive_root_dir: A dictionary path in MASS.
    :type archive_root_dir: str
    :param mip_approved_variables: A list of dictionaries, each dictionary containing all the information specific to
        one |MIP output variable| required to specify which directories in the archive root directory need to be cleaned
    :type mip_approved_variables: List[Dict[str, str]]
    :param simulation:
    :type simulation:
    """
    logger = logging.getLogger(__name__)
    logger.info('Clean up archive directory "{}" in MASS.'.format(archive_root_dir))

    search_paths = list(map(get_mass_path, mip_approved_variables))

    logger.info('Removing all empty directories (recursively) in "{}".'.format(archive_root_dir))
    removed_dirs = mass_rm_empty_dirs(archive_root_dir, None, simulation)
    logger.info('Remove following directories: {}'.format(', '.join(removed_dirs)))

    if simulation:
        logger.info('Clean up simulation complete.')
    else:
        logger.info('Clean up complete.')


def x_cleanup_archive_dir__mutmut_22(archive_root_dir: str, mip_approved_variables: List[Dict[str, str]], simulation: bool) -> None:
    """
    Clean up the archived files specified by ``mip_approved_variables`` in MASS by removing all empty directories.

    :param archive_root_dir: A dictionary path in MASS.
    :type archive_root_dir: str
    :param mip_approved_variables: A list of dictionaries, each dictionary containing all the information specific to
        one |MIP output variable| required to specify which directories in the archive root directory need to be cleaned
    :type mip_approved_variables: List[Dict[str, str]]
    :param simulation:
    :type simulation:
    """
    logger = logging.getLogger(__name__)
    logger.info('Clean up archive directory "{}" in MASS.'.format(archive_root_dir))

    search_paths = list(map(get_mass_path, mip_approved_variables))

    logger.info('Removing all empty directories (recursively) in "{}".'.format(archive_root_dir))
    removed_dirs = mass_rm_empty_dirs(archive_root_dir, search_paths, None)
    logger.info('Remove following directories: {}'.format(', '.join(removed_dirs)))

    if simulation:
        logger.info('Clean up simulation complete.')
    else:
        logger.info('Clean up complete.')


def x_cleanup_archive_dir__mutmut_23(archive_root_dir: str, mip_approved_variables: List[Dict[str, str]], simulation: bool) -> None:
    """
    Clean up the archived files specified by ``mip_approved_variables`` in MASS by removing all empty directories.

    :param archive_root_dir: A dictionary path in MASS.
    :type archive_root_dir: str
    :param mip_approved_variables: A list of dictionaries, each dictionary containing all the information specific to
        one |MIP output variable| required to specify which directories in the archive root directory need to be cleaned
    :type mip_approved_variables: List[Dict[str, str]]
    :param simulation:
    :type simulation:
    """
    logger = logging.getLogger(__name__)
    logger.info('Clean up archive directory "{}" in MASS.'.format(archive_root_dir))

    search_paths = list(map(get_mass_path, mip_approved_variables))

    logger.info('Removing all empty directories (recursively) in "{}".'.format(archive_root_dir))
    removed_dirs = mass_rm_empty_dirs(search_paths, simulation)
    logger.info('Remove following directories: {}'.format(', '.join(removed_dirs)))

    if simulation:
        logger.info('Clean up simulation complete.')
    else:
        logger.info('Clean up complete.')


def x_cleanup_archive_dir__mutmut_24(archive_root_dir: str, mip_approved_variables: List[Dict[str, str]], simulation: bool) -> None:
    """
    Clean up the archived files specified by ``mip_approved_variables`` in MASS by removing all empty directories.

    :param archive_root_dir: A dictionary path in MASS.
    :type archive_root_dir: str
    :param mip_approved_variables: A list of dictionaries, each dictionary containing all the information specific to
        one |MIP output variable| required to specify which directories in the archive root directory need to be cleaned
    :type mip_approved_variables: List[Dict[str, str]]
    :param simulation:
    :type simulation:
    """
    logger = logging.getLogger(__name__)
    logger.info('Clean up archive directory "{}" in MASS.'.format(archive_root_dir))

    search_paths = list(map(get_mass_path, mip_approved_variables))

    logger.info('Removing all empty directories (recursively) in "{}".'.format(archive_root_dir))
    removed_dirs = mass_rm_empty_dirs(archive_root_dir, simulation)
    logger.info('Remove following directories: {}'.format(', '.join(removed_dirs)))

    if simulation:
        logger.info('Clean up simulation complete.')
    else:
        logger.info('Clean up complete.')


def x_cleanup_archive_dir__mutmut_25(archive_root_dir: str, mip_approved_variables: List[Dict[str, str]], simulation: bool) -> None:
    """
    Clean up the archived files specified by ``mip_approved_variables`` in MASS by removing all empty directories.

    :param archive_root_dir: A dictionary path in MASS.
    :type archive_root_dir: str
    :param mip_approved_variables: A list of dictionaries, each dictionary containing all the information specific to
        one |MIP output variable| required to specify which directories in the archive root directory need to be cleaned
    :type mip_approved_variables: List[Dict[str, str]]
    :param simulation:
    :type simulation:
    """
    logger = logging.getLogger(__name__)
    logger.info('Clean up archive directory "{}" in MASS.'.format(archive_root_dir))

    search_paths = list(map(get_mass_path, mip_approved_variables))

    logger.info('Removing all empty directories (recursively) in "{}".'.format(archive_root_dir))
    removed_dirs = mass_rm_empty_dirs(archive_root_dir, search_paths, )
    logger.info('Remove following directories: {}'.format(', '.join(removed_dirs)))

    if simulation:
        logger.info('Clean up simulation complete.')
    else:
        logger.info('Clean up complete.')


def x_cleanup_archive_dir__mutmut_26(archive_root_dir: str, mip_approved_variables: List[Dict[str, str]], simulation: bool) -> None:
    """
    Clean up the archived files specified by ``mip_approved_variables`` in MASS by removing all empty directories.

    :param archive_root_dir: A dictionary path in MASS.
    :type archive_root_dir: str
    :param mip_approved_variables: A list of dictionaries, each dictionary containing all the information specific to
        one |MIP output variable| required to specify which directories in the archive root directory need to be cleaned
    :type mip_approved_variables: List[Dict[str, str]]
    :param simulation:
    :type simulation:
    """
    logger = logging.getLogger(__name__)
    logger.info('Clean up archive directory "{}" in MASS.'.format(archive_root_dir))

    search_paths = list(map(get_mass_path, mip_approved_variables))

    logger.info('Removing all empty directories (recursively) in "{}".'.format(archive_root_dir))
    removed_dirs = mass_rm_empty_dirs(archive_root_dir, search_paths, simulation)
    logger.info(None)

    if simulation:
        logger.info('Clean up simulation complete.')
    else:
        logger.info('Clean up complete.')


def x_cleanup_archive_dir__mutmut_27(archive_root_dir: str, mip_approved_variables: List[Dict[str, str]], simulation: bool) -> None:
    """
    Clean up the archived files specified by ``mip_approved_variables`` in MASS by removing all empty directories.

    :param archive_root_dir: A dictionary path in MASS.
    :type archive_root_dir: str
    :param mip_approved_variables: A list of dictionaries, each dictionary containing all the information specific to
        one |MIP output variable| required to specify which directories in the archive root directory need to be cleaned
    :type mip_approved_variables: List[Dict[str, str]]
    :param simulation:
    :type simulation:
    """
    logger = logging.getLogger(__name__)
    logger.info('Clean up archive directory "{}" in MASS.'.format(archive_root_dir))

    search_paths = list(map(get_mass_path, mip_approved_variables))

    logger.info('Removing all empty directories (recursively) in "{}".'.format(archive_root_dir))
    removed_dirs = mass_rm_empty_dirs(archive_root_dir, search_paths, simulation)
    logger.info('Remove following directories: {}'.format(None))

    if simulation:
        logger.info('Clean up simulation complete.')
    else:
        logger.info('Clean up complete.')


def x_cleanup_archive_dir__mutmut_28(archive_root_dir: str, mip_approved_variables: List[Dict[str, str]], simulation: bool) -> None:
    """
    Clean up the archived files specified by ``mip_approved_variables`` in MASS by removing all empty directories.

    :param archive_root_dir: A dictionary path in MASS.
    :type archive_root_dir: str
    :param mip_approved_variables: A list of dictionaries, each dictionary containing all the information specific to
        one |MIP output variable| required to specify which directories in the archive root directory need to be cleaned
    :type mip_approved_variables: List[Dict[str, str]]
    :param simulation:
    :type simulation:
    """
    logger = logging.getLogger(__name__)
    logger.info('Clean up archive directory "{}" in MASS.'.format(archive_root_dir))

    search_paths = list(map(get_mass_path, mip_approved_variables))

    logger.info('Removing all empty directories (recursively) in "{}".'.format(archive_root_dir))
    removed_dirs = mass_rm_empty_dirs(archive_root_dir, search_paths, simulation)
    logger.info('XXRemove following directories: {}XX'.format(', '.join(removed_dirs)))

    if simulation:
        logger.info('Clean up simulation complete.')
    else:
        logger.info('Clean up complete.')


def x_cleanup_archive_dir__mutmut_29(archive_root_dir: str, mip_approved_variables: List[Dict[str, str]], simulation: bool) -> None:
    """
    Clean up the archived files specified by ``mip_approved_variables`` in MASS by removing all empty directories.

    :param archive_root_dir: A dictionary path in MASS.
    :type archive_root_dir: str
    :param mip_approved_variables: A list of dictionaries, each dictionary containing all the information specific to
        one |MIP output variable| required to specify which directories in the archive root directory need to be cleaned
    :type mip_approved_variables: List[Dict[str, str]]
    :param simulation:
    :type simulation:
    """
    logger = logging.getLogger(__name__)
    logger.info('Clean up archive directory "{}" in MASS.'.format(archive_root_dir))

    search_paths = list(map(get_mass_path, mip_approved_variables))

    logger.info('Removing all empty directories (recursively) in "{}".'.format(archive_root_dir))
    removed_dirs = mass_rm_empty_dirs(archive_root_dir, search_paths, simulation)
    logger.info('remove following directories: {}'.format(', '.join(removed_dirs)))

    if simulation:
        logger.info('Clean up simulation complete.')
    else:
        logger.info('Clean up complete.')


def x_cleanup_archive_dir__mutmut_30(archive_root_dir: str, mip_approved_variables: List[Dict[str, str]], simulation: bool) -> None:
    """
    Clean up the archived files specified by ``mip_approved_variables`` in MASS by removing all empty directories.

    :param archive_root_dir: A dictionary path in MASS.
    :type archive_root_dir: str
    :param mip_approved_variables: A list of dictionaries, each dictionary containing all the information specific to
        one |MIP output variable| required to specify which directories in the archive root directory need to be cleaned
    :type mip_approved_variables: List[Dict[str, str]]
    :param simulation:
    :type simulation:
    """
    logger = logging.getLogger(__name__)
    logger.info('Clean up archive directory "{}" in MASS.'.format(archive_root_dir))

    search_paths = list(map(get_mass_path, mip_approved_variables))

    logger.info('Removing all empty directories (recursively) in "{}".'.format(archive_root_dir))
    removed_dirs = mass_rm_empty_dirs(archive_root_dir, search_paths, simulation)
    logger.info('REMOVE FOLLOWING DIRECTORIES: {}'.format(', '.join(removed_dirs)))

    if simulation:
        logger.info('Clean up simulation complete.')
    else:
        logger.info('Clean up complete.')


def x_cleanup_archive_dir__mutmut_31(archive_root_dir: str, mip_approved_variables: List[Dict[str, str]], simulation: bool) -> None:
    """
    Clean up the archived files specified by ``mip_approved_variables`` in MASS by removing all empty directories.

    :param archive_root_dir: A dictionary path in MASS.
    :type archive_root_dir: str
    :param mip_approved_variables: A list of dictionaries, each dictionary containing all the information specific to
        one |MIP output variable| required to specify which directories in the archive root directory need to be cleaned
    :type mip_approved_variables: List[Dict[str, str]]
    :param simulation:
    :type simulation:
    """
    logger = logging.getLogger(__name__)
    logger.info('Clean up archive directory "{}" in MASS.'.format(archive_root_dir))

    search_paths = list(map(get_mass_path, mip_approved_variables))

    logger.info('Removing all empty directories (recursively) in "{}".'.format(archive_root_dir))
    removed_dirs = mass_rm_empty_dirs(archive_root_dir, search_paths, simulation)
    logger.info('Remove following directories: {}'.format(', '.join(None)))

    if simulation:
        logger.info('Clean up simulation complete.')
    else:
        logger.info('Clean up complete.')


def x_cleanup_archive_dir__mutmut_32(archive_root_dir: str, mip_approved_variables: List[Dict[str, str]], simulation: bool) -> None:
    """
    Clean up the archived files specified by ``mip_approved_variables`` in MASS by removing all empty directories.

    :param archive_root_dir: A dictionary path in MASS.
    :type archive_root_dir: str
    :param mip_approved_variables: A list of dictionaries, each dictionary containing all the information specific to
        one |MIP output variable| required to specify which directories in the archive root directory need to be cleaned
    :type mip_approved_variables: List[Dict[str, str]]
    :param simulation:
    :type simulation:
    """
    logger = logging.getLogger(__name__)
    logger.info('Clean up archive directory "{}" in MASS.'.format(archive_root_dir))

    search_paths = list(map(get_mass_path, mip_approved_variables))

    logger.info('Removing all empty directories (recursively) in "{}".'.format(archive_root_dir))
    removed_dirs = mass_rm_empty_dirs(archive_root_dir, search_paths, simulation)
    logger.info('Remove following directories: {}'.format('XX, XX'.join(removed_dirs)))

    if simulation:
        logger.info('Clean up simulation complete.')
    else:
        logger.info('Clean up complete.')


def x_cleanup_archive_dir__mutmut_33(archive_root_dir: str, mip_approved_variables: List[Dict[str, str]], simulation: bool) -> None:
    """
    Clean up the archived files specified by ``mip_approved_variables`` in MASS by removing all empty directories.

    :param archive_root_dir: A dictionary path in MASS.
    :type archive_root_dir: str
    :param mip_approved_variables: A list of dictionaries, each dictionary containing all the information specific to
        one |MIP output variable| required to specify which directories in the archive root directory need to be cleaned
    :type mip_approved_variables: List[Dict[str, str]]
    :param simulation:
    :type simulation:
    """
    logger = logging.getLogger(__name__)
    logger.info('Clean up archive directory "{}" in MASS.'.format(archive_root_dir))

    search_paths = list(map(get_mass_path, mip_approved_variables))

    logger.info('Removing all empty directories (recursively) in "{}".'.format(archive_root_dir))
    removed_dirs = mass_rm_empty_dirs(archive_root_dir, search_paths, simulation)
    logger.info('Remove following directories: {}'.format(', '.join(removed_dirs)))

    if simulation:
        logger.info(None)
    else:
        logger.info('Clean up complete.')


def x_cleanup_archive_dir__mutmut_34(archive_root_dir: str, mip_approved_variables: List[Dict[str, str]], simulation: bool) -> None:
    """
    Clean up the archived files specified by ``mip_approved_variables`` in MASS by removing all empty directories.

    :param archive_root_dir: A dictionary path in MASS.
    :type archive_root_dir: str
    :param mip_approved_variables: A list of dictionaries, each dictionary containing all the information specific to
        one |MIP output variable| required to specify which directories in the archive root directory need to be cleaned
    :type mip_approved_variables: List[Dict[str, str]]
    :param simulation:
    :type simulation:
    """
    logger = logging.getLogger(__name__)
    logger.info('Clean up archive directory "{}" in MASS.'.format(archive_root_dir))

    search_paths = list(map(get_mass_path, mip_approved_variables))

    logger.info('Removing all empty directories (recursively) in "{}".'.format(archive_root_dir))
    removed_dirs = mass_rm_empty_dirs(archive_root_dir, search_paths, simulation)
    logger.info('Remove following directories: {}'.format(', '.join(removed_dirs)))

    if simulation:
        logger.info('XXClean up simulation complete.XX')
    else:
        logger.info('Clean up complete.')


def x_cleanup_archive_dir__mutmut_35(archive_root_dir: str, mip_approved_variables: List[Dict[str, str]], simulation: bool) -> None:
    """
    Clean up the archived files specified by ``mip_approved_variables`` in MASS by removing all empty directories.

    :param archive_root_dir: A dictionary path in MASS.
    :type archive_root_dir: str
    :param mip_approved_variables: A list of dictionaries, each dictionary containing all the information specific to
        one |MIP output variable| required to specify which directories in the archive root directory need to be cleaned
    :type mip_approved_variables: List[Dict[str, str]]
    :param simulation:
    :type simulation:
    """
    logger = logging.getLogger(__name__)
    logger.info('Clean up archive directory "{}" in MASS.'.format(archive_root_dir))

    search_paths = list(map(get_mass_path, mip_approved_variables))

    logger.info('Removing all empty directories (recursively) in "{}".'.format(archive_root_dir))
    removed_dirs = mass_rm_empty_dirs(archive_root_dir, search_paths, simulation)
    logger.info('Remove following directories: {}'.format(', '.join(removed_dirs)))

    if simulation:
        logger.info('clean up simulation complete.')
    else:
        logger.info('Clean up complete.')


def x_cleanup_archive_dir__mutmut_36(archive_root_dir: str, mip_approved_variables: List[Dict[str, str]], simulation: bool) -> None:
    """
    Clean up the archived files specified by ``mip_approved_variables`` in MASS by removing all empty directories.

    :param archive_root_dir: A dictionary path in MASS.
    :type archive_root_dir: str
    :param mip_approved_variables: A list of dictionaries, each dictionary containing all the information specific to
        one |MIP output variable| required to specify which directories in the archive root directory need to be cleaned
    :type mip_approved_variables: List[Dict[str, str]]
    :param simulation:
    :type simulation:
    """
    logger = logging.getLogger(__name__)
    logger.info('Clean up archive directory "{}" in MASS.'.format(archive_root_dir))

    search_paths = list(map(get_mass_path, mip_approved_variables))

    logger.info('Removing all empty directories (recursively) in "{}".'.format(archive_root_dir))
    removed_dirs = mass_rm_empty_dirs(archive_root_dir, search_paths, simulation)
    logger.info('Remove following directories: {}'.format(', '.join(removed_dirs)))

    if simulation:
        logger.info('CLEAN UP SIMULATION COMPLETE.')
    else:
        logger.info('Clean up complete.')


def x_cleanup_archive_dir__mutmut_37(archive_root_dir: str, mip_approved_variables: List[Dict[str, str]], simulation: bool) -> None:
    """
    Clean up the archived files specified by ``mip_approved_variables`` in MASS by removing all empty directories.

    :param archive_root_dir: A dictionary path in MASS.
    :type archive_root_dir: str
    :param mip_approved_variables: A list of dictionaries, each dictionary containing all the information specific to
        one |MIP output variable| required to specify which directories in the archive root directory need to be cleaned
    :type mip_approved_variables: List[Dict[str, str]]
    :param simulation:
    :type simulation:
    """
    logger = logging.getLogger(__name__)
    logger.info('Clean up archive directory "{}" in MASS.'.format(archive_root_dir))

    search_paths = list(map(get_mass_path, mip_approved_variables))

    logger.info('Removing all empty directories (recursively) in "{}".'.format(archive_root_dir))
    removed_dirs = mass_rm_empty_dirs(archive_root_dir, search_paths, simulation)
    logger.info('Remove following directories: {}'.format(', '.join(removed_dirs)))

    if simulation:
        logger.info('Clean up simulation complete.')
    else:
        logger.info(None)


def x_cleanup_archive_dir__mutmut_38(archive_root_dir: str, mip_approved_variables: List[Dict[str, str]], simulation: bool) -> None:
    """
    Clean up the archived files specified by ``mip_approved_variables`` in MASS by removing all empty directories.

    :param archive_root_dir: A dictionary path in MASS.
    :type archive_root_dir: str
    :param mip_approved_variables: A list of dictionaries, each dictionary containing all the information specific to
        one |MIP output variable| required to specify which directories in the archive root directory need to be cleaned
    :type mip_approved_variables: List[Dict[str, str]]
    :param simulation:
    :type simulation:
    """
    logger = logging.getLogger(__name__)
    logger.info('Clean up archive directory "{}" in MASS.'.format(archive_root_dir))

    search_paths = list(map(get_mass_path, mip_approved_variables))

    logger.info('Removing all empty directories (recursively) in "{}".'.format(archive_root_dir))
    removed_dirs = mass_rm_empty_dirs(archive_root_dir, search_paths, simulation)
    logger.info('Remove following directories: {}'.format(', '.join(removed_dirs)))

    if simulation:
        logger.info('Clean up simulation complete.')
    else:
        logger.info('XXClean up complete.XX')


def x_cleanup_archive_dir__mutmut_39(archive_root_dir: str, mip_approved_variables: List[Dict[str, str]], simulation: bool) -> None:
    """
    Clean up the archived files specified by ``mip_approved_variables`` in MASS by removing all empty directories.

    :param archive_root_dir: A dictionary path in MASS.
    :type archive_root_dir: str
    :param mip_approved_variables: A list of dictionaries, each dictionary containing all the information specific to
        one |MIP output variable| required to specify which directories in the archive root directory need to be cleaned
    :type mip_approved_variables: List[Dict[str, str]]
    :param simulation:
    :type simulation:
    """
    logger = logging.getLogger(__name__)
    logger.info('Clean up archive directory "{}" in MASS.'.format(archive_root_dir))

    search_paths = list(map(get_mass_path, mip_approved_variables))

    logger.info('Removing all empty directories (recursively) in "{}".'.format(archive_root_dir))
    removed_dirs = mass_rm_empty_dirs(archive_root_dir, search_paths, simulation)
    logger.info('Remove following directories: {}'.format(', '.join(removed_dirs)))

    if simulation:
        logger.info('Clean up simulation complete.')
    else:
        logger.info('clean up complete.')


def x_cleanup_archive_dir__mutmut_40(archive_root_dir: str, mip_approved_variables: List[Dict[str, str]], simulation: bool) -> None:
    """
    Clean up the archived files specified by ``mip_approved_variables`` in MASS by removing all empty directories.

    :param archive_root_dir: A dictionary path in MASS.
    :type archive_root_dir: str
    :param mip_approved_variables: A list of dictionaries, each dictionary containing all the information specific to
        one |MIP output variable| required to specify which directories in the archive root directory need to be cleaned
    :type mip_approved_variables: List[Dict[str, str]]
    :param simulation:
    :type simulation:
    """
    logger = logging.getLogger(__name__)
    logger.info('Clean up archive directory "{}" in MASS.'.format(archive_root_dir))

    search_paths = list(map(get_mass_path, mip_approved_variables))

    logger.info('Removing all empty directories (recursively) in "{}".'.format(archive_root_dir))
    removed_dirs = mass_rm_empty_dirs(archive_root_dir, search_paths, simulation)
    logger.info('Remove following directories: {}'.format(', '.join(removed_dirs)))

    if simulation:
        logger.info('Clean up simulation complete.')
    else:
        logger.info('CLEAN UP COMPLETE.')

x_cleanup_archive_dir__mutmut_mutants : ClassVar[MutantDict] = {
'x_cleanup_archive_dir__mutmut_1': x_cleanup_archive_dir__mutmut_1, 
    'x_cleanup_archive_dir__mutmut_2': x_cleanup_archive_dir__mutmut_2, 
    'x_cleanup_archive_dir__mutmut_3': x_cleanup_archive_dir__mutmut_3, 
    'x_cleanup_archive_dir__mutmut_4': x_cleanup_archive_dir__mutmut_4, 
    'x_cleanup_archive_dir__mutmut_5': x_cleanup_archive_dir__mutmut_5, 
    'x_cleanup_archive_dir__mutmut_6': x_cleanup_archive_dir__mutmut_6, 
    'x_cleanup_archive_dir__mutmut_7': x_cleanup_archive_dir__mutmut_7, 
    'x_cleanup_archive_dir__mutmut_8': x_cleanup_archive_dir__mutmut_8, 
    'x_cleanup_archive_dir__mutmut_9': x_cleanup_archive_dir__mutmut_9, 
    'x_cleanup_archive_dir__mutmut_10': x_cleanup_archive_dir__mutmut_10, 
    'x_cleanup_archive_dir__mutmut_11': x_cleanup_archive_dir__mutmut_11, 
    'x_cleanup_archive_dir__mutmut_12': x_cleanup_archive_dir__mutmut_12, 
    'x_cleanup_archive_dir__mutmut_13': x_cleanup_archive_dir__mutmut_13, 
    'x_cleanup_archive_dir__mutmut_14': x_cleanup_archive_dir__mutmut_14, 
    'x_cleanup_archive_dir__mutmut_15': x_cleanup_archive_dir__mutmut_15, 
    'x_cleanup_archive_dir__mutmut_16': x_cleanup_archive_dir__mutmut_16, 
    'x_cleanup_archive_dir__mutmut_17': x_cleanup_archive_dir__mutmut_17, 
    'x_cleanup_archive_dir__mutmut_18': x_cleanup_archive_dir__mutmut_18, 
    'x_cleanup_archive_dir__mutmut_19': x_cleanup_archive_dir__mutmut_19, 
    'x_cleanup_archive_dir__mutmut_20': x_cleanup_archive_dir__mutmut_20, 
    'x_cleanup_archive_dir__mutmut_21': x_cleanup_archive_dir__mutmut_21, 
    'x_cleanup_archive_dir__mutmut_22': x_cleanup_archive_dir__mutmut_22, 
    'x_cleanup_archive_dir__mutmut_23': x_cleanup_archive_dir__mutmut_23, 
    'x_cleanup_archive_dir__mutmut_24': x_cleanup_archive_dir__mutmut_24, 
    'x_cleanup_archive_dir__mutmut_25': x_cleanup_archive_dir__mutmut_25, 
    'x_cleanup_archive_dir__mutmut_26': x_cleanup_archive_dir__mutmut_26, 
    'x_cleanup_archive_dir__mutmut_27': x_cleanup_archive_dir__mutmut_27, 
    'x_cleanup_archive_dir__mutmut_28': x_cleanup_archive_dir__mutmut_28, 
    'x_cleanup_archive_dir__mutmut_29': x_cleanup_archive_dir__mutmut_29, 
    'x_cleanup_archive_dir__mutmut_30': x_cleanup_archive_dir__mutmut_30, 
    'x_cleanup_archive_dir__mutmut_31': x_cleanup_archive_dir__mutmut_31, 
    'x_cleanup_archive_dir__mutmut_32': x_cleanup_archive_dir__mutmut_32, 
    'x_cleanup_archive_dir__mutmut_33': x_cleanup_archive_dir__mutmut_33, 
    'x_cleanup_archive_dir__mutmut_34': x_cleanup_archive_dir__mutmut_34, 
    'x_cleanup_archive_dir__mutmut_35': x_cleanup_archive_dir__mutmut_35, 
    'x_cleanup_archive_dir__mutmut_36': x_cleanup_archive_dir__mutmut_36, 
    'x_cleanup_archive_dir__mutmut_37': x_cleanup_archive_dir__mutmut_37, 
    'x_cleanup_archive_dir__mutmut_38': x_cleanup_archive_dir__mutmut_38, 
    'x_cleanup_archive_dir__mutmut_39': x_cleanup_archive_dir__mutmut_39, 
    'x_cleanup_archive_dir__mutmut_40': x_cleanup_archive_dir__mutmut_40
}

def cleanup_archive_dir(*args, **kwargs):
    result = _mutmut_trampoline(x_cleanup_archive_dir__mutmut_orig, x_cleanup_archive_dir__mutmut_mutants, args, kwargs)
    return result 

cleanup_archive_dir.__signature__ = _mutmut_signature(x_cleanup_archive_dir__mutmut_orig)
x_cleanup_archive_dir__mutmut_orig.__name__ = 'x_cleanup_archive_dir'


def x_get_mass_path__mutmut_orig(var_dict: Dict[str, str]) -> str:
    """
    Get the path to the directory on MASS for the |MIP output variable| specified by the given information dictionary.

    :param var_dict: A dictionary containing all the  information specific to this | MIP output variable|.
    :type var_dict: Dict[str, str]
    :return: Path to the MASS directory for the MIP variable
    :rtype: str
    """
    return os.path.join(var_dict['mass_path'], var_dict['mass_status_suffix'])


def x_get_mass_path__mutmut_1(var_dict: Dict[str, str]) -> str:
    """
    Get the path to the directory on MASS for the |MIP output variable| specified by the given information dictionary.

    :param var_dict: A dictionary containing all the  information specific to this | MIP output variable|.
    :type var_dict: Dict[str, str]
    :return: Path to the MASS directory for the MIP variable
    :rtype: str
    """
    return os.path.join(None, var_dict['mass_status_suffix'])


def x_get_mass_path__mutmut_2(var_dict: Dict[str, str]) -> str:
    """
    Get the path to the directory on MASS for the |MIP output variable| specified by the given information dictionary.

    :param var_dict: A dictionary containing all the  information specific to this | MIP output variable|.
    :type var_dict: Dict[str, str]
    :return: Path to the MASS directory for the MIP variable
    :rtype: str
    """
    return os.path.join(var_dict['mass_path'], None)


def x_get_mass_path__mutmut_3(var_dict: Dict[str, str]) -> str:
    """
    Get the path to the directory on MASS for the |MIP output variable| specified by the given information dictionary.

    :param var_dict: A dictionary containing all the  information specific to this | MIP output variable|.
    :type var_dict: Dict[str, str]
    :return: Path to the MASS directory for the MIP variable
    :rtype: str
    """
    return os.path.join(var_dict['mass_status_suffix'])


def x_get_mass_path__mutmut_4(var_dict: Dict[str, str]) -> str:
    """
    Get the path to the directory on MASS for the |MIP output variable| specified by the given information dictionary.

    :param var_dict: A dictionary containing all the  information specific to this | MIP output variable|.
    :type var_dict: Dict[str, str]
    :return: Path to the MASS directory for the MIP variable
    :rtype: str
    """
    return os.path.join(var_dict['mass_path'], )


def x_get_mass_path__mutmut_5(var_dict: Dict[str, str]) -> str:
    """
    Get the path to the directory on MASS for the |MIP output variable| specified by the given information dictionary.

    :param var_dict: A dictionary containing all the  information specific to this | MIP output variable|.
    :type var_dict: Dict[str, str]
    :return: Path to the MASS directory for the MIP variable
    :rtype: str
    """
    return os.path.join(var_dict['XXmass_pathXX'], var_dict['mass_status_suffix'])


def x_get_mass_path__mutmut_6(var_dict: Dict[str, str]) -> str:
    """
    Get the path to the directory on MASS for the |MIP output variable| specified by the given information dictionary.

    :param var_dict: A dictionary containing all the  information specific to this | MIP output variable|.
    :type var_dict: Dict[str, str]
    :return: Path to the MASS directory for the MIP variable
    :rtype: str
    """
    return os.path.join(var_dict['MASS_PATH'], var_dict['mass_status_suffix'])


def x_get_mass_path__mutmut_7(var_dict: Dict[str, str]) -> str:
    """
    Get the path to the directory on MASS for the |MIP output variable| specified by the given information dictionary.

    :param var_dict: A dictionary containing all the  information specific to this | MIP output variable|.
    :type var_dict: Dict[str, str]
    :return: Path to the MASS directory for the MIP variable
    :rtype: str
    """
    return os.path.join(var_dict['mass_path'], var_dict['XXmass_status_suffixXX'])


def x_get_mass_path__mutmut_8(var_dict: Dict[str, str]) -> str:
    """
    Get the path to the directory on MASS for the |MIP output variable| specified by the given information dictionary.

    :param var_dict: A dictionary containing all the  information specific to this | MIP output variable|.
    :type var_dict: Dict[str, str]
    :return: Path to the MASS directory for the MIP variable
    :rtype: str
    """
    return os.path.join(var_dict['mass_path'], var_dict['MASS_STATUS_SUFFIX'])

x_get_mass_path__mutmut_mutants : ClassVar[MutantDict] = {
'x_get_mass_path__mutmut_1': x_get_mass_path__mutmut_1, 
    'x_get_mass_path__mutmut_2': x_get_mass_path__mutmut_2, 
    'x_get_mass_path__mutmut_3': x_get_mass_path__mutmut_3, 
    'x_get_mass_path__mutmut_4': x_get_mass_path__mutmut_4, 
    'x_get_mass_path__mutmut_5': x_get_mass_path__mutmut_5, 
    'x_get_mass_path__mutmut_6': x_get_mass_path__mutmut_6, 
    'x_get_mass_path__mutmut_7': x_get_mass_path__mutmut_7, 
    'x_get_mass_path__mutmut_8': x_get_mass_path__mutmut_8
}

def get_mass_path(*args, **kwargs):
    result = _mutmut_trampoline(x_get_mass_path__mutmut_orig, x_get_mass_path__mutmut_mutants, args, kwargs)
    return result 

get_mass_path.__signature__ = _mutmut_signature(x_get_mass_path__mutmut_orig)
x_get_mass_path__mutmut_orig.__name__ = 'x_get_mass_path'
