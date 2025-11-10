# (C) British Crown Copyright 2019-2025, Met Office.
# Please see LICENSE.md for license details.
"""
The :mod:`mass` module contains the code required to archive
|output netCDF files| to MASS.
"""
import datetime
import functools
import logging
import os
import re

from typing import List, Dict, Any

from cdds.archive.constants import DATA_PUBLICATION_STATUS_DICT
from cdds.archive.exception import NoDataToArchiveError
from cdds.archive.mass import (archive_files, construct_mass_paths, construct_archive_dir_mass_path,
                               check_stored_status, cleanup_archive_dir)
from cdds.common import get_most_recent_file
from cdds.common.constants import (APPROVED_VARS_PREFIX,
                                   APPROVED_VARS_VARIABLE_REGEX,
                                   APPROVED_VARS_FILENAME_REGEX,
                                   APPROVED_VARS_FILENAME_STREAM_REGEX,
                                   DATESTAMP_TEMPLATE, DATESTAMP_PARSER_STR)
from cdds.common.cdds_files.cdds_directories import requested_variables_file
from cdds.common.plugins.plugins import PluginStore
from cdds.common.request.request import Request
from cdds.common.variables import RequestedVariablesList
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


def x_store_mip_output_data__mutmut_orig(request: Request, stream: str, mip_approved_variables_file: str) -> int:
    """
    Archive the |output netCDF files| in MASS.

    :param request: Request object containing information to store netCDF files
    :type request: Request
    :param stream: The |Stream identifier| of the |MIP output variables| to be processed.
        If none, all variables will be processed.
    :type stream: str
    :param mip_approved_variables_file: The path to approved variables file output by CDDS quality control.
    :type mip_approved_variables_file: str
    :return: Number of critical issues
    :rtype: int
    """
    # Retrieve the logger.
    logger = logging.getLogger(__name__)

    # Read the request information.

    if request.data.data_version:
        try:
            datestamp_obj = datetime.datetime.strptime(request.data.data_version, DATESTAMP_PARSER_STR)
        except ValueError:
            raise RuntimeError('Invalid data version timestamp supplied.')
    else:
        datestamp_obj = datetime.datetime.now()

    datestamp = DATESTAMP_TEMPLATE.format(dt=datestamp_obj)

    logger.info('Running CDDS archive for the following package:\nrequest_id: {request_id}\npackage: {package}\n'
                ''.format(package=request.common.package, request_id=request.data.model_workflow_id))
    mip_approved_variables = get_variables_to_process(request, mip_approved_variables_file, stream)
    mip_approved_variables = retrieve_file_paths(mip_approved_variables, request)

    mass_path_root = os.path.join(request.data.output_mass_root, request.data.output_mass_suffix)
    new_status = DATA_PUBLICATION_STATUS_DICT['EMBARGOED']
    mip_approved_variables = construct_mass_paths(
        mip_approved_variables, request, mass_path_root, datestamp, new_status
    )

    # Clean up archive directory to avoid left empty directories
    archive_dir = construct_archive_dir_mass_path(mass_path_root, request)
    cleanup_archive_dir(archive_dir, mip_approved_variables, request.common.simulation)

    mip_approved_variables, invalid_variables = check_stored_status(mip_approved_variables, archive_dir)

    num_critical_issues_in_checks = len(invalid_variables)
    logger.info('Comparing datasets to data in MASS found {} critical issues'.format(num_critical_issues_in_checks))

    # Archive the 'output netCDF files' in MASS.
    archive_files(mip_approved_variables, request.common.simulation)

    return num_critical_issues_in_checks


def x_store_mip_output_data__mutmut_1(request: Request, stream: str, mip_approved_variables_file: str) -> int:
    """
    Archive the |output netCDF files| in MASS.

    :param request: Request object containing information to store netCDF files
    :type request: Request
    :param stream: The |Stream identifier| of the |MIP output variables| to be processed.
        If none, all variables will be processed.
    :type stream: str
    :param mip_approved_variables_file: The path to approved variables file output by CDDS quality control.
    :type mip_approved_variables_file: str
    :return: Number of critical issues
    :rtype: int
    """
    # Retrieve the logger.
    logger = None

    # Read the request information.

    if request.data.data_version:
        try:
            datestamp_obj = datetime.datetime.strptime(request.data.data_version, DATESTAMP_PARSER_STR)
        except ValueError:
            raise RuntimeError('Invalid data version timestamp supplied.')
    else:
        datestamp_obj = datetime.datetime.now()

    datestamp = DATESTAMP_TEMPLATE.format(dt=datestamp_obj)

    logger.info('Running CDDS archive for the following package:\nrequest_id: {request_id}\npackage: {package}\n'
                ''.format(package=request.common.package, request_id=request.data.model_workflow_id))
    mip_approved_variables = get_variables_to_process(request, mip_approved_variables_file, stream)
    mip_approved_variables = retrieve_file_paths(mip_approved_variables, request)

    mass_path_root = os.path.join(request.data.output_mass_root, request.data.output_mass_suffix)
    new_status = DATA_PUBLICATION_STATUS_DICT['EMBARGOED']
    mip_approved_variables = construct_mass_paths(
        mip_approved_variables, request, mass_path_root, datestamp, new_status
    )

    # Clean up archive directory to avoid left empty directories
    archive_dir = construct_archive_dir_mass_path(mass_path_root, request)
    cleanup_archive_dir(archive_dir, mip_approved_variables, request.common.simulation)

    mip_approved_variables, invalid_variables = check_stored_status(mip_approved_variables, archive_dir)

    num_critical_issues_in_checks = len(invalid_variables)
    logger.info('Comparing datasets to data in MASS found {} critical issues'.format(num_critical_issues_in_checks))

    # Archive the 'output netCDF files' in MASS.
    archive_files(mip_approved_variables, request.common.simulation)

    return num_critical_issues_in_checks


def x_store_mip_output_data__mutmut_2(request: Request, stream: str, mip_approved_variables_file: str) -> int:
    """
    Archive the |output netCDF files| in MASS.

    :param request: Request object containing information to store netCDF files
    :type request: Request
    :param stream: The |Stream identifier| of the |MIP output variables| to be processed.
        If none, all variables will be processed.
    :type stream: str
    :param mip_approved_variables_file: The path to approved variables file output by CDDS quality control.
    :type mip_approved_variables_file: str
    :return: Number of critical issues
    :rtype: int
    """
    # Retrieve the logger.
    logger = logging.getLogger(None)

    # Read the request information.

    if request.data.data_version:
        try:
            datestamp_obj = datetime.datetime.strptime(request.data.data_version, DATESTAMP_PARSER_STR)
        except ValueError:
            raise RuntimeError('Invalid data version timestamp supplied.')
    else:
        datestamp_obj = datetime.datetime.now()

    datestamp = DATESTAMP_TEMPLATE.format(dt=datestamp_obj)

    logger.info('Running CDDS archive for the following package:\nrequest_id: {request_id}\npackage: {package}\n'
                ''.format(package=request.common.package, request_id=request.data.model_workflow_id))
    mip_approved_variables = get_variables_to_process(request, mip_approved_variables_file, stream)
    mip_approved_variables = retrieve_file_paths(mip_approved_variables, request)

    mass_path_root = os.path.join(request.data.output_mass_root, request.data.output_mass_suffix)
    new_status = DATA_PUBLICATION_STATUS_DICT['EMBARGOED']
    mip_approved_variables = construct_mass_paths(
        mip_approved_variables, request, mass_path_root, datestamp, new_status
    )

    # Clean up archive directory to avoid left empty directories
    archive_dir = construct_archive_dir_mass_path(mass_path_root, request)
    cleanup_archive_dir(archive_dir, mip_approved_variables, request.common.simulation)

    mip_approved_variables, invalid_variables = check_stored_status(mip_approved_variables, archive_dir)

    num_critical_issues_in_checks = len(invalid_variables)
    logger.info('Comparing datasets to data in MASS found {} critical issues'.format(num_critical_issues_in_checks))

    # Archive the 'output netCDF files' in MASS.
    archive_files(mip_approved_variables, request.common.simulation)

    return num_critical_issues_in_checks


def x_store_mip_output_data__mutmut_3(request: Request, stream: str, mip_approved_variables_file: str) -> int:
    """
    Archive the |output netCDF files| in MASS.

    :param request: Request object containing information to store netCDF files
    :type request: Request
    :param stream: The |Stream identifier| of the |MIP output variables| to be processed.
        If none, all variables will be processed.
    :type stream: str
    :param mip_approved_variables_file: The path to approved variables file output by CDDS quality control.
    :type mip_approved_variables_file: str
    :return: Number of critical issues
    :rtype: int
    """
    # Retrieve the logger.
    logger = logging.getLogger(__name__)

    # Read the request information.

    if request.data.data_version:
        try:
            datestamp_obj = None
        except ValueError:
            raise RuntimeError('Invalid data version timestamp supplied.')
    else:
        datestamp_obj = datetime.datetime.now()

    datestamp = DATESTAMP_TEMPLATE.format(dt=datestamp_obj)

    logger.info('Running CDDS archive for the following package:\nrequest_id: {request_id}\npackage: {package}\n'
                ''.format(package=request.common.package, request_id=request.data.model_workflow_id))
    mip_approved_variables = get_variables_to_process(request, mip_approved_variables_file, stream)
    mip_approved_variables = retrieve_file_paths(mip_approved_variables, request)

    mass_path_root = os.path.join(request.data.output_mass_root, request.data.output_mass_suffix)
    new_status = DATA_PUBLICATION_STATUS_DICT['EMBARGOED']
    mip_approved_variables = construct_mass_paths(
        mip_approved_variables, request, mass_path_root, datestamp, new_status
    )

    # Clean up archive directory to avoid left empty directories
    archive_dir = construct_archive_dir_mass_path(mass_path_root, request)
    cleanup_archive_dir(archive_dir, mip_approved_variables, request.common.simulation)

    mip_approved_variables, invalid_variables = check_stored_status(mip_approved_variables, archive_dir)

    num_critical_issues_in_checks = len(invalid_variables)
    logger.info('Comparing datasets to data in MASS found {} critical issues'.format(num_critical_issues_in_checks))

    # Archive the 'output netCDF files' in MASS.
    archive_files(mip_approved_variables, request.common.simulation)

    return num_critical_issues_in_checks


def x_store_mip_output_data__mutmut_4(request: Request, stream: str, mip_approved_variables_file: str) -> int:
    """
    Archive the |output netCDF files| in MASS.

    :param request: Request object containing information to store netCDF files
    :type request: Request
    :param stream: The |Stream identifier| of the |MIP output variables| to be processed.
        If none, all variables will be processed.
    :type stream: str
    :param mip_approved_variables_file: The path to approved variables file output by CDDS quality control.
    :type mip_approved_variables_file: str
    :return: Number of critical issues
    :rtype: int
    """
    # Retrieve the logger.
    logger = logging.getLogger(__name__)

    # Read the request information.

    if request.data.data_version:
        try:
            datestamp_obj = datetime.datetime.strptime(None, DATESTAMP_PARSER_STR)
        except ValueError:
            raise RuntimeError('Invalid data version timestamp supplied.')
    else:
        datestamp_obj = datetime.datetime.now()

    datestamp = DATESTAMP_TEMPLATE.format(dt=datestamp_obj)

    logger.info('Running CDDS archive for the following package:\nrequest_id: {request_id}\npackage: {package}\n'
                ''.format(package=request.common.package, request_id=request.data.model_workflow_id))
    mip_approved_variables = get_variables_to_process(request, mip_approved_variables_file, stream)
    mip_approved_variables = retrieve_file_paths(mip_approved_variables, request)

    mass_path_root = os.path.join(request.data.output_mass_root, request.data.output_mass_suffix)
    new_status = DATA_PUBLICATION_STATUS_DICT['EMBARGOED']
    mip_approved_variables = construct_mass_paths(
        mip_approved_variables, request, mass_path_root, datestamp, new_status
    )

    # Clean up archive directory to avoid left empty directories
    archive_dir = construct_archive_dir_mass_path(mass_path_root, request)
    cleanup_archive_dir(archive_dir, mip_approved_variables, request.common.simulation)

    mip_approved_variables, invalid_variables = check_stored_status(mip_approved_variables, archive_dir)

    num_critical_issues_in_checks = len(invalid_variables)
    logger.info('Comparing datasets to data in MASS found {} critical issues'.format(num_critical_issues_in_checks))

    # Archive the 'output netCDF files' in MASS.
    archive_files(mip_approved_variables, request.common.simulation)

    return num_critical_issues_in_checks


def x_store_mip_output_data__mutmut_5(request: Request, stream: str, mip_approved_variables_file: str) -> int:
    """
    Archive the |output netCDF files| in MASS.

    :param request: Request object containing information to store netCDF files
    :type request: Request
    :param stream: The |Stream identifier| of the |MIP output variables| to be processed.
        If none, all variables will be processed.
    :type stream: str
    :param mip_approved_variables_file: The path to approved variables file output by CDDS quality control.
    :type mip_approved_variables_file: str
    :return: Number of critical issues
    :rtype: int
    """
    # Retrieve the logger.
    logger = logging.getLogger(__name__)

    # Read the request information.

    if request.data.data_version:
        try:
            datestamp_obj = datetime.datetime.strptime(request.data.data_version, None)
        except ValueError:
            raise RuntimeError('Invalid data version timestamp supplied.')
    else:
        datestamp_obj = datetime.datetime.now()

    datestamp = DATESTAMP_TEMPLATE.format(dt=datestamp_obj)

    logger.info('Running CDDS archive for the following package:\nrequest_id: {request_id}\npackage: {package}\n'
                ''.format(package=request.common.package, request_id=request.data.model_workflow_id))
    mip_approved_variables = get_variables_to_process(request, mip_approved_variables_file, stream)
    mip_approved_variables = retrieve_file_paths(mip_approved_variables, request)

    mass_path_root = os.path.join(request.data.output_mass_root, request.data.output_mass_suffix)
    new_status = DATA_PUBLICATION_STATUS_DICT['EMBARGOED']
    mip_approved_variables = construct_mass_paths(
        mip_approved_variables, request, mass_path_root, datestamp, new_status
    )

    # Clean up archive directory to avoid left empty directories
    archive_dir = construct_archive_dir_mass_path(mass_path_root, request)
    cleanup_archive_dir(archive_dir, mip_approved_variables, request.common.simulation)

    mip_approved_variables, invalid_variables = check_stored_status(mip_approved_variables, archive_dir)

    num_critical_issues_in_checks = len(invalid_variables)
    logger.info('Comparing datasets to data in MASS found {} critical issues'.format(num_critical_issues_in_checks))

    # Archive the 'output netCDF files' in MASS.
    archive_files(mip_approved_variables, request.common.simulation)

    return num_critical_issues_in_checks


def x_store_mip_output_data__mutmut_6(request: Request, stream: str, mip_approved_variables_file: str) -> int:
    """
    Archive the |output netCDF files| in MASS.

    :param request: Request object containing information to store netCDF files
    :type request: Request
    :param stream: The |Stream identifier| of the |MIP output variables| to be processed.
        If none, all variables will be processed.
    :type stream: str
    :param mip_approved_variables_file: The path to approved variables file output by CDDS quality control.
    :type mip_approved_variables_file: str
    :return: Number of critical issues
    :rtype: int
    """
    # Retrieve the logger.
    logger = logging.getLogger(__name__)

    # Read the request information.

    if request.data.data_version:
        try:
            datestamp_obj = datetime.datetime.strptime(DATESTAMP_PARSER_STR)
        except ValueError:
            raise RuntimeError('Invalid data version timestamp supplied.')
    else:
        datestamp_obj = datetime.datetime.now()

    datestamp = DATESTAMP_TEMPLATE.format(dt=datestamp_obj)

    logger.info('Running CDDS archive for the following package:\nrequest_id: {request_id}\npackage: {package}\n'
                ''.format(package=request.common.package, request_id=request.data.model_workflow_id))
    mip_approved_variables = get_variables_to_process(request, mip_approved_variables_file, stream)
    mip_approved_variables = retrieve_file_paths(mip_approved_variables, request)

    mass_path_root = os.path.join(request.data.output_mass_root, request.data.output_mass_suffix)
    new_status = DATA_PUBLICATION_STATUS_DICT['EMBARGOED']
    mip_approved_variables = construct_mass_paths(
        mip_approved_variables, request, mass_path_root, datestamp, new_status
    )

    # Clean up archive directory to avoid left empty directories
    archive_dir = construct_archive_dir_mass_path(mass_path_root, request)
    cleanup_archive_dir(archive_dir, mip_approved_variables, request.common.simulation)

    mip_approved_variables, invalid_variables = check_stored_status(mip_approved_variables, archive_dir)

    num_critical_issues_in_checks = len(invalid_variables)
    logger.info('Comparing datasets to data in MASS found {} critical issues'.format(num_critical_issues_in_checks))

    # Archive the 'output netCDF files' in MASS.
    archive_files(mip_approved_variables, request.common.simulation)

    return num_critical_issues_in_checks


def x_store_mip_output_data__mutmut_7(request: Request, stream: str, mip_approved_variables_file: str) -> int:
    """
    Archive the |output netCDF files| in MASS.

    :param request: Request object containing information to store netCDF files
    :type request: Request
    :param stream: The |Stream identifier| of the |MIP output variables| to be processed.
        If none, all variables will be processed.
    :type stream: str
    :param mip_approved_variables_file: The path to approved variables file output by CDDS quality control.
    :type mip_approved_variables_file: str
    :return: Number of critical issues
    :rtype: int
    """
    # Retrieve the logger.
    logger = logging.getLogger(__name__)

    # Read the request information.

    if request.data.data_version:
        try:
            datestamp_obj = datetime.datetime.strptime(request.data.data_version, )
        except ValueError:
            raise RuntimeError('Invalid data version timestamp supplied.')
    else:
        datestamp_obj = datetime.datetime.now()

    datestamp = DATESTAMP_TEMPLATE.format(dt=datestamp_obj)

    logger.info('Running CDDS archive for the following package:\nrequest_id: {request_id}\npackage: {package}\n'
                ''.format(package=request.common.package, request_id=request.data.model_workflow_id))
    mip_approved_variables = get_variables_to_process(request, mip_approved_variables_file, stream)
    mip_approved_variables = retrieve_file_paths(mip_approved_variables, request)

    mass_path_root = os.path.join(request.data.output_mass_root, request.data.output_mass_suffix)
    new_status = DATA_PUBLICATION_STATUS_DICT['EMBARGOED']
    mip_approved_variables = construct_mass_paths(
        mip_approved_variables, request, mass_path_root, datestamp, new_status
    )

    # Clean up archive directory to avoid left empty directories
    archive_dir = construct_archive_dir_mass_path(mass_path_root, request)
    cleanup_archive_dir(archive_dir, mip_approved_variables, request.common.simulation)

    mip_approved_variables, invalid_variables = check_stored_status(mip_approved_variables, archive_dir)

    num_critical_issues_in_checks = len(invalid_variables)
    logger.info('Comparing datasets to data in MASS found {} critical issues'.format(num_critical_issues_in_checks))

    # Archive the 'output netCDF files' in MASS.
    archive_files(mip_approved_variables, request.common.simulation)

    return num_critical_issues_in_checks


def x_store_mip_output_data__mutmut_8(request: Request, stream: str, mip_approved_variables_file: str) -> int:
    """
    Archive the |output netCDF files| in MASS.

    :param request: Request object containing information to store netCDF files
    :type request: Request
    :param stream: The |Stream identifier| of the |MIP output variables| to be processed.
        If none, all variables will be processed.
    :type stream: str
    :param mip_approved_variables_file: The path to approved variables file output by CDDS quality control.
    :type mip_approved_variables_file: str
    :return: Number of critical issues
    :rtype: int
    """
    # Retrieve the logger.
    logger = logging.getLogger(__name__)

    # Read the request information.

    if request.data.data_version:
        try:
            datestamp_obj = datetime.datetime.strptime(request.data.data_version, DATESTAMP_PARSER_STR)
        except ValueError:
            raise RuntimeError(None)
    else:
        datestamp_obj = datetime.datetime.now()

    datestamp = DATESTAMP_TEMPLATE.format(dt=datestamp_obj)

    logger.info('Running CDDS archive for the following package:\nrequest_id: {request_id}\npackage: {package}\n'
                ''.format(package=request.common.package, request_id=request.data.model_workflow_id))
    mip_approved_variables = get_variables_to_process(request, mip_approved_variables_file, stream)
    mip_approved_variables = retrieve_file_paths(mip_approved_variables, request)

    mass_path_root = os.path.join(request.data.output_mass_root, request.data.output_mass_suffix)
    new_status = DATA_PUBLICATION_STATUS_DICT['EMBARGOED']
    mip_approved_variables = construct_mass_paths(
        mip_approved_variables, request, mass_path_root, datestamp, new_status
    )

    # Clean up archive directory to avoid left empty directories
    archive_dir = construct_archive_dir_mass_path(mass_path_root, request)
    cleanup_archive_dir(archive_dir, mip_approved_variables, request.common.simulation)

    mip_approved_variables, invalid_variables = check_stored_status(mip_approved_variables, archive_dir)

    num_critical_issues_in_checks = len(invalid_variables)
    logger.info('Comparing datasets to data in MASS found {} critical issues'.format(num_critical_issues_in_checks))

    # Archive the 'output netCDF files' in MASS.
    archive_files(mip_approved_variables, request.common.simulation)

    return num_critical_issues_in_checks


def x_store_mip_output_data__mutmut_9(request: Request, stream: str, mip_approved_variables_file: str) -> int:
    """
    Archive the |output netCDF files| in MASS.

    :param request: Request object containing information to store netCDF files
    :type request: Request
    :param stream: The |Stream identifier| of the |MIP output variables| to be processed.
        If none, all variables will be processed.
    :type stream: str
    :param mip_approved_variables_file: The path to approved variables file output by CDDS quality control.
    :type mip_approved_variables_file: str
    :return: Number of critical issues
    :rtype: int
    """
    # Retrieve the logger.
    logger = logging.getLogger(__name__)

    # Read the request information.

    if request.data.data_version:
        try:
            datestamp_obj = datetime.datetime.strptime(request.data.data_version, DATESTAMP_PARSER_STR)
        except ValueError:
            raise RuntimeError('XXInvalid data version timestamp supplied.XX')
    else:
        datestamp_obj = datetime.datetime.now()

    datestamp = DATESTAMP_TEMPLATE.format(dt=datestamp_obj)

    logger.info('Running CDDS archive for the following package:\nrequest_id: {request_id}\npackage: {package}\n'
                ''.format(package=request.common.package, request_id=request.data.model_workflow_id))
    mip_approved_variables = get_variables_to_process(request, mip_approved_variables_file, stream)
    mip_approved_variables = retrieve_file_paths(mip_approved_variables, request)

    mass_path_root = os.path.join(request.data.output_mass_root, request.data.output_mass_suffix)
    new_status = DATA_PUBLICATION_STATUS_DICT['EMBARGOED']
    mip_approved_variables = construct_mass_paths(
        mip_approved_variables, request, mass_path_root, datestamp, new_status
    )

    # Clean up archive directory to avoid left empty directories
    archive_dir = construct_archive_dir_mass_path(mass_path_root, request)
    cleanup_archive_dir(archive_dir, mip_approved_variables, request.common.simulation)

    mip_approved_variables, invalid_variables = check_stored_status(mip_approved_variables, archive_dir)

    num_critical_issues_in_checks = len(invalid_variables)
    logger.info('Comparing datasets to data in MASS found {} critical issues'.format(num_critical_issues_in_checks))

    # Archive the 'output netCDF files' in MASS.
    archive_files(mip_approved_variables, request.common.simulation)

    return num_critical_issues_in_checks


def x_store_mip_output_data__mutmut_10(request: Request, stream: str, mip_approved_variables_file: str) -> int:
    """
    Archive the |output netCDF files| in MASS.

    :param request: Request object containing information to store netCDF files
    :type request: Request
    :param stream: The |Stream identifier| of the |MIP output variables| to be processed.
        If none, all variables will be processed.
    :type stream: str
    :param mip_approved_variables_file: The path to approved variables file output by CDDS quality control.
    :type mip_approved_variables_file: str
    :return: Number of critical issues
    :rtype: int
    """
    # Retrieve the logger.
    logger = logging.getLogger(__name__)

    # Read the request information.

    if request.data.data_version:
        try:
            datestamp_obj = datetime.datetime.strptime(request.data.data_version, DATESTAMP_PARSER_STR)
        except ValueError:
            raise RuntimeError('invalid data version timestamp supplied.')
    else:
        datestamp_obj = datetime.datetime.now()

    datestamp = DATESTAMP_TEMPLATE.format(dt=datestamp_obj)

    logger.info('Running CDDS archive for the following package:\nrequest_id: {request_id}\npackage: {package}\n'
                ''.format(package=request.common.package, request_id=request.data.model_workflow_id))
    mip_approved_variables = get_variables_to_process(request, mip_approved_variables_file, stream)
    mip_approved_variables = retrieve_file_paths(mip_approved_variables, request)

    mass_path_root = os.path.join(request.data.output_mass_root, request.data.output_mass_suffix)
    new_status = DATA_PUBLICATION_STATUS_DICT['EMBARGOED']
    mip_approved_variables = construct_mass_paths(
        mip_approved_variables, request, mass_path_root, datestamp, new_status
    )

    # Clean up archive directory to avoid left empty directories
    archive_dir = construct_archive_dir_mass_path(mass_path_root, request)
    cleanup_archive_dir(archive_dir, mip_approved_variables, request.common.simulation)

    mip_approved_variables, invalid_variables = check_stored_status(mip_approved_variables, archive_dir)

    num_critical_issues_in_checks = len(invalid_variables)
    logger.info('Comparing datasets to data in MASS found {} critical issues'.format(num_critical_issues_in_checks))

    # Archive the 'output netCDF files' in MASS.
    archive_files(mip_approved_variables, request.common.simulation)

    return num_critical_issues_in_checks


def x_store_mip_output_data__mutmut_11(request: Request, stream: str, mip_approved_variables_file: str) -> int:
    """
    Archive the |output netCDF files| in MASS.

    :param request: Request object containing information to store netCDF files
    :type request: Request
    :param stream: The |Stream identifier| of the |MIP output variables| to be processed.
        If none, all variables will be processed.
    :type stream: str
    :param mip_approved_variables_file: The path to approved variables file output by CDDS quality control.
    :type mip_approved_variables_file: str
    :return: Number of critical issues
    :rtype: int
    """
    # Retrieve the logger.
    logger = logging.getLogger(__name__)

    # Read the request information.

    if request.data.data_version:
        try:
            datestamp_obj = datetime.datetime.strptime(request.data.data_version, DATESTAMP_PARSER_STR)
        except ValueError:
            raise RuntimeError('INVALID DATA VERSION TIMESTAMP SUPPLIED.')
    else:
        datestamp_obj = datetime.datetime.now()

    datestamp = DATESTAMP_TEMPLATE.format(dt=datestamp_obj)

    logger.info('Running CDDS archive for the following package:\nrequest_id: {request_id}\npackage: {package}\n'
                ''.format(package=request.common.package, request_id=request.data.model_workflow_id))
    mip_approved_variables = get_variables_to_process(request, mip_approved_variables_file, stream)
    mip_approved_variables = retrieve_file_paths(mip_approved_variables, request)

    mass_path_root = os.path.join(request.data.output_mass_root, request.data.output_mass_suffix)
    new_status = DATA_PUBLICATION_STATUS_DICT['EMBARGOED']
    mip_approved_variables = construct_mass_paths(
        mip_approved_variables, request, mass_path_root, datestamp, new_status
    )

    # Clean up archive directory to avoid left empty directories
    archive_dir = construct_archive_dir_mass_path(mass_path_root, request)
    cleanup_archive_dir(archive_dir, mip_approved_variables, request.common.simulation)

    mip_approved_variables, invalid_variables = check_stored_status(mip_approved_variables, archive_dir)

    num_critical_issues_in_checks = len(invalid_variables)
    logger.info('Comparing datasets to data in MASS found {} critical issues'.format(num_critical_issues_in_checks))

    # Archive the 'output netCDF files' in MASS.
    archive_files(mip_approved_variables, request.common.simulation)

    return num_critical_issues_in_checks


def x_store_mip_output_data__mutmut_12(request: Request, stream: str, mip_approved_variables_file: str) -> int:
    """
    Archive the |output netCDF files| in MASS.

    :param request: Request object containing information to store netCDF files
    :type request: Request
    :param stream: The |Stream identifier| of the |MIP output variables| to be processed.
        If none, all variables will be processed.
    :type stream: str
    :param mip_approved_variables_file: The path to approved variables file output by CDDS quality control.
    :type mip_approved_variables_file: str
    :return: Number of critical issues
    :rtype: int
    """
    # Retrieve the logger.
    logger = logging.getLogger(__name__)

    # Read the request information.

    if request.data.data_version:
        try:
            datestamp_obj = datetime.datetime.strptime(request.data.data_version, DATESTAMP_PARSER_STR)
        except ValueError:
            raise RuntimeError('Invalid data version timestamp supplied.')
    else:
        datestamp_obj = None

    datestamp = DATESTAMP_TEMPLATE.format(dt=datestamp_obj)

    logger.info('Running CDDS archive for the following package:\nrequest_id: {request_id}\npackage: {package}\n'
                ''.format(package=request.common.package, request_id=request.data.model_workflow_id))
    mip_approved_variables = get_variables_to_process(request, mip_approved_variables_file, stream)
    mip_approved_variables = retrieve_file_paths(mip_approved_variables, request)

    mass_path_root = os.path.join(request.data.output_mass_root, request.data.output_mass_suffix)
    new_status = DATA_PUBLICATION_STATUS_DICT['EMBARGOED']
    mip_approved_variables = construct_mass_paths(
        mip_approved_variables, request, mass_path_root, datestamp, new_status
    )

    # Clean up archive directory to avoid left empty directories
    archive_dir = construct_archive_dir_mass_path(mass_path_root, request)
    cleanup_archive_dir(archive_dir, mip_approved_variables, request.common.simulation)

    mip_approved_variables, invalid_variables = check_stored_status(mip_approved_variables, archive_dir)

    num_critical_issues_in_checks = len(invalid_variables)
    logger.info('Comparing datasets to data in MASS found {} critical issues'.format(num_critical_issues_in_checks))

    # Archive the 'output netCDF files' in MASS.
    archive_files(mip_approved_variables, request.common.simulation)

    return num_critical_issues_in_checks


def x_store_mip_output_data__mutmut_13(request: Request, stream: str, mip_approved_variables_file: str) -> int:
    """
    Archive the |output netCDF files| in MASS.

    :param request: Request object containing information to store netCDF files
    :type request: Request
    :param stream: The |Stream identifier| of the |MIP output variables| to be processed.
        If none, all variables will be processed.
    :type stream: str
    :param mip_approved_variables_file: The path to approved variables file output by CDDS quality control.
    :type mip_approved_variables_file: str
    :return: Number of critical issues
    :rtype: int
    """
    # Retrieve the logger.
    logger = logging.getLogger(__name__)

    # Read the request information.

    if request.data.data_version:
        try:
            datestamp_obj = datetime.datetime.strptime(request.data.data_version, DATESTAMP_PARSER_STR)
        except ValueError:
            raise RuntimeError('Invalid data version timestamp supplied.')
    else:
        datestamp_obj = datetime.datetime.now()

    datestamp = None

    logger.info('Running CDDS archive for the following package:\nrequest_id: {request_id}\npackage: {package}\n'
                ''.format(package=request.common.package, request_id=request.data.model_workflow_id))
    mip_approved_variables = get_variables_to_process(request, mip_approved_variables_file, stream)
    mip_approved_variables = retrieve_file_paths(mip_approved_variables, request)

    mass_path_root = os.path.join(request.data.output_mass_root, request.data.output_mass_suffix)
    new_status = DATA_PUBLICATION_STATUS_DICT['EMBARGOED']
    mip_approved_variables = construct_mass_paths(
        mip_approved_variables, request, mass_path_root, datestamp, new_status
    )

    # Clean up archive directory to avoid left empty directories
    archive_dir = construct_archive_dir_mass_path(mass_path_root, request)
    cleanup_archive_dir(archive_dir, mip_approved_variables, request.common.simulation)

    mip_approved_variables, invalid_variables = check_stored_status(mip_approved_variables, archive_dir)

    num_critical_issues_in_checks = len(invalid_variables)
    logger.info('Comparing datasets to data in MASS found {} critical issues'.format(num_critical_issues_in_checks))

    # Archive the 'output netCDF files' in MASS.
    archive_files(mip_approved_variables, request.common.simulation)

    return num_critical_issues_in_checks


def x_store_mip_output_data__mutmut_14(request: Request, stream: str, mip_approved_variables_file: str) -> int:
    """
    Archive the |output netCDF files| in MASS.

    :param request: Request object containing information to store netCDF files
    :type request: Request
    :param stream: The |Stream identifier| of the |MIP output variables| to be processed.
        If none, all variables will be processed.
    :type stream: str
    :param mip_approved_variables_file: The path to approved variables file output by CDDS quality control.
    :type mip_approved_variables_file: str
    :return: Number of critical issues
    :rtype: int
    """
    # Retrieve the logger.
    logger = logging.getLogger(__name__)

    # Read the request information.

    if request.data.data_version:
        try:
            datestamp_obj = datetime.datetime.strptime(request.data.data_version, DATESTAMP_PARSER_STR)
        except ValueError:
            raise RuntimeError('Invalid data version timestamp supplied.')
    else:
        datestamp_obj = datetime.datetime.now()

    datestamp = DATESTAMP_TEMPLATE.format(dt=None)

    logger.info('Running CDDS archive for the following package:\nrequest_id: {request_id}\npackage: {package}\n'
                ''.format(package=request.common.package, request_id=request.data.model_workflow_id))
    mip_approved_variables = get_variables_to_process(request, mip_approved_variables_file, stream)
    mip_approved_variables = retrieve_file_paths(mip_approved_variables, request)

    mass_path_root = os.path.join(request.data.output_mass_root, request.data.output_mass_suffix)
    new_status = DATA_PUBLICATION_STATUS_DICT['EMBARGOED']
    mip_approved_variables = construct_mass_paths(
        mip_approved_variables, request, mass_path_root, datestamp, new_status
    )

    # Clean up archive directory to avoid left empty directories
    archive_dir = construct_archive_dir_mass_path(mass_path_root, request)
    cleanup_archive_dir(archive_dir, mip_approved_variables, request.common.simulation)

    mip_approved_variables, invalid_variables = check_stored_status(mip_approved_variables, archive_dir)

    num_critical_issues_in_checks = len(invalid_variables)
    logger.info('Comparing datasets to data in MASS found {} critical issues'.format(num_critical_issues_in_checks))

    # Archive the 'output netCDF files' in MASS.
    archive_files(mip_approved_variables, request.common.simulation)

    return num_critical_issues_in_checks


def x_store_mip_output_data__mutmut_15(request: Request, stream: str, mip_approved_variables_file: str) -> int:
    """
    Archive the |output netCDF files| in MASS.

    :param request: Request object containing information to store netCDF files
    :type request: Request
    :param stream: The |Stream identifier| of the |MIP output variables| to be processed.
        If none, all variables will be processed.
    :type stream: str
    :param mip_approved_variables_file: The path to approved variables file output by CDDS quality control.
    :type mip_approved_variables_file: str
    :return: Number of critical issues
    :rtype: int
    """
    # Retrieve the logger.
    logger = logging.getLogger(__name__)

    # Read the request information.

    if request.data.data_version:
        try:
            datestamp_obj = datetime.datetime.strptime(request.data.data_version, DATESTAMP_PARSER_STR)
        except ValueError:
            raise RuntimeError('Invalid data version timestamp supplied.')
    else:
        datestamp_obj = datetime.datetime.now()

    datestamp = DATESTAMP_TEMPLATE.format(dt=datestamp_obj)

    logger.info(None)
    mip_approved_variables = get_variables_to_process(request, mip_approved_variables_file, stream)
    mip_approved_variables = retrieve_file_paths(mip_approved_variables, request)

    mass_path_root = os.path.join(request.data.output_mass_root, request.data.output_mass_suffix)
    new_status = DATA_PUBLICATION_STATUS_DICT['EMBARGOED']
    mip_approved_variables = construct_mass_paths(
        mip_approved_variables, request, mass_path_root, datestamp, new_status
    )

    # Clean up archive directory to avoid left empty directories
    archive_dir = construct_archive_dir_mass_path(mass_path_root, request)
    cleanup_archive_dir(archive_dir, mip_approved_variables, request.common.simulation)

    mip_approved_variables, invalid_variables = check_stored_status(mip_approved_variables, archive_dir)

    num_critical_issues_in_checks = len(invalid_variables)
    logger.info('Comparing datasets to data in MASS found {} critical issues'.format(num_critical_issues_in_checks))

    # Archive the 'output netCDF files' in MASS.
    archive_files(mip_approved_variables, request.common.simulation)

    return num_critical_issues_in_checks


def x_store_mip_output_data__mutmut_16(request: Request, stream: str, mip_approved_variables_file: str) -> int:
    """
    Archive the |output netCDF files| in MASS.

    :param request: Request object containing information to store netCDF files
    :type request: Request
    :param stream: The |Stream identifier| of the |MIP output variables| to be processed.
        If none, all variables will be processed.
    :type stream: str
    :param mip_approved_variables_file: The path to approved variables file output by CDDS quality control.
    :type mip_approved_variables_file: str
    :return: Number of critical issues
    :rtype: int
    """
    # Retrieve the logger.
    logger = logging.getLogger(__name__)

    # Read the request information.

    if request.data.data_version:
        try:
            datestamp_obj = datetime.datetime.strptime(request.data.data_version, DATESTAMP_PARSER_STR)
        except ValueError:
            raise RuntimeError('Invalid data version timestamp supplied.')
    else:
        datestamp_obj = datetime.datetime.now()

    datestamp = DATESTAMP_TEMPLATE.format(dt=datestamp_obj)

    logger.info('Running CDDS archive for the following package:\nrequest_id: {request_id}\npackage: {package}\n'
                ''.format(package=None, request_id=request.data.model_workflow_id))
    mip_approved_variables = get_variables_to_process(request, mip_approved_variables_file, stream)
    mip_approved_variables = retrieve_file_paths(mip_approved_variables, request)

    mass_path_root = os.path.join(request.data.output_mass_root, request.data.output_mass_suffix)
    new_status = DATA_PUBLICATION_STATUS_DICT['EMBARGOED']
    mip_approved_variables = construct_mass_paths(
        mip_approved_variables, request, mass_path_root, datestamp, new_status
    )

    # Clean up archive directory to avoid left empty directories
    archive_dir = construct_archive_dir_mass_path(mass_path_root, request)
    cleanup_archive_dir(archive_dir, mip_approved_variables, request.common.simulation)

    mip_approved_variables, invalid_variables = check_stored_status(mip_approved_variables, archive_dir)

    num_critical_issues_in_checks = len(invalid_variables)
    logger.info('Comparing datasets to data in MASS found {} critical issues'.format(num_critical_issues_in_checks))

    # Archive the 'output netCDF files' in MASS.
    archive_files(mip_approved_variables, request.common.simulation)

    return num_critical_issues_in_checks


def x_store_mip_output_data__mutmut_17(request: Request, stream: str, mip_approved_variables_file: str) -> int:
    """
    Archive the |output netCDF files| in MASS.

    :param request: Request object containing information to store netCDF files
    :type request: Request
    :param stream: The |Stream identifier| of the |MIP output variables| to be processed.
        If none, all variables will be processed.
    :type stream: str
    :param mip_approved_variables_file: The path to approved variables file output by CDDS quality control.
    :type mip_approved_variables_file: str
    :return: Number of critical issues
    :rtype: int
    """
    # Retrieve the logger.
    logger = logging.getLogger(__name__)

    # Read the request information.

    if request.data.data_version:
        try:
            datestamp_obj = datetime.datetime.strptime(request.data.data_version, DATESTAMP_PARSER_STR)
        except ValueError:
            raise RuntimeError('Invalid data version timestamp supplied.')
    else:
        datestamp_obj = datetime.datetime.now()

    datestamp = DATESTAMP_TEMPLATE.format(dt=datestamp_obj)

    logger.info('Running CDDS archive for the following package:\nrequest_id: {request_id}\npackage: {package}\n'
                ''.format(package=request.common.package, request_id=None))
    mip_approved_variables = get_variables_to_process(request, mip_approved_variables_file, stream)
    mip_approved_variables = retrieve_file_paths(mip_approved_variables, request)

    mass_path_root = os.path.join(request.data.output_mass_root, request.data.output_mass_suffix)
    new_status = DATA_PUBLICATION_STATUS_DICT['EMBARGOED']
    mip_approved_variables = construct_mass_paths(
        mip_approved_variables, request, mass_path_root, datestamp, new_status
    )

    # Clean up archive directory to avoid left empty directories
    archive_dir = construct_archive_dir_mass_path(mass_path_root, request)
    cleanup_archive_dir(archive_dir, mip_approved_variables, request.common.simulation)

    mip_approved_variables, invalid_variables = check_stored_status(mip_approved_variables, archive_dir)

    num_critical_issues_in_checks = len(invalid_variables)
    logger.info('Comparing datasets to data in MASS found {} critical issues'.format(num_critical_issues_in_checks))

    # Archive the 'output netCDF files' in MASS.
    archive_files(mip_approved_variables, request.common.simulation)

    return num_critical_issues_in_checks


def x_store_mip_output_data__mutmut_18(request: Request, stream: str, mip_approved_variables_file: str) -> int:
    """
    Archive the |output netCDF files| in MASS.

    :param request: Request object containing information to store netCDF files
    :type request: Request
    :param stream: The |Stream identifier| of the |MIP output variables| to be processed.
        If none, all variables will be processed.
    :type stream: str
    :param mip_approved_variables_file: The path to approved variables file output by CDDS quality control.
    :type mip_approved_variables_file: str
    :return: Number of critical issues
    :rtype: int
    """
    # Retrieve the logger.
    logger = logging.getLogger(__name__)

    # Read the request information.

    if request.data.data_version:
        try:
            datestamp_obj = datetime.datetime.strptime(request.data.data_version, DATESTAMP_PARSER_STR)
        except ValueError:
            raise RuntimeError('Invalid data version timestamp supplied.')
    else:
        datestamp_obj = datetime.datetime.now()

    datestamp = DATESTAMP_TEMPLATE.format(dt=datestamp_obj)

    logger.info('Running CDDS archive for the following package:\nrequest_id: {request_id}\npackage: {package}\n'
                ''.format(request_id=request.data.model_workflow_id))
    mip_approved_variables = get_variables_to_process(request, mip_approved_variables_file, stream)
    mip_approved_variables = retrieve_file_paths(mip_approved_variables, request)

    mass_path_root = os.path.join(request.data.output_mass_root, request.data.output_mass_suffix)
    new_status = DATA_PUBLICATION_STATUS_DICT['EMBARGOED']
    mip_approved_variables = construct_mass_paths(
        mip_approved_variables, request, mass_path_root, datestamp, new_status
    )

    # Clean up archive directory to avoid left empty directories
    archive_dir = construct_archive_dir_mass_path(mass_path_root, request)
    cleanup_archive_dir(archive_dir, mip_approved_variables, request.common.simulation)

    mip_approved_variables, invalid_variables = check_stored_status(mip_approved_variables, archive_dir)

    num_critical_issues_in_checks = len(invalid_variables)
    logger.info('Comparing datasets to data in MASS found {} critical issues'.format(num_critical_issues_in_checks))

    # Archive the 'output netCDF files' in MASS.
    archive_files(mip_approved_variables, request.common.simulation)

    return num_critical_issues_in_checks


def x_store_mip_output_data__mutmut_19(request: Request, stream: str, mip_approved_variables_file: str) -> int:
    """
    Archive the |output netCDF files| in MASS.

    :param request: Request object containing information to store netCDF files
    :type request: Request
    :param stream: The |Stream identifier| of the |MIP output variables| to be processed.
        If none, all variables will be processed.
    :type stream: str
    :param mip_approved_variables_file: The path to approved variables file output by CDDS quality control.
    :type mip_approved_variables_file: str
    :return: Number of critical issues
    :rtype: int
    """
    # Retrieve the logger.
    logger = logging.getLogger(__name__)

    # Read the request information.

    if request.data.data_version:
        try:
            datestamp_obj = datetime.datetime.strptime(request.data.data_version, DATESTAMP_PARSER_STR)
        except ValueError:
            raise RuntimeError('Invalid data version timestamp supplied.')
    else:
        datestamp_obj = datetime.datetime.now()

    datestamp = DATESTAMP_TEMPLATE.format(dt=datestamp_obj)

    logger.info('Running CDDS archive for the following package:\nrequest_id: {request_id}\npackage: {package}\n'
                ''.format(package=request.common.package, ))
    mip_approved_variables = get_variables_to_process(request, mip_approved_variables_file, stream)
    mip_approved_variables = retrieve_file_paths(mip_approved_variables, request)

    mass_path_root = os.path.join(request.data.output_mass_root, request.data.output_mass_suffix)
    new_status = DATA_PUBLICATION_STATUS_DICT['EMBARGOED']
    mip_approved_variables = construct_mass_paths(
        mip_approved_variables, request, mass_path_root, datestamp, new_status
    )

    # Clean up archive directory to avoid left empty directories
    archive_dir = construct_archive_dir_mass_path(mass_path_root, request)
    cleanup_archive_dir(archive_dir, mip_approved_variables, request.common.simulation)

    mip_approved_variables, invalid_variables = check_stored_status(mip_approved_variables, archive_dir)

    num_critical_issues_in_checks = len(invalid_variables)
    logger.info('Comparing datasets to data in MASS found {} critical issues'.format(num_critical_issues_in_checks))

    # Archive the 'output netCDF files' in MASS.
    archive_files(mip_approved_variables, request.common.simulation)

    return num_critical_issues_in_checks


def x_store_mip_output_data__mutmut_20(request: Request, stream: str, mip_approved_variables_file: str) -> int:
    """
    Archive the |output netCDF files| in MASS.

    :param request: Request object containing information to store netCDF files
    :type request: Request
    :param stream: The |Stream identifier| of the |MIP output variables| to be processed.
        If none, all variables will be processed.
    :type stream: str
    :param mip_approved_variables_file: The path to approved variables file output by CDDS quality control.
    :type mip_approved_variables_file: str
    :return: Number of critical issues
    :rtype: int
    """
    # Retrieve the logger.
    logger = logging.getLogger(__name__)

    # Read the request information.

    if request.data.data_version:
        try:
            datestamp_obj = datetime.datetime.strptime(request.data.data_version, DATESTAMP_PARSER_STR)
        except ValueError:
            raise RuntimeError('Invalid data version timestamp supplied.')
    else:
        datestamp_obj = datetime.datetime.now()

    datestamp = DATESTAMP_TEMPLATE.format(dt=datestamp_obj)

    logger.info('XXRunning CDDS archive for the following package:\nrequest_id: {request_id}\npackage: {package}\nXX'
                ''.format(package=request.common.package, request_id=request.data.model_workflow_id))
    mip_approved_variables = get_variables_to_process(request, mip_approved_variables_file, stream)
    mip_approved_variables = retrieve_file_paths(mip_approved_variables, request)

    mass_path_root = os.path.join(request.data.output_mass_root, request.data.output_mass_suffix)
    new_status = DATA_PUBLICATION_STATUS_DICT['EMBARGOED']
    mip_approved_variables = construct_mass_paths(
        mip_approved_variables, request, mass_path_root, datestamp, new_status
    )

    # Clean up archive directory to avoid left empty directories
    archive_dir = construct_archive_dir_mass_path(mass_path_root, request)
    cleanup_archive_dir(archive_dir, mip_approved_variables, request.common.simulation)

    mip_approved_variables, invalid_variables = check_stored_status(mip_approved_variables, archive_dir)

    num_critical_issues_in_checks = len(invalid_variables)
    logger.info('Comparing datasets to data in MASS found {} critical issues'.format(num_critical_issues_in_checks))

    # Archive the 'output netCDF files' in MASS.
    archive_files(mip_approved_variables, request.common.simulation)

    return num_critical_issues_in_checks


def x_store_mip_output_data__mutmut_21(request: Request, stream: str, mip_approved_variables_file: str) -> int:
    """
    Archive the |output netCDF files| in MASS.

    :param request: Request object containing information to store netCDF files
    :type request: Request
    :param stream: The |Stream identifier| of the |MIP output variables| to be processed.
        If none, all variables will be processed.
    :type stream: str
    :param mip_approved_variables_file: The path to approved variables file output by CDDS quality control.
    :type mip_approved_variables_file: str
    :return: Number of critical issues
    :rtype: int
    """
    # Retrieve the logger.
    logger = logging.getLogger(__name__)

    # Read the request information.

    if request.data.data_version:
        try:
            datestamp_obj = datetime.datetime.strptime(request.data.data_version, DATESTAMP_PARSER_STR)
        except ValueError:
            raise RuntimeError('Invalid data version timestamp supplied.')
    else:
        datestamp_obj = datetime.datetime.now()

    datestamp = DATESTAMP_TEMPLATE.format(dt=datestamp_obj)

    logger.info('running cdds archive for the following package:\nrequest_id: {request_id}\npackage: {package}\n'
                ''.format(package=request.common.package, request_id=request.data.model_workflow_id))
    mip_approved_variables = get_variables_to_process(request, mip_approved_variables_file, stream)
    mip_approved_variables = retrieve_file_paths(mip_approved_variables, request)

    mass_path_root = os.path.join(request.data.output_mass_root, request.data.output_mass_suffix)
    new_status = DATA_PUBLICATION_STATUS_DICT['EMBARGOED']
    mip_approved_variables = construct_mass_paths(
        mip_approved_variables, request, mass_path_root, datestamp, new_status
    )

    # Clean up archive directory to avoid left empty directories
    archive_dir = construct_archive_dir_mass_path(mass_path_root, request)
    cleanup_archive_dir(archive_dir, mip_approved_variables, request.common.simulation)

    mip_approved_variables, invalid_variables = check_stored_status(mip_approved_variables, archive_dir)

    num_critical_issues_in_checks = len(invalid_variables)
    logger.info('Comparing datasets to data in MASS found {} critical issues'.format(num_critical_issues_in_checks))

    # Archive the 'output netCDF files' in MASS.
    archive_files(mip_approved_variables, request.common.simulation)

    return num_critical_issues_in_checks


def x_store_mip_output_data__mutmut_22(request: Request, stream: str, mip_approved_variables_file: str) -> int:
    """
    Archive the |output netCDF files| in MASS.

    :param request: Request object containing information to store netCDF files
    :type request: Request
    :param stream: The |Stream identifier| of the |MIP output variables| to be processed.
        If none, all variables will be processed.
    :type stream: str
    :param mip_approved_variables_file: The path to approved variables file output by CDDS quality control.
    :type mip_approved_variables_file: str
    :return: Number of critical issues
    :rtype: int
    """
    # Retrieve the logger.
    logger = logging.getLogger(__name__)

    # Read the request information.

    if request.data.data_version:
        try:
            datestamp_obj = datetime.datetime.strptime(request.data.data_version, DATESTAMP_PARSER_STR)
        except ValueError:
            raise RuntimeError('Invalid data version timestamp supplied.')
    else:
        datestamp_obj = datetime.datetime.now()

    datestamp = DATESTAMP_TEMPLATE.format(dt=datestamp_obj)

    logger.info('RUNNING CDDS ARCHIVE FOR THE FOLLOWING PACKAGE:\nREQUEST_ID: {REQUEST_ID}\nPACKAGE: {PACKAGE}\n'
                ''.format(package=request.common.package, request_id=request.data.model_workflow_id))
    mip_approved_variables = get_variables_to_process(request, mip_approved_variables_file, stream)
    mip_approved_variables = retrieve_file_paths(mip_approved_variables, request)

    mass_path_root = os.path.join(request.data.output_mass_root, request.data.output_mass_suffix)
    new_status = DATA_PUBLICATION_STATUS_DICT['EMBARGOED']
    mip_approved_variables = construct_mass_paths(
        mip_approved_variables, request, mass_path_root, datestamp, new_status
    )

    # Clean up archive directory to avoid left empty directories
    archive_dir = construct_archive_dir_mass_path(mass_path_root, request)
    cleanup_archive_dir(archive_dir, mip_approved_variables, request.common.simulation)

    mip_approved_variables, invalid_variables = check_stored_status(mip_approved_variables, archive_dir)

    num_critical_issues_in_checks = len(invalid_variables)
    logger.info('Comparing datasets to data in MASS found {} critical issues'.format(num_critical_issues_in_checks))

    # Archive the 'output netCDF files' in MASS.
    archive_files(mip_approved_variables, request.common.simulation)

    return num_critical_issues_in_checks


def x_store_mip_output_data__mutmut_23(request: Request, stream: str, mip_approved_variables_file: str) -> int:
    """
    Archive the |output netCDF files| in MASS.

    :param request: Request object containing information to store netCDF files
    :type request: Request
    :param stream: The |Stream identifier| of the |MIP output variables| to be processed.
        If none, all variables will be processed.
    :type stream: str
    :param mip_approved_variables_file: The path to approved variables file output by CDDS quality control.
    :type mip_approved_variables_file: str
    :return: Number of critical issues
    :rtype: int
    """
    # Retrieve the logger.
    logger = logging.getLogger(__name__)

    # Read the request information.

    if request.data.data_version:
        try:
            datestamp_obj = datetime.datetime.strptime(request.data.data_version, DATESTAMP_PARSER_STR)
        except ValueError:
            raise RuntimeError('Invalid data version timestamp supplied.')
    else:
        datestamp_obj = datetime.datetime.now()

    datestamp = DATESTAMP_TEMPLATE.format(dt=datestamp_obj)

    logger.info('Running CDDS archive for the following package:\nrequest_id: {request_id}\npackage: {package}\n'
                'XXXX'.format(package=request.common.package, request_id=request.data.model_workflow_id))
    mip_approved_variables = get_variables_to_process(request, mip_approved_variables_file, stream)
    mip_approved_variables = retrieve_file_paths(mip_approved_variables, request)

    mass_path_root = os.path.join(request.data.output_mass_root, request.data.output_mass_suffix)
    new_status = DATA_PUBLICATION_STATUS_DICT['EMBARGOED']
    mip_approved_variables = construct_mass_paths(
        mip_approved_variables, request, mass_path_root, datestamp, new_status
    )

    # Clean up archive directory to avoid left empty directories
    archive_dir = construct_archive_dir_mass_path(mass_path_root, request)
    cleanup_archive_dir(archive_dir, mip_approved_variables, request.common.simulation)

    mip_approved_variables, invalid_variables = check_stored_status(mip_approved_variables, archive_dir)

    num_critical_issues_in_checks = len(invalid_variables)
    logger.info('Comparing datasets to data in MASS found {} critical issues'.format(num_critical_issues_in_checks))

    # Archive the 'output netCDF files' in MASS.
    archive_files(mip_approved_variables, request.common.simulation)

    return num_critical_issues_in_checks


def x_store_mip_output_data__mutmut_24(request: Request, stream: str, mip_approved_variables_file: str) -> int:
    """
    Archive the |output netCDF files| in MASS.

    :param request: Request object containing information to store netCDF files
    :type request: Request
    :param stream: The |Stream identifier| of the |MIP output variables| to be processed.
        If none, all variables will be processed.
    :type stream: str
    :param mip_approved_variables_file: The path to approved variables file output by CDDS quality control.
    :type mip_approved_variables_file: str
    :return: Number of critical issues
    :rtype: int
    """
    # Retrieve the logger.
    logger = logging.getLogger(__name__)

    # Read the request information.

    if request.data.data_version:
        try:
            datestamp_obj = datetime.datetime.strptime(request.data.data_version, DATESTAMP_PARSER_STR)
        except ValueError:
            raise RuntimeError('Invalid data version timestamp supplied.')
    else:
        datestamp_obj = datetime.datetime.now()

    datestamp = DATESTAMP_TEMPLATE.format(dt=datestamp_obj)

    logger.info('Running CDDS archive for the following package:\nrequest_id: {request_id}\npackage: {package}\n'
                ''.format(package=request.common.package, request_id=request.data.model_workflow_id))
    mip_approved_variables = None
    mip_approved_variables = retrieve_file_paths(mip_approved_variables, request)

    mass_path_root = os.path.join(request.data.output_mass_root, request.data.output_mass_suffix)
    new_status = DATA_PUBLICATION_STATUS_DICT['EMBARGOED']
    mip_approved_variables = construct_mass_paths(
        mip_approved_variables, request, mass_path_root, datestamp, new_status
    )

    # Clean up archive directory to avoid left empty directories
    archive_dir = construct_archive_dir_mass_path(mass_path_root, request)
    cleanup_archive_dir(archive_dir, mip_approved_variables, request.common.simulation)

    mip_approved_variables, invalid_variables = check_stored_status(mip_approved_variables, archive_dir)

    num_critical_issues_in_checks = len(invalid_variables)
    logger.info('Comparing datasets to data in MASS found {} critical issues'.format(num_critical_issues_in_checks))

    # Archive the 'output netCDF files' in MASS.
    archive_files(mip_approved_variables, request.common.simulation)

    return num_critical_issues_in_checks


def x_store_mip_output_data__mutmut_25(request: Request, stream: str, mip_approved_variables_file: str) -> int:
    """
    Archive the |output netCDF files| in MASS.

    :param request: Request object containing information to store netCDF files
    :type request: Request
    :param stream: The |Stream identifier| of the |MIP output variables| to be processed.
        If none, all variables will be processed.
    :type stream: str
    :param mip_approved_variables_file: The path to approved variables file output by CDDS quality control.
    :type mip_approved_variables_file: str
    :return: Number of critical issues
    :rtype: int
    """
    # Retrieve the logger.
    logger = logging.getLogger(__name__)

    # Read the request information.

    if request.data.data_version:
        try:
            datestamp_obj = datetime.datetime.strptime(request.data.data_version, DATESTAMP_PARSER_STR)
        except ValueError:
            raise RuntimeError('Invalid data version timestamp supplied.')
    else:
        datestamp_obj = datetime.datetime.now()

    datestamp = DATESTAMP_TEMPLATE.format(dt=datestamp_obj)

    logger.info('Running CDDS archive for the following package:\nrequest_id: {request_id}\npackage: {package}\n'
                ''.format(package=request.common.package, request_id=request.data.model_workflow_id))
    mip_approved_variables = get_variables_to_process(None, mip_approved_variables_file, stream)
    mip_approved_variables = retrieve_file_paths(mip_approved_variables, request)

    mass_path_root = os.path.join(request.data.output_mass_root, request.data.output_mass_suffix)
    new_status = DATA_PUBLICATION_STATUS_DICT['EMBARGOED']
    mip_approved_variables = construct_mass_paths(
        mip_approved_variables, request, mass_path_root, datestamp, new_status
    )

    # Clean up archive directory to avoid left empty directories
    archive_dir = construct_archive_dir_mass_path(mass_path_root, request)
    cleanup_archive_dir(archive_dir, mip_approved_variables, request.common.simulation)

    mip_approved_variables, invalid_variables = check_stored_status(mip_approved_variables, archive_dir)

    num_critical_issues_in_checks = len(invalid_variables)
    logger.info('Comparing datasets to data in MASS found {} critical issues'.format(num_critical_issues_in_checks))

    # Archive the 'output netCDF files' in MASS.
    archive_files(mip_approved_variables, request.common.simulation)

    return num_critical_issues_in_checks


def x_store_mip_output_data__mutmut_26(request: Request, stream: str, mip_approved_variables_file: str) -> int:
    """
    Archive the |output netCDF files| in MASS.

    :param request: Request object containing information to store netCDF files
    :type request: Request
    :param stream: The |Stream identifier| of the |MIP output variables| to be processed.
        If none, all variables will be processed.
    :type stream: str
    :param mip_approved_variables_file: The path to approved variables file output by CDDS quality control.
    :type mip_approved_variables_file: str
    :return: Number of critical issues
    :rtype: int
    """
    # Retrieve the logger.
    logger = logging.getLogger(__name__)

    # Read the request information.

    if request.data.data_version:
        try:
            datestamp_obj = datetime.datetime.strptime(request.data.data_version, DATESTAMP_PARSER_STR)
        except ValueError:
            raise RuntimeError('Invalid data version timestamp supplied.')
    else:
        datestamp_obj = datetime.datetime.now()

    datestamp = DATESTAMP_TEMPLATE.format(dt=datestamp_obj)

    logger.info('Running CDDS archive for the following package:\nrequest_id: {request_id}\npackage: {package}\n'
                ''.format(package=request.common.package, request_id=request.data.model_workflow_id))
    mip_approved_variables = get_variables_to_process(request, None, stream)
    mip_approved_variables = retrieve_file_paths(mip_approved_variables, request)

    mass_path_root = os.path.join(request.data.output_mass_root, request.data.output_mass_suffix)
    new_status = DATA_PUBLICATION_STATUS_DICT['EMBARGOED']
    mip_approved_variables = construct_mass_paths(
        mip_approved_variables, request, mass_path_root, datestamp, new_status
    )

    # Clean up archive directory to avoid left empty directories
    archive_dir = construct_archive_dir_mass_path(mass_path_root, request)
    cleanup_archive_dir(archive_dir, mip_approved_variables, request.common.simulation)

    mip_approved_variables, invalid_variables = check_stored_status(mip_approved_variables, archive_dir)

    num_critical_issues_in_checks = len(invalid_variables)
    logger.info('Comparing datasets to data in MASS found {} critical issues'.format(num_critical_issues_in_checks))

    # Archive the 'output netCDF files' in MASS.
    archive_files(mip_approved_variables, request.common.simulation)

    return num_critical_issues_in_checks


def x_store_mip_output_data__mutmut_27(request: Request, stream: str, mip_approved_variables_file: str) -> int:
    """
    Archive the |output netCDF files| in MASS.

    :param request: Request object containing information to store netCDF files
    :type request: Request
    :param stream: The |Stream identifier| of the |MIP output variables| to be processed.
        If none, all variables will be processed.
    :type stream: str
    :param mip_approved_variables_file: The path to approved variables file output by CDDS quality control.
    :type mip_approved_variables_file: str
    :return: Number of critical issues
    :rtype: int
    """
    # Retrieve the logger.
    logger = logging.getLogger(__name__)

    # Read the request information.

    if request.data.data_version:
        try:
            datestamp_obj = datetime.datetime.strptime(request.data.data_version, DATESTAMP_PARSER_STR)
        except ValueError:
            raise RuntimeError('Invalid data version timestamp supplied.')
    else:
        datestamp_obj = datetime.datetime.now()

    datestamp = DATESTAMP_TEMPLATE.format(dt=datestamp_obj)

    logger.info('Running CDDS archive for the following package:\nrequest_id: {request_id}\npackage: {package}\n'
                ''.format(package=request.common.package, request_id=request.data.model_workflow_id))
    mip_approved_variables = get_variables_to_process(request, mip_approved_variables_file, None)
    mip_approved_variables = retrieve_file_paths(mip_approved_variables, request)

    mass_path_root = os.path.join(request.data.output_mass_root, request.data.output_mass_suffix)
    new_status = DATA_PUBLICATION_STATUS_DICT['EMBARGOED']
    mip_approved_variables = construct_mass_paths(
        mip_approved_variables, request, mass_path_root, datestamp, new_status
    )

    # Clean up archive directory to avoid left empty directories
    archive_dir = construct_archive_dir_mass_path(mass_path_root, request)
    cleanup_archive_dir(archive_dir, mip_approved_variables, request.common.simulation)

    mip_approved_variables, invalid_variables = check_stored_status(mip_approved_variables, archive_dir)

    num_critical_issues_in_checks = len(invalid_variables)
    logger.info('Comparing datasets to data in MASS found {} critical issues'.format(num_critical_issues_in_checks))

    # Archive the 'output netCDF files' in MASS.
    archive_files(mip_approved_variables, request.common.simulation)

    return num_critical_issues_in_checks


def x_store_mip_output_data__mutmut_28(request: Request, stream: str, mip_approved_variables_file: str) -> int:
    """
    Archive the |output netCDF files| in MASS.

    :param request: Request object containing information to store netCDF files
    :type request: Request
    :param stream: The |Stream identifier| of the |MIP output variables| to be processed.
        If none, all variables will be processed.
    :type stream: str
    :param mip_approved_variables_file: The path to approved variables file output by CDDS quality control.
    :type mip_approved_variables_file: str
    :return: Number of critical issues
    :rtype: int
    """
    # Retrieve the logger.
    logger = logging.getLogger(__name__)

    # Read the request information.

    if request.data.data_version:
        try:
            datestamp_obj = datetime.datetime.strptime(request.data.data_version, DATESTAMP_PARSER_STR)
        except ValueError:
            raise RuntimeError('Invalid data version timestamp supplied.')
    else:
        datestamp_obj = datetime.datetime.now()

    datestamp = DATESTAMP_TEMPLATE.format(dt=datestamp_obj)

    logger.info('Running CDDS archive for the following package:\nrequest_id: {request_id}\npackage: {package}\n'
                ''.format(package=request.common.package, request_id=request.data.model_workflow_id))
    mip_approved_variables = get_variables_to_process(mip_approved_variables_file, stream)
    mip_approved_variables = retrieve_file_paths(mip_approved_variables, request)

    mass_path_root = os.path.join(request.data.output_mass_root, request.data.output_mass_suffix)
    new_status = DATA_PUBLICATION_STATUS_DICT['EMBARGOED']
    mip_approved_variables = construct_mass_paths(
        mip_approved_variables, request, mass_path_root, datestamp, new_status
    )

    # Clean up archive directory to avoid left empty directories
    archive_dir = construct_archive_dir_mass_path(mass_path_root, request)
    cleanup_archive_dir(archive_dir, mip_approved_variables, request.common.simulation)

    mip_approved_variables, invalid_variables = check_stored_status(mip_approved_variables, archive_dir)

    num_critical_issues_in_checks = len(invalid_variables)
    logger.info('Comparing datasets to data in MASS found {} critical issues'.format(num_critical_issues_in_checks))

    # Archive the 'output netCDF files' in MASS.
    archive_files(mip_approved_variables, request.common.simulation)

    return num_critical_issues_in_checks


def x_store_mip_output_data__mutmut_29(request: Request, stream: str, mip_approved_variables_file: str) -> int:
    """
    Archive the |output netCDF files| in MASS.

    :param request: Request object containing information to store netCDF files
    :type request: Request
    :param stream: The |Stream identifier| of the |MIP output variables| to be processed.
        If none, all variables will be processed.
    :type stream: str
    :param mip_approved_variables_file: The path to approved variables file output by CDDS quality control.
    :type mip_approved_variables_file: str
    :return: Number of critical issues
    :rtype: int
    """
    # Retrieve the logger.
    logger = logging.getLogger(__name__)

    # Read the request information.

    if request.data.data_version:
        try:
            datestamp_obj = datetime.datetime.strptime(request.data.data_version, DATESTAMP_PARSER_STR)
        except ValueError:
            raise RuntimeError('Invalid data version timestamp supplied.')
    else:
        datestamp_obj = datetime.datetime.now()

    datestamp = DATESTAMP_TEMPLATE.format(dt=datestamp_obj)

    logger.info('Running CDDS archive for the following package:\nrequest_id: {request_id}\npackage: {package}\n'
                ''.format(package=request.common.package, request_id=request.data.model_workflow_id))
    mip_approved_variables = get_variables_to_process(request, stream)
    mip_approved_variables = retrieve_file_paths(mip_approved_variables, request)

    mass_path_root = os.path.join(request.data.output_mass_root, request.data.output_mass_suffix)
    new_status = DATA_PUBLICATION_STATUS_DICT['EMBARGOED']
    mip_approved_variables = construct_mass_paths(
        mip_approved_variables, request, mass_path_root, datestamp, new_status
    )

    # Clean up archive directory to avoid left empty directories
    archive_dir = construct_archive_dir_mass_path(mass_path_root, request)
    cleanup_archive_dir(archive_dir, mip_approved_variables, request.common.simulation)

    mip_approved_variables, invalid_variables = check_stored_status(mip_approved_variables, archive_dir)

    num_critical_issues_in_checks = len(invalid_variables)
    logger.info('Comparing datasets to data in MASS found {} critical issues'.format(num_critical_issues_in_checks))

    # Archive the 'output netCDF files' in MASS.
    archive_files(mip_approved_variables, request.common.simulation)

    return num_critical_issues_in_checks


def x_store_mip_output_data__mutmut_30(request: Request, stream: str, mip_approved_variables_file: str) -> int:
    """
    Archive the |output netCDF files| in MASS.

    :param request: Request object containing information to store netCDF files
    :type request: Request
    :param stream: The |Stream identifier| of the |MIP output variables| to be processed.
        If none, all variables will be processed.
    :type stream: str
    :param mip_approved_variables_file: The path to approved variables file output by CDDS quality control.
    :type mip_approved_variables_file: str
    :return: Number of critical issues
    :rtype: int
    """
    # Retrieve the logger.
    logger = logging.getLogger(__name__)

    # Read the request information.

    if request.data.data_version:
        try:
            datestamp_obj = datetime.datetime.strptime(request.data.data_version, DATESTAMP_PARSER_STR)
        except ValueError:
            raise RuntimeError('Invalid data version timestamp supplied.')
    else:
        datestamp_obj = datetime.datetime.now()

    datestamp = DATESTAMP_TEMPLATE.format(dt=datestamp_obj)

    logger.info('Running CDDS archive for the following package:\nrequest_id: {request_id}\npackage: {package}\n'
                ''.format(package=request.common.package, request_id=request.data.model_workflow_id))
    mip_approved_variables = get_variables_to_process(request, mip_approved_variables_file, )
    mip_approved_variables = retrieve_file_paths(mip_approved_variables, request)

    mass_path_root = os.path.join(request.data.output_mass_root, request.data.output_mass_suffix)
    new_status = DATA_PUBLICATION_STATUS_DICT['EMBARGOED']
    mip_approved_variables = construct_mass_paths(
        mip_approved_variables, request, mass_path_root, datestamp, new_status
    )

    # Clean up archive directory to avoid left empty directories
    archive_dir = construct_archive_dir_mass_path(mass_path_root, request)
    cleanup_archive_dir(archive_dir, mip_approved_variables, request.common.simulation)

    mip_approved_variables, invalid_variables = check_stored_status(mip_approved_variables, archive_dir)

    num_critical_issues_in_checks = len(invalid_variables)
    logger.info('Comparing datasets to data in MASS found {} critical issues'.format(num_critical_issues_in_checks))

    # Archive the 'output netCDF files' in MASS.
    archive_files(mip_approved_variables, request.common.simulation)

    return num_critical_issues_in_checks


def x_store_mip_output_data__mutmut_31(request: Request, stream: str, mip_approved_variables_file: str) -> int:
    """
    Archive the |output netCDF files| in MASS.

    :param request: Request object containing information to store netCDF files
    :type request: Request
    :param stream: The |Stream identifier| of the |MIP output variables| to be processed.
        If none, all variables will be processed.
    :type stream: str
    :param mip_approved_variables_file: The path to approved variables file output by CDDS quality control.
    :type mip_approved_variables_file: str
    :return: Number of critical issues
    :rtype: int
    """
    # Retrieve the logger.
    logger = logging.getLogger(__name__)

    # Read the request information.

    if request.data.data_version:
        try:
            datestamp_obj = datetime.datetime.strptime(request.data.data_version, DATESTAMP_PARSER_STR)
        except ValueError:
            raise RuntimeError('Invalid data version timestamp supplied.')
    else:
        datestamp_obj = datetime.datetime.now()

    datestamp = DATESTAMP_TEMPLATE.format(dt=datestamp_obj)

    logger.info('Running CDDS archive for the following package:\nrequest_id: {request_id}\npackage: {package}\n'
                ''.format(package=request.common.package, request_id=request.data.model_workflow_id))
    mip_approved_variables = get_variables_to_process(request, mip_approved_variables_file, stream)
    mip_approved_variables = None

    mass_path_root = os.path.join(request.data.output_mass_root, request.data.output_mass_suffix)
    new_status = DATA_PUBLICATION_STATUS_DICT['EMBARGOED']
    mip_approved_variables = construct_mass_paths(
        mip_approved_variables, request, mass_path_root, datestamp, new_status
    )

    # Clean up archive directory to avoid left empty directories
    archive_dir = construct_archive_dir_mass_path(mass_path_root, request)
    cleanup_archive_dir(archive_dir, mip_approved_variables, request.common.simulation)

    mip_approved_variables, invalid_variables = check_stored_status(mip_approved_variables, archive_dir)

    num_critical_issues_in_checks = len(invalid_variables)
    logger.info('Comparing datasets to data in MASS found {} critical issues'.format(num_critical_issues_in_checks))

    # Archive the 'output netCDF files' in MASS.
    archive_files(mip_approved_variables, request.common.simulation)

    return num_critical_issues_in_checks


def x_store_mip_output_data__mutmut_32(request: Request, stream: str, mip_approved_variables_file: str) -> int:
    """
    Archive the |output netCDF files| in MASS.

    :param request: Request object containing information to store netCDF files
    :type request: Request
    :param stream: The |Stream identifier| of the |MIP output variables| to be processed.
        If none, all variables will be processed.
    :type stream: str
    :param mip_approved_variables_file: The path to approved variables file output by CDDS quality control.
    :type mip_approved_variables_file: str
    :return: Number of critical issues
    :rtype: int
    """
    # Retrieve the logger.
    logger = logging.getLogger(__name__)

    # Read the request information.

    if request.data.data_version:
        try:
            datestamp_obj = datetime.datetime.strptime(request.data.data_version, DATESTAMP_PARSER_STR)
        except ValueError:
            raise RuntimeError('Invalid data version timestamp supplied.')
    else:
        datestamp_obj = datetime.datetime.now()

    datestamp = DATESTAMP_TEMPLATE.format(dt=datestamp_obj)

    logger.info('Running CDDS archive for the following package:\nrequest_id: {request_id}\npackage: {package}\n'
                ''.format(package=request.common.package, request_id=request.data.model_workflow_id))
    mip_approved_variables = get_variables_to_process(request, mip_approved_variables_file, stream)
    mip_approved_variables = retrieve_file_paths(None, request)

    mass_path_root = os.path.join(request.data.output_mass_root, request.data.output_mass_suffix)
    new_status = DATA_PUBLICATION_STATUS_DICT['EMBARGOED']
    mip_approved_variables = construct_mass_paths(
        mip_approved_variables, request, mass_path_root, datestamp, new_status
    )

    # Clean up archive directory to avoid left empty directories
    archive_dir = construct_archive_dir_mass_path(mass_path_root, request)
    cleanup_archive_dir(archive_dir, mip_approved_variables, request.common.simulation)

    mip_approved_variables, invalid_variables = check_stored_status(mip_approved_variables, archive_dir)

    num_critical_issues_in_checks = len(invalid_variables)
    logger.info('Comparing datasets to data in MASS found {} critical issues'.format(num_critical_issues_in_checks))

    # Archive the 'output netCDF files' in MASS.
    archive_files(mip_approved_variables, request.common.simulation)

    return num_critical_issues_in_checks


def x_store_mip_output_data__mutmut_33(request: Request, stream: str, mip_approved_variables_file: str) -> int:
    """
    Archive the |output netCDF files| in MASS.

    :param request: Request object containing information to store netCDF files
    :type request: Request
    :param stream: The |Stream identifier| of the |MIP output variables| to be processed.
        If none, all variables will be processed.
    :type stream: str
    :param mip_approved_variables_file: The path to approved variables file output by CDDS quality control.
    :type mip_approved_variables_file: str
    :return: Number of critical issues
    :rtype: int
    """
    # Retrieve the logger.
    logger = logging.getLogger(__name__)

    # Read the request information.

    if request.data.data_version:
        try:
            datestamp_obj = datetime.datetime.strptime(request.data.data_version, DATESTAMP_PARSER_STR)
        except ValueError:
            raise RuntimeError('Invalid data version timestamp supplied.')
    else:
        datestamp_obj = datetime.datetime.now()

    datestamp = DATESTAMP_TEMPLATE.format(dt=datestamp_obj)

    logger.info('Running CDDS archive for the following package:\nrequest_id: {request_id}\npackage: {package}\n'
                ''.format(package=request.common.package, request_id=request.data.model_workflow_id))
    mip_approved_variables = get_variables_to_process(request, mip_approved_variables_file, stream)
    mip_approved_variables = retrieve_file_paths(mip_approved_variables, None)

    mass_path_root = os.path.join(request.data.output_mass_root, request.data.output_mass_suffix)
    new_status = DATA_PUBLICATION_STATUS_DICT['EMBARGOED']
    mip_approved_variables = construct_mass_paths(
        mip_approved_variables, request, mass_path_root, datestamp, new_status
    )

    # Clean up archive directory to avoid left empty directories
    archive_dir = construct_archive_dir_mass_path(mass_path_root, request)
    cleanup_archive_dir(archive_dir, mip_approved_variables, request.common.simulation)

    mip_approved_variables, invalid_variables = check_stored_status(mip_approved_variables, archive_dir)

    num_critical_issues_in_checks = len(invalid_variables)
    logger.info('Comparing datasets to data in MASS found {} critical issues'.format(num_critical_issues_in_checks))

    # Archive the 'output netCDF files' in MASS.
    archive_files(mip_approved_variables, request.common.simulation)

    return num_critical_issues_in_checks


def x_store_mip_output_data__mutmut_34(request: Request, stream: str, mip_approved_variables_file: str) -> int:
    """
    Archive the |output netCDF files| in MASS.

    :param request: Request object containing information to store netCDF files
    :type request: Request
    :param stream: The |Stream identifier| of the |MIP output variables| to be processed.
        If none, all variables will be processed.
    :type stream: str
    :param mip_approved_variables_file: The path to approved variables file output by CDDS quality control.
    :type mip_approved_variables_file: str
    :return: Number of critical issues
    :rtype: int
    """
    # Retrieve the logger.
    logger = logging.getLogger(__name__)

    # Read the request information.

    if request.data.data_version:
        try:
            datestamp_obj = datetime.datetime.strptime(request.data.data_version, DATESTAMP_PARSER_STR)
        except ValueError:
            raise RuntimeError('Invalid data version timestamp supplied.')
    else:
        datestamp_obj = datetime.datetime.now()

    datestamp = DATESTAMP_TEMPLATE.format(dt=datestamp_obj)

    logger.info('Running CDDS archive for the following package:\nrequest_id: {request_id}\npackage: {package}\n'
                ''.format(package=request.common.package, request_id=request.data.model_workflow_id))
    mip_approved_variables = get_variables_to_process(request, mip_approved_variables_file, stream)
    mip_approved_variables = retrieve_file_paths(request)

    mass_path_root = os.path.join(request.data.output_mass_root, request.data.output_mass_suffix)
    new_status = DATA_PUBLICATION_STATUS_DICT['EMBARGOED']
    mip_approved_variables = construct_mass_paths(
        mip_approved_variables, request, mass_path_root, datestamp, new_status
    )

    # Clean up archive directory to avoid left empty directories
    archive_dir = construct_archive_dir_mass_path(mass_path_root, request)
    cleanup_archive_dir(archive_dir, mip_approved_variables, request.common.simulation)

    mip_approved_variables, invalid_variables = check_stored_status(mip_approved_variables, archive_dir)

    num_critical_issues_in_checks = len(invalid_variables)
    logger.info('Comparing datasets to data in MASS found {} critical issues'.format(num_critical_issues_in_checks))

    # Archive the 'output netCDF files' in MASS.
    archive_files(mip_approved_variables, request.common.simulation)

    return num_critical_issues_in_checks


def x_store_mip_output_data__mutmut_35(request: Request, stream: str, mip_approved_variables_file: str) -> int:
    """
    Archive the |output netCDF files| in MASS.

    :param request: Request object containing information to store netCDF files
    :type request: Request
    :param stream: The |Stream identifier| of the |MIP output variables| to be processed.
        If none, all variables will be processed.
    :type stream: str
    :param mip_approved_variables_file: The path to approved variables file output by CDDS quality control.
    :type mip_approved_variables_file: str
    :return: Number of critical issues
    :rtype: int
    """
    # Retrieve the logger.
    logger = logging.getLogger(__name__)

    # Read the request information.

    if request.data.data_version:
        try:
            datestamp_obj = datetime.datetime.strptime(request.data.data_version, DATESTAMP_PARSER_STR)
        except ValueError:
            raise RuntimeError('Invalid data version timestamp supplied.')
    else:
        datestamp_obj = datetime.datetime.now()

    datestamp = DATESTAMP_TEMPLATE.format(dt=datestamp_obj)

    logger.info('Running CDDS archive for the following package:\nrequest_id: {request_id}\npackage: {package}\n'
                ''.format(package=request.common.package, request_id=request.data.model_workflow_id))
    mip_approved_variables = get_variables_to_process(request, mip_approved_variables_file, stream)
    mip_approved_variables = retrieve_file_paths(mip_approved_variables, )

    mass_path_root = os.path.join(request.data.output_mass_root, request.data.output_mass_suffix)
    new_status = DATA_PUBLICATION_STATUS_DICT['EMBARGOED']
    mip_approved_variables = construct_mass_paths(
        mip_approved_variables, request, mass_path_root, datestamp, new_status
    )

    # Clean up archive directory to avoid left empty directories
    archive_dir = construct_archive_dir_mass_path(mass_path_root, request)
    cleanup_archive_dir(archive_dir, mip_approved_variables, request.common.simulation)

    mip_approved_variables, invalid_variables = check_stored_status(mip_approved_variables, archive_dir)

    num_critical_issues_in_checks = len(invalid_variables)
    logger.info('Comparing datasets to data in MASS found {} critical issues'.format(num_critical_issues_in_checks))

    # Archive the 'output netCDF files' in MASS.
    archive_files(mip_approved_variables, request.common.simulation)

    return num_critical_issues_in_checks


def x_store_mip_output_data__mutmut_36(request: Request, stream: str, mip_approved_variables_file: str) -> int:
    """
    Archive the |output netCDF files| in MASS.

    :param request: Request object containing information to store netCDF files
    :type request: Request
    :param stream: The |Stream identifier| of the |MIP output variables| to be processed.
        If none, all variables will be processed.
    :type stream: str
    :param mip_approved_variables_file: The path to approved variables file output by CDDS quality control.
    :type mip_approved_variables_file: str
    :return: Number of critical issues
    :rtype: int
    """
    # Retrieve the logger.
    logger = logging.getLogger(__name__)

    # Read the request information.

    if request.data.data_version:
        try:
            datestamp_obj = datetime.datetime.strptime(request.data.data_version, DATESTAMP_PARSER_STR)
        except ValueError:
            raise RuntimeError('Invalid data version timestamp supplied.')
    else:
        datestamp_obj = datetime.datetime.now()

    datestamp = DATESTAMP_TEMPLATE.format(dt=datestamp_obj)

    logger.info('Running CDDS archive for the following package:\nrequest_id: {request_id}\npackage: {package}\n'
                ''.format(package=request.common.package, request_id=request.data.model_workflow_id))
    mip_approved_variables = get_variables_to_process(request, mip_approved_variables_file, stream)
    mip_approved_variables = retrieve_file_paths(mip_approved_variables, request)

    mass_path_root = None
    new_status = DATA_PUBLICATION_STATUS_DICT['EMBARGOED']
    mip_approved_variables = construct_mass_paths(
        mip_approved_variables, request, mass_path_root, datestamp, new_status
    )

    # Clean up archive directory to avoid left empty directories
    archive_dir = construct_archive_dir_mass_path(mass_path_root, request)
    cleanup_archive_dir(archive_dir, mip_approved_variables, request.common.simulation)

    mip_approved_variables, invalid_variables = check_stored_status(mip_approved_variables, archive_dir)

    num_critical_issues_in_checks = len(invalid_variables)
    logger.info('Comparing datasets to data in MASS found {} critical issues'.format(num_critical_issues_in_checks))

    # Archive the 'output netCDF files' in MASS.
    archive_files(mip_approved_variables, request.common.simulation)

    return num_critical_issues_in_checks


def x_store_mip_output_data__mutmut_37(request: Request, stream: str, mip_approved_variables_file: str) -> int:
    """
    Archive the |output netCDF files| in MASS.

    :param request: Request object containing information to store netCDF files
    :type request: Request
    :param stream: The |Stream identifier| of the |MIP output variables| to be processed.
        If none, all variables will be processed.
    :type stream: str
    :param mip_approved_variables_file: The path to approved variables file output by CDDS quality control.
    :type mip_approved_variables_file: str
    :return: Number of critical issues
    :rtype: int
    """
    # Retrieve the logger.
    logger = logging.getLogger(__name__)

    # Read the request information.

    if request.data.data_version:
        try:
            datestamp_obj = datetime.datetime.strptime(request.data.data_version, DATESTAMP_PARSER_STR)
        except ValueError:
            raise RuntimeError('Invalid data version timestamp supplied.')
    else:
        datestamp_obj = datetime.datetime.now()

    datestamp = DATESTAMP_TEMPLATE.format(dt=datestamp_obj)

    logger.info('Running CDDS archive for the following package:\nrequest_id: {request_id}\npackage: {package}\n'
                ''.format(package=request.common.package, request_id=request.data.model_workflow_id))
    mip_approved_variables = get_variables_to_process(request, mip_approved_variables_file, stream)
    mip_approved_variables = retrieve_file_paths(mip_approved_variables, request)

    mass_path_root = os.path.join(None, request.data.output_mass_suffix)
    new_status = DATA_PUBLICATION_STATUS_DICT['EMBARGOED']
    mip_approved_variables = construct_mass_paths(
        mip_approved_variables, request, mass_path_root, datestamp, new_status
    )

    # Clean up archive directory to avoid left empty directories
    archive_dir = construct_archive_dir_mass_path(mass_path_root, request)
    cleanup_archive_dir(archive_dir, mip_approved_variables, request.common.simulation)

    mip_approved_variables, invalid_variables = check_stored_status(mip_approved_variables, archive_dir)

    num_critical_issues_in_checks = len(invalid_variables)
    logger.info('Comparing datasets to data in MASS found {} critical issues'.format(num_critical_issues_in_checks))

    # Archive the 'output netCDF files' in MASS.
    archive_files(mip_approved_variables, request.common.simulation)

    return num_critical_issues_in_checks


def x_store_mip_output_data__mutmut_38(request: Request, stream: str, mip_approved_variables_file: str) -> int:
    """
    Archive the |output netCDF files| in MASS.

    :param request: Request object containing information to store netCDF files
    :type request: Request
    :param stream: The |Stream identifier| of the |MIP output variables| to be processed.
        If none, all variables will be processed.
    :type stream: str
    :param mip_approved_variables_file: The path to approved variables file output by CDDS quality control.
    :type mip_approved_variables_file: str
    :return: Number of critical issues
    :rtype: int
    """
    # Retrieve the logger.
    logger = logging.getLogger(__name__)

    # Read the request information.

    if request.data.data_version:
        try:
            datestamp_obj = datetime.datetime.strptime(request.data.data_version, DATESTAMP_PARSER_STR)
        except ValueError:
            raise RuntimeError('Invalid data version timestamp supplied.')
    else:
        datestamp_obj = datetime.datetime.now()

    datestamp = DATESTAMP_TEMPLATE.format(dt=datestamp_obj)

    logger.info('Running CDDS archive for the following package:\nrequest_id: {request_id}\npackage: {package}\n'
                ''.format(package=request.common.package, request_id=request.data.model_workflow_id))
    mip_approved_variables = get_variables_to_process(request, mip_approved_variables_file, stream)
    mip_approved_variables = retrieve_file_paths(mip_approved_variables, request)

    mass_path_root = os.path.join(request.data.output_mass_root, None)
    new_status = DATA_PUBLICATION_STATUS_DICT['EMBARGOED']
    mip_approved_variables = construct_mass_paths(
        mip_approved_variables, request, mass_path_root, datestamp, new_status
    )

    # Clean up archive directory to avoid left empty directories
    archive_dir = construct_archive_dir_mass_path(mass_path_root, request)
    cleanup_archive_dir(archive_dir, mip_approved_variables, request.common.simulation)

    mip_approved_variables, invalid_variables = check_stored_status(mip_approved_variables, archive_dir)

    num_critical_issues_in_checks = len(invalid_variables)
    logger.info('Comparing datasets to data in MASS found {} critical issues'.format(num_critical_issues_in_checks))

    # Archive the 'output netCDF files' in MASS.
    archive_files(mip_approved_variables, request.common.simulation)

    return num_critical_issues_in_checks


def x_store_mip_output_data__mutmut_39(request: Request, stream: str, mip_approved_variables_file: str) -> int:
    """
    Archive the |output netCDF files| in MASS.

    :param request: Request object containing information to store netCDF files
    :type request: Request
    :param stream: The |Stream identifier| of the |MIP output variables| to be processed.
        If none, all variables will be processed.
    :type stream: str
    :param mip_approved_variables_file: The path to approved variables file output by CDDS quality control.
    :type mip_approved_variables_file: str
    :return: Number of critical issues
    :rtype: int
    """
    # Retrieve the logger.
    logger = logging.getLogger(__name__)

    # Read the request information.

    if request.data.data_version:
        try:
            datestamp_obj = datetime.datetime.strptime(request.data.data_version, DATESTAMP_PARSER_STR)
        except ValueError:
            raise RuntimeError('Invalid data version timestamp supplied.')
    else:
        datestamp_obj = datetime.datetime.now()

    datestamp = DATESTAMP_TEMPLATE.format(dt=datestamp_obj)

    logger.info('Running CDDS archive for the following package:\nrequest_id: {request_id}\npackage: {package}\n'
                ''.format(package=request.common.package, request_id=request.data.model_workflow_id))
    mip_approved_variables = get_variables_to_process(request, mip_approved_variables_file, stream)
    mip_approved_variables = retrieve_file_paths(mip_approved_variables, request)

    mass_path_root = os.path.join(request.data.output_mass_suffix)
    new_status = DATA_PUBLICATION_STATUS_DICT['EMBARGOED']
    mip_approved_variables = construct_mass_paths(
        mip_approved_variables, request, mass_path_root, datestamp, new_status
    )

    # Clean up archive directory to avoid left empty directories
    archive_dir = construct_archive_dir_mass_path(mass_path_root, request)
    cleanup_archive_dir(archive_dir, mip_approved_variables, request.common.simulation)

    mip_approved_variables, invalid_variables = check_stored_status(mip_approved_variables, archive_dir)

    num_critical_issues_in_checks = len(invalid_variables)
    logger.info('Comparing datasets to data in MASS found {} critical issues'.format(num_critical_issues_in_checks))

    # Archive the 'output netCDF files' in MASS.
    archive_files(mip_approved_variables, request.common.simulation)

    return num_critical_issues_in_checks


def x_store_mip_output_data__mutmut_40(request: Request, stream: str, mip_approved_variables_file: str) -> int:
    """
    Archive the |output netCDF files| in MASS.

    :param request: Request object containing information to store netCDF files
    :type request: Request
    :param stream: The |Stream identifier| of the |MIP output variables| to be processed.
        If none, all variables will be processed.
    :type stream: str
    :param mip_approved_variables_file: The path to approved variables file output by CDDS quality control.
    :type mip_approved_variables_file: str
    :return: Number of critical issues
    :rtype: int
    """
    # Retrieve the logger.
    logger = logging.getLogger(__name__)

    # Read the request information.

    if request.data.data_version:
        try:
            datestamp_obj = datetime.datetime.strptime(request.data.data_version, DATESTAMP_PARSER_STR)
        except ValueError:
            raise RuntimeError('Invalid data version timestamp supplied.')
    else:
        datestamp_obj = datetime.datetime.now()

    datestamp = DATESTAMP_TEMPLATE.format(dt=datestamp_obj)

    logger.info('Running CDDS archive for the following package:\nrequest_id: {request_id}\npackage: {package}\n'
                ''.format(package=request.common.package, request_id=request.data.model_workflow_id))
    mip_approved_variables = get_variables_to_process(request, mip_approved_variables_file, stream)
    mip_approved_variables = retrieve_file_paths(mip_approved_variables, request)

    mass_path_root = os.path.join(request.data.output_mass_root, )
    new_status = DATA_PUBLICATION_STATUS_DICT['EMBARGOED']
    mip_approved_variables = construct_mass_paths(
        mip_approved_variables, request, mass_path_root, datestamp, new_status
    )

    # Clean up archive directory to avoid left empty directories
    archive_dir = construct_archive_dir_mass_path(mass_path_root, request)
    cleanup_archive_dir(archive_dir, mip_approved_variables, request.common.simulation)

    mip_approved_variables, invalid_variables = check_stored_status(mip_approved_variables, archive_dir)

    num_critical_issues_in_checks = len(invalid_variables)
    logger.info('Comparing datasets to data in MASS found {} critical issues'.format(num_critical_issues_in_checks))

    # Archive the 'output netCDF files' in MASS.
    archive_files(mip_approved_variables, request.common.simulation)

    return num_critical_issues_in_checks


def x_store_mip_output_data__mutmut_41(request: Request, stream: str, mip_approved_variables_file: str) -> int:
    """
    Archive the |output netCDF files| in MASS.

    :param request: Request object containing information to store netCDF files
    :type request: Request
    :param stream: The |Stream identifier| of the |MIP output variables| to be processed.
        If none, all variables will be processed.
    :type stream: str
    :param mip_approved_variables_file: The path to approved variables file output by CDDS quality control.
    :type mip_approved_variables_file: str
    :return: Number of critical issues
    :rtype: int
    """
    # Retrieve the logger.
    logger = logging.getLogger(__name__)

    # Read the request information.

    if request.data.data_version:
        try:
            datestamp_obj = datetime.datetime.strptime(request.data.data_version, DATESTAMP_PARSER_STR)
        except ValueError:
            raise RuntimeError('Invalid data version timestamp supplied.')
    else:
        datestamp_obj = datetime.datetime.now()

    datestamp = DATESTAMP_TEMPLATE.format(dt=datestamp_obj)

    logger.info('Running CDDS archive for the following package:\nrequest_id: {request_id}\npackage: {package}\n'
                ''.format(package=request.common.package, request_id=request.data.model_workflow_id))
    mip_approved_variables = get_variables_to_process(request, mip_approved_variables_file, stream)
    mip_approved_variables = retrieve_file_paths(mip_approved_variables, request)

    mass_path_root = os.path.join(request.data.output_mass_root, request.data.output_mass_suffix)
    new_status = None
    mip_approved_variables = construct_mass_paths(
        mip_approved_variables, request, mass_path_root, datestamp, new_status
    )

    # Clean up archive directory to avoid left empty directories
    archive_dir = construct_archive_dir_mass_path(mass_path_root, request)
    cleanup_archive_dir(archive_dir, mip_approved_variables, request.common.simulation)

    mip_approved_variables, invalid_variables = check_stored_status(mip_approved_variables, archive_dir)

    num_critical_issues_in_checks = len(invalid_variables)
    logger.info('Comparing datasets to data in MASS found {} critical issues'.format(num_critical_issues_in_checks))

    # Archive the 'output netCDF files' in MASS.
    archive_files(mip_approved_variables, request.common.simulation)

    return num_critical_issues_in_checks


def x_store_mip_output_data__mutmut_42(request: Request, stream: str, mip_approved_variables_file: str) -> int:
    """
    Archive the |output netCDF files| in MASS.

    :param request: Request object containing information to store netCDF files
    :type request: Request
    :param stream: The |Stream identifier| of the |MIP output variables| to be processed.
        If none, all variables will be processed.
    :type stream: str
    :param mip_approved_variables_file: The path to approved variables file output by CDDS quality control.
    :type mip_approved_variables_file: str
    :return: Number of critical issues
    :rtype: int
    """
    # Retrieve the logger.
    logger = logging.getLogger(__name__)

    # Read the request information.

    if request.data.data_version:
        try:
            datestamp_obj = datetime.datetime.strptime(request.data.data_version, DATESTAMP_PARSER_STR)
        except ValueError:
            raise RuntimeError('Invalid data version timestamp supplied.')
    else:
        datestamp_obj = datetime.datetime.now()

    datestamp = DATESTAMP_TEMPLATE.format(dt=datestamp_obj)

    logger.info('Running CDDS archive for the following package:\nrequest_id: {request_id}\npackage: {package}\n'
                ''.format(package=request.common.package, request_id=request.data.model_workflow_id))
    mip_approved_variables = get_variables_to_process(request, mip_approved_variables_file, stream)
    mip_approved_variables = retrieve_file_paths(mip_approved_variables, request)

    mass_path_root = os.path.join(request.data.output_mass_root, request.data.output_mass_suffix)
    new_status = DATA_PUBLICATION_STATUS_DICT['XXEMBARGOEDXX']
    mip_approved_variables = construct_mass_paths(
        mip_approved_variables, request, mass_path_root, datestamp, new_status
    )

    # Clean up archive directory to avoid left empty directories
    archive_dir = construct_archive_dir_mass_path(mass_path_root, request)
    cleanup_archive_dir(archive_dir, mip_approved_variables, request.common.simulation)

    mip_approved_variables, invalid_variables = check_stored_status(mip_approved_variables, archive_dir)

    num_critical_issues_in_checks = len(invalid_variables)
    logger.info('Comparing datasets to data in MASS found {} critical issues'.format(num_critical_issues_in_checks))

    # Archive the 'output netCDF files' in MASS.
    archive_files(mip_approved_variables, request.common.simulation)

    return num_critical_issues_in_checks


def x_store_mip_output_data__mutmut_43(request: Request, stream: str, mip_approved_variables_file: str) -> int:
    """
    Archive the |output netCDF files| in MASS.

    :param request: Request object containing information to store netCDF files
    :type request: Request
    :param stream: The |Stream identifier| of the |MIP output variables| to be processed.
        If none, all variables will be processed.
    :type stream: str
    :param mip_approved_variables_file: The path to approved variables file output by CDDS quality control.
    :type mip_approved_variables_file: str
    :return: Number of critical issues
    :rtype: int
    """
    # Retrieve the logger.
    logger = logging.getLogger(__name__)

    # Read the request information.

    if request.data.data_version:
        try:
            datestamp_obj = datetime.datetime.strptime(request.data.data_version, DATESTAMP_PARSER_STR)
        except ValueError:
            raise RuntimeError('Invalid data version timestamp supplied.')
    else:
        datestamp_obj = datetime.datetime.now()

    datestamp = DATESTAMP_TEMPLATE.format(dt=datestamp_obj)

    logger.info('Running CDDS archive for the following package:\nrequest_id: {request_id}\npackage: {package}\n'
                ''.format(package=request.common.package, request_id=request.data.model_workflow_id))
    mip_approved_variables = get_variables_to_process(request, mip_approved_variables_file, stream)
    mip_approved_variables = retrieve_file_paths(mip_approved_variables, request)

    mass_path_root = os.path.join(request.data.output_mass_root, request.data.output_mass_suffix)
    new_status = DATA_PUBLICATION_STATUS_DICT['embargoed']
    mip_approved_variables = construct_mass_paths(
        mip_approved_variables, request, mass_path_root, datestamp, new_status
    )

    # Clean up archive directory to avoid left empty directories
    archive_dir = construct_archive_dir_mass_path(mass_path_root, request)
    cleanup_archive_dir(archive_dir, mip_approved_variables, request.common.simulation)

    mip_approved_variables, invalid_variables = check_stored_status(mip_approved_variables, archive_dir)

    num_critical_issues_in_checks = len(invalid_variables)
    logger.info('Comparing datasets to data in MASS found {} critical issues'.format(num_critical_issues_in_checks))

    # Archive the 'output netCDF files' in MASS.
    archive_files(mip_approved_variables, request.common.simulation)

    return num_critical_issues_in_checks


def x_store_mip_output_data__mutmut_44(request: Request, stream: str, mip_approved_variables_file: str) -> int:
    """
    Archive the |output netCDF files| in MASS.

    :param request: Request object containing information to store netCDF files
    :type request: Request
    :param stream: The |Stream identifier| of the |MIP output variables| to be processed.
        If none, all variables will be processed.
    :type stream: str
    :param mip_approved_variables_file: The path to approved variables file output by CDDS quality control.
    :type mip_approved_variables_file: str
    :return: Number of critical issues
    :rtype: int
    """
    # Retrieve the logger.
    logger = logging.getLogger(__name__)

    # Read the request information.

    if request.data.data_version:
        try:
            datestamp_obj = datetime.datetime.strptime(request.data.data_version, DATESTAMP_PARSER_STR)
        except ValueError:
            raise RuntimeError('Invalid data version timestamp supplied.')
    else:
        datestamp_obj = datetime.datetime.now()

    datestamp = DATESTAMP_TEMPLATE.format(dt=datestamp_obj)

    logger.info('Running CDDS archive for the following package:\nrequest_id: {request_id}\npackage: {package}\n'
                ''.format(package=request.common.package, request_id=request.data.model_workflow_id))
    mip_approved_variables = get_variables_to_process(request, mip_approved_variables_file, stream)
    mip_approved_variables = retrieve_file_paths(mip_approved_variables, request)

    mass_path_root = os.path.join(request.data.output_mass_root, request.data.output_mass_suffix)
    new_status = DATA_PUBLICATION_STATUS_DICT['EMBARGOED']
    mip_approved_variables = None

    # Clean up archive directory to avoid left empty directories
    archive_dir = construct_archive_dir_mass_path(mass_path_root, request)
    cleanup_archive_dir(archive_dir, mip_approved_variables, request.common.simulation)

    mip_approved_variables, invalid_variables = check_stored_status(mip_approved_variables, archive_dir)

    num_critical_issues_in_checks = len(invalid_variables)
    logger.info('Comparing datasets to data in MASS found {} critical issues'.format(num_critical_issues_in_checks))

    # Archive the 'output netCDF files' in MASS.
    archive_files(mip_approved_variables, request.common.simulation)

    return num_critical_issues_in_checks


def x_store_mip_output_data__mutmut_45(request: Request, stream: str, mip_approved_variables_file: str) -> int:
    """
    Archive the |output netCDF files| in MASS.

    :param request: Request object containing information to store netCDF files
    :type request: Request
    :param stream: The |Stream identifier| of the |MIP output variables| to be processed.
        If none, all variables will be processed.
    :type stream: str
    :param mip_approved_variables_file: The path to approved variables file output by CDDS quality control.
    :type mip_approved_variables_file: str
    :return: Number of critical issues
    :rtype: int
    """
    # Retrieve the logger.
    logger = logging.getLogger(__name__)

    # Read the request information.

    if request.data.data_version:
        try:
            datestamp_obj = datetime.datetime.strptime(request.data.data_version, DATESTAMP_PARSER_STR)
        except ValueError:
            raise RuntimeError('Invalid data version timestamp supplied.')
    else:
        datestamp_obj = datetime.datetime.now()

    datestamp = DATESTAMP_TEMPLATE.format(dt=datestamp_obj)

    logger.info('Running CDDS archive for the following package:\nrequest_id: {request_id}\npackage: {package}\n'
                ''.format(package=request.common.package, request_id=request.data.model_workflow_id))
    mip_approved_variables = get_variables_to_process(request, mip_approved_variables_file, stream)
    mip_approved_variables = retrieve_file_paths(mip_approved_variables, request)

    mass_path_root = os.path.join(request.data.output_mass_root, request.data.output_mass_suffix)
    new_status = DATA_PUBLICATION_STATUS_DICT['EMBARGOED']
    mip_approved_variables = construct_mass_paths(
        None, request, mass_path_root, datestamp, new_status
    )

    # Clean up archive directory to avoid left empty directories
    archive_dir = construct_archive_dir_mass_path(mass_path_root, request)
    cleanup_archive_dir(archive_dir, mip_approved_variables, request.common.simulation)

    mip_approved_variables, invalid_variables = check_stored_status(mip_approved_variables, archive_dir)

    num_critical_issues_in_checks = len(invalid_variables)
    logger.info('Comparing datasets to data in MASS found {} critical issues'.format(num_critical_issues_in_checks))

    # Archive the 'output netCDF files' in MASS.
    archive_files(mip_approved_variables, request.common.simulation)

    return num_critical_issues_in_checks


def x_store_mip_output_data__mutmut_46(request: Request, stream: str, mip_approved_variables_file: str) -> int:
    """
    Archive the |output netCDF files| in MASS.

    :param request: Request object containing information to store netCDF files
    :type request: Request
    :param stream: The |Stream identifier| of the |MIP output variables| to be processed.
        If none, all variables will be processed.
    :type stream: str
    :param mip_approved_variables_file: The path to approved variables file output by CDDS quality control.
    :type mip_approved_variables_file: str
    :return: Number of critical issues
    :rtype: int
    """
    # Retrieve the logger.
    logger = logging.getLogger(__name__)

    # Read the request information.

    if request.data.data_version:
        try:
            datestamp_obj = datetime.datetime.strptime(request.data.data_version, DATESTAMP_PARSER_STR)
        except ValueError:
            raise RuntimeError('Invalid data version timestamp supplied.')
    else:
        datestamp_obj = datetime.datetime.now()

    datestamp = DATESTAMP_TEMPLATE.format(dt=datestamp_obj)

    logger.info('Running CDDS archive for the following package:\nrequest_id: {request_id}\npackage: {package}\n'
                ''.format(package=request.common.package, request_id=request.data.model_workflow_id))
    mip_approved_variables = get_variables_to_process(request, mip_approved_variables_file, stream)
    mip_approved_variables = retrieve_file_paths(mip_approved_variables, request)

    mass_path_root = os.path.join(request.data.output_mass_root, request.data.output_mass_suffix)
    new_status = DATA_PUBLICATION_STATUS_DICT['EMBARGOED']
    mip_approved_variables = construct_mass_paths(
        mip_approved_variables, None, mass_path_root, datestamp, new_status
    )

    # Clean up archive directory to avoid left empty directories
    archive_dir = construct_archive_dir_mass_path(mass_path_root, request)
    cleanup_archive_dir(archive_dir, mip_approved_variables, request.common.simulation)

    mip_approved_variables, invalid_variables = check_stored_status(mip_approved_variables, archive_dir)

    num_critical_issues_in_checks = len(invalid_variables)
    logger.info('Comparing datasets to data in MASS found {} critical issues'.format(num_critical_issues_in_checks))

    # Archive the 'output netCDF files' in MASS.
    archive_files(mip_approved_variables, request.common.simulation)

    return num_critical_issues_in_checks


def x_store_mip_output_data__mutmut_47(request: Request, stream: str, mip_approved_variables_file: str) -> int:
    """
    Archive the |output netCDF files| in MASS.

    :param request: Request object containing information to store netCDF files
    :type request: Request
    :param stream: The |Stream identifier| of the |MIP output variables| to be processed.
        If none, all variables will be processed.
    :type stream: str
    :param mip_approved_variables_file: The path to approved variables file output by CDDS quality control.
    :type mip_approved_variables_file: str
    :return: Number of critical issues
    :rtype: int
    """
    # Retrieve the logger.
    logger = logging.getLogger(__name__)

    # Read the request information.

    if request.data.data_version:
        try:
            datestamp_obj = datetime.datetime.strptime(request.data.data_version, DATESTAMP_PARSER_STR)
        except ValueError:
            raise RuntimeError('Invalid data version timestamp supplied.')
    else:
        datestamp_obj = datetime.datetime.now()

    datestamp = DATESTAMP_TEMPLATE.format(dt=datestamp_obj)

    logger.info('Running CDDS archive for the following package:\nrequest_id: {request_id}\npackage: {package}\n'
                ''.format(package=request.common.package, request_id=request.data.model_workflow_id))
    mip_approved_variables = get_variables_to_process(request, mip_approved_variables_file, stream)
    mip_approved_variables = retrieve_file_paths(mip_approved_variables, request)

    mass_path_root = os.path.join(request.data.output_mass_root, request.data.output_mass_suffix)
    new_status = DATA_PUBLICATION_STATUS_DICT['EMBARGOED']
    mip_approved_variables = construct_mass_paths(
        mip_approved_variables, request, None, datestamp, new_status
    )

    # Clean up archive directory to avoid left empty directories
    archive_dir = construct_archive_dir_mass_path(mass_path_root, request)
    cleanup_archive_dir(archive_dir, mip_approved_variables, request.common.simulation)

    mip_approved_variables, invalid_variables = check_stored_status(mip_approved_variables, archive_dir)

    num_critical_issues_in_checks = len(invalid_variables)
    logger.info('Comparing datasets to data in MASS found {} critical issues'.format(num_critical_issues_in_checks))

    # Archive the 'output netCDF files' in MASS.
    archive_files(mip_approved_variables, request.common.simulation)

    return num_critical_issues_in_checks


def x_store_mip_output_data__mutmut_48(request: Request, stream: str, mip_approved_variables_file: str) -> int:
    """
    Archive the |output netCDF files| in MASS.

    :param request: Request object containing information to store netCDF files
    :type request: Request
    :param stream: The |Stream identifier| of the |MIP output variables| to be processed.
        If none, all variables will be processed.
    :type stream: str
    :param mip_approved_variables_file: The path to approved variables file output by CDDS quality control.
    :type mip_approved_variables_file: str
    :return: Number of critical issues
    :rtype: int
    """
    # Retrieve the logger.
    logger = logging.getLogger(__name__)

    # Read the request information.

    if request.data.data_version:
        try:
            datestamp_obj = datetime.datetime.strptime(request.data.data_version, DATESTAMP_PARSER_STR)
        except ValueError:
            raise RuntimeError('Invalid data version timestamp supplied.')
    else:
        datestamp_obj = datetime.datetime.now()

    datestamp = DATESTAMP_TEMPLATE.format(dt=datestamp_obj)

    logger.info('Running CDDS archive for the following package:\nrequest_id: {request_id}\npackage: {package}\n'
                ''.format(package=request.common.package, request_id=request.data.model_workflow_id))
    mip_approved_variables = get_variables_to_process(request, mip_approved_variables_file, stream)
    mip_approved_variables = retrieve_file_paths(mip_approved_variables, request)

    mass_path_root = os.path.join(request.data.output_mass_root, request.data.output_mass_suffix)
    new_status = DATA_PUBLICATION_STATUS_DICT['EMBARGOED']
    mip_approved_variables = construct_mass_paths(
        mip_approved_variables, request, mass_path_root, None, new_status
    )

    # Clean up archive directory to avoid left empty directories
    archive_dir = construct_archive_dir_mass_path(mass_path_root, request)
    cleanup_archive_dir(archive_dir, mip_approved_variables, request.common.simulation)

    mip_approved_variables, invalid_variables = check_stored_status(mip_approved_variables, archive_dir)

    num_critical_issues_in_checks = len(invalid_variables)
    logger.info('Comparing datasets to data in MASS found {} critical issues'.format(num_critical_issues_in_checks))

    # Archive the 'output netCDF files' in MASS.
    archive_files(mip_approved_variables, request.common.simulation)

    return num_critical_issues_in_checks


def x_store_mip_output_data__mutmut_49(request: Request, stream: str, mip_approved_variables_file: str) -> int:
    """
    Archive the |output netCDF files| in MASS.

    :param request: Request object containing information to store netCDF files
    :type request: Request
    :param stream: The |Stream identifier| of the |MIP output variables| to be processed.
        If none, all variables will be processed.
    :type stream: str
    :param mip_approved_variables_file: The path to approved variables file output by CDDS quality control.
    :type mip_approved_variables_file: str
    :return: Number of critical issues
    :rtype: int
    """
    # Retrieve the logger.
    logger = logging.getLogger(__name__)

    # Read the request information.

    if request.data.data_version:
        try:
            datestamp_obj = datetime.datetime.strptime(request.data.data_version, DATESTAMP_PARSER_STR)
        except ValueError:
            raise RuntimeError('Invalid data version timestamp supplied.')
    else:
        datestamp_obj = datetime.datetime.now()

    datestamp = DATESTAMP_TEMPLATE.format(dt=datestamp_obj)

    logger.info('Running CDDS archive for the following package:\nrequest_id: {request_id}\npackage: {package}\n'
                ''.format(package=request.common.package, request_id=request.data.model_workflow_id))
    mip_approved_variables = get_variables_to_process(request, mip_approved_variables_file, stream)
    mip_approved_variables = retrieve_file_paths(mip_approved_variables, request)

    mass_path_root = os.path.join(request.data.output_mass_root, request.data.output_mass_suffix)
    new_status = DATA_PUBLICATION_STATUS_DICT['EMBARGOED']
    mip_approved_variables = construct_mass_paths(
        mip_approved_variables, request, mass_path_root, datestamp, None
    )

    # Clean up archive directory to avoid left empty directories
    archive_dir = construct_archive_dir_mass_path(mass_path_root, request)
    cleanup_archive_dir(archive_dir, mip_approved_variables, request.common.simulation)

    mip_approved_variables, invalid_variables = check_stored_status(mip_approved_variables, archive_dir)

    num_critical_issues_in_checks = len(invalid_variables)
    logger.info('Comparing datasets to data in MASS found {} critical issues'.format(num_critical_issues_in_checks))

    # Archive the 'output netCDF files' in MASS.
    archive_files(mip_approved_variables, request.common.simulation)

    return num_critical_issues_in_checks


def x_store_mip_output_data__mutmut_50(request: Request, stream: str, mip_approved_variables_file: str) -> int:
    """
    Archive the |output netCDF files| in MASS.

    :param request: Request object containing information to store netCDF files
    :type request: Request
    :param stream: The |Stream identifier| of the |MIP output variables| to be processed.
        If none, all variables will be processed.
    :type stream: str
    :param mip_approved_variables_file: The path to approved variables file output by CDDS quality control.
    :type mip_approved_variables_file: str
    :return: Number of critical issues
    :rtype: int
    """
    # Retrieve the logger.
    logger = logging.getLogger(__name__)

    # Read the request information.

    if request.data.data_version:
        try:
            datestamp_obj = datetime.datetime.strptime(request.data.data_version, DATESTAMP_PARSER_STR)
        except ValueError:
            raise RuntimeError('Invalid data version timestamp supplied.')
    else:
        datestamp_obj = datetime.datetime.now()

    datestamp = DATESTAMP_TEMPLATE.format(dt=datestamp_obj)

    logger.info('Running CDDS archive for the following package:\nrequest_id: {request_id}\npackage: {package}\n'
                ''.format(package=request.common.package, request_id=request.data.model_workflow_id))
    mip_approved_variables = get_variables_to_process(request, mip_approved_variables_file, stream)
    mip_approved_variables = retrieve_file_paths(mip_approved_variables, request)

    mass_path_root = os.path.join(request.data.output_mass_root, request.data.output_mass_suffix)
    new_status = DATA_PUBLICATION_STATUS_DICT['EMBARGOED']
    mip_approved_variables = construct_mass_paths(
        request, mass_path_root, datestamp, new_status
    )

    # Clean up archive directory to avoid left empty directories
    archive_dir = construct_archive_dir_mass_path(mass_path_root, request)
    cleanup_archive_dir(archive_dir, mip_approved_variables, request.common.simulation)

    mip_approved_variables, invalid_variables = check_stored_status(mip_approved_variables, archive_dir)

    num_critical_issues_in_checks = len(invalid_variables)
    logger.info('Comparing datasets to data in MASS found {} critical issues'.format(num_critical_issues_in_checks))

    # Archive the 'output netCDF files' in MASS.
    archive_files(mip_approved_variables, request.common.simulation)

    return num_critical_issues_in_checks


def x_store_mip_output_data__mutmut_51(request: Request, stream: str, mip_approved_variables_file: str) -> int:
    """
    Archive the |output netCDF files| in MASS.

    :param request: Request object containing information to store netCDF files
    :type request: Request
    :param stream: The |Stream identifier| of the |MIP output variables| to be processed.
        If none, all variables will be processed.
    :type stream: str
    :param mip_approved_variables_file: The path to approved variables file output by CDDS quality control.
    :type mip_approved_variables_file: str
    :return: Number of critical issues
    :rtype: int
    """
    # Retrieve the logger.
    logger = logging.getLogger(__name__)

    # Read the request information.

    if request.data.data_version:
        try:
            datestamp_obj = datetime.datetime.strptime(request.data.data_version, DATESTAMP_PARSER_STR)
        except ValueError:
            raise RuntimeError('Invalid data version timestamp supplied.')
    else:
        datestamp_obj = datetime.datetime.now()

    datestamp = DATESTAMP_TEMPLATE.format(dt=datestamp_obj)

    logger.info('Running CDDS archive for the following package:\nrequest_id: {request_id}\npackage: {package}\n'
                ''.format(package=request.common.package, request_id=request.data.model_workflow_id))
    mip_approved_variables = get_variables_to_process(request, mip_approved_variables_file, stream)
    mip_approved_variables = retrieve_file_paths(mip_approved_variables, request)

    mass_path_root = os.path.join(request.data.output_mass_root, request.data.output_mass_suffix)
    new_status = DATA_PUBLICATION_STATUS_DICT['EMBARGOED']
    mip_approved_variables = construct_mass_paths(
        mip_approved_variables, mass_path_root, datestamp, new_status
    )

    # Clean up archive directory to avoid left empty directories
    archive_dir = construct_archive_dir_mass_path(mass_path_root, request)
    cleanup_archive_dir(archive_dir, mip_approved_variables, request.common.simulation)

    mip_approved_variables, invalid_variables = check_stored_status(mip_approved_variables, archive_dir)

    num_critical_issues_in_checks = len(invalid_variables)
    logger.info('Comparing datasets to data in MASS found {} critical issues'.format(num_critical_issues_in_checks))

    # Archive the 'output netCDF files' in MASS.
    archive_files(mip_approved_variables, request.common.simulation)

    return num_critical_issues_in_checks


def x_store_mip_output_data__mutmut_52(request: Request, stream: str, mip_approved_variables_file: str) -> int:
    """
    Archive the |output netCDF files| in MASS.

    :param request: Request object containing information to store netCDF files
    :type request: Request
    :param stream: The |Stream identifier| of the |MIP output variables| to be processed.
        If none, all variables will be processed.
    :type stream: str
    :param mip_approved_variables_file: The path to approved variables file output by CDDS quality control.
    :type mip_approved_variables_file: str
    :return: Number of critical issues
    :rtype: int
    """
    # Retrieve the logger.
    logger = logging.getLogger(__name__)

    # Read the request information.

    if request.data.data_version:
        try:
            datestamp_obj = datetime.datetime.strptime(request.data.data_version, DATESTAMP_PARSER_STR)
        except ValueError:
            raise RuntimeError('Invalid data version timestamp supplied.')
    else:
        datestamp_obj = datetime.datetime.now()

    datestamp = DATESTAMP_TEMPLATE.format(dt=datestamp_obj)

    logger.info('Running CDDS archive for the following package:\nrequest_id: {request_id}\npackage: {package}\n'
                ''.format(package=request.common.package, request_id=request.data.model_workflow_id))
    mip_approved_variables = get_variables_to_process(request, mip_approved_variables_file, stream)
    mip_approved_variables = retrieve_file_paths(mip_approved_variables, request)

    mass_path_root = os.path.join(request.data.output_mass_root, request.data.output_mass_suffix)
    new_status = DATA_PUBLICATION_STATUS_DICT['EMBARGOED']
    mip_approved_variables = construct_mass_paths(
        mip_approved_variables, request, datestamp, new_status
    )

    # Clean up archive directory to avoid left empty directories
    archive_dir = construct_archive_dir_mass_path(mass_path_root, request)
    cleanup_archive_dir(archive_dir, mip_approved_variables, request.common.simulation)

    mip_approved_variables, invalid_variables = check_stored_status(mip_approved_variables, archive_dir)

    num_critical_issues_in_checks = len(invalid_variables)
    logger.info('Comparing datasets to data in MASS found {} critical issues'.format(num_critical_issues_in_checks))

    # Archive the 'output netCDF files' in MASS.
    archive_files(mip_approved_variables, request.common.simulation)

    return num_critical_issues_in_checks


def x_store_mip_output_data__mutmut_53(request: Request, stream: str, mip_approved_variables_file: str) -> int:
    """
    Archive the |output netCDF files| in MASS.

    :param request: Request object containing information to store netCDF files
    :type request: Request
    :param stream: The |Stream identifier| of the |MIP output variables| to be processed.
        If none, all variables will be processed.
    :type stream: str
    :param mip_approved_variables_file: The path to approved variables file output by CDDS quality control.
    :type mip_approved_variables_file: str
    :return: Number of critical issues
    :rtype: int
    """
    # Retrieve the logger.
    logger = logging.getLogger(__name__)

    # Read the request information.

    if request.data.data_version:
        try:
            datestamp_obj = datetime.datetime.strptime(request.data.data_version, DATESTAMP_PARSER_STR)
        except ValueError:
            raise RuntimeError('Invalid data version timestamp supplied.')
    else:
        datestamp_obj = datetime.datetime.now()

    datestamp = DATESTAMP_TEMPLATE.format(dt=datestamp_obj)

    logger.info('Running CDDS archive for the following package:\nrequest_id: {request_id}\npackage: {package}\n'
                ''.format(package=request.common.package, request_id=request.data.model_workflow_id))
    mip_approved_variables = get_variables_to_process(request, mip_approved_variables_file, stream)
    mip_approved_variables = retrieve_file_paths(mip_approved_variables, request)

    mass_path_root = os.path.join(request.data.output_mass_root, request.data.output_mass_suffix)
    new_status = DATA_PUBLICATION_STATUS_DICT['EMBARGOED']
    mip_approved_variables = construct_mass_paths(
        mip_approved_variables, request, mass_path_root, new_status
    )

    # Clean up archive directory to avoid left empty directories
    archive_dir = construct_archive_dir_mass_path(mass_path_root, request)
    cleanup_archive_dir(archive_dir, mip_approved_variables, request.common.simulation)

    mip_approved_variables, invalid_variables = check_stored_status(mip_approved_variables, archive_dir)

    num_critical_issues_in_checks = len(invalid_variables)
    logger.info('Comparing datasets to data in MASS found {} critical issues'.format(num_critical_issues_in_checks))

    # Archive the 'output netCDF files' in MASS.
    archive_files(mip_approved_variables, request.common.simulation)

    return num_critical_issues_in_checks


def x_store_mip_output_data__mutmut_54(request: Request, stream: str, mip_approved_variables_file: str) -> int:
    """
    Archive the |output netCDF files| in MASS.

    :param request: Request object containing information to store netCDF files
    :type request: Request
    :param stream: The |Stream identifier| of the |MIP output variables| to be processed.
        If none, all variables will be processed.
    :type stream: str
    :param mip_approved_variables_file: The path to approved variables file output by CDDS quality control.
    :type mip_approved_variables_file: str
    :return: Number of critical issues
    :rtype: int
    """
    # Retrieve the logger.
    logger = logging.getLogger(__name__)

    # Read the request information.

    if request.data.data_version:
        try:
            datestamp_obj = datetime.datetime.strptime(request.data.data_version, DATESTAMP_PARSER_STR)
        except ValueError:
            raise RuntimeError('Invalid data version timestamp supplied.')
    else:
        datestamp_obj = datetime.datetime.now()

    datestamp = DATESTAMP_TEMPLATE.format(dt=datestamp_obj)

    logger.info('Running CDDS archive for the following package:\nrequest_id: {request_id}\npackage: {package}\n'
                ''.format(package=request.common.package, request_id=request.data.model_workflow_id))
    mip_approved_variables = get_variables_to_process(request, mip_approved_variables_file, stream)
    mip_approved_variables = retrieve_file_paths(mip_approved_variables, request)

    mass_path_root = os.path.join(request.data.output_mass_root, request.data.output_mass_suffix)
    new_status = DATA_PUBLICATION_STATUS_DICT['EMBARGOED']
    mip_approved_variables = construct_mass_paths(
        mip_approved_variables, request, mass_path_root, datestamp, )

    # Clean up archive directory to avoid left empty directories
    archive_dir = construct_archive_dir_mass_path(mass_path_root, request)
    cleanup_archive_dir(archive_dir, mip_approved_variables, request.common.simulation)

    mip_approved_variables, invalid_variables = check_stored_status(mip_approved_variables, archive_dir)

    num_critical_issues_in_checks = len(invalid_variables)
    logger.info('Comparing datasets to data in MASS found {} critical issues'.format(num_critical_issues_in_checks))

    # Archive the 'output netCDF files' in MASS.
    archive_files(mip_approved_variables, request.common.simulation)

    return num_critical_issues_in_checks


def x_store_mip_output_data__mutmut_55(request: Request, stream: str, mip_approved_variables_file: str) -> int:
    """
    Archive the |output netCDF files| in MASS.

    :param request: Request object containing information to store netCDF files
    :type request: Request
    :param stream: The |Stream identifier| of the |MIP output variables| to be processed.
        If none, all variables will be processed.
    :type stream: str
    :param mip_approved_variables_file: The path to approved variables file output by CDDS quality control.
    :type mip_approved_variables_file: str
    :return: Number of critical issues
    :rtype: int
    """
    # Retrieve the logger.
    logger = logging.getLogger(__name__)

    # Read the request information.

    if request.data.data_version:
        try:
            datestamp_obj = datetime.datetime.strptime(request.data.data_version, DATESTAMP_PARSER_STR)
        except ValueError:
            raise RuntimeError('Invalid data version timestamp supplied.')
    else:
        datestamp_obj = datetime.datetime.now()

    datestamp = DATESTAMP_TEMPLATE.format(dt=datestamp_obj)

    logger.info('Running CDDS archive for the following package:\nrequest_id: {request_id}\npackage: {package}\n'
                ''.format(package=request.common.package, request_id=request.data.model_workflow_id))
    mip_approved_variables = get_variables_to_process(request, mip_approved_variables_file, stream)
    mip_approved_variables = retrieve_file_paths(mip_approved_variables, request)

    mass_path_root = os.path.join(request.data.output_mass_root, request.data.output_mass_suffix)
    new_status = DATA_PUBLICATION_STATUS_DICT['EMBARGOED']
    mip_approved_variables = construct_mass_paths(
        mip_approved_variables, request, mass_path_root, datestamp, new_status
    )

    # Clean up archive directory to avoid left empty directories
    archive_dir = None
    cleanup_archive_dir(archive_dir, mip_approved_variables, request.common.simulation)

    mip_approved_variables, invalid_variables = check_stored_status(mip_approved_variables, archive_dir)

    num_critical_issues_in_checks = len(invalid_variables)
    logger.info('Comparing datasets to data in MASS found {} critical issues'.format(num_critical_issues_in_checks))

    # Archive the 'output netCDF files' in MASS.
    archive_files(mip_approved_variables, request.common.simulation)

    return num_critical_issues_in_checks


def x_store_mip_output_data__mutmut_56(request: Request, stream: str, mip_approved_variables_file: str) -> int:
    """
    Archive the |output netCDF files| in MASS.

    :param request: Request object containing information to store netCDF files
    :type request: Request
    :param stream: The |Stream identifier| of the |MIP output variables| to be processed.
        If none, all variables will be processed.
    :type stream: str
    :param mip_approved_variables_file: The path to approved variables file output by CDDS quality control.
    :type mip_approved_variables_file: str
    :return: Number of critical issues
    :rtype: int
    """
    # Retrieve the logger.
    logger = logging.getLogger(__name__)

    # Read the request information.

    if request.data.data_version:
        try:
            datestamp_obj = datetime.datetime.strptime(request.data.data_version, DATESTAMP_PARSER_STR)
        except ValueError:
            raise RuntimeError('Invalid data version timestamp supplied.')
    else:
        datestamp_obj = datetime.datetime.now()

    datestamp = DATESTAMP_TEMPLATE.format(dt=datestamp_obj)

    logger.info('Running CDDS archive for the following package:\nrequest_id: {request_id}\npackage: {package}\n'
                ''.format(package=request.common.package, request_id=request.data.model_workflow_id))
    mip_approved_variables = get_variables_to_process(request, mip_approved_variables_file, stream)
    mip_approved_variables = retrieve_file_paths(mip_approved_variables, request)

    mass_path_root = os.path.join(request.data.output_mass_root, request.data.output_mass_suffix)
    new_status = DATA_PUBLICATION_STATUS_DICT['EMBARGOED']
    mip_approved_variables = construct_mass_paths(
        mip_approved_variables, request, mass_path_root, datestamp, new_status
    )

    # Clean up archive directory to avoid left empty directories
    archive_dir = construct_archive_dir_mass_path(None, request)
    cleanup_archive_dir(archive_dir, mip_approved_variables, request.common.simulation)

    mip_approved_variables, invalid_variables = check_stored_status(mip_approved_variables, archive_dir)

    num_critical_issues_in_checks = len(invalid_variables)
    logger.info('Comparing datasets to data in MASS found {} critical issues'.format(num_critical_issues_in_checks))

    # Archive the 'output netCDF files' in MASS.
    archive_files(mip_approved_variables, request.common.simulation)

    return num_critical_issues_in_checks


def x_store_mip_output_data__mutmut_57(request: Request, stream: str, mip_approved_variables_file: str) -> int:
    """
    Archive the |output netCDF files| in MASS.

    :param request: Request object containing information to store netCDF files
    :type request: Request
    :param stream: The |Stream identifier| of the |MIP output variables| to be processed.
        If none, all variables will be processed.
    :type stream: str
    :param mip_approved_variables_file: The path to approved variables file output by CDDS quality control.
    :type mip_approved_variables_file: str
    :return: Number of critical issues
    :rtype: int
    """
    # Retrieve the logger.
    logger = logging.getLogger(__name__)

    # Read the request information.

    if request.data.data_version:
        try:
            datestamp_obj = datetime.datetime.strptime(request.data.data_version, DATESTAMP_PARSER_STR)
        except ValueError:
            raise RuntimeError('Invalid data version timestamp supplied.')
    else:
        datestamp_obj = datetime.datetime.now()

    datestamp = DATESTAMP_TEMPLATE.format(dt=datestamp_obj)

    logger.info('Running CDDS archive for the following package:\nrequest_id: {request_id}\npackage: {package}\n'
                ''.format(package=request.common.package, request_id=request.data.model_workflow_id))
    mip_approved_variables = get_variables_to_process(request, mip_approved_variables_file, stream)
    mip_approved_variables = retrieve_file_paths(mip_approved_variables, request)

    mass_path_root = os.path.join(request.data.output_mass_root, request.data.output_mass_suffix)
    new_status = DATA_PUBLICATION_STATUS_DICT['EMBARGOED']
    mip_approved_variables = construct_mass_paths(
        mip_approved_variables, request, mass_path_root, datestamp, new_status
    )

    # Clean up archive directory to avoid left empty directories
    archive_dir = construct_archive_dir_mass_path(mass_path_root, None)
    cleanup_archive_dir(archive_dir, mip_approved_variables, request.common.simulation)

    mip_approved_variables, invalid_variables = check_stored_status(mip_approved_variables, archive_dir)

    num_critical_issues_in_checks = len(invalid_variables)
    logger.info('Comparing datasets to data in MASS found {} critical issues'.format(num_critical_issues_in_checks))

    # Archive the 'output netCDF files' in MASS.
    archive_files(mip_approved_variables, request.common.simulation)

    return num_critical_issues_in_checks


def x_store_mip_output_data__mutmut_58(request: Request, stream: str, mip_approved_variables_file: str) -> int:
    """
    Archive the |output netCDF files| in MASS.

    :param request: Request object containing information to store netCDF files
    :type request: Request
    :param stream: The |Stream identifier| of the |MIP output variables| to be processed.
        If none, all variables will be processed.
    :type stream: str
    :param mip_approved_variables_file: The path to approved variables file output by CDDS quality control.
    :type mip_approved_variables_file: str
    :return: Number of critical issues
    :rtype: int
    """
    # Retrieve the logger.
    logger = logging.getLogger(__name__)

    # Read the request information.

    if request.data.data_version:
        try:
            datestamp_obj = datetime.datetime.strptime(request.data.data_version, DATESTAMP_PARSER_STR)
        except ValueError:
            raise RuntimeError('Invalid data version timestamp supplied.')
    else:
        datestamp_obj = datetime.datetime.now()

    datestamp = DATESTAMP_TEMPLATE.format(dt=datestamp_obj)

    logger.info('Running CDDS archive for the following package:\nrequest_id: {request_id}\npackage: {package}\n'
                ''.format(package=request.common.package, request_id=request.data.model_workflow_id))
    mip_approved_variables = get_variables_to_process(request, mip_approved_variables_file, stream)
    mip_approved_variables = retrieve_file_paths(mip_approved_variables, request)

    mass_path_root = os.path.join(request.data.output_mass_root, request.data.output_mass_suffix)
    new_status = DATA_PUBLICATION_STATUS_DICT['EMBARGOED']
    mip_approved_variables = construct_mass_paths(
        mip_approved_variables, request, mass_path_root, datestamp, new_status
    )

    # Clean up archive directory to avoid left empty directories
    archive_dir = construct_archive_dir_mass_path(request)
    cleanup_archive_dir(archive_dir, mip_approved_variables, request.common.simulation)

    mip_approved_variables, invalid_variables = check_stored_status(mip_approved_variables, archive_dir)

    num_critical_issues_in_checks = len(invalid_variables)
    logger.info('Comparing datasets to data in MASS found {} critical issues'.format(num_critical_issues_in_checks))

    # Archive the 'output netCDF files' in MASS.
    archive_files(mip_approved_variables, request.common.simulation)

    return num_critical_issues_in_checks


def x_store_mip_output_data__mutmut_59(request: Request, stream: str, mip_approved_variables_file: str) -> int:
    """
    Archive the |output netCDF files| in MASS.

    :param request: Request object containing information to store netCDF files
    :type request: Request
    :param stream: The |Stream identifier| of the |MIP output variables| to be processed.
        If none, all variables will be processed.
    :type stream: str
    :param mip_approved_variables_file: The path to approved variables file output by CDDS quality control.
    :type mip_approved_variables_file: str
    :return: Number of critical issues
    :rtype: int
    """
    # Retrieve the logger.
    logger = logging.getLogger(__name__)

    # Read the request information.

    if request.data.data_version:
        try:
            datestamp_obj = datetime.datetime.strptime(request.data.data_version, DATESTAMP_PARSER_STR)
        except ValueError:
            raise RuntimeError('Invalid data version timestamp supplied.')
    else:
        datestamp_obj = datetime.datetime.now()

    datestamp = DATESTAMP_TEMPLATE.format(dt=datestamp_obj)

    logger.info('Running CDDS archive for the following package:\nrequest_id: {request_id}\npackage: {package}\n'
                ''.format(package=request.common.package, request_id=request.data.model_workflow_id))
    mip_approved_variables = get_variables_to_process(request, mip_approved_variables_file, stream)
    mip_approved_variables = retrieve_file_paths(mip_approved_variables, request)

    mass_path_root = os.path.join(request.data.output_mass_root, request.data.output_mass_suffix)
    new_status = DATA_PUBLICATION_STATUS_DICT['EMBARGOED']
    mip_approved_variables = construct_mass_paths(
        mip_approved_variables, request, mass_path_root, datestamp, new_status
    )

    # Clean up archive directory to avoid left empty directories
    archive_dir = construct_archive_dir_mass_path(mass_path_root, )
    cleanup_archive_dir(archive_dir, mip_approved_variables, request.common.simulation)

    mip_approved_variables, invalid_variables = check_stored_status(mip_approved_variables, archive_dir)

    num_critical_issues_in_checks = len(invalid_variables)
    logger.info('Comparing datasets to data in MASS found {} critical issues'.format(num_critical_issues_in_checks))

    # Archive the 'output netCDF files' in MASS.
    archive_files(mip_approved_variables, request.common.simulation)

    return num_critical_issues_in_checks


def x_store_mip_output_data__mutmut_60(request: Request, stream: str, mip_approved_variables_file: str) -> int:
    """
    Archive the |output netCDF files| in MASS.

    :param request: Request object containing information to store netCDF files
    :type request: Request
    :param stream: The |Stream identifier| of the |MIP output variables| to be processed.
        If none, all variables will be processed.
    :type stream: str
    :param mip_approved_variables_file: The path to approved variables file output by CDDS quality control.
    :type mip_approved_variables_file: str
    :return: Number of critical issues
    :rtype: int
    """
    # Retrieve the logger.
    logger = logging.getLogger(__name__)

    # Read the request information.

    if request.data.data_version:
        try:
            datestamp_obj = datetime.datetime.strptime(request.data.data_version, DATESTAMP_PARSER_STR)
        except ValueError:
            raise RuntimeError('Invalid data version timestamp supplied.')
    else:
        datestamp_obj = datetime.datetime.now()

    datestamp = DATESTAMP_TEMPLATE.format(dt=datestamp_obj)

    logger.info('Running CDDS archive for the following package:\nrequest_id: {request_id}\npackage: {package}\n'
                ''.format(package=request.common.package, request_id=request.data.model_workflow_id))
    mip_approved_variables = get_variables_to_process(request, mip_approved_variables_file, stream)
    mip_approved_variables = retrieve_file_paths(mip_approved_variables, request)

    mass_path_root = os.path.join(request.data.output_mass_root, request.data.output_mass_suffix)
    new_status = DATA_PUBLICATION_STATUS_DICT['EMBARGOED']
    mip_approved_variables = construct_mass_paths(
        mip_approved_variables, request, mass_path_root, datestamp, new_status
    )

    # Clean up archive directory to avoid left empty directories
    archive_dir = construct_archive_dir_mass_path(mass_path_root, request)
    cleanup_archive_dir(None, mip_approved_variables, request.common.simulation)

    mip_approved_variables, invalid_variables = check_stored_status(mip_approved_variables, archive_dir)

    num_critical_issues_in_checks = len(invalid_variables)
    logger.info('Comparing datasets to data in MASS found {} critical issues'.format(num_critical_issues_in_checks))

    # Archive the 'output netCDF files' in MASS.
    archive_files(mip_approved_variables, request.common.simulation)

    return num_critical_issues_in_checks


def x_store_mip_output_data__mutmut_61(request: Request, stream: str, mip_approved_variables_file: str) -> int:
    """
    Archive the |output netCDF files| in MASS.

    :param request: Request object containing information to store netCDF files
    :type request: Request
    :param stream: The |Stream identifier| of the |MIP output variables| to be processed.
        If none, all variables will be processed.
    :type stream: str
    :param mip_approved_variables_file: The path to approved variables file output by CDDS quality control.
    :type mip_approved_variables_file: str
    :return: Number of critical issues
    :rtype: int
    """
    # Retrieve the logger.
    logger = logging.getLogger(__name__)

    # Read the request information.

    if request.data.data_version:
        try:
            datestamp_obj = datetime.datetime.strptime(request.data.data_version, DATESTAMP_PARSER_STR)
        except ValueError:
            raise RuntimeError('Invalid data version timestamp supplied.')
    else:
        datestamp_obj = datetime.datetime.now()

    datestamp = DATESTAMP_TEMPLATE.format(dt=datestamp_obj)

    logger.info('Running CDDS archive for the following package:\nrequest_id: {request_id}\npackage: {package}\n'
                ''.format(package=request.common.package, request_id=request.data.model_workflow_id))
    mip_approved_variables = get_variables_to_process(request, mip_approved_variables_file, stream)
    mip_approved_variables = retrieve_file_paths(mip_approved_variables, request)

    mass_path_root = os.path.join(request.data.output_mass_root, request.data.output_mass_suffix)
    new_status = DATA_PUBLICATION_STATUS_DICT['EMBARGOED']
    mip_approved_variables = construct_mass_paths(
        mip_approved_variables, request, mass_path_root, datestamp, new_status
    )

    # Clean up archive directory to avoid left empty directories
    archive_dir = construct_archive_dir_mass_path(mass_path_root, request)
    cleanup_archive_dir(archive_dir, None, request.common.simulation)

    mip_approved_variables, invalid_variables = check_stored_status(mip_approved_variables, archive_dir)

    num_critical_issues_in_checks = len(invalid_variables)
    logger.info('Comparing datasets to data in MASS found {} critical issues'.format(num_critical_issues_in_checks))

    # Archive the 'output netCDF files' in MASS.
    archive_files(mip_approved_variables, request.common.simulation)

    return num_critical_issues_in_checks


def x_store_mip_output_data__mutmut_62(request: Request, stream: str, mip_approved_variables_file: str) -> int:
    """
    Archive the |output netCDF files| in MASS.

    :param request: Request object containing information to store netCDF files
    :type request: Request
    :param stream: The |Stream identifier| of the |MIP output variables| to be processed.
        If none, all variables will be processed.
    :type stream: str
    :param mip_approved_variables_file: The path to approved variables file output by CDDS quality control.
    :type mip_approved_variables_file: str
    :return: Number of critical issues
    :rtype: int
    """
    # Retrieve the logger.
    logger = logging.getLogger(__name__)

    # Read the request information.

    if request.data.data_version:
        try:
            datestamp_obj = datetime.datetime.strptime(request.data.data_version, DATESTAMP_PARSER_STR)
        except ValueError:
            raise RuntimeError('Invalid data version timestamp supplied.')
    else:
        datestamp_obj = datetime.datetime.now()

    datestamp = DATESTAMP_TEMPLATE.format(dt=datestamp_obj)

    logger.info('Running CDDS archive for the following package:\nrequest_id: {request_id}\npackage: {package}\n'
                ''.format(package=request.common.package, request_id=request.data.model_workflow_id))
    mip_approved_variables = get_variables_to_process(request, mip_approved_variables_file, stream)
    mip_approved_variables = retrieve_file_paths(mip_approved_variables, request)

    mass_path_root = os.path.join(request.data.output_mass_root, request.data.output_mass_suffix)
    new_status = DATA_PUBLICATION_STATUS_DICT['EMBARGOED']
    mip_approved_variables = construct_mass_paths(
        mip_approved_variables, request, mass_path_root, datestamp, new_status
    )

    # Clean up archive directory to avoid left empty directories
    archive_dir = construct_archive_dir_mass_path(mass_path_root, request)
    cleanup_archive_dir(archive_dir, mip_approved_variables, None)

    mip_approved_variables, invalid_variables = check_stored_status(mip_approved_variables, archive_dir)

    num_critical_issues_in_checks = len(invalid_variables)
    logger.info('Comparing datasets to data in MASS found {} critical issues'.format(num_critical_issues_in_checks))

    # Archive the 'output netCDF files' in MASS.
    archive_files(mip_approved_variables, request.common.simulation)

    return num_critical_issues_in_checks


def x_store_mip_output_data__mutmut_63(request: Request, stream: str, mip_approved_variables_file: str) -> int:
    """
    Archive the |output netCDF files| in MASS.

    :param request: Request object containing information to store netCDF files
    :type request: Request
    :param stream: The |Stream identifier| of the |MIP output variables| to be processed.
        If none, all variables will be processed.
    :type stream: str
    :param mip_approved_variables_file: The path to approved variables file output by CDDS quality control.
    :type mip_approved_variables_file: str
    :return: Number of critical issues
    :rtype: int
    """
    # Retrieve the logger.
    logger = logging.getLogger(__name__)

    # Read the request information.

    if request.data.data_version:
        try:
            datestamp_obj = datetime.datetime.strptime(request.data.data_version, DATESTAMP_PARSER_STR)
        except ValueError:
            raise RuntimeError('Invalid data version timestamp supplied.')
    else:
        datestamp_obj = datetime.datetime.now()

    datestamp = DATESTAMP_TEMPLATE.format(dt=datestamp_obj)

    logger.info('Running CDDS archive for the following package:\nrequest_id: {request_id}\npackage: {package}\n'
                ''.format(package=request.common.package, request_id=request.data.model_workflow_id))
    mip_approved_variables = get_variables_to_process(request, mip_approved_variables_file, stream)
    mip_approved_variables = retrieve_file_paths(mip_approved_variables, request)

    mass_path_root = os.path.join(request.data.output_mass_root, request.data.output_mass_suffix)
    new_status = DATA_PUBLICATION_STATUS_DICT['EMBARGOED']
    mip_approved_variables = construct_mass_paths(
        mip_approved_variables, request, mass_path_root, datestamp, new_status
    )

    # Clean up archive directory to avoid left empty directories
    archive_dir = construct_archive_dir_mass_path(mass_path_root, request)
    cleanup_archive_dir(mip_approved_variables, request.common.simulation)

    mip_approved_variables, invalid_variables = check_stored_status(mip_approved_variables, archive_dir)

    num_critical_issues_in_checks = len(invalid_variables)
    logger.info('Comparing datasets to data in MASS found {} critical issues'.format(num_critical_issues_in_checks))

    # Archive the 'output netCDF files' in MASS.
    archive_files(mip_approved_variables, request.common.simulation)

    return num_critical_issues_in_checks


def x_store_mip_output_data__mutmut_64(request: Request, stream: str, mip_approved_variables_file: str) -> int:
    """
    Archive the |output netCDF files| in MASS.

    :param request: Request object containing information to store netCDF files
    :type request: Request
    :param stream: The |Stream identifier| of the |MIP output variables| to be processed.
        If none, all variables will be processed.
    :type stream: str
    :param mip_approved_variables_file: The path to approved variables file output by CDDS quality control.
    :type mip_approved_variables_file: str
    :return: Number of critical issues
    :rtype: int
    """
    # Retrieve the logger.
    logger = logging.getLogger(__name__)

    # Read the request information.

    if request.data.data_version:
        try:
            datestamp_obj = datetime.datetime.strptime(request.data.data_version, DATESTAMP_PARSER_STR)
        except ValueError:
            raise RuntimeError('Invalid data version timestamp supplied.')
    else:
        datestamp_obj = datetime.datetime.now()

    datestamp = DATESTAMP_TEMPLATE.format(dt=datestamp_obj)

    logger.info('Running CDDS archive for the following package:\nrequest_id: {request_id}\npackage: {package}\n'
                ''.format(package=request.common.package, request_id=request.data.model_workflow_id))
    mip_approved_variables = get_variables_to_process(request, mip_approved_variables_file, stream)
    mip_approved_variables = retrieve_file_paths(mip_approved_variables, request)

    mass_path_root = os.path.join(request.data.output_mass_root, request.data.output_mass_suffix)
    new_status = DATA_PUBLICATION_STATUS_DICT['EMBARGOED']
    mip_approved_variables = construct_mass_paths(
        mip_approved_variables, request, mass_path_root, datestamp, new_status
    )

    # Clean up archive directory to avoid left empty directories
    archive_dir = construct_archive_dir_mass_path(mass_path_root, request)
    cleanup_archive_dir(archive_dir, request.common.simulation)

    mip_approved_variables, invalid_variables = check_stored_status(mip_approved_variables, archive_dir)

    num_critical_issues_in_checks = len(invalid_variables)
    logger.info('Comparing datasets to data in MASS found {} critical issues'.format(num_critical_issues_in_checks))

    # Archive the 'output netCDF files' in MASS.
    archive_files(mip_approved_variables, request.common.simulation)

    return num_critical_issues_in_checks


def x_store_mip_output_data__mutmut_65(request: Request, stream: str, mip_approved_variables_file: str) -> int:
    """
    Archive the |output netCDF files| in MASS.

    :param request: Request object containing information to store netCDF files
    :type request: Request
    :param stream: The |Stream identifier| of the |MIP output variables| to be processed.
        If none, all variables will be processed.
    :type stream: str
    :param mip_approved_variables_file: The path to approved variables file output by CDDS quality control.
    :type mip_approved_variables_file: str
    :return: Number of critical issues
    :rtype: int
    """
    # Retrieve the logger.
    logger = logging.getLogger(__name__)

    # Read the request information.

    if request.data.data_version:
        try:
            datestamp_obj = datetime.datetime.strptime(request.data.data_version, DATESTAMP_PARSER_STR)
        except ValueError:
            raise RuntimeError('Invalid data version timestamp supplied.')
    else:
        datestamp_obj = datetime.datetime.now()

    datestamp = DATESTAMP_TEMPLATE.format(dt=datestamp_obj)

    logger.info('Running CDDS archive for the following package:\nrequest_id: {request_id}\npackage: {package}\n'
                ''.format(package=request.common.package, request_id=request.data.model_workflow_id))
    mip_approved_variables = get_variables_to_process(request, mip_approved_variables_file, stream)
    mip_approved_variables = retrieve_file_paths(mip_approved_variables, request)

    mass_path_root = os.path.join(request.data.output_mass_root, request.data.output_mass_suffix)
    new_status = DATA_PUBLICATION_STATUS_DICT['EMBARGOED']
    mip_approved_variables = construct_mass_paths(
        mip_approved_variables, request, mass_path_root, datestamp, new_status
    )

    # Clean up archive directory to avoid left empty directories
    archive_dir = construct_archive_dir_mass_path(mass_path_root, request)
    cleanup_archive_dir(archive_dir, mip_approved_variables, )

    mip_approved_variables, invalid_variables = check_stored_status(mip_approved_variables, archive_dir)

    num_critical_issues_in_checks = len(invalid_variables)
    logger.info('Comparing datasets to data in MASS found {} critical issues'.format(num_critical_issues_in_checks))

    # Archive the 'output netCDF files' in MASS.
    archive_files(mip_approved_variables, request.common.simulation)

    return num_critical_issues_in_checks


def x_store_mip_output_data__mutmut_66(request: Request, stream: str, mip_approved_variables_file: str) -> int:
    """
    Archive the |output netCDF files| in MASS.

    :param request: Request object containing information to store netCDF files
    :type request: Request
    :param stream: The |Stream identifier| of the |MIP output variables| to be processed.
        If none, all variables will be processed.
    :type stream: str
    :param mip_approved_variables_file: The path to approved variables file output by CDDS quality control.
    :type mip_approved_variables_file: str
    :return: Number of critical issues
    :rtype: int
    """
    # Retrieve the logger.
    logger = logging.getLogger(__name__)

    # Read the request information.

    if request.data.data_version:
        try:
            datestamp_obj = datetime.datetime.strptime(request.data.data_version, DATESTAMP_PARSER_STR)
        except ValueError:
            raise RuntimeError('Invalid data version timestamp supplied.')
    else:
        datestamp_obj = datetime.datetime.now()

    datestamp = DATESTAMP_TEMPLATE.format(dt=datestamp_obj)

    logger.info('Running CDDS archive for the following package:\nrequest_id: {request_id}\npackage: {package}\n'
                ''.format(package=request.common.package, request_id=request.data.model_workflow_id))
    mip_approved_variables = get_variables_to_process(request, mip_approved_variables_file, stream)
    mip_approved_variables = retrieve_file_paths(mip_approved_variables, request)

    mass_path_root = os.path.join(request.data.output_mass_root, request.data.output_mass_suffix)
    new_status = DATA_PUBLICATION_STATUS_DICT['EMBARGOED']
    mip_approved_variables = construct_mass_paths(
        mip_approved_variables, request, mass_path_root, datestamp, new_status
    )

    # Clean up archive directory to avoid left empty directories
    archive_dir = construct_archive_dir_mass_path(mass_path_root, request)
    cleanup_archive_dir(archive_dir, mip_approved_variables, request.common.simulation)

    mip_approved_variables, invalid_variables = None

    num_critical_issues_in_checks = len(invalid_variables)
    logger.info('Comparing datasets to data in MASS found {} critical issues'.format(num_critical_issues_in_checks))

    # Archive the 'output netCDF files' in MASS.
    archive_files(mip_approved_variables, request.common.simulation)

    return num_critical_issues_in_checks


def x_store_mip_output_data__mutmut_67(request: Request, stream: str, mip_approved_variables_file: str) -> int:
    """
    Archive the |output netCDF files| in MASS.

    :param request: Request object containing information to store netCDF files
    :type request: Request
    :param stream: The |Stream identifier| of the |MIP output variables| to be processed.
        If none, all variables will be processed.
    :type stream: str
    :param mip_approved_variables_file: The path to approved variables file output by CDDS quality control.
    :type mip_approved_variables_file: str
    :return: Number of critical issues
    :rtype: int
    """
    # Retrieve the logger.
    logger = logging.getLogger(__name__)

    # Read the request information.

    if request.data.data_version:
        try:
            datestamp_obj = datetime.datetime.strptime(request.data.data_version, DATESTAMP_PARSER_STR)
        except ValueError:
            raise RuntimeError('Invalid data version timestamp supplied.')
    else:
        datestamp_obj = datetime.datetime.now()

    datestamp = DATESTAMP_TEMPLATE.format(dt=datestamp_obj)

    logger.info('Running CDDS archive for the following package:\nrequest_id: {request_id}\npackage: {package}\n'
                ''.format(package=request.common.package, request_id=request.data.model_workflow_id))
    mip_approved_variables = get_variables_to_process(request, mip_approved_variables_file, stream)
    mip_approved_variables = retrieve_file_paths(mip_approved_variables, request)

    mass_path_root = os.path.join(request.data.output_mass_root, request.data.output_mass_suffix)
    new_status = DATA_PUBLICATION_STATUS_DICT['EMBARGOED']
    mip_approved_variables = construct_mass_paths(
        mip_approved_variables, request, mass_path_root, datestamp, new_status
    )

    # Clean up archive directory to avoid left empty directories
    archive_dir = construct_archive_dir_mass_path(mass_path_root, request)
    cleanup_archive_dir(archive_dir, mip_approved_variables, request.common.simulation)

    mip_approved_variables, invalid_variables = check_stored_status(None, archive_dir)

    num_critical_issues_in_checks = len(invalid_variables)
    logger.info('Comparing datasets to data in MASS found {} critical issues'.format(num_critical_issues_in_checks))

    # Archive the 'output netCDF files' in MASS.
    archive_files(mip_approved_variables, request.common.simulation)

    return num_critical_issues_in_checks


def x_store_mip_output_data__mutmut_68(request: Request, stream: str, mip_approved_variables_file: str) -> int:
    """
    Archive the |output netCDF files| in MASS.

    :param request: Request object containing information to store netCDF files
    :type request: Request
    :param stream: The |Stream identifier| of the |MIP output variables| to be processed.
        If none, all variables will be processed.
    :type stream: str
    :param mip_approved_variables_file: The path to approved variables file output by CDDS quality control.
    :type mip_approved_variables_file: str
    :return: Number of critical issues
    :rtype: int
    """
    # Retrieve the logger.
    logger = logging.getLogger(__name__)

    # Read the request information.

    if request.data.data_version:
        try:
            datestamp_obj = datetime.datetime.strptime(request.data.data_version, DATESTAMP_PARSER_STR)
        except ValueError:
            raise RuntimeError('Invalid data version timestamp supplied.')
    else:
        datestamp_obj = datetime.datetime.now()

    datestamp = DATESTAMP_TEMPLATE.format(dt=datestamp_obj)

    logger.info('Running CDDS archive for the following package:\nrequest_id: {request_id}\npackage: {package}\n'
                ''.format(package=request.common.package, request_id=request.data.model_workflow_id))
    mip_approved_variables = get_variables_to_process(request, mip_approved_variables_file, stream)
    mip_approved_variables = retrieve_file_paths(mip_approved_variables, request)

    mass_path_root = os.path.join(request.data.output_mass_root, request.data.output_mass_suffix)
    new_status = DATA_PUBLICATION_STATUS_DICT['EMBARGOED']
    mip_approved_variables = construct_mass_paths(
        mip_approved_variables, request, mass_path_root, datestamp, new_status
    )

    # Clean up archive directory to avoid left empty directories
    archive_dir = construct_archive_dir_mass_path(mass_path_root, request)
    cleanup_archive_dir(archive_dir, mip_approved_variables, request.common.simulation)

    mip_approved_variables, invalid_variables = check_stored_status(mip_approved_variables, None)

    num_critical_issues_in_checks = len(invalid_variables)
    logger.info('Comparing datasets to data in MASS found {} critical issues'.format(num_critical_issues_in_checks))

    # Archive the 'output netCDF files' in MASS.
    archive_files(mip_approved_variables, request.common.simulation)

    return num_critical_issues_in_checks


def x_store_mip_output_data__mutmut_69(request: Request, stream: str, mip_approved_variables_file: str) -> int:
    """
    Archive the |output netCDF files| in MASS.

    :param request: Request object containing information to store netCDF files
    :type request: Request
    :param stream: The |Stream identifier| of the |MIP output variables| to be processed.
        If none, all variables will be processed.
    :type stream: str
    :param mip_approved_variables_file: The path to approved variables file output by CDDS quality control.
    :type mip_approved_variables_file: str
    :return: Number of critical issues
    :rtype: int
    """
    # Retrieve the logger.
    logger = logging.getLogger(__name__)

    # Read the request information.

    if request.data.data_version:
        try:
            datestamp_obj = datetime.datetime.strptime(request.data.data_version, DATESTAMP_PARSER_STR)
        except ValueError:
            raise RuntimeError('Invalid data version timestamp supplied.')
    else:
        datestamp_obj = datetime.datetime.now()

    datestamp = DATESTAMP_TEMPLATE.format(dt=datestamp_obj)

    logger.info('Running CDDS archive for the following package:\nrequest_id: {request_id}\npackage: {package}\n'
                ''.format(package=request.common.package, request_id=request.data.model_workflow_id))
    mip_approved_variables = get_variables_to_process(request, mip_approved_variables_file, stream)
    mip_approved_variables = retrieve_file_paths(mip_approved_variables, request)

    mass_path_root = os.path.join(request.data.output_mass_root, request.data.output_mass_suffix)
    new_status = DATA_PUBLICATION_STATUS_DICT['EMBARGOED']
    mip_approved_variables = construct_mass_paths(
        mip_approved_variables, request, mass_path_root, datestamp, new_status
    )

    # Clean up archive directory to avoid left empty directories
    archive_dir = construct_archive_dir_mass_path(mass_path_root, request)
    cleanup_archive_dir(archive_dir, mip_approved_variables, request.common.simulation)

    mip_approved_variables, invalid_variables = check_stored_status(archive_dir)

    num_critical_issues_in_checks = len(invalid_variables)
    logger.info('Comparing datasets to data in MASS found {} critical issues'.format(num_critical_issues_in_checks))

    # Archive the 'output netCDF files' in MASS.
    archive_files(mip_approved_variables, request.common.simulation)

    return num_critical_issues_in_checks


def x_store_mip_output_data__mutmut_70(request: Request, stream: str, mip_approved_variables_file: str) -> int:
    """
    Archive the |output netCDF files| in MASS.

    :param request: Request object containing information to store netCDF files
    :type request: Request
    :param stream: The |Stream identifier| of the |MIP output variables| to be processed.
        If none, all variables will be processed.
    :type stream: str
    :param mip_approved_variables_file: The path to approved variables file output by CDDS quality control.
    :type mip_approved_variables_file: str
    :return: Number of critical issues
    :rtype: int
    """
    # Retrieve the logger.
    logger = logging.getLogger(__name__)

    # Read the request information.

    if request.data.data_version:
        try:
            datestamp_obj = datetime.datetime.strptime(request.data.data_version, DATESTAMP_PARSER_STR)
        except ValueError:
            raise RuntimeError('Invalid data version timestamp supplied.')
    else:
        datestamp_obj = datetime.datetime.now()

    datestamp = DATESTAMP_TEMPLATE.format(dt=datestamp_obj)

    logger.info('Running CDDS archive for the following package:\nrequest_id: {request_id}\npackage: {package}\n'
                ''.format(package=request.common.package, request_id=request.data.model_workflow_id))
    mip_approved_variables = get_variables_to_process(request, mip_approved_variables_file, stream)
    mip_approved_variables = retrieve_file_paths(mip_approved_variables, request)

    mass_path_root = os.path.join(request.data.output_mass_root, request.data.output_mass_suffix)
    new_status = DATA_PUBLICATION_STATUS_DICT['EMBARGOED']
    mip_approved_variables = construct_mass_paths(
        mip_approved_variables, request, mass_path_root, datestamp, new_status
    )

    # Clean up archive directory to avoid left empty directories
    archive_dir = construct_archive_dir_mass_path(mass_path_root, request)
    cleanup_archive_dir(archive_dir, mip_approved_variables, request.common.simulation)

    mip_approved_variables, invalid_variables = check_stored_status(mip_approved_variables, )

    num_critical_issues_in_checks = len(invalid_variables)
    logger.info('Comparing datasets to data in MASS found {} critical issues'.format(num_critical_issues_in_checks))

    # Archive the 'output netCDF files' in MASS.
    archive_files(mip_approved_variables, request.common.simulation)

    return num_critical_issues_in_checks


def x_store_mip_output_data__mutmut_71(request: Request, stream: str, mip_approved_variables_file: str) -> int:
    """
    Archive the |output netCDF files| in MASS.

    :param request: Request object containing information to store netCDF files
    :type request: Request
    :param stream: The |Stream identifier| of the |MIP output variables| to be processed.
        If none, all variables will be processed.
    :type stream: str
    :param mip_approved_variables_file: The path to approved variables file output by CDDS quality control.
    :type mip_approved_variables_file: str
    :return: Number of critical issues
    :rtype: int
    """
    # Retrieve the logger.
    logger = logging.getLogger(__name__)

    # Read the request information.

    if request.data.data_version:
        try:
            datestamp_obj = datetime.datetime.strptime(request.data.data_version, DATESTAMP_PARSER_STR)
        except ValueError:
            raise RuntimeError('Invalid data version timestamp supplied.')
    else:
        datestamp_obj = datetime.datetime.now()

    datestamp = DATESTAMP_TEMPLATE.format(dt=datestamp_obj)

    logger.info('Running CDDS archive for the following package:\nrequest_id: {request_id}\npackage: {package}\n'
                ''.format(package=request.common.package, request_id=request.data.model_workflow_id))
    mip_approved_variables = get_variables_to_process(request, mip_approved_variables_file, stream)
    mip_approved_variables = retrieve_file_paths(mip_approved_variables, request)

    mass_path_root = os.path.join(request.data.output_mass_root, request.data.output_mass_suffix)
    new_status = DATA_PUBLICATION_STATUS_DICT['EMBARGOED']
    mip_approved_variables = construct_mass_paths(
        mip_approved_variables, request, mass_path_root, datestamp, new_status
    )

    # Clean up archive directory to avoid left empty directories
    archive_dir = construct_archive_dir_mass_path(mass_path_root, request)
    cleanup_archive_dir(archive_dir, mip_approved_variables, request.common.simulation)

    mip_approved_variables, invalid_variables = check_stored_status(mip_approved_variables, archive_dir)

    num_critical_issues_in_checks = None
    logger.info('Comparing datasets to data in MASS found {} critical issues'.format(num_critical_issues_in_checks))

    # Archive the 'output netCDF files' in MASS.
    archive_files(mip_approved_variables, request.common.simulation)

    return num_critical_issues_in_checks


def x_store_mip_output_data__mutmut_72(request: Request, stream: str, mip_approved_variables_file: str) -> int:
    """
    Archive the |output netCDF files| in MASS.

    :param request: Request object containing information to store netCDF files
    :type request: Request
    :param stream: The |Stream identifier| of the |MIP output variables| to be processed.
        If none, all variables will be processed.
    :type stream: str
    :param mip_approved_variables_file: The path to approved variables file output by CDDS quality control.
    :type mip_approved_variables_file: str
    :return: Number of critical issues
    :rtype: int
    """
    # Retrieve the logger.
    logger = logging.getLogger(__name__)

    # Read the request information.

    if request.data.data_version:
        try:
            datestamp_obj = datetime.datetime.strptime(request.data.data_version, DATESTAMP_PARSER_STR)
        except ValueError:
            raise RuntimeError('Invalid data version timestamp supplied.')
    else:
        datestamp_obj = datetime.datetime.now()

    datestamp = DATESTAMP_TEMPLATE.format(dt=datestamp_obj)

    logger.info('Running CDDS archive for the following package:\nrequest_id: {request_id}\npackage: {package}\n'
                ''.format(package=request.common.package, request_id=request.data.model_workflow_id))
    mip_approved_variables = get_variables_to_process(request, mip_approved_variables_file, stream)
    mip_approved_variables = retrieve_file_paths(mip_approved_variables, request)

    mass_path_root = os.path.join(request.data.output_mass_root, request.data.output_mass_suffix)
    new_status = DATA_PUBLICATION_STATUS_DICT['EMBARGOED']
    mip_approved_variables = construct_mass_paths(
        mip_approved_variables, request, mass_path_root, datestamp, new_status
    )

    # Clean up archive directory to avoid left empty directories
    archive_dir = construct_archive_dir_mass_path(mass_path_root, request)
    cleanup_archive_dir(archive_dir, mip_approved_variables, request.common.simulation)

    mip_approved_variables, invalid_variables = check_stored_status(mip_approved_variables, archive_dir)

    num_critical_issues_in_checks = len(invalid_variables)
    logger.info(None)

    # Archive the 'output netCDF files' in MASS.
    archive_files(mip_approved_variables, request.common.simulation)

    return num_critical_issues_in_checks


def x_store_mip_output_data__mutmut_73(request: Request, stream: str, mip_approved_variables_file: str) -> int:
    """
    Archive the |output netCDF files| in MASS.

    :param request: Request object containing information to store netCDF files
    :type request: Request
    :param stream: The |Stream identifier| of the |MIP output variables| to be processed.
        If none, all variables will be processed.
    :type stream: str
    :param mip_approved_variables_file: The path to approved variables file output by CDDS quality control.
    :type mip_approved_variables_file: str
    :return: Number of critical issues
    :rtype: int
    """
    # Retrieve the logger.
    logger = logging.getLogger(__name__)

    # Read the request information.

    if request.data.data_version:
        try:
            datestamp_obj = datetime.datetime.strptime(request.data.data_version, DATESTAMP_PARSER_STR)
        except ValueError:
            raise RuntimeError('Invalid data version timestamp supplied.')
    else:
        datestamp_obj = datetime.datetime.now()

    datestamp = DATESTAMP_TEMPLATE.format(dt=datestamp_obj)

    logger.info('Running CDDS archive for the following package:\nrequest_id: {request_id}\npackage: {package}\n'
                ''.format(package=request.common.package, request_id=request.data.model_workflow_id))
    mip_approved_variables = get_variables_to_process(request, mip_approved_variables_file, stream)
    mip_approved_variables = retrieve_file_paths(mip_approved_variables, request)

    mass_path_root = os.path.join(request.data.output_mass_root, request.data.output_mass_suffix)
    new_status = DATA_PUBLICATION_STATUS_DICT['EMBARGOED']
    mip_approved_variables = construct_mass_paths(
        mip_approved_variables, request, mass_path_root, datestamp, new_status
    )

    # Clean up archive directory to avoid left empty directories
    archive_dir = construct_archive_dir_mass_path(mass_path_root, request)
    cleanup_archive_dir(archive_dir, mip_approved_variables, request.common.simulation)

    mip_approved_variables, invalid_variables = check_stored_status(mip_approved_variables, archive_dir)

    num_critical_issues_in_checks = len(invalid_variables)
    logger.info('Comparing datasets to data in MASS found {} critical issues'.format(None))

    # Archive the 'output netCDF files' in MASS.
    archive_files(mip_approved_variables, request.common.simulation)

    return num_critical_issues_in_checks


def x_store_mip_output_data__mutmut_74(request: Request, stream: str, mip_approved_variables_file: str) -> int:
    """
    Archive the |output netCDF files| in MASS.

    :param request: Request object containing information to store netCDF files
    :type request: Request
    :param stream: The |Stream identifier| of the |MIP output variables| to be processed.
        If none, all variables will be processed.
    :type stream: str
    :param mip_approved_variables_file: The path to approved variables file output by CDDS quality control.
    :type mip_approved_variables_file: str
    :return: Number of critical issues
    :rtype: int
    """
    # Retrieve the logger.
    logger = logging.getLogger(__name__)

    # Read the request information.

    if request.data.data_version:
        try:
            datestamp_obj = datetime.datetime.strptime(request.data.data_version, DATESTAMP_PARSER_STR)
        except ValueError:
            raise RuntimeError('Invalid data version timestamp supplied.')
    else:
        datestamp_obj = datetime.datetime.now()

    datestamp = DATESTAMP_TEMPLATE.format(dt=datestamp_obj)

    logger.info('Running CDDS archive for the following package:\nrequest_id: {request_id}\npackage: {package}\n'
                ''.format(package=request.common.package, request_id=request.data.model_workflow_id))
    mip_approved_variables = get_variables_to_process(request, mip_approved_variables_file, stream)
    mip_approved_variables = retrieve_file_paths(mip_approved_variables, request)

    mass_path_root = os.path.join(request.data.output_mass_root, request.data.output_mass_suffix)
    new_status = DATA_PUBLICATION_STATUS_DICT['EMBARGOED']
    mip_approved_variables = construct_mass_paths(
        mip_approved_variables, request, mass_path_root, datestamp, new_status
    )

    # Clean up archive directory to avoid left empty directories
    archive_dir = construct_archive_dir_mass_path(mass_path_root, request)
    cleanup_archive_dir(archive_dir, mip_approved_variables, request.common.simulation)

    mip_approved_variables, invalid_variables = check_stored_status(mip_approved_variables, archive_dir)

    num_critical_issues_in_checks = len(invalid_variables)
    logger.info('XXComparing datasets to data in MASS found {} critical issuesXX'.format(num_critical_issues_in_checks))

    # Archive the 'output netCDF files' in MASS.
    archive_files(mip_approved_variables, request.common.simulation)

    return num_critical_issues_in_checks


def x_store_mip_output_data__mutmut_75(request: Request, stream: str, mip_approved_variables_file: str) -> int:
    """
    Archive the |output netCDF files| in MASS.

    :param request: Request object containing information to store netCDF files
    :type request: Request
    :param stream: The |Stream identifier| of the |MIP output variables| to be processed.
        If none, all variables will be processed.
    :type stream: str
    :param mip_approved_variables_file: The path to approved variables file output by CDDS quality control.
    :type mip_approved_variables_file: str
    :return: Number of critical issues
    :rtype: int
    """
    # Retrieve the logger.
    logger = logging.getLogger(__name__)

    # Read the request information.

    if request.data.data_version:
        try:
            datestamp_obj = datetime.datetime.strptime(request.data.data_version, DATESTAMP_PARSER_STR)
        except ValueError:
            raise RuntimeError('Invalid data version timestamp supplied.')
    else:
        datestamp_obj = datetime.datetime.now()

    datestamp = DATESTAMP_TEMPLATE.format(dt=datestamp_obj)

    logger.info('Running CDDS archive for the following package:\nrequest_id: {request_id}\npackage: {package}\n'
                ''.format(package=request.common.package, request_id=request.data.model_workflow_id))
    mip_approved_variables = get_variables_to_process(request, mip_approved_variables_file, stream)
    mip_approved_variables = retrieve_file_paths(mip_approved_variables, request)

    mass_path_root = os.path.join(request.data.output_mass_root, request.data.output_mass_suffix)
    new_status = DATA_PUBLICATION_STATUS_DICT['EMBARGOED']
    mip_approved_variables = construct_mass_paths(
        mip_approved_variables, request, mass_path_root, datestamp, new_status
    )

    # Clean up archive directory to avoid left empty directories
    archive_dir = construct_archive_dir_mass_path(mass_path_root, request)
    cleanup_archive_dir(archive_dir, mip_approved_variables, request.common.simulation)

    mip_approved_variables, invalid_variables = check_stored_status(mip_approved_variables, archive_dir)

    num_critical_issues_in_checks = len(invalid_variables)
    logger.info('comparing datasets to data in mass found {} critical issues'.format(num_critical_issues_in_checks))

    # Archive the 'output netCDF files' in MASS.
    archive_files(mip_approved_variables, request.common.simulation)

    return num_critical_issues_in_checks


def x_store_mip_output_data__mutmut_76(request: Request, stream: str, mip_approved_variables_file: str) -> int:
    """
    Archive the |output netCDF files| in MASS.

    :param request: Request object containing information to store netCDF files
    :type request: Request
    :param stream: The |Stream identifier| of the |MIP output variables| to be processed.
        If none, all variables will be processed.
    :type stream: str
    :param mip_approved_variables_file: The path to approved variables file output by CDDS quality control.
    :type mip_approved_variables_file: str
    :return: Number of critical issues
    :rtype: int
    """
    # Retrieve the logger.
    logger = logging.getLogger(__name__)

    # Read the request information.

    if request.data.data_version:
        try:
            datestamp_obj = datetime.datetime.strptime(request.data.data_version, DATESTAMP_PARSER_STR)
        except ValueError:
            raise RuntimeError('Invalid data version timestamp supplied.')
    else:
        datestamp_obj = datetime.datetime.now()

    datestamp = DATESTAMP_TEMPLATE.format(dt=datestamp_obj)

    logger.info('Running CDDS archive for the following package:\nrequest_id: {request_id}\npackage: {package}\n'
                ''.format(package=request.common.package, request_id=request.data.model_workflow_id))
    mip_approved_variables = get_variables_to_process(request, mip_approved_variables_file, stream)
    mip_approved_variables = retrieve_file_paths(mip_approved_variables, request)

    mass_path_root = os.path.join(request.data.output_mass_root, request.data.output_mass_suffix)
    new_status = DATA_PUBLICATION_STATUS_DICT['EMBARGOED']
    mip_approved_variables = construct_mass_paths(
        mip_approved_variables, request, mass_path_root, datestamp, new_status
    )

    # Clean up archive directory to avoid left empty directories
    archive_dir = construct_archive_dir_mass_path(mass_path_root, request)
    cleanup_archive_dir(archive_dir, mip_approved_variables, request.common.simulation)

    mip_approved_variables, invalid_variables = check_stored_status(mip_approved_variables, archive_dir)

    num_critical_issues_in_checks = len(invalid_variables)
    logger.info('COMPARING DATASETS TO DATA IN MASS FOUND {} CRITICAL ISSUES'.format(num_critical_issues_in_checks))

    # Archive the 'output netCDF files' in MASS.
    archive_files(mip_approved_variables, request.common.simulation)

    return num_critical_issues_in_checks


def x_store_mip_output_data__mutmut_77(request: Request, stream: str, mip_approved_variables_file: str) -> int:
    """
    Archive the |output netCDF files| in MASS.

    :param request: Request object containing information to store netCDF files
    :type request: Request
    :param stream: The |Stream identifier| of the |MIP output variables| to be processed.
        If none, all variables will be processed.
    :type stream: str
    :param mip_approved_variables_file: The path to approved variables file output by CDDS quality control.
    :type mip_approved_variables_file: str
    :return: Number of critical issues
    :rtype: int
    """
    # Retrieve the logger.
    logger = logging.getLogger(__name__)

    # Read the request information.

    if request.data.data_version:
        try:
            datestamp_obj = datetime.datetime.strptime(request.data.data_version, DATESTAMP_PARSER_STR)
        except ValueError:
            raise RuntimeError('Invalid data version timestamp supplied.')
    else:
        datestamp_obj = datetime.datetime.now()

    datestamp = DATESTAMP_TEMPLATE.format(dt=datestamp_obj)

    logger.info('Running CDDS archive for the following package:\nrequest_id: {request_id}\npackage: {package}\n'
                ''.format(package=request.common.package, request_id=request.data.model_workflow_id))
    mip_approved_variables = get_variables_to_process(request, mip_approved_variables_file, stream)
    mip_approved_variables = retrieve_file_paths(mip_approved_variables, request)

    mass_path_root = os.path.join(request.data.output_mass_root, request.data.output_mass_suffix)
    new_status = DATA_PUBLICATION_STATUS_DICT['EMBARGOED']
    mip_approved_variables = construct_mass_paths(
        mip_approved_variables, request, mass_path_root, datestamp, new_status
    )

    # Clean up archive directory to avoid left empty directories
    archive_dir = construct_archive_dir_mass_path(mass_path_root, request)
    cleanup_archive_dir(archive_dir, mip_approved_variables, request.common.simulation)

    mip_approved_variables, invalid_variables = check_stored_status(mip_approved_variables, archive_dir)

    num_critical_issues_in_checks = len(invalid_variables)
    logger.info('Comparing datasets to data in MASS found {} critical issues'.format(num_critical_issues_in_checks))

    # Archive the 'output netCDF files' in MASS.
    archive_files(None, request.common.simulation)

    return num_critical_issues_in_checks


def x_store_mip_output_data__mutmut_78(request: Request, stream: str, mip_approved_variables_file: str) -> int:
    """
    Archive the |output netCDF files| in MASS.

    :param request: Request object containing information to store netCDF files
    :type request: Request
    :param stream: The |Stream identifier| of the |MIP output variables| to be processed.
        If none, all variables will be processed.
    :type stream: str
    :param mip_approved_variables_file: The path to approved variables file output by CDDS quality control.
    :type mip_approved_variables_file: str
    :return: Number of critical issues
    :rtype: int
    """
    # Retrieve the logger.
    logger = logging.getLogger(__name__)

    # Read the request information.

    if request.data.data_version:
        try:
            datestamp_obj = datetime.datetime.strptime(request.data.data_version, DATESTAMP_PARSER_STR)
        except ValueError:
            raise RuntimeError('Invalid data version timestamp supplied.')
    else:
        datestamp_obj = datetime.datetime.now()

    datestamp = DATESTAMP_TEMPLATE.format(dt=datestamp_obj)

    logger.info('Running CDDS archive for the following package:\nrequest_id: {request_id}\npackage: {package}\n'
                ''.format(package=request.common.package, request_id=request.data.model_workflow_id))
    mip_approved_variables = get_variables_to_process(request, mip_approved_variables_file, stream)
    mip_approved_variables = retrieve_file_paths(mip_approved_variables, request)

    mass_path_root = os.path.join(request.data.output_mass_root, request.data.output_mass_suffix)
    new_status = DATA_PUBLICATION_STATUS_DICT['EMBARGOED']
    mip_approved_variables = construct_mass_paths(
        mip_approved_variables, request, mass_path_root, datestamp, new_status
    )

    # Clean up archive directory to avoid left empty directories
    archive_dir = construct_archive_dir_mass_path(mass_path_root, request)
    cleanup_archive_dir(archive_dir, mip_approved_variables, request.common.simulation)

    mip_approved_variables, invalid_variables = check_stored_status(mip_approved_variables, archive_dir)

    num_critical_issues_in_checks = len(invalid_variables)
    logger.info('Comparing datasets to data in MASS found {} critical issues'.format(num_critical_issues_in_checks))

    # Archive the 'output netCDF files' in MASS.
    archive_files(mip_approved_variables, None)

    return num_critical_issues_in_checks


def x_store_mip_output_data__mutmut_79(request: Request, stream: str, mip_approved_variables_file: str) -> int:
    """
    Archive the |output netCDF files| in MASS.

    :param request: Request object containing information to store netCDF files
    :type request: Request
    :param stream: The |Stream identifier| of the |MIP output variables| to be processed.
        If none, all variables will be processed.
    :type stream: str
    :param mip_approved_variables_file: The path to approved variables file output by CDDS quality control.
    :type mip_approved_variables_file: str
    :return: Number of critical issues
    :rtype: int
    """
    # Retrieve the logger.
    logger = logging.getLogger(__name__)

    # Read the request information.

    if request.data.data_version:
        try:
            datestamp_obj = datetime.datetime.strptime(request.data.data_version, DATESTAMP_PARSER_STR)
        except ValueError:
            raise RuntimeError('Invalid data version timestamp supplied.')
    else:
        datestamp_obj = datetime.datetime.now()

    datestamp = DATESTAMP_TEMPLATE.format(dt=datestamp_obj)

    logger.info('Running CDDS archive for the following package:\nrequest_id: {request_id}\npackage: {package}\n'
                ''.format(package=request.common.package, request_id=request.data.model_workflow_id))
    mip_approved_variables = get_variables_to_process(request, mip_approved_variables_file, stream)
    mip_approved_variables = retrieve_file_paths(mip_approved_variables, request)

    mass_path_root = os.path.join(request.data.output_mass_root, request.data.output_mass_suffix)
    new_status = DATA_PUBLICATION_STATUS_DICT['EMBARGOED']
    mip_approved_variables = construct_mass_paths(
        mip_approved_variables, request, mass_path_root, datestamp, new_status
    )

    # Clean up archive directory to avoid left empty directories
    archive_dir = construct_archive_dir_mass_path(mass_path_root, request)
    cleanup_archive_dir(archive_dir, mip_approved_variables, request.common.simulation)

    mip_approved_variables, invalid_variables = check_stored_status(mip_approved_variables, archive_dir)

    num_critical_issues_in_checks = len(invalid_variables)
    logger.info('Comparing datasets to data in MASS found {} critical issues'.format(num_critical_issues_in_checks))

    # Archive the 'output netCDF files' in MASS.
    archive_files(request.common.simulation)

    return num_critical_issues_in_checks


def x_store_mip_output_data__mutmut_80(request: Request, stream: str, mip_approved_variables_file: str) -> int:
    """
    Archive the |output netCDF files| in MASS.

    :param request: Request object containing information to store netCDF files
    :type request: Request
    :param stream: The |Stream identifier| of the |MIP output variables| to be processed.
        If none, all variables will be processed.
    :type stream: str
    :param mip_approved_variables_file: The path to approved variables file output by CDDS quality control.
    :type mip_approved_variables_file: str
    :return: Number of critical issues
    :rtype: int
    """
    # Retrieve the logger.
    logger = logging.getLogger(__name__)

    # Read the request information.

    if request.data.data_version:
        try:
            datestamp_obj = datetime.datetime.strptime(request.data.data_version, DATESTAMP_PARSER_STR)
        except ValueError:
            raise RuntimeError('Invalid data version timestamp supplied.')
    else:
        datestamp_obj = datetime.datetime.now()

    datestamp = DATESTAMP_TEMPLATE.format(dt=datestamp_obj)

    logger.info('Running CDDS archive for the following package:\nrequest_id: {request_id}\npackage: {package}\n'
                ''.format(package=request.common.package, request_id=request.data.model_workflow_id))
    mip_approved_variables = get_variables_to_process(request, mip_approved_variables_file, stream)
    mip_approved_variables = retrieve_file_paths(mip_approved_variables, request)

    mass_path_root = os.path.join(request.data.output_mass_root, request.data.output_mass_suffix)
    new_status = DATA_PUBLICATION_STATUS_DICT['EMBARGOED']
    mip_approved_variables = construct_mass_paths(
        mip_approved_variables, request, mass_path_root, datestamp, new_status
    )

    # Clean up archive directory to avoid left empty directories
    archive_dir = construct_archive_dir_mass_path(mass_path_root, request)
    cleanup_archive_dir(archive_dir, mip_approved_variables, request.common.simulation)

    mip_approved_variables, invalid_variables = check_stored_status(mip_approved_variables, archive_dir)

    num_critical_issues_in_checks = len(invalid_variables)
    logger.info('Comparing datasets to data in MASS found {} critical issues'.format(num_critical_issues_in_checks))

    # Archive the 'output netCDF files' in MASS.
    archive_files(mip_approved_variables, )

    return num_critical_issues_in_checks

x_store_mip_output_data__mutmut_mutants : ClassVar[MutantDict] = {
'x_store_mip_output_data__mutmut_1': x_store_mip_output_data__mutmut_1, 
    'x_store_mip_output_data__mutmut_2': x_store_mip_output_data__mutmut_2, 
    'x_store_mip_output_data__mutmut_3': x_store_mip_output_data__mutmut_3, 
    'x_store_mip_output_data__mutmut_4': x_store_mip_output_data__mutmut_4, 
    'x_store_mip_output_data__mutmut_5': x_store_mip_output_data__mutmut_5, 
    'x_store_mip_output_data__mutmut_6': x_store_mip_output_data__mutmut_6, 
    'x_store_mip_output_data__mutmut_7': x_store_mip_output_data__mutmut_7, 
    'x_store_mip_output_data__mutmut_8': x_store_mip_output_data__mutmut_8, 
    'x_store_mip_output_data__mutmut_9': x_store_mip_output_data__mutmut_9, 
    'x_store_mip_output_data__mutmut_10': x_store_mip_output_data__mutmut_10, 
    'x_store_mip_output_data__mutmut_11': x_store_mip_output_data__mutmut_11, 
    'x_store_mip_output_data__mutmut_12': x_store_mip_output_data__mutmut_12, 
    'x_store_mip_output_data__mutmut_13': x_store_mip_output_data__mutmut_13, 
    'x_store_mip_output_data__mutmut_14': x_store_mip_output_data__mutmut_14, 
    'x_store_mip_output_data__mutmut_15': x_store_mip_output_data__mutmut_15, 
    'x_store_mip_output_data__mutmut_16': x_store_mip_output_data__mutmut_16, 
    'x_store_mip_output_data__mutmut_17': x_store_mip_output_data__mutmut_17, 
    'x_store_mip_output_data__mutmut_18': x_store_mip_output_data__mutmut_18, 
    'x_store_mip_output_data__mutmut_19': x_store_mip_output_data__mutmut_19, 
    'x_store_mip_output_data__mutmut_20': x_store_mip_output_data__mutmut_20, 
    'x_store_mip_output_data__mutmut_21': x_store_mip_output_data__mutmut_21, 
    'x_store_mip_output_data__mutmut_22': x_store_mip_output_data__mutmut_22, 
    'x_store_mip_output_data__mutmut_23': x_store_mip_output_data__mutmut_23, 
    'x_store_mip_output_data__mutmut_24': x_store_mip_output_data__mutmut_24, 
    'x_store_mip_output_data__mutmut_25': x_store_mip_output_data__mutmut_25, 
    'x_store_mip_output_data__mutmut_26': x_store_mip_output_data__mutmut_26, 
    'x_store_mip_output_data__mutmut_27': x_store_mip_output_data__mutmut_27, 
    'x_store_mip_output_data__mutmut_28': x_store_mip_output_data__mutmut_28, 
    'x_store_mip_output_data__mutmut_29': x_store_mip_output_data__mutmut_29, 
    'x_store_mip_output_data__mutmut_30': x_store_mip_output_data__mutmut_30, 
    'x_store_mip_output_data__mutmut_31': x_store_mip_output_data__mutmut_31, 
    'x_store_mip_output_data__mutmut_32': x_store_mip_output_data__mutmut_32, 
    'x_store_mip_output_data__mutmut_33': x_store_mip_output_data__mutmut_33, 
    'x_store_mip_output_data__mutmut_34': x_store_mip_output_data__mutmut_34, 
    'x_store_mip_output_data__mutmut_35': x_store_mip_output_data__mutmut_35, 
    'x_store_mip_output_data__mutmut_36': x_store_mip_output_data__mutmut_36, 
    'x_store_mip_output_data__mutmut_37': x_store_mip_output_data__mutmut_37, 
    'x_store_mip_output_data__mutmut_38': x_store_mip_output_data__mutmut_38, 
    'x_store_mip_output_data__mutmut_39': x_store_mip_output_data__mutmut_39, 
    'x_store_mip_output_data__mutmut_40': x_store_mip_output_data__mutmut_40, 
    'x_store_mip_output_data__mutmut_41': x_store_mip_output_data__mutmut_41, 
    'x_store_mip_output_data__mutmut_42': x_store_mip_output_data__mutmut_42, 
    'x_store_mip_output_data__mutmut_43': x_store_mip_output_data__mutmut_43, 
    'x_store_mip_output_data__mutmut_44': x_store_mip_output_data__mutmut_44, 
    'x_store_mip_output_data__mutmut_45': x_store_mip_output_data__mutmut_45, 
    'x_store_mip_output_data__mutmut_46': x_store_mip_output_data__mutmut_46, 
    'x_store_mip_output_data__mutmut_47': x_store_mip_output_data__mutmut_47, 
    'x_store_mip_output_data__mutmut_48': x_store_mip_output_data__mutmut_48, 
    'x_store_mip_output_data__mutmut_49': x_store_mip_output_data__mutmut_49, 
    'x_store_mip_output_data__mutmut_50': x_store_mip_output_data__mutmut_50, 
    'x_store_mip_output_data__mutmut_51': x_store_mip_output_data__mutmut_51, 
    'x_store_mip_output_data__mutmut_52': x_store_mip_output_data__mutmut_52, 
    'x_store_mip_output_data__mutmut_53': x_store_mip_output_data__mutmut_53, 
    'x_store_mip_output_data__mutmut_54': x_store_mip_output_data__mutmut_54, 
    'x_store_mip_output_data__mutmut_55': x_store_mip_output_data__mutmut_55, 
    'x_store_mip_output_data__mutmut_56': x_store_mip_output_data__mutmut_56, 
    'x_store_mip_output_data__mutmut_57': x_store_mip_output_data__mutmut_57, 
    'x_store_mip_output_data__mutmut_58': x_store_mip_output_data__mutmut_58, 
    'x_store_mip_output_data__mutmut_59': x_store_mip_output_data__mutmut_59, 
    'x_store_mip_output_data__mutmut_60': x_store_mip_output_data__mutmut_60, 
    'x_store_mip_output_data__mutmut_61': x_store_mip_output_data__mutmut_61, 
    'x_store_mip_output_data__mutmut_62': x_store_mip_output_data__mutmut_62, 
    'x_store_mip_output_data__mutmut_63': x_store_mip_output_data__mutmut_63, 
    'x_store_mip_output_data__mutmut_64': x_store_mip_output_data__mutmut_64, 
    'x_store_mip_output_data__mutmut_65': x_store_mip_output_data__mutmut_65, 
    'x_store_mip_output_data__mutmut_66': x_store_mip_output_data__mutmut_66, 
    'x_store_mip_output_data__mutmut_67': x_store_mip_output_data__mutmut_67, 
    'x_store_mip_output_data__mutmut_68': x_store_mip_output_data__mutmut_68, 
    'x_store_mip_output_data__mutmut_69': x_store_mip_output_data__mutmut_69, 
    'x_store_mip_output_data__mutmut_70': x_store_mip_output_data__mutmut_70, 
    'x_store_mip_output_data__mutmut_71': x_store_mip_output_data__mutmut_71, 
    'x_store_mip_output_data__mutmut_72': x_store_mip_output_data__mutmut_72, 
    'x_store_mip_output_data__mutmut_73': x_store_mip_output_data__mutmut_73, 
    'x_store_mip_output_data__mutmut_74': x_store_mip_output_data__mutmut_74, 
    'x_store_mip_output_data__mutmut_75': x_store_mip_output_data__mutmut_75, 
    'x_store_mip_output_data__mutmut_76': x_store_mip_output_data__mutmut_76, 
    'x_store_mip_output_data__mutmut_77': x_store_mip_output_data__mutmut_77, 
    'x_store_mip_output_data__mutmut_78': x_store_mip_output_data__mutmut_78, 
    'x_store_mip_output_data__mutmut_79': x_store_mip_output_data__mutmut_79, 
    'x_store_mip_output_data__mutmut_80': x_store_mip_output_data__mutmut_80
}

def store_mip_output_data(*args, **kwargs):
    result = _mutmut_trampoline(x_store_mip_output_data__mutmut_orig, x_store_mip_output_data__mutmut_mutants, args, kwargs)
    return result 

store_mip_output_data.__signature__ = _mutmut_signature(x_store_mip_output_data__mutmut_orig)
x_store_mip_output_data__mutmut_orig.__name__ = 'x_store_mip_output_data'


def x_get_variables_to_process__mutmut_orig(
        request: Request, mip_approved_variables_file: str, selected_stream: str) -> List[Dict[str, str]]:
    """
    Get a list of all |MIP output variables| to process. The function first looks for the |Requested variables list|,
    either on the path supplied or in the proc directory and gets a list of active variable. This is then compared to
    the list of approved variables if an approved variables file has been supplied. If a selected_stream_id is
    supplied, variables are then filtered by stream, so that only variables in the selected stream are included for
    processing.

    :param request: Request containing all information to get variables for processing
    :type request: Request
    :param mip_approved_variables_file: The path to approved variables file output by CDDS quality control.
    :type mip_approved_variables_file: str
    :param selected_stream: The |Stream identifier| of the |MIP output variables| to be processed.
        If none, all variables will be processed.
    :type selected_stream: str
    :return: A list of dictionaries, each dictionary containing all the information specific to one
        |MIP output variable| required to archive the relevant |output netCDF files|.
    :rtype: List[Dict[str, str]]
    """
    logger = logging.getLogger(__name__)
    active_list = get_active_variables(requested_variables_file(request))
    approved_list = get_approved_variables(request, mip_approved_variables_file, selected_stream)

    # merge the active and approved variables lists
    approved_tuples = [(variable['variable_id'], variable['mip_table_id']) for variable in approved_list]
    variables = []
    for variable in active_list:
        active_tuple = variable['variable_id'], variable['mip_table_id']
        if active_tuple in approved_tuples:
            approved_var_info = approved_list[approved_tuples.index(active_tuple)]
            variable.update(approved_var_info)
            variables += [variable]

    for variable_dict in variables:
        variable_dict.update(
            {'stream_id': variable_dict['stream'].split('/')[0]
             if '/' in variable_dict['stream'] else variable_dict['stream']}
        )

    if selected_stream:
        logger.info('Selecting variables to process from stream {ssid}.'.format(ssid=selected_stream))
        variables = [var_dict1 for var_dict1 in variables if var_dict1['stream_id'] == selected_stream]

    variable_str = '\n'.join('{mip_table_id}/{variable_id}'.format(**var) for var in variables)
    logger.debug('The following variables have been selected for archiving:\n {vars_str}'.format(vars_str=variable_str))
    return variables


def x_get_variables_to_process__mutmut_1(
        request: Request, mip_approved_variables_file: str, selected_stream: str) -> List[Dict[str, str]]:
    """
    Get a list of all |MIP output variables| to process. The function first looks for the |Requested variables list|,
    either on the path supplied or in the proc directory and gets a list of active variable. This is then compared to
    the list of approved variables if an approved variables file has been supplied. If a selected_stream_id is
    supplied, variables are then filtered by stream, so that only variables in the selected stream are included for
    processing.

    :param request: Request containing all information to get variables for processing
    :type request: Request
    :param mip_approved_variables_file: The path to approved variables file output by CDDS quality control.
    :type mip_approved_variables_file: str
    :param selected_stream: The |Stream identifier| of the |MIP output variables| to be processed.
        If none, all variables will be processed.
    :type selected_stream: str
    :return: A list of dictionaries, each dictionary containing all the information specific to one
        |MIP output variable| required to archive the relevant |output netCDF files|.
    :rtype: List[Dict[str, str]]
    """
    logger = None
    active_list = get_active_variables(requested_variables_file(request))
    approved_list = get_approved_variables(request, mip_approved_variables_file, selected_stream)

    # merge the active and approved variables lists
    approved_tuples = [(variable['variable_id'], variable['mip_table_id']) for variable in approved_list]
    variables = []
    for variable in active_list:
        active_tuple = variable['variable_id'], variable['mip_table_id']
        if active_tuple in approved_tuples:
            approved_var_info = approved_list[approved_tuples.index(active_tuple)]
            variable.update(approved_var_info)
            variables += [variable]

    for variable_dict in variables:
        variable_dict.update(
            {'stream_id': variable_dict['stream'].split('/')[0]
             if '/' in variable_dict['stream'] else variable_dict['stream']}
        )

    if selected_stream:
        logger.info('Selecting variables to process from stream {ssid}.'.format(ssid=selected_stream))
        variables = [var_dict1 for var_dict1 in variables if var_dict1['stream_id'] == selected_stream]

    variable_str = '\n'.join('{mip_table_id}/{variable_id}'.format(**var) for var in variables)
    logger.debug('The following variables have been selected for archiving:\n {vars_str}'.format(vars_str=variable_str))
    return variables


def x_get_variables_to_process__mutmut_2(
        request: Request, mip_approved_variables_file: str, selected_stream: str) -> List[Dict[str, str]]:
    """
    Get a list of all |MIP output variables| to process. The function first looks for the |Requested variables list|,
    either on the path supplied or in the proc directory and gets a list of active variable. This is then compared to
    the list of approved variables if an approved variables file has been supplied. If a selected_stream_id is
    supplied, variables are then filtered by stream, so that only variables in the selected stream are included for
    processing.

    :param request: Request containing all information to get variables for processing
    :type request: Request
    :param mip_approved_variables_file: The path to approved variables file output by CDDS quality control.
    :type mip_approved_variables_file: str
    :param selected_stream: The |Stream identifier| of the |MIP output variables| to be processed.
        If none, all variables will be processed.
    :type selected_stream: str
    :return: A list of dictionaries, each dictionary containing all the information specific to one
        |MIP output variable| required to archive the relevant |output netCDF files|.
    :rtype: List[Dict[str, str]]
    """
    logger = logging.getLogger(None)
    active_list = get_active_variables(requested_variables_file(request))
    approved_list = get_approved_variables(request, mip_approved_variables_file, selected_stream)

    # merge the active and approved variables lists
    approved_tuples = [(variable['variable_id'], variable['mip_table_id']) for variable in approved_list]
    variables = []
    for variable in active_list:
        active_tuple = variable['variable_id'], variable['mip_table_id']
        if active_tuple in approved_tuples:
            approved_var_info = approved_list[approved_tuples.index(active_tuple)]
            variable.update(approved_var_info)
            variables += [variable]

    for variable_dict in variables:
        variable_dict.update(
            {'stream_id': variable_dict['stream'].split('/')[0]
             if '/' in variable_dict['stream'] else variable_dict['stream']}
        )

    if selected_stream:
        logger.info('Selecting variables to process from stream {ssid}.'.format(ssid=selected_stream))
        variables = [var_dict1 for var_dict1 in variables if var_dict1['stream_id'] == selected_stream]

    variable_str = '\n'.join('{mip_table_id}/{variable_id}'.format(**var) for var in variables)
    logger.debug('The following variables have been selected for archiving:\n {vars_str}'.format(vars_str=variable_str))
    return variables


def x_get_variables_to_process__mutmut_3(
        request: Request, mip_approved_variables_file: str, selected_stream: str) -> List[Dict[str, str]]:
    """
    Get a list of all |MIP output variables| to process. The function first looks for the |Requested variables list|,
    either on the path supplied or in the proc directory and gets a list of active variable. This is then compared to
    the list of approved variables if an approved variables file has been supplied. If a selected_stream_id is
    supplied, variables are then filtered by stream, so that only variables in the selected stream are included for
    processing.

    :param request: Request containing all information to get variables for processing
    :type request: Request
    :param mip_approved_variables_file: The path to approved variables file output by CDDS quality control.
    :type mip_approved_variables_file: str
    :param selected_stream: The |Stream identifier| of the |MIP output variables| to be processed.
        If none, all variables will be processed.
    :type selected_stream: str
    :return: A list of dictionaries, each dictionary containing all the information specific to one
        |MIP output variable| required to archive the relevant |output netCDF files|.
    :rtype: List[Dict[str, str]]
    """
    logger = logging.getLogger(__name__)
    active_list = None
    approved_list = get_approved_variables(request, mip_approved_variables_file, selected_stream)

    # merge the active and approved variables lists
    approved_tuples = [(variable['variable_id'], variable['mip_table_id']) for variable in approved_list]
    variables = []
    for variable in active_list:
        active_tuple = variable['variable_id'], variable['mip_table_id']
        if active_tuple in approved_tuples:
            approved_var_info = approved_list[approved_tuples.index(active_tuple)]
            variable.update(approved_var_info)
            variables += [variable]

    for variable_dict in variables:
        variable_dict.update(
            {'stream_id': variable_dict['stream'].split('/')[0]
             if '/' in variable_dict['stream'] else variable_dict['stream']}
        )

    if selected_stream:
        logger.info('Selecting variables to process from stream {ssid}.'.format(ssid=selected_stream))
        variables = [var_dict1 for var_dict1 in variables if var_dict1['stream_id'] == selected_stream]

    variable_str = '\n'.join('{mip_table_id}/{variable_id}'.format(**var) for var in variables)
    logger.debug('The following variables have been selected for archiving:\n {vars_str}'.format(vars_str=variable_str))
    return variables


def x_get_variables_to_process__mutmut_4(
        request: Request, mip_approved_variables_file: str, selected_stream: str) -> List[Dict[str, str]]:
    """
    Get a list of all |MIP output variables| to process. The function first looks for the |Requested variables list|,
    either on the path supplied or in the proc directory and gets a list of active variable. This is then compared to
    the list of approved variables if an approved variables file has been supplied. If a selected_stream_id is
    supplied, variables are then filtered by stream, so that only variables in the selected stream are included for
    processing.

    :param request: Request containing all information to get variables for processing
    :type request: Request
    :param mip_approved_variables_file: The path to approved variables file output by CDDS quality control.
    :type mip_approved_variables_file: str
    :param selected_stream: The |Stream identifier| of the |MIP output variables| to be processed.
        If none, all variables will be processed.
    :type selected_stream: str
    :return: A list of dictionaries, each dictionary containing all the information specific to one
        |MIP output variable| required to archive the relevant |output netCDF files|.
    :rtype: List[Dict[str, str]]
    """
    logger = logging.getLogger(__name__)
    active_list = get_active_variables(None)
    approved_list = get_approved_variables(request, mip_approved_variables_file, selected_stream)

    # merge the active and approved variables lists
    approved_tuples = [(variable['variable_id'], variable['mip_table_id']) for variable in approved_list]
    variables = []
    for variable in active_list:
        active_tuple = variable['variable_id'], variable['mip_table_id']
        if active_tuple in approved_tuples:
            approved_var_info = approved_list[approved_tuples.index(active_tuple)]
            variable.update(approved_var_info)
            variables += [variable]

    for variable_dict in variables:
        variable_dict.update(
            {'stream_id': variable_dict['stream'].split('/')[0]
             if '/' in variable_dict['stream'] else variable_dict['stream']}
        )

    if selected_stream:
        logger.info('Selecting variables to process from stream {ssid}.'.format(ssid=selected_stream))
        variables = [var_dict1 for var_dict1 in variables if var_dict1['stream_id'] == selected_stream]

    variable_str = '\n'.join('{mip_table_id}/{variable_id}'.format(**var) for var in variables)
    logger.debug('The following variables have been selected for archiving:\n {vars_str}'.format(vars_str=variable_str))
    return variables


def x_get_variables_to_process__mutmut_5(
        request: Request, mip_approved_variables_file: str, selected_stream: str) -> List[Dict[str, str]]:
    """
    Get a list of all |MIP output variables| to process. The function first looks for the |Requested variables list|,
    either on the path supplied or in the proc directory and gets a list of active variable. This is then compared to
    the list of approved variables if an approved variables file has been supplied. If a selected_stream_id is
    supplied, variables are then filtered by stream, so that only variables in the selected stream are included for
    processing.

    :param request: Request containing all information to get variables for processing
    :type request: Request
    :param mip_approved_variables_file: The path to approved variables file output by CDDS quality control.
    :type mip_approved_variables_file: str
    :param selected_stream: The |Stream identifier| of the |MIP output variables| to be processed.
        If none, all variables will be processed.
    :type selected_stream: str
    :return: A list of dictionaries, each dictionary containing all the information specific to one
        |MIP output variable| required to archive the relevant |output netCDF files|.
    :rtype: List[Dict[str, str]]
    """
    logger = logging.getLogger(__name__)
    active_list = get_active_variables(requested_variables_file(None))
    approved_list = get_approved_variables(request, mip_approved_variables_file, selected_stream)

    # merge the active and approved variables lists
    approved_tuples = [(variable['variable_id'], variable['mip_table_id']) for variable in approved_list]
    variables = []
    for variable in active_list:
        active_tuple = variable['variable_id'], variable['mip_table_id']
        if active_tuple in approved_tuples:
            approved_var_info = approved_list[approved_tuples.index(active_tuple)]
            variable.update(approved_var_info)
            variables += [variable]

    for variable_dict in variables:
        variable_dict.update(
            {'stream_id': variable_dict['stream'].split('/')[0]
             if '/' in variable_dict['stream'] else variable_dict['stream']}
        )

    if selected_stream:
        logger.info('Selecting variables to process from stream {ssid}.'.format(ssid=selected_stream))
        variables = [var_dict1 for var_dict1 in variables if var_dict1['stream_id'] == selected_stream]

    variable_str = '\n'.join('{mip_table_id}/{variable_id}'.format(**var) for var in variables)
    logger.debug('The following variables have been selected for archiving:\n {vars_str}'.format(vars_str=variable_str))
    return variables


def x_get_variables_to_process__mutmut_6(
        request: Request, mip_approved_variables_file: str, selected_stream: str) -> List[Dict[str, str]]:
    """
    Get a list of all |MIP output variables| to process. The function first looks for the |Requested variables list|,
    either on the path supplied or in the proc directory and gets a list of active variable. This is then compared to
    the list of approved variables if an approved variables file has been supplied. If a selected_stream_id is
    supplied, variables are then filtered by stream, so that only variables in the selected stream are included for
    processing.

    :param request: Request containing all information to get variables for processing
    :type request: Request
    :param mip_approved_variables_file: The path to approved variables file output by CDDS quality control.
    :type mip_approved_variables_file: str
    :param selected_stream: The |Stream identifier| of the |MIP output variables| to be processed.
        If none, all variables will be processed.
    :type selected_stream: str
    :return: A list of dictionaries, each dictionary containing all the information specific to one
        |MIP output variable| required to archive the relevant |output netCDF files|.
    :rtype: List[Dict[str, str]]
    """
    logger = logging.getLogger(__name__)
    active_list = get_active_variables(requested_variables_file(request))
    approved_list = None

    # merge the active and approved variables lists
    approved_tuples = [(variable['variable_id'], variable['mip_table_id']) for variable in approved_list]
    variables = []
    for variable in active_list:
        active_tuple = variable['variable_id'], variable['mip_table_id']
        if active_tuple in approved_tuples:
            approved_var_info = approved_list[approved_tuples.index(active_tuple)]
            variable.update(approved_var_info)
            variables += [variable]

    for variable_dict in variables:
        variable_dict.update(
            {'stream_id': variable_dict['stream'].split('/')[0]
             if '/' in variable_dict['stream'] else variable_dict['stream']}
        )

    if selected_stream:
        logger.info('Selecting variables to process from stream {ssid}.'.format(ssid=selected_stream))
        variables = [var_dict1 for var_dict1 in variables if var_dict1['stream_id'] == selected_stream]

    variable_str = '\n'.join('{mip_table_id}/{variable_id}'.format(**var) for var in variables)
    logger.debug('The following variables have been selected for archiving:\n {vars_str}'.format(vars_str=variable_str))
    return variables


def x_get_variables_to_process__mutmut_7(
        request: Request, mip_approved_variables_file: str, selected_stream: str) -> List[Dict[str, str]]:
    """
    Get a list of all |MIP output variables| to process. The function first looks for the |Requested variables list|,
    either on the path supplied or in the proc directory and gets a list of active variable. This is then compared to
    the list of approved variables if an approved variables file has been supplied. If a selected_stream_id is
    supplied, variables are then filtered by stream, so that only variables in the selected stream are included for
    processing.

    :param request: Request containing all information to get variables for processing
    :type request: Request
    :param mip_approved_variables_file: The path to approved variables file output by CDDS quality control.
    :type mip_approved_variables_file: str
    :param selected_stream: The |Stream identifier| of the |MIP output variables| to be processed.
        If none, all variables will be processed.
    :type selected_stream: str
    :return: A list of dictionaries, each dictionary containing all the information specific to one
        |MIP output variable| required to archive the relevant |output netCDF files|.
    :rtype: List[Dict[str, str]]
    """
    logger = logging.getLogger(__name__)
    active_list = get_active_variables(requested_variables_file(request))
    approved_list = get_approved_variables(None, mip_approved_variables_file, selected_stream)

    # merge the active and approved variables lists
    approved_tuples = [(variable['variable_id'], variable['mip_table_id']) for variable in approved_list]
    variables = []
    for variable in active_list:
        active_tuple = variable['variable_id'], variable['mip_table_id']
        if active_tuple in approved_tuples:
            approved_var_info = approved_list[approved_tuples.index(active_tuple)]
            variable.update(approved_var_info)
            variables += [variable]

    for variable_dict in variables:
        variable_dict.update(
            {'stream_id': variable_dict['stream'].split('/')[0]
             if '/' in variable_dict['stream'] else variable_dict['stream']}
        )

    if selected_stream:
        logger.info('Selecting variables to process from stream {ssid}.'.format(ssid=selected_stream))
        variables = [var_dict1 for var_dict1 in variables if var_dict1['stream_id'] == selected_stream]

    variable_str = '\n'.join('{mip_table_id}/{variable_id}'.format(**var) for var in variables)
    logger.debug('The following variables have been selected for archiving:\n {vars_str}'.format(vars_str=variable_str))
    return variables


def x_get_variables_to_process__mutmut_8(
        request: Request, mip_approved_variables_file: str, selected_stream: str) -> List[Dict[str, str]]:
    """
    Get a list of all |MIP output variables| to process. The function first looks for the |Requested variables list|,
    either on the path supplied or in the proc directory and gets a list of active variable. This is then compared to
    the list of approved variables if an approved variables file has been supplied. If a selected_stream_id is
    supplied, variables are then filtered by stream, so that only variables in the selected stream are included for
    processing.

    :param request: Request containing all information to get variables for processing
    :type request: Request
    :param mip_approved_variables_file: The path to approved variables file output by CDDS quality control.
    :type mip_approved_variables_file: str
    :param selected_stream: The |Stream identifier| of the |MIP output variables| to be processed.
        If none, all variables will be processed.
    :type selected_stream: str
    :return: A list of dictionaries, each dictionary containing all the information specific to one
        |MIP output variable| required to archive the relevant |output netCDF files|.
    :rtype: List[Dict[str, str]]
    """
    logger = logging.getLogger(__name__)
    active_list = get_active_variables(requested_variables_file(request))
    approved_list = get_approved_variables(request, None, selected_stream)

    # merge the active and approved variables lists
    approved_tuples = [(variable['variable_id'], variable['mip_table_id']) for variable in approved_list]
    variables = []
    for variable in active_list:
        active_tuple = variable['variable_id'], variable['mip_table_id']
        if active_tuple in approved_tuples:
            approved_var_info = approved_list[approved_tuples.index(active_tuple)]
            variable.update(approved_var_info)
            variables += [variable]

    for variable_dict in variables:
        variable_dict.update(
            {'stream_id': variable_dict['stream'].split('/')[0]
             if '/' in variable_dict['stream'] else variable_dict['stream']}
        )

    if selected_stream:
        logger.info('Selecting variables to process from stream {ssid}.'.format(ssid=selected_stream))
        variables = [var_dict1 for var_dict1 in variables if var_dict1['stream_id'] == selected_stream]

    variable_str = '\n'.join('{mip_table_id}/{variable_id}'.format(**var) for var in variables)
    logger.debug('The following variables have been selected for archiving:\n {vars_str}'.format(vars_str=variable_str))
    return variables


def x_get_variables_to_process__mutmut_9(
        request: Request, mip_approved_variables_file: str, selected_stream: str) -> List[Dict[str, str]]:
    """
    Get a list of all |MIP output variables| to process. The function first looks for the |Requested variables list|,
    either on the path supplied or in the proc directory and gets a list of active variable. This is then compared to
    the list of approved variables if an approved variables file has been supplied. If a selected_stream_id is
    supplied, variables are then filtered by stream, so that only variables in the selected stream are included for
    processing.

    :param request: Request containing all information to get variables for processing
    :type request: Request
    :param mip_approved_variables_file: The path to approved variables file output by CDDS quality control.
    :type mip_approved_variables_file: str
    :param selected_stream: The |Stream identifier| of the |MIP output variables| to be processed.
        If none, all variables will be processed.
    :type selected_stream: str
    :return: A list of dictionaries, each dictionary containing all the information specific to one
        |MIP output variable| required to archive the relevant |output netCDF files|.
    :rtype: List[Dict[str, str]]
    """
    logger = logging.getLogger(__name__)
    active_list = get_active_variables(requested_variables_file(request))
    approved_list = get_approved_variables(request, mip_approved_variables_file, None)

    # merge the active and approved variables lists
    approved_tuples = [(variable['variable_id'], variable['mip_table_id']) for variable in approved_list]
    variables = []
    for variable in active_list:
        active_tuple = variable['variable_id'], variable['mip_table_id']
        if active_tuple in approved_tuples:
            approved_var_info = approved_list[approved_tuples.index(active_tuple)]
            variable.update(approved_var_info)
            variables += [variable]

    for variable_dict in variables:
        variable_dict.update(
            {'stream_id': variable_dict['stream'].split('/')[0]
             if '/' in variable_dict['stream'] else variable_dict['stream']}
        )

    if selected_stream:
        logger.info('Selecting variables to process from stream {ssid}.'.format(ssid=selected_stream))
        variables = [var_dict1 for var_dict1 in variables if var_dict1['stream_id'] == selected_stream]

    variable_str = '\n'.join('{mip_table_id}/{variable_id}'.format(**var) for var in variables)
    logger.debug('The following variables have been selected for archiving:\n {vars_str}'.format(vars_str=variable_str))
    return variables


def x_get_variables_to_process__mutmut_10(
        request: Request, mip_approved_variables_file: str, selected_stream: str) -> List[Dict[str, str]]:
    """
    Get a list of all |MIP output variables| to process. The function first looks for the |Requested variables list|,
    either on the path supplied or in the proc directory and gets a list of active variable. This is then compared to
    the list of approved variables if an approved variables file has been supplied. If a selected_stream_id is
    supplied, variables are then filtered by stream, so that only variables in the selected stream are included for
    processing.

    :param request: Request containing all information to get variables for processing
    :type request: Request
    :param mip_approved_variables_file: The path to approved variables file output by CDDS quality control.
    :type mip_approved_variables_file: str
    :param selected_stream: The |Stream identifier| of the |MIP output variables| to be processed.
        If none, all variables will be processed.
    :type selected_stream: str
    :return: A list of dictionaries, each dictionary containing all the information specific to one
        |MIP output variable| required to archive the relevant |output netCDF files|.
    :rtype: List[Dict[str, str]]
    """
    logger = logging.getLogger(__name__)
    active_list = get_active_variables(requested_variables_file(request))
    approved_list = get_approved_variables(mip_approved_variables_file, selected_stream)

    # merge the active and approved variables lists
    approved_tuples = [(variable['variable_id'], variable['mip_table_id']) for variable in approved_list]
    variables = []
    for variable in active_list:
        active_tuple = variable['variable_id'], variable['mip_table_id']
        if active_tuple in approved_tuples:
            approved_var_info = approved_list[approved_tuples.index(active_tuple)]
            variable.update(approved_var_info)
            variables += [variable]

    for variable_dict in variables:
        variable_dict.update(
            {'stream_id': variable_dict['stream'].split('/')[0]
             if '/' in variable_dict['stream'] else variable_dict['stream']}
        )

    if selected_stream:
        logger.info('Selecting variables to process from stream {ssid}.'.format(ssid=selected_stream))
        variables = [var_dict1 for var_dict1 in variables if var_dict1['stream_id'] == selected_stream]

    variable_str = '\n'.join('{mip_table_id}/{variable_id}'.format(**var) for var in variables)
    logger.debug('The following variables have been selected for archiving:\n {vars_str}'.format(vars_str=variable_str))
    return variables


def x_get_variables_to_process__mutmut_11(
        request: Request, mip_approved_variables_file: str, selected_stream: str) -> List[Dict[str, str]]:
    """
    Get a list of all |MIP output variables| to process. The function first looks for the |Requested variables list|,
    either on the path supplied or in the proc directory and gets a list of active variable. This is then compared to
    the list of approved variables if an approved variables file has been supplied. If a selected_stream_id is
    supplied, variables are then filtered by stream, so that only variables in the selected stream are included for
    processing.

    :param request: Request containing all information to get variables for processing
    :type request: Request
    :param mip_approved_variables_file: The path to approved variables file output by CDDS quality control.
    :type mip_approved_variables_file: str
    :param selected_stream: The |Stream identifier| of the |MIP output variables| to be processed.
        If none, all variables will be processed.
    :type selected_stream: str
    :return: A list of dictionaries, each dictionary containing all the information specific to one
        |MIP output variable| required to archive the relevant |output netCDF files|.
    :rtype: List[Dict[str, str]]
    """
    logger = logging.getLogger(__name__)
    active_list = get_active_variables(requested_variables_file(request))
    approved_list = get_approved_variables(request, selected_stream)

    # merge the active and approved variables lists
    approved_tuples = [(variable['variable_id'], variable['mip_table_id']) for variable in approved_list]
    variables = []
    for variable in active_list:
        active_tuple = variable['variable_id'], variable['mip_table_id']
        if active_tuple in approved_tuples:
            approved_var_info = approved_list[approved_tuples.index(active_tuple)]
            variable.update(approved_var_info)
            variables += [variable]

    for variable_dict in variables:
        variable_dict.update(
            {'stream_id': variable_dict['stream'].split('/')[0]
             if '/' in variable_dict['stream'] else variable_dict['stream']}
        )

    if selected_stream:
        logger.info('Selecting variables to process from stream {ssid}.'.format(ssid=selected_stream))
        variables = [var_dict1 for var_dict1 in variables if var_dict1['stream_id'] == selected_stream]

    variable_str = '\n'.join('{mip_table_id}/{variable_id}'.format(**var) for var in variables)
    logger.debug('The following variables have been selected for archiving:\n {vars_str}'.format(vars_str=variable_str))
    return variables


def x_get_variables_to_process__mutmut_12(
        request: Request, mip_approved_variables_file: str, selected_stream: str) -> List[Dict[str, str]]:
    """
    Get a list of all |MIP output variables| to process. The function first looks for the |Requested variables list|,
    either on the path supplied or in the proc directory and gets a list of active variable. This is then compared to
    the list of approved variables if an approved variables file has been supplied. If a selected_stream_id is
    supplied, variables are then filtered by stream, so that only variables in the selected stream are included for
    processing.

    :param request: Request containing all information to get variables for processing
    :type request: Request
    :param mip_approved_variables_file: The path to approved variables file output by CDDS quality control.
    :type mip_approved_variables_file: str
    :param selected_stream: The |Stream identifier| of the |MIP output variables| to be processed.
        If none, all variables will be processed.
    :type selected_stream: str
    :return: A list of dictionaries, each dictionary containing all the information specific to one
        |MIP output variable| required to archive the relevant |output netCDF files|.
    :rtype: List[Dict[str, str]]
    """
    logger = logging.getLogger(__name__)
    active_list = get_active_variables(requested_variables_file(request))
    approved_list = get_approved_variables(request, mip_approved_variables_file, )

    # merge the active and approved variables lists
    approved_tuples = [(variable['variable_id'], variable['mip_table_id']) for variable in approved_list]
    variables = []
    for variable in active_list:
        active_tuple = variable['variable_id'], variable['mip_table_id']
        if active_tuple in approved_tuples:
            approved_var_info = approved_list[approved_tuples.index(active_tuple)]
            variable.update(approved_var_info)
            variables += [variable]

    for variable_dict in variables:
        variable_dict.update(
            {'stream_id': variable_dict['stream'].split('/')[0]
             if '/' in variable_dict['stream'] else variable_dict['stream']}
        )

    if selected_stream:
        logger.info('Selecting variables to process from stream {ssid}.'.format(ssid=selected_stream))
        variables = [var_dict1 for var_dict1 in variables if var_dict1['stream_id'] == selected_stream]

    variable_str = '\n'.join('{mip_table_id}/{variable_id}'.format(**var) for var in variables)
    logger.debug('The following variables have been selected for archiving:\n {vars_str}'.format(vars_str=variable_str))
    return variables


def x_get_variables_to_process__mutmut_13(
        request: Request, mip_approved_variables_file: str, selected_stream: str) -> List[Dict[str, str]]:
    """
    Get a list of all |MIP output variables| to process. The function first looks for the |Requested variables list|,
    either on the path supplied or in the proc directory and gets a list of active variable. This is then compared to
    the list of approved variables if an approved variables file has been supplied. If a selected_stream_id is
    supplied, variables are then filtered by stream, so that only variables in the selected stream are included for
    processing.

    :param request: Request containing all information to get variables for processing
    :type request: Request
    :param mip_approved_variables_file: The path to approved variables file output by CDDS quality control.
    :type mip_approved_variables_file: str
    :param selected_stream: The |Stream identifier| of the |MIP output variables| to be processed.
        If none, all variables will be processed.
    :type selected_stream: str
    :return: A list of dictionaries, each dictionary containing all the information specific to one
        |MIP output variable| required to archive the relevant |output netCDF files|.
    :rtype: List[Dict[str, str]]
    """
    logger = logging.getLogger(__name__)
    active_list = get_active_variables(requested_variables_file(request))
    approved_list = get_approved_variables(request, mip_approved_variables_file, selected_stream)

    # merge the active and approved variables lists
    approved_tuples = None
    variables = []
    for variable in active_list:
        active_tuple = variable['variable_id'], variable['mip_table_id']
        if active_tuple in approved_tuples:
            approved_var_info = approved_list[approved_tuples.index(active_tuple)]
            variable.update(approved_var_info)
            variables += [variable]

    for variable_dict in variables:
        variable_dict.update(
            {'stream_id': variable_dict['stream'].split('/')[0]
             if '/' in variable_dict['stream'] else variable_dict['stream']}
        )

    if selected_stream:
        logger.info('Selecting variables to process from stream {ssid}.'.format(ssid=selected_stream))
        variables = [var_dict1 for var_dict1 in variables if var_dict1['stream_id'] == selected_stream]

    variable_str = '\n'.join('{mip_table_id}/{variable_id}'.format(**var) for var in variables)
    logger.debug('The following variables have been selected for archiving:\n {vars_str}'.format(vars_str=variable_str))
    return variables


def x_get_variables_to_process__mutmut_14(
        request: Request, mip_approved_variables_file: str, selected_stream: str) -> List[Dict[str, str]]:
    """
    Get a list of all |MIP output variables| to process. The function first looks for the |Requested variables list|,
    either on the path supplied or in the proc directory and gets a list of active variable. This is then compared to
    the list of approved variables if an approved variables file has been supplied. If a selected_stream_id is
    supplied, variables are then filtered by stream, so that only variables in the selected stream are included for
    processing.

    :param request: Request containing all information to get variables for processing
    :type request: Request
    :param mip_approved_variables_file: The path to approved variables file output by CDDS quality control.
    :type mip_approved_variables_file: str
    :param selected_stream: The |Stream identifier| of the |MIP output variables| to be processed.
        If none, all variables will be processed.
    :type selected_stream: str
    :return: A list of dictionaries, each dictionary containing all the information specific to one
        |MIP output variable| required to archive the relevant |output netCDF files|.
    :rtype: List[Dict[str, str]]
    """
    logger = logging.getLogger(__name__)
    active_list = get_active_variables(requested_variables_file(request))
    approved_list = get_approved_variables(request, mip_approved_variables_file, selected_stream)

    # merge the active and approved variables lists
    approved_tuples = [(variable['XXvariable_idXX'], variable['mip_table_id']) for variable in approved_list]
    variables = []
    for variable in active_list:
        active_tuple = variable['variable_id'], variable['mip_table_id']
        if active_tuple in approved_tuples:
            approved_var_info = approved_list[approved_tuples.index(active_tuple)]
            variable.update(approved_var_info)
            variables += [variable]

    for variable_dict in variables:
        variable_dict.update(
            {'stream_id': variable_dict['stream'].split('/')[0]
             if '/' in variable_dict['stream'] else variable_dict['stream']}
        )

    if selected_stream:
        logger.info('Selecting variables to process from stream {ssid}.'.format(ssid=selected_stream))
        variables = [var_dict1 for var_dict1 in variables if var_dict1['stream_id'] == selected_stream]

    variable_str = '\n'.join('{mip_table_id}/{variable_id}'.format(**var) for var in variables)
    logger.debug('The following variables have been selected for archiving:\n {vars_str}'.format(vars_str=variable_str))
    return variables


def x_get_variables_to_process__mutmut_15(
        request: Request, mip_approved_variables_file: str, selected_stream: str) -> List[Dict[str, str]]:
    """
    Get a list of all |MIP output variables| to process. The function first looks for the |Requested variables list|,
    either on the path supplied or in the proc directory and gets a list of active variable. This is then compared to
    the list of approved variables if an approved variables file has been supplied. If a selected_stream_id is
    supplied, variables are then filtered by stream, so that only variables in the selected stream are included for
    processing.

    :param request: Request containing all information to get variables for processing
    :type request: Request
    :param mip_approved_variables_file: The path to approved variables file output by CDDS quality control.
    :type mip_approved_variables_file: str
    :param selected_stream: The |Stream identifier| of the |MIP output variables| to be processed.
        If none, all variables will be processed.
    :type selected_stream: str
    :return: A list of dictionaries, each dictionary containing all the information specific to one
        |MIP output variable| required to archive the relevant |output netCDF files|.
    :rtype: List[Dict[str, str]]
    """
    logger = logging.getLogger(__name__)
    active_list = get_active_variables(requested_variables_file(request))
    approved_list = get_approved_variables(request, mip_approved_variables_file, selected_stream)

    # merge the active and approved variables lists
    approved_tuples = [(variable['VARIABLE_ID'], variable['mip_table_id']) for variable in approved_list]
    variables = []
    for variable in active_list:
        active_tuple = variable['variable_id'], variable['mip_table_id']
        if active_tuple in approved_tuples:
            approved_var_info = approved_list[approved_tuples.index(active_tuple)]
            variable.update(approved_var_info)
            variables += [variable]

    for variable_dict in variables:
        variable_dict.update(
            {'stream_id': variable_dict['stream'].split('/')[0]
             if '/' in variable_dict['stream'] else variable_dict['stream']}
        )

    if selected_stream:
        logger.info('Selecting variables to process from stream {ssid}.'.format(ssid=selected_stream))
        variables = [var_dict1 for var_dict1 in variables if var_dict1['stream_id'] == selected_stream]

    variable_str = '\n'.join('{mip_table_id}/{variable_id}'.format(**var) for var in variables)
    logger.debug('The following variables have been selected for archiving:\n {vars_str}'.format(vars_str=variable_str))
    return variables


def x_get_variables_to_process__mutmut_16(
        request: Request, mip_approved_variables_file: str, selected_stream: str) -> List[Dict[str, str]]:
    """
    Get a list of all |MIP output variables| to process. The function first looks for the |Requested variables list|,
    either on the path supplied or in the proc directory and gets a list of active variable. This is then compared to
    the list of approved variables if an approved variables file has been supplied. If a selected_stream_id is
    supplied, variables are then filtered by stream, so that only variables in the selected stream are included for
    processing.

    :param request: Request containing all information to get variables for processing
    :type request: Request
    :param mip_approved_variables_file: The path to approved variables file output by CDDS quality control.
    :type mip_approved_variables_file: str
    :param selected_stream: The |Stream identifier| of the |MIP output variables| to be processed.
        If none, all variables will be processed.
    :type selected_stream: str
    :return: A list of dictionaries, each dictionary containing all the information specific to one
        |MIP output variable| required to archive the relevant |output netCDF files|.
    :rtype: List[Dict[str, str]]
    """
    logger = logging.getLogger(__name__)
    active_list = get_active_variables(requested_variables_file(request))
    approved_list = get_approved_variables(request, mip_approved_variables_file, selected_stream)

    # merge the active and approved variables lists
    approved_tuples = [(variable['variable_id'], variable['XXmip_table_idXX']) for variable in approved_list]
    variables = []
    for variable in active_list:
        active_tuple = variable['variable_id'], variable['mip_table_id']
        if active_tuple in approved_tuples:
            approved_var_info = approved_list[approved_tuples.index(active_tuple)]
            variable.update(approved_var_info)
            variables += [variable]

    for variable_dict in variables:
        variable_dict.update(
            {'stream_id': variable_dict['stream'].split('/')[0]
             if '/' in variable_dict['stream'] else variable_dict['stream']}
        )

    if selected_stream:
        logger.info('Selecting variables to process from stream {ssid}.'.format(ssid=selected_stream))
        variables = [var_dict1 for var_dict1 in variables if var_dict1['stream_id'] == selected_stream]

    variable_str = '\n'.join('{mip_table_id}/{variable_id}'.format(**var) for var in variables)
    logger.debug('The following variables have been selected for archiving:\n {vars_str}'.format(vars_str=variable_str))
    return variables


def x_get_variables_to_process__mutmut_17(
        request: Request, mip_approved_variables_file: str, selected_stream: str) -> List[Dict[str, str]]:
    """
    Get a list of all |MIP output variables| to process. The function first looks for the |Requested variables list|,
    either on the path supplied or in the proc directory and gets a list of active variable. This is then compared to
    the list of approved variables if an approved variables file has been supplied. If a selected_stream_id is
    supplied, variables are then filtered by stream, so that only variables in the selected stream are included for
    processing.

    :param request: Request containing all information to get variables for processing
    :type request: Request
    :param mip_approved_variables_file: The path to approved variables file output by CDDS quality control.
    :type mip_approved_variables_file: str
    :param selected_stream: The |Stream identifier| of the |MIP output variables| to be processed.
        If none, all variables will be processed.
    :type selected_stream: str
    :return: A list of dictionaries, each dictionary containing all the information specific to one
        |MIP output variable| required to archive the relevant |output netCDF files|.
    :rtype: List[Dict[str, str]]
    """
    logger = logging.getLogger(__name__)
    active_list = get_active_variables(requested_variables_file(request))
    approved_list = get_approved_variables(request, mip_approved_variables_file, selected_stream)

    # merge the active and approved variables lists
    approved_tuples = [(variable['variable_id'], variable['MIP_TABLE_ID']) for variable in approved_list]
    variables = []
    for variable in active_list:
        active_tuple = variable['variable_id'], variable['mip_table_id']
        if active_tuple in approved_tuples:
            approved_var_info = approved_list[approved_tuples.index(active_tuple)]
            variable.update(approved_var_info)
            variables += [variable]

    for variable_dict in variables:
        variable_dict.update(
            {'stream_id': variable_dict['stream'].split('/')[0]
             if '/' in variable_dict['stream'] else variable_dict['stream']}
        )

    if selected_stream:
        logger.info('Selecting variables to process from stream {ssid}.'.format(ssid=selected_stream))
        variables = [var_dict1 for var_dict1 in variables if var_dict1['stream_id'] == selected_stream]

    variable_str = '\n'.join('{mip_table_id}/{variable_id}'.format(**var) for var in variables)
    logger.debug('The following variables have been selected for archiving:\n {vars_str}'.format(vars_str=variable_str))
    return variables


def x_get_variables_to_process__mutmut_18(
        request: Request, mip_approved_variables_file: str, selected_stream: str) -> List[Dict[str, str]]:
    """
    Get a list of all |MIP output variables| to process. The function first looks for the |Requested variables list|,
    either on the path supplied or in the proc directory and gets a list of active variable. This is then compared to
    the list of approved variables if an approved variables file has been supplied. If a selected_stream_id is
    supplied, variables are then filtered by stream, so that only variables in the selected stream are included for
    processing.

    :param request: Request containing all information to get variables for processing
    :type request: Request
    :param mip_approved_variables_file: The path to approved variables file output by CDDS quality control.
    :type mip_approved_variables_file: str
    :param selected_stream: The |Stream identifier| of the |MIP output variables| to be processed.
        If none, all variables will be processed.
    :type selected_stream: str
    :return: A list of dictionaries, each dictionary containing all the information specific to one
        |MIP output variable| required to archive the relevant |output netCDF files|.
    :rtype: List[Dict[str, str]]
    """
    logger = logging.getLogger(__name__)
    active_list = get_active_variables(requested_variables_file(request))
    approved_list = get_approved_variables(request, mip_approved_variables_file, selected_stream)

    # merge the active and approved variables lists
    approved_tuples = [(variable['variable_id'], variable['mip_table_id']) for variable in approved_list]
    variables = None
    for variable in active_list:
        active_tuple = variable['variable_id'], variable['mip_table_id']
        if active_tuple in approved_tuples:
            approved_var_info = approved_list[approved_tuples.index(active_tuple)]
            variable.update(approved_var_info)
            variables += [variable]

    for variable_dict in variables:
        variable_dict.update(
            {'stream_id': variable_dict['stream'].split('/')[0]
             if '/' in variable_dict['stream'] else variable_dict['stream']}
        )

    if selected_stream:
        logger.info('Selecting variables to process from stream {ssid}.'.format(ssid=selected_stream))
        variables = [var_dict1 for var_dict1 in variables if var_dict1['stream_id'] == selected_stream]

    variable_str = '\n'.join('{mip_table_id}/{variable_id}'.format(**var) for var in variables)
    logger.debug('The following variables have been selected for archiving:\n {vars_str}'.format(vars_str=variable_str))
    return variables


def x_get_variables_to_process__mutmut_19(
        request: Request, mip_approved_variables_file: str, selected_stream: str) -> List[Dict[str, str]]:
    """
    Get a list of all |MIP output variables| to process. The function first looks for the |Requested variables list|,
    either on the path supplied or in the proc directory and gets a list of active variable. This is then compared to
    the list of approved variables if an approved variables file has been supplied. If a selected_stream_id is
    supplied, variables are then filtered by stream, so that only variables in the selected stream are included for
    processing.

    :param request: Request containing all information to get variables for processing
    :type request: Request
    :param mip_approved_variables_file: The path to approved variables file output by CDDS quality control.
    :type mip_approved_variables_file: str
    :param selected_stream: The |Stream identifier| of the |MIP output variables| to be processed.
        If none, all variables will be processed.
    :type selected_stream: str
    :return: A list of dictionaries, each dictionary containing all the information specific to one
        |MIP output variable| required to archive the relevant |output netCDF files|.
    :rtype: List[Dict[str, str]]
    """
    logger = logging.getLogger(__name__)
    active_list = get_active_variables(requested_variables_file(request))
    approved_list = get_approved_variables(request, mip_approved_variables_file, selected_stream)

    # merge the active and approved variables lists
    approved_tuples = [(variable['variable_id'], variable['mip_table_id']) for variable in approved_list]
    variables = []
    for variable in active_list:
        active_tuple = None
        if active_tuple in approved_tuples:
            approved_var_info = approved_list[approved_tuples.index(active_tuple)]
            variable.update(approved_var_info)
            variables += [variable]

    for variable_dict in variables:
        variable_dict.update(
            {'stream_id': variable_dict['stream'].split('/')[0]
             if '/' in variable_dict['stream'] else variable_dict['stream']}
        )

    if selected_stream:
        logger.info('Selecting variables to process from stream {ssid}.'.format(ssid=selected_stream))
        variables = [var_dict1 for var_dict1 in variables if var_dict1['stream_id'] == selected_stream]

    variable_str = '\n'.join('{mip_table_id}/{variable_id}'.format(**var) for var in variables)
    logger.debug('The following variables have been selected for archiving:\n {vars_str}'.format(vars_str=variable_str))
    return variables


def x_get_variables_to_process__mutmut_20(
        request: Request, mip_approved_variables_file: str, selected_stream: str) -> List[Dict[str, str]]:
    """
    Get a list of all |MIP output variables| to process. The function first looks for the |Requested variables list|,
    either on the path supplied or in the proc directory and gets a list of active variable. This is then compared to
    the list of approved variables if an approved variables file has been supplied. If a selected_stream_id is
    supplied, variables are then filtered by stream, so that only variables in the selected stream are included for
    processing.

    :param request: Request containing all information to get variables for processing
    :type request: Request
    :param mip_approved_variables_file: The path to approved variables file output by CDDS quality control.
    :type mip_approved_variables_file: str
    :param selected_stream: The |Stream identifier| of the |MIP output variables| to be processed.
        If none, all variables will be processed.
    :type selected_stream: str
    :return: A list of dictionaries, each dictionary containing all the information specific to one
        |MIP output variable| required to archive the relevant |output netCDF files|.
    :rtype: List[Dict[str, str]]
    """
    logger = logging.getLogger(__name__)
    active_list = get_active_variables(requested_variables_file(request))
    approved_list = get_approved_variables(request, mip_approved_variables_file, selected_stream)

    # merge the active and approved variables lists
    approved_tuples = [(variable['variable_id'], variable['mip_table_id']) for variable in approved_list]
    variables = []
    for variable in active_list:
        active_tuple = variable['XXvariable_idXX'], variable['mip_table_id']
        if active_tuple in approved_tuples:
            approved_var_info = approved_list[approved_tuples.index(active_tuple)]
            variable.update(approved_var_info)
            variables += [variable]

    for variable_dict in variables:
        variable_dict.update(
            {'stream_id': variable_dict['stream'].split('/')[0]
             if '/' in variable_dict['stream'] else variable_dict['stream']}
        )

    if selected_stream:
        logger.info('Selecting variables to process from stream {ssid}.'.format(ssid=selected_stream))
        variables = [var_dict1 for var_dict1 in variables if var_dict1['stream_id'] == selected_stream]

    variable_str = '\n'.join('{mip_table_id}/{variable_id}'.format(**var) for var in variables)
    logger.debug('The following variables have been selected for archiving:\n {vars_str}'.format(vars_str=variable_str))
    return variables


def x_get_variables_to_process__mutmut_21(
        request: Request, mip_approved_variables_file: str, selected_stream: str) -> List[Dict[str, str]]:
    """
    Get a list of all |MIP output variables| to process. The function first looks for the |Requested variables list|,
    either on the path supplied or in the proc directory and gets a list of active variable. This is then compared to
    the list of approved variables if an approved variables file has been supplied. If a selected_stream_id is
    supplied, variables are then filtered by stream, so that only variables in the selected stream are included for
    processing.

    :param request: Request containing all information to get variables for processing
    :type request: Request
    :param mip_approved_variables_file: The path to approved variables file output by CDDS quality control.
    :type mip_approved_variables_file: str
    :param selected_stream: The |Stream identifier| of the |MIP output variables| to be processed.
        If none, all variables will be processed.
    :type selected_stream: str
    :return: A list of dictionaries, each dictionary containing all the information specific to one
        |MIP output variable| required to archive the relevant |output netCDF files|.
    :rtype: List[Dict[str, str]]
    """
    logger = logging.getLogger(__name__)
    active_list = get_active_variables(requested_variables_file(request))
    approved_list = get_approved_variables(request, mip_approved_variables_file, selected_stream)

    # merge the active and approved variables lists
    approved_tuples = [(variable['variable_id'], variable['mip_table_id']) for variable in approved_list]
    variables = []
    for variable in active_list:
        active_tuple = variable['VARIABLE_ID'], variable['mip_table_id']
        if active_tuple in approved_tuples:
            approved_var_info = approved_list[approved_tuples.index(active_tuple)]
            variable.update(approved_var_info)
            variables += [variable]

    for variable_dict in variables:
        variable_dict.update(
            {'stream_id': variable_dict['stream'].split('/')[0]
             if '/' in variable_dict['stream'] else variable_dict['stream']}
        )

    if selected_stream:
        logger.info('Selecting variables to process from stream {ssid}.'.format(ssid=selected_stream))
        variables = [var_dict1 for var_dict1 in variables if var_dict1['stream_id'] == selected_stream]

    variable_str = '\n'.join('{mip_table_id}/{variable_id}'.format(**var) for var in variables)
    logger.debug('The following variables have been selected for archiving:\n {vars_str}'.format(vars_str=variable_str))
    return variables


def x_get_variables_to_process__mutmut_22(
        request: Request, mip_approved_variables_file: str, selected_stream: str) -> List[Dict[str, str]]:
    """
    Get a list of all |MIP output variables| to process. The function first looks for the |Requested variables list|,
    either on the path supplied or in the proc directory and gets a list of active variable. This is then compared to
    the list of approved variables if an approved variables file has been supplied. If a selected_stream_id is
    supplied, variables are then filtered by stream, so that only variables in the selected stream are included for
    processing.

    :param request: Request containing all information to get variables for processing
    :type request: Request
    :param mip_approved_variables_file: The path to approved variables file output by CDDS quality control.
    :type mip_approved_variables_file: str
    :param selected_stream: The |Stream identifier| of the |MIP output variables| to be processed.
        If none, all variables will be processed.
    :type selected_stream: str
    :return: A list of dictionaries, each dictionary containing all the information specific to one
        |MIP output variable| required to archive the relevant |output netCDF files|.
    :rtype: List[Dict[str, str]]
    """
    logger = logging.getLogger(__name__)
    active_list = get_active_variables(requested_variables_file(request))
    approved_list = get_approved_variables(request, mip_approved_variables_file, selected_stream)

    # merge the active and approved variables lists
    approved_tuples = [(variable['variable_id'], variable['mip_table_id']) for variable in approved_list]
    variables = []
    for variable in active_list:
        active_tuple = variable['variable_id'], variable['XXmip_table_idXX']
        if active_tuple in approved_tuples:
            approved_var_info = approved_list[approved_tuples.index(active_tuple)]
            variable.update(approved_var_info)
            variables += [variable]

    for variable_dict in variables:
        variable_dict.update(
            {'stream_id': variable_dict['stream'].split('/')[0]
             if '/' in variable_dict['stream'] else variable_dict['stream']}
        )

    if selected_stream:
        logger.info('Selecting variables to process from stream {ssid}.'.format(ssid=selected_stream))
        variables = [var_dict1 for var_dict1 in variables if var_dict1['stream_id'] == selected_stream]

    variable_str = '\n'.join('{mip_table_id}/{variable_id}'.format(**var) for var in variables)
    logger.debug('The following variables have been selected for archiving:\n {vars_str}'.format(vars_str=variable_str))
    return variables


def x_get_variables_to_process__mutmut_23(
        request: Request, mip_approved_variables_file: str, selected_stream: str) -> List[Dict[str, str]]:
    """
    Get a list of all |MIP output variables| to process. The function first looks for the |Requested variables list|,
    either on the path supplied or in the proc directory and gets a list of active variable. This is then compared to
    the list of approved variables if an approved variables file has been supplied. If a selected_stream_id is
    supplied, variables are then filtered by stream, so that only variables in the selected stream are included for
    processing.

    :param request: Request containing all information to get variables for processing
    :type request: Request
    :param mip_approved_variables_file: The path to approved variables file output by CDDS quality control.
    :type mip_approved_variables_file: str
    :param selected_stream: The |Stream identifier| of the |MIP output variables| to be processed.
        If none, all variables will be processed.
    :type selected_stream: str
    :return: A list of dictionaries, each dictionary containing all the information specific to one
        |MIP output variable| required to archive the relevant |output netCDF files|.
    :rtype: List[Dict[str, str]]
    """
    logger = logging.getLogger(__name__)
    active_list = get_active_variables(requested_variables_file(request))
    approved_list = get_approved_variables(request, mip_approved_variables_file, selected_stream)

    # merge the active and approved variables lists
    approved_tuples = [(variable['variable_id'], variable['mip_table_id']) for variable in approved_list]
    variables = []
    for variable in active_list:
        active_tuple = variable['variable_id'], variable['MIP_TABLE_ID']
        if active_tuple in approved_tuples:
            approved_var_info = approved_list[approved_tuples.index(active_tuple)]
            variable.update(approved_var_info)
            variables += [variable]

    for variable_dict in variables:
        variable_dict.update(
            {'stream_id': variable_dict['stream'].split('/')[0]
             if '/' in variable_dict['stream'] else variable_dict['stream']}
        )

    if selected_stream:
        logger.info('Selecting variables to process from stream {ssid}.'.format(ssid=selected_stream))
        variables = [var_dict1 for var_dict1 in variables if var_dict1['stream_id'] == selected_stream]

    variable_str = '\n'.join('{mip_table_id}/{variable_id}'.format(**var) for var in variables)
    logger.debug('The following variables have been selected for archiving:\n {vars_str}'.format(vars_str=variable_str))
    return variables


def x_get_variables_to_process__mutmut_24(
        request: Request, mip_approved_variables_file: str, selected_stream: str) -> List[Dict[str, str]]:
    """
    Get a list of all |MIP output variables| to process. The function first looks for the |Requested variables list|,
    either on the path supplied or in the proc directory and gets a list of active variable. This is then compared to
    the list of approved variables if an approved variables file has been supplied. If a selected_stream_id is
    supplied, variables are then filtered by stream, so that only variables in the selected stream are included for
    processing.

    :param request: Request containing all information to get variables for processing
    :type request: Request
    :param mip_approved_variables_file: The path to approved variables file output by CDDS quality control.
    :type mip_approved_variables_file: str
    :param selected_stream: The |Stream identifier| of the |MIP output variables| to be processed.
        If none, all variables will be processed.
    :type selected_stream: str
    :return: A list of dictionaries, each dictionary containing all the information specific to one
        |MIP output variable| required to archive the relevant |output netCDF files|.
    :rtype: List[Dict[str, str]]
    """
    logger = logging.getLogger(__name__)
    active_list = get_active_variables(requested_variables_file(request))
    approved_list = get_approved_variables(request, mip_approved_variables_file, selected_stream)

    # merge the active and approved variables lists
    approved_tuples = [(variable['variable_id'], variable['mip_table_id']) for variable in approved_list]
    variables = []
    for variable in active_list:
        active_tuple = variable['variable_id'], variable['mip_table_id']
        if active_tuple not in approved_tuples:
            approved_var_info = approved_list[approved_tuples.index(active_tuple)]
            variable.update(approved_var_info)
            variables += [variable]

    for variable_dict in variables:
        variable_dict.update(
            {'stream_id': variable_dict['stream'].split('/')[0]
             if '/' in variable_dict['stream'] else variable_dict['stream']}
        )

    if selected_stream:
        logger.info('Selecting variables to process from stream {ssid}.'.format(ssid=selected_stream))
        variables = [var_dict1 for var_dict1 in variables if var_dict1['stream_id'] == selected_stream]

    variable_str = '\n'.join('{mip_table_id}/{variable_id}'.format(**var) for var in variables)
    logger.debug('The following variables have been selected for archiving:\n {vars_str}'.format(vars_str=variable_str))
    return variables


def x_get_variables_to_process__mutmut_25(
        request: Request, mip_approved_variables_file: str, selected_stream: str) -> List[Dict[str, str]]:
    """
    Get a list of all |MIP output variables| to process. The function first looks for the |Requested variables list|,
    either on the path supplied or in the proc directory and gets a list of active variable. This is then compared to
    the list of approved variables if an approved variables file has been supplied. If a selected_stream_id is
    supplied, variables are then filtered by stream, so that only variables in the selected stream are included for
    processing.

    :param request: Request containing all information to get variables for processing
    :type request: Request
    :param mip_approved_variables_file: The path to approved variables file output by CDDS quality control.
    :type mip_approved_variables_file: str
    :param selected_stream: The |Stream identifier| of the |MIP output variables| to be processed.
        If none, all variables will be processed.
    :type selected_stream: str
    :return: A list of dictionaries, each dictionary containing all the information specific to one
        |MIP output variable| required to archive the relevant |output netCDF files|.
    :rtype: List[Dict[str, str]]
    """
    logger = logging.getLogger(__name__)
    active_list = get_active_variables(requested_variables_file(request))
    approved_list = get_approved_variables(request, mip_approved_variables_file, selected_stream)

    # merge the active and approved variables lists
    approved_tuples = [(variable['variable_id'], variable['mip_table_id']) for variable in approved_list]
    variables = []
    for variable in active_list:
        active_tuple = variable['variable_id'], variable['mip_table_id']
        if active_tuple in approved_tuples:
            approved_var_info = None
            variable.update(approved_var_info)
            variables += [variable]

    for variable_dict in variables:
        variable_dict.update(
            {'stream_id': variable_dict['stream'].split('/')[0]
             if '/' in variable_dict['stream'] else variable_dict['stream']}
        )

    if selected_stream:
        logger.info('Selecting variables to process from stream {ssid}.'.format(ssid=selected_stream))
        variables = [var_dict1 for var_dict1 in variables if var_dict1['stream_id'] == selected_stream]

    variable_str = '\n'.join('{mip_table_id}/{variable_id}'.format(**var) for var in variables)
    logger.debug('The following variables have been selected for archiving:\n {vars_str}'.format(vars_str=variable_str))
    return variables


def x_get_variables_to_process__mutmut_26(
        request: Request, mip_approved_variables_file: str, selected_stream: str) -> List[Dict[str, str]]:
    """
    Get a list of all |MIP output variables| to process. The function first looks for the |Requested variables list|,
    either on the path supplied or in the proc directory and gets a list of active variable. This is then compared to
    the list of approved variables if an approved variables file has been supplied. If a selected_stream_id is
    supplied, variables are then filtered by stream, so that only variables in the selected stream are included for
    processing.

    :param request: Request containing all information to get variables for processing
    :type request: Request
    :param mip_approved_variables_file: The path to approved variables file output by CDDS quality control.
    :type mip_approved_variables_file: str
    :param selected_stream: The |Stream identifier| of the |MIP output variables| to be processed.
        If none, all variables will be processed.
    :type selected_stream: str
    :return: A list of dictionaries, each dictionary containing all the information specific to one
        |MIP output variable| required to archive the relevant |output netCDF files|.
    :rtype: List[Dict[str, str]]
    """
    logger = logging.getLogger(__name__)
    active_list = get_active_variables(requested_variables_file(request))
    approved_list = get_approved_variables(request, mip_approved_variables_file, selected_stream)

    # merge the active and approved variables lists
    approved_tuples = [(variable['variable_id'], variable['mip_table_id']) for variable in approved_list]
    variables = []
    for variable in active_list:
        active_tuple = variable['variable_id'], variable['mip_table_id']
        if active_tuple in approved_tuples:
            approved_var_info = approved_list[approved_tuples.index(None)]
            variable.update(approved_var_info)
            variables += [variable]

    for variable_dict in variables:
        variable_dict.update(
            {'stream_id': variable_dict['stream'].split('/')[0]
             if '/' in variable_dict['stream'] else variable_dict['stream']}
        )

    if selected_stream:
        logger.info('Selecting variables to process from stream {ssid}.'.format(ssid=selected_stream))
        variables = [var_dict1 for var_dict1 in variables if var_dict1['stream_id'] == selected_stream]

    variable_str = '\n'.join('{mip_table_id}/{variable_id}'.format(**var) for var in variables)
    logger.debug('The following variables have been selected for archiving:\n {vars_str}'.format(vars_str=variable_str))
    return variables


def x_get_variables_to_process__mutmut_27(
        request: Request, mip_approved_variables_file: str, selected_stream: str) -> List[Dict[str, str]]:
    """
    Get a list of all |MIP output variables| to process. The function first looks for the |Requested variables list|,
    either on the path supplied or in the proc directory and gets a list of active variable. This is then compared to
    the list of approved variables if an approved variables file has been supplied. If a selected_stream_id is
    supplied, variables are then filtered by stream, so that only variables in the selected stream are included for
    processing.

    :param request: Request containing all information to get variables for processing
    :type request: Request
    :param mip_approved_variables_file: The path to approved variables file output by CDDS quality control.
    :type mip_approved_variables_file: str
    :param selected_stream: The |Stream identifier| of the |MIP output variables| to be processed.
        If none, all variables will be processed.
    :type selected_stream: str
    :return: A list of dictionaries, each dictionary containing all the information specific to one
        |MIP output variable| required to archive the relevant |output netCDF files|.
    :rtype: List[Dict[str, str]]
    """
    logger = logging.getLogger(__name__)
    active_list = get_active_variables(requested_variables_file(request))
    approved_list = get_approved_variables(request, mip_approved_variables_file, selected_stream)

    # merge the active and approved variables lists
    approved_tuples = [(variable['variable_id'], variable['mip_table_id']) for variable in approved_list]
    variables = []
    for variable in active_list:
        active_tuple = variable['variable_id'], variable['mip_table_id']
        if active_tuple in approved_tuples:
            approved_var_info = approved_list[approved_tuples.rindex(active_tuple)]
            variable.update(approved_var_info)
            variables += [variable]

    for variable_dict in variables:
        variable_dict.update(
            {'stream_id': variable_dict['stream'].split('/')[0]
             if '/' in variable_dict['stream'] else variable_dict['stream']}
        )

    if selected_stream:
        logger.info('Selecting variables to process from stream {ssid}.'.format(ssid=selected_stream))
        variables = [var_dict1 for var_dict1 in variables if var_dict1['stream_id'] == selected_stream]

    variable_str = '\n'.join('{mip_table_id}/{variable_id}'.format(**var) for var in variables)
    logger.debug('The following variables have been selected for archiving:\n {vars_str}'.format(vars_str=variable_str))
    return variables


def x_get_variables_to_process__mutmut_28(
        request: Request, mip_approved_variables_file: str, selected_stream: str) -> List[Dict[str, str]]:
    """
    Get a list of all |MIP output variables| to process. The function first looks for the |Requested variables list|,
    either on the path supplied or in the proc directory and gets a list of active variable. This is then compared to
    the list of approved variables if an approved variables file has been supplied. If a selected_stream_id is
    supplied, variables are then filtered by stream, so that only variables in the selected stream are included for
    processing.

    :param request: Request containing all information to get variables for processing
    :type request: Request
    :param mip_approved_variables_file: The path to approved variables file output by CDDS quality control.
    :type mip_approved_variables_file: str
    :param selected_stream: The |Stream identifier| of the |MIP output variables| to be processed.
        If none, all variables will be processed.
    :type selected_stream: str
    :return: A list of dictionaries, each dictionary containing all the information specific to one
        |MIP output variable| required to archive the relevant |output netCDF files|.
    :rtype: List[Dict[str, str]]
    """
    logger = logging.getLogger(__name__)
    active_list = get_active_variables(requested_variables_file(request))
    approved_list = get_approved_variables(request, mip_approved_variables_file, selected_stream)

    # merge the active and approved variables lists
    approved_tuples = [(variable['variable_id'], variable['mip_table_id']) for variable in approved_list]
    variables = []
    for variable in active_list:
        active_tuple = variable['variable_id'], variable['mip_table_id']
        if active_tuple in approved_tuples:
            approved_var_info = approved_list[approved_tuples.index(active_tuple)]
            variable.update(None)
            variables += [variable]

    for variable_dict in variables:
        variable_dict.update(
            {'stream_id': variable_dict['stream'].split('/')[0]
             if '/' in variable_dict['stream'] else variable_dict['stream']}
        )

    if selected_stream:
        logger.info('Selecting variables to process from stream {ssid}.'.format(ssid=selected_stream))
        variables = [var_dict1 for var_dict1 in variables if var_dict1['stream_id'] == selected_stream]

    variable_str = '\n'.join('{mip_table_id}/{variable_id}'.format(**var) for var in variables)
    logger.debug('The following variables have been selected for archiving:\n {vars_str}'.format(vars_str=variable_str))
    return variables


def x_get_variables_to_process__mutmut_29(
        request: Request, mip_approved_variables_file: str, selected_stream: str) -> List[Dict[str, str]]:
    """
    Get a list of all |MIP output variables| to process. The function first looks for the |Requested variables list|,
    either on the path supplied or in the proc directory and gets a list of active variable. This is then compared to
    the list of approved variables if an approved variables file has been supplied. If a selected_stream_id is
    supplied, variables are then filtered by stream, so that only variables in the selected stream are included for
    processing.

    :param request: Request containing all information to get variables for processing
    :type request: Request
    :param mip_approved_variables_file: The path to approved variables file output by CDDS quality control.
    :type mip_approved_variables_file: str
    :param selected_stream: The |Stream identifier| of the |MIP output variables| to be processed.
        If none, all variables will be processed.
    :type selected_stream: str
    :return: A list of dictionaries, each dictionary containing all the information specific to one
        |MIP output variable| required to archive the relevant |output netCDF files|.
    :rtype: List[Dict[str, str]]
    """
    logger = logging.getLogger(__name__)
    active_list = get_active_variables(requested_variables_file(request))
    approved_list = get_approved_variables(request, mip_approved_variables_file, selected_stream)

    # merge the active and approved variables lists
    approved_tuples = [(variable['variable_id'], variable['mip_table_id']) for variable in approved_list]
    variables = []
    for variable in active_list:
        active_tuple = variable['variable_id'], variable['mip_table_id']
        if active_tuple in approved_tuples:
            approved_var_info = approved_list[approved_tuples.index(active_tuple)]
            variable.update(approved_var_info)
            variables = [variable]

    for variable_dict in variables:
        variable_dict.update(
            {'stream_id': variable_dict['stream'].split('/')[0]
             if '/' in variable_dict['stream'] else variable_dict['stream']}
        )

    if selected_stream:
        logger.info('Selecting variables to process from stream {ssid}.'.format(ssid=selected_stream))
        variables = [var_dict1 for var_dict1 in variables if var_dict1['stream_id'] == selected_stream]

    variable_str = '\n'.join('{mip_table_id}/{variable_id}'.format(**var) for var in variables)
    logger.debug('The following variables have been selected for archiving:\n {vars_str}'.format(vars_str=variable_str))
    return variables


def x_get_variables_to_process__mutmut_30(
        request: Request, mip_approved_variables_file: str, selected_stream: str) -> List[Dict[str, str]]:
    """
    Get a list of all |MIP output variables| to process. The function first looks for the |Requested variables list|,
    either on the path supplied or in the proc directory and gets a list of active variable. This is then compared to
    the list of approved variables if an approved variables file has been supplied. If a selected_stream_id is
    supplied, variables are then filtered by stream, so that only variables in the selected stream are included for
    processing.

    :param request: Request containing all information to get variables for processing
    :type request: Request
    :param mip_approved_variables_file: The path to approved variables file output by CDDS quality control.
    :type mip_approved_variables_file: str
    :param selected_stream: The |Stream identifier| of the |MIP output variables| to be processed.
        If none, all variables will be processed.
    :type selected_stream: str
    :return: A list of dictionaries, each dictionary containing all the information specific to one
        |MIP output variable| required to archive the relevant |output netCDF files|.
    :rtype: List[Dict[str, str]]
    """
    logger = logging.getLogger(__name__)
    active_list = get_active_variables(requested_variables_file(request))
    approved_list = get_approved_variables(request, mip_approved_variables_file, selected_stream)

    # merge the active and approved variables lists
    approved_tuples = [(variable['variable_id'], variable['mip_table_id']) for variable in approved_list]
    variables = []
    for variable in active_list:
        active_tuple = variable['variable_id'], variable['mip_table_id']
        if active_tuple in approved_tuples:
            approved_var_info = approved_list[approved_tuples.index(active_tuple)]
            variable.update(approved_var_info)
            variables -= [variable]

    for variable_dict in variables:
        variable_dict.update(
            {'stream_id': variable_dict['stream'].split('/')[0]
             if '/' in variable_dict['stream'] else variable_dict['stream']}
        )

    if selected_stream:
        logger.info('Selecting variables to process from stream {ssid}.'.format(ssid=selected_stream))
        variables = [var_dict1 for var_dict1 in variables if var_dict1['stream_id'] == selected_stream]

    variable_str = '\n'.join('{mip_table_id}/{variable_id}'.format(**var) for var in variables)
    logger.debug('The following variables have been selected for archiving:\n {vars_str}'.format(vars_str=variable_str))
    return variables


def x_get_variables_to_process__mutmut_31(
        request: Request, mip_approved_variables_file: str, selected_stream: str) -> List[Dict[str, str]]:
    """
    Get a list of all |MIP output variables| to process. The function first looks for the |Requested variables list|,
    either on the path supplied or in the proc directory and gets a list of active variable. This is then compared to
    the list of approved variables if an approved variables file has been supplied. If a selected_stream_id is
    supplied, variables are then filtered by stream, so that only variables in the selected stream are included for
    processing.

    :param request: Request containing all information to get variables for processing
    :type request: Request
    :param mip_approved_variables_file: The path to approved variables file output by CDDS quality control.
    :type mip_approved_variables_file: str
    :param selected_stream: The |Stream identifier| of the |MIP output variables| to be processed.
        If none, all variables will be processed.
    :type selected_stream: str
    :return: A list of dictionaries, each dictionary containing all the information specific to one
        |MIP output variable| required to archive the relevant |output netCDF files|.
    :rtype: List[Dict[str, str]]
    """
    logger = logging.getLogger(__name__)
    active_list = get_active_variables(requested_variables_file(request))
    approved_list = get_approved_variables(request, mip_approved_variables_file, selected_stream)

    # merge the active and approved variables lists
    approved_tuples = [(variable['variable_id'], variable['mip_table_id']) for variable in approved_list]
    variables = []
    for variable in active_list:
        active_tuple = variable['variable_id'], variable['mip_table_id']
        if active_tuple in approved_tuples:
            approved_var_info = approved_list[approved_tuples.index(active_tuple)]
            variable.update(approved_var_info)
            variables += [variable]

    for variable_dict in variables:
        variable_dict.update(
            None
        )

    if selected_stream:
        logger.info('Selecting variables to process from stream {ssid}.'.format(ssid=selected_stream))
        variables = [var_dict1 for var_dict1 in variables if var_dict1['stream_id'] == selected_stream]

    variable_str = '\n'.join('{mip_table_id}/{variable_id}'.format(**var) for var in variables)
    logger.debug('The following variables have been selected for archiving:\n {vars_str}'.format(vars_str=variable_str))
    return variables


def x_get_variables_to_process__mutmut_32(
        request: Request, mip_approved_variables_file: str, selected_stream: str) -> List[Dict[str, str]]:
    """
    Get a list of all |MIP output variables| to process. The function first looks for the |Requested variables list|,
    either on the path supplied or in the proc directory and gets a list of active variable. This is then compared to
    the list of approved variables if an approved variables file has been supplied. If a selected_stream_id is
    supplied, variables are then filtered by stream, so that only variables in the selected stream are included for
    processing.

    :param request: Request containing all information to get variables for processing
    :type request: Request
    :param mip_approved_variables_file: The path to approved variables file output by CDDS quality control.
    :type mip_approved_variables_file: str
    :param selected_stream: The |Stream identifier| of the |MIP output variables| to be processed.
        If none, all variables will be processed.
    :type selected_stream: str
    :return: A list of dictionaries, each dictionary containing all the information specific to one
        |MIP output variable| required to archive the relevant |output netCDF files|.
    :rtype: List[Dict[str, str]]
    """
    logger = logging.getLogger(__name__)
    active_list = get_active_variables(requested_variables_file(request))
    approved_list = get_approved_variables(request, mip_approved_variables_file, selected_stream)

    # merge the active and approved variables lists
    approved_tuples = [(variable['variable_id'], variable['mip_table_id']) for variable in approved_list]
    variables = []
    for variable in active_list:
        active_tuple = variable['variable_id'], variable['mip_table_id']
        if active_tuple in approved_tuples:
            approved_var_info = approved_list[approved_tuples.index(active_tuple)]
            variable.update(approved_var_info)
            variables += [variable]

    for variable_dict in variables:
        variable_dict.update(
            {'XXstream_idXX': variable_dict['stream'].split('/')[0]
             if '/' in variable_dict['stream'] else variable_dict['stream']}
        )

    if selected_stream:
        logger.info('Selecting variables to process from stream {ssid}.'.format(ssid=selected_stream))
        variables = [var_dict1 for var_dict1 in variables if var_dict1['stream_id'] == selected_stream]

    variable_str = '\n'.join('{mip_table_id}/{variable_id}'.format(**var) for var in variables)
    logger.debug('The following variables have been selected for archiving:\n {vars_str}'.format(vars_str=variable_str))
    return variables


def x_get_variables_to_process__mutmut_33(
        request: Request, mip_approved_variables_file: str, selected_stream: str) -> List[Dict[str, str]]:
    """
    Get a list of all |MIP output variables| to process. The function first looks for the |Requested variables list|,
    either on the path supplied or in the proc directory and gets a list of active variable. This is then compared to
    the list of approved variables if an approved variables file has been supplied. If a selected_stream_id is
    supplied, variables are then filtered by stream, so that only variables in the selected stream are included for
    processing.

    :param request: Request containing all information to get variables for processing
    :type request: Request
    :param mip_approved_variables_file: The path to approved variables file output by CDDS quality control.
    :type mip_approved_variables_file: str
    :param selected_stream: The |Stream identifier| of the |MIP output variables| to be processed.
        If none, all variables will be processed.
    :type selected_stream: str
    :return: A list of dictionaries, each dictionary containing all the information specific to one
        |MIP output variable| required to archive the relevant |output netCDF files|.
    :rtype: List[Dict[str, str]]
    """
    logger = logging.getLogger(__name__)
    active_list = get_active_variables(requested_variables_file(request))
    approved_list = get_approved_variables(request, mip_approved_variables_file, selected_stream)

    # merge the active and approved variables lists
    approved_tuples = [(variable['variable_id'], variable['mip_table_id']) for variable in approved_list]
    variables = []
    for variable in active_list:
        active_tuple = variable['variable_id'], variable['mip_table_id']
        if active_tuple in approved_tuples:
            approved_var_info = approved_list[approved_tuples.index(active_tuple)]
            variable.update(approved_var_info)
            variables += [variable]

    for variable_dict in variables:
        variable_dict.update(
            {'STREAM_ID': variable_dict['stream'].split('/')[0]
             if '/' in variable_dict['stream'] else variable_dict['stream']}
        )

    if selected_stream:
        logger.info('Selecting variables to process from stream {ssid}.'.format(ssid=selected_stream))
        variables = [var_dict1 for var_dict1 in variables if var_dict1['stream_id'] == selected_stream]

    variable_str = '\n'.join('{mip_table_id}/{variable_id}'.format(**var) for var in variables)
    logger.debug('The following variables have been selected for archiving:\n {vars_str}'.format(vars_str=variable_str))
    return variables


def x_get_variables_to_process__mutmut_34(
        request: Request, mip_approved_variables_file: str, selected_stream: str) -> List[Dict[str, str]]:
    """
    Get a list of all |MIP output variables| to process. The function first looks for the |Requested variables list|,
    either on the path supplied or in the proc directory and gets a list of active variable. This is then compared to
    the list of approved variables if an approved variables file has been supplied. If a selected_stream_id is
    supplied, variables are then filtered by stream, so that only variables in the selected stream are included for
    processing.

    :param request: Request containing all information to get variables for processing
    :type request: Request
    :param mip_approved_variables_file: The path to approved variables file output by CDDS quality control.
    :type mip_approved_variables_file: str
    :param selected_stream: The |Stream identifier| of the |MIP output variables| to be processed.
        If none, all variables will be processed.
    :type selected_stream: str
    :return: A list of dictionaries, each dictionary containing all the information specific to one
        |MIP output variable| required to archive the relevant |output netCDF files|.
    :rtype: List[Dict[str, str]]
    """
    logger = logging.getLogger(__name__)
    active_list = get_active_variables(requested_variables_file(request))
    approved_list = get_approved_variables(request, mip_approved_variables_file, selected_stream)

    # merge the active and approved variables lists
    approved_tuples = [(variable['variable_id'], variable['mip_table_id']) for variable in approved_list]
    variables = []
    for variable in active_list:
        active_tuple = variable['variable_id'], variable['mip_table_id']
        if active_tuple in approved_tuples:
            approved_var_info = approved_list[approved_tuples.index(active_tuple)]
            variable.update(approved_var_info)
            variables += [variable]

    for variable_dict in variables:
        variable_dict.update(
            {'stream_id': variable_dict['stream'].split(None)[0]
             if '/' in variable_dict['stream'] else variable_dict['stream']}
        )

    if selected_stream:
        logger.info('Selecting variables to process from stream {ssid}.'.format(ssid=selected_stream))
        variables = [var_dict1 for var_dict1 in variables if var_dict1['stream_id'] == selected_stream]

    variable_str = '\n'.join('{mip_table_id}/{variable_id}'.format(**var) for var in variables)
    logger.debug('The following variables have been selected for archiving:\n {vars_str}'.format(vars_str=variable_str))
    return variables


def x_get_variables_to_process__mutmut_35(
        request: Request, mip_approved_variables_file: str, selected_stream: str) -> List[Dict[str, str]]:
    """
    Get a list of all |MIP output variables| to process. The function first looks for the |Requested variables list|,
    either on the path supplied or in the proc directory and gets a list of active variable. This is then compared to
    the list of approved variables if an approved variables file has been supplied. If a selected_stream_id is
    supplied, variables are then filtered by stream, so that only variables in the selected stream are included for
    processing.

    :param request: Request containing all information to get variables for processing
    :type request: Request
    :param mip_approved_variables_file: The path to approved variables file output by CDDS quality control.
    :type mip_approved_variables_file: str
    :param selected_stream: The |Stream identifier| of the |MIP output variables| to be processed.
        If none, all variables will be processed.
    :type selected_stream: str
    :return: A list of dictionaries, each dictionary containing all the information specific to one
        |MIP output variable| required to archive the relevant |output netCDF files|.
    :rtype: List[Dict[str, str]]
    """
    logger = logging.getLogger(__name__)
    active_list = get_active_variables(requested_variables_file(request))
    approved_list = get_approved_variables(request, mip_approved_variables_file, selected_stream)

    # merge the active and approved variables lists
    approved_tuples = [(variable['variable_id'], variable['mip_table_id']) for variable in approved_list]
    variables = []
    for variable in active_list:
        active_tuple = variable['variable_id'], variable['mip_table_id']
        if active_tuple in approved_tuples:
            approved_var_info = approved_list[approved_tuples.index(active_tuple)]
            variable.update(approved_var_info)
            variables += [variable]

    for variable_dict in variables:
        variable_dict.update(
            {'stream_id': variable_dict['XXstreamXX'].split('/')[0]
             if '/' in variable_dict['stream'] else variable_dict['stream']}
        )

    if selected_stream:
        logger.info('Selecting variables to process from stream {ssid}.'.format(ssid=selected_stream))
        variables = [var_dict1 for var_dict1 in variables if var_dict1['stream_id'] == selected_stream]

    variable_str = '\n'.join('{mip_table_id}/{variable_id}'.format(**var) for var in variables)
    logger.debug('The following variables have been selected for archiving:\n {vars_str}'.format(vars_str=variable_str))
    return variables


def x_get_variables_to_process__mutmut_36(
        request: Request, mip_approved_variables_file: str, selected_stream: str) -> List[Dict[str, str]]:
    """
    Get a list of all |MIP output variables| to process. The function first looks for the |Requested variables list|,
    either on the path supplied or in the proc directory and gets a list of active variable. This is then compared to
    the list of approved variables if an approved variables file has been supplied. If a selected_stream_id is
    supplied, variables are then filtered by stream, so that only variables in the selected stream are included for
    processing.

    :param request: Request containing all information to get variables for processing
    :type request: Request
    :param mip_approved_variables_file: The path to approved variables file output by CDDS quality control.
    :type mip_approved_variables_file: str
    :param selected_stream: The |Stream identifier| of the |MIP output variables| to be processed.
        If none, all variables will be processed.
    :type selected_stream: str
    :return: A list of dictionaries, each dictionary containing all the information specific to one
        |MIP output variable| required to archive the relevant |output netCDF files|.
    :rtype: List[Dict[str, str]]
    """
    logger = logging.getLogger(__name__)
    active_list = get_active_variables(requested_variables_file(request))
    approved_list = get_approved_variables(request, mip_approved_variables_file, selected_stream)

    # merge the active and approved variables lists
    approved_tuples = [(variable['variable_id'], variable['mip_table_id']) for variable in approved_list]
    variables = []
    for variable in active_list:
        active_tuple = variable['variable_id'], variable['mip_table_id']
        if active_tuple in approved_tuples:
            approved_var_info = approved_list[approved_tuples.index(active_tuple)]
            variable.update(approved_var_info)
            variables += [variable]

    for variable_dict in variables:
        variable_dict.update(
            {'stream_id': variable_dict['STREAM'].split('/')[0]
             if '/' in variable_dict['stream'] else variable_dict['stream']}
        )

    if selected_stream:
        logger.info('Selecting variables to process from stream {ssid}.'.format(ssid=selected_stream))
        variables = [var_dict1 for var_dict1 in variables if var_dict1['stream_id'] == selected_stream]

    variable_str = '\n'.join('{mip_table_id}/{variable_id}'.format(**var) for var in variables)
    logger.debug('The following variables have been selected for archiving:\n {vars_str}'.format(vars_str=variable_str))
    return variables


def x_get_variables_to_process__mutmut_37(
        request: Request, mip_approved_variables_file: str, selected_stream: str) -> List[Dict[str, str]]:
    """
    Get a list of all |MIP output variables| to process. The function first looks for the |Requested variables list|,
    either on the path supplied or in the proc directory and gets a list of active variable. This is then compared to
    the list of approved variables if an approved variables file has been supplied. If a selected_stream_id is
    supplied, variables are then filtered by stream, so that only variables in the selected stream are included for
    processing.

    :param request: Request containing all information to get variables for processing
    :type request: Request
    :param mip_approved_variables_file: The path to approved variables file output by CDDS quality control.
    :type mip_approved_variables_file: str
    :param selected_stream: The |Stream identifier| of the |MIP output variables| to be processed.
        If none, all variables will be processed.
    :type selected_stream: str
    :return: A list of dictionaries, each dictionary containing all the information specific to one
        |MIP output variable| required to archive the relevant |output netCDF files|.
    :rtype: List[Dict[str, str]]
    """
    logger = logging.getLogger(__name__)
    active_list = get_active_variables(requested_variables_file(request))
    approved_list = get_approved_variables(request, mip_approved_variables_file, selected_stream)

    # merge the active and approved variables lists
    approved_tuples = [(variable['variable_id'], variable['mip_table_id']) for variable in approved_list]
    variables = []
    for variable in active_list:
        active_tuple = variable['variable_id'], variable['mip_table_id']
        if active_tuple in approved_tuples:
            approved_var_info = approved_list[approved_tuples.index(active_tuple)]
            variable.update(approved_var_info)
            variables += [variable]

    for variable_dict in variables:
        variable_dict.update(
            {'stream_id': variable_dict['stream'].split('XX/XX')[0]
             if '/' in variable_dict['stream'] else variable_dict['stream']}
        )

    if selected_stream:
        logger.info('Selecting variables to process from stream {ssid}.'.format(ssid=selected_stream))
        variables = [var_dict1 for var_dict1 in variables if var_dict1['stream_id'] == selected_stream]

    variable_str = '\n'.join('{mip_table_id}/{variable_id}'.format(**var) for var in variables)
    logger.debug('The following variables have been selected for archiving:\n {vars_str}'.format(vars_str=variable_str))
    return variables


def x_get_variables_to_process__mutmut_38(
        request: Request, mip_approved_variables_file: str, selected_stream: str) -> List[Dict[str, str]]:
    """
    Get a list of all |MIP output variables| to process. The function first looks for the |Requested variables list|,
    either on the path supplied or in the proc directory and gets a list of active variable. This is then compared to
    the list of approved variables if an approved variables file has been supplied. If a selected_stream_id is
    supplied, variables are then filtered by stream, so that only variables in the selected stream are included for
    processing.

    :param request: Request containing all information to get variables for processing
    :type request: Request
    :param mip_approved_variables_file: The path to approved variables file output by CDDS quality control.
    :type mip_approved_variables_file: str
    :param selected_stream: The |Stream identifier| of the |MIP output variables| to be processed.
        If none, all variables will be processed.
    :type selected_stream: str
    :return: A list of dictionaries, each dictionary containing all the information specific to one
        |MIP output variable| required to archive the relevant |output netCDF files|.
    :rtype: List[Dict[str, str]]
    """
    logger = logging.getLogger(__name__)
    active_list = get_active_variables(requested_variables_file(request))
    approved_list = get_approved_variables(request, mip_approved_variables_file, selected_stream)

    # merge the active and approved variables lists
    approved_tuples = [(variable['variable_id'], variable['mip_table_id']) for variable in approved_list]
    variables = []
    for variable in active_list:
        active_tuple = variable['variable_id'], variable['mip_table_id']
        if active_tuple in approved_tuples:
            approved_var_info = approved_list[approved_tuples.index(active_tuple)]
            variable.update(approved_var_info)
            variables += [variable]

    for variable_dict in variables:
        variable_dict.update(
            {'stream_id': variable_dict['stream'].split('/')[1]
             if '/' in variable_dict['stream'] else variable_dict['stream']}
        )

    if selected_stream:
        logger.info('Selecting variables to process from stream {ssid}.'.format(ssid=selected_stream))
        variables = [var_dict1 for var_dict1 in variables if var_dict1['stream_id'] == selected_stream]

    variable_str = '\n'.join('{mip_table_id}/{variable_id}'.format(**var) for var in variables)
    logger.debug('The following variables have been selected for archiving:\n {vars_str}'.format(vars_str=variable_str))
    return variables


def x_get_variables_to_process__mutmut_39(
        request: Request, mip_approved_variables_file: str, selected_stream: str) -> List[Dict[str, str]]:
    """
    Get a list of all |MIP output variables| to process. The function first looks for the |Requested variables list|,
    either on the path supplied or in the proc directory and gets a list of active variable. This is then compared to
    the list of approved variables if an approved variables file has been supplied. If a selected_stream_id is
    supplied, variables are then filtered by stream, so that only variables in the selected stream are included for
    processing.

    :param request: Request containing all information to get variables for processing
    :type request: Request
    :param mip_approved_variables_file: The path to approved variables file output by CDDS quality control.
    :type mip_approved_variables_file: str
    :param selected_stream: The |Stream identifier| of the |MIP output variables| to be processed.
        If none, all variables will be processed.
    :type selected_stream: str
    :return: A list of dictionaries, each dictionary containing all the information specific to one
        |MIP output variable| required to archive the relevant |output netCDF files|.
    :rtype: List[Dict[str, str]]
    """
    logger = logging.getLogger(__name__)
    active_list = get_active_variables(requested_variables_file(request))
    approved_list = get_approved_variables(request, mip_approved_variables_file, selected_stream)

    # merge the active and approved variables lists
    approved_tuples = [(variable['variable_id'], variable['mip_table_id']) for variable in approved_list]
    variables = []
    for variable in active_list:
        active_tuple = variable['variable_id'], variable['mip_table_id']
        if active_tuple in approved_tuples:
            approved_var_info = approved_list[approved_tuples.index(active_tuple)]
            variable.update(approved_var_info)
            variables += [variable]

    for variable_dict in variables:
        variable_dict.update(
            {'stream_id': variable_dict['stream'].split('/')[0]
             if 'XX/XX' in variable_dict['stream'] else variable_dict['stream']}
        )

    if selected_stream:
        logger.info('Selecting variables to process from stream {ssid}.'.format(ssid=selected_stream))
        variables = [var_dict1 for var_dict1 in variables if var_dict1['stream_id'] == selected_stream]

    variable_str = '\n'.join('{mip_table_id}/{variable_id}'.format(**var) for var in variables)
    logger.debug('The following variables have been selected for archiving:\n {vars_str}'.format(vars_str=variable_str))
    return variables


def x_get_variables_to_process__mutmut_40(
        request: Request, mip_approved_variables_file: str, selected_stream: str) -> List[Dict[str, str]]:
    """
    Get a list of all |MIP output variables| to process. The function first looks for the |Requested variables list|,
    either on the path supplied or in the proc directory and gets a list of active variable. This is then compared to
    the list of approved variables if an approved variables file has been supplied. If a selected_stream_id is
    supplied, variables are then filtered by stream, so that only variables in the selected stream are included for
    processing.

    :param request: Request containing all information to get variables for processing
    :type request: Request
    :param mip_approved_variables_file: The path to approved variables file output by CDDS quality control.
    :type mip_approved_variables_file: str
    :param selected_stream: The |Stream identifier| of the |MIP output variables| to be processed.
        If none, all variables will be processed.
    :type selected_stream: str
    :return: A list of dictionaries, each dictionary containing all the information specific to one
        |MIP output variable| required to archive the relevant |output netCDF files|.
    :rtype: List[Dict[str, str]]
    """
    logger = logging.getLogger(__name__)
    active_list = get_active_variables(requested_variables_file(request))
    approved_list = get_approved_variables(request, mip_approved_variables_file, selected_stream)

    # merge the active and approved variables lists
    approved_tuples = [(variable['variable_id'], variable['mip_table_id']) for variable in approved_list]
    variables = []
    for variable in active_list:
        active_tuple = variable['variable_id'], variable['mip_table_id']
        if active_tuple in approved_tuples:
            approved_var_info = approved_list[approved_tuples.index(active_tuple)]
            variable.update(approved_var_info)
            variables += [variable]

    for variable_dict in variables:
        variable_dict.update(
            {'stream_id': variable_dict['stream'].split('/')[0]
             if '/' not in variable_dict['stream'] else variable_dict['stream']}
        )

    if selected_stream:
        logger.info('Selecting variables to process from stream {ssid}.'.format(ssid=selected_stream))
        variables = [var_dict1 for var_dict1 in variables if var_dict1['stream_id'] == selected_stream]

    variable_str = '\n'.join('{mip_table_id}/{variable_id}'.format(**var) for var in variables)
    logger.debug('The following variables have been selected for archiving:\n {vars_str}'.format(vars_str=variable_str))
    return variables


def x_get_variables_to_process__mutmut_41(
        request: Request, mip_approved_variables_file: str, selected_stream: str) -> List[Dict[str, str]]:
    """
    Get a list of all |MIP output variables| to process. The function first looks for the |Requested variables list|,
    either on the path supplied or in the proc directory and gets a list of active variable. This is then compared to
    the list of approved variables if an approved variables file has been supplied. If a selected_stream_id is
    supplied, variables are then filtered by stream, so that only variables in the selected stream are included for
    processing.

    :param request: Request containing all information to get variables for processing
    :type request: Request
    :param mip_approved_variables_file: The path to approved variables file output by CDDS quality control.
    :type mip_approved_variables_file: str
    :param selected_stream: The |Stream identifier| of the |MIP output variables| to be processed.
        If none, all variables will be processed.
    :type selected_stream: str
    :return: A list of dictionaries, each dictionary containing all the information specific to one
        |MIP output variable| required to archive the relevant |output netCDF files|.
    :rtype: List[Dict[str, str]]
    """
    logger = logging.getLogger(__name__)
    active_list = get_active_variables(requested_variables_file(request))
    approved_list = get_approved_variables(request, mip_approved_variables_file, selected_stream)

    # merge the active and approved variables lists
    approved_tuples = [(variable['variable_id'], variable['mip_table_id']) for variable in approved_list]
    variables = []
    for variable in active_list:
        active_tuple = variable['variable_id'], variable['mip_table_id']
        if active_tuple in approved_tuples:
            approved_var_info = approved_list[approved_tuples.index(active_tuple)]
            variable.update(approved_var_info)
            variables += [variable]

    for variable_dict in variables:
        variable_dict.update(
            {'stream_id': variable_dict['stream'].split('/')[0]
             if '/' in variable_dict['XXstreamXX'] else variable_dict['stream']}
        )

    if selected_stream:
        logger.info('Selecting variables to process from stream {ssid}.'.format(ssid=selected_stream))
        variables = [var_dict1 for var_dict1 in variables if var_dict1['stream_id'] == selected_stream]

    variable_str = '\n'.join('{mip_table_id}/{variable_id}'.format(**var) for var in variables)
    logger.debug('The following variables have been selected for archiving:\n {vars_str}'.format(vars_str=variable_str))
    return variables


def x_get_variables_to_process__mutmut_42(
        request: Request, mip_approved_variables_file: str, selected_stream: str) -> List[Dict[str, str]]:
    """
    Get a list of all |MIP output variables| to process. The function first looks for the |Requested variables list|,
    either on the path supplied or in the proc directory and gets a list of active variable. This is then compared to
    the list of approved variables if an approved variables file has been supplied. If a selected_stream_id is
    supplied, variables are then filtered by stream, so that only variables in the selected stream are included for
    processing.

    :param request: Request containing all information to get variables for processing
    :type request: Request
    :param mip_approved_variables_file: The path to approved variables file output by CDDS quality control.
    :type mip_approved_variables_file: str
    :param selected_stream: The |Stream identifier| of the |MIP output variables| to be processed.
        If none, all variables will be processed.
    :type selected_stream: str
    :return: A list of dictionaries, each dictionary containing all the information specific to one
        |MIP output variable| required to archive the relevant |output netCDF files|.
    :rtype: List[Dict[str, str]]
    """
    logger = logging.getLogger(__name__)
    active_list = get_active_variables(requested_variables_file(request))
    approved_list = get_approved_variables(request, mip_approved_variables_file, selected_stream)

    # merge the active and approved variables lists
    approved_tuples = [(variable['variable_id'], variable['mip_table_id']) for variable in approved_list]
    variables = []
    for variable in active_list:
        active_tuple = variable['variable_id'], variable['mip_table_id']
        if active_tuple in approved_tuples:
            approved_var_info = approved_list[approved_tuples.index(active_tuple)]
            variable.update(approved_var_info)
            variables += [variable]

    for variable_dict in variables:
        variable_dict.update(
            {'stream_id': variable_dict['stream'].split('/')[0]
             if '/' in variable_dict['STREAM'] else variable_dict['stream']}
        )

    if selected_stream:
        logger.info('Selecting variables to process from stream {ssid}.'.format(ssid=selected_stream))
        variables = [var_dict1 for var_dict1 in variables if var_dict1['stream_id'] == selected_stream]

    variable_str = '\n'.join('{mip_table_id}/{variable_id}'.format(**var) for var in variables)
    logger.debug('The following variables have been selected for archiving:\n {vars_str}'.format(vars_str=variable_str))
    return variables


def x_get_variables_to_process__mutmut_43(
        request: Request, mip_approved_variables_file: str, selected_stream: str) -> List[Dict[str, str]]:
    """
    Get a list of all |MIP output variables| to process. The function first looks for the |Requested variables list|,
    either on the path supplied or in the proc directory and gets a list of active variable. This is then compared to
    the list of approved variables if an approved variables file has been supplied. If a selected_stream_id is
    supplied, variables are then filtered by stream, so that only variables in the selected stream are included for
    processing.

    :param request: Request containing all information to get variables for processing
    :type request: Request
    :param mip_approved_variables_file: The path to approved variables file output by CDDS quality control.
    :type mip_approved_variables_file: str
    :param selected_stream: The |Stream identifier| of the |MIP output variables| to be processed.
        If none, all variables will be processed.
    :type selected_stream: str
    :return: A list of dictionaries, each dictionary containing all the information specific to one
        |MIP output variable| required to archive the relevant |output netCDF files|.
    :rtype: List[Dict[str, str]]
    """
    logger = logging.getLogger(__name__)
    active_list = get_active_variables(requested_variables_file(request))
    approved_list = get_approved_variables(request, mip_approved_variables_file, selected_stream)

    # merge the active and approved variables lists
    approved_tuples = [(variable['variable_id'], variable['mip_table_id']) for variable in approved_list]
    variables = []
    for variable in active_list:
        active_tuple = variable['variable_id'], variable['mip_table_id']
        if active_tuple in approved_tuples:
            approved_var_info = approved_list[approved_tuples.index(active_tuple)]
            variable.update(approved_var_info)
            variables += [variable]

    for variable_dict in variables:
        variable_dict.update(
            {'stream_id': variable_dict['stream'].split('/')[0]
             if '/' in variable_dict['stream'] else variable_dict['XXstreamXX']}
        )

    if selected_stream:
        logger.info('Selecting variables to process from stream {ssid}.'.format(ssid=selected_stream))
        variables = [var_dict1 for var_dict1 in variables if var_dict1['stream_id'] == selected_stream]

    variable_str = '\n'.join('{mip_table_id}/{variable_id}'.format(**var) for var in variables)
    logger.debug('The following variables have been selected for archiving:\n {vars_str}'.format(vars_str=variable_str))
    return variables


def x_get_variables_to_process__mutmut_44(
        request: Request, mip_approved_variables_file: str, selected_stream: str) -> List[Dict[str, str]]:
    """
    Get a list of all |MIP output variables| to process. The function first looks for the |Requested variables list|,
    either on the path supplied or in the proc directory and gets a list of active variable. This is then compared to
    the list of approved variables if an approved variables file has been supplied. If a selected_stream_id is
    supplied, variables are then filtered by stream, so that only variables in the selected stream are included for
    processing.

    :param request: Request containing all information to get variables for processing
    :type request: Request
    :param mip_approved_variables_file: The path to approved variables file output by CDDS quality control.
    :type mip_approved_variables_file: str
    :param selected_stream: The |Stream identifier| of the |MIP output variables| to be processed.
        If none, all variables will be processed.
    :type selected_stream: str
    :return: A list of dictionaries, each dictionary containing all the information specific to one
        |MIP output variable| required to archive the relevant |output netCDF files|.
    :rtype: List[Dict[str, str]]
    """
    logger = logging.getLogger(__name__)
    active_list = get_active_variables(requested_variables_file(request))
    approved_list = get_approved_variables(request, mip_approved_variables_file, selected_stream)

    # merge the active and approved variables lists
    approved_tuples = [(variable['variable_id'], variable['mip_table_id']) for variable in approved_list]
    variables = []
    for variable in active_list:
        active_tuple = variable['variable_id'], variable['mip_table_id']
        if active_tuple in approved_tuples:
            approved_var_info = approved_list[approved_tuples.index(active_tuple)]
            variable.update(approved_var_info)
            variables += [variable]

    for variable_dict in variables:
        variable_dict.update(
            {'stream_id': variable_dict['stream'].split('/')[0]
             if '/' in variable_dict['stream'] else variable_dict['STREAM']}
        )

    if selected_stream:
        logger.info('Selecting variables to process from stream {ssid}.'.format(ssid=selected_stream))
        variables = [var_dict1 for var_dict1 in variables if var_dict1['stream_id'] == selected_stream]

    variable_str = '\n'.join('{mip_table_id}/{variable_id}'.format(**var) for var in variables)
    logger.debug('The following variables have been selected for archiving:\n {vars_str}'.format(vars_str=variable_str))
    return variables


def x_get_variables_to_process__mutmut_45(
        request: Request, mip_approved_variables_file: str, selected_stream: str) -> List[Dict[str, str]]:
    """
    Get a list of all |MIP output variables| to process. The function first looks for the |Requested variables list|,
    either on the path supplied or in the proc directory and gets a list of active variable. This is then compared to
    the list of approved variables if an approved variables file has been supplied. If a selected_stream_id is
    supplied, variables are then filtered by stream, so that only variables in the selected stream are included for
    processing.

    :param request: Request containing all information to get variables for processing
    :type request: Request
    :param mip_approved_variables_file: The path to approved variables file output by CDDS quality control.
    :type mip_approved_variables_file: str
    :param selected_stream: The |Stream identifier| of the |MIP output variables| to be processed.
        If none, all variables will be processed.
    :type selected_stream: str
    :return: A list of dictionaries, each dictionary containing all the information specific to one
        |MIP output variable| required to archive the relevant |output netCDF files|.
    :rtype: List[Dict[str, str]]
    """
    logger = logging.getLogger(__name__)
    active_list = get_active_variables(requested_variables_file(request))
    approved_list = get_approved_variables(request, mip_approved_variables_file, selected_stream)

    # merge the active and approved variables lists
    approved_tuples = [(variable['variable_id'], variable['mip_table_id']) for variable in approved_list]
    variables = []
    for variable in active_list:
        active_tuple = variable['variable_id'], variable['mip_table_id']
        if active_tuple in approved_tuples:
            approved_var_info = approved_list[approved_tuples.index(active_tuple)]
            variable.update(approved_var_info)
            variables += [variable]

    for variable_dict in variables:
        variable_dict.update(
            {'stream_id': variable_dict['stream'].split('/')[0]
             if '/' in variable_dict['stream'] else variable_dict['stream']}
        )

    if selected_stream:
        logger.info(None)
        variables = [var_dict1 for var_dict1 in variables if var_dict1['stream_id'] == selected_stream]

    variable_str = '\n'.join('{mip_table_id}/{variable_id}'.format(**var) for var in variables)
    logger.debug('The following variables have been selected for archiving:\n {vars_str}'.format(vars_str=variable_str))
    return variables


def x_get_variables_to_process__mutmut_46(
        request: Request, mip_approved_variables_file: str, selected_stream: str) -> List[Dict[str, str]]:
    """
    Get a list of all |MIP output variables| to process. The function first looks for the |Requested variables list|,
    either on the path supplied or in the proc directory and gets a list of active variable. This is then compared to
    the list of approved variables if an approved variables file has been supplied. If a selected_stream_id is
    supplied, variables are then filtered by stream, so that only variables in the selected stream are included for
    processing.

    :param request: Request containing all information to get variables for processing
    :type request: Request
    :param mip_approved_variables_file: The path to approved variables file output by CDDS quality control.
    :type mip_approved_variables_file: str
    :param selected_stream: The |Stream identifier| of the |MIP output variables| to be processed.
        If none, all variables will be processed.
    :type selected_stream: str
    :return: A list of dictionaries, each dictionary containing all the information specific to one
        |MIP output variable| required to archive the relevant |output netCDF files|.
    :rtype: List[Dict[str, str]]
    """
    logger = logging.getLogger(__name__)
    active_list = get_active_variables(requested_variables_file(request))
    approved_list = get_approved_variables(request, mip_approved_variables_file, selected_stream)

    # merge the active and approved variables lists
    approved_tuples = [(variable['variable_id'], variable['mip_table_id']) for variable in approved_list]
    variables = []
    for variable in active_list:
        active_tuple = variable['variable_id'], variable['mip_table_id']
        if active_tuple in approved_tuples:
            approved_var_info = approved_list[approved_tuples.index(active_tuple)]
            variable.update(approved_var_info)
            variables += [variable]

    for variable_dict in variables:
        variable_dict.update(
            {'stream_id': variable_dict['stream'].split('/')[0]
             if '/' in variable_dict['stream'] else variable_dict['stream']}
        )

    if selected_stream:
        logger.info('Selecting variables to process from stream {ssid}.'.format(ssid=None))
        variables = [var_dict1 for var_dict1 in variables if var_dict1['stream_id'] == selected_stream]

    variable_str = '\n'.join('{mip_table_id}/{variable_id}'.format(**var) for var in variables)
    logger.debug('The following variables have been selected for archiving:\n {vars_str}'.format(vars_str=variable_str))
    return variables


def x_get_variables_to_process__mutmut_47(
        request: Request, mip_approved_variables_file: str, selected_stream: str) -> List[Dict[str, str]]:
    """
    Get a list of all |MIP output variables| to process. The function first looks for the |Requested variables list|,
    either on the path supplied or in the proc directory and gets a list of active variable. This is then compared to
    the list of approved variables if an approved variables file has been supplied. If a selected_stream_id is
    supplied, variables are then filtered by stream, so that only variables in the selected stream are included for
    processing.

    :param request: Request containing all information to get variables for processing
    :type request: Request
    :param mip_approved_variables_file: The path to approved variables file output by CDDS quality control.
    :type mip_approved_variables_file: str
    :param selected_stream: The |Stream identifier| of the |MIP output variables| to be processed.
        If none, all variables will be processed.
    :type selected_stream: str
    :return: A list of dictionaries, each dictionary containing all the information specific to one
        |MIP output variable| required to archive the relevant |output netCDF files|.
    :rtype: List[Dict[str, str]]
    """
    logger = logging.getLogger(__name__)
    active_list = get_active_variables(requested_variables_file(request))
    approved_list = get_approved_variables(request, mip_approved_variables_file, selected_stream)

    # merge the active and approved variables lists
    approved_tuples = [(variable['variable_id'], variable['mip_table_id']) for variable in approved_list]
    variables = []
    for variable in active_list:
        active_tuple = variable['variable_id'], variable['mip_table_id']
        if active_tuple in approved_tuples:
            approved_var_info = approved_list[approved_tuples.index(active_tuple)]
            variable.update(approved_var_info)
            variables += [variable]

    for variable_dict in variables:
        variable_dict.update(
            {'stream_id': variable_dict['stream'].split('/')[0]
             if '/' in variable_dict['stream'] else variable_dict['stream']}
        )

    if selected_stream:
        logger.info('XXSelecting variables to process from stream {ssid}.XX'.format(ssid=selected_stream))
        variables = [var_dict1 for var_dict1 in variables if var_dict1['stream_id'] == selected_stream]

    variable_str = '\n'.join('{mip_table_id}/{variable_id}'.format(**var) for var in variables)
    logger.debug('The following variables have been selected for archiving:\n {vars_str}'.format(vars_str=variable_str))
    return variables


def x_get_variables_to_process__mutmut_48(
        request: Request, mip_approved_variables_file: str, selected_stream: str) -> List[Dict[str, str]]:
    """
    Get a list of all |MIP output variables| to process. The function first looks for the |Requested variables list|,
    either on the path supplied or in the proc directory and gets a list of active variable. This is then compared to
    the list of approved variables if an approved variables file has been supplied. If a selected_stream_id is
    supplied, variables are then filtered by stream, so that only variables in the selected stream are included for
    processing.

    :param request: Request containing all information to get variables for processing
    :type request: Request
    :param mip_approved_variables_file: The path to approved variables file output by CDDS quality control.
    :type mip_approved_variables_file: str
    :param selected_stream: The |Stream identifier| of the |MIP output variables| to be processed.
        If none, all variables will be processed.
    :type selected_stream: str
    :return: A list of dictionaries, each dictionary containing all the information specific to one
        |MIP output variable| required to archive the relevant |output netCDF files|.
    :rtype: List[Dict[str, str]]
    """
    logger = logging.getLogger(__name__)
    active_list = get_active_variables(requested_variables_file(request))
    approved_list = get_approved_variables(request, mip_approved_variables_file, selected_stream)

    # merge the active and approved variables lists
    approved_tuples = [(variable['variable_id'], variable['mip_table_id']) for variable in approved_list]
    variables = []
    for variable in active_list:
        active_tuple = variable['variable_id'], variable['mip_table_id']
        if active_tuple in approved_tuples:
            approved_var_info = approved_list[approved_tuples.index(active_tuple)]
            variable.update(approved_var_info)
            variables += [variable]

    for variable_dict in variables:
        variable_dict.update(
            {'stream_id': variable_dict['stream'].split('/')[0]
             if '/' in variable_dict['stream'] else variable_dict['stream']}
        )

    if selected_stream:
        logger.info('selecting variables to process from stream {ssid}.'.format(ssid=selected_stream))
        variables = [var_dict1 for var_dict1 in variables if var_dict1['stream_id'] == selected_stream]

    variable_str = '\n'.join('{mip_table_id}/{variable_id}'.format(**var) for var in variables)
    logger.debug('The following variables have been selected for archiving:\n {vars_str}'.format(vars_str=variable_str))
    return variables


def x_get_variables_to_process__mutmut_49(
        request: Request, mip_approved_variables_file: str, selected_stream: str) -> List[Dict[str, str]]:
    """
    Get a list of all |MIP output variables| to process. The function first looks for the |Requested variables list|,
    either on the path supplied or in the proc directory and gets a list of active variable. This is then compared to
    the list of approved variables if an approved variables file has been supplied. If a selected_stream_id is
    supplied, variables are then filtered by stream, so that only variables in the selected stream are included for
    processing.

    :param request: Request containing all information to get variables for processing
    :type request: Request
    :param mip_approved_variables_file: The path to approved variables file output by CDDS quality control.
    :type mip_approved_variables_file: str
    :param selected_stream: The |Stream identifier| of the |MIP output variables| to be processed.
        If none, all variables will be processed.
    :type selected_stream: str
    :return: A list of dictionaries, each dictionary containing all the information specific to one
        |MIP output variable| required to archive the relevant |output netCDF files|.
    :rtype: List[Dict[str, str]]
    """
    logger = logging.getLogger(__name__)
    active_list = get_active_variables(requested_variables_file(request))
    approved_list = get_approved_variables(request, mip_approved_variables_file, selected_stream)

    # merge the active and approved variables lists
    approved_tuples = [(variable['variable_id'], variable['mip_table_id']) for variable in approved_list]
    variables = []
    for variable in active_list:
        active_tuple = variable['variable_id'], variable['mip_table_id']
        if active_tuple in approved_tuples:
            approved_var_info = approved_list[approved_tuples.index(active_tuple)]
            variable.update(approved_var_info)
            variables += [variable]

    for variable_dict in variables:
        variable_dict.update(
            {'stream_id': variable_dict['stream'].split('/')[0]
             if '/' in variable_dict['stream'] else variable_dict['stream']}
        )

    if selected_stream:
        logger.info('SELECTING VARIABLES TO PROCESS FROM STREAM {SSID}.'.format(ssid=selected_stream))
        variables = [var_dict1 for var_dict1 in variables if var_dict1['stream_id'] == selected_stream]

    variable_str = '\n'.join('{mip_table_id}/{variable_id}'.format(**var) for var in variables)
    logger.debug('The following variables have been selected for archiving:\n {vars_str}'.format(vars_str=variable_str))
    return variables


def x_get_variables_to_process__mutmut_50(
        request: Request, mip_approved_variables_file: str, selected_stream: str) -> List[Dict[str, str]]:
    """
    Get a list of all |MIP output variables| to process. The function first looks for the |Requested variables list|,
    either on the path supplied or in the proc directory and gets a list of active variable. This is then compared to
    the list of approved variables if an approved variables file has been supplied. If a selected_stream_id is
    supplied, variables are then filtered by stream, so that only variables in the selected stream are included for
    processing.

    :param request: Request containing all information to get variables for processing
    :type request: Request
    :param mip_approved_variables_file: The path to approved variables file output by CDDS quality control.
    :type mip_approved_variables_file: str
    :param selected_stream: The |Stream identifier| of the |MIP output variables| to be processed.
        If none, all variables will be processed.
    :type selected_stream: str
    :return: A list of dictionaries, each dictionary containing all the information specific to one
        |MIP output variable| required to archive the relevant |output netCDF files|.
    :rtype: List[Dict[str, str]]
    """
    logger = logging.getLogger(__name__)
    active_list = get_active_variables(requested_variables_file(request))
    approved_list = get_approved_variables(request, mip_approved_variables_file, selected_stream)

    # merge the active and approved variables lists
    approved_tuples = [(variable['variable_id'], variable['mip_table_id']) for variable in approved_list]
    variables = []
    for variable in active_list:
        active_tuple = variable['variable_id'], variable['mip_table_id']
        if active_tuple in approved_tuples:
            approved_var_info = approved_list[approved_tuples.index(active_tuple)]
            variable.update(approved_var_info)
            variables += [variable]

    for variable_dict in variables:
        variable_dict.update(
            {'stream_id': variable_dict['stream'].split('/')[0]
             if '/' in variable_dict['stream'] else variable_dict['stream']}
        )

    if selected_stream:
        logger.info('Selecting variables to process from stream {ssid}.'.format(ssid=selected_stream))
        variables = None

    variable_str = '\n'.join('{mip_table_id}/{variable_id}'.format(**var) for var in variables)
    logger.debug('The following variables have been selected for archiving:\n {vars_str}'.format(vars_str=variable_str))
    return variables


def x_get_variables_to_process__mutmut_51(
        request: Request, mip_approved_variables_file: str, selected_stream: str) -> List[Dict[str, str]]:
    """
    Get a list of all |MIP output variables| to process. The function first looks for the |Requested variables list|,
    either on the path supplied or in the proc directory and gets a list of active variable. This is then compared to
    the list of approved variables if an approved variables file has been supplied. If a selected_stream_id is
    supplied, variables are then filtered by stream, so that only variables in the selected stream are included for
    processing.

    :param request: Request containing all information to get variables for processing
    :type request: Request
    :param mip_approved_variables_file: The path to approved variables file output by CDDS quality control.
    :type mip_approved_variables_file: str
    :param selected_stream: The |Stream identifier| of the |MIP output variables| to be processed.
        If none, all variables will be processed.
    :type selected_stream: str
    :return: A list of dictionaries, each dictionary containing all the information specific to one
        |MIP output variable| required to archive the relevant |output netCDF files|.
    :rtype: List[Dict[str, str]]
    """
    logger = logging.getLogger(__name__)
    active_list = get_active_variables(requested_variables_file(request))
    approved_list = get_approved_variables(request, mip_approved_variables_file, selected_stream)

    # merge the active and approved variables lists
    approved_tuples = [(variable['variable_id'], variable['mip_table_id']) for variable in approved_list]
    variables = []
    for variable in active_list:
        active_tuple = variable['variable_id'], variable['mip_table_id']
        if active_tuple in approved_tuples:
            approved_var_info = approved_list[approved_tuples.index(active_tuple)]
            variable.update(approved_var_info)
            variables += [variable]

    for variable_dict in variables:
        variable_dict.update(
            {'stream_id': variable_dict['stream'].split('/')[0]
             if '/' in variable_dict['stream'] else variable_dict['stream']}
        )

    if selected_stream:
        logger.info('Selecting variables to process from stream {ssid}.'.format(ssid=selected_stream))
        variables = [var_dict1 for var_dict1 in variables if var_dict1['XXstream_idXX'] == selected_stream]

    variable_str = '\n'.join('{mip_table_id}/{variable_id}'.format(**var) for var in variables)
    logger.debug('The following variables have been selected for archiving:\n {vars_str}'.format(vars_str=variable_str))
    return variables


def x_get_variables_to_process__mutmut_52(
        request: Request, mip_approved_variables_file: str, selected_stream: str) -> List[Dict[str, str]]:
    """
    Get a list of all |MIP output variables| to process. The function first looks for the |Requested variables list|,
    either on the path supplied or in the proc directory and gets a list of active variable. This is then compared to
    the list of approved variables if an approved variables file has been supplied. If a selected_stream_id is
    supplied, variables are then filtered by stream, so that only variables in the selected stream are included for
    processing.

    :param request: Request containing all information to get variables for processing
    :type request: Request
    :param mip_approved_variables_file: The path to approved variables file output by CDDS quality control.
    :type mip_approved_variables_file: str
    :param selected_stream: The |Stream identifier| of the |MIP output variables| to be processed.
        If none, all variables will be processed.
    :type selected_stream: str
    :return: A list of dictionaries, each dictionary containing all the information specific to one
        |MIP output variable| required to archive the relevant |output netCDF files|.
    :rtype: List[Dict[str, str]]
    """
    logger = logging.getLogger(__name__)
    active_list = get_active_variables(requested_variables_file(request))
    approved_list = get_approved_variables(request, mip_approved_variables_file, selected_stream)

    # merge the active and approved variables lists
    approved_tuples = [(variable['variable_id'], variable['mip_table_id']) for variable in approved_list]
    variables = []
    for variable in active_list:
        active_tuple = variable['variable_id'], variable['mip_table_id']
        if active_tuple in approved_tuples:
            approved_var_info = approved_list[approved_tuples.index(active_tuple)]
            variable.update(approved_var_info)
            variables += [variable]

    for variable_dict in variables:
        variable_dict.update(
            {'stream_id': variable_dict['stream'].split('/')[0]
             if '/' in variable_dict['stream'] else variable_dict['stream']}
        )

    if selected_stream:
        logger.info('Selecting variables to process from stream {ssid}.'.format(ssid=selected_stream))
        variables = [var_dict1 for var_dict1 in variables if var_dict1['STREAM_ID'] == selected_stream]

    variable_str = '\n'.join('{mip_table_id}/{variable_id}'.format(**var) for var in variables)
    logger.debug('The following variables have been selected for archiving:\n {vars_str}'.format(vars_str=variable_str))
    return variables


def x_get_variables_to_process__mutmut_53(
        request: Request, mip_approved_variables_file: str, selected_stream: str) -> List[Dict[str, str]]:
    """
    Get a list of all |MIP output variables| to process. The function first looks for the |Requested variables list|,
    either on the path supplied or in the proc directory and gets a list of active variable. This is then compared to
    the list of approved variables if an approved variables file has been supplied. If a selected_stream_id is
    supplied, variables are then filtered by stream, so that only variables in the selected stream are included for
    processing.

    :param request: Request containing all information to get variables for processing
    :type request: Request
    :param mip_approved_variables_file: The path to approved variables file output by CDDS quality control.
    :type mip_approved_variables_file: str
    :param selected_stream: The |Stream identifier| of the |MIP output variables| to be processed.
        If none, all variables will be processed.
    :type selected_stream: str
    :return: A list of dictionaries, each dictionary containing all the information specific to one
        |MIP output variable| required to archive the relevant |output netCDF files|.
    :rtype: List[Dict[str, str]]
    """
    logger = logging.getLogger(__name__)
    active_list = get_active_variables(requested_variables_file(request))
    approved_list = get_approved_variables(request, mip_approved_variables_file, selected_stream)

    # merge the active and approved variables lists
    approved_tuples = [(variable['variable_id'], variable['mip_table_id']) for variable in approved_list]
    variables = []
    for variable in active_list:
        active_tuple = variable['variable_id'], variable['mip_table_id']
        if active_tuple in approved_tuples:
            approved_var_info = approved_list[approved_tuples.index(active_tuple)]
            variable.update(approved_var_info)
            variables += [variable]

    for variable_dict in variables:
        variable_dict.update(
            {'stream_id': variable_dict['stream'].split('/')[0]
             if '/' in variable_dict['stream'] else variable_dict['stream']}
        )

    if selected_stream:
        logger.info('Selecting variables to process from stream {ssid}.'.format(ssid=selected_stream))
        variables = [var_dict1 for var_dict1 in variables if var_dict1['stream_id'] != selected_stream]

    variable_str = '\n'.join('{mip_table_id}/{variable_id}'.format(**var) for var in variables)
    logger.debug('The following variables have been selected for archiving:\n {vars_str}'.format(vars_str=variable_str))
    return variables


def x_get_variables_to_process__mutmut_54(
        request: Request, mip_approved_variables_file: str, selected_stream: str) -> List[Dict[str, str]]:
    """
    Get a list of all |MIP output variables| to process. The function first looks for the |Requested variables list|,
    either on the path supplied or in the proc directory and gets a list of active variable. This is then compared to
    the list of approved variables if an approved variables file has been supplied. If a selected_stream_id is
    supplied, variables are then filtered by stream, so that only variables in the selected stream are included for
    processing.

    :param request: Request containing all information to get variables for processing
    :type request: Request
    :param mip_approved_variables_file: The path to approved variables file output by CDDS quality control.
    :type mip_approved_variables_file: str
    :param selected_stream: The |Stream identifier| of the |MIP output variables| to be processed.
        If none, all variables will be processed.
    :type selected_stream: str
    :return: A list of dictionaries, each dictionary containing all the information specific to one
        |MIP output variable| required to archive the relevant |output netCDF files|.
    :rtype: List[Dict[str, str]]
    """
    logger = logging.getLogger(__name__)
    active_list = get_active_variables(requested_variables_file(request))
    approved_list = get_approved_variables(request, mip_approved_variables_file, selected_stream)

    # merge the active and approved variables lists
    approved_tuples = [(variable['variable_id'], variable['mip_table_id']) for variable in approved_list]
    variables = []
    for variable in active_list:
        active_tuple = variable['variable_id'], variable['mip_table_id']
        if active_tuple in approved_tuples:
            approved_var_info = approved_list[approved_tuples.index(active_tuple)]
            variable.update(approved_var_info)
            variables += [variable]

    for variable_dict in variables:
        variable_dict.update(
            {'stream_id': variable_dict['stream'].split('/')[0]
             if '/' in variable_dict['stream'] else variable_dict['stream']}
        )

    if selected_stream:
        logger.info('Selecting variables to process from stream {ssid}.'.format(ssid=selected_stream))
        variables = [var_dict1 for var_dict1 in variables if var_dict1['stream_id'] == selected_stream]

    variable_str = None
    logger.debug('The following variables have been selected for archiving:\n {vars_str}'.format(vars_str=variable_str))
    return variables


def x_get_variables_to_process__mutmut_55(
        request: Request, mip_approved_variables_file: str, selected_stream: str) -> List[Dict[str, str]]:
    """
    Get a list of all |MIP output variables| to process. The function first looks for the |Requested variables list|,
    either on the path supplied or in the proc directory and gets a list of active variable. This is then compared to
    the list of approved variables if an approved variables file has been supplied. If a selected_stream_id is
    supplied, variables are then filtered by stream, so that only variables in the selected stream are included for
    processing.

    :param request: Request containing all information to get variables for processing
    :type request: Request
    :param mip_approved_variables_file: The path to approved variables file output by CDDS quality control.
    :type mip_approved_variables_file: str
    :param selected_stream: The |Stream identifier| of the |MIP output variables| to be processed.
        If none, all variables will be processed.
    :type selected_stream: str
    :return: A list of dictionaries, each dictionary containing all the information specific to one
        |MIP output variable| required to archive the relevant |output netCDF files|.
    :rtype: List[Dict[str, str]]
    """
    logger = logging.getLogger(__name__)
    active_list = get_active_variables(requested_variables_file(request))
    approved_list = get_approved_variables(request, mip_approved_variables_file, selected_stream)

    # merge the active and approved variables lists
    approved_tuples = [(variable['variable_id'], variable['mip_table_id']) for variable in approved_list]
    variables = []
    for variable in active_list:
        active_tuple = variable['variable_id'], variable['mip_table_id']
        if active_tuple in approved_tuples:
            approved_var_info = approved_list[approved_tuples.index(active_tuple)]
            variable.update(approved_var_info)
            variables += [variable]

    for variable_dict in variables:
        variable_dict.update(
            {'stream_id': variable_dict['stream'].split('/')[0]
             if '/' in variable_dict['stream'] else variable_dict['stream']}
        )

    if selected_stream:
        logger.info('Selecting variables to process from stream {ssid}.'.format(ssid=selected_stream))
        variables = [var_dict1 for var_dict1 in variables if var_dict1['stream_id'] == selected_stream]

    variable_str = '\n'.join(None)
    logger.debug('The following variables have been selected for archiving:\n {vars_str}'.format(vars_str=variable_str))
    return variables


def x_get_variables_to_process__mutmut_56(
        request: Request, mip_approved_variables_file: str, selected_stream: str) -> List[Dict[str, str]]:
    """
    Get a list of all |MIP output variables| to process. The function first looks for the |Requested variables list|,
    either on the path supplied or in the proc directory and gets a list of active variable. This is then compared to
    the list of approved variables if an approved variables file has been supplied. If a selected_stream_id is
    supplied, variables are then filtered by stream, so that only variables in the selected stream are included for
    processing.

    :param request: Request containing all information to get variables for processing
    :type request: Request
    :param mip_approved_variables_file: The path to approved variables file output by CDDS quality control.
    :type mip_approved_variables_file: str
    :param selected_stream: The |Stream identifier| of the |MIP output variables| to be processed.
        If none, all variables will be processed.
    :type selected_stream: str
    :return: A list of dictionaries, each dictionary containing all the information specific to one
        |MIP output variable| required to archive the relevant |output netCDF files|.
    :rtype: List[Dict[str, str]]
    """
    logger = logging.getLogger(__name__)
    active_list = get_active_variables(requested_variables_file(request))
    approved_list = get_approved_variables(request, mip_approved_variables_file, selected_stream)

    # merge the active and approved variables lists
    approved_tuples = [(variable['variable_id'], variable['mip_table_id']) for variable in approved_list]
    variables = []
    for variable in active_list:
        active_tuple = variable['variable_id'], variable['mip_table_id']
        if active_tuple in approved_tuples:
            approved_var_info = approved_list[approved_tuples.index(active_tuple)]
            variable.update(approved_var_info)
            variables += [variable]

    for variable_dict in variables:
        variable_dict.update(
            {'stream_id': variable_dict['stream'].split('/')[0]
             if '/' in variable_dict['stream'] else variable_dict['stream']}
        )

    if selected_stream:
        logger.info('Selecting variables to process from stream {ssid}.'.format(ssid=selected_stream))
        variables = [var_dict1 for var_dict1 in variables if var_dict1['stream_id'] == selected_stream]

    variable_str = 'XX\nXX'.join('{mip_table_id}/{variable_id}'.format(**var) for var in variables)
    logger.debug('The following variables have been selected for archiving:\n {vars_str}'.format(vars_str=variable_str))
    return variables


def x_get_variables_to_process__mutmut_57(
        request: Request, mip_approved_variables_file: str, selected_stream: str) -> List[Dict[str, str]]:
    """
    Get a list of all |MIP output variables| to process. The function first looks for the |Requested variables list|,
    either on the path supplied or in the proc directory and gets a list of active variable. This is then compared to
    the list of approved variables if an approved variables file has been supplied. If a selected_stream_id is
    supplied, variables are then filtered by stream, so that only variables in the selected stream are included for
    processing.

    :param request: Request containing all information to get variables for processing
    :type request: Request
    :param mip_approved_variables_file: The path to approved variables file output by CDDS quality control.
    :type mip_approved_variables_file: str
    :param selected_stream: The |Stream identifier| of the |MIP output variables| to be processed.
        If none, all variables will be processed.
    :type selected_stream: str
    :return: A list of dictionaries, each dictionary containing all the information specific to one
        |MIP output variable| required to archive the relevant |output netCDF files|.
    :rtype: List[Dict[str, str]]
    """
    logger = logging.getLogger(__name__)
    active_list = get_active_variables(requested_variables_file(request))
    approved_list = get_approved_variables(request, mip_approved_variables_file, selected_stream)

    # merge the active and approved variables lists
    approved_tuples = [(variable['variable_id'], variable['mip_table_id']) for variable in approved_list]
    variables = []
    for variable in active_list:
        active_tuple = variable['variable_id'], variable['mip_table_id']
        if active_tuple in approved_tuples:
            approved_var_info = approved_list[approved_tuples.index(active_tuple)]
            variable.update(approved_var_info)
            variables += [variable]

    for variable_dict in variables:
        variable_dict.update(
            {'stream_id': variable_dict['stream'].split('/')[0]
             if '/' in variable_dict['stream'] else variable_dict['stream']}
        )

    if selected_stream:
        logger.info('Selecting variables to process from stream {ssid}.'.format(ssid=selected_stream))
        variables = [var_dict1 for var_dict1 in variables if var_dict1['stream_id'] == selected_stream]

    variable_str = '\n'.join('XX{mip_table_id}/{variable_id}XX'.format(**var) for var in variables)
    logger.debug('The following variables have been selected for archiving:\n {vars_str}'.format(vars_str=variable_str))
    return variables


def x_get_variables_to_process__mutmut_58(
        request: Request, mip_approved_variables_file: str, selected_stream: str) -> List[Dict[str, str]]:
    """
    Get a list of all |MIP output variables| to process. The function first looks for the |Requested variables list|,
    either on the path supplied or in the proc directory and gets a list of active variable. This is then compared to
    the list of approved variables if an approved variables file has been supplied. If a selected_stream_id is
    supplied, variables are then filtered by stream, so that only variables in the selected stream are included for
    processing.

    :param request: Request containing all information to get variables for processing
    :type request: Request
    :param mip_approved_variables_file: The path to approved variables file output by CDDS quality control.
    :type mip_approved_variables_file: str
    :param selected_stream: The |Stream identifier| of the |MIP output variables| to be processed.
        If none, all variables will be processed.
    :type selected_stream: str
    :return: A list of dictionaries, each dictionary containing all the information specific to one
        |MIP output variable| required to archive the relevant |output netCDF files|.
    :rtype: List[Dict[str, str]]
    """
    logger = logging.getLogger(__name__)
    active_list = get_active_variables(requested_variables_file(request))
    approved_list = get_approved_variables(request, mip_approved_variables_file, selected_stream)

    # merge the active and approved variables lists
    approved_tuples = [(variable['variable_id'], variable['mip_table_id']) for variable in approved_list]
    variables = []
    for variable in active_list:
        active_tuple = variable['variable_id'], variable['mip_table_id']
        if active_tuple in approved_tuples:
            approved_var_info = approved_list[approved_tuples.index(active_tuple)]
            variable.update(approved_var_info)
            variables += [variable]

    for variable_dict in variables:
        variable_dict.update(
            {'stream_id': variable_dict['stream'].split('/')[0]
             if '/' in variable_dict['stream'] else variable_dict['stream']}
        )

    if selected_stream:
        logger.info('Selecting variables to process from stream {ssid}.'.format(ssid=selected_stream))
        variables = [var_dict1 for var_dict1 in variables if var_dict1['stream_id'] == selected_stream]

    variable_str = '\n'.join('{MIP_TABLE_ID}/{VARIABLE_ID}'.format(**var) for var in variables)
    logger.debug('The following variables have been selected for archiving:\n {vars_str}'.format(vars_str=variable_str))
    return variables


def x_get_variables_to_process__mutmut_59(
        request: Request, mip_approved_variables_file: str, selected_stream: str) -> List[Dict[str, str]]:
    """
    Get a list of all |MIP output variables| to process. The function first looks for the |Requested variables list|,
    either on the path supplied or in the proc directory and gets a list of active variable. This is then compared to
    the list of approved variables if an approved variables file has been supplied. If a selected_stream_id is
    supplied, variables are then filtered by stream, so that only variables in the selected stream are included for
    processing.

    :param request: Request containing all information to get variables for processing
    :type request: Request
    :param mip_approved_variables_file: The path to approved variables file output by CDDS quality control.
    :type mip_approved_variables_file: str
    :param selected_stream: The |Stream identifier| of the |MIP output variables| to be processed.
        If none, all variables will be processed.
    :type selected_stream: str
    :return: A list of dictionaries, each dictionary containing all the information specific to one
        |MIP output variable| required to archive the relevant |output netCDF files|.
    :rtype: List[Dict[str, str]]
    """
    logger = logging.getLogger(__name__)
    active_list = get_active_variables(requested_variables_file(request))
    approved_list = get_approved_variables(request, mip_approved_variables_file, selected_stream)

    # merge the active and approved variables lists
    approved_tuples = [(variable['variable_id'], variable['mip_table_id']) for variable in approved_list]
    variables = []
    for variable in active_list:
        active_tuple = variable['variable_id'], variable['mip_table_id']
        if active_tuple in approved_tuples:
            approved_var_info = approved_list[approved_tuples.index(active_tuple)]
            variable.update(approved_var_info)
            variables += [variable]

    for variable_dict in variables:
        variable_dict.update(
            {'stream_id': variable_dict['stream'].split('/')[0]
             if '/' in variable_dict['stream'] else variable_dict['stream']}
        )

    if selected_stream:
        logger.info('Selecting variables to process from stream {ssid}.'.format(ssid=selected_stream))
        variables = [var_dict1 for var_dict1 in variables if var_dict1['stream_id'] == selected_stream]

    variable_str = '\n'.join('{mip_table_id}/{variable_id}'.format(**var) for var in variables)
    logger.debug(None)
    return variables


def x_get_variables_to_process__mutmut_60(
        request: Request, mip_approved_variables_file: str, selected_stream: str) -> List[Dict[str, str]]:
    """
    Get a list of all |MIP output variables| to process. The function first looks for the |Requested variables list|,
    either on the path supplied or in the proc directory and gets a list of active variable. This is then compared to
    the list of approved variables if an approved variables file has been supplied. If a selected_stream_id is
    supplied, variables are then filtered by stream, so that only variables in the selected stream are included for
    processing.

    :param request: Request containing all information to get variables for processing
    :type request: Request
    :param mip_approved_variables_file: The path to approved variables file output by CDDS quality control.
    :type mip_approved_variables_file: str
    :param selected_stream: The |Stream identifier| of the |MIP output variables| to be processed.
        If none, all variables will be processed.
    :type selected_stream: str
    :return: A list of dictionaries, each dictionary containing all the information specific to one
        |MIP output variable| required to archive the relevant |output netCDF files|.
    :rtype: List[Dict[str, str]]
    """
    logger = logging.getLogger(__name__)
    active_list = get_active_variables(requested_variables_file(request))
    approved_list = get_approved_variables(request, mip_approved_variables_file, selected_stream)

    # merge the active and approved variables lists
    approved_tuples = [(variable['variable_id'], variable['mip_table_id']) for variable in approved_list]
    variables = []
    for variable in active_list:
        active_tuple = variable['variable_id'], variable['mip_table_id']
        if active_tuple in approved_tuples:
            approved_var_info = approved_list[approved_tuples.index(active_tuple)]
            variable.update(approved_var_info)
            variables += [variable]

    for variable_dict in variables:
        variable_dict.update(
            {'stream_id': variable_dict['stream'].split('/')[0]
             if '/' in variable_dict['stream'] else variable_dict['stream']}
        )

    if selected_stream:
        logger.info('Selecting variables to process from stream {ssid}.'.format(ssid=selected_stream))
        variables = [var_dict1 for var_dict1 in variables if var_dict1['stream_id'] == selected_stream]

    variable_str = '\n'.join('{mip_table_id}/{variable_id}'.format(**var) for var in variables)
    logger.debug('The following variables have been selected for archiving:\n {vars_str}'.format(vars_str=None))
    return variables


def x_get_variables_to_process__mutmut_61(
        request: Request, mip_approved_variables_file: str, selected_stream: str) -> List[Dict[str, str]]:
    """
    Get a list of all |MIP output variables| to process. The function first looks for the |Requested variables list|,
    either on the path supplied or in the proc directory and gets a list of active variable. This is then compared to
    the list of approved variables if an approved variables file has been supplied. If a selected_stream_id is
    supplied, variables are then filtered by stream, so that only variables in the selected stream are included for
    processing.

    :param request: Request containing all information to get variables for processing
    :type request: Request
    :param mip_approved_variables_file: The path to approved variables file output by CDDS quality control.
    :type mip_approved_variables_file: str
    :param selected_stream: The |Stream identifier| of the |MIP output variables| to be processed.
        If none, all variables will be processed.
    :type selected_stream: str
    :return: A list of dictionaries, each dictionary containing all the information specific to one
        |MIP output variable| required to archive the relevant |output netCDF files|.
    :rtype: List[Dict[str, str]]
    """
    logger = logging.getLogger(__name__)
    active_list = get_active_variables(requested_variables_file(request))
    approved_list = get_approved_variables(request, mip_approved_variables_file, selected_stream)

    # merge the active and approved variables lists
    approved_tuples = [(variable['variable_id'], variable['mip_table_id']) for variable in approved_list]
    variables = []
    for variable in active_list:
        active_tuple = variable['variable_id'], variable['mip_table_id']
        if active_tuple in approved_tuples:
            approved_var_info = approved_list[approved_tuples.index(active_tuple)]
            variable.update(approved_var_info)
            variables += [variable]

    for variable_dict in variables:
        variable_dict.update(
            {'stream_id': variable_dict['stream'].split('/')[0]
             if '/' in variable_dict['stream'] else variable_dict['stream']}
        )

    if selected_stream:
        logger.info('Selecting variables to process from stream {ssid}.'.format(ssid=selected_stream))
        variables = [var_dict1 for var_dict1 in variables if var_dict1['stream_id'] == selected_stream]

    variable_str = '\n'.join('{mip_table_id}/{variable_id}'.format(**var) for var in variables)
    logger.debug('XXThe following variables have been selected for archiving:\n {vars_str}XX'.format(vars_str=variable_str))
    return variables


def x_get_variables_to_process__mutmut_62(
        request: Request, mip_approved_variables_file: str, selected_stream: str) -> List[Dict[str, str]]:
    """
    Get a list of all |MIP output variables| to process. The function first looks for the |Requested variables list|,
    either on the path supplied or in the proc directory and gets a list of active variable. This is then compared to
    the list of approved variables if an approved variables file has been supplied. If a selected_stream_id is
    supplied, variables are then filtered by stream, so that only variables in the selected stream are included for
    processing.

    :param request: Request containing all information to get variables for processing
    :type request: Request
    :param mip_approved_variables_file: The path to approved variables file output by CDDS quality control.
    :type mip_approved_variables_file: str
    :param selected_stream: The |Stream identifier| of the |MIP output variables| to be processed.
        If none, all variables will be processed.
    :type selected_stream: str
    :return: A list of dictionaries, each dictionary containing all the information specific to one
        |MIP output variable| required to archive the relevant |output netCDF files|.
    :rtype: List[Dict[str, str]]
    """
    logger = logging.getLogger(__name__)
    active_list = get_active_variables(requested_variables_file(request))
    approved_list = get_approved_variables(request, mip_approved_variables_file, selected_stream)

    # merge the active and approved variables lists
    approved_tuples = [(variable['variable_id'], variable['mip_table_id']) for variable in approved_list]
    variables = []
    for variable in active_list:
        active_tuple = variable['variable_id'], variable['mip_table_id']
        if active_tuple in approved_tuples:
            approved_var_info = approved_list[approved_tuples.index(active_tuple)]
            variable.update(approved_var_info)
            variables += [variable]

    for variable_dict in variables:
        variable_dict.update(
            {'stream_id': variable_dict['stream'].split('/')[0]
             if '/' in variable_dict['stream'] else variable_dict['stream']}
        )

    if selected_stream:
        logger.info('Selecting variables to process from stream {ssid}.'.format(ssid=selected_stream))
        variables = [var_dict1 for var_dict1 in variables if var_dict1['stream_id'] == selected_stream]

    variable_str = '\n'.join('{mip_table_id}/{variable_id}'.format(**var) for var in variables)
    logger.debug('the following variables have been selected for archiving:\n {vars_str}'.format(vars_str=variable_str))
    return variables


def x_get_variables_to_process__mutmut_63(
        request: Request, mip_approved_variables_file: str, selected_stream: str) -> List[Dict[str, str]]:
    """
    Get a list of all |MIP output variables| to process. The function first looks for the |Requested variables list|,
    either on the path supplied or in the proc directory and gets a list of active variable. This is then compared to
    the list of approved variables if an approved variables file has been supplied. If a selected_stream_id is
    supplied, variables are then filtered by stream, so that only variables in the selected stream are included for
    processing.

    :param request: Request containing all information to get variables for processing
    :type request: Request
    :param mip_approved_variables_file: The path to approved variables file output by CDDS quality control.
    :type mip_approved_variables_file: str
    :param selected_stream: The |Stream identifier| of the |MIP output variables| to be processed.
        If none, all variables will be processed.
    :type selected_stream: str
    :return: A list of dictionaries, each dictionary containing all the information specific to one
        |MIP output variable| required to archive the relevant |output netCDF files|.
    :rtype: List[Dict[str, str]]
    """
    logger = logging.getLogger(__name__)
    active_list = get_active_variables(requested_variables_file(request))
    approved_list = get_approved_variables(request, mip_approved_variables_file, selected_stream)

    # merge the active and approved variables lists
    approved_tuples = [(variable['variable_id'], variable['mip_table_id']) for variable in approved_list]
    variables = []
    for variable in active_list:
        active_tuple = variable['variable_id'], variable['mip_table_id']
        if active_tuple in approved_tuples:
            approved_var_info = approved_list[approved_tuples.index(active_tuple)]
            variable.update(approved_var_info)
            variables += [variable]

    for variable_dict in variables:
        variable_dict.update(
            {'stream_id': variable_dict['stream'].split('/')[0]
             if '/' in variable_dict['stream'] else variable_dict['stream']}
        )

    if selected_stream:
        logger.info('Selecting variables to process from stream {ssid}.'.format(ssid=selected_stream))
        variables = [var_dict1 for var_dict1 in variables if var_dict1['stream_id'] == selected_stream]

    variable_str = '\n'.join('{mip_table_id}/{variable_id}'.format(**var) for var in variables)
    logger.debug('THE FOLLOWING VARIABLES HAVE BEEN SELECTED FOR ARCHIVING:\n {VARS_STR}'.format(vars_str=variable_str))
    return variables

x_get_variables_to_process__mutmut_mutants : ClassVar[MutantDict] = {
'x_get_variables_to_process__mutmut_1': x_get_variables_to_process__mutmut_1, 
    'x_get_variables_to_process__mutmut_2': x_get_variables_to_process__mutmut_2, 
    'x_get_variables_to_process__mutmut_3': x_get_variables_to_process__mutmut_3, 
    'x_get_variables_to_process__mutmut_4': x_get_variables_to_process__mutmut_4, 
    'x_get_variables_to_process__mutmut_5': x_get_variables_to_process__mutmut_5, 
    'x_get_variables_to_process__mutmut_6': x_get_variables_to_process__mutmut_6, 
    'x_get_variables_to_process__mutmut_7': x_get_variables_to_process__mutmut_7, 
    'x_get_variables_to_process__mutmut_8': x_get_variables_to_process__mutmut_8, 
    'x_get_variables_to_process__mutmut_9': x_get_variables_to_process__mutmut_9, 
    'x_get_variables_to_process__mutmut_10': x_get_variables_to_process__mutmut_10, 
    'x_get_variables_to_process__mutmut_11': x_get_variables_to_process__mutmut_11, 
    'x_get_variables_to_process__mutmut_12': x_get_variables_to_process__mutmut_12, 
    'x_get_variables_to_process__mutmut_13': x_get_variables_to_process__mutmut_13, 
    'x_get_variables_to_process__mutmut_14': x_get_variables_to_process__mutmut_14, 
    'x_get_variables_to_process__mutmut_15': x_get_variables_to_process__mutmut_15, 
    'x_get_variables_to_process__mutmut_16': x_get_variables_to_process__mutmut_16, 
    'x_get_variables_to_process__mutmut_17': x_get_variables_to_process__mutmut_17, 
    'x_get_variables_to_process__mutmut_18': x_get_variables_to_process__mutmut_18, 
    'x_get_variables_to_process__mutmut_19': x_get_variables_to_process__mutmut_19, 
    'x_get_variables_to_process__mutmut_20': x_get_variables_to_process__mutmut_20, 
    'x_get_variables_to_process__mutmut_21': x_get_variables_to_process__mutmut_21, 
    'x_get_variables_to_process__mutmut_22': x_get_variables_to_process__mutmut_22, 
    'x_get_variables_to_process__mutmut_23': x_get_variables_to_process__mutmut_23, 
    'x_get_variables_to_process__mutmut_24': x_get_variables_to_process__mutmut_24, 
    'x_get_variables_to_process__mutmut_25': x_get_variables_to_process__mutmut_25, 
    'x_get_variables_to_process__mutmut_26': x_get_variables_to_process__mutmut_26, 
    'x_get_variables_to_process__mutmut_27': x_get_variables_to_process__mutmut_27, 
    'x_get_variables_to_process__mutmut_28': x_get_variables_to_process__mutmut_28, 
    'x_get_variables_to_process__mutmut_29': x_get_variables_to_process__mutmut_29, 
    'x_get_variables_to_process__mutmut_30': x_get_variables_to_process__mutmut_30, 
    'x_get_variables_to_process__mutmut_31': x_get_variables_to_process__mutmut_31, 
    'x_get_variables_to_process__mutmut_32': x_get_variables_to_process__mutmut_32, 
    'x_get_variables_to_process__mutmut_33': x_get_variables_to_process__mutmut_33, 
    'x_get_variables_to_process__mutmut_34': x_get_variables_to_process__mutmut_34, 
    'x_get_variables_to_process__mutmut_35': x_get_variables_to_process__mutmut_35, 
    'x_get_variables_to_process__mutmut_36': x_get_variables_to_process__mutmut_36, 
    'x_get_variables_to_process__mutmut_37': x_get_variables_to_process__mutmut_37, 
    'x_get_variables_to_process__mutmut_38': x_get_variables_to_process__mutmut_38, 
    'x_get_variables_to_process__mutmut_39': x_get_variables_to_process__mutmut_39, 
    'x_get_variables_to_process__mutmut_40': x_get_variables_to_process__mutmut_40, 
    'x_get_variables_to_process__mutmut_41': x_get_variables_to_process__mutmut_41, 
    'x_get_variables_to_process__mutmut_42': x_get_variables_to_process__mutmut_42, 
    'x_get_variables_to_process__mutmut_43': x_get_variables_to_process__mutmut_43, 
    'x_get_variables_to_process__mutmut_44': x_get_variables_to_process__mutmut_44, 
    'x_get_variables_to_process__mutmut_45': x_get_variables_to_process__mutmut_45, 
    'x_get_variables_to_process__mutmut_46': x_get_variables_to_process__mutmut_46, 
    'x_get_variables_to_process__mutmut_47': x_get_variables_to_process__mutmut_47, 
    'x_get_variables_to_process__mutmut_48': x_get_variables_to_process__mutmut_48, 
    'x_get_variables_to_process__mutmut_49': x_get_variables_to_process__mutmut_49, 
    'x_get_variables_to_process__mutmut_50': x_get_variables_to_process__mutmut_50, 
    'x_get_variables_to_process__mutmut_51': x_get_variables_to_process__mutmut_51, 
    'x_get_variables_to_process__mutmut_52': x_get_variables_to_process__mutmut_52, 
    'x_get_variables_to_process__mutmut_53': x_get_variables_to_process__mutmut_53, 
    'x_get_variables_to_process__mutmut_54': x_get_variables_to_process__mutmut_54, 
    'x_get_variables_to_process__mutmut_55': x_get_variables_to_process__mutmut_55, 
    'x_get_variables_to_process__mutmut_56': x_get_variables_to_process__mutmut_56, 
    'x_get_variables_to_process__mutmut_57': x_get_variables_to_process__mutmut_57, 
    'x_get_variables_to_process__mutmut_58': x_get_variables_to_process__mutmut_58, 
    'x_get_variables_to_process__mutmut_59': x_get_variables_to_process__mutmut_59, 
    'x_get_variables_to_process__mutmut_60': x_get_variables_to_process__mutmut_60, 
    'x_get_variables_to_process__mutmut_61': x_get_variables_to_process__mutmut_61, 
    'x_get_variables_to_process__mutmut_62': x_get_variables_to_process__mutmut_62, 
    'x_get_variables_to_process__mutmut_63': x_get_variables_to_process__mutmut_63
}

def get_variables_to_process(*args, **kwargs):
    result = _mutmut_trampoline(x_get_variables_to_process__mutmut_orig, x_get_variables_to_process__mutmut_mutants, args, kwargs)
    return result 

get_variables_to_process.__signature__ = _mutmut_signature(x_get_variables_to_process__mutmut_orig)
x_get_variables_to_process__mutmut_orig.__name__ = 'x_get_variables_to_process'


def x_get_approved_variables__mutmut_orig(
        request: Request, mip_approved_variables_path: str, selected_stream: str
) -> List[Dict[str, str]]:
    """
    Get a list of all approved |MIP output variables| defined in the given approved variables file. If no approved
    variables file is given. The function will use the approved variables file in the generated by CDDS QC. If a
    selected stream ID is supplied, variables are filtered by stream.

    :param request: Request containing all information to get the approved variables
    :type request: Request
    :param mip_approved_variables_path: (Optional) Path to the approved variables file defined which variable is
        approved. If none is given the function will search for the QC generated approved variable file.
    :type mip_approved_variables_path: str
    :param selected_stream: (Optional)
    :type selected_stream: str
    :return: Approved variables as list of variables directories
    :rtype: List[Dict[str]]
    """
    logger = logging.getLogger(__name__)
    if mip_approved_variables_path:
        logger.info('Getting variables to process from approved variables list at supplied location:\n{path}'
                    ''.format(path=mip_approved_variables_path))

        approved_list = read_approved_vars_from_file(mip_approved_variables_path)
    else:
        if selected_stream:
            app_var_regex = APPROVED_VARS_FILENAME_STREAM_REGEX
            prefix = APPROVED_VARS_PREFIX + '_' + selected_stream
        else:
            app_var_regex = APPROVED_VARS_FILENAME_REGEX
            prefix = APPROVED_VARS_PREFIX

        plugin = PluginStore.instance().get_plugin()
        proc_directory = plugin.proc_directory(request)
        component_directory = os.path.join(proc_directory, 'qualitycheck')

        mip_approved_variables_path = get_most_recent_file(component_directory, prefix, app_var_regex)

        if mip_approved_variables_path is None:
            msg = ('No approved variables file found in the proc directory. '
                   'Please supply the path to the approved variables to run cdds_store.')
            logger.critical(msg)
            raise RuntimeError(msg)

        logger.info('Getting variables to process from approved variables list in proc directory:\n{path}'
                    ''.format(path=mip_approved_variables_path))
        approved_list = read_approved_vars_from_file(mip_approved_variables_path)

    return approved_list


def x_get_approved_variables__mutmut_1(
        request: Request, mip_approved_variables_path: str, selected_stream: str
) -> List[Dict[str, str]]:
    """
    Get a list of all approved |MIP output variables| defined in the given approved variables file. If no approved
    variables file is given. The function will use the approved variables file in the generated by CDDS QC. If a
    selected stream ID is supplied, variables are filtered by stream.

    :param request: Request containing all information to get the approved variables
    :type request: Request
    :param mip_approved_variables_path: (Optional) Path to the approved variables file defined which variable is
        approved. If none is given the function will search for the QC generated approved variable file.
    :type mip_approved_variables_path: str
    :param selected_stream: (Optional)
    :type selected_stream: str
    :return: Approved variables as list of variables directories
    :rtype: List[Dict[str]]
    """
    logger = None
    if mip_approved_variables_path:
        logger.info('Getting variables to process from approved variables list at supplied location:\n{path}'
                    ''.format(path=mip_approved_variables_path))

        approved_list = read_approved_vars_from_file(mip_approved_variables_path)
    else:
        if selected_stream:
            app_var_regex = APPROVED_VARS_FILENAME_STREAM_REGEX
            prefix = APPROVED_VARS_PREFIX + '_' + selected_stream
        else:
            app_var_regex = APPROVED_VARS_FILENAME_REGEX
            prefix = APPROVED_VARS_PREFIX

        plugin = PluginStore.instance().get_plugin()
        proc_directory = plugin.proc_directory(request)
        component_directory = os.path.join(proc_directory, 'qualitycheck')

        mip_approved_variables_path = get_most_recent_file(component_directory, prefix, app_var_regex)

        if mip_approved_variables_path is None:
            msg = ('No approved variables file found in the proc directory. '
                   'Please supply the path to the approved variables to run cdds_store.')
            logger.critical(msg)
            raise RuntimeError(msg)

        logger.info('Getting variables to process from approved variables list in proc directory:\n{path}'
                    ''.format(path=mip_approved_variables_path))
        approved_list = read_approved_vars_from_file(mip_approved_variables_path)

    return approved_list


def x_get_approved_variables__mutmut_2(
        request: Request, mip_approved_variables_path: str, selected_stream: str
) -> List[Dict[str, str]]:
    """
    Get a list of all approved |MIP output variables| defined in the given approved variables file. If no approved
    variables file is given. The function will use the approved variables file in the generated by CDDS QC. If a
    selected stream ID is supplied, variables are filtered by stream.

    :param request: Request containing all information to get the approved variables
    :type request: Request
    :param mip_approved_variables_path: (Optional) Path to the approved variables file defined which variable is
        approved. If none is given the function will search for the QC generated approved variable file.
    :type mip_approved_variables_path: str
    :param selected_stream: (Optional)
    :type selected_stream: str
    :return: Approved variables as list of variables directories
    :rtype: List[Dict[str]]
    """
    logger = logging.getLogger(None)
    if mip_approved_variables_path:
        logger.info('Getting variables to process from approved variables list at supplied location:\n{path}'
                    ''.format(path=mip_approved_variables_path))

        approved_list = read_approved_vars_from_file(mip_approved_variables_path)
    else:
        if selected_stream:
            app_var_regex = APPROVED_VARS_FILENAME_STREAM_REGEX
            prefix = APPROVED_VARS_PREFIX + '_' + selected_stream
        else:
            app_var_regex = APPROVED_VARS_FILENAME_REGEX
            prefix = APPROVED_VARS_PREFIX

        plugin = PluginStore.instance().get_plugin()
        proc_directory = plugin.proc_directory(request)
        component_directory = os.path.join(proc_directory, 'qualitycheck')

        mip_approved_variables_path = get_most_recent_file(component_directory, prefix, app_var_regex)

        if mip_approved_variables_path is None:
            msg = ('No approved variables file found in the proc directory. '
                   'Please supply the path to the approved variables to run cdds_store.')
            logger.critical(msg)
            raise RuntimeError(msg)

        logger.info('Getting variables to process from approved variables list in proc directory:\n{path}'
                    ''.format(path=mip_approved_variables_path))
        approved_list = read_approved_vars_from_file(mip_approved_variables_path)

    return approved_list


def x_get_approved_variables__mutmut_3(
        request: Request, mip_approved_variables_path: str, selected_stream: str
) -> List[Dict[str, str]]:
    """
    Get a list of all approved |MIP output variables| defined in the given approved variables file. If no approved
    variables file is given. The function will use the approved variables file in the generated by CDDS QC. If a
    selected stream ID is supplied, variables are filtered by stream.

    :param request: Request containing all information to get the approved variables
    :type request: Request
    :param mip_approved_variables_path: (Optional) Path to the approved variables file defined which variable is
        approved. If none is given the function will search for the QC generated approved variable file.
    :type mip_approved_variables_path: str
    :param selected_stream: (Optional)
    :type selected_stream: str
    :return: Approved variables as list of variables directories
    :rtype: List[Dict[str]]
    """
    logger = logging.getLogger(__name__)
    if mip_approved_variables_path:
        logger.info(None)

        approved_list = read_approved_vars_from_file(mip_approved_variables_path)
    else:
        if selected_stream:
            app_var_regex = APPROVED_VARS_FILENAME_STREAM_REGEX
            prefix = APPROVED_VARS_PREFIX + '_' + selected_stream
        else:
            app_var_regex = APPROVED_VARS_FILENAME_REGEX
            prefix = APPROVED_VARS_PREFIX

        plugin = PluginStore.instance().get_plugin()
        proc_directory = plugin.proc_directory(request)
        component_directory = os.path.join(proc_directory, 'qualitycheck')

        mip_approved_variables_path = get_most_recent_file(component_directory, prefix, app_var_regex)

        if mip_approved_variables_path is None:
            msg = ('No approved variables file found in the proc directory. '
                   'Please supply the path to the approved variables to run cdds_store.')
            logger.critical(msg)
            raise RuntimeError(msg)

        logger.info('Getting variables to process from approved variables list in proc directory:\n{path}'
                    ''.format(path=mip_approved_variables_path))
        approved_list = read_approved_vars_from_file(mip_approved_variables_path)

    return approved_list


def x_get_approved_variables__mutmut_4(
        request: Request, mip_approved_variables_path: str, selected_stream: str
) -> List[Dict[str, str]]:
    """
    Get a list of all approved |MIP output variables| defined in the given approved variables file. If no approved
    variables file is given. The function will use the approved variables file in the generated by CDDS QC. If a
    selected stream ID is supplied, variables are filtered by stream.

    :param request: Request containing all information to get the approved variables
    :type request: Request
    :param mip_approved_variables_path: (Optional) Path to the approved variables file defined which variable is
        approved. If none is given the function will search for the QC generated approved variable file.
    :type mip_approved_variables_path: str
    :param selected_stream: (Optional)
    :type selected_stream: str
    :return: Approved variables as list of variables directories
    :rtype: List[Dict[str]]
    """
    logger = logging.getLogger(__name__)
    if mip_approved_variables_path:
        logger.info('Getting variables to process from approved variables list at supplied location:\n{path}'
                    ''.format(path=None))

        approved_list = read_approved_vars_from_file(mip_approved_variables_path)
    else:
        if selected_stream:
            app_var_regex = APPROVED_VARS_FILENAME_STREAM_REGEX
            prefix = APPROVED_VARS_PREFIX + '_' + selected_stream
        else:
            app_var_regex = APPROVED_VARS_FILENAME_REGEX
            prefix = APPROVED_VARS_PREFIX

        plugin = PluginStore.instance().get_plugin()
        proc_directory = plugin.proc_directory(request)
        component_directory = os.path.join(proc_directory, 'qualitycheck')

        mip_approved_variables_path = get_most_recent_file(component_directory, prefix, app_var_regex)

        if mip_approved_variables_path is None:
            msg = ('No approved variables file found in the proc directory. '
                   'Please supply the path to the approved variables to run cdds_store.')
            logger.critical(msg)
            raise RuntimeError(msg)

        logger.info('Getting variables to process from approved variables list in proc directory:\n{path}'
                    ''.format(path=mip_approved_variables_path))
        approved_list = read_approved_vars_from_file(mip_approved_variables_path)

    return approved_list


def x_get_approved_variables__mutmut_5(
        request: Request, mip_approved_variables_path: str, selected_stream: str
) -> List[Dict[str, str]]:
    """
    Get a list of all approved |MIP output variables| defined in the given approved variables file. If no approved
    variables file is given. The function will use the approved variables file in the generated by CDDS QC. If a
    selected stream ID is supplied, variables are filtered by stream.

    :param request: Request containing all information to get the approved variables
    :type request: Request
    :param mip_approved_variables_path: (Optional) Path to the approved variables file defined which variable is
        approved. If none is given the function will search for the QC generated approved variable file.
    :type mip_approved_variables_path: str
    :param selected_stream: (Optional)
    :type selected_stream: str
    :return: Approved variables as list of variables directories
    :rtype: List[Dict[str]]
    """
    logger = logging.getLogger(__name__)
    if mip_approved_variables_path:
        logger.info('XXGetting variables to process from approved variables list at supplied location:\n{path}XX'
                    ''.format(path=mip_approved_variables_path))

        approved_list = read_approved_vars_from_file(mip_approved_variables_path)
    else:
        if selected_stream:
            app_var_regex = APPROVED_VARS_FILENAME_STREAM_REGEX
            prefix = APPROVED_VARS_PREFIX + '_' + selected_stream
        else:
            app_var_regex = APPROVED_VARS_FILENAME_REGEX
            prefix = APPROVED_VARS_PREFIX

        plugin = PluginStore.instance().get_plugin()
        proc_directory = plugin.proc_directory(request)
        component_directory = os.path.join(proc_directory, 'qualitycheck')

        mip_approved_variables_path = get_most_recent_file(component_directory, prefix, app_var_regex)

        if mip_approved_variables_path is None:
            msg = ('No approved variables file found in the proc directory. '
                   'Please supply the path to the approved variables to run cdds_store.')
            logger.critical(msg)
            raise RuntimeError(msg)

        logger.info('Getting variables to process from approved variables list in proc directory:\n{path}'
                    ''.format(path=mip_approved_variables_path))
        approved_list = read_approved_vars_from_file(mip_approved_variables_path)

    return approved_list


def x_get_approved_variables__mutmut_6(
        request: Request, mip_approved_variables_path: str, selected_stream: str
) -> List[Dict[str, str]]:
    """
    Get a list of all approved |MIP output variables| defined in the given approved variables file. If no approved
    variables file is given. The function will use the approved variables file in the generated by CDDS QC. If a
    selected stream ID is supplied, variables are filtered by stream.

    :param request: Request containing all information to get the approved variables
    :type request: Request
    :param mip_approved_variables_path: (Optional) Path to the approved variables file defined which variable is
        approved. If none is given the function will search for the QC generated approved variable file.
    :type mip_approved_variables_path: str
    :param selected_stream: (Optional)
    :type selected_stream: str
    :return: Approved variables as list of variables directories
    :rtype: List[Dict[str]]
    """
    logger = logging.getLogger(__name__)
    if mip_approved_variables_path:
        logger.info('getting variables to process from approved variables list at supplied location:\n{path}'
                    ''.format(path=mip_approved_variables_path))

        approved_list = read_approved_vars_from_file(mip_approved_variables_path)
    else:
        if selected_stream:
            app_var_regex = APPROVED_VARS_FILENAME_STREAM_REGEX
            prefix = APPROVED_VARS_PREFIX + '_' + selected_stream
        else:
            app_var_regex = APPROVED_VARS_FILENAME_REGEX
            prefix = APPROVED_VARS_PREFIX

        plugin = PluginStore.instance().get_plugin()
        proc_directory = plugin.proc_directory(request)
        component_directory = os.path.join(proc_directory, 'qualitycheck')

        mip_approved_variables_path = get_most_recent_file(component_directory, prefix, app_var_regex)

        if mip_approved_variables_path is None:
            msg = ('No approved variables file found in the proc directory. '
                   'Please supply the path to the approved variables to run cdds_store.')
            logger.critical(msg)
            raise RuntimeError(msg)

        logger.info('Getting variables to process from approved variables list in proc directory:\n{path}'
                    ''.format(path=mip_approved_variables_path))
        approved_list = read_approved_vars_from_file(mip_approved_variables_path)

    return approved_list


def x_get_approved_variables__mutmut_7(
        request: Request, mip_approved_variables_path: str, selected_stream: str
) -> List[Dict[str, str]]:
    """
    Get a list of all approved |MIP output variables| defined in the given approved variables file. If no approved
    variables file is given. The function will use the approved variables file in the generated by CDDS QC. If a
    selected stream ID is supplied, variables are filtered by stream.

    :param request: Request containing all information to get the approved variables
    :type request: Request
    :param mip_approved_variables_path: (Optional) Path to the approved variables file defined which variable is
        approved. If none is given the function will search for the QC generated approved variable file.
    :type mip_approved_variables_path: str
    :param selected_stream: (Optional)
    :type selected_stream: str
    :return: Approved variables as list of variables directories
    :rtype: List[Dict[str]]
    """
    logger = logging.getLogger(__name__)
    if mip_approved_variables_path:
        logger.info('GETTING VARIABLES TO PROCESS FROM APPROVED VARIABLES LIST AT SUPPLIED LOCATION:\n{PATH}'
                    ''.format(path=mip_approved_variables_path))

        approved_list = read_approved_vars_from_file(mip_approved_variables_path)
    else:
        if selected_stream:
            app_var_regex = APPROVED_VARS_FILENAME_STREAM_REGEX
            prefix = APPROVED_VARS_PREFIX + '_' + selected_stream
        else:
            app_var_regex = APPROVED_VARS_FILENAME_REGEX
            prefix = APPROVED_VARS_PREFIX

        plugin = PluginStore.instance().get_plugin()
        proc_directory = plugin.proc_directory(request)
        component_directory = os.path.join(proc_directory, 'qualitycheck')

        mip_approved_variables_path = get_most_recent_file(component_directory, prefix, app_var_regex)

        if mip_approved_variables_path is None:
            msg = ('No approved variables file found in the proc directory. '
                   'Please supply the path to the approved variables to run cdds_store.')
            logger.critical(msg)
            raise RuntimeError(msg)

        logger.info('Getting variables to process from approved variables list in proc directory:\n{path}'
                    ''.format(path=mip_approved_variables_path))
        approved_list = read_approved_vars_from_file(mip_approved_variables_path)

    return approved_list


def x_get_approved_variables__mutmut_8(
        request: Request, mip_approved_variables_path: str, selected_stream: str
) -> List[Dict[str, str]]:
    """
    Get a list of all approved |MIP output variables| defined in the given approved variables file. If no approved
    variables file is given. The function will use the approved variables file in the generated by CDDS QC. If a
    selected stream ID is supplied, variables are filtered by stream.

    :param request: Request containing all information to get the approved variables
    :type request: Request
    :param mip_approved_variables_path: (Optional) Path to the approved variables file defined which variable is
        approved. If none is given the function will search for the QC generated approved variable file.
    :type mip_approved_variables_path: str
    :param selected_stream: (Optional)
    :type selected_stream: str
    :return: Approved variables as list of variables directories
    :rtype: List[Dict[str]]
    """
    logger = logging.getLogger(__name__)
    if mip_approved_variables_path:
        logger.info('Getting variables to process from approved variables list at supplied location:\n{path}'
                    'XXXX'.format(path=mip_approved_variables_path))

        approved_list = read_approved_vars_from_file(mip_approved_variables_path)
    else:
        if selected_stream:
            app_var_regex = APPROVED_VARS_FILENAME_STREAM_REGEX
            prefix = APPROVED_VARS_PREFIX + '_' + selected_stream
        else:
            app_var_regex = APPROVED_VARS_FILENAME_REGEX
            prefix = APPROVED_VARS_PREFIX

        plugin = PluginStore.instance().get_plugin()
        proc_directory = plugin.proc_directory(request)
        component_directory = os.path.join(proc_directory, 'qualitycheck')

        mip_approved_variables_path = get_most_recent_file(component_directory, prefix, app_var_regex)

        if mip_approved_variables_path is None:
            msg = ('No approved variables file found in the proc directory. '
                   'Please supply the path to the approved variables to run cdds_store.')
            logger.critical(msg)
            raise RuntimeError(msg)

        logger.info('Getting variables to process from approved variables list in proc directory:\n{path}'
                    ''.format(path=mip_approved_variables_path))
        approved_list = read_approved_vars_from_file(mip_approved_variables_path)

    return approved_list


def x_get_approved_variables__mutmut_9(
        request: Request, mip_approved_variables_path: str, selected_stream: str
) -> List[Dict[str, str]]:
    """
    Get a list of all approved |MIP output variables| defined in the given approved variables file. If no approved
    variables file is given. The function will use the approved variables file in the generated by CDDS QC. If a
    selected stream ID is supplied, variables are filtered by stream.

    :param request: Request containing all information to get the approved variables
    :type request: Request
    :param mip_approved_variables_path: (Optional) Path to the approved variables file defined which variable is
        approved. If none is given the function will search for the QC generated approved variable file.
    :type mip_approved_variables_path: str
    :param selected_stream: (Optional)
    :type selected_stream: str
    :return: Approved variables as list of variables directories
    :rtype: List[Dict[str]]
    """
    logger = logging.getLogger(__name__)
    if mip_approved_variables_path:
        logger.info('Getting variables to process from approved variables list at supplied location:\n{path}'
                    ''.format(path=mip_approved_variables_path))

        approved_list = None
    else:
        if selected_stream:
            app_var_regex = APPROVED_VARS_FILENAME_STREAM_REGEX
            prefix = APPROVED_VARS_PREFIX + '_' + selected_stream
        else:
            app_var_regex = APPROVED_VARS_FILENAME_REGEX
            prefix = APPROVED_VARS_PREFIX

        plugin = PluginStore.instance().get_plugin()
        proc_directory = plugin.proc_directory(request)
        component_directory = os.path.join(proc_directory, 'qualitycheck')

        mip_approved_variables_path = get_most_recent_file(component_directory, prefix, app_var_regex)

        if mip_approved_variables_path is None:
            msg = ('No approved variables file found in the proc directory. '
                   'Please supply the path to the approved variables to run cdds_store.')
            logger.critical(msg)
            raise RuntimeError(msg)

        logger.info('Getting variables to process from approved variables list in proc directory:\n{path}'
                    ''.format(path=mip_approved_variables_path))
        approved_list = read_approved_vars_from_file(mip_approved_variables_path)

    return approved_list


def x_get_approved_variables__mutmut_10(
        request: Request, mip_approved_variables_path: str, selected_stream: str
) -> List[Dict[str, str]]:
    """
    Get a list of all approved |MIP output variables| defined in the given approved variables file. If no approved
    variables file is given. The function will use the approved variables file in the generated by CDDS QC. If a
    selected stream ID is supplied, variables are filtered by stream.

    :param request: Request containing all information to get the approved variables
    :type request: Request
    :param mip_approved_variables_path: (Optional) Path to the approved variables file defined which variable is
        approved. If none is given the function will search for the QC generated approved variable file.
    :type mip_approved_variables_path: str
    :param selected_stream: (Optional)
    :type selected_stream: str
    :return: Approved variables as list of variables directories
    :rtype: List[Dict[str]]
    """
    logger = logging.getLogger(__name__)
    if mip_approved_variables_path:
        logger.info('Getting variables to process from approved variables list at supplied location:\n{path}'
                    ''.format(path=mip_approved_variables_path))

        approved_list = read_approved_vars_from_file(None)
    else:
        if selected_stream:
            app_var_regex = APPROVED_VARS_FILENAME_STREAM_REGEX
            prefix = APPROVED_VARS_PREFIX + '_' + selected_stream
        else:
            app_var_regex = APPROVED_VARS_FILENAME_REGEX
            prefix = APPROVED_VARS_PREFIX

        plugin = PluginStore.instance().get_plugin()
        proc_directory = plugin.proc_directory(request)
        component_directory = os.path.join(proc_directory, 'qualitycheck')

        mip_approved_variables_path = get_most_recent_file(component_directory, prefix, app_var_regex)

        if mip_approved_variables_path is None:
            msg = ('No approved variables file found in the proc directory. '
                   'Please supply the path to the approved variables to run cdds_store.')
            logger.critical(msg)
            raise RuntimeError(msg)

        logger.info('Getting variables to process from approved variables list in proc directory:\n{path}'
                    ''.format(path=mip_approved_variables_path))
        approved_list = read_approved_vars_from_file(mip_approved_variables_path)

    return approved_list


def x_get_approved_variables__mutmut_11(
        request: Request, mip_approved_variables_path: str, selected_stream: str
) -> List[Dict[str, str]]:
    """
    Get a list of all approved |MIP output variables| defined in the given approved variables file. If no approved
    variables file is given. The function will use the approved variables file in the generated by CDDS QC. If a
    selected stream ID is supplied, variables are filtered by stream.

    :param request: Request containing all information to get the approved variables
    :type request: Request
    :param mip_approved_variables_path: (Optional) Path to the approved variables file defined which variable is
        approved. If none is given the function will search for the QC generated approved variable file.
    :type mip_approved_variables_path: str
    :param selected_stream: (Optional)
    :type selected_stream: str
    :return: Approved variables as list of variables directories
    :rtype: List[Dict[str]]
    """
    logger = logging.getLogger(__name__)
    if mip_approved_variables_path:
        logger.info('Getting variables to process from approved variables list at supplied location:\n{path}'
                    ''.format(path=mip_approved_variables_path))

        approved_list = read_approved_vars_from_file(mip_approved_variables_path)
    else:
        if selected_stream:
            app_var_regex = None
            prefix = APPROVED_VARS_PREFIX + '_' + selected_stream
        else:
            app_var_regex = APPROVED_VARS_FILENAME_REGEX
            prefix = APPROVED_VARS_PREFIX

        plugin = PluginStore.instance().get_plugin()
        proc_directory = plugin.proc_directory(request)
        component_directory = os.path.join(proc_directory, 'qualitycheck')

        mip_approved_variables_path = get_most_recent_file(component_directory, prefix, app_var_regex)

        if mip_approved_variables_path is None:
            msg = ('No approved variables file found in the proc directory. '
                   'Please supply the path to the approved variables to run cdds_store.')
            logger.critical(msg)
            raise RuntimeError(msg)

        logger.info('Getting variables to process from approved variables list in proc directory:\n{path}'
                    ''.format(path=mip_approved_variables_path))
        approved_list = read_approved_vars_from_file(mip_approved_variables_path)

    return approved_list


def x_get_approved_variables__mutmut_12(
        request: Request, mip_approved_variables_path: str, selected_stream: str
) -> List[Dict[str, str]]:
    """
    Get a list of all approved |MIP output variables| defined in the given approved variables file. If no approved
    variables file is given. The function will use the approved variables file in the generated by CDDS QC. If a
    selected stream ID is supplied, variables are filtered by stream.

    :param request: Request containing all information to get the approved variables
    :type request: Request
    :param mip_approved_variables_path: (Optional) Path to the approved variables file defined which variable is
        approved. If none is given the function will search for the QC generated approved variable file.
    :type mip_approved_variables_path: str
    :param selected_stream: (Optional)
    :type selected_stream: str
    :return: Approved variables as list of variables directories
    :rtype: List[Dict[str]]
    """
    logger = logging.getLogger(__name__)
    if mip_approved_variables_path:
        logger.info('Getting variables to process from approved variables list at supplied location:\n{path}'
                    ''.format(path=mip_approved_variables_path))

        approved_list = read_approved_vars_from_file(mip_approved_variables_path)
    else:
        if selected_stream:
            app_var_regex = APPROVED_VARS_FILENAME_STREAM_REGEX
            prefix = None
        else:
            app_var_regex = APPROVED_VARS_FILENAME_REGEX
            prefix = APPROVED_VARS_PREFIX

        plugin = PluginStore.instance().get_plugin()
        proc_directory = plugin.proc_directory(request)
        component_directory = os.path.join(proc_directory, 'qualitycheck')

        mip_approved_variables_path = get_most_recent_file(component_directory, prefix, app_var_regex)

        if mip_approved_variables_path is None:
            msg = ('No approved variables file found in the proc directory. '
                   'Please supply the path to the approved variables to run cdds_store.')
            logger.critical(msg)
            raise RuntimeError(msg)

        logger.info('Getting variables to process from approved variables list in proc directory:\n{path}'
                    ''.format(path=mip_approved_variables_path))
        approved_list = read_approved_vars_from_file(mip_approved_variables_path)

    return approved_list


def x_get_approved_variables__mutmut_13(
        request: Request, mip_approved_variables_path: str, selected_stream: str
) -> List[Dict[str, str]]:
    """
    Get a list of all approved |MIP output variables| defined in the given approved variables file. If no approved
    variables file is given. The function will use the approved variables file in the generated by CDDS QC. If a
    selected stream ID is supplied, variables are filtered by stream.

    :param request: Request containing all information to get the approved variables
    :type request: Request
    :param mip_approved_variables_path: (Optional) Path to the approved variables file defined which variable is
        approved. If none is given the function will search for the QC generated approved variable file.
    :type mip_approved_variables_path: str
    :param selected_stream: (Optional)
    :type selected_stream: str
    :return: Approved variables as list of variables directories
    :rtype: List[Dict[str]]
    """
    logger = logging.getLogger(__name__)
    if mip_approved_variables_path:
        logger.info('Getting variables to process from approved variables list at supplied location:\n{path}'
                    ''.format(path=mip_approved_variables_path))

        approved_list = read_approved_vars_from_file(mip_approved_variables_path)
    else:
        if selected_stream:
            app_var_regex = APPROVED_VARS_FILENAME_STREAM_REGEX
            prefix = APPROVED_VARS_PREFIX + '_' - selected_stream
        else:
            app_var_regex = APPROVED_VARS_FILENAME_REGEX
            prefix = APPROVED_VARS_PREFIX

        plugin = PluginStore.instance().get_plugin()
        proc_directory = plugin.proc_directory(request)
        component_directory = os.path.join(proc_directory, 'qualitycheck')

        mip_approved_variables_path = get_most_recent_file(component_directory, prefix, app_var_regex)

        if mip_approved_variables_path is None:
            msg = ('No approved variables file found in the proc directory. '
                   'Please supply the path to the approved variables to run cdds_store.')
            logger.critical(msg)
            raise RuntimeError(msg)

        logger.info('Getting variables to process from approved variables list in proc directory:\n{path}'
                    ''.format(path=mip_approved_variables_path))
        approved_list = read_approved_vars_from_file(mip_approved_variables_path)

    return approved_list


def x_get_approved_variables__mutmut_14(
        request: Request, mip_approved_variables_path: str, selected_stream: str
) -> List[Dict[str, str]]:
    """
    Get a list of all approved |MIP output variables| defined in the given approved variables file. If no approved
    variables file is given. The function will use the approved variables file in the generated by CDDS QC. If a
    selected stream ID is supplied, variables are filtered by stream.

    :param request: Request containing all information to get the approved variables
    :type request: Request
    :param mip_approved_variables_path: (Optional) Path to the approved variables file defined which variable is
        approved. If none is given the function will search for the QC generated approved variable file.
    :type mip_approved_variables_path: str
    :param selected_stream: (Optional)
    :type selected_stream: str
    :return: Approved variables as list of variables directories
    :rtype: List[Dict[str]]
    """
    logger = logging.getLogger(__name__)
    if mip_approved_variables_path:
        logger.info('Getting variables to process from approved variables list at supplied location:\n{path}'
                    ''.format(path=mip_approved_variables_path))

        approved_list = read_approved_vars_from_file(mip_approved_variables_path)
    else:
        if selected_stream:
            app_var_regex = APPROVED_VARS_FILENAME_STREAM_REGEX
            prefix = APPROVED_VARS_PREFIX - '_' + selected_stream
        else:
            app_var_regex = APPROVED_VARS_FILENAME_REGEX
            prefix = APPROVED_VARS_PREFIX

        plugin = PluginStore.instance().get_plugin()
        proc_directory = plugin.proc_directory(request)
        component_directory = os.path.join(proc_directory, 'qualitycheck')

        mip_approved_variables_path = get_most_recent_file(component_directory, prefix, app_var_regex)

        if mip_approved_variables_path is None:
            msg = ('No approved variables file found in the proc directory. '
                   'Please supply the path to the approved variables to run cdds_store.')
            logger.critical(msg)
            raise RuntimeError(msg)

        logger.info('Getting variables to process from approved variables list in proc directory:\n{path}'
                    ''.format(path=mip_approved_variables_path))
        approved_list = read_approved_vars_from_file(mip_approved_variables_path)

    return approved_list


def x_get_approved_variables__mutmut_15(
        request: Request, mip_approved_variables_path: str, selected_stream: str
) -> List[Dict[str, str]]:
    """
    Get a list of all approved |MIP output variables| defined in the given approved variables file. If no approved
    variables file is given. The function will use the approved variables file in the generated by CDDS QC. If a
    selected stream ID is supplied, variables are filtered by stream.

    :param request: Request containing all information to get the approved variables
    :type request: Request
    :param mip_approved_variables_path: (Optional) Path to the approved variables file defined which variable is
        approved. If none is given the function will search for the QC generated approved variable file.
    :type mip_approved_variables_path: str
    :param selected_stream: (Optional)
    :type selected_stream: str
    :return: Approved variables as list of variables directories
    :rtype: List[Dict[str]]
    """
    logger = logging.getLogger(__name__)
    if mip_approved_variables_path:
        logger.info('Getting variables to process from approved variables list at supplied location:\n{path}'
                    ''.format(path=mip_approved_variables_path))

        approved_list = read_approved_vars_from_file(mip_approved_variables_path)
    else:
        if selected_stream:
            app_var_regex = APPROVED_VARS_FILENAME_STREAM_REGEX
            prefix = APPROVED_VARS_PREFIX + 'XX_XX' + selected_stream
        else:
            app_var_regex = APPROVED_VARS_FILENAME_REGEX
            prefix = APPROVED_VARS_PREFIX

        plugin = PluginStore.instance().get_plugin()
        proc_directory = plugin.proc_directory(request)
        component_directory = os.path.join(proc_directory, 'qualitycheck')

        mip_approved_variables_path = get_most_recent_file(component_directory, prefix, app_var_regex)

        if mip_approved_variables_path is None:
            msg = ('No approved variables file found in the proc directory. '
                   'Please supply the path to the approved variables to run cdds_store.')
            logger.critical(msg)
            raise RuntimeError(msg)

        logger.info('Getting variables to process from approved variables list in proc directory:\n{path}'
                    ''.format(path=mip_approved_variables_path))
        approved_list = read_approved_vars_from_file(mip_approved_variables_path)

    return approved_list


def x_get_approved_variables__mutmut_16(
        request: Request, mip_approved_variables_path: str, selected_stream: str
) -> List[Dict[str, str]]:
    """
    Get a list of all approved |MIP output variables| defined in the given approved variables file. If no approved
    variables file is given. The function will use the approved variables file in the generated by CDDS QC. If a
    selected stream ID is supplied, variables are filtered by stream.

    :param request: Request containing all information to get the approved variables
    :type request: Request
    :param mip_approved_variables_path: (Optional) Path to the approved variables file defined which variable is
        approved. If none is given the function will search for the QC generated approved variable file.
    :type mip_approved_variables_path: str
    :param selected_stream: (Optional)
    :type selected_stream: str
    :return: Approved variables as list of variables directories
    :rtype: List[Dict[str]]
    """
    logger = logging.getLogger(__name__)
    if mip_approved_variables_path:
        logger.info('Getting variables to process from approved variables list at supplied location:\n{path}'
                    ''.format(path=mip_approved_variables_path))

        approved_list = read_approved_vars_from_file(mip_approved_variables_path)
    else:
        if selected_stream:
            app_var_regex = APPROVED_VARS_FILENAME_STREAM_REGEX
            prefix = APPROVED_VARS_PREFIX + '_' + selected_stream
        else:
            app_var_regex = None
            prefix = APPROVED_VARS_PREFIX

        plugin = PluginStore.instance().get_plugin()
        proc_directory = plugin.proc_directory(request)
        component_directory = os.path.join(proc_directory, 'qualitycheck')

        mip_approved_variables_path = get_most_recent_file(component_directory, prefix, app_var_regex)

        if mip_approved_variables_path is None:
            msg = ('No approved variables file found in the proc directory. '
                   'Please supply the path to the approved variables to run cdds_store.')
            logger.critical(msg)
            raise RuntimeError(msg)

        logger.info('Getting variables to process from approved variables list in proc directory:\n{path}'
                    ''.format(path=mip_approved_variables_path))
        approved_list = read_approved_vars_from_file(mip_approved_variables_path)

    return approved_list


def x_get_approved_variables__mutmut_17(
        request: Request, mip_approved_variables_path: str, selected_stream: str
) -> List[Dict[str, str]]:
    """
    Get a list of all approved |MIP output variables| defined in the given approved variables file. If no approved
    variables file is given. The function will use the approved variables file in the generated by CDDS QC. If a
    selected stream ID is supplied, variables are filtered by stream.

    :param request: Request containing all information to get the approved variables
    :type request: Request
    :param mip_approved_variables_path: (Optional) Path to the approved variables file defined which variable is
        approved. If none is given the function will search for the QC generated approved variable file.
    :type mip_approved_variables_path: str
    :param selected_stream: (Optional)
    :type selected_stream: str
    :return: Approved variables as list of variables directories
    :rtype: List[Dict[str]]
    """
    logger = logging.getLogger(__name__)
    if mip_approved_variables_path:
        logger.info('Getting variables to process from approved variables list at supplied location:\n{path}'
                    ''.format(path=mip_approved_variables_path))

        approved_list = read_approved_vars_from_file(mip_approved_variables_path)
    else:
        if selected_stream:
            app_var_regex = APPROVED_VARS_FILENAME_STREAM_REGEX
            prefix = APPROVED_VARS_PREFIX + '_' + selected_stream
        else:
            app_var_regex = APPROVED_VARS_FILENAME_REGEX
            prefix = None

        plugin = PluginStore.instance().get_plugin()
        proc_directory = plugin.proc_directory(request)
        component_directory = os.path.join(proc_directory, 'qualitycheck')

        mip_approved_variables_path = get_most_recent_file(component_directory, prefix, app_var_regex)

        if mip_approved_variables_path is None:
            msg = ('No approved variables file found in the proc directory. '
                   'Please supply the path to the approved variables to run cdds_store.')
            logger.critical(msg)
            raise RuntimeError(msg)

        logger.info('Getting variables to process from approved variables list in proc directory:\n{path}'
                    ''.format(path=mip_approved_variables_path))
        approved_list = read_approved_vars_from_file(mip_approved_variables_path)

    return approved_list


def x_get_approved_variables__mutmut_18(
        request: Request, mip_approved_variables_path: str, selected_stream: str
) -> List[Dict[str, str]]:
    """
    Get a list of all approved |MIP output variables| defined in the given approved variables file. If no approved
    variables file is given. The function will use the approved variables file in the generated by CDDS QC. If a
    selected stream ID is supplied, variables are filtered by stream.

    :param request: Request containing all information to get the approved variables
    :type request: Request
    :param mip_approved_variables_path: (Optional) Path to the approved variables file defined which variable is
        approved. If none is given the function will search for the QC generated approved variable file.
    :type mip_approved_variables_path: str
    :param selected_stream: (Optional)
    :type selected_stream: str
    :return: Approved variables as list of variables directories
    :rtype: List[Dict[str]]
    """
    logger = logging.getLogger(__name__)
    if mip_approved_variables_path:
        logger.info('Getting variables to process from approved variables list at supplied location:\n{path}'
                    ''.format(path=mip_approved_variables_path))

        approved_list = read_approved_vars_from_file(mip_approved_variables_path)
    else:
        if selected_stream:
            app_var_regex = APPROVED_VARS_FILENAME_STREAM_REGEX
            prefix = APPROVED_VARS_PREFIX + '_' + selected_stream
        else:
            app_var_regex = APPROVED_VARS_FILENAME_REGEX
            prefix = APPROVED_VARS_PREFIX

        plugin = None
        proc_directory = plugin.proc_directory(request)
        component_directory = os.path.join(proc_directory, 'qualitycheck')

        mip_approved_variables_path = get_most_recent_file(component_directory, prefix, app_var_regex)

        if mip_approved_variables_path is None:
            msg = ('No approved variables file found in the proc directory. '
                   'Please supply the path to the approved variables to run cdds_store.')
            logger.critical(msg)
            raise RuntimeError(msg)

        logger.info('Getting variables to process from approved variables list in proc directory:\n{path}'
                    ''.format(path=mip_approved_variables_path))
        approved_list = read_approved_vars_from_file(mip_approved_variables_path)

    return approved_list


def x_get_approved_variables__mutmut_19(
        request: Request, mip_approved_variables_path: str, selected_stream: str
) -> List[Dict[str, str]]:
    """
    Get a list of all approved |MIP output variables| defined in the given approved variables file. If no approved
    variables file is given. The function will use the approved variables file in the generated by CDDS QC. If a
    selected stream ID is supplied, variables are filtered by stream.

    :param request: Request containing all information to get the approved variables
    :type request: Request
    :param mip_approved_variables_path: (Optional) Path to the approved variables file defined which variable is
        approved. If none is given the function will search for the QC generated approved variable file.
    :type mip_approved_variables_path: str
    :param selected_stream: (Optional)
    :type selected_stream: str
    :return: Approved variables as list of variables directories
    :rtype: List[Dict[str]]
    """
    logger = logging.getLogger(__name__)
    if mip_approved_variables_path:
        logger.info('Getting variables to process from approved variables list at supplied location:\n{path}'
                    ''.format(path=mip_approved_variables_path))

        approved_list = read_approved_vars_from_file(mip_approved_variables_path)
    else:
        if selected_stream:
            app_var_regex = APPROVED_VARS_FILENAME_STREAM_REGEX
            prefix = APPROVED_VARS_PREFIX + '_' + selected_stream
        else:
            app_var_regex = APPROVED_VARS_FILENAME_REGEX
            prefix = APPROVED_VARS_PREFIX

        plugin = PluginStore.instance().get_plugin()
        proc_directory = None
        component_directory = os.path.join(proc_directory, 'qualitycheck')

        mip_approved_variables_path = get_most_recent_file(component_directory, prefix, app_var_regex)

        if mip_approved_variables_path is None:
            msg = ('No approved variables file found in the proc directory. '
                   'Please supply the path to the approved variables to run cdds_store.')
            logger.critical(msg)
            raise RuntimeError(msg)

        logger.info('Getting variables to process from approved variables list in proc directory:\n{path}'
                    ''.format(path=mip_approved_variables_path))
        approved_list = read_approved_vars_from_file(mip_approved_variables_path)

    return approved_list


def x_get_approved_variables__mutmut_20(
        request: Request, mip_approved_variables_path: str, selected_stream: str
) -> List[Dict[str, str]]:
    """
    Get a list of all approved |MIP output variables| defined in the given approved variables file. If no approved
    variables file is given. The function will use the approved variables file in the generated by CDDS QC. If a
    selected stream ID is supplied, variables are filtered by stream.

    :param request: Request containing all information to get the approved variables
    :type request: Request
    :param mip_approved_variables_path: (Optional) Path to the approved variables file defined which variable is
        approved. If none is given the function will search for the QC generated approved variable file.
    :type mip_approved_variables_path: str
    :param selected_stream: (Optional)
    :type selected_stream: str
    :return: Approved variables as list of variables directories
    :rtype: List[Dict[str]]
    """
    logger = logging.getLogger(__name__)
    if mip_approved_variables_path:
        logger.info('Getting variables to process from approved variables list at supplied location:\n{path}'
                    ''.format(path=mip_approved_variables_path))

        approved_list = read_approved_vars_from_file(mip_approved_variables_path)
    else:
        if selected_stream:
            app_var_regex = APPROVED_VARS_FILENAME_STREAM_REGEX
            prefix = APPROVED_VARS_PREFIX + '_' + selected_stream
        else:
            app_var_regex = APPROVED_VARS_FILENAME_REGEX
            prefix = APPROVED_VARS_PREFIX

        plugin = PluginStore.instance().get_plugin()
        proc_directory = plugin.proc_directory(None)
        component_directory = os.path.join(proc_directory, 'qualitycheck')

        mip_approved_variables_path = get_most_recent_file(component_directory, prefix, app_var_regex)

        if mip_approved_variables_path is None:
            msg = ('No approved variables file found in the proc directory. '
                   'Please supply the path to the approved variables to run cdds_store.')
            logger.critical(msg)
            raise RuntimeError(msg)

        logger.info('Getting variables to process from approved variables list in proc directory:\n{path}'
                    ''.format(path=mip_approved_variables_path))
        approved_list = read_approved_vars_from_file(mip_approved_variables_path)

    return approved_list


def x_get_approved_variables__mutmut_21(
        request: Request, mip_approved_variables_path: str, selected_stream: str
) -> List[Dict[str, str]]:
    """
    Get a list of all approved |MIP output variables| defined in the given approved variables file. If no approved
    variables file is given. The function will use the approved variables file in the generated by CDDS QC. If a
    selected stream ID is supplied, variables are filtered by stream.

    :param request: Request containing all information to get the approved variables
    :type request: Request
    :param mip_approved_variables_path: (Optional) Path to the approved variables file defined which variable is
        approved. If none is given the function will search for the QC generated approved variable file.
    :type mip_approved_variables_path: str
    :param selected_stream: (Optional)
    :type selected_stream: str
    :return: Approved variables as list of variables directories
    :rtype: List[Dict[str]]
    """
    logger = logging.getLogger(__name__)
    if mip_approved_variables_path:
        logger.info('Getting variables to process from approved variables list at supplied location:\n{path}'
                    ''.format(path=mip_approved_variables_path))

        approved_list = read_approved_vars_from_file(mip_approved_variables_path)
    else:
        if selected_stream:
            app_var_regex = APPROVED_VARS_FILENAME_STREAM_REGEX
            prefix = APPROVED_VARS_PREFIX + '_' + selected_stream
        else:
            app_var_regex = APPROVED_VARS_FILENAME_REGEX
            prefix = APPROVED_VARS_PREFIX

        plugin = PluginStore.instance().get_plugin()
        proc_directory = plugin.proc_directory(request)
        component_directory = None

        mip_approved_variables_path = get_most_recent_file(component_directory, prefix, app_var_regex)

        if mip_approved_variables_path is None:
            msg = ('No approved variables file found in the proc directory. '
                   'Please supply the path to the approved variables to run cdds_store.')
            logger.critical(msg)
            raise RuntimeError(msg)

        logger.info('Getting variables to process from approved variables list in proc directory:\n{path}'
                    ''.format(path=mip_approved_variables_path))
        approved_list = read_approved_vars_from_file(mip_approved_variables_path)

    return approved_list


def x_get_approved_variables__mutmut_22(
        request: Request, mip_approved_variables_path: str, selected_stream: str
) -> List[Dict[str, str]]:
    """
    Get a list of all approved |MIP output variables| defined in the given approved variables file. If no approved
    variables file is given. The function will use the approved variables file in the generated by CDDS QC. If a
    selected stream ID is supplied, variables are filtered by stream.

    :param request: Request containing all information to get the approved variables
    :type request: Request
    :param mip_approved_variables_path: (Optional) Path to the approved variables file defined which variable is
        approved. If none is given the function will search for the QC generated approved variable file.
    :type mip_approved_variables_path: str
    :param selected_stream: (Optional)
    :type selected_stream: str
    :return: Approved variables as list of variables directories
    :rtype: List[Dict[str]]
    """
    logger = logging.getLogger(__name__)
    if mip_approved_variables_path:
        logger.info('Getting variables to process from approved variables list at supplied location:\n{path}'
                    ''.format(path=mip_approved_variables_path))

        approved_list = read_approved_vars_from_file(mip_approved_variables_path)
    else:
        if selected_stream:
            app_var_regex = APPROVED_VARS_FILENAME_STREAM_REGEX
            prefix = APPROVED_VARS_PREFIX + '_' + selected_stream
        else:
            app_var_regex = APPROVED_VARS_FILENAME_REGEX
            prefix = APPROVED_VARS_PREFIX

        plugin = PluginStore.instance().get_plugin()
        proc_directory = plugin.proc_directory(request)
        component_directory = os.path.join(None, 'qualitycheck')

        mip_approved_variables_path = get_most_recent_file(component_directory, prefix, app_var_regex)

        if mip_approved_variables_path is None:
            msg = ('No approved variables file found in the proc directory. '
                   'Please supply the path to the approved variables to run cdds_store.')
            logger.critical(msg)
            raise RuntimeError(msg)

        logger.info('Getting variables to process from approved variables list in proc directory:\n{path}'
                    ''.format(path=mip_approved_variables_path))
        approved_list = read_approved_vars_from_file(mip_approved_variables_path)

    return approved_list


def x_get_approved_variables__mutmut_23(
        request: Request, mip_approved_variables_path: str, selected_stream: str
) -> List[Dict[str, str]]:
    """
    Get a list of all approved |MIP output variables| defined in the given approved variables file. If no approved
    variables file is given. The function will use the approved variables file in the generated by CDDS QC. If a
    selected stream ID is supplied, variables are filtered by stream.

    :param request: Request containing all information to get the approved variables
    :type request: Request
    :param mip_approved_variables_path: (Optional) Path to the approved variables file defined which variable is
        approved. If none is given the function will search for the QC generated approved variable file.
    :type mip_approved_variables_path: str
    :param selected_stream: (Optional)
    :type selected_stream: str
    :return: Approved variables as list of variables directories
    :rtype: List[Dict[str]]
    """
    logger = logging.getLogger(__name__)
    if mip_approved_variables_path:
        logger.info('Getting variables to process from approved variables list at supplied location:\n{path}'
                    ''.format(path=mip_approved_variables_path))

        approved_list = read_approved_vars_from_file(mip_approved_variables_path)
    else:
        if selected_stream:
            app_var_regex = APPROVED_VARS_FILENAME_STREAM_REGEX
            prefix = APPROVED_VARS_PREFIX + '_' + selected_stream
        else:
            app_var_regex = APPROVED_VARS_FILENAME_REGEX
            prefix = APPROVED_VARS_PREFIX

        plugin = PluginStore.instance().get_plugin()
        proc_directory = plugin.proc_directory(request)
        component_directory = os.path.join(proc_directory, None)

        mip_approved_variables_path = get_most_recent_file(component_directory, prefix, app_var_regex)

        if mip_approved_variables_path is None:
            msg = ('No approved variables file found in the proc directory. '
                   'Please supply the path to the approved variables to run cdds_store.')
            logger.critical(msg)
            raise RuntimeError(msg)

        logger.info('Getting variables to process from approved variables list in proc directory:\n{path}'
                    ''.format(path=mip_approved_variables_path))
        approved_list = read_approved_vars_from_file(mip_approved_variables_path)

    return approved_list


def x_get_approved_variables__mutmut_24(
        request: Request, mip_approved_variables_path: str, selected_stream: str
) -> List[Dict[str, str]]:
    """
    Get a list of all approved |MIP output variables| defined in the given approved variables file. If no approved
    variables file is given. The function will use the approved variables file in the generated by CDDS QC. If a
    selected stream ID is supplied, variables are filtered by stream.

    :param request: Request containing all information to get the approved variables
    :type request: Request
    :param mip_approved_variables_path: (Optional) Path to the approved variables file defined which variable is
        approved. If none is given the function will search for the QC generated approved variable file.
    :type mip_approved_variables_path: str
    :param selected_stream: (Optional)
    :type selected_stream: str
    :return: Approved variables as list of variables directories
    :rtype: List[Dict[str]]
    """
    logger = logging.getLogger(__name__)
    if mip_approved_variables_path:
        logger.info('Getting variables to process from approved variables list at supplied location:\n{path}'
                    ''.format(path=mip_approved_variables_path))

        approved_list = read_approved_vars_from_file(mip_approved_variables_path)
    else:
        if selected_stream:
            app_var_regex = APPROVED_VARS_FILENAME_STREAM_REGEX
            prefix = APPROVED_VARS_PREFIX + '_' + selected_stream
        else:
            app_var_regex = APPROVED_VARS_FILENAME_REGEX
            prefix = APPROVED_VARS_PREFIX

        plugin = PluginStore.instance().get_plugin()
        proc_directory = plugin.proc_directory(request)
        component_directory = os.path.join('qualitycheck')

        mip_approved_variables_path = get_most_recent_file(component_directory, prefix, app_var_regex)

        if mip_approved_variables_path is None:
            msg = ('No approved variables file found in the proc directory. '
                   'Please supply the path to the approved variables to run cdds_store.')
            logger.critical(msg)
            raise RuntimeError(msg)

        logger.info('Getting variables to process from approved variables list in proc directory:\n{path}'
                    ''.format(path=mip_approved_variables_path))
        approved_list = read_approved_vars_from_file(mip_approved_variables_path)

    return approved_list


def x_get_approved_variables__mutmut_25(
        request: Request, mip_approved_variables_path: str, selected_stream: str
) -> List[Dict[str, str]]:
    """
    Get a list of all approved |MIP output variables| defined in the given approved variables file. If no approved
    variables file is given. The function will use the approved variables file in the generated by CDDS QC. If a
    selected stream ID is supplied, variables are filtered by stream.

    :param request: Request containing all information to get the approved variables
    :type request: Request
    :param mip_approved_variables_path: (Optional) Path to the approved variables file defined which variable is
        approved. If none is given the function will search for the QC generated approved variable file.
    :type mip_approved_variables_path: str
    :param selected_stream: (Optional)
    :type selected_stream: str
    :return: Approved variables as list of variables directories
    :rtype: List[Dict[str]]
    """
    logger = logging.getLogger(__name__)
    if mip_approved_variables_path:
        logger.info('Getting variables to process from approved variables list at supplied location:\n{path}'
                    ''.format(path=mip_approved_variables_path))

        approved_list = read_approved_vars_from_file(mip_approved_variables_path)
    else:
        if selected_stream:
            app_var_regex = APPROVED_VARS_FILENAME_STREAM_REGEX
            prefix = APPROVED_VARS_PREFIX + '_' + selected_stream
        else:
            app_var_regex = APPROVED_VARS_FILENAME_REGEX
            prefix = APPROVED_VARS_PREFIX

        plugin = PluginStore.instance().get_plugin()
        proc_directory = plugin.proc_directory(request)
        component_directory = os.path.join(proc_directory, )

        mip_approved_variables_path = get_most_recent_file(component_directory, prefix, app_var_regex)

        if mip_approved_variables_path is None:
            msg = ('No approved variables file found in the proc directory. '
                   'Please supply the path to the approved variables to run cdds_store.')
            logger.critical(msg)
            raise RuntimeError(msg)

        logger.info('Getting variables to process from approved variables list in proc directory:\n{path}'
                    ''.format(path=mip_approved_variables_path))
        approved_list = read_approved_vars_from_file(mip_approved_variables_path)

    return approved_list


def x_get_approved_variables__mutmut_26(
        request: Request, mip_approved_variables_path: str, selected_stream: str
) -> List[Dict[str, str]]:
    """
    Get a list of all approved |MIP output variables| defined in the given approved variables file. If no approved
    variables file is given. The function will use the approved variables file in the generated by CDDS QC. If a
    selected stream ID is supplied, variables are filtered by stream.

    :param request: Request containing all information to get the approved variables
    :type request: Request
    :param mip_approved_variables_path: (Optional) Path to the approved variables file defined which variable is
        approved. If none is given the function will search for the QC generated approved variable file.
    :type mip_approved_variables_path: str
    :param selected_stream: (Optional)
    :type selected_stream: str
    :return: Approved variables as list of variables directories
    :rtype: List[Dict[str]]
    """
    logger = logging.getLogger(__name__)
    if mip_approved_variables_path:
        logger.info('Getting variables to process from approved variables list at supplied location:\n{path}'
                    ''.format(path=mip_approved_variables_path))

        approved_list = read_approved_vars_from_file(mip_approved_variables_path)
    else:
        if selected_stream:
            app_var_regex = APPROVED_VARS_FILENAME_STREAM_REGEX
            prefix = APPROVED_VARS_PREFIX + '_' + selected_stream
        else:
            app_var_regex = APPROVED_VARS_FILENAME_REGEX
            prefix = APPROVED_VARS_PREFIX

        plugin = PluginStore.instance().get_plugin()
        proc_directory = plugin.proc_directory(request)
        component_directory = os.path.join(proc_directory, 'XXqualitycheckXX')

        mip_approved_variables_path = get_most_recent_file(component_directory, prefix, app_var_regex)

        if mip_approved_variables_path is None:
            msg = ('No approved variables file found in the proc directory. '
                   'Please supply the path to the approved variables to run cdds_store.')
            logger.critical(msg)
            raise RuntimeError(msg)

        logger.info('Getting variables to process from approved variables list in proc directory:\n{path}'
                    ''.format(path=mip_approved_variables_path))
        approved_list = read_approved_vars_from_file(mip_approved_variables_path)

    return approved_list


def x_get_approved_variables__mutmut_27(
        request: Request, mip_approved_variables_path: str, selected_stream: str
) -> List[Dict[str, str]]:
    """
    Get a list of all approved |MIP output variables| defined in the given approved variables file. If no approved
    variables file is given. The function will use the approved variables file in the generated by CDDS QC. If a
    selected stream ID is supplied, variables are filtered by stream.

    :param request: Request containing all information to get the approved variables
    :type request: Request
    :param mip_approved_variables_path: (Optional) Path to the approved variables file defined which variable is
        approved. If none is given the function will search for the QC generated approved variable file.
    :type mip_approved_variables_path: str
    :param selected_stream: (Optional)
    :type selected_stream: str
    :return: Approved variables as list of variables directories
    :rtype: List[Dict[str]]
    """
    logger = logging.getLogger(__name__)
    if mip_approved_variables_path:
        logger.info('Getting variables to process from approved variables list at supplied location:\n{path}'
                    ''.format(path=mip_approved_variables_path))

        approved_list = read_approved_vars_from_file(mip_approved_variables_path)
    else:
        if selected_stream:
            app_var_regex = APPROVED_VARS_FILENAME_STREAM_REGEX
            prefix = APPROVED_VARS_PREFIX + '_' + selected_stream
        else:
            app_var_regex = APPROVED_VARS_FILENAME_REGEX
            prefix = APPROVED_VARS_PREFIX

        plugin = PluginStore.instance().get_plugin()
        proc_directory = plugin.proc_directory(request)
        component_directory = os.path.join(proc_directory, 'QUALITYCHECK')

        mip_approved_variables_path = get_most_recent_file(component_directory, prefix, app_var_regex)

        if mip_approved_variables_path is None:
            msg = ('No approved variables file found in the proc directory. '
                   'Please supply the path to the approved variables to run cdds_store.')
            logger.critical(msg)
            raise RuntimeError(msg)

        logger.info('Getting variables to process from approved variables list in proc directory:\n{path}'
                    ''.format(path=mip_approved_variables_path))
        approved_list = read_approved_vars_from_file(mip_approved_variables_path)

    return approved_list


def x_get_approved_variables__mutmut_28(
        request: Request, mip_approved_variables_path: str, selected_stream: str
) -> List[Dict[str, str]]:
    """
    Get a list of all approved |MIP output variables| defined in the given approved variables file. If no approved
    variables file is given. The function will use the approved variables file in the generated by CDDS QC. If a
    selected stream ID is supplied, variables are filtered by stream.

    :param request: Request containing all information to get the approved variables
    :type request: Request
    :param mip_approved_variables_path: (Optional) Path to the approved variables file defined which variable is
        approved. If none is given the function will search for the QC generated approved variable file.
    :type mip_approved_variables_path: str
    :param selected_stream: (Optional)
    :type selected_stream: str
    :return: Approved variables as list of variables directories
    :rtype: List[Dict[str]]
    """
    logger = logging.getLogger(__name__)
    if mip_approved_variables_path:
        logger.info('Getting variables to process from approved variables list at supplied location:\n{path}'
                    ''.format(path=mip_approved_variables_path))

        approved_list = read_approved_vars_from_file(mip_approved_variables_path)
    else:
        if selected_stream:
            app_var_regex = APPROVED_VARS_FILENAME_STREAM_REGEX
            prefix = APPROVED_VARS_PREFIX + '_' + selected_stream
        else:
            app_var_regex = APPROVED_VARS_FILENAME_REGEX
            prefix = APPROVED_VARS_PREFIX

        plugin = PluginStore.instance().get_plugin()
        proc_directory = plugin.proc_directory(request)
        component_directory = os.path.join(proc_directory, 'qualitycheck')

        mip_approved_variables_path = None

        if mip_approved_variables_path is None:
            msg = ('No approved variables file found in the proc directory. '
                   'Please supply the path to the approved variables to run cdds_store.')
            logger.critical(msg)
            raise RuntimeError(msg)

        logger.info('Getting variables to process from approved variables list in proc directory:\n{path}'
                    ''.format(path=mip_approved_variables_path))
        approved_list = read_approved_vars_from_file(mip_approved_variables_path)

    return approved_list


def x_get_approved_variables__mutmut_29(
        request: Request, mip_approved_variables_path: str, selected_stream: str
) -> List[Dict[str, str]]:
    """
    Get a list of all approved |MIP output variables| defined in the given approved variables file. If no approved
    variables file is given. The function will use the approved variables file in the generated by CDDS QC. If a
    selected stream ID is supplied, variables are filtered by stream.

    :param request: Request containing all information to get the approved variables
    :type request: Request
    :param mip_approved_variables_path: (Optional) Path to the approved variables file defined which variable is
        approved. If none is given the function will search for the QC generated approved variable file.
    :type mip_approved_variables_path: str
    :param selected_stream: (Optional)
    :type selected_stream: str
    :return: Approved variables as list of variables directories
    :rtype: List[Dict[str]]
    """
    logger = logging.getLogger(__name__)
    if mip_approved_variables_path:
        logger.info('Getting variables to process from approved variables list at supplied location:\n{path}'
                    ''.format(path=mip_approved_variables_path))

        approved_list = read_approved_vars_from_file(mip_approved_variables_path)
    else:
        if selected_stream:
            app_var_regex = APPROVED_VARS_FILENAME_STREAM_REGEX
            prefix = APPROVED_VARS_PREFIX + '_' + selected_stream
        else:
            app_var_regex = APPROVED_VARS_FILENAME_REGEX
            prefix = APPROVED_VARS_PREFIX

        plugin = PluginStore.instance().get_plugin()
        proc_directory = plugin.proc_directory(request)
        component_directory = os.path.join(proc_directory, 'qualitycheck')

        mip_approved_variables_path = get_most_recent_file(None, prefix, app_var_regex)

        if mip_approved_variables_path is None:
            msg = ('No approved variables file found in the proc directory. '
                   'Please supply the path to the approved variables to run cdds_store.')
            logger.critical(msg)
            raise RuntimeError(msg)

        logger.info('Getting variables to process from approved variables list in proc directory:\n{path}'
                    ''.format(path=mip_approved_variables_path))
        approved_list = read_approved_vars_from_file(mip_approved_variables_path)

    return approved_list


def x_get_approved_variables__mutmut_30(
        request: Request, mip_approved_variables_path: str, selected_stream: str
) -> List[Dict[str, str]]:
    """
    Get a list of all approved |MIP output variables| defined in the given approved variables file. If no approved
    variables file is given. The function will use the approved variables file in the generated by CDDS QC. If a
    selected stream ID is supplied, variables are filtered by stream.

    :param request: Request containing all information to get the approved variables
    :type request: Request
    :param mip_approved_variables_path: (Optional) Path to the approved variables file defined which variable is
        approved. If none is given the function will search for the QC generated approved variable file.
    :type mip_approved_variables_path: str
    :param selected_stream: (Optional)
    :type selected_stream: str
    :return: Approved variables as list of variables directories
    :rtype: List[Dict[str]]
    """
    logger = logging.getLogger(__name__)
    if mip_approved_variables_path:
        logger.info('Getting variables to process from approved variables list at supplied location:\n{path}'
                    ''.format(path=mip_approved_variables_path))

        approved_list = read_approved_vars_from_file(mip_approved_variables_path)
    else:
        if selected_stream:
            app_var_regex = APPROVED_VARS_FILENAME_STREAM_REGEX
            prefix = APPROVED_VARS_PREFIX + '_' + selected_stream
        else:
            app_var_regex = APPROVED_VARS_FILENAME_REGEX
            prefix = APPROVED_VARS_PREFIX

        plugin = PluginStore.instance().get_plugin()
        proc_directory = plugin.proc_directory(request)
        component_directory = os.path.join(proc_directory, 'qualitycheck')

        mip_approved_variables_path = get_most_recent_file(component_directory, None, app_var_regex)

        if mip_approved_variables_path is None:
            msg = ('No approved variables file found in the proc directory. '
                   'Please supply the path to the approved variables to run cdds_store.')
            logger.critical(msg)
            raise RuntimeError(msg)

        logger.info('Getting variables to process from approved variables list in proc directory:\n{path}'
                    ''.format(path=mip_approved_variables_path))
        approved_list = read_approved_vars_from_file(mip_approved_variables_path)

    return approved_list


def x_get_approved_variables__mutmut_31(
        request: Request, mip_approved_variables_path: str, selected_stream: str
) -> List[Dict[str, str]]:
    """
    Get a list of all approved |MIP output variables| defined in the given approved variables file. If no approved
    variables file is given. The function will use the approved variables file in the generated by CDDS QC. If a
    selected stream ID is supplied, variables are filtered by stream.

    :param request: Request containing all information to get the approved variables
    :type request: Request
    :param mip_approved_variables_path: (Optional) Path to the approved variables file defined which variable is
        approved. If none is given the function will search for the QC generated approved variable file.
    :type mip_approved_variables_path: str
    :param selected_stream: (Optional)
    :type selected_stream: str
    :return: Approved variables as list of variables directories
    :rtype: List[Dict[str]]
    """
    logger = logging.getLogger(__name__)
    if mip_approved_variables_path:
        logger.info('Getting variables to process from approved variables list at supplied location:\n{path}'
                    ''.format(path=mip_approved_variables_path))

        approved_list = read_approved_vars_from_file(mip_approved_variables_path)
    else:
        if selected_stream:
            app_var_regex = APPROVED_VARS_FILENAME_STREAM_REGEX
            prefix = APPROVED_VARS_PREFIX + '_' + selected_stream
        else:
            app_var_regex = APPROVED_VARS_FILENAME_REGEX
            prefix = APPROVED_VARS_PREFIX

        plugin = PluginStore.instance().get_plugin()
        proc_directory = plugin.proc_directory(request)
        component_directory = os.path.join(proc_directory, 'qualitycheck')

        mip_approved_variables_path = get_most_recent_file(component_directory, prefix, None)

        if mip_approved_variables_path is None:
            msg = ('No approved variables file found in the proc directory. '
                   'Please supply the path to the approved variables to run cdds_store.')
            logger.critical(msg)
            raise RuntimeError(msg)

        logger.info('Getting variables to process from approved variables list in proc directory:\n{path}'
                    ''.format(path=mip_approved_variables_path))
        approved_list = read_approved_vars_from_file(mip_approved_variables_path)

    return approved_list


def x_get_approved_variables__mutmut_32(
        request: Request, mip_approved_variables_path: str, selected_stream: str
) -> List[Dict[str, str]]:
    """
    Get a list of all approved |MIP output variables| defined in the given approved variables file. If no approved
    variables file is given. The function will use the approved variables file in the generated by CDDS QC. If a
    selected stream ID is supplied, variables are filtered by stream.

    :param request: Request containing all information to get the approved variables
    :type request: Request
    :param mip_approved_variables_path: (Optional) Path to the approved variables file defined which variable is
        approved. If none is given the function will search for the QC generated approved variable file.
    :type mip_approved_variables_path: str
    :param selected_stream: (Optional)
    :type selected_stream: str
    :return: Approved variables as list of variables directories
    :rtype: List[Dict[str]]
    """
    logger = logging.getLogger(__name__)
    if mip_approved_variables_path:
        logger.info('Getting variables to process from approved variables list at supplied location:\n{path}'
                    ''.format(path=mip_approved_variables_path))

        approved_list = read_approved_vars_from_file(mip_approved_variables_path)
    else:
        if selected_stream:
            app_var_regex = APPROVED_VARS_FILENAME_STREAM_REGEX
            prefix = APPROVED_VARS_PREFIX + '_' + selected_stream
        else:
            app_var_regex = APPROVED_VARS_FILENAME_REGEX
            prefix = APPROVED_VARS_PREFIX

        plugin = PluginStore.instance().get_plugin()
        proc_directory = plugin.proc_directory(request)
        component_directory = os.path.join(proc_directory, 'qualitycheck')

        mip_approved_variables_path = get_most_recent_file(prefix, app_var_regex)

        if mip_approved_variables_path is None:
            msg = ('No approved variables file found in the proc directory. '
                   'Please supply the path to the approved variables to run cdds_store.')
            logger.critical(msg)
            raise RuntimeError(msg)

        logger.info('Getting variables to process from approved variables list in proc directory:\n{path}'
                    ''.format(path=mip_approved_variables_path))
        approved_list = read_approved_vars_from_file(mip_approved_variables_path)

    return approved_list


def x_get_approved_variables__mutmut_33(
        request: Request, mip_approved_variables_path: str, selected_stream: str
) -> List[Dict[str, str]]:
    """
    Get a list of all approved |MIP output variables| defined in the given approved variables file. If no approved
    variables file is given. The function will use the approved variables file in the generated by CDDS QC. If a
    selected stream ID is supplied, variables are filtered by stream.

    :param request: Request containing all information to get the approved variables
    :type request: Request
    :param mip_approved_variables_path: (Optional) Path to the approved variables file defined which variable is
        approved. If none is given the function will search for the QC generated approved variable file.
    :type mip_approved_variables_path: str
    :param selected_stream: (Optional)
    :type selected_stream: str
    :return: Approved variables as list of variables directories
    :rtype: List[Dict[str]]
    """
    logger = logging.getLogger(__name__)
    if mip_approved_variables_path:
        logger.info('Getting variables to process from approved variables list at supplied location:\n{path}'
                    ''.format(path=mip_approved_variables_path))

        approved_list = read_approved_vars_from_file(mip_approved_variables_path)
    else:
        if selected_stream:
            app_var_regex = APPROVED_VARS_FILENAME_STREAM_REGEX
            prefix = APPROVED_VARS_PREFIX + '_' + selected_stream
        else:
            app_var_regex = APPROVED_VARS_FILENAME_REGEX
            prefix = APPROVED_VARS_PREFIX

        plugin = PluginStore.instance().get_plugin()
        proc_directory = plugin.proc_directory(request)
        component_directory = os.path.join(proc_directory, 'qualitycheck')

        mip_approved_variables_path = get_most_recent_file(component_directory, app_var_regex)

        if mip_approved_variables_path is None:
            msg = ('No approved variables file found in the proc directory. '
                   'Please supply the path to the approved variables to run cdds_store.')
            logger.critical(msg)
            raise RuntimeError(msg)

        logger.info('Getting variables to process from approved variables list in proc directory:\n{path}'
                    ''.format(path=mip_approved_variables_path))
        approved_list = read_approved_vars_from_file(mip_approved_variables_path)

    return approved_list


def x_get_approved_variables__mutmut_34(
        request: Request, mip_approved_variables_path: str, selected_stream: str
) -> List[Dict[str, str]]:
    """
    Get a list of all approved |MIP output variables| defined in the given approved variables file. If no approved
    variables file is given. The function will use the approved variables file in the generated by CDDS QC. If a
    selected stream ID is supplied, variables are filtered by stream.

    :param request: Request containing all information to get the approved variables
    :type request: Request
    :param mip_approved_variables_path: (Optional) Path to the approved variables file defined which variable is
        approved. If none is given the function will search for the QC generated approved variable file.
    :type mip_approved_variables_path: str
    :param selected_stream: (Optional)
    :type selected_stream: str
    :return: Approved variables as list of variables directories
    :rtype: List[Dict[str]]
    """
    logger = logging.getLogger(__name__)
    if mip_approved_variables_path:
        logger.info('Getting variables to process from approved variables list at supplied location:\n{path}'
                    ''.format(path=mip_approved_variables_path))

        approved_list = read_approved_vars_from_file(mip_approved_variables_path)
    else:
        if selected_stream:
            app_var_regex = APPROVED_VARS_FILENAME_STREAM_REGEX
            prefix = APPROVED_VARS_PREFIX + '_' + selected_stream
        else:
            app_var_regex = APPROVED_VARS_FILENAME_REGEX
            prefix = APPROVED_VARS_PREFIX

        plugin = PluginStore.instance().get_plugin()
        proc_directory = plugin.proc_directory(request)
        component_directory = os.path.join(proc_directory, 'qualitycheck')

        mip_approved_variables_path = get_most_recent_file(component_directory, prefix, )

        if mip_approved_variables_path is None:
            msg = ('No approved variables file found in the proc directory. '
                   'Please supply the path to the approved variables to run cdds_store.')
            logger.critical(msg)
            raise RuntimeError(msg)

        logger.info('Getting variables to process from approved variables list in proc directory:\n{path}'
                    ''.format(path=mip_approved_variables_path))
        approved_list = read_approved_vars_from_file(mip_approved_variables_path)

    return approved_list


def x_get_approved_variables__mutmut_35(
        request: Request, mip_approved_variables_path: str, selected_stream: str
) -> List[Dict[str, str]]:
    """
    Get a list of all approved |MIP output variables| defined in the given approved variables file. If no approved
    variables file is given. The function will use the approved variables file in the generated by CDDS QC. If a
    selected stream ID is supplied, variables are filtered by stream.

    :param request: Request containing all information to get the approved variables
    :type request: Request
    :param mip_approved_variables_path: (Optional) Path to the approved variables file defined which variable is
        approved. If none is given the function will search for the QC generated approved variable file.
    :type mip_approved_variables_path: str
    :param selected_stream: (Optional)
    :type selected_stream: str
    :return: Approved variables as list of variables directories
    :rtype: List[Dict[str]]
    """
    logger = logging.getLogger(__name__)
    if mip_approved_variables_path:
        logger.info('Getting variables to process from approved variables list at supplied location:\n{path}'
                    ''.format(path=mip_approved_variables_path))

        approved_list = read_approved_vars_from_file(mip_approved_variables_path)
    else:
        if selected_stream:
            app_var_regex = APPROVED_VARS_FILENAME_STREAM_REGEX
            prefix = APPROVED_VARS_PREFIX + '_' + selected_stream
        else:
            app_var_regex = APPROVED_VARS_FILENAME_REGEX
            prefix = APPROVED_VARS_PREFIX

        plugin = PluginStore.instance().get_plugin()
        proc_directory = plugin.proc_directory(request)
        component_directory = os.path.join(proc_directory, 'qualitycheck')

        mip_approved_variables_path = get_most_recent_file(component_directory, prefix, app_var_regex)

        if mip_approved_variables_path is not None:
            msg = ('No approved variables file found in the proc directory. '
                   'Please supply the path to the approved variables to run cdds_store.')
            logger.critical(msg)
            raise RuntimeError(msg)

        logger.info('Getting variables to process from approved variables list in proc directory:\n{path}'
                    ''.format(path=mip_approved_variables_path))
        approved_list = read_approved_vars_from_file(mip_approved_variables_path)

    return approved_list


def x_get_approved_variables__mutmut_36(
        request: Request, mip_approved_variables_path: str, selected_stream: str
) -> List[Dict[str, str]]:
    """
    Get a list of all approved |MIP output variables| defined in the given approved variables file. If no approved
    variables file is given. The function will use the approved variables file in the generated by CDDS QC. If a
    selected stream ID is supplied, variables are filtered by stream.

    :param request: Request containing all information to get the approved variables
    :type request: Request
    :param mip_approved_variables_path: (Optional) Path to the approved variables file defined which variable is
        approved. If none is given the function will search for the QC generated approved variable file.
    :type mip_approved_variables_path: str
    :param selected_stream: (Optional)
    :type selected_stream: str
    :return: Approved variables as list of variables directories
    :rtype: List[Dict[str]]
    """
    logger = logging.getLogger(__name__)
    if mip_approved_variables_path:
        logger.info('Getting variables to process from approved variables list at supplied location:\n{path}'
                    ''.format(path=mip_approved_variables_path))

        approved_list = read_approved_vars_from_file(mip_approved_variables_path)
    else:
        if selected_stream:
            app_var_regex = APPROVED_VARS_FILENAME_STREAM_REGEX
            prefix = APPROVED_VARS_PREFIX + '_' + selected_stream
        else:
            app_var_regex = APPROVED_VARS_FILENAME_REGEX
            prefix = APPROVED_VARS_PREFIX

        plugin = PluginStore.instance().get_plugin()
        proc_directory = plugin.proc_directory(request)
        component_directory = os.path.join(proc_directory, 'qualitycheck')

        mip_approved_variables_path = get_most_recent_file(component_directory, prefix, app_var_regex)

        if mip_approved_variables_path is None:
            msg = None
            logger.critical(msg)
            raise RuntimeError(msg)

        logger.info('Getting variables to process from approved variables list in proc directory:\n{path}'
                    ''.format(path=mip_approved_variables_path))
        approved_list = read_approved_vars_from_file(mip_approved_variables_path)

    return approved_list


def x_get_approved_variables__mutmut_37(
        request: Request, mip_approved_variables_path: str, selected_stream: str
) -> List[Dict[str, str]]:
    """
    Get a list of all approved |MIP output variables| defined in the given approved variables file. If no approved
    variables file is given. The function will use the approved variables file in the generated by CDDS QC. If a
    selected stream ID is supplied, variables are filtered by stream.

    :param request: Request containing all information to get the approved variables
    :type request: Request
    :param mip_approved_variables_path: (Optional) Path to the approved variables file defined which variable is
        approved. If none is given the function will search for the QC generated approved variable file.
    :type mip_approved_variables_path: str
    :param selected_stream: (Optional)
    :type selected_stream: str
    :return: Approved variables as list of variables directories
    :rtype: List[Dict[str]]
    """
    logger = logging.getLogger(__name__)
    if mip_approved_variables_path:
        logger.info('Getting variables to process from approved variables list at supplied location:\n{path}'
                    ''.format(path=mip_approved_variables_path))

        approved_list = read_approved_vars_from_file(mip_approved_variables_path)
    else:
        if selected_stream:
            app_var_regex = APPROVED_VARS_FILENAME_STREAM_REGEX
            prefix = APPROVED_VARS_PREFIX + '_' + selected_stream
        else:
            app_var_regex = APPROVED_VARS_FILENAME_REGEX
            prefix = APPROVED_VARS_PREFIX

        plugin = PluginStore.instance().get_plugin()
        proc_directory = plugin.proc_directory(request)
        component_directory = os.path.join(proc_directory, 'qualitycheck')

        mip_approved_variables_path = get_most_recent_file(component_directory, prefix, app_var_regex)

        if mip_approved_variables_path is None:
            msg = ('XXNo approved variables file found in the proc directory. XX'
                   'Please supply the path to the approved variables to run cdds_store.')
            logger.critical(msg)
            raise RuntimeError(msg)

        logger.info('Getting variables to process from approved variables list in proc directory:\n{path}'
                    ''.format(path=mip_approved_variables_path))
        approved_list = read_approved_vars_from_file(mip_approved_variables_path)

    return approved_list


def x_get_approved_variables__mutmut_38(
        request: Request, mip_approved_variables_path: str, selected_stream: str
) -> List[Dict[str, str]]:
    """
    Get a list of all approved |MIP output variables| defined in the given approved variables file. If no approved
    variables file is given. The function will use the approved variables file in the generated by CDDS QC. If a
    selected stream ID is supplied, variables are filtered by stream.

    :param request: Request containing all information to get the approved variables
    :type request: Request
    :param mip_approved_variables_path: (Optional) Path to the approved variables file defined which variable is
        approved. If none is given the function will search for the QC generated approved variable file.
    :type mip_approved_variables_path: str
    :param selected_stream: (Optional)
    :type selected_stream: str
    :return: Approved variables as list of variables directories
    :rtype: List[Dict[str]]
    """
    logger = logging.getLogger(__name__)
    if mip_approved_variables_path:
        logger.info('Getting variables to process from approved variables list at supplied location:\n{path}'
                    ''.format(path=mip_approved_variables_path))

        approved_list = read_approved_vars_from_file(mip_approved_variables_path)
    else:
        if selected_stream:
            app_var_regex = APPROVED_VARS_FILENAME_STREAM_REGEX
            prefix = APPROVED_VARS_PREFIX + '_' + selected_stream
        else:
            app_var_regex = APPROVED_VARS_FILENAME_REGEX
            prefix = APPROVED_VARS_PREFIX

        plugin = PluginStore.instance().get_plugin()
        proc_directory = plugin.proc_directory(request)
        component_directory = os.path.join(proc_directory, 'qualitycheck')

        mip_approved_variables_path = get_most_recent_file(component_directory, prefix, app_var_regex)

        if mip_approved_variables_path is None:
            msg = ('no approved variables file found in the proc directory. '
                   'Please supply the path to the approved variables to run cdds_store.')
            logger.critical(msg)
            raise RuntimeError(msg)

        logger.info('Getting variables to process from approved variables list in proc directory:\n{path}'
                    ''.format(path=mip_approved_variables_path))
        approved_list = read_approved_vars_from_file(mip_approved_variables_path)

    return approved_list


def x_get_approved_variables__mutmut_39(
        request: Request, mip_approved_variables_path: str, selected_stream: str
) -> List[Dict[str, str]]:
    """
    Get a list of all approved |MIP output variables| defined in the given approved variables file. If no approved
    variables file is given. The function will use the approved variables file in the generated by CDDS QC. If a
    selected stream ID is supplied, variables are filtered by stream.

    :param request: Request containing all information to get the approved variables
    :type request: Request
    :param mip_approved_variables_path: (Optional) Path to the approved variables file defined which variable is
        approved. If none is given the function will search for the QC generated approved variable file.
    :type mip_approved_variables_path: str
    :param selected_stream: (Optional)
    :type selected_stream: str
    :return: Approved variables as list of variables directories
    :rtype: List[Dict[str]]
    """
    logger = logging.getLogger(__name__)
    if mip_approved_variables_path:
        logger.info('Getting variables to process from approved variables list at supplied location:\n{path}'
                    ''.format(path=mip_approved_variables_path))

        approved_list = read_approved_vars_from_file(mip_approved_variables_path)
    else:
        if selected_stream:
            app_var_regex = APPROVED_VARS_FILENAME_STREAM_REGEX
            prefix = APPROVED_VARS_PREFIX + '_' + selected_stream
        else:
            app_var_regex = APPROVED_VARS_FILENAME_REGEX
            prefix = APPROVED_VARS_PREFIX

        plugin = PluginStore.instance().get_plugin()
        proc_directory = plugin.proc_directory(request)
        component_directory = os.path.join(proc_directory, 'qualitycheck')

        mip_approved_variables_path = get_most_recent_file(component_directory, prefix, app_var_regex)

        if mip_approved_variables_path is None:
            msg = ('NO APPROVED VARIABLES FILE FOUND IN THE PROC DIRECTORY. '
                   'Please supply the path to the approved variables to run cdds_store.')
            logger.critical(msg)
            raise RuntimeError(msg)

        logger.info('Getting variables to process from approved variables list in proc directory:\n{path}'
                    ''.format(path=mip_approved_variables_path))
        approved_list = read_approved_vars_from_file(mip_approved_variables_path)

    return approved_list


def x_get_approved_variables__mutmut_40(
        request: Request, mip_approved_variables_path: str, selected_stream: str
) -> List[Dict[str, str]]:
    """
    Get a list of all approved |MIP output variables| defined in the given approved variables file. If no approved
    variables file is given. The function will use the approved variables file in the generated by CDDS QC. If a
    selected stream ID is supplied, variables are filtered by stream.

    :param request: Request containing all information to get the approved variables
    :type request: Request
    :param mip_approved_variables_path: (Optional) Path to the approved variables file defined which variable is
        approved. If none is given the function will search for the QC generated approved variable file.
    :type mip_approved_variables_path: str
    :param selected_stream: (Optional)
    :type selected_stream: str
    :return: Approved variables as list of variables directories
    :rtype: List[Dict[str]]
    """
    logger = logging.getLogger(__name__)
    if mip_approved_variables_path:
        logger.info('Getting variables to process from approved variables list at supplied location:\n{path}'
                    ''.format(path=mip_approved_variables_path))

        approved_list = read_approved_vars_from_file(mip_approved_variables_path)
    else:
        if selected_stream:
            app_var_regex = APPROVED_VARS_FILENAME_STREAM_REGEX
            prefix = APPROVED_VARS_PREFIX + '_' + selected_stream
        else:
            app_var_regex = APPROVED_VARS_FILENAME_REGEX
            prefix = APPROVED_VARS_PREFIX

        plugin = PluginStore.instance().get_plugin()
        proc_directory = plugin.proc_directory(request)
        component_directory = os.path.join(proc_directory, 'qualitycheck')

        mip_approved_variables_path = get_most_recent_file(component_directory, prefix, app_var_regex)

        if mip_approved_variables_path is None:
            msg = ('No approved variables file found in the proc directory. '
                   'XXPlease supply the path to the approved variables to run cdds_store.XX')
            logger.critical(msg)
            raise RuntimeError(msg)

        logger.info('Getting variables to process from approved variables list in proc directory:\n{path}'
                    ''.format(path=mip_approved_variables_path))
        approved_list = read_approved_vars_from_file(mip_approved_variables_path)

    return approved_list


def x_get_approved_variables__mutmut_41(
        request: Request, mip_approved_variables_path: str, selected_stream: str
) -> List[Dict[str, str]]:
    """
    Get a list of all approved |MIP output variables| defined in the given approved variables file. If no approved
    variables file is given. The function will use the approved variables file in the generated by CDDS QC. If a
    selected stream ID is supplied, variables are filtered by stream.

    :param request: Request containing all information to get the approved variables
    :type request: Request
    :param mip_approved_variables_path: (Optional) Path to the approved variables file defined which variable is
        approved. If none is given the function will search for the QC generated approved variable file.
    :type mip_approved_variables_path: str
    :param selected_stream: (Optional)
    :type selected_stream: str
    :return: Approved variables as list of variables directories
    :rtype: List[Dict[str]]
    """
    logger = logging.getLogger(__name__)
    if mip_approved_variables_path:
        logger.info('Getting variables to process from approved variables list at supplied location:\n{path}'
                    ''.format(path=mip_approved_variables_path))

        approved_list = read_approved_vars_from_file(mip_approved_variables_path)
    else:
        if selected_stream:
            app_var_regex = APPROVED_VARS_FILENAME_STREAM_REGEX
            prefix = APPROVED_VARS_PREFIX + '_' + selected_stream
        else:
            app_var_regex = APPROVED_VARS_FILENAME_REGEX
            prefix = APPROVED_VARS_PREFIX

        plugin = PluginStore.instance().get_plugin()
        proc_directory = plugin.proc_directory(request)
        component_directory = os.path.join(proc_directory, 'qualitycheck')

        mip_approved_variables_path = get_most_recent_file(component_directory, prefix, app_var_regex)

        if mip_approved_variables_path is None:
            msg = ('No approved variables file found in the proc directory. '
                   'please supply the path to the approved variables to run cdds_store.')
            logger.critical(msg)
            raise RuntimeError(msg)

        logger.info('Getting variables to process from approved variables list in proc directory:\n{path}'
                    ''.format(path=mip_approved_variables_path))
        approved_list = read_approved_vars_from_file(mip_approved_variables_path)

    return approved_list


def x_get_approved_variables__mutmut_42(
        request: Request, mip_approved_variables_path: str, selected_stream: str
) -> List[Dict[str, str]]:
    """
    Get a list of all approved |MIP output variables| defined in the given approved variables file. If no approved
    variables file is given. The function will use the approved variables file in the generated by CDDS QC. If a
    selected stream ID is supplied, variables are filtered by stream.

    :param request: Request containing all information to get the approved variables
    :type request: Request
    :param mip_approved_variables_path: (Optional) Path to the approved variables file defined which variable is
        approved. If none is given the function will search for the QC generated approved variable file.
    :type mip_approved_variables_path: str
    :param selected_stream: (Optional)
    :type selected_stream: str
    :return: Approved variables as list of variables directories
    :rtype: List[Dict[str]]
    """
    logger = logging.getLogger(__name__)
    if mip_approved_variables_path:
        logger.info('Getting variables to process from approved variables list at supplied location:\n{path}'
                    ''.format(path=mip_approved_variables_path))

        approved_list = read_approved_vars_from_file(mip_approved_variables_path)
    else:
        if selected_stream:
            app_var_regex = APPROVED_VARS_FILENAME_STREAM_REGEX
            prefix = APPROVED_VARS_PREFIX + '_' + selected_stream
        else:
            app_var_regex = APPROVED_VARS_FILENAME_REGEX
            prefix = APPROVED_VARS_PREFIX

        plugin = PluginStore.instance().get_plugin()
        proc_directory = plugin.proc_directory(request)
        component_directory = os.path.join(proc_directory, 'qualitycheck')

        mip_approved_variables_path = get_most_recent_file(component_directory, prefix, app_var_regex)

        if mip_approved_variables_path is None:
            msg = ('No approved variables file found in the proc directory. '
                   'PLEASE SUPPLY THE PATH TO THE APPROVED VARIABLES TO RUN CDDS_STORE.')
            logger.critical(msg)
            raise RuntimeError(msg)

        logger.info('Getting variables to process from approved variables list in proc directory:\n{path}'
                    ''.format(path=mip_approved_variables_path))
        approved_list = read_approved_vars_from_file(mip_approved_variables_path)

    return approved_list


def x_get_approved_variables__mutmut_43(
        request: Request, mip_approved_variables_path: str, selected_stream: str
) -> List[Dict[str, str]]:
    """
    Get a list of all approved |MIP output variables| defined in the given approved variables file. If no approved
    variables file is given. The function will use the approved variables file in the generated by CDDS QC. If a
    selected stream ID is supplied, variables are filtered by stream.

    :param request: Request containing all information to get the approved variables
    :type request: Request
    :param mip_approved_variables_path: (Optional) Path to the approved variables file defined which variable is
        approved. If none is given the function will search for the QC generated approved variable file.
    :type mip_approved_variables_path: str
    :param selected_stream: (Optional)
    :type selected_stream: str
    :return: Approved variables as list of variables directories
    :rtype: List[Dict[str]]
    """
    logger = logging.getLogger(__name__)
    if mip_approved_variables_path:
        logger.info('Getting variables to process from approved variables list at supplied location:\n{path}'
                    ''.format(path=mip_approved_variables_path))

        approved_list = read_approved_vars_from_file(mip_approved_variables_path)
    else:
        if selected_stream:
            app_var_regex = APPROVED_VARS_FILENAME_STREAM_REGEX
            prefix = APPROVED_VARS_PREFIX + '_' + selected_stream
        else:
            app_var_regex = APPROVED_VARS_FILENAME_REGEX
            prefix = APPROVED_VARS_PREFIX

        plugin = PluginStore.instance().get_plugin()
        proc_directory = plugin.proc_directory(request)
        component_directory = os.path.join(proc_directory, 'qualitycheck')

        mip_approved_variables_path = get_most_recent_file(component_directory, prefix, app_var_regex)

        if mip_approved_variables_path is None:
            msg = ('No approved variables file found in the proc directory. '
                   'Please supply the path to the approved variables to run cdds_store.')
            logger.critical(None)
            raise RuntimeError(msg)

        logger.info('Getting variables to process from approved variables list in proc directory:\n{path}'
                    ''.format(path=mip_approved_variables_path))
        approved_list = read_approved_vars_from_file(mip_approved_variables_path)

    return approved_list


def x_get_approved_variables__mutmut_44(
        request: Request, mip_approved_variables_path: str, selected_stream: str
) -> List[Dict[str, str]]:
    """
    Get a list of all approved |MIP output variables| defined in the given approved variables file. If no approved
    variables file is given. The function will use the approved variables file in the generated by CDDS QC. If a
    selected stream ID is supplied, variables are filtered by stream.

    :param request: Request containing all information to get the approved variables
    :type request: Request
    :param mip_approved_variables_path: (Optional) Path to the approved variables file defined which variable is
        approved. If none is given the function will search for the QC generated approved variable file.
    :type mip_approved_variables_path: str
    :param selected_stream: (Optional)
    :type selected_stream: str
    :return: Approved variables as list of variables directories
    :rtype: List[Dict[str]]
    """
    logger = logging.getLogger(__name__)
    if mip_approved_variables_path:
        logger.info('Getting variables to process from approved variables list at supplied location:\n{path}'
                    ''.format(path=mip_approved_variables_path))

        approved_list = read_approved_vars_from_file(mip_approved_variables_path)
    else:
        if selected_stream:
            app_var_regex = APPROVED_VARS_FILENAME_STREAM_REGEX
            prefix = APPROVED_VARS_PREFIX + '_' + selected_stream
        else:
            app_var_regex = APPROVED_VARS_FILENAME_REGEX
            prefix = APPROVED_VARS_PREFIX

        plugin = PluginStore.instance().get_plugin()
        proc_directory = plugin.proc_directory(request)
        component_directory = os.path.join(proc_directory, 'qualitycheck')

        mip_approved_variables_path = get_most_recent_file(component_directory, prefix, app_var_regex)

        if mip_approved_variables_path is None:
            msg = ('No approved variables file found in the proc directory. '
                   'Please supply the path to the approved variables to run cdds_store.')
            logger.critical(msg)
            raise RuntimeError(None)

        logger.info('Getting variables to process from approved variables list in proc directory:\n{path}'
                    ''.format(path=mip_approved_variables_path))
        approved_list = read_approved_vars_from_file(mip_approved_variables_path)

    return approved_list


def x_get_approved_variables__mutmut_45(
        request: Request, mip_approved_variables_path: str, selected_stream: str
) -> List[Dict[str, str]]:
    """
    Get a list of all approved |MIP output variables| defined in the given approved variables file. If no approved
    variables file is given. The function will use the approved variables file in the generated by CDDS QC. If a
    selected stream ID is supplied, variables are filtered by stream.

    :param request: Request containing all information to get the approved variables
    :type request: Request
    :param mip_approved_variables_path: (Optional) Path to the approved variables file defined which variable is
        approved. If none is given the function will search for the QC generated approved variable file.
    :type mip_approved_variables_path: str
    :param selected_stream: (Optional)
    :type selected_stream: str
    :return: Approved variables as list of variables directories
    :rtype: List[Dict[str]]
    """
    logger = logging.getLogger(__name__)
    if mip_approved_variables_path:
        logger.info('Getting variables to process from approved variables list at supplied location:\n{path}'
                    ''.format(path=mip_approved_variables_path))

        approved_list = read_approved_vars_from_file(mip_approved_variables_path)
    else:
        if selected_stream:
            app_var_regex = APPROVED_VARS_FILENAME_STREAM_REGEX
            prefix = APPROVED_VARS_PREFIX + '_' + selected_stream
        else:
            app_var_regex = APPROVED_VARS_FILENAME_REGEX
            prefix = APPROVED_VARS_PREFIX

        plugin = PluginStore.instance().get_plugin()
        proc_directory = plugin.proc_directory(request)
        component_directory = os.path.join(proc_directory, 'qualitycheck')

        mip_approved_variables_path = get_most_recent_file(component_directory, prefix, app_var_regex)

        if mip_approved_variables_path is None:
            msg = ('No approved variables file found in the proc directory. '
                   'Please supply the path to the approved variables to run cdds_store.')
            logger.critical(msg)
            raise RuntimeError(msg)

        logger.info(None)
        approved_list = read_approved_vars_from_file(mip_approved_variables_path)

    return approved_list


def x_get_approved_variables__mutmut_46(
        request: Request, mip_approved_variables_path: str, selected_stream: str
) -> List[Dict[str, str]]:
    """
    Get a list of all approved |MIP output variables| defined in the given approved variables file. If no approved
    variables file is given. The function will use the approved variables file in the generated by CDDS QC. If a
    selected stream ID is supplied, variables are filtered by stream.

    :param request: Request containing all information to get the approved variables
    :type request: Request
    :param mip_approved_variables_path: (Optional) Path to the approved variables file defined which variable is
        approved. If none is given the function will search for the QC generated approved variable file.
    :type mip_approved_variables_path: str
    :param selected_stream: (Optional)
    :type selected_stream: str
    :return: Approved variables as list of variables directories
    :rtype: List[Dict[str]]
    """
    logger = logging.getLogger(__name__)
    if mip_approved_variables_path:
        logger.info('Getting variables to process from approved variables list at supplied location:\n{path}'
                    ''.format(path=mip_approved_variables_path))

        approved_list = read_approved_vars_from_file(mip_approved_variables_path)
    else:
        if selected_stream:
            app_var_regex = APPROVED_VARS_FILENAME_STREAM_REGEX
            prefix = APPROVED_VARS_PREFIX + '_' + selected_stream
        else:
            app_var_regex = APPROVED_VARS_FILENAME_REGEX
            prefix = APPROVED_VARS_PREFIX

        plugin = PluginStore.instance().get_plugin()
        proc_directory = plugin.proc_directory(request)
        component_directory = os.path.join(proc_directory, 'qualitycheck')

        mip_approved_variables_path = get_most_recent_file(component_directory, prefix, app_var_regex)

        if mip_approved_variables_path is None:
            msg = ('No approved variables file found in the proc directory. '
                   'Please supply the path to the approved variables to run cdds_store.')
            logger.critical(msg)
            raise RuntimeError(msg)

        logger.info('Getting variables to process from approved variables list in proc directory:\n{path}'
                    ''.format(path=None))
        approved_list = read_approved_vars_from_file(mip_approved_variables_path)

    return approved_list


def x_get_approved_variables__mutmut_47(
        request: Request, mip_approved_variables_path: str, selected_stream: str
) -> List[Dict[str, str]]:
    """
    Get a list of all approved |MIP output variables| defined in the given approved variables file. If no approved
    variables file is given. The function will use the approved variables file in the generated by CDDS QC. If a
    selected stream ID is supplied, variables are filtered by stream.

    :param request: Request containing all information to get the approved variables
    :type request: Request
    :param mip_approved_variables_path: (Optional) Path to the approved variables file defined which variable is
        approved. If none is given the function will search for the QC generated approved variable file.
    :type mip_approved_variables_path: str
    :param selected_stream: (Optional)
    :type selected_stream: str
    :return: Approved variables as list of variables directories
    :rtype: List[Dict[str]]
    """
    logger = logging.getLogger(__name__)
    if mip_approved_variables_path:
        logger.info('Getting variables to process from approved variables list at supplied location:\n{path}'
                    ''.format(path=mip_approved_variables_path))

        approved_list = read_approved_vars_from_file(mip_approved_variables_path)
    else:
        if selected_stream:
            app_var_regex = APPROVED_VARS_FILENAME_STREAM_REGEX
            prefix = APPROVED_VARS_PREFIX + '_' + selected_stream
        else:
            app_var_regex = APPROVED_VARS_FILENAME_REGEX
            prefix = APPROVED_VARS_PREFIX

        plugin = PluginStore.instance().get_plugin()
        proc_directory = plugin.proc_directory(request)
        component_directory = os.path.join(proc_directory, 'qualitycheck')

        mip_approved_variables_path = get_most_recent_file(component_directory, prefix, app_var_regex)

        if mip_approved_variables_path is None:
            msg = ('No approved variables file found in the proc directory. '
                   'Please supply the path to the approved variables to run cdds_store.')
            logger.critical(msg)
            raise RuntimeError(msg)

        logger.info('XXGetting variables to process from approved variables list in proc directory:\n{path}XX'
                    ''.format(path=mip_approved_variables_path))
        approved_list = read_approved_vars_from_file(mip_approved_variables_path)

    return approved_list


def x_get_approved_variables__mutmut_48(
        request: Request, mip_approved_variables_path: str, selected_stream: str
) -> List[Dict[str, str]]:
    """
    Get a list of all approved |MIP output variables| defined in the given approved variables file. If no approved
    variables file is given. The function will use the approved variables file in the generated by CDDS QC. If a
    selected stream ID is supplied, variables are filtered by stream.

    :param request: Request containing all information to get the approved variables
    :type request: Request
    :param mip_approved_variables_path: (Optional) Path to the approved variables file defined which variable is
        approved. If none is given the function will search for the QC generated approved variable file.
    :type mip_approved_variables_path: str
    :param selected_stream: (Optional)
    :type selected_stream: str
    :return: Approved variables as list of variables directories
    :rtype: List[Dict[str]]
    """
    logger = logging.getLogger(__name__)
    if mip_approved_variables_path:
        logger.info('Getting variables to process from approved variables list at supplied location:\n{path}'
                    ''.format(path=mip_approved_variables_path))

        approved_list = read_approved_vars_from_file(mip_approved_variables_path)
    else:
        if selected_stream:
            app_var_regex = APPROVED_VARS_FILENAME_STREAM_REGEX
            prefix = APPROVED_VARS_PREFIX + '_' + selected_stream
        else:
            app_var_regex = APPROVED_VARS_FILENAME_REGEX
            prefix = APPROVED_VARS_PREFIX

        plugin = PluginStore.instance().get_plugin()
        proc_directory = plugin.proc_directory(request)
        component_directory = os.path.join(proc_directory, 'qualitycheck')

        mip_approved_variables_path = get_most_recent_file(component_directory, prefix, app_var_regex)

        if mip_approved_variables_path is None:
            msg = ('No approved variables file found in the proc directory. '
                   'Please supply the path to the approved variables to run cdds_store.')
            logger.critical(msg)
            raise RuntimeError(msg)

        logger.info('getting variables to process from approved variables list in proc directory:\n{path}'
                    ''.format(path=mip_approved_variables_path))
        approved_list = read_approved_vars_from_file(mip_approved_variables_path)

    return approved_list


def x_get_approved_variables__mutmut_49(
        request: Request, mip_approved_variables_path: str, selected_stream: str
) -> List[Dict[str, str]]:
    """
    Get a list of all approved |MIP output variables| defined in the given approved variables file. If no approved
    variables file is given. The function will use the approved variables file in the generated by CDDS QC. If a
    selected stream ID is supplied, variables are filtered by stream.

    :param request: Request containing all information to get the approved variables
    :type request: Request
    :param mip_approved_variables_path: (Optional) Path to the approved variables file defined which variable is
        approved. If none is given the function will search for the QC generated approved variable file.
    :type mip_approved_variables_path: str
    :param selected_stream: (Optional)
    :type selected_stream: str
    :return: Approved variables as list of variables directories
    :rtype: List[Dict[str]]
    """
    logger = logging.getLogger(__name__)
    if mip_approved_variables_path:
        logger.info('Getting variables to process from approved variables list at supplied location:\n{path}'
                    ''.format(path=mip_approved_variables_path))

        approved_list = read_approved_vars_from_file(mip_approved_variables_path)
    else:
        if selected_stream:
            app_var_regex = APPROVED_VARS_FILENAME_STREAM_REGEX
            prefix = APPROVED_VARS_PREFIX + '_' + selected_stream
        else:
            app_var_regex = APPROVED_VARS_FILENAME_REGEX
            prefix = APPROVED_VARS_PREFIX

        plugin = PluginStore.instance().get_plugin()
        proc_directory = plugin.proc_directory(request)
        component_directory = os.path.join(proc_directory, 'qualitycheck')

        mip_approved_variables_path = get_most_recent_file(component_directory, prefix, app_var_regex)

        if mip_approved_variables_path is None:
            msg = ('No approved variables file found in the proc directory. '
                   'Please supply the path to the approved variables to run cdds_store.')
            logger.critical(msg)
            raise RuntimeError(msg)

        logger.info('GETTING VARIABLES TO PROCESS FROM APPROVED VARIABLES LIST IN PROC DIRECTORY:\n{PATH}'
                    ''.format(path=mip_approved_variables_path))
        approved_list = read_approved_vars_from_file(mip_approved_variables_path)

    return approved_list


def x_get_approved_variables__mutmut_50(
        request: Request, mip_approved_variables_path: str, selected_stream: str
) -> List[Dict[str, str]]:
    """
    Get a list of all approved |MIP output variables| defined in the given approved variables file. If no approved
    variables file is given. The function will use the approved variables file in the generated by CDDS QC. If a
    selected stream ID is supplied, variables are filtered by stream.

    :param request: Request containing all information to get the approved variables
    :type request: Request
    :param mip_approved_variables_path: (Optional) Path to the approved variables file defined which variable is
        approved. If none is given the function will search for the QC generated approved variable file.
    :type mip_approved_variables_path: str
    :param selected_stream: (Optional)
    :type selected_stream: str
    :return: Approved variables as list of variables directories
    :rtype: List[Dict[str]]
    """
    logger = logging.getLogger(__name__)
    if mip_approved_variables_path:
        logger.info('Getting variables to process from approved variables list at supplied location:\n{path}'
                    ''.format(path=mip_approved_variables_path))

        approved_list = read_approved_vars_from_file(mip_approved_variables_path)
    else:
        if selected_stream:
            app_var_regex = APPROVED_VARS_FILENAME_STREAM_REGEX
            prefix = APPROVED_VARS_PREFIX + '_' + selected_stream
        else:
            app_var_regex = APPROVED_VARS_FILENAME_REGEX
            prefix = APPROVED_VARS_PREFIX

        plugin = PluginStore.instance().get_plugin()
        proc_directory = plugin.proc_directory(request)
        component_directory = os.path.join(proc_directory, 'qualitycheck')

        mip_approved_variables_path = get_most_recent_file(component_directory, prefix, app_var_regex)

        if mip_approved_variables_path is None:
            msg = ('No approved variables file found in the proc directory. '
                   'Please supply the path to the approved variables to run cdds_store.')
            logger.critical(msg)
            raise RuntimeError(msg)

        logger.info('Getting variables to process from approved variables list in proc directory:\n{path}'
                    'XXXX'.format(path=mip_approved_variables_path))
        approved_list = read_approved_vars_from_file(mip_approved_variables_path)

    return approved_list


def x_get_approved_variables__mutmut_51(
        request: Request, mip_approved_variables_path: str, selected_stream: str
) -> List[Dict[str, str]]:
    """
    Get a list of all approved |MIP output variables| defined in the given approved variables file. If no approved
    variables file is given. The function will use the approved variables file in the generated by CDDS QC. If a
    selected stream ID is supplied, variables are filtered by stream.

    :param request: Request containing all information to get the approved variables
    :type request: Request
    :param mip_approved_variables_path: (Optional) Path to the approved variables file defined which variable is
        approved. If none is given the function will search for the QC generated approved variable file.
    :type mip_approved_variables_path: str
    :param selected_stream: (Optional)
    :type selected_stream: str
    :return: Approved variables as list of variables directories
    :rtype: List[Dict[str]]
    """
    logger = logging.getLogger(__name__)
    if mip_approved_variables_path:
        logger.info('Getting variables to process from approved variables list at supplied location:\n{path}'
                    ''.format(path=mip_approved_variables_path))

        approved_list = read_approved_vars_from_file(mip_approved_variables_path)
    else:
        if selected_stream:
            app_var_regex = APPROVED_VARS_FILENAME_STREAM_REGEX
            prefix = APPROVED_VARS_PREFIX + '_' + selected_stream
        else:
            app_var_regex = APPROVED_VARS_FILENAME_REGEX
            prefix = APPROVED_VARS_PREFIX

        plugin = PluginStore.instance().get_plugin()
        proc_directory = plugin.proc_directory(request)
        component_directory = os.path.join(proc_directory, 'qualitycheck')

        mip_approved_variables_path = get_most_recent_file(component_directory, prefix, app_var_regex)

        if mip_approved_variables_path is None:
            msg = ('No approved variables file found in the proc directory. '
                   'Please supply the path to the approved variables to run cdds_store.')
            logger.critical(msg)
            raise RuntimeError(msg)

        logger.info('Getting variables to process from approved variables list in proc directory:\n{path}'
                    ''.format(path=mip_approved_variables_path))
        approved_list = None

    return approved_list


def x_get_approved_variables__mutmut_52(
        request: Request, mip_approved_variables_path: str, selected_stream: str
) -> List[Dict[str, str]]:
    """
    Get a list of all approved |MIP output variables| defined in the given approved variables file. If no approved
    variables file is given. The function will use the approved variables file in the generated by CDDS QC. If a
    selected stream ID is supplied, variables are filtered by stream.

    :param request: Request containing all information to get the approved variables
    :type request: Request
    :param mip_approved_variables_path: (Optional) Path to the approved variables file defined which variable is
        approved. If none is given the function will search for the QC generated approved variable file.
    :type mip_approved_variables_path: str
    :param selected_stream: (Optional)
    :type selected_stream: str
    :return: Approved variables as list of variables directories
    :rtype: List[Dict[str]]
    """
    logger = logging.getLogger(__name__)
    if mip_approved_variables_path:
        logger.info('Getting variables to process from approved variables list at supplied location:\n{path}'
                    ''.format(path=mip_approved_variables_path))

        approved_list = read_approved_vars_from_file(mip_approved_variables_path)
    else:
        if selected_stream:
            app_var_regex = APPROVED_VARS_FILENAME_STREAM_REGEX
            prefix = APPROVED_VARS_PREFIX + '_' + selected_stream
        else:
            app_var_regex = APPROVED_VARS_FILENAME_REGEX
            prefix = APPROVED_VARS_PREFIX

        plugin = PluginStore.instance().get_plugin()
        proc_directory = plugin.proc_directory(request)
        component_directory = os.path.join(proc_directory, 'qualitycheck')

        mip_approved_variables_path = get_most_recent_file(component_directory, prefix, app_var_regex)

        if mip_approved_variables_path is None:
            msg = ('No approved variables file found in the proc directory. '
                   'Please supply the path to the approved variables to run cdds_store.')
            logger.critical(msg)
            raise RuntimeError(msg)

        logger.info('Getting variables to process from approved variables list in proc directory:\n{path}'
                    ''.format(path=mip_approved_variables_path))
        approved_list = read_approved_vars_from_file(None)

    return approved_list

x_get_approved_variables__mutmut_mutants : ClassVar[MutantDict] = {
'x_get_approved_variables__mutmut_1': x_get_approved_variables__mutmut_1, 
    'x_get_approved_variables__mutmut_2': x_get_approved_variables__mutmut_2, 
    'x_get_approved_variables__mutmut_3': x_get_approved_variables__mutmut_3, 
    'x_get_approved_variables__mutmut_4': x_get_approved_variables__mutmut_4, 
    'x_get_approved_variables__mutmut_5': x_get_approved_variables__mutmut_5, 
    'x_get_approved_variables__mutmut_6': x_get_approved_variables__mutmut_6, 
    'x_get_approved_variables__mutmut_7': x_get_approved_variables__mutmut_7, 
    'x_get_approved_variables__mutmut_8': x_get_approved_variables__mutmut_8, 
    'x_get_approved_variables__mutmut_9': x_get_approved_variables__mutmut_9, 
    'x_get_approved_variables__mutmut_10': x_get_approved_variables__mutmut_10, 
    'x_get_approved_variables__mutmut_11': x_get_approved_variables__mutmut_11, 
    'x_get_approved_variables__mutmut_12': x_get_approved_variables__mutmut_12, 
    'x_get_approved_variables__mutmut_13': x_get_approved_variables__mutmut_13, 
    'x_get_approved_variables__mutmut_14': x_get_approved_variables__mutmut_14, 
    'x_get_approved_variables__mutmut_15': x_get_approved_variables__mutmut_15, 
    'x_get_approved_variables__mutmut_16': x_get_approved_variables__mutmut_16, 
    'x_get_approved_variables__mutmut_17': x_get_approved_variables__mutmut_17, 
    'x_get_approved_variables__mutmut_18': x_get_approved_variables__mutmut_18, 
    'x_get_approved_variables__mutmut_19': x_get_approved_variables__mutmut_19, 
    'x_get_approved_variables__mutmut_20': x_get_approved_variables__mutmut_20, 
    'x_get_approved_variables__mutmut_21': x_get_approved_variables__mutmut_21, 
    'x_get_approved_variables__mutmut_22': x_get_approved_variables__mutmut_22, 
    'x_get_approved_variables__mutmut_23': x_get_approved_variables__mutmut_23, 
    'x_get_approved_variables__mutmut_24': x_get_approved_variables__mutmut_24, 
    'x_get_approved_variables__mutmut_25': x_get_approved_variables__mutmut_25, 
    'x_get_approved_variables__mutmut_26': x_get_approved_variables__mutmut_26, 
    'x_get_approved_variables__mutmut_27': x_get_approved_variables__mutmut_27, 
    'x_get_approved_variables__mutmut_28': x_get_approved_variables__mutmut_28, 
    'x_get_approved_variables__mutmut_29': x_get_approved_variables__mutmut_29, 
    'x_get_approved_variables__mutmut_30': x_get_approved_variables__mutmut_30, 
    'x_get_approved_variables__mutmut_31': x_get_approved_variables__mutmut_31, 
    'x_get_approved_variables__mutmut_32': x_get_approved_variables__mutmut_32, 
    'x_get_approved_variables__mutmut_33': x_get_approved_variables__mutmut_33, 
    'x_get_approved_variables__mutmut_34': x_get_approved_variables__mutmut_34, 
    'x_get_approved_variables__mutmut_35': x_get_approved_variables__mutmut_35, 
    'x_get_approved_variables__mutmut_36': x_get_approved_variables__mutmut_36, 
    'x_get_approved_variables__mutmut_37': x_get_approved_variables__mutmut_37, 
    'x_get_approved_variables__mutmut_38': x_get_approved_variables__mutmut_38, 
    'x_get_approved_variables__mutmut_39': x_get_approved_variables__mutmut_39, 
    'x_get_approved_variables__mutmut_40': x_get_approved_variables__mutmut_40, 
    'x_get_approved_variables__mutmut_41': x_get_approved_variables__mutmut_41, 
    'x_get_approved_variables__mutmut_42': x_get_approved_variables__mutmut_42, 
    'x_get_approved_variables__mutmut_43': x_get_approved_variables__mutmut_43, 
    'x_get_approved_variables__mutmut_44': x_get_approved_variables__mutmut_44, 
    'x_get_approved_variables__mutmut_45': x_get_approved_variables__mutmut_45, 
    'x_get_approved_variables__mutmut_46': x_get_approved_variables__mutmut_46, 
    'x_get_approved_variables__mutmut_47': x_get_approved_variables__mutmut_47, 
    'x_get_approved_variables__mutmut_48': x_get_approved_variables__mutmut_48, 
    'x_get_approved_variables__mutmut_49': x_get_approved_variables__mutmut_49, 
    'x_get_approved_variables__mutmut_50': x_get_approved_variables__mutmut_50, 
    'x_get_approved_variables__mutmut_51': x_get_approved_variables__mutmut_51, 
    'x_get_approved_variables__mutmut_52': x_get_approved_variables__mutmut_52
}

def get_approved_variables(*args, **kwargs):
    result = _mutmut_trampoline(x_get_approved_variables__mutmut_orig, x_get_approved_variables__mutmut_mutants, args, kwargs)
    return result 

get_approved_variables.__signature__ = _mutmut_signature(x_get_approved_variables__mutmut_orig)
x_get_approved_variables__mutmut_orig.__name__ = 'x_get_approved_variables'


def x_get_active_variables__mutmut_orig(request_vars_path: str) -> List[Dict[str, str]]:
    """
     Get a list of the active variables.

    :param request_vars_path: The path to the |Requested variables list| file. If None, the script will look for the
        file in proc directory.
    :type request_vars_path: str
    :return: A list of dictionaries for each active variable, each dictionary containing all the information specific
        to one |MIP output variable| required to archive the relevant |output netCDF files|.
    :rtype: List[Dict[str, str]]
    """
    requested_variables = RequestedVariablesList(request_vars_path)
    active_vars = [{'mip_table_id': requested_variable['miptable'],
                    'variable_id': requested_variable['label'],
                    'frequency': requested_variable['frequency'],
                    'stream': requested_variable['stream']}
                   for requested_variable in requested_variables.active_variables]
    return active_vars


def x_get_active_variables__mutmut_1(request_vars_path: str) -> List[Dict[str, str]]:
    """
     Get a list of the active variables.

    :param request_vars_path: The path to the |Requested variables list| file. If None, the script will look for the
        file in proc directory.
    :type request_vars_path: str
    :return: A list of dictionaries for each active variable, each dictionary containing all the information specific
        to one |MIP output variable| required to archive the relevant |output netCDF files|.
    :rtype: List[Dict[str, str]]
    """
    requested_variables = None
    active_vars = [{'mip_table_id': requested_variable['miptable'],
                    'variable_id': requested_variable['label'],
                    'frequency': requested_variable['frequency'],
                    'stream': requested_variable['stream']}
                   for requested_variable in requested_variables.active_variables]
    return active_vars


def x_get_active_variables__mutmut_2(request_vars_path: str) -> List[Dict[str, str]]:
    """
     Get a list of the active variables.

    :param request_vars_path: The path to the |Requested variables list| file. If None, the script will look for the
        file in proc directory.
    :type request_vars_path: str
    :return: A list of dictionaries for each active variable, each dictionary containing all the information specific
        to one |MIP output variable| required to archive the relevant |output netCDF files|.
    :rtype: List[Dict[str, str]]
    """
    requested_variables = RequestedVariablesList(None)
    active_vars = [{'mip_table_id': requested_variable['miptable'],
                    'variable_id': requested_variable['label'],
                    'frequency': requested_variable['frequency'],
                    'stream': requested_variable['stream']}
                   for requested_variable in requested_variables.active_variables]
    return active_vars


def x_get_active_variables__mutmut_3(request_vars_path: str) -> List[Dict[str, str]]:
    """
     Get a list of the active variables.

    :param request_vars_path: The path to the |Requested variables list| file. If None, the script will look for the
        file in proc directory.
    :type request_vars_path: str
    :return: A list of dictionaries for each active variable, each dictionary containing all the information specific
        to one |MIP output variable| required to archive the relevant |output netCDF files|.
    :rtype: List[Dict[str, str]]
    """
    requested_variables = RequestedVariablesList(request_vars_path)
    active_vars = None
    return active_vars


def x_get_active_variables__mutmut_4(request_vars_path: str) -> List[Dict[str, str]]:
    """
     Get a list of the active variables.

    :param request_vars_path: The path to the |Requested variables list| file. If None, the script will look for the
        file in proc directory.
    :type request_vars_path: str
    :return: A list of dictionaries for each active variable, each dictionary containing all the information specific
        to one |MIP output variable| required to archive the relevant |output netCDF files|.
    :rtype: List[Dict[str, str]]
    """
    requested_variables = RequestedVariablesList(request_vars_path)
    active_vars = [{'XXmip_table_idXX': requested_variable['miptable'],
                    'variable_id': requested_variable['label'],
                    'frequency': requested_variable['frequency'],
                    'stream': requested_variable['stream']}
                   for requested_variable in requested_variables.active_variables]
    return active_vars


def x_get_active_variables__mutmut_5(request_vars_path: str) -> List[Dict[str, str]]:
    """
     Get a list of the active variables.

    :param request_vars_path: The path to the |Requested variables list| file. If None, the script will look for the
        file in proc directory.
    :type request_vars_path: str
    :return: A list of dictionaries for each active variable, each dictionary containing all the information specific
        to one |MIP output variable| required to archive the relevant |output netCDF files|.
    :rtype: List[Dict[str, str]]
    """
    requested_variables = RequestedVariablesList(request_vars_path)
    active_vars = [{'MIP_TABLE_ID': requested_variable['miptable'],
                    'variable_id': requested_variable['label'],
                    'frequency': requested_variable['frequency'],
                    'stream': requested_variable['stream']}
                   for requested_variable in requested_variables.active_variables]
    return active_vars


def x_get_active_variables__mutmut_6(request_vars_path: str) -> List[Dict[str, str]]:
    """
     Get a list of the active variables.

    :param request_vars_path: The path to the |Requested variables list| file. If None, the script will look for the
        file in proc directory.
    :type request_vars_path: str
    :return: A list of dictionaries for each active variable, each dictionary containing all the information specific
        to one |MIP output variable| required to archive the relevant |output netCDF files|.
    :rtype: List[Dict[str, str]]
    """
    requested_variables = RequestedVariablesList(request_vars_path)
    active_vars = [{'mip_table_id': requested_variable['XXmiptableXX'],
                    'variable_id': requested_variable['label'],
                    'frequency': requested_variable['frequency'],
                    'stream': requested_variable['stream']}
                   for requested_variable in requested_variables.active_variables]
    return active_vars


def x_get_active_variables__mutmut_7(request_vars_path: str) -> List[Dict[str, str]]:
    """
     Get a list of the active variables.

    :param request_vars_path: The path to the |Requested variables list| file. If None, the script will look for the
        file in proc directory.
    :type request_vars_path: str
    :return: A list of dictionaries for each active variable, each dictionary containing all the information specific
        to one |MIP output variable| required to archive the relevant |output netCDF files|.
    :rtype: List[Dict[str, str]]
    """
    requested_variables = RequestedVariablesList(request_vars_path)
    active_vars = [{'mip_table_id': requested_variable['MIPTABLE'],
                    'variable_id': requested_variable['label'],
                    'frequency': requested_variable['frequency'],
                    'stream': requested_variable['stream']}
                   for requested_variable in requested_variables.active_variables]
    return active_vars


def x_get_active_variables__mutmut_8(request_vars_path: str) -> List[Dict[str, str]]:
    """
     Get a list of the active variables.

    :param request_vars_path: The path to the |Requested variables list| file. If None, the script will look for the
        file in proc directory.
    :type request_vars_path: str
    :return: A list of dictionaries for each active variable, each dictionary containing all the information specific
        to one |MIP output variable| required to archive the relevant |output netCDF files|.
    :rtype: List[Dict[str, str]]
    """
    requested_variables = RequestedVariablesList(request_vars_path)
    active_vars = [{'mip_table_id': requested_variable['miptable'],
                    'XXvariable_idXX': requested_variable['label'],
                    'frequency': requested_variable['frequency'],
                    'stream': requested_variable['stream']}
                   for requested_variable in requested_variables.active_variables]
    return active_vars


def x_get_active_variables__mutmut_9(request_vars_path: str) -> List[Dict[str, str]]:
    """
     Get a list of the active variables.

    :param request_vars_path: The path to the |Requested variables list| file. If None, the script will look for the
        file in proc directory.
    :type request_vars_path: str
    :return: A list of dictionaries for each active variable, each dictionary containing all the information specific
        to one |MIP output variable| required to archive the relevant |output netCDF files|.
    :rtype: List[Dict[str, str]]
    """
    requested_variables = RequestedVariablesList(request_vars_path)
    active_vars = [{'mip_table_id': requested_variable['miptable'],
                    'VARIABLE_ID': requested_variable['label'],
                    'frequency': requested_variable['frequency'],
                    'stream': requested_variable['stream']}
                   for requested_variable in requested_variables.active_variables]
    return active_vars


def x_get_active_variables__mutmut_10(request_vars_path: str) -> List[Dict[str, str]]:
    """
     Get a list of the active variables.

    :param request_vars_path: The path to the |Requested variables list| file. If None, the script will look for the
        file in proc directory.
    :type request_vars_path: str
    :return: A list of dictionaries for each active variable, each dictionary containing all the information specific
        to one |MIP output variable| required to archive the relevant |output netCDF files|.
    :rtype: List[Dict[str, str]]
    """
    requested_variables = RequestedVariablesList(request_vars_path)
    active_vars = [{'mip_table_id': requested_variable['miptable'],
                    'variable_id': requested_variable['XXlabelXX'],
                    'frequency': requested_variable['frequency'],
                    'stream': requested_variable['stream']}
                   for requested_variable in requested_variables.active_variables]
    return active_vars


def x_get_active_variables__mutmut_11(request_vars_path: str) -> List[Dict[str, str]]:
    """
     Get a list of the active variables.

    :param request_vars_path: The path to the |Requested variables list| file. If None, the script will look for the
        file in proc directory.
    :type request_vars_path: str
    :return: A list of dictionaries for each active variable, each dictionary containing all the information specific
        to one |MIP output variable| required to archive the relevant |output netCDF files|.
    :rtype: List[Dict[str, str]]
    """
    requested_variables = RequestedVariablesList(request_vars_path)
    active_vars = [{'mip_table_id': requested_variable['miptable'],
                    'variable_id': requested_variable['LABEL'],
                    'frequency': requested_variable['frequency'],
                    'stream': requested_variable['stream']}
                   for requested_variable in requested_variables.active_variables]
    return active_vars


def x_get_active_variables__mutmut_12(request_vars_path: str) -> List[Dict[str, str]]:
    """
     Get a list of the active variables.

    :param request_vars_path: The path to the |Requested variables list| file. If None, the script will look for the
        file in proc directory.
    :type request_vars_path: str
    :return: A list of dictionaries for each active variable, each dictionary containing all the information specific
        to one |MIP output variable| required to archive the relevant |output netCDF files|.
    :rtype: List[Dict[str, str]]
    """
    requested_variables = RequestedVariablesList(request_vars_path)
    active_vars = [{'mip_table_id': requested_variable['miptable'],
                    'variable_id': requested_variable['label'],
                    'XXfrequencyXX': requested_variable['frequency'],
                    'stream': requested_variable['stream']}
                   for requested_variable in requested_variables.active_variables]
    return active_vars


def x_get_active_variables__mutmut_13(request_vars_path: str) -> List[Dict[str, str]]:
    """
     Get a list of the active variables.

    :param request_vars_path: The path to the |Requested variables list| file. If None, the script will look for the
        file in proc directory.
    :type request_vars_path: str
    :return: A list of dictionaries for each active variable, each dictionary containing all the information specific
        to one |MIP output variable| required to archive the relevant |output netCDF files|.
    :rtype: List[Dict[str, str]]
    """
    requested_variables = RequestedVariablesList(request_vars_path)
    active_vars = [{'mip_table_id': requested_variable['miptable'],
                    'variable_id': requested_variable['label'],
                    'FREQUENCY': requested_variable['frequency'],
                    'stream': requested_variable['stream']}
                   for requested_variable in requested_variables.active_variables]
    return active_vars


def x_get_active_variables__mutmut_14(request_vars_path: str) -> List[Dict[str, str]]:
    """
     Get a list of the active variables.

    :param request_vars_path: The path to the |Requested variables list| file. If None, the script will look for the
        file in proc directory.
    :type request_vars_path: str
    :return: A list of dictionaries for each active variable, each dictionary containing all the information specific
        to one |MIP output variable| required to archive the relevant |output netCDF files|.
    :rtype: List[Dict[str, str]]
    """
    requested_variables = RequestedVariablesList(request_vars_path)
    active_vars = [{'mip_table_id': requested_variable['miptable'],
                    'variable_id': requested_variable['label'],
                    'frequency': requested_variable['XXfrequencyXX'],
                    'stream': requested_variable['stream']}
                   for requested_variable in requested_variables.active_variables]
    return active_vars


def x_get_active_variables__mutmut_15(request_vars_path: str) -> List[Dict[str, str]]:
    """
     Get a list of the active variables.

    :param request_vars_path: The path to the |Requested variables list| file. If None, the script will look for the
        file in proc directory.
    :type request_vars_path: str
    :return: A list of dictionaries for each active variable, each dictionary containing all the information specific
        to one |MIP output variable| required to archive the relevant |output netCDF files|.
    :rtype: List[Dict[str, str]]
    """
    requested_variables = RequestedVariablesList(request_vars_path)
    active_vars = [{'mip_table_id': requested_variable['miptable'],
                    'variable_id': requested_variable['label'],
                    'frequency': requested_variable['FREQUENCY'],
                    'stream': requested_variable['stream']}
                   for requested_variable in requested_variables.active_variables]
    return active_vars


def x_get_active_variables__mutmut_16(request_vars_path: str) -> List[Dict[str, str]]:
    """
     Get a list of the active variables.

    :param request_vars_path: The path to the |Requested variables list| file. If None, the script will look for the
        file in proc directory.
    :type request_vars_path: str
    :return: A list of dictionaries for each active variable, each dictionary containing all the information specific
        to one |MIP output variable| required to archive the relevant |output netCDF files|.
    :rtype: List[Dict[str, str]]
    """
    requested_variables = RequestedVariablesList(request_vars_path)
    active_vars = [{'mip_table_id': requested_variable['miptable'],
                    'variable_id': requested_variable['label'],
                    'frequency': requested_variable['frequency'],
                    'XXstreamXX': requested_variable['stream']}
                   for requested_variable in requested_variables.active_variables]
    return active_vars


def x_get_active_variables__mutmut_17(request_vars_path: str) -> List[Dict[str, str]]:
    """
     Get a list of the active variables.

    :param request_vars_path: The path to the |Requested variables list| file. If None, the script will look for the
        file in proc directory.
    :type request_vars_path: str
    :return: A list of dictionaries for each active variable, each dictionary containing all the information specific
        to one |MIP output variable| required to archive the relevant |output netCDF files|.
    :rtype: List[Dict[str, str]]
    """
    requested_variables = RequestedVariablesList(request_vars_path)
    active_vars = [{'mip_table_id': requested_variable['miptable'],
                    'variable_id': requested_variable['label'],
                    'frequency': requested_variable['frequency'],
                    'STREAM': requested_variable['stream']}
                   for requested_variable in requested_variables.active_variables]
    return active_vars


def x_get_active_variables__mutmut_18(request_vars_path: str) -> List[Dict[str, str]]:
    """
     Get a list of the active variables.

    :param request_vars_path: The path to the |Requested variables list| file. If None, the script will look for the
        file in proc directory.
    :type request_vars_path: str
    :return: A list of dictionaries for each active variable, each dictionary containing all the information specific
        to one |MIP output variable| required to archive the relevant |output netCDF files|.
    :rtype: List[Dict[str, str]]
    """
    requested_variables = RequestedVariablesList(request_vars_path)
    active_vars = [{'mip_table_id': requested_variable['miptable'],
                    'variable_id': requested_variable['label'],
                    'frequency': requested_variable['frequency'],
                    'stream': requested_variable['XXstreamXX']}
                   for requested_variable in requested_variables.active_variables]
    return active_vars


def x_get_active_variables__mutmut_19(request_vars_path: str) -> List[Dict[str, str]]:
    """
     Get a list of the active variables.

    :param request_vars_path: The path to the |Requested variables list| file. If None, the script will look for the
        file in proc directory.
    :type request_vars_path: str
    :return: A list of dictionaries for each active variable, each dictionary containing all the information specific
        to one |MIP output variable| required to archive the relevant |output netCDF files|.
    :rtype: List[Dict[str, str]]
    """
    requested_variables = RequestedVariablesList(request_vars_path)
    active_vars = [{'mip_table_id': requested_variable['miptable'],
                    'variable_id': requested_variable['label'],
                    'frequency': requested_variable['frequency'],
                    'stream': requested_variable['STREAM']}
                   for requested_variable in requested_variables.active_variables]
    return active_vars

x_get_active_variables__mutmut_mutants : ClassVar[MutantDict] = {
'x_get_active_variables__mutmut_1': x_get_active_variables__mutmut_1, 
    'x_get_active_variables__mutmut_2': x_get_active_variables__mutmut_2, 
    'x_get_active_variables__mutmut_3': x_get_active_variables__mutmut_3, 
    'x_get_active_variables__mutmut_4': x_get_active_variables__mutmut_4, 
    'x_get_active_variables__mutmut_5': x_get_active_variables__mutmut_5, 
    'x_get_active_variables__mutmut_6': x_get_active_variables__mutmut_6, 
    'x_get_active_variables__mutmut_7': x_get_active_variables__mutmut_7, 
    'x_get_active_variables__mutmut_8': x_get_active_variables__mutmut_8, 
    'x_get_active_variables__mutmut_9': x_get_active_variables__mutmut_9, 
    'x_get_active_variables__mutmut_10': x_get_active_variables__mutmut_10, 
    'x_get_active_variables__mutmut_11': x_get_active_variables__mutmut_11, 
    'x_get_active_variables__mutmut_12': x_get_active_variables__mutmut_12, 
    'x_get_active_variables__mutmut_13': x_get_active_variables__mutmut_13, 
    'x_get_active_variables__mutmut_14': x_get_active_variables__mutmut_14, 
    'x_get_active_variables__mutmut_15': x_get_active_variables__mutmut_15, 
    'x_get_active_variables__mutmut_16': x_get_active_variables__mutmut_16, 
    'x_get_active_variables__mutmut_17': x_get_active_variables__mutmut_17, 
    'x_get_active_variables__mutmut_18': x_get_active_variables__mutmut_18, 
    'x_get_active_variables__mutmut_19': x_get_active_variables__mutmut_19
}

def get_active_variables(*args, **kwargs):
    result = _mutmut_trampoline(x_get_active_variables__mutmut_orig, x_get_active_variables__mutmut_mutants, args, kwargs)
    return result 

get_active_variables.__signature__ = _mutmut_signature(x_get_active_variables__mutmut_orig)
x_get_active_variables__mutmut_orig.__name__ = 'x_get_active_variables'


def x_read_approved_vars_from_file__mutmut_orig(mip_approved_variables_path: str) -> List[Dict[str, str]]:
    """
    Read in the list of |MIP output variables| that have been approved for publication.

    :param mip_approved_variables_path: The path to the mip approved variables file.
    :type mip_approved_variables_path: str
    :return: A list of dictionaries for each approved variable, each dictionary containing all the information
        specific to one |MIP output variable| required to archive the relevant |output netCDF files|.
    :rtype: List[Dict[str, str]]
    """
    # Retrieve the list of 'output netCDF files' to put in MASS.
    with open(mip_approved_variables_path, 'r') as approved_variable_file:
        mip_approved_variables_raw = approved_variable_file.readlines()

    def process_approved_var_str(pattern, var_str):
        match = pattern.search(var_str)
        _check_variable_match(match, var_str, pattern)

        output_dir = match.group('outdir')
        out_var_name = [data for data in output_dir.split(os.path.sep) if data is not ''][-1]
        variable_dict = {'mip_table_id': match.group('mip_table_id'),
                         'variable_id': match.group('variable_id'),
                         'output_dir': output_dir,
                         'out_var_name': out_var_name,
                         }
        return variable_dict

    variable_pattern = re.compile(APPROVED_VARS_VARIABLE_REGEX)
    filter_func = functools.partial(process_approved_var_str, variable_pattern)
    mip_approved_variables = [filter_func(variable) for variable in mip_approved_variables_raw]
    return mip_approved_variables


def x_read_approved_vars_from_file__mutmut_1(mip_approved_variables_path: str) -> List[Dict[str, str]]:
    """
    Read in the list of |MIP output variables| that have been approved for publication.

    :param mip_approved_variables_path: The path to the mip approved variables file.
    :type mip_approved_variables_path: str
    :return: A list of dictionaries for each approved variable, each dictionary containing all the information
        specific to one |MIP output variable| required to archive the relevant |output netCDF files|.
    :rtype: List[Dict[str, str]]
    """
    # Retrieve the list of 'output netCDF files' to put in MASS.
    with open(None, 'r') as approved_variable_file:
        mip_approved_variables_raw = approved_variable_file.readlines()

    def process_approved_var_str(pattern, var_str):
        match = pattern.search(var_str)
        _check_variable_match(match, var_str, pattern)

        output_dir = match.group('outdir')
        out_var_name = [data for data in output_dir.split(os.path.sep) if data is not ''][-1]
        variable_dict = {'mip_table_id': match.group('mip_table_id'),
                         'variable_id': match.group('variable_id'),
                         'output_dir': output_dir,
                         'out_var_name': out_var_name,
                         }
        return variable_dict

    variable_pattern = re.compile(APPROVED_VARS_VARIABLE_REGEX)
    filter_func = functools.partial(process_approved_var_str, variable_pattern)
    mip_approved_variables = [filter_func(variable) for variable in mip_approved_variables_raw]
    return mip_approved_variables


def x_read_approved_vars_from_file__mutmut_2(mip_approved_variables_path: str) -> List[Dict[str, str]]:
    """
    Read in the list of |MIP output variables| that have been approved for publication.

    :param mip_approved_variables_path: The path to the mip approved variables file.
    :type mip_approved_variables_path: str
    :return: A list of dictionaries for each approved variable, each dictionary containing all the information
        specific to one |MIP output variable| required to archive the relevant |output netCDF files|.
    :rtype: List[Dict[str, str]]
    """
    # Retrieve the list of 'output netCDF files' to put in MASS.
    with open(mip_approved_variables_path, None) as approved_variable_file:
        mip_approved_variables_raw = approved_variable_file.readlines()

    def process_approved_var_str(pattern, var_str):
        match = pattern.search(var_str)
        _check_variable_match(match, var_str, pattern)

        output_dir = match.group('outdir')
        out_var_name = [data for data in output_dir.split(os.path.sep) if data is not ''][-1]
        variable_dict = {'mip_table_id': match.group('mip_table_id'),
                         'variable_id': match.group('variable_id'),
                         'output_dir': output_dir,
                         'out_var_name': out_var_name,
                         }
        return variable_dict

    variable_pattern = re.compile(APPROVED_VARS_VARIABLE_REGEX)
    filter_func = functools.partial(process_approved_var_str, variable_pattern)
    mip_approved_variables = [filter_func(variable) for variable in mip_approved_variables_raw]
    return mip_approved_variables


def x_read_approved_vars_from_file__mutmut_3(mip_approved_variables_path: str) -> List[Dict[str, str]]:
    """
    Read in the list of |MIP output variables| that have been approved for publication.

    :param mip_approved_variables_path: The path to the mip approved variables file.
    :type mip_approved_variables_path: str
    :return: A list of dictionaries for each approved variable, each dictionary containing all the information
        specific to one |MIP output variable| required to archive the relevant |output netCDF files|.
    :rtype: List[Dict[str, str]]
    """
    # Retrieve the list of 'output netCDF files' to put in MASS.
    with open('r') as approved_variable_file:
        mip_approved_variables_raw = approved_variable_file.readlines()

    def process_approved_var_str(pattern, var_str):
        match = pattern.search(var_str)
        _check_variable_match(match, var_str, pattern)

        output_dir = match.group('outdir')
        out_var_name = [data for data in output_dir.split(os.path.sep) if data is not ''][-1]
        variable_dict = {'mip_table_id': match.group('mip_table_id'),
                         'variable_id': match.group('variable_id'),
                         'output_dir': output_dir,
                         'out_var_name': out_var_name,
                         }
        return variable_dict

    variable_pattern = re.compile(APPROVED_VARS_VARIABLE_REGEX)
    filter_func = functools.partial(process_approved_var_str, variable_pattern)
    mip_approved_variables = [filter_func(variable) for variable in mip_approved_variables_raw]
    return mip_approved_variables


def x_read_approved_vars_from_file__mutmut_4(mip_approved_variables_path: str) -> List[Dict[str, str]]:
    """
    Read in the list of |MIP output variables| that have been approved for publication.

    :param mip_approved_variables_path: The path to the mip approved variables file.
    :type mip_approved_variables_path: str
    :return: A list of dictionaries for each approved variable, each dictionary containing all the information
        specific to one |MIP output variable| required to archive the relevant |output netCDF files|.
    :rtype: List[Dict[str, str]]
    """
    # Retrieve the list of 'output netCDF files' to put in MASS.
    with open(mip_approved_variables_path, ) as approved_variable_file:
        mip_approved_variables_raw = approved_variable_file.readlines()

    def process_approved_var_str(pattern, var_str):
        match = pattern.search(var_str)
        _check_variable_match(match, var_str, pattern)

        output_dir = match.group('outdir')
        out_var_name = [data for data in output_dir.split(os.path.sep) if data is not ''][-1]
        variable_dict = {'mip_table_id': match.group('mip_table_id'),
                         'variable_id': match.group('variable_id'),
                         'output_dir': output_dir,
                         'out_var_name': out_var_name,
                         }
        return variable_dict

    variable_pattern = re.compile(APPROVED_VARS_VARIABLE_REGEX)
    filter_func = functools.partial(process_approved_var_str, variable_pattern)
    mip_approved_variables = [filter_func(variable) for variable in mip_approved_variables_raw]
    return mip_approved_variables


def x_read_approved_vars_from_file__mutmut_5(mip_approved_variables_path: str) -> List[Dict[str, str]]:
    """
    Read in the list of |MIP output variables| that have been approved for publication.

    :param mip_approved_variables_path: The path to the mip approved variables file.
    :type mip_approved_variables_path: str
    :return: A list of dictionaries for each approved variable, each dictionary containing all the information
        specific to one |MIP output variable| required to archive the relevant |output netCDF files|.
    :rtype: List[Dict[str, str]]
    """
    # Retrieve the list of 'output netCDF files' to put in MASS.
    with open(mip_approved_variables_path, 'XXrXX') as approved_variable_file:
        mip_approved_variables_raw = approved_variable_file.readlines()

    def process_approved_var_str(pattern, var_str):
        match = pattern.search(var_str)
        _check_variable_match(match, var_str, pattern)

        output_dir = match.group('outdir')
        out_var_name = [data for data in output_dir.split(os.path.sep) if data is not ''][-1]
        variable_dict = {'mip_table_id': match.group('mip_table_id'),
                         'variable_id': match.group('variable_id'),
                         'output_dir': output_dir,
                         'out_var_name': out_var_name,
                         }
        return variable_dict

    variable_pattern = re.compile(APPROVED_VARS_VARIABLE_REGEX)
    filter_func = functools.partial(process_approved_var_str, variable_pattern)
    mip_approved_variables = [filter_func(variable) for variable in mip_approved_variables_raw]
    return mip_approved_variables


def x_read_approved_vars_from_file__mutmut_6(mip_approved_variables_path: str) -> List[Dict[str, str]]:
    """
    Read in the list of |MIP output variables| that have been approved for publication.

    :param mip_approved_variables_path: The path to the mip approved variables file.
    :type mip_approved_variables_path: str
    :return: A list of dictionaries for each approved variable, each dictionary containing all the information
        specific to one |MIP output variable| required to archive the relevant |output netCDF files|.
    :rtype: List[Dict[str, str]]
    """
    # Retrieve the list of 'output netCDF files' to put in MASS.
    with open(mip_approved_variables_path, 'R') as approved_variable_file:
        mip_approved_variables_raw = approved_variable_file.readlines()

    def process_approved_var_str(pattern, var_str):
        match = pattern.search(var_str)
        _check_variable_match(match, var_str, pattern)

        output_dir = match.group('outdir')
        out_var_name = [data for data in output_dir.split(os.path.sep) if data is not ''][-1]
        variable_dict = {'mip_table_id': match.group('mip_table_id'),
                         'variable_id': match.group('variable_id'),
                         'output_dir': output_dir,
                         'out_var_name': out_var_name,
                         }
        return variable_dict

    variable_pattern = re.compile(APPROVED_VARS_VARIABLE_REGEX)
    filter_func = functools.partial(process_approved_var_str, variable_pattern)
    mip_approved_variables = [filter_func(variable) for variable in mip_approved_variables_raw]
    return mip_approved_variables


def x_read_approved_vars_from_file__mutmut_7(mip_approved_variables_path: str) -> List[Dict[str, str]]:
    """
    Read in the list of |MIP output variables| that have been approved for publication.

    :param mip_approved_variables_path: The path to the mip approved variables file.
    :type mip_approved_variables_path: str
    :return: A list of dictionaries for each approved variable, each dictionary containing all the information
        specific to one |MIP output variable| required to archive the relevant |output netCDF files|.
    :rtype: List[Dict[str, str]]
    """
    # Retrieve the list of 'output netCDF files' to put in MASS.
    with open(mip_approved_variables_path, 'r') as approved_variable_file:
        mip_approved_variables_raw = None

    def process_approved_var_str(pattern, var_str):
        match = pattern.search(var_str)
        _check_variable_match(match, var_str, pattern)

        output_dir = match.group('outdir')
        out_var_name = [data for data in output_dir.split(os.path.sep) if data is not ''][-1]
        variable_dict = {'mip_table_id': match.group('mip_table_id'),
                         'variable_id': match.group('variable_id'),
                         'output_dir': output_dir,
                         'out_var_name': out_var_name,
                         }
        return variable_dict

    variable_pattern = re.compile(APPROVED_VARS_VARIABLE_REGEX)
    filter_func = functools.partial(process_approved_var_str, variable_pattern)
    mip_approved_variables = [filter_func(variable) for variable in mip_approved_variables_raw]
    return mip_approved_variables


def x_read_approved_vars_from_file__mutmut_8(mip_approved_variables_path: str) -> List[Dict[str, str]]:
    """
    Read in the list of |MIP output variables| that have been approved for publication.

    :param mip_approved_variables_path: The path to the mip approved variables file.
    :type mip_approved_variables_path: str
    :return: A list of dictionaries for each approved variable, each dictionary containing all the information
        specific to one |MIP output variable| required to archive the relevant |output netCDF files|.
    :rtype: List[Dict[str, str]]
    """
    # Retrieve the list of 'output netCDF files' to put in MASS.
    with open(mip_approved_variables_path, 'r') as approved_variable_file:
        mip_approved_variables_raw = approved_variable_file.readlines()

    def process_approved_var_str(pattern, var_str):
        match = None
        _check_variable_match(match, var_str, pattern)

        output_dir = match.group('outdir')
        out_var_name = [data for data in output_dir.split(os.path.sep) if data is not ''][-1]
        variable_dict = {'mip_table_id': match.group('mip_table_id'),
                         'variable_id': match.group('variable_id'),
                         'output_dir': output_dir,
                         'out_var_name': out_var_name,
                         }
        return variable_dict

    variable_pattern = re.compile(APPROVED_VARS_VARIABLE_REGEX)
    filter_func = functools.partial(process_approved_var_str, variable_pattern)
    mip_approved_variables = [filter_func(variable) for variable in mip_approved_variables_raw]
    return mip_approved_variables


def x_read_approved_vars_from_file__mutmut_9(mip_approved_variables_path: str) -> List[Dict[str, str]]:
    """
    Read in the list of |MIP output variables| that have been approved for publication.

    :param mip_approved_variables_path: The path to the mip approved variables file.
    :type mip_approved_variables_path: str
    :return: A list of dictionaries for each approved variable, each dictionary containing all the information
        specific to one |MIP output variable| required to archive the relevant |output netCDF files|.
    :rtype: List[Dict[str, str]]
    """
    # Retrieve the list of 'output netCDF files' to put in MASS.
    with open(mip_approved_variables_path, 'r') as approved_variable_file:
        mip_approved_variables_raw = approved_variable_file.readlines()

    def process_approved_var_str(pattern, var_str):
        match = pattern.search(None)
        _check_variable_match(match, var_str, pattern)

        output_dir = match.group('outdir')
        out_var_name = [data for data in output_dir.split(os.path.sep) if data is not ''][-1]
        variable_dict = {'mip_table_id': match.group('mip_table_id'),
                         'variable_id': match.group('variable_id'),
                         'output_dir': output_dir,
                         'out_var_name': out_var_name,
                         }
        return variable_dict

    variable_pattern = re.compile(APPROVED_VARS_VARIABLE_REGEX)
    filter_func = functools.partial(process_approved_var_str, variable_pattern)
    mip_approved_variables = [filter_func(variable) for variable in mip_approved_variables_raw]
    return mip_approved_variables


def x_read_approved_vars_from_file__mutmut_10(mip_approved_variables_path: str) -> List[Dict[str, str]]:
    """
    Read in the list of |MIP output variables| that have been approved for publication.

    :param mip_approved_variables_path: The path to the mip approved variables file.
    :type mip_approved_variables_path: str
    :return: A list of dictionaries for each approved variable, each dictionary containing all the information
        specific to one |MIP output variable| required to archive the relevant |output netCDF files|.
    :rtype: List[Dict[str, str]]
    """
    # Retrieve the list of 'output netCDF files' to put in MASS.
    with open(mip_approved_variables_path, 'r') as approved_variable_file:
        mip_approved_variables_raw = approved_variable_file.readlines()

    def process_approved_var_str(pattern, var_str):
        match = pattern.search(var_str)
        _check_variable_match(None, var_str, pattern)

        output_dir = match.group('outdir')
        out_var_name = [data for data in output_dir.split(os.path.sep) if data is not ''][-1]
        variable_dict = {'mip_table_id': match.group('mip_table_id'),
                         'variable_id': match.group('variable_id'),
                         'output_dir': output_dir,
                         'out_var_name': out_var_name,
                         }
        return variable_dict

    variable_pattern = re.compile(APPROVED_VARS_VARIABLE_REGEX)
    filter_func = functools.partial(process_approved_var_str, variable_pattern)
    mip_approved_variables = [filter_func(variable) for variable in mip_approved_variables_raw]
    return mip_approved_variables


def x_read_approved_vars_from_file__mutmut_11(mip_approved_variables_path: str) -> List[Dict[str, str]]:
    """
    Read in the list of |MIP output variables| that have been approved for publication.

    :param mip_approved_variables_path: The path to the mip approved variables file.
    :type mip_approved_variables_path: str
    :return: A list of dictionaries for each approved variable, each dictionary containing all the information
        specific to one |MIP output variable| required to archive the relevant |output netCDF files|.
    :rtype: List[Dict[str, str]]
    """
    # Retrieve the list of 'output netCDF files' to put in MASS.
    with open(mip_approved_variables_path, 'r') as approved_variable_file:
        mip_approved_variables_raw = approved_variable_file.readlines()

    def process_approved_var_str(pattern, var_str):
        match = pattern.search(var_str)
        _check_variable_match(match, None, pattern)

        output_dir = match.group('outdir')
        out_var_name = [data for data in output_dir.split(os.path.sep) if data is not ''][-1]
        variable_dict = {'mip_table_id': match.group('mip_table_id'),
                         'variable_id': match.group('variable_id'),
                         'output_dir': output_dir,
                         'out_var_name': out_var_name,
                         }
        return variable_dict

    variable_pattern = re.compile(APPROVED_VARS_VARIABLE_REGEX)
    filter_func = functools.partial(process_approved_var_str, variable_pattern)
    mip_approved_variables = [filter_func(variable) for variable in mip_approved_variables_raw]
    return mip_approved_variables


def x_read_approved_vars_from_file__mutmut_12(mip_approved_variables_path: str) -> List[Dict[str, str]]:
    """
    Read in the list of |MIP output variables| that have been approved for publication.

    :param mip_approved_variables_path: The path to the mip approved variables file.
    :type mip_approved_variables_path: str
    :return: A list of dictionaries for each approved variable, each dictionary containing all the information
        specific to one |MIP output variable| required to archive the relevant |output netCDF files|.
    :rtype: List[Dict[str, str]]
    """
    # Retrieve the list of 'output netCDF files' to put in MASS.
    with open(mip_approved_variables_path, 'r') as approved_variable_file:
        mip_approved_variables_raw = approved_variable_file.readlines()

    def process_approved_var_str(pattern, var_str):
        match = pattern.search(var_str)
        _check_variable_match(match, var_str, None)

        output_dir = match.group('outdir')
        out_var_name = [data for data in output_dir.split(os.path.sep) if data is not ''][-1]
        variable_dict = {'mip_table_id': match.group('mip_table_id'),
                         'variable_id': match.group('variable_id'),
                         'output_dir': output_dir,
                         'out_var_name': out_var_name,
                         }
        return variable_dict

    variable_pattern = re.compile(APPROVED_VARS_VARIABLE_REGEX)
    filter_func = functools.partial(process_approved_var_str, variable_pattern)
    mip_approved_variables = [filter_func(variable) for variable in mip_approved_variables_raw]
    return mip_approved_variables


def x_read_approved_vars_from_file__mutmut_13(mip_approved_variables_path: str) -> List[Dict[str, str]]:
    """
    Read in the list of |MIP output variables| that have been approved for publication.

    :param mip_approved_variables_path: The path to the mip approved variables file.
    :type mip_approved_variables_path: str
    :return: A list of dictionaries for each approved variable, each dictionary containing all the information
        specific to one |MIP output variable| required to archive the relevant |output netCDF files|.
    :rtype: List[Dict[str, str]]
    """
    # Retrieve the list of 'output netCDF files' to put in MASS.
    with open(mip_approved_variables_path, 'r') as approved_variable_file:
        mip_approved_variables_raw = approved_variable_file.readlines()

    def process_approved_var_str(pattern, var_str):
        match = pattern.search(var_str)
        _check_variable_match(var_str, pattern)

        output_dir = match.group('outdir')
        out_var_name = [data for data in output_dir.split(os.path.sep) if data is not ''][-1]
        variable_dict = {'mip_table_id': match.group('mip_table_id'),
                         'variable_id': match.group('variable_id'),
                         'output_dir': output_dir,
                         'out_var_name': out_var_name,
                         }
        return variable_dict

    variable_pattern = re.compile(APPROVED_VARS_VARIABLE_REGEX)
    filter_func = functools.partial(process_approved_var_str, variable_pattern)
    mip_approved_variables = [filter_func(variable) for variable in mip_approved_variables_raw]
    return mip_approved_variables


def x_read_approved_vars_from_file__mutmut_14(mip_approved_variables_path: str) -> List[Dict[str, str]]:
    """
    Read in the list of |MIP output variables| that have been approved for publication.

    :param mip_approved_variables_path: The path to the mip approved variables file.
    :type mip_approved_variables_path: str
    :return: A list of dictionaries for each approved variable, each dictionary containing all the information
        specific to one |MIP output variable| required to archive the relevant |output netCDF files|.
    :rtype: List[Dict[str, str]]
    """
    # Retrieve the list of 'output netCDF files' to put in MASS.
    with open(mip_approved_variables_path, 'r') as approved_variable_file:
        mip_approved_variables_raw = approved_variable_file.readlines()

    def process_approved_var_str(pattern, var_str):
        match = pattern.search(var_str)
        _check_variable_match(match, pattern)

        output_dir = match.group('outdir')
        out_var_name = [data for data in output_dir.split(os.path.sep) if data is not ''][-1]
        variable_dict = {'mip_table_id': match.group('mip_table_id'),
                         'variable_id': match.group('variable_id'),
                         'output_dir': output_dir,
                         'out_var_name': out_var_name,
                         }
        return variable_dict

    variable_pattern = re.compile(APPROVED_VARS_VARIABLE_REGEX)
    filter_func = functools.partial(process_approved_var_str, variable_pattern)
    mip_approved_variables = [filter_func(variable) for variable in mip_approved_variables_raw]
    return mip_approved_variables


def x_read_approved_vars_from_file__mutmut_15(mip_approved_variables_path: str) -> List[Dict[str, str]]:
    """
    Read in the list of |MIP output variables| that have been approved for publication.

    :param mip_approved_variables_path: The path to the mip approved variables file.
    :type mip_approved_variables_path: str
    :return: A list of dictionaries for each approved variable, each dictionary containing all the information
        specific to one |MIP output variable| required to archive the relevant |output netCDF files|.
    :rtype: List[Dict[str, str]]
    """
    # Retrieve the list of 'output netCDF files' to put in MASS.
    with open(mip_approved_variables_path, 'r') as approved_variable_file:
        mip_approved_variables_raw = approved_variable_file.readlines()

    def process_approved_var_str(pattern, var_str):
        match = pattern.search(var_str)
        _check_variable_match(match, var_str, )

        output_dir = match.group('outdir')
        out_var_name = [data for data in output_dir.split(os.path.sep) if data is not ''][-1]
        variable_dict = {'mip_table_id': match.group('mip_table_id'),
                         'variable_id': match.group('variable_id'),
                         'output_dir': output_dir,
                         'out_var_name': out_var_name,
                         }
        return variable_dict

    variable_pattern = re.compile(APPROVED_VARS_VARIABLE_REGEX)
    filter_func = functools.partial(process_approved_var_str, variable_pattern)
    mip_approved_variables = [filter_func(variable) for variable in mip_approved_variables_raw]
    return mip_approved_variables


def x_read_approved_vars_from_file__mutmut_16(mip_approved_variables_path: str) -> List[Dict[str, str]]:
    """
    Read in the list of |MIP output variables| that have been approved for publication.

    :param mip_approved_variables_path: The path to the mip approved variables file.
    :type mip_approved_variables_path: str
    :return: A list of dictionaries for each approved variable, each dictionary containing all the information
        specific to one |MIP output variable| required to archive the relevant |output netCDF files|.
    :rtype: List[Dict[str, str]]
    """
    # Retrieve the list of 'output netCDF files' to put in MASS.
    with open(mip_approved_variables_path, 'r') as approved_variable_file:
        mip_approved_variables_raw = approved_variable_file.readlines()

    def process_approved_var_str(pattern, var_str):
        match = pattern.search(var_str)
        _check_variable_match(match, var_str, pattern)

        output_dir = None
        out_var_name = [data for data in output_dir.split(os.path.sep) if data is not ''][-1]
        variable_dict = {'mip_table_id': match.group('mip_table_id'),
                         'variable_id': match.group('variable_id'),
                         'output_dir': output_dir,
                         'out_var_name': out_var_name,
                         }
        return variable_dict

    variable_pattern = re.compile(APPROVED_VARS_VARIABLE_REGEX)
    filter_func = functools.partial(process_approved_var_str, variable_pattern)
    mip_approved_variables = [filter_func(variable) for variable in mip_approved_variables_raw]
    return mip_approved_variables


def x_read_approved_vars_from_file__mutmut_17(mip_approved_variables_path: str) -> List[Dict[str, str]]:
    """
    Read in the list of |MIP output variables| that have been approved for publication.

    :param mip_approved_variables_path: The path to the mip approved variables file.
    :type mip_approved_variables_path: str
    :return: A list of dictionaries for each approved variable, each dictionary containing all the information
        specific to one |MIP output variable| required to archive the relevant |output netCDF files|.
    :rtype: List[Dict[str, str]]
    """
    # Retrieve the list of 'output netCDF files' to put in MASS.
    with open(mip_approved_variables_path, 'r') as approved_variable_file:
        mip_approved_variables_raw = approved_variable_file.readlines()

    def process_approved_var_str(pattern, var_str):
        match = pattern.search(var_str)
        _check_variable_match(match, var_str, pattern)

        output_dir = match.group(None)
        out_var_name = [data for data in output_dir.split(os.path.sep) if data is not ''][-1]
        variable_dict = {'mip_table_id': match.group('mip_table_id'),
                         'variable_id': match.group('variable_id'),
                         'output_dir': output_dir,
                         'out_var_name': out_var_name,
                         }
        return variable_dict

    variable_pattern = re.compile(APPROVED_VARS_VARIABLE_REGEX)
    filter_func = functools.partial(process_approved_var_str, variable_pattern)
    mip_approved_variables = [filter_func(variable) for variable in mip_approved_variables_raw]
    return mip_approved_variables


def x_read_approved_vars_from_file__mutmut_18(mip_approved_variables_path: str) -> List[Dict[str, str]]:
    """
    Read in the list of |MIP output variables| that have been approved for publication.

    :param mip_approved_variables_path: The path to the mip approved variables file.
    :type mip_approved_variables_path: str
    :return: A list of dictionaries for each approved variable, each dictionary containing all the information
        specific to one |MIP output variable| required to archive the relevant |output netCDF files|.
    :rtype: List[Dict[str, str]]
    """
    # Retrieve the list of 'output netCDF files' to put in MASS.
    with open(mip_approved_variables_path, 'r') as approved_variable_file:
        mip_approved_variables_raw = approved_variable_file.readlines()

    def process_approved_var_str(pattern, var_str):
        match = pattern.search(var_str)
        _check_variable_match(match, var_str, pattern)

        output_dir = match.group('XXoutdirXX')
        out_var_name = [data for data in output_dir.split(os.path.sep) if data is not ''][-1]
        variable_dict = {'mip_table_id': match.group('mip_table_id'),
                         'variable_id': match.group('variable_id'),
                         'output_dir': output_dir,
                         'out_var_name': out_var_name,
                         }
        return variable_dict

    variable_pattern = re.compile(APPROVED_VARS_VARIABLE_REGEX)
    filter_func = functools.partial(process_approved_var_str, variable_pattern)
    mip_approved_variables = [filter_func(variable) for variable in mip_approved_variables_raw]
    return mip_approved_variables


def x_read_approved_vars_from_file__mutmut_19(mip_approved_variables_path: str) -> List[Dict[str, str]]:
    """
    Read in the list of |MIP output variables| that have been approved for publication.

    :param mip_approved_variables_path: The path to the mip approved variables file.
    :type mip_approved_variables_path: str
    :return: A list of dictionaries for each approved variable, each dictionary containing all the information
        specific to one |MIP output variable| required to archive the relevant |output netCDF files|.
    :rtype: List[Dict[str, str]]
    """
    # Retrieve the list of 'output netCDF files' to put in MASS.
    with open(mip_approved_variables_path, 'r') as approved_variable_file:
        mip_approved_variables_raw = approved_variable_file.readlines()

    def process_approved_var_str(pattern, var_str):
        match = pattern.search(var_str)
        _check_variable_match(match, var_str, pattern)

        output_dir = match.group('OUTDIR')
        out_var_name = [data for data in output_dir.split(os.path.sep) if data is not ''][-1]
        variable_dict = {'mip_table_id': match.group('mip_table_id'),
                         'variable_id': match.group('variable_id'),
                         'output_dir': output_dir,
                         'out_var_name': out_var_name,
                         }
        return variable_dict

    variable_pattern = re.compile(APPROVED_VARS_VARIABLE_REGEX)
    filter_func = functools.partial(process_approved_var_str, variable_pattern)
    mip_approved_variables = [filter_func(variable) for variable in mip_approved_variables_raw]
    return mip_approved_variables


def x_read_approved_vars_from_file__mutmut_20(mip_approved_variables_path: str) -> List[Dict[str, str]]:
    """
    Read in the list of |MIP output variables| that have been approved for publication.

    :param mip_approved_variables_path: The path to the mip approved variables file.
    :type mip_approved_variables_path: str
    :return: A list of dictionaries for each approved variable, each dictionary containing all the information
        specific to one |MIP output variable| required to archive the relevant |output netCDF files|.
    :rtype: List[Dict[str, str]]
    """
    # Retrieve the list of 'output netCDF files' to put in MASS.
    with open(mip_approved_variables_path, 'r') as approved_variable_file:
        mip_approved_variables_raw = approved_variable_file.readlines()

    def process_approved_var_str(pattern, var_str):
        match = pattern.search(var_str)
        _check_variable_match(match, var_str, pattern)

        output_dir = match.group('outdir')
        out_var_name = None
        variable_dict = {'mip_table_id': match.group('mip_table_id'),
                         'variable_id': match.group('variable_id'),
                         'output_dir': output_dir,
                         'out_var_name': out_var_name,
                         }
        return variable_dict

    variable_pattern = re.compile(APPROVED_VARS_VARIABLE_REGEX)
    filter_func = functools.partial(process_approved_var_str, variable_pattern)
    mip_approved_variables = [filter_func(variable) for variable in mip_approved_variables_raw]
    return mip_approved_variables


def x_read_approved_vars_from_file__mutmut_21(mip_approved_variables_path: str) -> List[Dict[str, str]]:
    """
    Read in the list of |MIP output variables| that have been approved for publication.

    :param mip_approved_variables_path: The path to the mip approved variables file.
    :type mip_approved_variables_path: str
    :return: A list of dictionaries for each approved variable, each dictionary containing all the information
        specific to one |MIP output variable| required to archive the relevant |output netCDF files|.
    :rtype: List[Dict[str, str]]
    """
    # Retrieve the list of 'output netCDF files' to put in MASS.
    with open(mip_approved_variables_path, 'r') as approved_variable_file:
        mip_approved_variables_raw = approved_variable_file.readlines()

    def process_approved_var_str(pattern, var_str):
        match = pattern.search(var_str)
        _check_variable_match(match, var_str, pattern)

        output_dir = match.group('outdir')
        out_var_name = [data for data in output_dir.split(None) if data is not ''][-1]
        variable_dict = {'mip_table_id': match.group('mip_table_id'),
                         'variable_id': match.group('variable_id'),
                         'output_dir': output_dir,
                         'out_var_name': out_var_name,
                         }
        return variable_dict

    variable_pattern = re.compile(APPROVED_VARS_VARIABLE_REGEX)
    filter_func = functools.partial(process_approved_var_str, variable_pattern)
    mip_approved_variables = [filter_func(variable) for variable in mip_approved_variables_raw]
    return mip_approved_variables


def x_read_approved_vars_from_file__mutmut_22(mip_approved_variables_path: str) -> List[Dict[str, str]]:
    """
    Read in the list of |MIP output variables| that have been approved for publication.

    :param mip_approved_variables_path: The path to the mip approved variables file.
    :type mip_approved_variables_path: str
    :return: A list of dictionaries for each approved variable, each dictionary containing all the information
        specific to one |MIP output variable| required to archive the relevant |output netCDF files|.
    :rtype: List[Dict[str, str]]
    """
    # Retrieve the list of 'output netCDF files' to put in MASS.
    with open(mip_approved_variables_path, 'r') as approved_variable_file:
        mip_approved_variables_raw = approved_variable_file.readlines()

    def process_approved_var_str(pattern, var_str):
        match = pattern.search(var_str)
        _check_variable_match(match, var_str, pattern)

        output_dir = match.group('outdir')
        out_var_name = [data for data in output_dir.split(os.path.sep) if data is ''][-1]
        variable_dict = {'mip_table_id': match.group('mip_table_id'),
                         'variable_id': match.group('variable_id'),
                         'output_dir': output_dir,
                         'out_var_name': out_var_name,
                         }
        return variable_dict

    variable_pattern = re.compile(APPROVED_VARS_VARIABLE_REGEX)
    filter_func = functools.partial(process_approved_var_str, variable_pattern)
    mip_approved_variables = [filter_func(variable) for variable in mip_approved_variables_raw]
    return mip_approved_variables


def x_read_approved_vars_from_file__mutmut_23(mip_approved_variables_path: str) -> List[Dict[str, str]]:
    """
    Read in the list of |MIP output variables| that have been approved for publication.

    :param mip_approved_variables_path: The path to the mip approved variables file.
    :type mip_approved_variables_path: str
    :return: A list of dictionaries for each approved variable, each dictionary containing all the information
        specific to one |MIP output variable| required to archive the relevant |output netCDF files|.
    :rtype: List[Dict[str, str]]
    """
    # Retrieve the list of 'output netCDF files' to put in MASS.
    with open(mip_approved_variables_path, 'r') as approved_variable_file:
        mip_approved_variables_raw = approved_variable_file.readlines()

    def process_approved_var_str(pattern, var_str):
        match = pattern.search(var_str)
        _check_variable_match(match, var_str, pattern)

        output_dir = match.group('outdir')
        out_var_name = [data for data in output_dir.split(os.path.sep) if data is not 'XXXX'][-1]
        variable_dict = {'mip_table_id': match.group('mip_table_id'),
                         'variable_id': match.group('variable_id'),
                         'output_dir': output_dir,
                         'out_var_name': out_var_name,
                         }
        return variable_dict

    variable_pattern = re.compile(APPROVED_VARS_VARIABLE_REGEX)
    filter_func = functools.partial(process_approved_var_str, variable_pattern)
    mip_approved_variables = [filter_func(variable) for variable in mip_approved_variables_raw]
    return mip_approved_variables


def x_read_approved_vars_from_file__mutmut_24(mip_approved_variables_path: str) -> List[Dict[str, str]]:
    """
    Read in the list of |MIP output variables| that have been approved for publication.

    :param mip_approved_variables_path: The path to the mip approved variables file.
    :type mip_approved_variables_path: str
    :return: A list of dictionaries for each approved variable, each dictionary containing all the information
        specific to one |MIP output variable| required to archive the relevant |output netCDF files|.
    :rtype: List[Dict[str, str]]
    """
    # Retrieve the list of 'output netCDF files' to put in MASS.
    with open(mip_approved_variables_path, 'r') as approved_variable_file:
        mip_approved_variables_raw = approved_variable_file.readlines()

    def process_approved_var_str(pattern, var_str):
        match = pattern.search(var_str)
        _check_variable_match(match, var_str, pattern)

        output_dir = match.group('outdir')
        out_var_name = [data for data in output_dir.split(os.path.sep) if data is not ''][+1]
        variable_dict = {'mip_table_id': match.group('mip_table_id'),
                         'variable_id': match.group('variable_id'),
                         'output_dir': output_dir,
                         'out_var_name': out_var_name,
                         }
        return variable_dict

    variable_pattern = re.compile(APPROVED_VARS_VARIABLE_REGEX)
    filter_func = functools.partial(process_approved_var_str, variable_pattern)
    mip_approved_variables = [filter_func(variable) for variable in mip_approved_variables_raw]
    return mip_approved_variables


def x_read_approved_vars_from_file__mutmut_25(mip_approved_variables_path: str) -> List[Dict[str, str]]:
    """
    Read in the list of |MIP output variables| that have been approved for publication.

    :param mip_approved_variables_path: The path to the mip approved variables file.
    :type mip_approved_variables_path: str
    :return: A list of dictionaries for each approved variable, each dictionary containing all the information
        specific to one |MIP output variable| required to archive the relevant |output netCDF files|.
    :rtype: List[Dict[str, str]]
    """
    # Retrieve the list of 'output netCDF files' to put in MASS.
    with open(mip_approved_variables_path, 'r') as approved_variable_file:
        mip_approved_variables_raw = approved_variable_file.readlines()

    def process_approved_var_str(pattern, var_str):
        match = pattern.search(var_str)
        _check_variable_match(match, var_str, pattern)

        output_dir = match.group('outdir')
        out_var_name = [data for data in output_dir.split(os.path.sep) if data is not ''][-2]
        variable_dict = {'mip_table_id': match.group('mip_table_id'),
                         'variable_id': match.group('variable_id'),
                         'output_dir': output_dir,
                         'out_var_name': out_var_name,
                         }
        return variable_dict

    variable_pattern = re.compile(APPROVED_VARS_VARIABLE_REGEX)
    filter_func = functools.partial(process_approved_var_str, variable_pattern)
    mip_approved_variables = [filter_func(variable) for variable in mip_approved_variables_raw]
    return mip_approved_variables


def x_read_approved_vars_from_file__mutmut_26(mip_approved_variables_path: str) -> List[Dict[str, str]]:
    """
    Read in the list of |MIP output variables| that have been approved for publication.

    :param mip_approved_variables_path: The path to the mip approved variables file.
    :type mip_approved_variables_path: str
    :return: A list of dictionaries for each approved variable, each dictionary containing all the information
        specific to one |MIP output variable| required to archive the relevant |output netCDF files|.
    :rtype: List[Dict[str, str]]
    """
    # Retrieve the list of 'output netCDF files' to put in MASS.
    with open(mip_approved_variables_path, 'r') as approved_variable_file:
        mip_approved_variables_raw = approved_variable_file.readlines()

    def process_approved_var_str(pattern, var_str):
        match = pattern.search(var_str)
        _check_variable_match(match, var_str, pattern)

        output_dir = match.group('outdir')
        out_var_name = [data for data in output_dir.split(os.path.sep) if data is not ''][-1]
        variable_dict = None
        return variable_dict

    variable_pattern = re.compile(APPROVED_VARS_VARIABLE_REGEX)
    filter_func = functools.partial(process_approved_var_str, variable_pattern)
    mip_approved_variables = [filter_func(variable) for variable in mip_approved_variables_raw]
    return mip_approved_variables


def x_read_approved_vars_from_file__mutmut_27(mip_approved_variables_path: str) -> List[Dict[str, str]]:
    """
    Read in the list of |MIP output variables| that have been approved for publication.

    :param mip_approved_variables_path: The path to the mip approved variables file.
    :type mip_approved_variables_path: str
    :return: A list of dictionaries for each approved variable, each dictionary containing all the information
        specific to one |MIP output variable| required to archive the relevant |output netCDF files|.
    :rtype: List[Dict[str, str]]
    """
    # Retrieve the list of 'output netCDF files' to put in MASS.
    with open(mip_approved_variables_path, 'r') as approved_variable_file:
        mip_approved_variables_raw = approved_variable_file.readlines()

    def process_approved_var_str(pattern, var_str):
        match = pattern.search(var_str)
        _check_variable_match(match, var_str, pattern)

        output_dir = match.group('outdir')
        out_var_name = [data for data in output_dir.split(os.path.sep) if data is not ''][-1]
        variable_dict = {'XXmip_table_idXX': match.group('mip_table_id'),
                         'variable_id': match.group('variable_id'),
                         'output_dir': output_dir,
                         'out_var_name': out_var_name,
                         }
        return variable_dict

    variable_pattern = re.compile(APPROVED_VARS_VARIABLE_REGEX)
    filter_func = functools.partial(process_approved_var_str, variable_pattern)
    mip_approved_variables = [filter_func(variable) for variable in mip_approved_variables_raw]
    return mip_approved_variables


def x_read_approved_vars_from_file__mutmut_28(mip_approved_variables_path: str) -> List[Dict[str, str]]:
    """
    Read in the list of |MIP output variables| that have been approved for publication.

    :param mip_approved_variables_path: The path to the mip approved variables file.
    :type mip_approved_variables_path: str
    :return: A list of dictionaries for each approved variable, each dictionary containing all the information
        specific to one |MIP output variable| required to archive the relevant |output netCDF files|.
    :rtype: List[Dict[str, str]]
    """
    # Retrieve the list of 'output netCDF files' to put in MASS.
    with open(mip_approved_variables_path, 'r') as approved_variable_file:
        mip_approved_variables_raw = approved_variable_file.readlines()

    def process_approved_var_str(pattern, var_str):
        match = pattern.search(var_str)
        _check_variable_match(match, var_str, pattern)

        output_dir = match.group('outdir')
        out_var_name = [data for data in output_dir.split(os.path.sep) if data is not ''][-1]
        variable_dict = {'MIP_TABLE_ID': match.group('mip_table_id'),
                         'variable_id': match.group('variable_id'),
                         'output_dir': output_dir,
                         'out_var_name': out_var_name,
                         }
        return variable_dict

    variable_pattern = re.compile(APPROVED_VARS_VARIABLE_REGEX)
    filter_func = functools.partial(process_approved_var_str, variable_pattern)
    mip_approved_variables = [filter_func(variable) for variable in mip_approved_variables_raw]
    return mip_approved_variables


def x_read_approved_vars_from_file__mutmut_29(mip_approved_variables_path: str) -> List[Dict[str, str]]:
    """
    Read in the list of |MIP output variables| that have been approved for publication.

    :param mip_approved_variables_path: The path to the mip approved variables file.
    :type mip_approved_variables_path: str
    :return: A list of dictionaries for each approved variable, each dictionary containing all the information
        specific to one |MIP output variable| required to archive the relevant |output netCDF files|.
    :rtype: List[Dict[str, str]]
    """
    # Retrieve the list of 'output netCDF files' to put in MASS.
    with open(mip_approved_variables_path, 'r') as approved_variable_file:
        mip_approved_variables_raw = approved_variable_file.readlines()

    def process_approved_var_str(pattern, var_str):
        match = pattern.search(var_str)
        _check_variable_match(match, var_str, pattern)

        output_dir = match.group('outdir')
        out_var_name = [data for data in output_dir.split(os.path.sep) if data is not ''][-1]
        variable_dict = {'mip_table_id': match.group(None),
                         'variable_id': match.group('variable_id'),
                         'output_dir': output_dir,
                         'out_var_name': out_var_name,
                         }
        return variable_dict

    variable_pattern = re.compile(APPROVED_VARS_VARIABLE_REGEX)
    filter_func = functools.partial(process_approved_var_str, variable_pattern)
    mip_approved_variables = [filter_func(variable) for variable in mip_approved_variables_raw]
    return mip_approved_variables


def x_read_approved_vars_from_file__mutmut_30(mip_approved_variables_path: str) -> List[Dict[str, str]]:
    """
    Read in the list of |MIP output variables| that have been approved for publication.

    :param mip_approved_variables_path: The path to the mip approved variables file.
    :type mip_approved_variables_path: str
    :return: A list of dictionaries for each approved variable, each dictionary containing all the information
        specific to one |MIP output variable| required to archive the relevant |output netCDF files|.
    :rtype: List[Dict[str, str]]
    """
    # Retrieve the list of 'output netCDF files' to put in MASS.
    with open(mip_approved_variables_path, 'r') as approved_variable_file:
        mip_approved_variables_raw = approved_variable_file.readlines()

    def process_approved_var_str(pattern, var_str):
        match = pattern.search(var_str)
        _check_variable_match(match, var_str, pattern)

        output_dir = match.group('outdir')
        out_var_name = [data for data in output_dir.split(os.path.sep) if data is not ''][-1]
        variable_dict = {'mip_table_id': match.group('XXmip_table_idXX'),
                         'variable_id': match.group('variable_id'),
                         'output_dir': output_dir,
                         'out_var_name': out_var_name,
                         }
        return variable_dict

    variable_pattern = re.compile(APPROVED_VARS_VARIABLE_REGEX)
    filter_func = functools.partial(process_approved_var_str, variable_pattern)
    mip_approved_variables = [filter_func(variable) for variable in mip_approved_variables_raw]
    return mip_approved_variables


def x_read_approved_vars_from_file__mutmut_31(mip_approved_variables_path: str) -> List[Dict[str, str]]:
    """
    Read in the list of |MIP output variables| that have been approved for publication.

    :param mip_approved_variables_path: The path to the mip approved variables file.
    :type mip_approved_variables_path: str
    :return: A list of dictionaries for each approved variable, each dictionary containing all the information
        specific to one |MIP output variable| required to archive the relevant |output netCDF files|.
    :rtype: List[Dict[str, str]]
    """
    # Retrieve the list of 'output netCDF files' to put in MASS.
    with open(mip_approved_variables_path, 'r') as approved_variable_file:
        mip_approved_variables_raw = approved_variable_file.readlines()

    def process_approved_var_str(pattern, var_str):
        match = pattern.search(var_str)
        _check_variable_match(match, var_str, pattern)

        output_dir = match.group('outdir')
        out_var_name = [data for data in output_dir.split(os.path.sep) if data is not ''][-1]
        variable_dict = {'mip_table_id': match.group('MIP_TABLE_ID'),
                         'variable_id': match.group('variable_id'),
                         'output_dir': output_dir,
                         'out_var_name': out_var_name,
                         }
        return variable_dict

    variable_pattern = re.compile(APPROVED_VARS_VARIABLE_REGEX)
    filter_func = functools.partial(process_approved_var_str, variable_pattern)
    mip_approved_variables = [filter_func(variable) for variable in mip_approved_variables_raw]
    return mip_approved_variables


def x_read_approved_vars_from_file__mutmut_32(mip_approved_variables_path: str) -> List[Dict[str, str]]:
    """
    Read in the list of |MIP output variables| that have been approved for publication.

    :param mip_approved_variables_path: The path to the mip approved variables file.
    :type mip_approved_variables_path: str
    :return: A list of dictionaries for each approved variable, each dictionary containing all the information
        specific to one |MIP output variable| required to archive the relevant |output netCDF files|.
    :rtype: List[Dict[str, str]]
    """
    # Retrieve the list of 'output netCDF files' to put in MASS.
    with open(mip_approved_variables_path, 'r') as approved_variable_file:
        mip_approved_variables_raw = approved_variable_file.readlines()

    def process_approved_var_str(pattern, var_str):
        match = pattern.search(var_str)
        _check_variable_match(match, var_str, pattern)

        output_dir = match.group('outdir')
        out_var_name = [data for data in output_dir.split(os.path.sep) if data is not ''][-1]
        variable_dict = {'mip_table_id': match.group('mip_table_id'),
                         'XXvariable_idXX': match.group('variable_id'),
                         'output_dir': output_dir,
                         'out_var_name': out_var_name,
                         }
        return variable_dict

    variable_pattern = re.compile(APPROVED_VARS_VARIABLE_REGEX)
    filter_func = functools.partial(process_approved_var_str, variable_pattern)
    mip_approved_variables = [filter_func(variable) for variable in mip_approved_variables_raw]
    return mip_approved_variables


def x_read_approved_vars_from_file__mutmut_33(mip_approved_variables_path: str) -> List[Dict[str, str]]:
    """
    Read in the list of |MIP output variables| that have been approved for publication.

    :param mip_approved_variables_path: The path to the mip approved variables file.
    :type mip_approved_variables_path: str
    :return: A list of dictionaries for each approved variable, each dictionary containing all the information
        specific to one |MIP output variable| required to archive the relevant |output netCDF files|.
    :rtype: List[Dict[str, str]]
    """
    # Retrieve the list of 'output netCDF files' to put in MASS.
    with open(mip_approved_variables_path, 'r') as approved_variable_file:
        mip_approved_variables_raw = approved_variable_file.readlines()

    def process_approved_var_str(pattern, var_str):
        match = pattern.search(var_str)
        _check_variable_match(match, var_str, pattern)

        output_dir = match.group('outdir')
        out_var_name = [data for data in output_dir.split(os.path.sep) if data is not ''][-1]
        variable_dict = {'mip_table_id': match.group('mip_table_id'),
                         'VARIABLE_ID': match.group('variable_id'),
                         'output_dir': output_dir,
                         'out_var_name': out_var_name,
                         }
        return variable_dict

    variable_pattern = re.compile(APPROVED_VARS_VARIABLE_REGEX)
    filter_func = functools.partial(process_approved_var_str, variable_pattern)
    mip_approved_variables = [filter_func(variable) for variable in mip_approved_variables_raw]
    return mip_approved_variables


def x_read_approved_vars_from_file__mutmut_34(mip_approved_variables_path: str) -> List[Dict[str, str]]:
    """
    Read in the list of |MIP output variables| that have been approved for publication.

    :param mip_approved_variables_path: The path to the mip approved variables file.
    :type mip_approved_variables_path: str
    :return: A list of dictionaries for each approved variable, each dictionary containing all the information
        specific to one |MIP output variable| required to archive the relevant |output netCDF files|.
    :rtype: List[Dict[str, str]]
    """
    # Retrieve the list of 'output netCDF files' to put in MASS.
    with open(mip_approved_variables_path, 'r') as approved_variable_file:
        mip_approved_variables_raw = approved_variable_file.readlines()

    def process_approved_var_str(pattern, var_str):
        match = pattern.search(var_str)
        _check_variable_match(match, var_str, pattern)

        output_dir = match.group('outdir')
        out_var_name = [data for data in output_dir.split(os.path.sep) if data is not ''][-1]
        variable_dict = {'mip_table_id': match.group('mip_table_id'),
                         'variable_id': match.group(None),
                         'output_dir': output_dir,
                         'out_var_name': out_var_name,
                         }
        return variable_dict

    variable_pattern = re.compile(APPROVED_VARS_VARIABLE_REGEX)
    filter_func = functools.partial(process_approved_var_str, variable_pattern)
    mip_approved_variables = [filter_func(variable) for variable in mip_approved_variables_raw]
    return mip_approved_variables


def x_read_approved_vars_from_file__mutmut_35(mip_approved_variables_path: str) -> List[Dict[str, str]]:
    """
    Read in the list of |MIP output variables| that have been approved for publication.

    :param mip_approved_variables_path: The path to the mip approved variables file.
    :type mip_approved_variables_path: str
    :return: A list of dictionaries for each approved variable, each dictionary containing all the information
        specific to one |MIP output variable| required to archive the relevant |output netCDF files|.
    :rtype: List[Dict[str, str]]
    """
    # Retrieve the list of 'output netCDF files' to put in MASS.
    with open(mip_approved_variables_path, 'r') as approved_variable_file:
        mip_approved_variables_raw = approved_variable_file.readlines()

    def process_approved_var_str(pattern, var_str):
        match = pattern.search(var_str)
        _check_variable_match(match, var_str, pattern)

        output_dir = match.group('outdir')
        out_var_name = [data for data in output_dir.split(os.path.sep) if data is not ''][-1]
        variable_dict = {'mip_table_id': match.group('mip_table_id'),
                         'variable_id': match.group('XXvariable_idXX'),
                         'output_dir': output_dir,
                         'out_var_name': out_var_name,
                         }
        return variable_dict

    variable_pattern = re.compile(APPROVED_VARS_VARIABLE_REGEX)
    filter_func = functools.partial(process_approved_var_str, variable_pattern)
    mip_approved_variables = [filter_func(variable) for variable in mip_approved_variables_raw]
    return mip_approved_variables


def x_read_approved_vars_from_file__mutmut_36(mip_approved_variables_path: str) -> List[Dict[str, str]]:
    """
    Read in the list of |MIP output variables| that have been approved for publication.

    :param mip_approved_variables_path: The path to the mip approved variables file.
    :type mip_approved_variables_path: str
    :return: A list of dictionaries for each approved variable, each dictionary containing all the information
        specific to one |MIP output variable| required to archive the relevant |output netCDF files|.
    :rtype: List[Dict[str, str]]
    """
    # Retrieve the list of 'output netCDF files' to put in MASS.
    with open(mip_approved_variables_path, 'r') as approved_variable_file:
        mip_approved_variables_raw = approved_variable_file.readlines()

    def process_approved_var_str(pattern, var_str):
        match = pattern.search(var_str)
        _check_variable_match(match, var_str, pattern)

        output_dir = match.group('outdir')
        out_var_name = [data for data in output_dir.split(os.path.sep) if data is not ''][-1]
        variable_dict = {'mip_table_id': match.group('mip_table_id'),
                         'variable_id': match.group('VARIABLE_ID'),
                         'output_dir': output_dir,
                         'out_var_name': out_var_name,
                         }
        return variable_dict

    variable_pattern = re.compile(APPROVED_VARS_VARIABLE_REGEX)
    filter_func = functools.partial(process_approved_var_str, variable_pattern)
    mip_approved_variables = [filter_func(variable) for variable in mip_approved_variables_raw]
    return mip_approved_variables


def x_read_approved_vars_from_file__mutmut_37(mip_approved_variables_path: str) -> List[Dict[str, str]]:
    """
    Read in the list of |MIP output variables| that have been approved for publication.

    :param mip_approved_variables_path: The path to the mip approved variables file.
    :type mip_approved_variables_path: str
    :return: A list of dictionaries for each approved variable, each dictionary containing all the information
        specific to one |MIP output variable| required to archive the relevant |output netCDF files|.
    :rtype: List[Dict[str, str]]
    """
    # Retrieve the list of 'output netCDF files' to put in MASS.
    with open(mip_approved_variables_path, 'r') as approved_variable_file:
        mip_approved_variables_raw = approved_variable_file.readlines()

    def process_approved_var_str(pattern, var_str):
        match = pattern.search(var_str)
        _check_variable_match(match, var_str, pattern)

        output_dir = match.group('outdir')
        out_var_name = [data for data in output_dir.split(os.path.sep) if data is not ''][-1]
        variable_dict = {'mip_table_id': match.group('mip_table_id'),
                         'variable_id': match.group('variable_id'),
                         'XXoutput_dirXX': output_dir,
                         'out_var_name': out_var_name,
                         }
        return variable_dict

    variable_pattern = re.compile(APPROVED_VARS_VARIABLE_REGEX)
    filter_func = functools.partial(process_approved_var_str, variable_pattern)
    mip_approved_variables = [filter_func(variable) for variable in mip_approved_variables_raw]
    return mip_approved_variables


def x_read_approved_vars_from_file__mutmut_38(mip_approved_variables_path: str) -> List[Dict[str, str]]:
    """
    Read in the list of |MIP output variables| that have been approved for publication.

    :param mip_approved_variables_path: The path to the mip approved variables file.
    :type mip_approved_variables_path: str
    :return: A list of dictionaries for each approved variable, each dictionary containing all the information
        specific to one |MIP output variable| required to archive the relevant |output netCDF files|.
    :rtype: List[Dict[str, str]]
    """
    # Retrieve the list of 'output netCDF files' to put in MASS.
    with open(mip_approved_variables_path, 'r') as approved_variable_file:
        mip_approved_variables_raw = approved_variable_file.readlines()

    def process_approved_var_str(pattern, var_str):
        match = pattern.search(var_str)
        _check_variable_match(match, var_str, pattern)

        output_dir = match.group('outdir')
        out_var_name = [data for data in output_dir.split(os.path.sep) if data is not ''][-1]
        variable_dict = {'mip_table_id': match.group('mip_table_id'),
                         'variable_id': match.group('variable_id'),
                         'OUTPUT_DIR': output_dir,
                         'out_var_name': out_var_name,
                         }
        return variable_dict

    variable_pattern = re.compile(APPROVED_VARS_VARIABLE_REGEX)
    filter_func = functools.partial(process_approved_var_str, variable_pattern)
    mip_approved_variables = [filter_func(variable) for variable in mip_approved_variables_raw]
    return mip_approved_variables


def x_read_approved_vars_from_file__mutmut_39(mip_approved_variables_path: str) -> List[Dict[str, str]]:
    """
    Read in the list of |MIP output variables| that have been approved for publication.

    :param mip_approved_variables_path: The path to the mip approved variables file.
    :type mip_approved_variables_path: str
    :return: A list of dictionaries for each approved variable, each dictionary containing all the information
        specific to one |MIP output variable| required to archive the relevant |output netCDF files|.
    :rtype: List[Dict[str, str]]
    """
    # Retrieve the list of 'output netCDF files' to put in MASS.
    with open(mip_approved_variables_path, 'r') as approved_variable_file:
        mip_approved_variables_raw = approved_variable_file.readlines()

    def process_approved_var_str(pattern, var_str):
        match = pattern.search(var_str)
        _check_variable_match(match, var_str, pattern)

        output_dir = match.group('outdir')
        out_var_name = [data for data in output_dir.split(os.path.sep) if data is not ''][-1]
        variable_dict = {'mip_table_id': match.group('mip_table_id'),
                         'variable_id': match.group('variable_id'),
                         'output_dir': output_dir,
                         'XXout_var_nameXX': out_var_name,
                         }
        return variable_dict

    variable_pattern = re.compile(APPROVED_VARS_VARIABLE_REGEX)
    filter_func = functools.partial(process_approved_var_str, variable_pattern)
    mip_approved_variables = [filter_func(variable) for variable in mip_approved_variables_raw]
    return mip_approved_variables


def x_read_approved_vars_from_file__mutmut_40(mip_approved_variables_path: str) -> List[Dict[str, str]]:
    """
    Read in the list of |MIP output variables| that have been approved for publication.

    :param mip_approved_variables_path: The path to the mip approved variables file.
    :type mip_approved_variables_path: str
    :return: A list of dictionaries for each approved variable, each dictionary containing all the information
        specific to one |MIP output variable| required to archive the relevant |output netCDF files|.
    :rtype: List[Dict[str, str]]
    """
    # Retrieve the list of 'output netCDF files' to put in MASS.
    with open(mip_approved_variables_path, 'r') as approved_variable_file:
        mip_approved_variables_raw = approved_variable_file.readlines()

    def process_approved_var_str(pattern, var_str):
        match = pattern.search(var_str)
        _check_variable_match(match, var_str, pattern)

        output_dir = match.group('outdir')
        out_var_name = [data for data in output_dir.split(os.path.sep) if data is not ''][-1]
        variable_dict = {'mip_table_id': match.group('mip_table_id'),
                         'variable_id': match.group('variable_id'),
                         'output_dir': output_dir,
                         'OUT_VAR_NAME': out_var_name,
                         }
        return variable_dict

    variable_pattern = re.compile(APPROVED_VARS_VARIABLE_REGEX)
    filter_func = functools.partial(process_approved_var_str, variable_pattern)
    mip_approved_variables = [filter_func(variable) for variable in mip_approved_variables_raw]
    return mip_approved_variables


def x_read_approved_vars_from_file__mutmut_41(mip_approved_variables_path: str) -> List[Dict[str, str]]:
    """
    Read in the list of |MIP output variables| that have been approved for publication.

    :param mip_approved_variables_path: The path to the mip approved variables file.
    :type mip_approved_variables_path: str
    :return: A list of dictionaries for each approved variable, each dictionary containing all the information
        specific to one |MIP output variable| required to archive the relevant |output netCDF files|.
    :rtype: List[Dict[str, str]]
    """
    # Retrieve the list of 'output netCDF files' to put in MASS.
    with open(mip_approved_variables_path, 'r') as approved_variable_file:
        mip_approved_variables_raw = approved_variable_file.readlines()

    def process_approved_var_str(pattern, var_str):
        match = pattern.search(var_str)
        _check_variable_match(match, var_str, pattern)

        output_dir = match.group('outdir')
        out_var_name = [data for data in output_dir.split(os.path.sep) if data is not ''][-1]
        variable_dict = {'mip_table_id': match.group('mip_table_id'),
                         'variable_id': match.group('variable_id'),
                         'output_dir': output_dir,
                         'out_var_name': out_var_name,
                         }
        return variable_dict

    variable_pattern = None
    filter_func = functools.partial(process_approved_var_str, variable_pattern)
    mip_approved_variables = [filter_func(variable) for variable in mip_approved_variables_raw]
    return mip_approved_variables


def x_read_approved_vars_from_file__mutmut_42(mip_approved_variables_path: str) -> List[Dict[str, str]]:
    """
    Read in the list of |MIP output variables| that have been approved for publication.

    :param mip_approved_variables_path: The path to the mip approved variables file.
    :type mip_approved_variables_path: str
    :return: A list of dictionaries for each approved variable, each dictionary containing all the information
        specific to one |MIP output variable| required to archive the relevant |output netCDF files|.
    :rtype: List[Dict[str, str]]
    """
    # Retrieve the list of 'output netCDF files' to put in MASS.
    with open(mip_approved_variables_path, 'r') as approved_variable_file:
        mip_approved_variables_raw = approved_variable_file.readlines()

    def process_approved_var_str(pattern, var_str):
        match = pattern.search(var_str)
        _check_variable_match(match, var_str, pattern)

        output_dir = match.group('outdir')
        out_var_name = [data for data in output_dir.split(os.path.sep) if data is not ''][-1]
        variable_dict = {'mip_table_id': match.group('mip_table_id'),
                         'variable_id': match.group('variable_id'),
                         'output_dir': output_dir,
                         'out_var_name': out_var_name,
                         }
        return variable_dict

    variable_pattern = re.compile(None)
    filter_func = functools.partial(process_approved_var_str, variable_pattern)
    mip_approved_variables = [filter_func(variable) for variable in mip_approved_variables_raw]
    return mip_approved_variables


def x_read_approved_vars_from_file__mutmut_43(mip_approved_variables_path: str) -> List[Dict[str, str]]:
    """
    Read in the list of |MIP output variables| that have been approved for publication.

    :param mip_approved_variables_path: The path to the mip approved variables file.
    :type mip_approved_variables_path: str
    :return: A list of dictionaries for each approved variable, each dictionary containing all the information
        specific to one |MIP output variable| required to archive the relevant |output netCDF files|.
    :rtype: List[Dict[str, str]]
    """
    # Retrieve the list of 'output netCDF files' to put in MASS.
    with open(mip_approved_variables_path, 'r') as approved_variable_file:
        mip_approved_variables_raw = approved_variable_file.readlines()

    def process_approved_var_str(pattern, var_str):
        match = pattern.search(var_str)
        _check_variable_match(match, var_str, pattern)

        output_dir = match.group('outdir')
        out_var_name = [data for data in output_dir.split(os.path.sep) if data is not ''][-1]
        variable_dict = {'mip_table_id': match.group('mip_table_id'),
                         'variable_id': match.group('variable_id'),
                         'output_dir': output_dir,
                         'out_var_name': out_var_name,
                         }
        return variable_dict

    variable_pattern = re.compile(APPROVED_VARS_VARIABLE_REGEX)
    filter_func = None
    mip_approved_variables = [filter_func(variable) for variable in mip_approved_variables_raw]
    return mip_approved_variables


def x_read_approved_vars_from_file__mutmut_44(mip_approved_variables_path: str) -> List[Dict[str, str]]:
    """
    Read in the list of |MIP output variables| that have been approved for publication.

    :param mip_approved_variables_path: The path to the mip approved variables file.
    :type mip_approved_variables_path: str
    :return: A list of dictionaries for each approved variable, each dictionary containing all the information
        specific to one |MIP output variable| required to archive the relevant |output netCDF files|.
    :rtype: List[Dict[str, str]]
    """
    # Retrieve the list of 'output netCDF files' to put in MASS.
    with open(mip_approved_variables_path, 'r') as approved_variable_file:
        mip_approved_variables_raw = approved_variable_file.readlines()

    def process_approved_var_str(pattern, var_str):
        match = pattern.search(var_str)
        _check_variable_match(match, var_str, pattern)

        output_dir = match.group('outdir')
        out_var_name = [data for data in output_dir.split(os.path.sep) if data is not ''][-1]
        variable_dict = {'mip_table_id': match.group('mip_table_id'),
                         'variable_id': match.group('variable_id'),
                         'output_dir': output_dir,
                         'out_var_name': out_var_name,
                         }
        return variable_dict

    variable_pattern = re.compile(APPROVED_VARS_VARIABLE_REGEX)
    filter_func = functools.partial(None, variable_pattern)
    mip_approved_variables = [filter_func(variable) for variable in mip_approved_variables_raw]
    return mip_approved_variables


def x_read_approved_vars_from_file__mutmut_45(mip_approved_variables_path: str) -> List[Dict[str, str]]:
    """
    Read in the list of |MIP output variables| that have been approved for publication.

    :param mip_approved_variables_path: The path to the mip approved variables file.
    :type mip_approved_variables_path: str
    :return: A list of dictionaries for each approved variable, each dictionary containing all the information
        specific to one |MIP output variable| required to archive the relevant |output netCDF files|.
    :rtype: List[Dict[str, str]]
    """
    # Retrieve the list of 'output netCDF files' to put in MASS.
    with open(mip_approved_variables_path, 'r') as approved_variable_file:
        mip_approved_variables_raw = approved_variable_file.readlines()

    def process_approved_var_str(pattern, var_str):
        match = pattern.search(var_str)
        _check_variable_match(match, var_str, pattern)

        output_dir = match.group('outdir')
        out_var_name = [data for data in output_dir.split(os.path.sep) if data is not ''][-1]
        variable_dict = {'mip_table_id': match.group('mip_table_id'),
                         'variable_id': match.group('variable_id'),
                         'output_dir': output_dir,
                         'out_var_name': out_var_name,
                         }
        return variable_dict

    variable_pattern = re.compile(APPROVED_VARS_VARIABLE_REGEX)
    filter_func = functools.partial(process_approved_var_str, None)
    mip_approved_variables = [filter_func(variable) for variable in mip_approved_variables_raw]
    return mip_approved_variables


def x_read_approved_vars_from_file__mutmut_46(mip_approved_variables_path: str) -> List[Dict[str, str]]:
    """
    Read in the list of |MIP output variables| that have been approved for publication.

    :param mip_approved_variables_path: The path to the mip approved variables file.
    :type mip_approved_variables_path: str
    :return: A list of dictionaries for each approved variable, each dictionary containing all the information
        specific to one |MIP output variable| required to archive the relevant |output netCDF files|.
    :rtype: List[Dict[str, str]]
    """
    # Retrieve the list of 'output netCDF files' to put in MASS.
    with open(mip_approved_variables_path, 'r') as approved_variable_file:
        mip_approved_variables_raw = approved_variable_file.readlines()

    def process_approved_var_str(pattern, var_str):
        match = pattern.search(var_str)
        _check_variable_match(match, var_str, pattern)

        output_dir = match.group('outdir')
        out_var_name = [data for data in output_dir.split(os.path.sep) if data is not ''][-1]
        variable_dict = {'mip_table_id': match.group('mip_table_id'),
                         'variable_id': match.group('variable_id'),
                         'output_dir': output_dir,
                         'out_var_name': out_var_name,
                         }
        return variable_dict

    variable_pattern = re.compile(APPROVED_VARS_VARIABLE_REGEX)
    filter_func = functools.partial(variable_pattern)
    mip_approved_variables = [filter_func(variable) for variable in mip_approved_variables_raw]
    return mip_approved_variables


def x_read_approved_vars_from_file__mutmut_47(mip_approved_variables_path: str) -> List[Dict[str, str]]:
    """
    Read in the list of |MIP output variables| that have been approved for publication.

    :param mip_approved_variables_path: The path to the mip approved variables file.
    :type mip_approved_variables_path: str
    :return: A list of dictionaries for each approved variable, each dictionary containing all the information
        specific to one |MIP output variable| required to archive the relevant |output netCDF files|.
    :rtype: List[Dict[str, str]]
    """
    # Retrieve the list of 'output netCDF files' to put in MASS.
    with open(mip_approved_variables_path, 'r') as approved_variable_file:
        mip_approved_variables_raw = approved_variable_file.readlines()

    def process_approved_var_str(pattern, var_str):
        match = pattern.search(var_str)
        _check_variable_match(match, var_str, pattern)

        output_dir = match.group('outdir')
        out_var_name = [data for data in output_dir.split(os.path.sep) if data is not ''][-1]
        variable_dict = {'mip_table_id': match.group('mip_table_id'),
                         'variable_id': match.group('variable_id'),
                         'output_dir': output_dir,
                         'out_var_name': out_var_name,
                         }
        return variable_dict

    variable_pattern = re.compile(APPROVED_VARS_VARIABLE_REGEX)
    filter_func = functools.partial(process_approved_var_str, )
    mip_approved_variables = [filter_func(variable) for variable in mip_approved_variables_raw]
    return mip_approved_variables


def x_read_approved_vars_from_file__mutmut_48(mip_approved_variables_path: str) -> List[Dict[str, str]]:
    """
    Read in the list of |MIP output variables| that have been approved for publication.

    :param mip_approved_variables_path: The path to the mip approved variables file.
    :type mip_approved_variables_path: str
    :return: A list of dictionaries for each approved variable, each dictionary containing all the information
        specific to one |MIP output variable| required to archive the relevant |output netCDF files|.
    :rtype: List[Dict[str, str]]
    """
    # Retrieve the list of 'output netCDF files' to put in MASS.
    with open(mip_approved_variables_path, 'r') as approved_variable_file:
        mip_approved_variables_raw = approved_variable_file.readlines()

    def process_approved_var_str(pattern, var_str):
        match = pattern.search(var_str)
        _check_variable_match(match, var_str, pattern)

        output_dir = match.group('outdir')
        out_var_name = [data for data in output_dir.split(os.path.sep) if data is not ''][-1]
        variable_dict = {'mip_table_id': match.group('mip_table_id'),
                         'variable_id': match.group('variable_id'),
                         'output_dir': output_dir,
                         'out_var_name': out_var_name,
                         }
        return variable_dict

    variable_pattern = re.compile(APPROVED_VARS_VARIABLE_REGEX)
    filter_func = functools.partial(process_approved_var_str, variable_pattern)
    mip_approved_variables = None
    return mip_approved_variables


def x_read_approved_vars_from_file__mutmut_49(mip_approved_variables_path: str) -> List[Dict[str, str]]:
    """
    Read in the list of |MIP output variables| that have been approved for publication.

    :param mip_approved_variables_path: The path to the mip approved variables file.
    :type mip_approved_variables_path: str
    :return: A list of dictionaries for each approved variable, each dictionary containing all the information
        specific to one |MIP output variable| required to archive the relevant |output netCDF files|.
    :rtype: List[Dict[str, str]]
    """
    # Retrieve the list of 'output netCDF files' to put in MASS.
    with open(mip_approved_variables_path, 'r') as approved_variable_file:
        mip_approved_variables_raw = approved_variable_file.readlines()

    def process_approved_var_str(pattern, var_str):
        match = pattern.search(var_str)
        _check_variable_match(match, var_str, pattern)

        output_dir = match.group('outdir')
        out_var_name = [data for data in output_dir.split(os.path.sep) if data is not ''][-1]
        variable_dict = {'mip_table_id': match.group('mip_table_id'),
                         'variable_id': match.group('variable_id'),
                         'output_dir': output_dir,
                         'out_var_name': out_var_name,
                         }
        return variable_dict

    variable_pattern = re.compile(APPROVED_VARS_VARIABLE_REGEX)
    filter_func = functools.partial(process_approved_var_str, variable_pattern)
    mip_approved_variables = [filter_func(None) for variable in mip_approved_variables_raw]
    return mip_approved_variables

x_read_approved_vars_from_file__mutmut_mutants : ClassVar[MutantDict] = {
'x_read_approved_vars_from_file__mutmut_1': x_read_approved_vars_from_file__mutmut_1, 
    'x_read_approved_vars_from_file__mutmut_2': x_read_approved_vars_from_file__mutmut_2, 
    'x_read_approved_vars_from_file__mutmut_3': x_read_approved_vars_from_file__mutmut_3, 
    'x_read_approved_vars_from_file__mutmut_4': x_read_approved_vars_from_file__mutmut_4, 
    'x_read_approved_vars_from_file__mutmut_5': x_read_approved_vars_from_file__mutmut_5, 
    'x_read_approved_vars_from_file__mutmut_6': x_read_approved_vars_from_file__mutmut_6, 
    'x_read_approved_vars_from_file__mutmut_7': x_read_approved_vars_from_file__mutmut_7, 
    'x_read_approved_vars_from_file__mutmut_8': x_read_approved_vars_from_file__mutmut_8, 
    'x_read_approved_vars_from_file__mutmut_9': x_read_approved_vars_from_file__mutmut_9, 
    'x_read_approved_vars_from_file__mutmut_10': x_read_approved_vars_from_file__mutmut_10, 
    'x_read_approved_vars_from_file__mutmut_11': x_read_approved_vars_from_file__mutmut_11, 
    'x_read_approved_vars_from_file__mutmut_12': x_read_approved_vars_from_file__mutmut_12, 
    'x_read_approved_vars_from_file__mutmut_13': x_read_approved_vars_from_file__mutmut_13, 
    'x_read_approved_vars_from_file__mutmut_14': x_read_approved_vars_from_file__mutmut_14, 
    'x_read_approved_vars_from_file__mutmut_15': x_read_approved_vars_from_file__mutmut_15, 
    'x_read_approved_vars_from_file__mutmut_16': x_read_approved_vars_from_file__mutmut_16, 
    'x_read_approved_vars_from_file__mutmut_17': x_read_approved_vars_from_file__mutmut_17, 
    'x_read_approved_vars_from_file__mutmut_18': x_read_approved_vars_from_file__mutmut_18, 
    'x_read_approved_vars_from_file__mutmut_19': x_read_approved_vars_from_file__mutmut_19, 
    'x_read_approved_vars_from_file__mutmut_20': x_read_approved_vars_from_file__mutmut_20, 
    'x_read_approved_vars_from_file__mutmut_21': x_read_approved_vars_from_file__mutmut_21, 
    'x_read_approved_vars_from_file__mutmut_22': x_read_approved_vars_from_file__mutmut_22, 
    'x_read_approved_vars_from_file__mutmut_23': x_read_approved_vars_from_file__mutmut_23, 
    'x_read_approved_vars_from_file__mutmut_24': x_read_approved_vars_from_file__mutmut_24, 
    'x_read_approved_vars_from_file__mutmut_25': x_read_approved_vars_from_file__mutmut_25, 
    'x_read_approved_vars_from_file__mutmut_26': x_read_approved_vars_from_file__mutmut_26, 
    'x_read_approved_vars_from_file__mutmut_27': x_read_approved_vars_from_file__mutmut_27, 
    'x_read_approved_vars_from_file__mutmut_28': x_read_approved_vars_from_file__mutmut_28, 
    'x_read_approved_vars_from_file__mutmut_29': x_read_approved_vars_from_file__mutmut_29, 
    'x_read_approved_vars_from_file__mutmut_30': x_read_approved_vars_from_file__mutmut_30, 
    'x_read_approved_vars_from_file__mutmut_31': x_read_approved_vars_from_file__mutmut_31, 
    'x_read_approved_vars_from_file__mutmut_32': x_read_approved_vars_from_file__mutmut_32, 
    'x_read_approved_vars_from_file__mutmut_33': x_read_approved_vars_from_file__mutmut_33, 
    'x_read_approved_vars_from_file__mutmut_34': x_read_approved_vars_from_file__mutmut_34, 
    'x_read_approved_vars_from_file__mutmut_35': x_read_approved_vars_from_file__mutmut_35, 
    'x_read_approved_vars_from_file__mutmut_36': x_read_approved_vars_from_file__mutmut_36, 
    'x_read_approved_vars_from_file__mutmut_37': x_read_approved_vars_from_file__mutmut_37, 
    'x_read_approved_vars_from_file__mutmut_38': x_read_approved_vars_from_file__mutmut_38, 
    'x_read_approved_vars_from_file__mutmut_39': x_read_approved_vars_from_file__mutmut_39, 
    'x_read_approved_vars_from_file__mutmut_40': x_read_approved_vars_from_file__mutmut_40, 
    'x_read_approved_vars_from_file__mutmut_41': x_read_approved_vars_from_file__mutmut_41, 
    'x_read_approved_vars_from_file__mutmut_42': x_read_approved_vars_from_file__mutmut_42, 
    'x_read_approved_vars_from_file__mutmut_43': x_read_approved_vars_from_file__mutmut_43, 
    'x_read_approved_vars_from_file__mutmut_44': x_read_approved_vars_from_file__mutmut_44, 
    'x_read_approved_vars_from_file__mutmut_45': x_read_approved_vars_from_file__mutmut_45, 
    'x_read_approved_vars_from_file__mutmut_46': x_read_approved_vars_from_file__mutmut_46, 
    'x_read_approved_vars_from_file__mutmut_47': x_read_approved_vars_from_file__mutmut_47, 
    'x_read_approved_vars_from_file__mutmut_48': x_read_approved_vars_from_file__mutmut_48, 
    'x_read_approved_vars_from_file__mutmut_49': x_read_approved_vars_from_file__mutmut_49
}

def read_approved_vars_from_file(*args, **kwargs):
    result = _mutmut_trampoline(x_read_approved_vars_from_file__mutmut_orig, x_read_approved_vars_from_file__mutmut_mutants, args, kwargs)
    return result 

read_approved_vars_from_file.__signature__ = _mutmut_signature(x_read_approved_vars_from_file__mutmut_orig)
x_read_approved_vars_from_file__mutmut_orig.__name__ = 'x_read_approved_vars_from_file'


def x__check_variable_match__mutmut_orig(match, variable_str, pattern):
    logger = logging.getLogger(__name__)
    if match is None:
        message = ('The approved variables file contains a variable "{}" that '
                   'does not match expected pattern "{}". Please, check the '
                   'approved variables file.').format(variable_str, pattern)
        logger.critical(message)
        raise ValueError(message)


def x__check_variable_match__mutmut_1(match, variable_str, pattern):
    logger = None
    if match is None:
        message = ('The approved variables file contains a variable "{}" that '
                   'does not match expected pattern "{}". Please, check the '
                   'approved variables file.').format(variable_str, pattern)
        logger.critical(message)
        raise ValueError(message)


def x__check_variable_match__mutmut_2(match, variable_str, pattern):
    logger = logging.getLogger(None)
    if match is None:
        message = ('The approved variables file contains a variable "{}" that '
                   'does not match expected pattern "{}". Please, check the '
                   'approved variables file.').format(variable_str, pattern)
        logger.critical(message)
        raise ValueError(message)


def x__check_variable_match__mutmut_3(match, variable_str, pattern):
    logger = logging.getLogger(__name__)
    if match is not None:
        message = ('The approved variables file contains a variable "{}" that '
                   'does not match expected pattern "{}". Please, check the '
                   'approved variables file.').format(variable_str, pattern)
        logger.critical(message)
        raise ValueError(message)


def x__check_variable_match__mutmut_4(match, variable_str, pattern):
    logger = logging.getLogger(__name__)
    if match is None:
        message = None
        logger.critical(message)
        raise ValueError(message)


def x__check_variable_match__mutmut_5(match, variable_str, pattern):
    logger = logging.getLogger(__name__)
    if match is None:
        message = ('The approved variables file contains a variable "{}" that '
                   'does not match expected pattern "{}". Please, check the '
                   'approved variables file.').format(None, pattern)
        logger.critical(message)
        raise ValueError(message)


def x__check_variable_match__mutmut_6(match, variable_str, pattern):
    logger = logging.getLogger(__name__)
    if match is None:
        message = ('The approved variables file contains a variable "{}" that '
                   'does not match expected pattern "{}". Please, check the '
                   'approved variables file.').format(variable_str, None)
        logger.critical(message)
        raise ValueError(message)


def x__check_variable_match__mutmut_7(match, variable_str, pattern):
    logger = logging.getLogger(__name__)
    if match is None:
        message = ('The approved variables file contains a variable "{}" that '
                   'does not match expected pattern "{}". Please, check the '
                   'approved variables file.').format(pattern)
        logger.critical(message)
        raise ValueError(message)


def x__check_variable_match__mutmut_8(match, variable_str, pattern):
    logger = logging.getLogger(__name__)
    if match is None:
        message = ('The approved variables file contains a variable "{}" that '
                   'does not match expected pattern "{}". Please, check the '
                   'approved variables file.').format(variable_str, )
        logger.critical(message)
        raise ValueError(message)


def x__check_variable_match__mutmut_9(match, variable_str, pattern):
    logger = logging.getLogger(__name__)
    if match is None:
        message = ('XXThe approved variables file contains a variable "{}" that XX'
                   'does not match expected pattern "{}". Please, check the '
                   'approved variables file.').format(variable_str, pattern)
        logger.critical(message)
        raise ValueError(message)


def x__check_variable_match__mutmut_10(match, variable_str, pattern):
    logger = logging.getLogger(__name__)
    if match is None:
        message = ('the approved variables file contains a variable "{}" that '
                   'does not match expected pattern "{}". Please, check the '
                   'approved variables file.').format(variable_str, pattern)
        logger.critical(message)
        raise ValueError(message)


def x__check_variable_match__mutmut_11(match, variable_str, pattern):
    logger = logging.getLogger(__name__)
    if match is None:
        message = ('THE APPROVED VARIABLES FILE CONTAINS A VARIABLE "{}" THAT '
                   'does not match expected pattern "{}". Please, check the '
                   'approved variables file.').format(variable_str, pattern)
        logger.critical(message)
        raise ValueError(message)


def x__check_variable_match__mutmut_12(match, variable_str, pattern):
    logger = logging.getLogger(__name__)
    if match is None:
        message = ('The approved variables file contains a variable "{}" that '
                   'XXdoes not match expected pattern "{}". Please, check the XX'
                   'approved variables file.').format(variable_str, pattern)
        logger.critical(message)
        raise ValueError(message)


def x__check_variable_match__mutmut_13(match, variable_str, pattern):
    logger = logging.getLogger(__name__)
    if match is None:
        message = ('The approved variables file contains a variable "{}" that '
                   'does not match expected pattern "{}". please, check the '
                   'approved variables file.').format(variable_str, pattern)
        logger.critical(message)
        raise ValueError(message)


def x__check_variable_match__mutmut_14(match, variable_str, pattern):
    logger = logging.getLogger(__name__)
    if match is None:
        message = ('The approved variables file contains a variable "{}" that '
                   'DOES NOT MATCH EXPECTED PATTERN "{}". PLEASE, CHECK THE '
                   'approved variables file.').format(variable_str, pattern)
        logger.critical(message)
        raise ValueError(message)


def x__check_variable_match__mutmut_15(match, variable_str, pattern):
    logger = logging.getLogger(__name__)
    if match is None:
        message = ('The approved variables file contains a variable "{}" that '
                   'does not match expected pattern "{}". Please, check the '
                   'XXapproved variables file.XX').format(variable_str, pattern)
        logger.critical(message)
        raise ValueError(message)


def x__check_variable_match__mutmut_16(match, variable_str, pattern):
    logger = logging.getLogger(__name__)
    if match is None:
        message = ('The approved variables file contains a variable "{}" that '
                   'does not match expected pattern "{}". Please, check the '
                   'APPROVED VARIABLES FILE.').format(variable_str, pattern)
        logger.critical(message)
        raise ValueError(message)


def x__check_variable_match__mutmut_17(match, variable_str, pattern):
    logger = logging.getLogger(__name__)
    if match is None:
        message = ('The approved variables file contains a variable "{}" that '
                   'does not match expected pattern "{}". Please, check the '
                   'approved variables file.').format(variable_str, pattern)
        logger.critical(None)
        raise ValueError(message)


def x__check_variable_match__mutmut_18(match, variable_str, pattern):
    logger = logging.getLogger(__name__)
    if match is None:
        message = ('The approved variables file contains a variable "{}" that '
                   'does not match expected pattern "{}". Please, check the '
                   'approved variables file.').format(variable_str, pattern)
        logger.critical(message)
        raise ValueError(None)

x__check_variable_match__mutmut_mutants : ClassVar[MutantDict] = {
'x__check_variable_match__mutmut_1': x__check_variable_match__mutmut_1, 
    'x__check_variable_match__mutmut_2': x__check_variable_match__mutmut_2, 
    'x__check_variable_match__mutmut_3': x__check_variable_match__mutmut_3, 
    'x__check_variable_match__mutmut_4': x__check_variable_match__mutmut_4, 
    'x__check_variable_match__mutmut_5': x__check_variable_match__mutmut_5, 
    'x__check_variable_match__mutmut_6': x__check_variable_match__mutmut_6, 
    'x__check_variable_match__mutmut_7': x__check_variable_match__mutmut_7, 
    'x__check_variable_match__mutmut_8': x__check_variable_match__mutmut_8, 
    'x__check_variable_match__mutmut_9': x__check_variable_match__mutmut_9, 
    'x__check_variable_match__mutmut_10': x__check_variable_match__mutmut_10, 
    'x__check_variable_match__mutmut_11': x__check_variable_match__mutmut_11, 
    'x__check_variable_match__mutmut_12': x__check_variable_match__mutmut_12, 
    'x__check_variable_match__mutmut_13': x__check_variable_match__mutmut_13, 
    'x__check_variable_match__mutmut_14': x__check_variable_match__mutmut_14, 
    'x__check_variable_match__mutmut_15': x__check_variable_match__mutmut_15, 
    'x__check_variable_match__mutmut_16': x__check_variable_match__mutmut_16, 
    'x__check_variable_match__mutmut_17': x__check_variable_match__mutmut_17, 
    'x__check_variable_match__mutmut_18': x__check_variable_match__mutmut_18
}

def _check_variable_match(*args, **kwargs):
    result = _mutmut_trampoline(x__check_variable_match__mutmut_orig, x__check_variable_match__mutmut_mutants, args, kwargs)
    return result 

_check_variable_match.__signature__ = _mutmut_signature(x__check_variable_match__mutmut_orig)
x__check_variable_match__mutmut_orig.__name__ = 'x__check_variable_match'


def x_retrieve_file_paths__mutmut_orig(mip_approved_variables: List[Dict[str, Any]], request: Request) -> list[dict[str, Any]]:
    """
    Return the full paths to the |output netCDF files| for the |MIP requested variables| specified
    by ``mip_requested_variables``.

    :param mip_approved_variables: A list of dictionaries, each dictionary containing all the information
        specific to one | MIP output variable| required to archive the relevant |output netCDF files|.
    :type mip_approved_variables: List[Dict[str, str]]
    :param request: The information about the request being processed by this package
    :type request: Request
    :return: The full paths to the |output netCDF files|.
    :rtype: List[str]
    """
    logger = logging.getLogger(__name__)

    valid_vars = []
    problem_vars = []

    model_file_info = PluginStore.instance().get_plugin().model_file_info()

    for var_dict in mip_approved_variables:
        path_to_var = var_dict['output_dir']
        if os.path.isdir(path_to_var):
            valid_fname = functools.partial(model_file_info.is_relevant_for_archiving, request, var_dict)
            file_list = os.listdir(path_to_var)
            data_files = []
            if len(file_list) > 0:
                start_date, end_date = model_file_info.get_date_range(file_list, var_dict['frequency'])
                data_files = [os.path.join(path_to_var, fname) for fname in file_list if valid_fname(fname)]

            if data_files:
                df_str = '\n'.join(data_files)
                logger.debug('Found the following data files for the dataset {mip_table_id}/{variable_id}: \n{df}'
                             ''.format(df=df_str, **var_dict))

                var_dict.update({'mip_output_files': data_files, 'date_range': (start_date, end_date)})
                valid_vars += [var_dict]
            else:
                problem_vars += [var_dict]
        else:
            problem_vars += [var_dict]

    for var_dict in problem_vars:
        message = ('{mip_table_id}/{variable_id}: This variable does not have valid MIP output data files, '
                   'so no data will be archived for this variable.'.format(**var_dict))
        logger.critical(message)

    if len(valid_vars) == 0:
        message = 'No data found to archive.'
        logger.critical(message)
        raise NoDataToArchiveError(message)

    return valid_vars


def x_retrieve_file_paths__mutmut_1(mip_approved_variables: List[Dict[str, Any]], request: Request) -> list[dict[str, Any]]:
    """
    Return the full paths to the |output netCDF files| for the |MIP requested variables| specified
    by ``mip_requested_variables``.

    :param mip_approved_variables: A list of dictionaries, each dictionary containing all the information
        specific to one | MIP output variable| required to archive the relevant |output netCDF files|.
    :type mip_approved_variables: List[Dict[str, str]]
    :param request: The information about the request being processed by this package
    :type request: Request
    :return: The full paths to the |output netCDF files|.
    :rtype: List[str]
    """
    logger = None

    valid_vars = []
    problem_vars = []

    model_file_info = PluginStore.instance().get_plugin().model_file_info()

    for var_dict in mip_approved_variables:
        path_to_var = var_dict['output_dir']
        if os.path.isdir(path_to_var):
            valid_fname = functools.partial(model_file_info.is_relevant_for_archiving, request, var_dict)
            file_list = os.listdir(path_to_var)
            data_files = []
            if len(file_list) > 0:
                start_date, end_date = model_file_info.get_date_range(file_list, var_dict['frequency'])
                data_files = [os.path.join(path_to_var, fname) for fname in file_list if valid_fname(fname)]

            if data_files:
                df_str = '\n'.join(data_files)
                logger.debug('Found the following data files for the dataset {mip_table_id}/{variable_id}: \n{df}'
                             ''.format(df=df_str, **var_dict))

                var_dict.update({'mip_output_files': data_files, 'date_range': (start_date, end_date)})
                valid_vars += [var_dict]
            else:
                problem_vars += [var_dict]
        else:
            problem_vars += [var_dict]

    for var_dict in problem_vars:
        message = ('{mip_table_id}/{variable_id}: This variable does not have valid MIP output data files, '
                   'so no data will be archived for this variable.'.format(**var_dict))
        logger.critical(message)

    if len(valid_vars) == 0:
        message = 'No data found to archive.'
        logger.critical(message)
        raise NoDataToArchiveError(message)

    return valid_vars


def x_retrieve_file_paths__mutmut_2(mip_approved_variables: List[Dict[str, Any]], request: Request) -> list[dict[str, Any]]:
    """
    Return the full paths to the |output netCDF files| for the |MIP requested variables| specified
    by ``mip_requested_variables``.

    :param mip_approved_variables: A list of dictionaries, each dictionary containing all the information
        specific to one | MIP output variable| required to archive the relevant |output netCDF files|.
    :type mip_approved_variables: List[Dict[str, str]]
    :param request: The information about the request being processed by this package
    :type request: Request
    :return: The full paths to the |output netCDF files|.
    :rtype: List[str]
    """
    logger = logging.getLogger(None)

    valid_vars = []
    problem_vars = []

    model_file_info = PluginStore.instance().get_plugin().model_file_info()

    for var_dict in mip_approved_variables:
        path_to_var = var_dict['output_dir']
        if os.path.isdir(path_to_var):
            valid_fname = functools.partial(model_file_info.is_relevant_for_archiving, request, var_dict)
            file_list = os.listdir(path_to_var)
            data_files = []
            if len(file_list) > 0:
                start_date, end_date = model_file_info.get_date_range(file_list, var_dict['frequency'])
                data_files = [os.path.join(path_to_var, fname) for fname in file_list if valid_fname(fname)]

            if data_files:
                df_str = '\n'.join(data_files)
                logger.debug('Found the following data files for the dataset {mip_table_id}/{variable_id}: \n{df}'
                             ''.format(df=df_str, **var_dict))

                var_dict.update({'mip_output_files': data_files, 'date_range': (start_date, end_date)})
                valid_vars += [var_dict]
            else:
                problem_vars += [var_dict]
        else:
            problem_vars += [var_dict]

    for var_dict in problem_vars:
        message = ('{mip_table_id}/{variable_id}: This variable does not have valid MIP output data files, '
                   'so no data will be archived for this variable.'.format(**var_dict))
        logger.critical(message)

    if len(valid_vars) == 0:
        message = 'No data found to archive.'
        logger.critical(message)
        raise NoDataToArchiveError(message)

    return valid_vars


def x_retrieve_file_paths__mutmut_3(mip_approved_variables: List[Dict[str, Any]], request: Request) -> list[dict[str, Any]]:
    """
    Return the full paths to the |output netCDF files| for the |MIP requested variables| specified
    by ``mip_requested_variables``.

    :param mip_approved_variables: A list of dictionaries, each dictionary containing all the information
        specific to one | MIP output variable| required to archive the relevant |output netCDF files|.
    :type mip_approved_variables: List[Dict[str, str]]
    :param request: The information about the request being processed by this package
    :type request: Request
    :return: The full paths to the |output netCDF files|.
    :rtype: List[str]
    """
    logger = logging.getLogger(__name__)

    valid_vars = None
    problem_vars = []

    model_file_info = PluginStore.instance().get_plugin().model_file_info()

    for var_dict in mip_approved_variables:
        path_to_var = var_dict['output_dir']
        if os.path.isdir(path_to_var):
            valid_fname = functools.partial(model_file_info.is_relevant_for_archiving, request, var_dict)
            file_list = os.listdir(path_to_var)
            data_files = []
            if len(file_list) > 0:
                start_date, end_date = model_file_info.get_date_range(file_list, var_dict['frequency'])
                data_files = [os.path.join(path_to_var, fname) for fname in file_list if valid_fname(fname)]

            if data_files:
                df_str = '\n'.join(data_files)
                logger.debug('Found the following data files for the dataset {mip_table_id}/{variable_id}: \n{df}'
                             ''.format(df=df_str, **var_dict))

                var_dict.update({'mip_output_files': data_files, 'date_range': (start_date, end_date)})
                valid_vars += [var_dict]
            else:
                problem_vars += [var_dict]
        else:
            problem_vars += [var_dict]

    for var_dict in problem_vars:
        message = ('{mip_table_id}/{variable_id}: This variable does not have valid MIP output data files, '
                   'so no data will be archived for this variable.'.format(**var_dict))
        logger.critical(message)

    if len(valid_vars) == 0:
        message = 'No data found to archive.'
        logger.critical(message)
        raise NoDataToArchiveError(message)

    return valid_vars


def x_retrieve_file_paths__mutmut_4(mip_approved_variables: List[Dict[str, Any]], request: Request) -> list[dict[str, Any]]:
    """
    Return the full paths to the |output netCDF files| for the |MIP requested variables| specified
    by ``mip_requested_variables``.

    :param mip_approved_variables: A list of dictionaries, each dictionary containing all the information
        specific to one | MIP output variable| required to archive the relevant |output netCDF files|.
    :type mip_approved_variables: List[Dict[str, str]]
    :param request: The information about the request being processed by this package
    :type request: Request
    :return: The full paths to the |output netCDF files|.
    :rtype: List[str]
    """
    logger = logging.getLogger(__name__)

    valid_vars = []
    problem_vars = None

    model_file_info = PluginStore.instance().get_plugin().model_file_info()

    for var_dict in mip_approved_variables:
        path_to_var = var_dict['output_dir']
        if os.path.isdir(path_to_var):
            valid_fname = functools.partial(model_file_info.is_relevant_for_archiving, request, var_dict)
            file_list = os.listdir(path_to_var)
            data_files = []
            if len(file_list) > 0:
                start_date, end_date = model_file_info.get_date_range(file_list, var_dict['frequency'])
                data_files = [os.path.join(path_to_var, fname) for fname in file_list if valid_fname(fname)]

            if data_files:
                df_str = '\n'.join(data_files)
                logger.debug('Found the following data files for the dataset {mip_table_id}/{variable_id}: \n{df}'
                             ''.format(df=df_str, **var_dict))

                var_dict.update({'mip_output_files': data_files, 'date_range': (start_date, end_date)})
                valid_vars += [var_dict]
            else:
                problem_vars += [var_dict]
        else:
            problem_vars += [var_dict]

    for var_dict in problem_vars:
        message = ('{mip_table_id}/{variable_id}: This variable does not have valid MIP output data files, '
                   'so no data will be archived for this variable.'.format(**var_dict))
        logger.critical(message)

    if len(valid_vars) == 0:
        message = 'No data found to archive.'
        logger.critical(message)
        raise NoDataToArchiveError(message)

    return valid_vars


def x_retrieve_file_paths__mutmut_5(mip_approved_variables: List[Dict[str, Any]], request: Request) -> list[dict[str, Any]]:
    """
    Return the full paths to the |output netCDF files| for the |MIP requested variables| specified
    by ``mip_requested_variables``.

    :param mip_approved_variables: A list of dictionaries, each dictionary containing all the information
        specific to one | MIP output variable| required to archive the relevant |output netCDF files|.
    :type mip_approved_variables: List[Dict[str, str]]
    :param request: The information about the request being processed by this package
    :type request: Request
    :return: The full paths to the |output netCDF files|.
    :rtype: List[str]
    """
    logger = logging.getLogger(__name__)

    valid_vars = []
    problem_vars = []

    model_file_info = None

    for var_dict in mip_approved_variables:
        path_to_var = var_dict['output_dir']
        if os.path.isdir(path_to_var):
            valid_fname = functools.partial(model_file_info.is_relevant_for_archiving, request, var_dict)
            file_list = os.listdir(path_to_var)
            data_files = []
            if len(file_list) > 0:
                start_date, end_date = model_file_info.get_date_range(file_list, var_dict['frequency'])
                data_files = [os.path.join(path_to_var, fname) for fname in file_list if valid_fname(fname)]

            if data_files:
                df_str = '\n'.join(data_files)
                logger.debug('Found the following data files for the dataset {mip_table_id}/{variable_id}: \n{df}'
                             ''.format(df=df_str, **var_dict))

                var_dict.update({'mip_output_files': data_files, 'date_range': (start_date, end_date)})
                valid_vars += [var_dict]
            else:
                problem_vars += [var_dict]
        else:
            problem_vars += [var_dict]

    for var_dict in problem_vars:
        message = ('{mip_table_id}/{variable_id}: This variable does not have valid MIP output data files, '
                   'so no data will be archived for this variable.'.format(**var_dict))
        logger.critical(message)

    if len(valid_vars) == 0:
        message = 'No data found to archive.'
        logger.critical(message)
        raise NoDataToArchiveError(message)

    return valid_vars


def x_retrieve_file_paths__mutmut_6(mip_approved_variables: List[Dict[str, Any]], request: Request) -> list[dict[str, Any]]:
    """
    Return the full paths to the |output netCDF files| for the |MIP requested variables| specified
    by ``mip_requested_variables``.

    :param mip_approved_variables: A list of dictionaries, each dictionary containing all the information
        specific to one | MIP output variable| required to archive the relevant |output netCDF files|.
    :type mip_approved_variables: List[Dict[str, str]]
    :param request: The information about the request being processed by this package
    :type request: Request
    :return: The full paths to the |output netCDF files|.
    :rtype: List[str]
    """
    logger = logging.getLogger(__name__)

    valid_vars = []
    problem_vars = []

    model_file_info = PluginStore.instance().get_plugin().model_file_info()

    for var_dict in mip_approved_variables:
        path_to_var = None
        if os.path.isdir(path_to_var):
            valid_fname = functools.partial(model_file_info.is_relevant_for_archiving, request, var_dict)
            file_list = os.listdir(path_to_var)
            data_files = []
            if len(file_list) > 0:
                start_date, end_date = model_file_info.get_date_range(file_list, var_dict['frequency'])
                data_files = [os.path.join(path_to_var, fname) for fname in file_list if valid_fname(fname)]

            if data_files:
                df_str = '\n'.join(data_files)
                logger.debug('Found the following data files for the dataset {mip_table_id}/{variable_id}: \n{df}'
                             ''.format(df=df_str, **var_dict))

                var_dict.update({'mip_output_files': data_files, 'date_range': (start_date, end_date)})
                valid_vars += [var_dict]
            else:
                problem_vars += [var_dict]
        else:
            problem_vars += [var_dict]

    for var_dict in problem_vars:
        message = ('{mip_table_id}/{variable_id}: This variable does not have valid MIP output data files, '
                   'so no data will be archived for this variable.'.format(**var_dict))
        logger.critical(message)

    if len(valid_vars) == 0:
        message = 'No data found to archive.'
        logger.critical(message)
        raise NoDataToArchiveError(message)

    return valid_vars


def x_retrieve_file_paths__mutmut_7(mip_approved_variables: List[Dict[str, Any]], request: Request) -> list[dict[str, Any]]:
    """
    Return the full paths to the |output netCDF files| for the |MIP requested variables| specified
    by ``mip_requested_variables``.

    :param mip_approved_variables: A list of dictionaries, each dictionary containing all the information
        specific to one | MIP output variable| required to archive the relevant |output netCDF files|.
    :type mip_approved_variables: List[Dict[str, str]]
    :param request: The information about the request being processed by this package
    :type request: Request
    :return: The full paths to the |output netCDF files|.
    :rtype: List[str]
    """
    logger = logging.getLogger(__name__)

    valid_vars = []
    problem_vars = []

    model_file_info = PluginStore.instance().get_plugin().model_file_info()

    for var_dict in mip_approved_variables:
        path_to_var = var_dict['XXoutput_dirXX']
        if os.path.isdir(path_to_var):
            valid_fname = functools.partial(model_file_info.is_relevant_for_archiving, request, var_dict)
            file_list = os.listdir(path_to_var)
            data_files = []
            if len(file_list) > 0:
                start_date, end_date = model_file_info.get_date_range(file_list, var_dict['frequency'])
                data_files = [os.path.join(path_to_var, fname) for fname in file_list if valid_fname(fname)]

            if data_files:
                df_str = '\n'.join(data_files)
                logger.debug('Found the following data files for the dataset {mip_table_id}/{variable_id}: \n{df}'
                             ''.format(df=df_str, **var_dict))

                var_dict.update({'mip_output_files': data_files, 'date_range': (start_date, end_date)})
                valid_vars += [var_dict]
            else:
                problem_vars += [var_dict]
        else:
            problem_vars += [var_dict]

    for var_dict in problem_vars:
        message = ('{mip_table_id}/{variable_id}: This variable does not have valid MIP output data files, '
                   'so no data will be archived for this variable.'.format(**var_dict))
        logger.critical(message)

    if len(valid_vars) == 0:
        message = 'No data found to archive.'
        logger.critical(message)
        raise NoDataToArchiveError(message)

    return valid_vars


def x_retrieve_file_paths__mutmut_8(mip_approved_variables: List[Dict[str, Any]], request: Request) -> list[dict[str, Any]]:
    """
    Return the full paths to the |output netCDF files| for the |MIP requested variables| specified
    by ``mip_requested_variables``.

    :param mip_approved_variables: A list of dictionaries, each dictionary containing all the information
        specific to one | MIP output variable| required to archive the relevant |output netCDF files|.
    :type mip_approved_variables: List[Dict[str, str]]
    :param request: The information about the request being processed by this package
    :type request: Request
    :return: The full paths to the |output netCDF files|.
    :rtype: List[str]
    """
    logger = logging.getLogger(__name__)

    valid_vars = []
    problem_vars = []

    model_file_info = PluginStore.instance().get_plugin().model_file_info()

    for var_dict in mip_approved_variables:
        path_to_var = var_dict['OUTPUT_DIR']
        if os.path.isdir(path_to_var):
            valid_fname = functools.partial(model_file_info.is_relevant_for_archiving, request, var_dict)
            file_list = os.listdir(path_to_var)
            data_files = []
            if len(file_list) > 0:
                start_date, end_date = model_file_info.get_date_range(file_list, var_dict['frequency'])
                data_files = [os.path.join(path_to_var, fname) for fname in file_list if valid_fname(fname)]

            if data_files:
                df_str = '\n'.join(data_files)
                logger.debug('Found the following data files for the dataset {mip_table_id}/{variable_id}: \n{df}'
                             ''.format(df=df_str, **var_dict))

                var_dict.update({'mip_output_files': data_files, 'date_range': (start_date, end_date)})
                valid_vars += [var_dict]
            else:
                problem_vars += [var_dict]
        else:
            problem_vars += [var_dict]

    for var_dict in problem_vars:
        message = ('{mip_table_id}/{variable_id}: This variable does not have valid MIP output data files, '
                   'so no data will be archived for this variable.'.format(**var_dict))
        logger.critical(message)

    if len(valid_vars) == 0:
        message = 'No data found to archive.'
        logger.critical(message)
        raise NoDataToArchiveError(message)

    return valid_vars


def x_retrieve_file_paths__mutmut_9(mip_approved_variables: List[Dict[str, Any]], request: Request) -> list[dict[str, Any]]:
    """
    Return the full paths to the |output netCDF files| for the |MIP requested variables| specified
    by ``mip_requested_variables``.

    :param mip_approved_variables: A list of dictionaries, each dictionary containing all the information
        specific to one | MIP output variable| required to archive the relevant |output netCDF files|.
    :type mip_approved_variables: List[Dict[str, str]]
    :param request: The information about the request being processed by this package
    :type request: Request
    :return: The full paths to the |output netCDF files|.
    :rtype: List[str]
    """
    logger = logging.getLogger(__name__)

    valid_vars = []
    problem_vars = []

    model_file_info = PluginStore.instance().get_plugin().model_file_info()

    for var_dict in mip_approved_variables:
        path_to_var = var_dict['output_dir']
        if os.path.isdir(None):
            valid_fname = functools.partial(model_file_info.is_relevant_for_archiving, request, var_dict)
            file_list = os.listdir(path_to_var)
            data_files = []
            if len(file_list) > 0:
                start_date, end_date = model_file_info.get_date_range(file_list, var_dict['frequency'])
                data_files = [os.path.join(path_to_var, fname) for fname in file_list if valid_fname(fname)]

            if data_files:
                df_str = '\n'.join(data_files)
                logger.debug('Found the following data files for the dataset {mip_table_id}/{variable_id}: \n{df}'
                             ''.format(df=df_str, **var_dict))

                var_dict.update({'mip_output_files': data_files, 'date_range': (start_date, end_date)})
                valid_vars += [var_dict]
            else:
                problem_vars += [var_dict]
        else:
            problem_vars += [var_dict]

    for var_dict in problem_vars:
        message = ('{mip_table_id}/{variable_id}: This variable does not have valid MIP output data files, '
                   'so no data will be archived for this variable.'.format(**var_dict))
        logger.critical(message)

    if len(valid_vars) == 0:
        message = 'No data found to archive.'
        logger.critical(message)
        raise NoDataToArchiveError(message)

    return valid_vars


def x_retrieve_file_paths__mutmut_10(mip_approved_variables: List[Dict[str, Any]], request: Request) -> list[dict[str, Any]]:
    """
    Return the full paths to the |output netCDF files| for the |MIP requested variables| specified
    by ``mip_requested_variables``.

    :param mip_approved_variables: A list of dictionaries, each dictionary containing all the information
        specific to one | MIP output variable| required to archive the relevant |output netCDF files|.
    :type mip_approved_variables: List[Dict[str, str]]
    :param request: The information about the request being processed by this package
    :type request: Request
    :return: The full paths to the |output netCDF files|.
    :rtype: List[str]
    """
    logger = logging.getLogger(__name__)

    valid_vars = []
    problem_vars = []

    model_file_info = PluginStore.instance().get_plugin().model_file_info()

    for var_dict in mip_approved_variables:
        path_to_var = var_dict['output_dir']
        if os.path.isdir(path_to_var):
            valid_fname = None
            file_list = os.listdir(path_to_var)
            data_files = []
            if len(file_list) > 0:
                start_date, end_date = model_file_info.get_date_range(file_list, var_dict['frequency'])
                data_files = [os.path.join(path_to_var, fname) for fname in file_list if valid_fname(fname)]

            if data_files:
                df_str = '\n'.join(data_files)
                logger.debug('Found the following data files for the dataset {mip_table_id}/{variable_id}: \n{df}'
                             ''.format(df=df_str, **var_dict))

                var_dict.update({'mip_output_files': data_files, 'date_range': (start_date, end_date)})
                valid_vars += [var_dict]
            else:
                problem_vars += [var_dict]
        else:
            problem_vars += [var_dict]

    for var_dict in problem_vars:
        message = ('{mip_table_id}/{variable_id}: This variable does not have valid MIP output data files, '
                   'so no data will be archived for this variable.'.format(**var_dict))
        logger.critical(message)

    if len(valid_vars) == 0:
        message = 'No data found to archive.'
        logger.critical(message)
        raise NoDataToArchiveError(message)

    return valid_vars


def x_retrieve_file_paths__mutmut_11(mip_approved_variables: List[Dict[str, Any]], request: Request) -> list[dict[str, Any]]:
    """
    Return the full paths to the |output netCDF files| for the |MIP requested variables| specified
    by ``mip_requested_variables``.

    :param mip_approved_variables: A list of dictionaries, each dictionary containing all the information
        specific to one | MIP output variable| required to archive the relevant |output netCDF files|.
    :type mip_approved_variables: List[Dict[str, str]]
    :param request: The information about the request being processed by this package
    :type request: Request
    :return: The full paths to the |output netCDF files|.
    :rtype: List[str]
    """
    logger = logging.getLogger(__name__)

    valid_vars = []
    problem_vars = []

    model_file_info = PluginStore.instance().get_plugin().model_file_info()

    for var_dict in mip_approved_variables:
        path_to_var = var_dict['output_dir']
        if os.path.isdir(path_to_var):
            valid_fname = functools.partial(None, request, var_dict)
            file_list = os.listdir(path_to_var)
            data_files = []
            if len(file_list) > 0:
                start_date, end_date = model_file_info.get_date_range(file_list, var_dict['frequency'])
                data_files = [os.path.join(path_to_var, fname) for fname in file_list if valid_fname(fname)]

            if data_files:
                df_str = '\n'.join(data_files)
                logger.debug('Found the following data files for the dataset {mip_table_id}/{variable_id}: \n{df}'
                             ''.format(df=df_str, **var_dict))

                var_dict.update({'mip_output_files': data_files, 'date_range': (start_date, end_date)})
                valid_vars += [var_dict]
            else:
                problem_vars += [var_dict]
        else:
            problem_vars += [var_dict]

    for var_dict in problem_vars:
        message = ('{mip_table_id}/{variable_id}: This variable does not have valid MIP output data files, '
                   'so no data will be archived for this variable.'.format(**var_dict))
        logger.critical(message)

    if len(valid_vars) == 0:
        message = 'No data found to archive.'
        logger.critical(message)
        raise NoDataToArchiveError(message)

    return valid_vars


def x_retrieve_file_paths__mutmut_12(mip_approved_variables: List[Dict[str, Any]], request: Request) -> list[dict[str, Any]]:
    """
    Return the full paths to the |output netCDF files| for the |MIP requested variables| specified
    by ``mip_requested_variables``.

    :param mip_approved_variables: A list of dictionaries, each dictionary containing all the information
        specific to one | MIP output variable| required to archive the relevant |output netCDF files|.
    :type mip_approved_variables: List[Dict[str, str]]
    :param request: The information about the request being processed by this package
    :type request: Request
    :return: The full paths to the |output netCDF files|.
    :rtype: List[str]
    """
    logger = logging.getLogger(__name__)

    valid_vars = []
    problem_vars = []

    model_file_info = PluginStore.instance().get_plugin().model_file_info()

    for var_dict in mip_approved_variables:
        path_to_var = var_dict['output_dir']
        if os.path.isdir(path_to_var):
            valid_fname = functools.partial(model_file_info.is_relevant_for_archiving, None, var_dict)
            file_list = os.listdir(path_to_var)
            data_files = []
            if len(file_list) > 0:
                start_date, end_date = model_file_info.get_date_range(file_list, var_dict['frequency'])
                data_files = [os.path.join(path_to_var, fname) for fname in file_list if valid_fname(fname)]

            if data_files:
                df_str = '\n'.join(data_files)
                logger.debug('Found the following data files for the dataset {mip_table_id}/{variable_id}: \n{df}'
                             ''.format(df=df_str, **var_dict))

                var_dict.update({'mip_output_files': data_files, 'date_range': (start_date, end_date)})
                valid_vars += [var_dict]
            else:
                problem_vars += [var_dict]
        else:
            problem_vars += [var_dict]

    for var_dict in problem_vars:
        message = ('{mip_table_id}/{variable_id}: This variable does not have valid MIP output data files, '
                   'so no data will be archived for this variable.'.format(**var_dict))
        logger.critical(message)

    if len(valid_vars) == 0:
        message = 'No data found to archive.'
        logger.critical(message)
        raise NoDataToArchiveError(message)

    return valid_vars


def x_retrieve_file_paths__mutmut_13(mip_approved_variables: List[Dict[str, Any]], request: Request) -> list[dict[str, Any]]:
    """
    Return the full paths to the |output netCDF files| for the |MIP requested variables| specified
    by ``mip_requested_variables``.

    :param mip_approved_variables: A list of dictionaries, each dictionary containing all the information
        specific to one | MIP output variable| required to archive the relevant |output netCDF files|.
    :type mip_approved_variables: List[Dict[str, str]]
    :param request: The information about the request being processed by this package
    :type request: Request
    :return: The full paths to the |output netCDF files|.
    :rtype: List[str]
    """
    logger = logging.getLogger(__name__)

    valid_vars = []
    problem_vars = []

    model_file_info = PluginStore.instance().get_plugin().model_file_info()

    for var_dict in mip_approved_variables:
        path_to_var = var_dict['output_dir']
        if os.path.isdir(path_to_var):
            valid_fname = functools.partial(model_file_info.is_relevant_for_archiving, request, None)
            file_list = os.listdir(path_to_var)
            data_files = []
            if len(file_list) > 0:
                start_date, end_date = model_file_info.get_date_range(file_list, var_dict['frequency'])
                data_files = [os.path.join(path_to_var, fname) for fname in file_list if valid_fname(fname)]

            if data_files:
                df_str = '\n'.join(data_files)
                logger.debug('Found the following data files for the dataset {mip_table_id}/{variable_id}: \n{df}'
                             ''.format(df=df_str, **var_dict))

                var_dict.update({'mip_output_files': data_files, 'date_range': (start_date, end_date)})
                valid_vars += [var_dict]
            else:
                problem_vars += [var_dict]
        else:
            problem_vars += [var_dict]

    for var_dict in problem_vars:
        message = ('{mip_table_id}/{variable_id}: This variable does not have valid MIP output data files, '
                   'so no data will be archived for this variable.'.format(**var_dict))
        logger.critical(message)

    if len(valid_vars) == 0:
        message = 'No data found to archive.'
        logger.critical(message)
        raise NoDataToArchiveError(message)

    return valid_vars


def x_retrieve_file_paths__mutmut_14(mip_approved_variables: List[Dict[str, Any]], request: Request) -> list[dict[str, Any]]:
    """
    Return the full paths to the |output netCDF files| for the |MIP requested variables| specified
    by ``mip_requested_variables``.

    :param mip_approved_variables: A list of dictionaries, each dictionary containing all the information
        specific to one | MIP output variable| required to archive the relevant |output netCDF files|.
    :type mip_approved_variables: List[Dict[str, str]]
    :param request: The information about the request being processed by this package
    :type request: Request
    :return: The full paths to the |output netCDF files|.
    :rtype: List[str]
    """
    logger = logging.getLogger(__name__)

    valid_vars = []
    problem_vars = []

    model_file_info = PluginStore.instance().get_plugin().model_file_info()

    for var_dict in mip_approved_variables:
        path_to_var = var_dict['output_dir']
        if os.path.isdir(path_to_var):
            valid_fname = functools.partial(request, var_dict)
            file_list = os.listdir(path_to_var)
            data_files = []
            if len(file_list) > 0:
                start_date, end_date = model_file_info.get_date_range(file_list, var_dict['frequency'])
                data_files = [os.path.join(path_to_var, fname) for fname in file_list if valid_fname(fname)]

            if data_files:
                df_str = '\n'.join(data_files)
                logger.debug('Found the following data files for the dataset {mip_table_id}/{variable_id}: \n{df}'
                             ''.format(df=df_str, **var_dict))

                var_dict.update({'mip_output_files': data_files, 'date_range': (start_date, end_date)})
                valid_vars += [var_dict]
            else:
                problem_vars += [var_dict]
        else:
            problem_vars += [var_dict]

    for var_dict in problem_vars:
        message = ('{mip_table_id}/{variable_id}: This variable does not have valid MIP output data files, '
                   'so no data will be archived for this variable.'.format(**var_dict))
        logger.critical(message)

    if len(valid_vars) == 0:
        message = 'No data found to archive.'
        logger.critical(message)
        raise NoDataToArchiveError(message)

    return valid_vars


def x_retrieve_file_paths__mutmut_15(mip_approved_variables: List[Dict[str, Any]], request: Request) -> list[dict[str, Any]]:
    """
    Return the full paths to the |output netCDF files| for the |MIP requested variables| specified
    by ``mip_requested_variables``.

    :param mip_approved_variables: A list of dictionaries, each dictionary containing all the information
        specific to one | MIP output variable| required to archive the relevant |output netCDF files|.
    :type mip_approved_variables: List[Dict[str, str]]
    :param request: The information about the request being processed by this package
    :type request: Request
    :return: The full paths to the |output netCDF files|.
    :rtype: List[str]
    """
    logger = logging.getLogger(__name__)

    valid_vars = []
    problem_vars = []

    model_file_info = PluginStore.instance().get_plugin().model_file_info()

    for var_dict in mip_approved_variables:
        path_to_var = var_dict['output_dir']
        if os.path.isdir(path_to_var):
            valid_fname = functools.partial(model_file_info.is_relevant_for_archiving, var_dict)
            file_list = os.listdir(path_to_var)
            data_files = []
            if len(file_list) > 0:
                start_date, end_date = model_file_info.get_date_range(file_list, var_dict['frequency'])
                data_files = [os.path.join(path_to_var, fname) for fname in file_list if valid_fname(fname)]

            if data_files:
                df_str = '\n'.join(data_files)
                logger.debug('Found the following data files for the dataset {mip_table_id}/{variable_id}: \n{df}'
                             ''.format(df=df_str, **var_dict))

                var_dict.update({'mip_output_files': data_files, 'date_range': (start_date, end_date)})
                valid_vars += [var_dict]
            else:
                problem_vars += [var_dict]
        else:
            problem_vars += [var_dict]

    for var_dict in problem_vars:
        message = ('{mip_table_id}/{variable_id}: This variable does not have valid MIP output data files, '
                   'so no data will be archived for this variable.'.format(**var_dict))
        logger.critical(message)

    if len(valid_vars) == 0:
        message = 'No data found to archive.'
        logger.critical(message)
        raise NoDataToArchiveError(message)

    return valid_vars


def x_retrieve_file_paths__mutmut_16(mip_approved_variables: List[Dict[str, Any]], request: Request) -> list[dict[str, Any]]:
    """
    Return the full paths to the |output netCDF files| for the |MIP requested variables| specified
    by ``mip_requested_variables``.

    :param mip_approved_variables: A list of dictionaries, each dictionary containing all the information
        specific to one | MIP output variable| required to archive the relevant |output netCDF files|.
    :type mip_approved_variables: List[Dict[str, str]]
    :param request: The information about the request being processed by this package
    :type request: Request
    :return: The full paths to the |output netCDF files|.
    :rtype: List[str]
    """
    logger = logging.getLogger(__name__)

    valid_vars = []
    problem_vars = []

    model_file_info = PluginStore.instance().get_plugin().model_file_info()

    for var_dict in mip_approved_variables:
        path_to_var = var_dict['output_dir']
        if os.path.isdir(path_to_var):
            valid_fname = functools.partial(model_file_info.is_relevant_for_archiving, request, )
            file_list = os.listdir(path_to_var)
            data_files = []
            if len(file_list) > 0:
                start_date, end_date = model_file_info.get_date_range(file_list, var_dict['frequency'])
                data_files = [os.path.join(path_to_var, fname) for fname in file_list if valid_fname(fname)]

            if data_files:
                df_str = '\n'.join(data_files)
                logger.debug('Found the following data files for the dataset {mip_table_id}/{variable_id}: \n{df}'
                             ''.format(df=df_str, **var_dict))

                var_dict.update({'mip_output_files': data_files, 'date_range': (start_date, end_date)})
                valid_vars += [var_dict]
            else:
                problem_vars += [var_dict]
        else:
            problem_vars += [var_dict]

    for var_dict in problem_vars:
        message = ('{mip_table_id}/{variable_id}: This variable does not have valid MIP output data files, '
                   'so no data will be archived for this variable.'.format(**var_dict))
        logger.critical(message)

    if len(valid_vars) == 0:
        message = 'No data found to archive.'
        logger.critical(message)
        raise NoDataToArchiveError(message)

    return valid_vars


def x_retrieve_file_paths__mutmut_17(mip_approved_variables: List[Dict[str, Any]], request: Request) -> list[dict[str, Any]]:
    """
    Return the full paths to the |output netCDF files| for the |MIP requested variables| specified
    by ``mip_requested_variables``.

    :param mip_approved_variables: A list of dictionaries, each dictionary containing all the information
        specific to one | MIP output variable| required to archive the relevant |output netCDF files|.
    :type mip_approved_variables: List[Dict[str, str]]
    :param request: The information about the request being processed by this package
    :type request: Request
    :return: The full paths to the |output netCDF files|.
    :rtype: List[str]
    """
    logger = logging.getLogger(__name__)

    valid_vars = []
    problem_vars = []

    model_file_info = PluginStore.instance().get_plugin().model_file_info()

    for var_dict in mip_approved_variables:
        path_to_var = var_dict['output_dir']
        if os.path.isdir(path_to_var):
            valid_fname = functools.partial(model_file_info.is_relevant_for_archiving, request, var_dict)
            file_list = None
            data_files = []
            if len(file_list) > 0:
                start_date, end_date = model_file_info.get_date_range(file_list, var_dict['frequency'])
                data_files = [os.path.join(path_to_var, fname) for fname in file_list if valid_fname(fname)]

            if data_files:
                df_str = '\n'.join(data_files)
                logger.debug('Found the following data files for the dataset {mip_table_id}/{variable_id}: \n{df}'
                             ''.format(df=df_str, **var_dict))

                var_dict.update({'mip_output_files': data_files, 'date_range': (start_date, end_date)})
                valid_vars += [var_dict]
            else:
                problem_vars += [var_dict]
        else:
            problem_vars += [var_dict]

    for var_dict in problem_vars:
        message = ('{mip_table_id}/{variable_id}: This variable does not have valid MIP output data files, '
                   'so no data will be archived for this variable.'.format(**var_dict))
        logger.critical(message)

    if len(valid_vars) == 0:
        message = 'No data found to archive.'
        logger.critical(message)
        raise NoDataToArchiveError(message)

    return valid_vars


def x_retrieve_file_paths__mutmut_18(mip_approved_variables: List[Dict[str, Any]], request: Request) -> list[dict[str, Any]]:
    """
    Return the full paths to the |output netCDF files| for the |MIP requested variables| specified
    by ``mip_requested_variables``.

    :param mip_approved_variables: A list of dictionaries, each dictionary containing all the information
        specific to one | MIP output variable| required to archive the relevant |output netCDF files|.
    :type mip_approved_variables: List[Dict[str, str]]
    :param request: The information about the request being processed by this package
    :type request: Request
    :return: The full paths to the |output netCDF files|.
    :rtype: List[str]
    """
    logger = logging.getLogger(__name__)

    valid_vars = []
    problem_vars = []

    model_file_info = PluginStore.instance().get_plugin().model_file_info()

    for var_dict in mip_approved_variables:
        path_to_var = var_dict['output_dir']
        if os.path.isdir(path_to_var):
            valid_fname = functools.partial(model_file_info.is_relevant_for_archiving, request, var_dict)
            file_list = os.listdir(None)
            data_files = []
            if len(file_list) > 0:
                start_date, end_date = model_file_info.get_date_range(file_list, var_dict['frequency'])
                data_files = [os.path.join(path_to_var, fname) for fname in file_list if valid_fname(fname)]

            if data_files:
                df_str = '\n'.join(data_files)
                logger.debug('Found the following data files for the dataset {mip_table_id}/{variable_id}: \n{df}'
                             ''.format(df=df_str, **var_dict))

                var_dict.update({'mip_output_files': data_files, 'date_range': (start_date, end_date)})
                valid_vars += [var_dict]
            else:
                problem_vars += [var_dict]
        else:
            problem_vars += [var_dict]

    for var_dict in problem_vars:
        message = ('{mip_table_id}/{variable_id}: This variable does not have valid MIP output data files, '
                   'so no data will be archived for this variable.'.format(**var_dict))
        logger.critical(message)

    if len(valid_vars) == 0:
        message = 'No data found to archive.'
        logger.critical(message)
        raise NoDataToArchiveError(message)

    return valid_vars


def x_retrieve_file_paths__mutmut_19(mip_approved_variables: List[Dict[str, Any]], request: Request) -> list[dict[str, Any]]:
    """
    Return the full paths to the |output netCDF files| for the |MIP requested variables| specified
    by ``mip_requested_variables``.

    :param mip_approved_variables: A list of dictionaries, each dictionary containing all the information
        specific to one | MIP output variable| required to archive the relevant |output netCDF files|.
    :type mip_approved_variables: List[Dict[str, str]]
    :param request: The information about the request being processed by this package
    :type request: Request
    :return: The full paths to the |output netCDF files|.
    :rtype: List[str]
    """
    logger = logging.getLogger(__name__)

    valid_vars = []
    problem_vars = []

    model_file_info = PluginStore.instance().get_plugin().model_file_info()

    for var_dict in mip_approved_variables:
        path_to_var = var_dict['output_dir']
        if os.path.isdir(path_to_var):
            valid_fname = functools.partial(model_file_info.is_relevant_for_archiving, request, var_dict)
            file_list = os.listdir(path_to_var)
            data_files = None
            if len(file_list) > 0:
                start_date, end_date = model_file_info.get_date_range(file_list, var_dict['frequency'])
                data_files = [os.path.join(path_to_var, fname) for fname in file_list if valid_fname(fname)]

            if data_files:
                df_str = '\n'.join(data_files)
                logger.debug('Found the following data files for the dataset {mip_table_id}/{variable_id}: \n{df}'
                             ''.format(df=df_str, **var_dict))

                var_dict.update({'mip_output_files': data_files, 'date_range': (start_date, end_date)})
                valid_vars += [var_dict]
            else:
                problem_vars += [var_dict]
        else:
            problem_vars += [var_dict]

    for var_dict in problem_vars:
        message = ('{mip_table_id}/{variable_id}: This variable does not have valid MIP output data files, '
                   'so no data will be archived for this variable.'.format(**var_dict))
        logger.critical(message)

    if len(valid_vars) == 0:
        message = 'No data found to archive.'
        logger.critical(message)
        raise NoDataToArchiveError(message)

    return valid_vars


def x_retrieve_file_paths__mutmut_20(mip_approved_variables: List[Dict[str, Any]], request: Request) -> list[dict[str, Any]]:
    """
    Return the full paths to the |output netCDF files| for the |MIP requested variables| specified
    by ``mip_requested_variables``.

    :param mip_approved_variables: A list of dictionaries, each dictionary containing all the information
        specific to one | MIP output variable| required to archive the relevant |output netCDF files|.
    :type mip_approved_variables: List[Dict[str, str]]
    :param request: The information about the request being processed by this package
    :type request: Request
    :return: The full paths to the |output netCDF files|.
    :rtype: List[str]
    """
    logger = logging.getLogger(__name__)

    valid_vars = []
    problem_vars = []

    model_file_info = PluginStore.instance().get_plugin().model_file_info()

    for var_dict in mip_approved_variables:
        path_to_var = var_dict['output_dir']
        if os.path.isdir(path_to_var):
            valid_fname = functools.partial(model_file_info.is_relevant_for_archiving, request, var_dict)
            file_list = os.listdir(path_to_var)
            data_files = []
            if len(file_list) >= 0:
                start_date, end_date = model_file_info.get_date_range(file_list, var_dict['frequency'])
                data_files = [os.path.join(path_to_var, fname) for fname in file_list if valid_fname(fname)]

            if data_files:
                df_str = '\n'.join(data_files)
                logger.debug('Found the following data files for the dataset {mip_table_id}/{variable_id}: \n{df}'
                             ''.format(df=df_str, **var_dict))

                var_dict.update({'mip_output_files': data_files, 'date_range': (start_date, end_date)})
                valid_vars += [var_dict]
            else:
                problem_vars += [var_dict]
        else:
            problem_vars += [var_dict]

    for var_dict in problem_vars:
        message = ('{mip_table_id}/{variable_id}: This variable does not have valid MIP output data files, '
                   'so no data will be archived for this variable.'.format(**var_dict))
        logger.critical(message)

    if len(valid_vars) == 0:
        message = 'No data found to archive.'
        logger.critical(message)
        raise NoDataToArchiveError(message)

    return valid_vars


def x_retrieve_file_paths__mutmut_21(mip_approved_variables: List[Dict[str, Any]], request: Request) -> list[dict[str, Any]]:
    """
    Return the full paths to the |output netCDF files| for the |MIP requested variables| specified
    by ``mip_requested_variables``.

    :param mip_approved_variables: A list of dictionaries, each dictionary containing all the information
        specific to one | MIP output variable| required to archive the relevant |output netCDF files|.
    :type mip_approved_variables: List[Dict[str, str]]
    :param request: The information about the request being processed by this package
    :type request: Request
    :return: The full paths to the |output netCDF files|.
    :rtype: List[str]
    """
    logger = logging.getLogger(__name__)

    valid_vars = []
    problem_vars = []

    model_file_info = PluginStore.instance().get_plugin().model_file_info()

    for var_dict in mip_approved_variables:
        path_to_var = var_dict['output_dir']
        if os.path.isdir(path_to_var):
            valid_fname = functools.partial(model_file_info.is_relevant_for_archiving, request, var_dict)
            file_list = os.listdir(path_to_var)
            data_files = []
            if len(file_list) > 1:
                start_date, end_date = model_file_info.get_date_range(file_list, var_dict['frequency'])
                data_files = [os.path.join(path_to_var, fname) for fname in file_list if valid_fname(fname)]

            if data_files:
                df_str = '\n'.join(data_files)
                logger.debug('Found the following data files for the dataset {mip_table_id}/{variable_id}: \n{df}'
                             ''.format(df=df_str, **var_dict))

                var_dict.update({'mip_output_files': data_files, 'date_range': (start_date, end_date)})
                valid_vars += [var_dict]
            else:
                problem_vars += [var_dict]
        else:
            problem_vars += [var_dict]

    for var_dict in problem_vars:
        message = ('{mip_table_id}/{variable_id}: This variable does not have valid MIP output data files, '
                   'so no data will be archived for this variable.'.format(**var_dict))
        logger.critical(message)

    if len(valid_vars) == 0:
        message = 'No data found to archive.'
        logger.critical(message)
        raise NoDataToArchiveError(message)

    return valid_vars


def x_retrieve_file_paths__mutmut_22(mip_approved_variables: List[Dict[str, Any]], request: Request) -> list[dict[str, Any]]:
    """
    Return the full paths to the |output netCDF files| for the |MIP requested variables| specified
    by ``mip_requested_variables``.

    :param mip_approved_variables: A list of dictionaries, each dictionary containing all the information
        specific to one | MIP output variable| required to archive the relevant |output netCDF files|.
    :type mip_approved_variables: List[Dict[str, str]]
    :param request: The information about the request being processed by this package
    :type request: Request
    :return: The full paths to the |output netCDF files|.
    :rtype: List[str]
    """
    logger = logging.getLogger(__name__)

    valid_vars = []
    problem_vars = []

    model_file_info = PluginStore.instance().get_plugin().model_file_info()

    for var_dict in mip_approved_variables:
        path_to_var = var_dict['output_dir']
        if os.path.isdir(path_to_var):
            valid_fname = functools.partial(model_file_info.is_relevant_for_archiving, request, var_dict)
            file_list = os.listdir(path_to_var)
            data_files = []
            if len(file_list) > 0:
                start_date, end_date = None
                data_files = [os.path.join(path_to_var, fname) for fname in file_list if valid_fname(fname)]

            if data_files:
                df_str = '\n'.join(data_files)
                logger.debug('Found the following data files for the dataset {mip_table_id}/{variable_id}: \n{df}'
                             ''.format(df=df_str, **var_dict))

                var_dict.update({'mip_output_files': data_files, 'date_range': (start_date, end_date)})
                valid_vars += [var_dict]
            else:
                problem_vars += [var_dict]
        else:
            problem_vars += [var_dict]

    for var_dict in problem_vars:
        message = ('{mip_table_id}/{variable_id}: This variable does not have valid MIP output data files, '
                   'so no data will be archived for this variable.'.format(**var_dict))
        logger.critical(message)

    if len(valid_vars) == 0:
        message = 'No data found to archive.'
        logger.critical(message)
        raise NoDataToArchiveError(message)

    return valid_vars


def x_retrieve_file_paths__mutmut_23(mip_approved_variables: List[Dict[str, Any]], request: Request) -> list[dict[str, Any]]:
    """
    Return the full paths to the |output netCDF files| for the |MIP requested variables| specified
    by ``mip_requested_variables``.

    :param mip_approved_variables: A list of dictionaries, each dictionary containing all the information
        specific to one | MIP output variable| required to archive the relevant |output netCDF files|.
    :type mip_approved_variables: List[Dict[str, str]]
    :param request: The information about the request being processed by this package
    :type request: Request
    :return: The full paths to the |output netCDF files|.
    :rtype: List[str]
    """
    logger = logging.getLogger(__name__)

    valid_vars = []
    problem_vars = []

    model_file_info = PluginStore.instance().get_plugin().model_file_info()

    for var_dict in mip_approved_variables:
        path_to_var = var_dict['output_dir']
        if os.path.isdir(path_to_var):
            valid_fname = functools.partial(model_file_info.is_relevant_for_archiving, request, var_dict)
            file_list = os.listdir(path_to_var)
            data_files = []
            if len(file_list) > 0:
                start_date, end_date = model_file_info.get_date_range(None, var_dict['frequency'])
                data_files = [os.path.join(path_to_var, fname) for fname in file_list if valid_fname(fname)]

            if data_files:
                df_str = '\n'.join(data_files)
                logger.debug('Found the following data files for the dataset {mip_table_id}/{variable_id}: \n{df}'
                             ''.format(df=df_str, **var_dict))

                var_dict.update({'mip_output_files': data_files, 'date_range': (start_date, end_date)})
                valid_vars += [var_dict]
            else:
                problem_vars += [var_dict]
        else:
            problem_vars += [var_dict]

    for var_dict in problem_vars:
        message = ('{mip_table_id}/{variable_id}: This variable does not have valid MIP output data files, '
                   'so no data will be archived for this variable.'.format(**var_dict))
        logger.critical(message)

    if len(valid_vars) == 0:
        message = 'No data found to archive.'
        logger.critical(message)
        raise NoDataToArchiveError(message)

    return valid_vars


def x_retrieve_file_paths__mutmut_24(mip_approved_variables: List[Dict[str, Any]], request: Request) -> list[dict[str, Any]]:
    """
    Return the full paths to the |output netCDF files| for the |MIP requested variables| specified
    by ``mip_requested_variables``.

    :param mip_approved_variables: A list of dictionaries, each dictionary containing all the information
        specific to one | MIP output variable| required to archive the relevant |output netCDF files|.
    :type mip_approved_variables: List[Dict[str, str]]
    :param request: The information about the request being processed by this package
    :type request: Request
    :return: The full paths to the |output netCDF files|.
    :rtype: List[str]
    """
    logger = logging.getLogger(__name__)

    valid_vars = []
    problem_vars = []

    model_file_info = PluginStore.instance().get_plugin().model_file_info()

    for var_dict in mip_approved_variables:
        path_to_var = var_dict['output_dir']
        if os.path.isdir(path_to_var):
            valid_fname = functools.partial(model_file_info.is_relevant_for_archiving, request, var_dict)
            file_list = os.listdir(path_to_var)
            data_files = []
            if len(file_list) > 0:
                start_date, end_date = model_file_info.get_date_range(file_list, None)
                data_files = [os.path.join(path_to_var, fname) for fname in file_list if valid_fname(fname)]

            if data_files:
                df_str = '\n'.join(data_files)
                logger.debug('Found the following data files for the dataset {mip_table_id}/{variable_id}: \n{df}'
                             ''.format(df=df_str, **var_dict))

                var_dict.update({'mip_output_files': data_files, 'date_range': (start_date, end_date)})
                valid_vars += [var_dict]
            else:
                problem_vars += [var_dict]
        else:
            problem_vars += [var_dict]

    for var_dict in problem_vars:
        message = ('{mip_table_id}/{variable_id}: This variable does not have valid MIP output data files, '
                   'so no data will be archived for this variable.'.format(**var_dict))
        logger.critical(message)

    if len(valid_vars) == 0:
        message = 'No data found to archive.'
        logger.critical(message)
        raise NoDataToArchiveError(message)

    return valid_vars


def x_retrieve_file_paths__mutmut_25(mip_approved_variables: List[Dict[str, Any]], request: Request) -> list[dict[str, Any]]:
    """
    Return the full paths to the |output netCDF files| for the |MIP requested variables| specified
    by ``mip_requested_variables``.

    :param mip_approved_variables: A list of dictionaries, each dictionary containing all the information
        specific to one | MIP output variable| required to archive the relevant |output netCDF files|.
    :type mip_approved_variables: List[Dict[str, str]]
    :param request: The information about the request being processed by this package
    :type request: Request
    :return: The full paths to the |output netCDF files|.
    :rtype: List[str]
    """
    logger = logging.getLogger(__name__)

    valid_vars = []
    problem_vars = []

    model_file_info = PluginStore.instance().get_plugin().model_file_info()

    for var_dict in mip_approved_variables:
        path_to_var = var_dict['output_dir']
        if os.path.isdir(path_to_var):
            valid_fname = functools.partial(model_file_info.is_relevant_for_archiving, request, var_dict)
            file_list = os.listdir(path_to_var)
            data_files = []
            if len(file_list) > 0:
                start_date, end_date = model_file_info.get_date_range(var_dict['frequency'])
                data_files = [os.path.join(path_to_var, fname) for fname in file_list if valid_fname(fname)]

            if data_files:
                df_str = '\n'.join(data_files)
                logger.debug('Found the following data files for the dataset {mip_table_id}/{variable_id}: \n{df}'
                             ''.format(df=df_str, **var_dict))

                var_dict.update({'mip_output_files': data_files, 'date_range': (start_date, end_date)})
                valid_vars += [var_dict]
            else:
                problem_vars += [var_dict]
        else:
            problem_vars += [var_dict]

    for var_dict in problem_vars:
        message = ('{mip_table_id}/{variable_id}: This variable does not have valid MIP output data files, '
                   'so no data will be archived for this variable.'.format(**var_dict))
        logger.critical(message)

    if len(valid_vars) == 0:
        message = 'No data found to archive.'
        logger.critical(message)
        raise NoDataToArchiveError(message)

    return valid_vars


def x_retrieve_file_paths__mutmut_26(mip_approved_variables: List[Dict[str, Any]], request: Request) -> list[dict[str, Any]]:
    """
    Return the full paths to the |output netCDF files| for the |MIP requested variables| specified
    by ``mip_requested_variables``.

    :param mip_approved_variables: A list of dictionaries, each dictionary containing all the information
        specific to one | MIP output variable| required to archive the relevant |output netCDF files|.
    :type mip_approved_variables: List[Dict[str, str]]
    :param request: The information about the request being processed by this package
    :type request: Request
    :return: The full paths to the |output netCDF files|.
    :rtype: List[str]
    """
    logger = logging.getLogger(__name__)

    valid_vars = []
    problem_vars = []

    model_file_info = PluginStore.instance().get_plugin().model_file_info()

    for var_dict in mip_approved_variables:
        path_to_var = var_dict['output_dir']
        if os.path.isdir(path_to_var):
            valid_fname = functools.partial(model_file_info.is_relevant_for_archiving, request, var_dict)
            file_list = os.listdir(path_to_var)
            data_files = []
            if len(file_list) > 0:
                start_date, end_date = model_file_info.get_date_range(file_list, )
                data_files = [os.path.join(path_to_var, fname) for fname in file_list if valid_fname(fname)]

            if data_files:
                df_str = '\n'.join(data_files)
                logger.debug('Found the following data files for the dataset {mip_table_id}/{variable_id}: \n{df}'
                             ''.format(df=df_str, **var_dict))

                var_dict.update({'mip_output_files': data_files, 'date_range': (start_date, end_date)})
                valid_vars += [var_dict]
            else:
                problem_vars += [var_dict]
        else:
            problem_vars += [var_dict]

    for var_dict in problem_vars:
        message = ('{mip_table_id}/{variable_id}: This variable does not have valid MIP output data files, '
                   'so no data will be archived for this variable.'.format(**var_dict))
        logger.critical(message)

    if len(valid_vars) == 0:
        message = 'No data found to archive.'
        logger.critical(message)
        raise NoDataToArchiveError(message)

    return valid_vars


def x_retrieve_file_paths__mutmut_27(mip_approved_variables: List[Dict[str, Any]], request: Request) -> list[dict[str, Any]]:
    """
    Return the full paths to the |output netCDF files| for the |MIP requested variables| specified
    by ``mip_requested_variables``.

    :param mip_approved_variables: A list of dictionaries, each dictionary containing all the information
        specific to one | MIP output variable| required to archive the relevant |output netCDF files|.
    :type mip_approved_variables: List[Dict[str, str]]
    :param request: The information about the request being processed by this package
    :type request: Request
    :return: The full paths to the |output netCDF files|.
    :rtype: List[str]
    """
    logger = logging.getLogger(__name__)

    valid_vars = []
    problem_vars = []

    model_file_info = PluginStore.instance().get_plugin().model_file_info()

    for var_dict in mip_approved_variables:
        path_to_var = var_dict['output_dir']
        if os.path.isdir(path_to_var):
            valid_fname = functools.partial(model_file_info.is_relevant_for_archiving, request, var_dict)
            file_list = os.listdir(path_to_var)
            data_files = []
            if len(file_list) > 0:
                start_date, end_date = model_file_info.get_date_range(file_list, var_dict['XXfrequencyXX'])
                data_files = [os.path.join(path_to_var, fname) for fname in file_list if valid_fname(fname)]

            if data_files:
                df_str = '\n'.join(data_files)
                logger.debug('Found the following data files for the dataset {mip_table_id}/{variable_id}: \n{df}'
                             ''.format(df=df_str, **var_dict))

                var_dict.update({'mip_output_files': data_files, 'date_range': (start_date, end_date)})
                valid_vars += [var_dict]
            else:
                problem_vars += [var_dict]
        else:
            problem_vars += [var_dict]

    for var_dict in problem_vars:
        message = ('{mip_table_id}/{variable_id}: This variable does not have valid MIP output data files, '
                   'so no data will be archived for this variable.'.format(**var_dict))
        logger.critical(message)

    if len(valid_vars) == 0:
        message = 'No data found to archive.'
        logger.critical(message)
        raise NoDataToArchiveError(message)

    return valid_vars


def x_retrieve_file_paths__mutmut_28(mip_approved_variables: List[Dict[str, Any]], request: Request) -> list[dict[str, Any]]:
    """
    Return the full paths to the |output netCDF files| for the |MIP requested variables| specified
    by ``mip_requested_variables``.

    :param mip_approved_variables: A list of dictionaries, each dictionary containing all the information
        specific to one | MIP output variable| required to archive the relevant |output netCDF files|.
    :type mip_approved_variables: List[Dict[str, str]]
    :param request: The information about the request being processed by this package
    :type request: Request
    :return: The full paths to the |output netCDF files|.
    :rtype: List[str]
    """
    logger = logging.getLogger(__name__)

    valid_vars = []
    problem_vars = []

    model_file_info = PluginStore.instance().get_plugin().model_file_info()

    for var_dict in mip_approved_variables:
        path_to_var = var_dict['output_dir']
        if os.path.isdir(path_to_var):
            valid_fname = functools.partial(model_file_info.is_relevant_for_archiving, request, var_dict)
            file_list = os.listdir(path_to_var)
            data_files = []
            if len(file_list) > 0:
                start_date, end_date = model_file_info.get_date_range(file_list, var_dict['FREQUENCY'])
                data_files = [os.path.join(path_to_var, fname) for fname in file_list if valid_fname(fname)]

            if data_files:
                df_str = '\n'.join(data_files)
                logger.debug('Found the following data files for the dataset {mip_table_id}/{variable_id}: \n{df}'
                             ''.format(df=df_str, **var_dict))

                var_dict.update({'mip_output_files': data_files, 'date_range': (start_date, end_date)})
                valid_vars += [var_dict]
            else:
                problem_vars += [var_dict]
        else:
            problem_vars += [var_dict]

    for var_dict in problem_vars:
        message = ('{mip_table_id}/{variable_id}: This variable does not have valid MIP output data files, '
                   'so no data will be archived for this variable.'.format(**var_dict))
        logger.critical(message)

    if len(valid_vars) == 0:
        message = 'No data found to archive.'
        logger.critical(message)
        raise NoDataToArchiveError(message)

    return valid_vars


def x_retrieve_file_paths__mutmut_29(mip_approved_variables: List[Dict[str, Any]], request: Request) -> list[dict[str, Any]]:
    """
    Return the full paths to the |output netCDF files| for the |MIP requested variables| specified
    by ``mip_requested_variables``.

    :param mip_approved_variables: A list of dictionaries, each dictionary containing all the information
        specific to one | MIP output variable| required to archive the relevant |output netCDF files|.
    :type mip_approved_variables: List[Dict[str, str]]
    :param request: The information about the request being processed by this package
    :type request: Request
    :return: The full paths to the |output netCDF files|.
    :rtype: List[str]
    """
    logger = logging.getLogger(__name__)

    valid_vars = []
    problem_vars = []

    model_file_info = PluginStore.instance().get_plugin().model_file_info()

    for var_dict in mip_approved_variables:
        path_to_var = var_dict['output_dir']
        if os.path.isdir(path_to_var):
            valid_fname = functools.partial(model_file_info.is_relevant_for_archiving, request, var_dict)
            file_list = os.listdir(path_to_var)
            data_files = []
            if len(file_list) > 0:
                start_date, end_date = model_file_info.get_date_range(file_list, var_dict['frequency'])
                data_files = None

            if data_files:
                df_str = '\n'.join(data_files)
                logger.debug('Found the following data files for the dataset {mip_table_id}/{variable_id}: \n{df}'
                             ''.format(df=df_str, **var_dict))

                var_dict.update({'mip_output_files': data_files, 'date_range': (start_date, end_date)})
                valid_vars += [var_dict]
            else:
                problem_vars += [var_dict]
        else:
            problem_vars += [var_dict]

    for var_dict in problem_vars:
        message = ('{mip_table_id}/{variable_id}: This variable does not have valid MIP output data files, '
                   'so no data will be archived for this variable.'.format(**var_dict))
        logger.critical(message)

    if len(valid_vars) == 0:
        message = 'No data found to archive.'
        logger.critical(message)
        raise NoDataToArchiveError(message)

    return valid_vars


def x_retrieve_file_paths__mutmut_30(mip_approved_variables: List[Dict[str, Any]], request: Request) -> list[dict[str, Any]]:
    """
    Return the full paths to the |output netCDF files| for the |MIP requested variables| specified
    by ``mip_requested_variables``.

    :param mip_approved_variables: A list of dictionaries, each dictionary containing all the information
        specific to one | MIP output variable| required to archive the relevant |output netCDF files|.
    :type mip_approved_variables: List[Dict[str, str]]
    :param request: The information about the request being processed by this package
    :type request: Request
    :return: The full paths to the |output netCDF files|.
    :rtype: List[str]
    """
    logger = logging.getLogger(__name__)

    valid_vars = []
    problem_vars = []

    model_file_info = PluginStore.instance().get_plugin().model_file_info()

    for var_dict in mip_approved_variables:
        path_to_var = var_dict['output_dir']
        if os.path.isdir(path_to_var):
            valid_fname = functools.partial(model_file_info.is_relevant_for_archiving, request, var_dict)
            file_list = os.listdir(path_to_var)
            data_files = []
            if len(file_list) > 0:
                start_date, end_date = model_file_info.get_date_range(file_list, var_dict['frequency'])
                data_files = [os.path.join(None, fname) for fname in file_list if valid_fname(fname)]

            if data_files:
                df_str = '\n'.join(data_files)
                logger.debug('Found the following data files for the dataset {mip_table_id}/{variable_id}: \n{df}'
                             ''.format(df=df_str, **var_dict))

                var_dict.update({'mip_output_files': data_files, 'date_range': (start_date, end_date)})
                valid_vars += [var_dict]
            else:
                problem_vars += [var_dict]
        else:
            problem_vars += [var_dict]

    for var_dict in problem_vars:
        message = ('{mip_table_id}/{variable_id}: This variable does not have valid MIP output data files, '
                   'so no data will be archived for this variable.'.format(**var_dict))
        logger.critical(message)

    if len(valid_vars) == 0:
        message = 'No data found to archive.'
        logger.critical(message)
        raise NoDataToArchiveError(message)

    return valid_vars


def x_retrieve_file_paths__mutmut_31(mip_approved_variables: List[Dict[str, Any]], request: Request) -> list[dict[str, Any]]:
    """
    Return the full paths to the |output netCDF files| for the |MIP requested variables| specified
    by ``mip_requested_variables``.

    :param mip_approved_variables: A list of dictionaries, each dictionary containing all the information
        specific to one | MIP output variable| required to archive the relevant |output netCDF files|.
    :type mip_approved_variables: List[Dict[str, str]]
    :param request: The information about the request being processed by this package
    :type request: Request
    :return: The full paths to the |output netCDF files|.
    :rtype: List[str]
    """
    logger = logging.getLogger(__name__)

    valid_vars = []
    problem_vars = []

    model_file_info = PluginStore.instance().get_plugin().model_file_info()

    for var_dict in mip_approved_variables:
        path_to_var = var_dict['output_dir']
        if os.path.isdir(path_to_var):
            valid_fname = functools.partial(model_file_info.is_relevant_for_archiving, request, var_dict)
            file_list = os.listdir(path_to_var)
            data_files = []
            if len(file_list) > 0:
                start_date, end_date = model_file_info.get_date_range(file_list, var_dict['frequency'])
                data_files = [os.path.join(path_to_var, None) for fname in file_list if valid_fname(fname)]

            if data_files:
                df_str = '\n'.join(data_files)
                logger.debug('Found the following data files for the dataset {mip_table_id}/{variable_id}: \n{df}'
                             ''.format(df=df_str, **var_dict))

                var_dict.update({'mip_output_files': data_files, 'date_range': (start_date, end_date)})
                valid_vars += [var_dict]
            else:
                problem_vars += [var_dict]
        else:
            problem_vars += [var_dict]

    for var_dict in problem_vars:
        message = ('{mip_table_id}/{variable_id}: This variable does not have valid MIP output data files, '
                   'so no data will be archived for this variable.'.format(**var_dict))
        logger.critical(message)

    if len(valid_vars) == 0:
        message = 'No data found to archive.'
        logger.critical(message)
        raise NoDataToArchiveError(message)

    return valid_vars


def x_retrieve_file_paths__mutmut_32(mip_approved_variables: List[Dict[str, Any]], request: Request) -> list[dict[str, Any]]:
    """
    Return the full paths to the |output netCDF files| for the |MIP requested variables| specified
    by ``mip_requested_variables``.

    :param mip_approved_variables: A list of dictionaries, each dictionary containing all the information
        specific to one | MIP output variable| required to archive the relevant |output netCDF files|.
    :type mip_approved_variables: List[Dict[str, str]]
    :param request: The information about the request being processed by this package
    :type request: Request
    :return: The full paths to the |output netCDF files|.
    :rtype: List[str]
    """
    logger = logging.getLogger(__name__)

    valid_vars = []
    problem_vars = []

    model_file_info = PluginStore.instance().get_plugin().model_file_info()

    for var_dict in mip_approved_variables:
        path_to_var = var_dict['output_dir']
        if os.path.isdir(path_to_var):
            valid_fname = functools.partial(model_file_info.is_relevant_for_archiving, request, var_dict)
            file_list = os.listdir(path_to_var)
            data_files = []
            if len(file_list) > 0:
                start_date, end_date = model_file_info.get_date_range(file_list, var_dict['frequency'])
                data_files = [os.path.join(fname) for fname in file_list if valid_fname(fname)]

            if data_files:
                df_str = '\n'.join(data_files)
                logger.debug('Found the following data files for the dataset {mip_table_id}/{variable_id}: \n{df}'
                             ''.format(df=df_str, **var_dict))

                var_dict.update({'mip_output_files': data_files, 'date_range': (start_date, end_date)})
                valid_vars += [var_dict]
            else:
                problem_vars += [var_dict]
        else:
            problem_vars += [var_dict]

    for var_dict in problem_vars:
        message = ('{mip_table_id}/{variable_id}: This variable does not have valid MIP output data files, '
                   'so no data will be archived for this variable.'.format(**var_dict))
        logger.critical(message)

    if len(valid_vars) == 0:
        message = 'No data found to archive.'
        logger.critical(message)
        raise NoDataToArchiveError(message)

    return valid_vars


def x_retrieve_file_paths__mutmut_33(mip_approved_variables: List[Dict[str, Any]], request: Request) -> list[dict[str, Any]]:
    """
    Return the full paths to the |output netCDF files| for the |MIP requested variables| specified
    by ``mip_requested_variables``.

    :param mip_approved_variables: A list of dictionaries, each dictionary containing all the information
        specific to one | MIP output variable| required to archive the relevant |output netCDF files|.
    :type mip_approved_variables: List[Dict[str, str]]
    :param request: The information about the request being processed by this package
    :type request: Request
    :return: The full paths to the |output netCDF files|.
    :rtype: List[str]
    """
    logger = logging.getLogger(__name__)

    valid_vars = []
    problem_vars = []

    model_file_info = PluginStore.instance().get_plugin().model_file_info()

    for var_dict in mip_approved_variables:
        path_to_var = var_dict['output_dir']
        if os.path.isdir(path_to_var):
            valid_fname = functools.partial(model_file_info.is_relevant_for_archiving, request, var_dict)
            file_list = os.listdir(path_to_var)
            data_files = []
            if len(file_list) > 0:
                start_date, end_date = model_file_info.get_date_range(file_list, var_dict['frequency'])
                data_files = [os.path.join(path_to_var, ) for fname in file_list if valid_fname(fname)]

            if data_files:
                df_str = '\n'.join(data_files)
                logger.debug('Found the following data files for the dataset {mip_table_id}/{variable_id}: \n{df}'
                             ''.format(df=df_str, **var_dict))

                var_dict.update({'mip_output_files': data_files, 'date_range': (start_date, end_date)})
                valid_vars += [var_dict]
            else:
                problem_vars += [var_dict]
        else:
            problem_vars += [var_dict]

    for var_dict in problem_vars:
        message = ('{mip_table_id}/{variable_id}: This variable does not have valid MIP output data files, '
                   'so no data will be archived for this variable.'.format(**var_dict))
        logger.critical(message)

    if len(valid_vars) == 0:
        message = 'No data found to archive.'
        logger.critical(message)
        raise NoDataToArchiveError(message)

    return valid_vars


def x_retrieve_file_paths__mutmut_34(mip_approved_variables: List[Dict[str, Any]], request: Request) -> list[dict[str, Any]]:
    """
    Return the full paths to the |output netCDF files| for the |MIP requested variables| specified
    by ``mip_requested_variables``.

    :param mip_approved_variables: A list of dictionaries, each dictionary containing all the information
        specific to one | MIP output variable| required to archive the relevant |output netCDF files|.
    :type mip_approved_variables: List[Dict[str, str]]
    :param request: The information about the request being processed by this package
    :type request: Request
    :return: The full paths to the |output netCDF files|.
    :rtype: List[str]
    """
    logger = logging.getLogger(__name__)

    valid_vars = []
    problem_vars = []

    model_file_info = PluginStore.instance().get_plugin().model_file_info()

    for var_dict in mip_approved_variables:
        path_to_var = var_dict['output_dir']
        if os.path.isdir(path_to_var):
            valid_fname = functools.partial(model_file_info.is_relevant_for_archiving, request, var_dict)
            file_list = os.listdir(path_to_var)
            data_files = []
            if len(file_list) > 0:
                start_date, end_date = model_file_info.get_date_range(file_list, var_dict['frequency'])
                data_files = [os.path.join(path_to_var, fname) for fname in file_list if valid_fname(None)]

            if data_files:
                df_str = '\n'.join(data_files)
                logger.debug('Found the following data files for the dataset {mip_table_id}/{variable_id}: \n{df}'
                             ''.format(df=df_str, **var_dict))

                var_dict.update({'mip_output_files': data_files, 'date_range': (start_date, end_date)})
                valid_vars += [var_dict]
            else:
                problem_vars += [var_dict]
        else:
            problem_vars += [var_dict]

    for var_dict in problem_vars:
        message = ('{mip_table_id}/{variable_id}: This variable does not have valid MIP output data files, '
                   'so no data will be archived for this variable.'.format(**var_dict))
        logger.critical(message)

    if len(valid_vars) == 0:
        message = 'No data found to archive.'
        logger.critical(message)
        raise NoDataToArchiveError(message)

    return valid_vars


def x_retrieve_file_paths__mutmut_35(mip_approved_variables: List[Dict[str, Any]], request: Request) -> list[dict[str, Any]]:
    """
    Return the full paths to the |output netCDF files| for the |MIP requested variables| specified
    by ``mip_requested_variables``.

    :param mip_approved_variables: A list of dictionaries, each dictionary containing all the information
        specific to one | MIP output variable| required to archive the relevant |output netCDF files|.
    :type mip_approved_variables: List[Dict[str, str]]
    :param request: The information about the request being processed by this package
    :type request: Request
    :return: The full paths to the |output netCDF files|.
    :rtype: List[str]
    """
    logger = logging.getLogger(__name__)

    valid_vars = []
    problem_vars = []

    model_file_info = PluginStore.instance().get_plugin().model_file_info()

    for var_dict in mip_approved_variables:
        path_to_var = var_dict['output_dir']
        if os.path.isdir(path_to_var):
            valid_fname = functools.partial(model_file_info.is_relevant_for_archiving, request, var_dict)
            file_list = os.listdir(path_to_var)
            data_files = []
            if len(file_list) > 0:
                start_date, end_date = model_file_info.get_date_range(file_list, var_dict['frequency'])
                data_files = [os.path.join(path_to_var, fname) for fname in file_list if valid_fname(fname)]

            if data_files:
                df_str = None
                logger.debug('Found the following data files for the dataset {mip_table_id}/{variable_id}: \n{df}'
                             ''.format(df=df_str, **var_dict))

                var_dict.update({'mip_output_files': data_files, 'date_range': (start_date, end_date)})
                valid_vars += [var_dict]
            else:
                problem_vars += [var_dict]
        else:
            problem_vars += [var_dict]

    for var_dict in problem_vars:
        message = ('{mip_table_id}/{variable_id}: This variable does not have valid MIP output data files, '
                   'so no data will be archived for this variable.'.format(**var_dict))
        logger.critical(message)

    if len(valid_vars) == 0:
        message = 'No data found to archive.'
        logger.critical(message)
        raise NoDataToArchiveError(message)

    return valid_vars


def x_retrieve_file_paths__mutmut_36(mip_approved_variables: List[Dict[str, Any]], request: Request) -> list[dict[str, Any]]:
    """
    Return the full paths to the |output netCDF files| for the |MIP requested variables| specified
    by ``mip_requested_variables``.

    :param mip_approved_variables: A list of dictionaries, each dictionary containing all the information
        specific to one | MIP output variable| required to archive the relevant |output netCDF files|.
    :type mip_approved_variables: List[Dict[str, str]]
    :param request: The information about the request being processed by this package
    :type request: Request
    :return: The full paths to the |output netCDF files|.
    :rtype: List[str]
    """
    logger = logging.getLogger(__name__)

    valid_vars = []
    problem_vars = []

    model_file_info = PluginStore.instance().get_plugin().model_file_info()

    for var_dict in mip_approved_variables:
        path_to_var = var_dict['output_dir']
        if os.path.isdir(path_to_var):
            valid_fname = functools.partial(model_file_info.is_relevant_for_archiving, request, var_dict)
            file_list = os.listdir(path_to_var)
            data_files = []
            if len(file_list) > 0:
                start_date, end_date = model_file_info.get_date_range(file_list, var_dict['frequency'])
                data_files = [os.path.join(path_to_var, fname) for fname in file_list if valid_fname(fname)]

            if data_files:
                df_str = '\n'.join(None)
                logger.debug('Found the following data files for the dataset {mip_table_id}/{variable_id}: \n{df}'
                             ''.format(df=df_str, **var_dict))

                var_dict.update({'mip_output_files': data_files, 'date_range': (start_date, end_date)})
                valid_vars += [var_dict]
            else:
                problem_vars += [var_dict]
        else:
            problem_vars += [var_dict]

    for var_dict in problem_vars:
        message = ('{mip_table_id}/{variable_id}: This variable does not have valid MIP output data files, '
                   'so no data will be archived for this variable.'.format(**var_dict))
        logger.critical(message)

    if len(valid_vars) == 0:
        message = 'No data found to archive.'
        logger.critical(message)
        raise NoDataToArchiveError(message)

    return valid_vars


def x_retrieve_file_paths__mutmut_37(mip_approved_variables: List[Dict[str, Any]], request: Request) -> list[dict[str, Any]]:
    """
    Return the full paths to the |output netCDF files| for the |MIP requested variables| specified
    by ``mip_requested_variables``.

    :param mip_approved_variables: A list of dictionaries, each dictionary containing all the information
        specific to one | MIP output variable| required to archive the relevant |output netCDF files|.
    :type mip_approved_variables: List[Dict[str, str]]
    :param request: The information about the request being processed by this package
    :type request: Request
    :return: The full paths to the |output netCDF files|.
    :rtype: List[str]
    """
    logger = logging.getLogger(__name__)

    valid_vars = []
    problem_vars = []

    model_file_info = PluginStore.instance().get_plugin().model_file_info()

    for var_dict in mip_approved_variables:
        path_to_var = var_dict['output_dir']
        if os.path.isdir(path_to_var):
            valid_fname = functools.partial(model_file_info.is_relevant_for_archiving, request, var_dict)
            file_list = os.listdir(path_to_var)
            data_files = []
            if len(file_list) > 0:
                start_date, end_date = model_file_info.get_date_range(file_list, var_dict['frequency'])
                data_files = [os.path.join(path_to_var, fname) for fname in file_list if valid_fname(fname)]

            if data_files:
                df_str = 'XX\nXX'.join(data_files)
                logger.debug('Found the following data files for the dataset {mip_table_id}/{variable_id}: \n{df}'
                             ''.format(df=df_str, **var_dict))

                var_dict.update({'mip_output_files': data_files, 'date_range': (start_date, end_date)})
                valid_vars += [var_dict]
            else:
                problem_vars += [var_dict]
        else:
            problem_vars += [var_dict]

    for var_dict in problem_vars:
        message = ('{mip_table_id}/{variable_id}: This variable does not have valid MIP output data files, '
                   'so no data will be archived for this variable.'.format(**var_dict))
        logger.critical(message)

    if len(valid_vars) == 0:
        message = 'No data found to archive.'
        logger.critical(message)
        raise NoDataToArchiveError(message)

    return valid_vars


def x_retrieve_file_paths__mutmut_38(mip_approved_variables: List[Dict[str, Any]], request: Request) -> list[dict[str, Any]]:
    """
    Return the full paths to the |output netCDF files| for the |MIP requested variables| specified
    by ``mip_requested_variables``.

    :param mip_approved_variables: A list of dictionaries, each dictionary containing all the information
        specific to one | MIP output variable| required to archive the relevant |output netCDF files|.
    :type mip_approved_variables: List[Dict[str, str]]
    :param request: The information about the request being processed by this package
    :type request: Request
    :return: The full paths to the |output netCDF files|.
    :rtype: List[str]
    """
    logger = logging.getLogger(__name__)

    valid_vars = []
    problem_vars = []

    model_file_info = PluginStore.instance().get_plugin().model_file_info()

    for var_dict in mip_approved_variables:
        path_to_var = var_dict['output_dir']
        if os.path.isdir(path_to_var):
            valid_fname = functools.partial(model_file_info.is_relevant_for_archiving, request, var_dict)
            file_list = os.listdir(path_to_var)
            data_files = []
            if len(file_list) > 0:
                start_date, end_date = model_file_info.get_date_range(file_list, var_dict['frequency'])
                data_files = [os.path.join(path_to_var, fname) for fname in file_list if valid_fname(fname)]

            if data_files:
                df_str = '\n'.join(data_files)
                logger.debug(None)

                var_dict.update({'mip_output_files': data_files, 'date_range': (start_date, end_date)})
                valid_vars += [var_dict]
            else:
                problem_vars += [var_dict]
        else:
            problem_vars += [var_dict]

    for var_dict in problem_vars:
        message = ('{mip_table_id}/{variable_id}: This variable does not have valid MIP output data files, '
                   'so no data will be archived for this variable.'.format(**var_dict))
        logger.critical(message)

    if len(valid_vars) == 0:
        message = 'No data found to archive.'
        logger.critical(message)
        raise NoDataToArchiveError(message)

    return valid_vars


def x_retrieve_file_paths__mutmut_39(mip_approved_variables: List[Dict[str, Any]], request: Request) -> list[dict[str, Any]]:
    """
    Return the full paths to the |output netCDF files| for the |MIP requested variables| specified
    by ``mip_requested_variables``.

    :param mip_approved_variables: A list of dictionaries, each dictionary containing all the information
        specific to one | MIP output variable| required to archive the relevant |output netCDF files|.
    :type mip_approved_variables: List[Dict[str, str]]
    :param request: The information about the request being processed by this package
    :type request: Request
    :return: The full paths to the |output netCDF files|.
    :rtype: List[str]
    """
    logger = logging.getLogger(__name__)

    valid_vars = []
    problem_vars = []

    model_file_info = PluginStore.instance().get_plugin().model_file_info()

    for var_dict in mip_approved_variables:
        path_to_var = var_dict['output_dir']
        if os.path.isdir(path_to_var):
            valid_fname = functools.partial(model_file_info.is_relevant_for_archiving, request, var_dict)
            file_list = os.listdir(path_to_var)
            data_files = []
            if len(file_list) > 0:
                start_date, end_date = model_file_info.get_date_range(file_list, var_dict['frequency'])
                data_files = [os.path.join(path_to_var, fname) for fname in file_list if valid_fname(fname)]

            if data_files:
                df_str = '\n'.join(data_files)
                logger.debug('Found the following data files for the dataset {mip_table_id}/{variable_id}: \n{df}'
                             ''.format(df=None, **var_dict))

                var_dict.update({'mip_output_files': data_files, 'date_range': (start_date, end_date)})
                valid_vars += [var_dict]
            else:
                problem_vars += [var_dict]
        else:
            problem_vars += [var_dict]

    for var_dict in problem_vars:
        message = ('{mip_table_id}/{variable_id}: This variable does not have valid MIP output data files, '
                   'so no data will be archived for this variable.'.format(**var_dict))
        logger.critical(message)

    if len(valid_vars) == 0:
        message = 'No data found to archive.'
        logger.critical(message)
        raise NoDataToArchiveError(message)

    return valid_vars


def x_retrieve_file_paths__mutmut_40(mip_approved_variables: List[Dict[str, Any]], request: Request) -> list[dict[str, Any]]:
    """
    Return the full paths to the |output netCDF files| for the |MIP requested variables| specified
    by ``mip_requested_variables``.

    :param mip_approved_variables: A list of dictionaries, each dictionary containing all the information
        specific to one | MIP output variable| required to archive the relevant |output netCDF files|.
    :type mip_approved_variables: List[Dict[str, str]]
    :param request: The information about the request being processed by this package
    :type request: Request
    :return: The full paths to the |output netCDF files|.
    :rtype: List[str]
    """
    logger = logging.getLogger(__name__)

    valid_vars = []
    problem_vars = []

    model_file_info = PluginStore.instance().get_plugin().model_file_info()

    for var_dict in mip_approved_variables:
        path_to_var = var_dict['output_dir']
        if os.path.isdir(path_to_var):
            valid_fname = functools.partial(model_file_info.is_relevant_for_archiving, request, var_dict)
            file_list = os.listdir(path_to_var)
            data_files = []
            if len(file_list) > 0:
                start_date, end_date = model_file_info.get_date_range(file_list, var_dict['frequency'])
                data_files = [os.path.join(path_to_var, fname) for fname in file_list if valid_fname(fname)]

            if data_files:
                df_str = '\n'.join(data_files)
                logger.debug('Found the following data files for the dataset {mip_table_id}/{variable_id}: \n{df}'
                             ''.format(**var_dict))

                var_dict.update({'mip_output_files': data_files, 'date_range': (start_date, end_date)})
                valid_vars += [var_dict]
            else:
                problem_vars += [var_dict]
        else:
            problem_vars += [var_dict]

    for var_dict in problem_vars:
        message = ('{mip_table_id}/{variable_id}: This variable does not have valid MIP output data files, '
                   'so no data will be archived for this variable.'.format(**var_dict))
        logger.critical(message)

    if len(valid_vars) == 0:
        message = 'No data found to archive.'
        logger.critical(message)
        raise NoDataToArchiveError(message)

    return valid_vars


def x_retrieve_file_paths__mutmut_41(mip_approved_variables: List[Dict[str, Any]], request: Request) -> list[dict[str, Any]]:
    """
    Return the full paths to the |output netCDF files| for the |MIP requested variables| specified
    by ``mip_requested_variables``.

    :param mip_approved_variables: A list of dictionaries, each dictionary containing all the information
        specific to one | MIP output variable| required to archive the relevant |output netCDF files|.
    :type mip_approved_variables: List[Dict[str, str]]
    :param request: The information about the request being processed by this package
    :type request: Request
    :return: The full paths to the |output netCDF files|.
    :rtype: List[str]
    """
    logger = logging.getLogger(__name__)

    valid_vars = []
    problem_vars = []

    model_file_info = PluginStore.instance().get_plugin().model_file_info()

    for var_dict in mip_approved_variables:
        path_to_var = var_dict['output_dir']
        if os.path.isdir(path_to_var):
            valid_fname = functools.partial(model_file_info.is_relevant_for_archiving, request, var_dict)
            file_list = os.listdir(path_to_var)
            data_files = []
            if len(file_list) > 0:
                start_date, end_date = model_file_info.get_date_range(file_list, var_dict['frequency'])
                data_files = [os.path.join(path_to_var, fname) for fname in file_list if valid_fname(fname)]

            if data_files:
                df_str = '\n'.join(data_files)
                logger.debug('Found the following data files for the dataset {mip_table_id}/{variable_id}: \n{df}'
                             ''.format(df=df_str, ))

                var_dict.update({'mip_output_files': data_files, 'date_range': (start_date, end_date)})
                valid_vars += [var_dict]
            else:
                problem_vars += [var_dict]
        else:
            problem_vars += [var_dict]

    for var_dict in problem_vars:
        message = ('{mip_table_id}/{variable_id}: This variable does not have valid MIP output data files, '
                   'so no data will be archived for this variable.'.format(**var_dict))
        logger.critical(message)

    if len(valid_vars) == 0:
        message = 'No data found to archive.'
        logger.critical(message)
        raise NoDataToArchiveError(message)

    return valid_vars


def x_retrieve_file_paths__mutmut_42(mip_approved_variables: List[Dict[str, Any]], request: Request) -> list[dict[str, Any]]:
    """
    Return the full paths to the |output netCDF files| for the |MIP requested variables| specified
    by ``mip_requested_variables``.

    :param mip_approved_variables: A list of dictionaries, each dictionary containing all the information
        specific to one | MIP output variable| required to archive the relevant |output netCDF files|.
    :type mip_approved_variables: List[Dict[str, str]]
    :param request: The information about the request being processed by this package
    :type request: Request
    :return: The full paths to the |output netCDF files|.
    :rtype: List[str]
    """
    logger = logging.getLogger(__name__)

    valid_vars = []
    problem_vars = []

    model_file_info = PluginStore.instance().get_plugin().model_file_info()

    for var_dict in mip_approved_variables:
        path_to_var = var_dict['output_dir']
        if os.path.isdir(path_to_var):
            valid_fname = functools.partial(model_file_info.is_relevant_for_archiving, request, var_dict)
            file_list = os.listdir(path_to_var)
            data_files = []
            if len(file_list) > 0:
                start_date, end_date = model_file_info.get_date_range(file_list, var_dict['frequency'])
                data_files = [os.path.join(path_to_var, fname) for fname in file_list if valid_fname(fname)]

            if data_files:
                df_str = '\n'.join(data_files)
                logger.debug('XXFound the following data files for the dataset {mip_table_id}/{variable_id}: \n{df}XX'
                             ''.format(df=df_str, **var_dict))

                var_dict.update({'mip_output_files': data_files, 'date_range': (start_date, end_date)})
                valid_vars += [var_dict]
            else:
                problem_vars += [var_dict]
        else:
            problem_vars += [var_dict]

    for var_dict in problem_vars:
        message = ('{mip_table_id}/{variable_id}: This variable does not have valid MIP output data files, '
                   'so no data will be archived for this variable.'.format(**var_dict))
        logger.critical(message)

    if len(valid_vars) == 0:
        message = 'No data found to archive.'
        logger.critical(message)
        raise NoDataToArchiveError(message)

    return valid_vars


def x_retrieve_file_paths__mutmut_43(mip_approved_variables: List[Dict[str, Any]], request: Request) -> list[dict[str, Any]]:
    """
    Return the full paths to the |output netCDF files| for the |MIP requested variables| specified
    by ``mip_requested_variables``.

    :param mip_approved_variables: A list of dictionaries, each dictionary containing all the information
        specific to one | MIP output variable| required to archive the relevant |output netCDF files|.
    :type mip_approved_variables: List[Dict[str, str]]
    :param request: The information about the request being processed by this package
    :type request: Request
    :return: The full paths to the |output netCDF files|.
    :rtype: List[str]
    """
    logger = logging.getLogger(__name__)

    valid_vars = []
    problem_vars = []

    model_file_info = PluginStore.instance().get_plugin().model_file_info()

    for var_dict in mip_approved_variables:
        path_to_var = var_dict['output_dir']
        if os.path.isdir(path_to_var):
            valid_fname = functools.partial(model_file_info.is_relevant_for_archiving, request, var_dict)
            file_list = os.listdir(path_to_var)
            data_files = []
            if len(file_list) > 0:
                start_date, end_date = model_file_info.get_date_range(file_list, var_dict['frequency'])
                data_files = [os.path.join(path_to_var, fname) for fname in file_list if valid_fname(fname)]

            if data_files:
                df_str = '\n'.join(data_files)
                logger.debug('found the following data files for the dataset {mip_table_id}/{variable_id}: \n{df}'
                             ''.format(df=df_str, **var_dict))

                var_dict.update({'mip_output_files': data_files, 'date_range': (start_date, end_date)})
                valid_vars += [var_dict]
            else:
                problem_vars += [var_dict]
        else:
            problem_vars += [var_dict]

    for var_dict in problem_vars:
        message = ('{mip_table_id}/{variable_id}: This variable does not have valid MIP output data files, '
                   'so no data will be archived for this variable.'.format(**var_dict))
        logger.critical(message)

    if len(valid_vars) == 0:
        message = 'No data found to archive.'
        logger.critical(message)
        raise NoDataToArchiveError(message)

    return valid_vars


def x_retrieve_file_paths__mutmut_44(mip_approved_variables: List[Dict[str, Any]], request: Request) -> list[dict[str, Any]]:
    """
    Return the full paths to the |output netCDF files| for the |MIP requested variables| specified
    by ``mip_requested_variables``.

    :param mip_approved_variables: A list of dictionaries, each dictionary containing all the information
        specific to one | MIP output variable| required to archive the relevant |output netCDF files|.
    :type mip_approved_variables: List[Dict[str, str]]
    :param request: The information about the request being processed by this package
    :type request: Request
    :return: The full paths to the |output netCDF files|.
    :rtype: List[str]
    """
    logger = logging.getLogger(__name__)

    valid_vars = []
    problem_vars = []

    model_file_info = PluginStore.instance().get_plugin().model_file_info()

    for var_dict in mip_approved_variables:
        path_to_var = var_dict['output_dir']
        if os.path.isdir(path_to_var):
            valid_fname = functools.partial(model_file_info.is_relevant_for_archiving, request, var_dict)
            file_list = os.listdir(path_to_var)
            data_files = []
            if len(file_list) > 0:
                start_date, end_date = model_file_info.get_date_range(file_list, var_dict['frequency'])
                data_files = [os.path.join(path_to_var, fname) for fname in file_list if valid_fname(fname)]

            if data_files:
                df_str = '\n'.join(data_files)
                logger.debug('FOUND THE FOLLOWING DATA FILES FOR THE DATASET {MIP_TABLE_ID}/{VARIABLE_ID}: \n{DF}'
                             ''.format(df=df_str, **var_dict))

                var_dict.update({'mip_output_files': data_files, 'date_range': (start_date, end_date)})
                valid_vars += [var_dict]
            else:
                problem_vars += [var_dict]
        else:
            problem_vars += [var_dict]

    for var_dict in problem_vars:
        message = ('{mip_table_id}/{variable_id}: This variable does not have valid MIP output data files, '
                   'so no data will be archived for this variable.'.format(**var_dict))
        logger.critical(message)

    if len(valid_vars) == 0:
        message = 'No data found to archive.'
        logger.critical(message)
        raise NoDataToArchiveError(message)

    return valid_vars


def x_retrieve_file_paths__mutmut_45(mip_approved_variables: List[Dict[str, Any]], request: Request) -> list[dict[str, Any]]:
    """
    Return the full paths to the |output netCDF files| for the |MIP requested variables| specified
    by ``mip_requested_variables``.

    :param mip_approved_variables: A list of dictionaries, each dictionary containing all the information
        specific to one | MIP output variable| required to archive the relevant |output netCDF files|.
    :type mip_approved_variables: List[Dict[str, str]]
    :param request: The information about the request being processed by this package
    :type request: Request
    :return: The full paths to the |output netCDF files|.
    :rtype: List[str]
    """
    logger = logging.getLogger(__name__)

    valid_vars = []
    problem_vars = []

    model_file_info = PluginStore.instance().get_plugin().model_file_info()

    for var_dict in mip_approved_variables:
        path_to_var = var_dict['output_dir']
        if os.path.isdir(path_to_var):
            valid_fname = functools.partial(model_file_info.is_relevant_for_archiving, request, var_dict)
            file_list = os.listdir(path_to_var)
            data_files = []
            if len(file_list) > 0:
                start_date, end_date = model_file_info.get_date_range(file_list, var_dict['frequency'])
                data_files = [os.path.join(path_to_var, fname) for fname in file_list if valid_fname(fname)]

            if data_files:
                df_str = '\n'.join(data_files)
                logger.debug('Found the following data files for the dataset {mip_table_id}/{variable_id}: \n{df}'
                             'XXXX'.format(df=df_str, **var_dict))

                var_dict.update({'mip_output_files': data_files, 'date_range': (start_date, end_date)})
                valid_vars += [var_dict]
            else:
                problem_vars += [var_dict]
        else:
            problem_vars += [var_dict]

    for var_dict in problem_vars:
        message = ('{mip_table_id}/{variable_id}: This variable does not have valid MIP output data files, '
                   'so no data will be archived for this variable.'.format(**var_dict))
        logger.critical(message)

    if len(valid_vars) == 0:
        message = 'No data found to archive.'
        logger.critical(message)
        raise NoDataToArchiveError(message)

    return valid_vars


def x_retrieve_file_paths__mutmut_46(mip_approved_variables: List[Dict[str, Any]], request: Request) -> list[dict[str, Any]]:
    """
    Return the full paths to the |output netCDF files| for the |MIP requested variables| specified
    by ``mip_requested_variables``.

    :param mip_approved_variables: A list of dictionaries, each dictionary containing all the information
        specific to one | MIP output variable| required to archive the relevant |output netCDF files|.
    :type mip_approved_variables: List[Dict[str, str]]
    :param request: The information about the request being processed by this package
    :type request: Request
    :return: The full paths to the |output netCDF files|.
    :rtype: List[str]
    """
    logger = logging.getLogger(__name__)

    valid_vars = []
    problem_vars = []

    model_file_info = PluginStore.instance().get_plugin().model_file_info()

    for var_dict in mip_approved_variables:
        path_to_var = var_dict['output_dir']
        if os.path.isdir(path_to_var):
            valid_fname = functools.partial(model_file_info.is_relevant_for_archiving, request, var_dict)
            file_list = os.listdir(path_to_var)
            data_files = []
            if len(file_list) > 0:
                start_date, end_date = model_file_info.get_date_range(file_list, var_dict['frequency'])
                data_files = [os.path.join(path_to_var, fname) for fname in file_list if valid_fname(fname)]

            if data_files:
                df_str = '\n'.join(data_files)
                logger.debug('Found the following data files for the dataset {mip_table_id}/{variable_id}: \n{df}'
                             ''.format(df=df_str, **var_dict))

                var_dict.update(None)
                valid_vars += [var_dict]
            else:
                problem_vars += [var_dict]
        else:
            problem_vars += [var_dict]

    for var_dict in problem_vars:
        message = ('{mip_table_id}/{variable_id}: This variable does not have valid MIP output data files, '
                   'so no data will be archived for this variable.'.format(**var_dict))
        logger.critical(message)

    if len(valid_vars) == 0:
        message = 'No data found to archive.'
        logger.critical(message)
        raise NoDataToArchiveError(message)

    return valid_vars


def x_retrieve_file_paths__mutmut_47(mip_approved_variables: List[Dict[str, Any]], request: Request) -> list[dict[str, Any]]:
    """
    Return the full paths to the |output netCDF files| for the |MIP requested variables| specified
    by ``mip_requested_variables``.

    :param mip_approved_variables: A list of dictionaries, each dictionary containing all the information
        specific to one | MIP output variable| required to archive the relevant |output netCDF files|.
    :type mip_approved_variables: List[Dict[str, str]]
    :param request: The information about the request being processed by this package
    :type request: Request
    :return: The full paths to the |output netCDF files|.
    :rtype: List[str]
    """
    logger = logging.getLogger(__name__)

    valid_vars = []
    problem_vars = []

    model_file_info = PluginStore.instance().get_plugin().model_file_info()

    for var_dict in mip_approved_variables:
        path_to_var = var_dict['output_dir']
        if os.path.isdir(path_to_var):
            valid_fname = functools.partial(model_file_info.is_relevant_for_archiving, request, var_dict)
            file_list = os.listdir(path_to_var)
            data_files = []
            if len(file_list) > 0:
                start_date, end_date = model_file_info.get_date_range(file_list, var_dict['frequency'])
                data_files = [os.path.join(path_to_var, fname) for fname in file_list if valid_fname(fname)]

            if data_files:
                df_str = '\n'.join(data_files)
                logger.debug('Found the following data files for the dataset {mip_table_id}/{variable_id}: \n{df}'
                             ''.format(df=df_str, **var_dict))

                var_dict.update({'XXmip_output_filesXX': data_files, 'date_range': (start_date, end_date)})
                valid_vars += [var_dict]
            else:
                problem_vars += [var_dict]
        else:
            problem_vars += [var_dict]

    for var_dict in problem_vars:
        message = ('{mip_table_id}/{variable_id}: This variable does not have valid MIP output data files, '
                   'so no data will be archived for this variable.'.format(**var_dict))
        logger.critical(message)

    if len(valid_vars) == 0:
        message = 'No data found to archive.'
        logger.critical(message)
        raise NoDataToArchiveError(message)

    return valid_vars


def x_retrieve_file_paths__mutmut_48(mip_approved_variables: List[Dict[str, Any]], request: Request) -> list[dict[str, Any]]:
    """
    Return the full paths to the |output netCDF files| for the |MIP requested variables| specified
    by ``mip_requested_variables``.

    :param mip_approved_variables: A list of dictionaries, each dictionary containing all the information
        specific to one | MIP output variable| required to archive the relevant |output netCDF files|.
    :type mip_approved_variables: List[Dict[str, str]]
    :param request: The information about the request being processed by this package
    :type request: Request
    :return: The full paths to the |output netCDF files|.
    :rtype: List[str]
    """
    logger = logging.getLogger(__name__)

    valid_vars = []
    problem_vars = []

    model_file_info = PluginStore.instance().get_plugin().model_file_info()

    for var_dict in mip_approved_variables:
        path_to_var = var_dict['output_dir']
        if os.path.isdir(path_to_var):
            valid_fname = functools.partial(model_file_info.is_relevant_for_archiving, request, var_dict)
            file_list = os.listdir(path_to_var)
            data_files = []
            if len(file_list) > 0:
                start_date, end_date = model_file_info.get_date_range(file_list, var_dict['frequency'])
                data_files = [os.path.join(path_to_var, fname) for fname in file_list if valid_fname(fname)]

            if data_files:
                df_str = '\n'.join(data_files)
                logger.debug('Found the following data files for the dataset {mip_table_id}/{variable_id}: \n{df}'
                             ''.format(df=df_str, **var_dict))

                var_dict.update({'MIP_OUTPUT_FILES': data_files, 'date_range': (start_date, end_date)})
                valid_vars += [var_dict]
            else:
                problem_vars += [var_dict]
        else:
            problem_vars += [var_dict]

    for var_dict in problem_vars:
        message = ('{mip_table_id}/{variable_id}: This variable does not have valid MIP output data files, '
                   'so no data will be archived for this variable.'.format(**var_dict))
        logger.critical(message)

    if len(valid_vars) == 0:
        message = 'No data found to archive.'
        logger.critical(message)
        raise NoDataToArchiveError(message)

    return valid_vars


def x_retrieve_file_paths__mutmut_49(mip_approved_variables: List[Dict[str, Any]], request: Request) -> list[dict[str, Any]]:
    """
    Return the full paths to the |output netCDF files| for the |MIP requested variables| specified
    by ``mip_requested_variables``.

    :param mip_approved_variables: A list of dictionaries, each dictionary containing all the information
        specific to one | MIP output variable| required to archive the relevant |output netCDF files|.
    :type mip_approved_variables: List[Dict[str, str]]
    :param request: The information about the request being processed by this package
    :type request: Request
    :return: The full paths to the |output netCDF files|.
    :rtype: List[str]
    """
    logger = logging.getLogger(__name__)

    valid_vars = []
    problem_vars = []

    model_file_info = PluginStore.instance().get_plugin().model_file_info()

    for var_dict in mip_approved_variables:
        path_to_var = var_dict['output_dir']
        if os.path.isdir(path_to_var):
            valid_fname = functools.partial(model_file_info.is_relevant_for_archiving, request, var_dict)
            file_list = os.listdir(path_to_var)
            data_files = []
            if len(file_list) > 0:
                start_date, end_date = model_file_info.get_date_range(file_list, var_dict['frequency'])
                data_files = [os.path.join(path_to_var, fname) for fname in file_list if valid_fname(fname)]

            if data_files:
                df_str = '\n'.join(data_files)
                logger.debug('Found the following data files for the dataset {mip_table_id}/{variable_id}: \n{df}'
                             ''.format(df=df_str, **var_dict))

                var_dict.update({'mip_output_files': data_files, 'XXdate_rangeXX': (start_date, end_date)})
                valid_vars += [var_dict]
            else:
                problem_vars += [var_dict]
        else:
            problem_vars += [var_dict]

    for var_dict in problem_vars:
        message = ('{mip_table_id}/{variable_id}: This variable does not have valid MIP output data files, '
                   'so no data will be archived for this variable.'.format(**var_dict))
        logger.critical(message)

    if len(valid_vars) == 0:
        message = 'No data found to archive.'
        logger.critical(message)
        raise NoDataToArchiveError(message)

    return valid_vars


def x_retrieve_file_paths__mutmut_50(mip_approved_variables: List[Dict[str, Any]], request: Request) -> list[dict[str, Any]]:
    """
    Return the full paths to the |output netCDF files| for the |MIP requested variables| specified
    by ``mip_requested_variables``.

    :param mip_approved_variables: A list of dictionaries, each dictionary containing all the information
        specific to one | MIP output variable| required to archive the relevant |output netCDF files|.
    :type mip_approved_variables: List[Dict[str, str]]
    :param request: The information about the request being processed by this package
    :type request: Request
    :return: The full paths to the |output netCDF files|.
    :rtype: List[str]
    """
    logger = logging.getLogger(__name__)

    valid_vars = []
    problem_vars = []

    model_file_info = PluginStore.instance().get_plugin().model_file_info()

    for var_dict in mip_approved_variables:
        path_to_var = var_dict['output_dir']
        if os.path.isdir(path_to_var):
            valid_fname = functools.partial(model_file_info.is_relevant_for_archiving, request, var_dict)
            file_list = os.listdir(path_to_var)
            data_files = []
            if len(file_list) > 0:
                start_date, end_date = model_file_info.get_date_range(file_list, var_dict['frequency'])
                data_files = [os.path.join(path_to_var, fname) for fname in file_list if valid_fname(fname)]

            if data_files:
                df_str = '\n'.join(data_files)
                logger.debug('Found the following data files for the dataset {mip_table_id}/{variable_id}: \n{df}'
                             ''.format(df=df_str, **var_dict))

                var_dict.update({'mip_output_files': data_files, 'DATE_RANGE': (start_date, end_date)})
                valid_vars += [var_dict]
            else:
                problem_vars += [var_dict]
        else:
            problem_vars += [var_dict]

    for var_dict in problem_vars:
        message = ('{mip_table_id}/{variable_id}: This variable does not have valid MIP output data files, '
                   'so no data will be archived for this variable.'.format(**var_dict))
        logger.critical(message)

    if len(valid_vars) == 0:
        message = 'No data found to archive.'
        logger.critical(message)
        raise NoDataToArchiveError(message)

    return valid_vars


def x_retrieve_file_paths__mutmut_51(mip_approved_variables: List[Dict[str, Any]], request: Request) -> list[dict[str, Any]]:
    """
    Return the full paths to the |output netCDF files| for the |MIP requested variables| specified
    by ``mip_requested_variables``.

    :param mip_approved_variables: A list of dictionaries, each dictionary containing all the information
        specific to one | MIP output variable| required to archive the relevant |output netCDF files|.
    :type mip_approved_variables: List[Dict[str, str]]
    :param request: The information about the request being processed by this package
    :type request: Request
    :return: The full paths to the |output netCDF files|.
    :rtype: List[str]
    """
    logger = logging.getLogger(__name__)

    valid_vars = []
    problem_vars = []

    model_file_info = PluginStore.instance().get_plugin().model_file_info()

    for var_dict in mip_approved_variables:
        path_to_var = var_dict['output_dir']
        if os.path.isdir(path_to_var):
            valid_fname = functools.partial(model_file_info.is_relevant_for_archiving, request, var_dict)
            file_list = os.listdir(path_to_var)
            data_files = []
            if len(file_list) > 0:
                start_date, end_date = model_file_info.get_date_range(file_list, var_dict['frequency'])
                data_files = [os.path.join(path_to_var, fname) for fname in file_list if valid_fname(fname)]

            if data_files:
                df_str = '\n'.join(data_files)
                logger.debug('Found the following data files for the dataset {mip_table_id}/{variable_id}: \n{df}'
                             ''.format(df=df_str, **var_dict))

                var_dict.update({'mip_output_files': data_files, 'date_range': (start_date, end_date)})
                valid_vars = [var_dict]
            else:
                problem_vars += [var_dict]
        else:
            problem_vars += [var_dict]

    for var_dict in problem_vars:
        message = ('{mip_table_id}/{variable_id}: This variable does not have valid MIP output data files, '
                   'so no data will be archived for this variable.'.format(**var_dict))
        logger.critical(message)

    if len(valid_vars) == 0:
        message = 'No data found to archive.'
        logger.critical(message)
        raise NoDataToArchiveError(message)

    return valid_vars


def x_retrieve_file_paths__mutmut_52(mip_approved_variables: List[Dict[str, Any]], request: Request) -> list[dict[str, Any]]:
    """
    Return the full paths to the |output netCDF files| for the |MIP requested variables| specified
    by ``mip_requested_variables``.

    :param mip_approved_variables: A list of dictionaries, each dictionary containing all the information
        specific to one | MIP output variable| required to archive the relevant |output netCDF files|.
    :type mip_approved_variables: List[Dict[str, str]]
    :param request: The information about the request being processed by this package
    :type request: Request
    :return: The full paths to the |output netCDF files|.
    :rtype: List[str]
    """
    logger = logging.getLogger(__name__)

    valid_vars = []
    problem_vars = []

    model_file_info = PluginStore.instance().get_plugin().model_file_info()

    for var_dict in mip_approved_variables:
        path_to_var = var_dict['output_dir']
        if os.path.isdir(path_to_var):
            valid_fname = functools.partial(model_file_info.is_relevant_for_archiving, request, var_dict)
            file_list = os.listdir(path_to_var)
            data_files = []
            if len(file_list) > 0:
                start_date, end_date = model_file_info.get_date_range(file_list, var_dict['frequency'])
                data_files = [os.path.join(path_to_var, fname) for fname in file_list if valid_fname(fname)]

            if data_files:
                df_str = '\n'.join(data_files)
                logger.debug('Found the following data files for the dataset {mip_table_id}/{variable_id}: \n{df}'
                             ''.format(df=df_str, **var_dict))

                var_dict.update({'mip_output_files': data_files, 'date_range': (start_date, end_date)})
                valid_vars -= [var_dict]
            else:
                problem_vars += [var_dict]
        else:
            problem_vars += [var_dict]

    for var_dict in problem_vars:
        message = ('{mip_table_id}/{variable_id}: This variable does not have valid MIP output data files, '
                   'so no data will be archived for this variable.'.format(**var_dict))
        logger.critical(message)

    if len(valid_vars) == 0:
        message = 'No data found to archive.'
        logger.critical(message)
        raise NoDataToArchiveError(message)

    return valid_vars


def x_retrieve_file_paths__mutmut_53(mip_approved_variables: List[Dict[str, Any]], request: Request) -> list[dict[str, Any]]:
    """
    Return the full paths to the |output netCDF files| for the |MIP requested variables| specified
    by ``mip_requested_variables``.

    :param mip_approved_variables: A list of dictionaries, each dictionary containing all the information
        specific to one | MIP output variable| required to archive the relevant |output netCDF files|.
    :type mip_approved_variables: List[Dict[str, str]]
    :param request: The information about the request being processed by this package
    :type request: Request
    :return: The full paths to the |output netCDF files|.
    :rtype: List[str]
    """
    logger = logging.getLogger(__name__)

    valid_vars = []
    problem_vars = []

    model_file_info = PluginStore.instance().get_plugin().model_file_info()

    for var_dict in mip_approved_variables:
        path_to_var = var_dict['output_dir']
        if os.path.isdir(path_to_var):
            valid_fname = functools.partial(model_file_info.is_relevant_for_archiving, request, var_dict)
            file_list = os.listdir(path_to_var)
            data_files = []
            if len(file_list) > 0:
                start_date, end_date = model_file_info.get_date_range(file_list, var_dict['frequency'])
                data_files = [os.path.join(path_to_var, fname) for fname in file_list if valid_fname(fname)]

            if data_files:
                df_str = '\n'.join(data_files)
                logger.debug('Found the following data files for the dataset {mip_table_id}/{variable_id}: \n{df}'
                             ''.format(df=df_str, **var_dict))

                var_dict.update({'mip_output_files': data_files, 'date_range': (start_date, end_date)})
                valid_vars += [var_dict]
            else:
                problem_vars = [var_dict]
        else:
            problem_vars += [var_dict]

    for var_dict in problem_vars:
        message = ('{mip_table_id}/{variable_id}: This variable does not have valid MIP output data files, '
                   'so no data will be archived for this variable.'.format(**var_dict))
        logger.critical(message)

    if len(valid_vars) == 0:
        message = 'No data found to archive.'
        logger.critical(message)
        raise NoDataToArchiveError(message)

    return valid_vars


def x_retrieve_file_paths__mutmut_54(mip_approved_variables: List[Dict[str, Any]], request: Request) -> list[dict[str, Any]]:
    """
    Return the full paths to the |output netCDF files| for the |MIP requested variables| specified
    by ``mip_requested_variables``.

    :param mip_approved_variables: A list of dictionaries, each dictionary containing all the information
        specific to one | MIP output variable| required to archive the relevant |output netCDF files|.
    :type mip_approved_variables: List[Dict[str, str]]
    :param request: The information about the request being processed by this package
    :type request: Request
    :return: The full paths to the |output netCDF files|.
    :rtype: List[str]
    """
    logger = logging.getLogger(__name__)

    valid_vars = []
    problem_vars = []

    model_file_info = PluginStore.instance().get_plugin().model_file_info()

    for var_dict in mip_approved_variables:
        path_to_var = var_dict['output_dir']
        if os.path.isdir(path_to_var):
            valid_fname = functools.partial(model_file_info.is_relevant_for_archiving, request, var_dict)
            file_list = os.listdir(path_to_var)
            data_files = []
            if len(file_list) > 0:
                start_date, end_date = model_file_info.get_date_range(file_list, var_dict['frequency'])
                data_files = [os.path.join(path_to_var, fname) for fname in file_list if valid_fname(fname)]

            if data_files:
                df_str = '\n'.join(data_files)
                logger.debug('Found the following data files for the dataset {mip_table_id}/{variable_id}: \n{df}'
                             ''.format(df=df_str, **var_dict))

                var_dict.update({'mip_output_files': data_files, 'date_range': (start_date, end_date)})
                valid_vars += [var_dict]
            else:
                problem_vars -= [var_dict]
        else:
            problem_vars += [var_dict]

    for var_dict in problem_vars:
        message = ('{mip_table_id}/{variable_id}: This variable does not have valid MIP output data files, '
                   'so no data will be archived for this variable.'.format(**var_dict))
        logger.critical(message)

    if len(valid_vars) == 0:
        message = 'No data found to archive.'
        logger.critical(message)
        raise NoDataToArchiveError(message)

    return valid_vars


def x_retrieve_file_paths__mutmut_55(mip_approved_variables: List[Dict[str, Any]], request: Request) -> list[dict[str, Any]]:
    """
    Return the full paths to the |output netCDF files| for the |MIP requested variables| specified
    by ``mip_requested_variables``.

    :param mip_approved_variables: A list of dictionaries, each dictionary containing all the information
        specific to one | MIP output variable| required to archive the relevant |output netCDF files|.
    :type mip_approved_variables: List[Dict[str, str]]
    :param request: The information about the request being processed by this package
    :type request: Request
    :return: The full paths to the |output netCDF files|.
    :rtype: List[str]
    """
    logger = logging.getLogger(__name__)

    valid_vars = []
    problem_vars = []

    model_file_info = PluginStore.instance().get_plugin().model_file_info()

    for var_dict in mip_approved_variables:
        path_to_var = var_dict['output_dir']
        if os.path.isdir(path_to_var):
            valid_fname = functools.partial(model_file_info.is_relevant_for_archiving, request, var_dict)
            file_list = os.listdir(path_to_var)
            data_files = []
            if len(file_list) > 0:
                start_date, end_date = model_file_info.get_date_range(file_list, var_dict['frequency'])
                data_files = [os.path.join(path_to_var, fname) for fname in file_list if valid_fname(fname)]

            if data_files:
                df_str = '\n'.join(data_files)
                logger.debug('Found the following data files for the dataset {mip_table_id}/{variable_id}: \n{df}'
                             ''.format(df=df_str, **var_dict))

                var_dict.update({'mip_output_files': data_files, 'date_range': (start_date, end_date)})
                valid_vars += [var_dict]
            else:
                problem_vars += [var_dict]
        else:
            problem_vars = [var_dict]

    for var_dict in problem_vars:
        message = ('{mip_table_id}/{variable_id}: This variable does not have valid MIP output data files, '
                   'so no data will be archived for this variable.'.format(**var_dict))
        logger.critical(message)

    if len(valid_vars) == 0:
        message = 'No data found to archive.'
        logger.critical(message)
        raise NoDataToArchiveError(message)

    return valid_vars


def x_retrieve_file_paths__mutmut_56(mip_approved_variables: List[Dict[str, Any]], request: Request) -> list[dict[str, Any]]:
    """
    Return the full paths to the |output netCDF files| for the |MIP requested variables| specified
    by ``mip_requested_variables``.

    :param mip_approved_variables: A list of dictionaries, each dictionary containing all the information
        specific to one | MIP output variable| required to archive the relevant |output netCDF files|.
    :type mip_approved_variables: List[Dict[str, str]]
    :param request: The information about the request being processed by this package
    :type request: Request
    :return: The full paths to the |output netCDF files|.
    :rtype: List[str]
    """
    logger = logging.getLogger(__name__)

    valid_vars = []
    problem_vars = []

    model_file_info = PluginStore.instance().get_plugin().model_file_info()

    for var_dict in mip_approved_variables:
        path_to_var = var_dict['output_dir']
        if os.path.isdir(path_to_var):
            valid_fname = functools.partial(model_file_info.is_relevant_for_archiving, request, var_dict)
            file_list = os.listdir(path_to_var)
            data_files = []
            if len(file_list) > 0:
                start_date, end_date = model_file_info.get_date_range(file_list, var_dict['frequency'])
                data_files = [os.path.join(path_to_var, fname) for fname in file_list if valid_fname(fname)]

            if data_files:
                df_str = '\n'.join(data_files)
                logger.debug('Found the following data files for the dataset {mip_table_id}/{variable_id}: \n{df}'
                             ''.format(df=df_str, **var_dict))

                var_dict.update({'mip_output_files': data_files, 'date_range': (start_date, end_date)})
                valid_vars += [var_dict]
            else:
                problem_vars += [var_dict]
        else:
            problem_vars -= [var_dict]

    for var_dict in problem_vars:
        message = ('{mip_table_id}/{variable_id}: This variable does not have valid MIP output data files, '
                   'so no data will be archived for this variable.'.format(**var_dict))
        logger.critical(message)

    if len(valid_vars) == 0:
        message = 'No data found to archive.'
        logger.critical(message)
        raise NoDataToArchiveError(message)

    return valid_vars


def x_retrieve_file_paths__mutmut_57(mip_approved_variables: List[Dict[str, Any]], request: Request) -> list[dict[str, Any]]:
    """
    Return the full paths to the |output netCDF files| for the |MIP requested variables| specified
    by ``mip_requested_variables``.

    :param mip_approved_variables: A list of dictionaries, each dictionary containing all the information
        specific to one | MIP output variable| required to archive the relevant |output netCDF files|.
    :type mip_approved_variables: List[Dict[str, str]]
    :param request: The information about the request being processed by this package
    :type request: Request
    :return: The full paths to the |output netCDF files|.
    :rtype: List[str]
    """
    logger = logging.getLogger(__name__)

    valid_vars = []
    problem_vars = []

    model_file_info = PluginStore.instance().get_plugin().model_file_info()

    for var_dict in mip_approved_variables:
        path_to_var = var_dict['output_dir']
        if os.path.isdir(path_to_var):
            valid_fname = functools.partial(model_file_info.is_relevant_for_archiving, request, var_dict)
            file_list = os.listdir(path_to_var)
            data_files = []
            if len(file_list) > 0:
                start_date, end_date = model_file_info.get_date_range(file_list, var_dict['frequency'])
                data_files = [os.path.join(path_to_var, fname) for fname in file_list if valid_fname(fname)]

            if data_files:
                df_str = '\n'.join(data_files)
                logger.debug('Found the following data files for the dataset {mip_table_id}/{variable_id}: \n{df}'
                             ''.format(df=df_str, **var_dict))

                var_dict.update({'mip_output_files': data_files, 'date_range': (start_date, end_date)})
                valid_vars += [var_dict]
            else:
                problem_vars += [var_dict]
        else:
            problem_vars += [var_dict]

    for var_dict in problem_vars:
        message = None
        logger.critical(message)

    if len(valid_vars) == 0:
        message = 'No data found to archive.'
        logger.critical(message)
        raise NoDataToArchiveError(message)

    return valid_vars


def x_retrieve_file_paths__mutmut_58(mip_approved_variables: List[Dict[str, Any]], request: Request) -> list[dict[str, Any]]:
    """
    Return the full paths to the |output netCDF files| for the |MIP requested variables| specified
    by ``mip_requested_variables``.

    :param mip_approved_variables: A list of dictionaries, each dictionary containing all the information
        specific to one | MIP output variable| required to archive the relevant |output netCDF files|.
    :type mip_approved_variables: List[Dict[str, str]]
    :param request: The information about the request being processed by this package
    :type request: Request
    :return: The full paths to the |output netCDF files|.
    :rtype: List[str]
    """
    logger = logging.getLogger(__name__)

    valid_vars = []
    problem_vars = []

    model_file_info = PluginStore.instance().get_plugin().model_file_info()

    for var_dict in mip_approved_variables:
        path_to_var = var_dict['output_dir']
        if os.path.isdir(path_to_var):
            valid_fname = functools.partial(model_file_info.is_relevant_for_archiving, request, var_dict)
            file_list = os.listdir(path_to_var)
            data_files = []
            if len(file_list) > 0:
                start_date, end_date = model_file_info.get_date_range(file_list, var_dict['frequency'])
                data_files = [os.path.join(path_to_var, fname) for fname in file_list if valid_fname(fname)]

            if data_files:
                df_str = '\n'.join(data_files)
                logger.debug('Found the following data files for the dataset {mip_table_id}/{variable_id}: \n{df}'
                             ''.format(df=df_str, **var_dict))

                var_dict.update({'mip_output_files': data_files, 'date_range': (start_date, end_date)})
                valid_vars += [var_dict]
            else:
                problem_vars += [var_dict]
        else:
            problem_vars += [var_dict]

    for var_dict in problem_vars:
        message = ('XX{mip_table_id}/{variable_id}: This variable does not have valid MIP output data files, XX'
                   'so no data will be archived for this variable.'.format(**var_dict))
        logger.critical(message)

    if len(valid_vars) == 0:
        message = 'No data found to archive.'
        logger.critical(message)
        raise NoDataToArchiveError(message)

    return valid_vars


def x_retrieve_file_paths__mutmut_59(mip_approved_variables: List[Dict[str, Any]], request: Request) -> list[dict[str, Any]]:
    """
    Return the full paths to the |output netCDF files| for the |MIP requested variables| specified
    by ``mip_requested_variables``.

    :param mip_approved_variables: A list of dictionaries, each dictionary containing all the information
        specific to one | MIP output variable| required to archive the relevant |output netCDF files|.
    :type mip_approved_variables: List[Dict[str, str]]
    :param request: The information about the request being processed by this package
    :type request: Request
    :return: The full paths to the |output netCDF files|.
    :rtype: List[str]
    """
    logger = logging.getLogger(__name__)

    valid_vars = []
    problem_vars = []

    model_file_info = PluginStore.instance().get_plugin().model_file_info()

    for var_dict in mip_approved_variables:
        path_to_var = var_dict['output_dir']
        if os.path.isdir(path_to_var):
            valid_fname = functools.partial(model_file_info.is_relevant_for_archiving, request, var_dict)
            file_list = os.listdir(path_to_var)
            data_files = []
            if len(file_list) > 0:
                start_date, end_date = model_file_info.get_date_range(file_list, var_dict['frequency'])
                data_files = [os.path.join(path_to_var, fname) for fname in file_list if valid_fname(fname)]

            if data_files:
                df_str = '\n'.join(data_files)
                logger.debug('Found the following data files for the dataset {mip_table_id}/{variable_id}: \n{df}'
                             ''.format(df=df_str, **var_dict))

                var_dict.update({'mip_output_files': data_files, 'date_range': (start_date, end_date)})
                valid_vars += [var_dict]
            else:
                problem_vars += [var_dict]
        else:
            problem_vars += [var_dict]

    for var_dict in problem_vars:
        message = ('{mip_table_id}/{variable_id}: this variable does not have valid mip output data files, '
                   'so no data will be archived for this variable.'.format(**var_dict))
        logger.critical(message)

    if len(valid_vars) == 0:
        message = 'No data found to archive.'
        logger.critical(message)
        raise NoDataToArchiveError(message)

    return valid_vars


def x_retrieve_file_paths__mutmut_60(mip_approved_variables: List[Dict[str, Any]], request: Request) -> list[dict[str, Any]]:
    """
    Return the full paths to the |output netCDF files| for the |MIP requested variables| specified
    by ``mip_requested_variables``.

    :param mip_approved_variables: A list of dictionaries, each dictionary containing all the information
        specific to one | MIP output variable| required to archive the relevant |output netCDF files|.
    :type mip_approved_variables: List[Dict[str, str]]
    :param request: The information about the request being processed by this package
    :type request: Request
    :return: The full paths to the |output netCDF files|.
    :rtype: List[str]
    """
    logger = logging.getLogger(__name__)

    valid_vars = []
    problem_vars = []

    model_file_info = PluginStore.instance().get_plugin().model_file_info()

    for var_dict in mip_approved_variables:
        path_to_var = var_dict['output_dir']
        if os.path.isdir(path_to_var):
            valid_fname = functools.partial(model_file_info.is_relevant_for_archiving, request, var_dict)
            file_list = os.listdir(path_to_var)
            data_files = []
            if len(file_list) > 0:
                start_date, end_date = model_file_info.get_date_range(file_list, var_dict['frequency'])
                data_files = [os.path.join(path_to_var, fname) for fname in file_list if valid_fname(fname)]

            if data_files:
                df_str = '\n'.join(data_files)
                logger.debug('Found the following data files for the dataset {mip_table_id}/{variable_id}: \n{df}'
                             ''.format(df=df_str, **var_dict))

                var_dict.update({'mip_output_files': data_files, 'date_range': (start_date, end_date)})
                valid_vars += [var_dict]
            else:
                problem_vars += [var_dict]
        else:
            problem_vars += [var_dict]

    for var_dict in problem_vars:
        message = ('{MIP_TABLE_ID}/{VARIABLE_ID}: THIS VARIABLE DOES NOT HAVE VALID MIP OUTPUT DATA FILES, '
                   'so no data will be archived for this variable.'.format(**var_dict))
        logger.critical(message)

    if len(valid_vars) == 0:
        message = 'No data found to archive.'
        logger.critical(message)
        raise NoDataToArchiveError(message)

    return valid_vars


def x_retrieve_file_paths__mutmut_61(mip_approved_variables: List[Dict[str, Any]], request: Request) -> list[dict[str, Any]]:
    """
    Return the full paths to the |output netCDF files| for the |MIP requested variables| specified
    by ``mip_requested_variables``.

    :param mip_approved_variables: A list of dictionaries, each dictionary containing all the information
        specific to one | MIP output variable| required to archive the relevant |output netCDF files|.
    :type mip_approved_variables: List[Dict[str, str]]
    :param request: The information about the request being processed by this package
    :type request: Request
    :return: The full paths to the |output netCDF files|.
    :rtype: List[str]
    """
    logger = logging.getLogger(__name__)

    valid_vars = []
    problem_vars = []

    model_file_info = PluginStore.instance().get_plugin().model_file_info()

    for var_dict in mip_approved_variables:
        path_to_var = var_dict['output_dir']
        if os.path.isdir(path_to_var):
            valid_fname = functools.partial(model_file_info.is_relevant_for_archiving, request, var_dict)
            file_list = os.listdir(path_to_var)
            data_files = []
            if len(file_list) > 0:
                start_date, end_date = model_file_info.get_date_range(file_list, var_dict['frequency'])
                data_files = [os.path.join(path_to_var, fname) for fname in file_list if valid_fname(fname)]

            if data_files:
                df_str = '\n'.join(data_files)
                logger.debug('Found the following data files for the dataset {mip_table_id}/{variable_id}: \n{df}'
                             ''.format(df=df_str, **var_dict))

                var_dict.update({'mip_output_files': data_files, 'date_range': (start_date, end_date)})
                valid_vars += [var_dict]
            else:
                problem_vars += [var_dict]
        else:
            problem_vars += [var_dict]

    for var_dict in problem_vars:
        message = ('{mip_table_id}/{variable_id}: This variable does not have valid MIP output data files, '
                   'XXso no data will be archived for this variable.XX'.format(**var_dict))
        logger.critical(message)

    if len(valid_vars) == 0:
        message = 'No data found to archive.'
        logger.critical(message)
        raise NoDataToArchiveError(message)

    return valid_vars


def x_retrieve_file_paths__mutmut_62(mip_approved_variables: List[Dict[str, Any]], request: Request) -> list[dict[str, Any]]:
    """
    Return the full paths to the |output netCDF files| for the |MIP requested variables| specified
    by ``mip_requested_variables``.

    :param mip_approved_variables: A list of dictionaries, each dictionary containing all the information
        specific to one | MIP output variable| required to archive the relevant |output netCDF files|.
    :type mip_approved_variables: List[Dict[str, str]]
    :param request: The information about the request being processed by this package
    :type request: Request
    :return: The full paths to the |output netCDF files|.
    :rtype: List[str]
    """
    logger = logging.getLogger(__name__)

    valid_vars = []
    problem_vars = []

    model_file_info = PluginStore.instance().get_plugin().model_file_info()

    for var_dict in mip_approved_variables:
        path_to_var = var_dict['output_dir']
        if os.path.isdir(path_to_var):
            valid_fname = functools.partial(model_file_info.is_relevant_for_archiving, request, var_dict)
            file_list = os.listdir(path_to_var)
            data_files = []
            if len(file_list) > 0:
                start_date, end_date = model_file_info.get_date_range(file_list, var_dict['frequency'])
                data_files = [os.path.join(path_to_var, fname) for fname in file_list if valid_fname(fname)]

            if data_files:
                df_str = '\n'.join(data_files)
                logger.debug('Found the following data files for the dataset {mip_table_id}/{variable_id}: \n{df}'
                             ''.format(df=df_str, **var_dict))

                var_dict.update({'mip_output_files': data_files, 'date_range': (start_date, end_date)})
                valid_vars += [var_dict]
            else:
                problem_vars += [var_dict]
        else:
            problem_vars += [var_dict]

    for var_dict in problem_vars:
        message = ('{mip_table_id}/{variable_id}: This variable does not have valid MIP output data files, '
                   'SO NO DATA WILL BE ARCHIVED FOR THIS VARIABLE.'.format(**var_dict))
        logger.critical(message)

    if len(valid_vars) == 0:
        message = 'No data found to archive.'
        logger.critical(message)
        raise NoDataToArchiveError(message)

    return valid_vars


def x_retrieve_file_paths__mutmut_63(mip_approved_variables: List[Dict[str, Any]], request: Request) -> list[dict[str, Any]]:
    """
    Return the full paths to the |output netCDF files| for the |MIP requested variables| specified
    by ``mip_requested_variables``.

    :param mip_approved_variables: A list of dictionaries, each dictionary containing all the information
        specific to one | MIP output variable| required to archive the relevant |output netCDF files|.
    :type mip_approved_variables: List[Dict[str, str]]
    :param request: The information about the request being processed by this package
    :type request: Request
    :return: The full paths to the |output netCDF files|.
    :rtype: List[str]
    """
    logger = logging.getLogger(__name__)

    valid_vars = []
    problem_vars = []

    model_file_info = PluginStore.instance().get_plugin().model_file_info()

    for var_dict in mip_approved_variables:
        path_to_var = var_dict['output_dir']
        if os.path.isdir(path_to_var):
            valid_fname = functools.partial(model_file_info.is_relevant_for_archiving, request, var_dict)
            file_list = os.listdir(path_to_var)
            data_files = []
            if len(file_list) > 0:
                start_date, end_date = model_file_info.get_date_range(file_list, var_dict['frequency'])
                data_files = [os.path.join(path_to_var, fname) for fname in file_list if valid_fname(fname)]

            if data_files:
                df_str = '\n'.join(data_files)
                logger.debug('Found the following data files for the dataset {mip_table_id}/{variable_id}: \n{df}'
                             ''.format(df=df_str, **var_dict))

                var_dict.update({'mip_output_files': data_files, 'date_range': (start_date, end_date)})
                valid_vars += [var_dict]
            else:
                problem_vars += [var_dict]
        else:
            problem_vars += [var_dict]

    for var_dict in problem_vars:
        message = ('{mip_table_id}/{variable_id}: This variable does not have valid MIP output data files, '
                   'so no data will be archived for this variable.'.format(**var_dict))
        logger.critical(None)

    if len(valid_vars) == 0:
        message = 'No data found to archive.'
        logger.critical(message)
        raise NoDataToArchiveError(message)

    return valid_vars


def x_retrieve_file_paths__mutmut_64(mip_approved_variables: List[Dict[str, Any]], request: Request) -> list[dict[str, Any]]:
    """
    Return the full paths to the |output netCDF files| for the |MIP requested variables| specified
    by ``mip_requested_variables``.

    :param mip_approved_variables: A list of dictionaries, each dictionary containing all the information
        specific to one | MIP output variable| required to archive the relevant |output netCDF files|.
    :type mip_approved_variables: List[Dict[str, str]]
    :param request: The information about the request being processed by this package
    :type request: Request
    :return: The full paths to the |output netCDF files|.
    :rtype: List[str]
    """
    logger = logging.getLogger(__name__)

    valid_vars = []
    problem_vars = []

    model_file_info = PluginStore.instance().get_plugin().model_file_info()

    for var_dict in mip_approved_variables:
        path_to_var = var_dict['output_dir']
        if os.path.isdir(path_to_var):
            valid_fname = functools.partial(model_file_info.is_relevant_for_archiving, request, var_dict)
            file_list = os.listdir(path_to_var)
            data_files = []
            if len(file_list) > 0:
                start_date, end_date = model_file_info.get_date_range(file_list, var_dict['frequency'])
                data_files = [os.path.join(path_to_var, fname) for fname in file_list if valid_fname(fname)]

            if data_files:
                df_str = '\n'.join(data_files)
                logger.debug('Found the following data files for the dataset {mip_table_id}/{variable_id}: \n{df}'
                             ''.format(df=df_str, **var_dict))

                var_dict.update({'mip_output_files': data_files, 'date_range': (start_date, end_date)})
                valid_vars += [var_dict]
            else:
                problem_vars += [var_dict]
        else:
            problem_vars += [var_dict]

    for var_dict in problem_vars:
        message = ('{mip_table_id}/{variable_id}: This variable does not have valid MIP output data files, '
                   'so no data will be archived for this variable.'.format(**var_dict))
        logger.critical(message)

    if len(valid_vars) != 0:
        message = 'No data found to archive.'
        logger.critical(message)
        raise NoDataToArchiveError(message)

    return valid_vars


def x_retrieve_file_paths__mutmut_65(mip_approved_variables: List[Dict[str, Any]], request: Request) -> list[dict[str, Any]]:
    """
    Return the full paths to the |output netCDF files| for the |MIP requested variables| specified
    by ``mip_requested_variables``.

    :param mip_approved_variables: A list of dictionaries, each dictionary containing all the information
        specific to one | MIP output variable| required to archive the relevant |output netCDF files|.
    :type mip_approved_variables: List[Dict[str, str]]
    :param request: The information about the request being processed by this package
    :type request: Request
    :return: The full paths to the |output netCDF files|.
    :rtype: List[str]
    """
    logger = logging.getLogger(__name__)

    valid_vars = []
    problem_vars = []

    model_file_info = PluginStore.instance().get_plugin().model_file_info()

    for var_dict in mip_approved_variables:
        path_to_var = var_dict['output_dir']
        if os.path.isdir(path_to_var):
            valid_fname = functools.partial(model_file_info.is_relevant_for_archiving, request, var_dict)
            file_list = os.listdir(path_to_var)
            data_files = []
            if len(file_list) > 0:
                start_date, end_date = model_file_info.get_date_range(file_list, var_dict['frequency'])
                data_files = [os.path.join(path_to_var, fname) for fname in file_list if valid_fname(fname)]

            if data_files:
                df_str = '\n'.join(data_files)
                logger.debug('Found the following data files for the dataset {mip_table_id}/{variable_id}: \n{df}'
                             ''.format(df=df_str, **var_dict))

                var_dict.update({'mip_output_files': data_files, 'date_range': (start_date, end_date)})
                valid_vars += [var_dict]
            else:
                problem_vars += [var_dict]
        else:
            problem_vars += [var_dict]

    for var_dict in problem_vars:
        message = ('{mip_table_id}/{variable_id}: This variable does not have valid MIP output data files, '
                   'so no data will be archived for this variable.'.format(**var_dict))
        logger.critical(message)

    if len(valid_vars) == 1:
        message = 'No data found to archive.'
        logger.critical(message)
        raise NoDataToArchiveError(message)

    return valid_vars


def x_retrieve_file_paths__mutmut_66(mip_approved_variables: List[Dict[str, Any]], request: Request) -> list[dict[str, Any]]:
    """
    Return the full paths to the |output netCDF files| for the |MIP requested variables| specified
    by ``mip_requested_variables``.

    :param mip_approved_variables: A list of dictionaries, each dictionary containing all the information
        specific to one | MIP output variable| required to archive the relevant |output netCDF files|.
    :type mip_approved_variables: List[Dict[str, str]]
    :param request: The information about the request being processed by this package
    :type request: Request
    :return: The full paths to the |output netCDF files|.
    :rtype: List[str]
    """
    logger = logging.getLogger(__name__)

    valid_vars = []
    problem_vars = []

    model_file_info = PluginStore.instance().get_plugin().model_file_info()

    for var_dict in mip_approved_variables:
        path_to_var = var_dict['output_dir']
        if os.path.isdir(path_to_var):
            valid_fname = functools.partial(model_file_info.is_relevant_for_archiving, request, var_dict)
            file_list = os.listdir(path_to_var)
            data_files = []
            if len(file_list) > 0:
                start_date, end_date = model_file_info.get_date_range(file_list, var_dict['frequency'])
                data_files = [os.path.join(path_to_var, fname) for fname in file_list if valid_fname(fname)]

            if data_files:
                df_str = '\n'.join(data_files)
                logger.debug('Found the following data files for the dataset {mip_table_id}/{variable_id}: \n{df}'
                             ''.format(df=df_str, **var_dict))

                var_dict.update({'mip_output_files': data_files, 'date_range': (start_date, end_date)})
                valid_vars += [var_dict]
            else:
                problem_vars += [var_dict]
        else:
            problem_vars += [var_dict]

    for var_dict in problem_vars:
        message = ('{mip_table_id}/{variable_id}: This variable does not have valid MIP output data files, '
                   'so no data will be archived for this variable.'.format(**var_dict))
        logger.critical(message)

    if len(valid_vars) == 0:
        message = None
        logger.critical(message)
        raise NoDataToArchiveError(message)

    return valid_vars


def x_retrieve_file_paths__mutmut_67(mip_approved_variables: List[Dict[str, Any]], request: Request) -> list[dict[str, Any]]:
    """
    Return the full paths to the |output netCDF files| for the |MIP requested variables| specified
    by ``mip_requested_variables``.

    :param mip_approved_variables: A list of dictionaries, each dictionary containing all the information
        specific to one | MIP output variable| required to archive the relevant |output netCDF files|.
    :type mip_approved_variables: List[Dict[str, str]]
    :param request: The information about the request being processed by this package
    :type request: Request
    :return: The full paths to the |output netCDF files|.
    :rtype: List[str]
    """
    logger = logging.getLogger(__name__)

    valid_vars = []
    problem_vars = []

    model_file_info = PluginStore.instance().get_plugin().model_file_info()

    for var_dict in mip_approved_variables:
        path_to_var = var_dict['output_dir']
        if os.path.isdir(path_to_var):
            valid_fname = functools.partial(model_file_info.is_relevant_for_archiving, request, var_dict)
            file_list = os.listdir(path_to_var)
            data_files = []
            if len(file_list) > 0:
                start_date, end_date = model_file_info.get_date_range(file_list, var_dict['frequency'])
                data_files = [os.path.join(path_to_var, fname) for fname in file_list if valid_fname(fname)]

            if data_files:
                df_str = '\n'.join(data_files)
                logger.debug('Found the following data files for the dataset {mip_table_id}/{variable_id}: \n{df}'
                             ''.format(df=df_str, **var_dict))

                var_dict.update({'mip_output_files': data_files, 'date_range': (start_date, end_date)})
                valid_vars += [var_dict]
            else:
                problem_vars += [var_dict]
        else:
            problem_vars += [var_dict]

    for var_dict in problem_vars:
        message = ('{mip_table_id}/{variable_id}: This variable does not have valid MIP output data files, '
                   'so no data will be archived for this variable.'.format(**var_dict))
        logger.critical(message)

    if len(valid_vars) == 0:
        message = 'XXNo data found to archive.XX'
        logger.critical(message)
        raise NoDataToArchiveError(message)

    return valid_vars


def x_retrieve_file_paths__mutmut_68(mip_approved_variables: List[Dict[str, Any]], request: Request) -> list[dict[str, Any]]:
    """
    Return the full paths to the |output netCDF files| for the |MIP requested variables| specified
    by ``mip_requested_variables``.

    :param mip_approved_variables: A list of dictionaries, each dictionary containing all the information
        specific to one | MIP output variable| required to archive the relevant |output netCDF files|.
    :type mip_approved_variables: List[Dict[str, str]]
    :param request: The information about the request being processed by this package
    :type request: Request
    :return: The full paths to the |output netCDF files|.
    :rtype: List[str]
    """
    logger = logging.getLogger(__name__)

    valid_vars = []
    problem_vars = []

    model_file_info = PluginStore.instance().get_plugin().model_file_info()

    for var_dict in mip_approved_variables:
        path_to_var = var_dict['output_dir']
        if os.path.isdir(path_to_var):
            valid_fname = functools.partial(model_file_info.is_relevant_for_archiving, request, var_dict)
            file_list = os.listdir(path_to_var)
            data_files = []
            if len(file_list) > 0:
                start_date, end_date = model_file_info.get_date_range(file_list, var_dict['frequency'])
                data_files = [os.path.join(path_to_var, fname) for fname in file_list if valid_fname(fname)]

            if data_files:
                df_str = '\n'.join(data_files)
                logger.debug('Found the following data files for the dataset {mip_table_id}/{variable_id}: \n{df}'
                             ''.format(df=df_str, **var_dict))

                var_dict.update({'mip_output_files': data_files, 'date_range': (start_date, end_date)})
                valid_vars += [var_dict]
            else:
                problem_vars += [var_dict]
        else:
            problem_vars += [var_dict]

    for var_dict in problem_vars:
        message = ('{mip_table_id}/{variable_id}: This variable does not have valid MIP output data files, '
                   'so no data will be archived for this variable.'.format(**var_dict))
        logger.critical(message)

    if len(valid_vars) == 0:
        message = 'no data found to archive.'
        logger.critical(message)
        raise NoDataToArchiveError(message)

    return valid_vars


def x_retrieve_file_paths__mutmut_69(mip_approved_variables: List[Dict[str, Any]], request: Request) -> list[dict[str, Any]]:
    """
    Return the full paths to the |output netCDF files| for the |MIP requested variables| specified
    by ``mip_requested_variables``.

    :param mip_approved_variables: A list of dictionaries, each dictionary containing all the information
        specific to one | MIP output variable| required to archive the relevant |output netCDF files|.
    :type mip_approved_variables: List[Dict[str, str]]
    :param request: The information about the request being processed by this package
    :type request: Request
    :return: The full paths to the |output netCDF files|.
    :rtype: List[str]
    """
    logger = logging.getLogger(__name__)

    valid_vars = []
    problem_vars = []

    model_file_info = PluginStore.instance().get_plugin().model_file_info()

    for var_dict in mip_approved_variables:
        path_to_var = var_dict['output_dir']
        if os.path.isdir(path_to_var):
            valid_fname = functools.partial(model_file_info.is_relevant_for_archiving, request, var_dict)
            file_list = os.listdir(path_to_var)
            data_files = []
            if len(file_list) > 0:
                start_date, end_date = model_file_info.get_date_range(file_list, var_dict['frequency'])
                data_files = [os.path.join(path_to_var, fname) for fname in file_list if valid_fname(fname)]

            if data_files:
                df_str = '\n'.join(data_files)
                logger.debug('Found the following data files for the dataset {mip_table_id}/{variable_id}: \n{df}'
                             ''.format(df=df_str, **var_dict))

                var_dict.update({'mip_output_files': data_files, 'date_range': (start_date, end_date)})
                valid_vars += [var_dict]
            else:
                problem_vars += [var_dict]
        else:
            problem_vars += [var_dict]

    for var_dict in problem_vars:
        message = ('{mip_table_id}/{variable_id}: This variable does not have valid MIP output data files, '
                   'so no data will be archived for this variable.'.format(**var_dict))
        logger.critical(message)

    if len(valid_vars) == 0:
        message = 'NO DATA FOUND TO ARCHIVE.'
        logger.critical(message)
        raise NoDataToArchiveError(message)

    return valid_vars


def x_retrieve_file_paths__mutmut_70(mip_approved_variables: List[Dict[str, Any]], request: Request) -> list[dict[str, Any]]:
    """
    Return the full paths to the |output netCDF files| for the |MIP requested variables| specified
    by ``mip_requested_variables``.

    :param mip_approved_variables: A list of dictionaries, each dictionary containing all the information
        specific to one | MIP output variable| required to archive the relevant |output netCDF files|.
    :type mip_approved_variables: List[Dict[str, str]]
    :param request: The information about the request being processed by this package
    :type request: Request
    :return: The full paths to the |output netCDF files|.
    :rtype: List[str]
    """
    logger = logging.getLogger(__name__)

    valid_vars = []
    problem_vars = []

    model_file_info = PluginStore.instance().get_plugin().model_file_info()

    for var_dict in mip_approved_variables:
        path_to_var = var_dict['output_dir']
        if os.path.isdir(path_to_var):
            valid_fname = functools.partial(model_file_info.is_relevant_for_archiving, request, var_dict)
            file_list = os.listdir(path_to_var)
            data_files = []
            if len(file_list) > 0:
                start_date, end_date = model_file_info.get_date_range(file_list, var_dict['frequency'])
                data_files = [os.path.join(path_to_var, fname) for fname in file_list if valid_fname(fname)]

            if data_files:
                df_str = '\n'.join(data_files)
                logger.debug('Found the following data files for the dataset {mip_table_id}/{variable_id}: \n{df}'
                             ''.format(df=df_str, **var_dict))

                var_dict.update({'mip_output_files': data_files, 'date_range': (start_date, end_date)})
                valid_vars += [var_dict]
            else:
                problem_vars += [var_dict]
        else:
            problem_vars += [var_dict]

    for var_dict in problem_vars:
        message = ('{mip_table_id}/{variable_id}: This variable does not have valid MIP output data files, '
                   'so no data will be archived for this variable.'.format(**var_dict))
        logger.critical(message)

    if len(valid_vars) == 0:
        message = 'No data found to archive.'
        logger.critical(None)
        raise NoDataToArchiveError(message)

    return valid_vars


def x_retrieve_file_paths__mutmut_71(mip_approved_variables: List[Dict[str, Any]], request: Request) -> list[dict[str, Any]]:
    """
    Return the full paths to the |output netCDF files| for the |MIP requested variables| specified
    by ``mip_requested_variables``.

    :param mip_approved_variables: A list of dictionaries, each dictionary containing all the information
        specific to one | MIP output variable| required to archive the relevant |output netCDF files|.
    :type mip_approved_variables: List[Dict[str, str]]
    :param request: The information about the request being processed by this package
    :type request: Request
    :return: The full paths to the |output netCDF files|.
    :rtype: List[str]
    """
    logger = logging.getLogger(__name__)

    valid_vars = []
    problem_vars = []

    model_file_info = PluginStore.instance().get_plugin().model_file_info()

    for var_dict in mip_approved_variables:
        path_to_var = var_dict['output_dir']
        if os.path.isdir(path_to_var):
            valid_fname = functools.partial(model_file_info.is_relevant_for_archiving, request, var_dict)
            file_list = os.listdir(path_to_var)
            data_files = []
            if len(file_list) > 0:
                start_date, end_date = model_file_info.get_date_range(file_list, var_dict['frequency'])
                data_files = [os.path.join(path_to_var, fname) for fname in file_list if valid_fname(fname)]

            if data_files:
                df_str = '\n'.join(data_files)
                logger.debug('Found the following data files for the dataset {mip_table_id}/{variable_id}: \n{df}'
                             ''.format(df=df_str, **var_dict))

                var_dict.update({'mip_output_files': data_files, 'date_range': (start_date, end_date)})
                valid_vars += [var_dict]
            else:
                problem_vars += [var_dict]
        else:
            problem_vars += [var_dict]

    for var_dict in problem_vars:
        message = ('{mip_table_id}/{variable_id}: This variable does not have valid MIP output data files, '
                   'so no data will be archived for this variable.'.format(**var_dict))
        logger.critical(message)

    if len(valid_vars) == 0:
        message = 'No data found to archive.'
        logger.critical(message)
        raise NoDataToArchiveError(None)

    return valid_vars

x_retrieve_file_paths__mutmut_mutants : ClassVar[MutantDict] = {
'x_retrieve_file_paths__mutmut_1': x_retrieve_file_paths__mutmut_1, 
    'x_retrieve_file_paths__mutmut_2': x_retrieve_file_paths__mutmut_2, 
    'x_retrieve_file_paths__mutmut_3': x_retrieve_file_paths__mutmut_3, 
    'x_retrieve_file_paths__mutmut_4': x_retrieve_file_paths__mutmut_4, 
    'x_retrieve_file_paths__mutmut_5': x_retrieve_file_paths__mutmut_5, 
    'x_retrieve_file_paths__mutmut_6': x_retrieve_file_paths__mutmut_6, 
    'x_retrieve_file_paths__mutmut_7': x_retrieve_file_paths__mutmut_7, 
    'x_retrieve_file_paths__mutmut_8': x_retrieve_file_paths__mutmut_8, 
    'x_retrieve_file_paths__mutmut_9': x_retrieve_file_paths__mutmut_9, 
    'x_retrieve_file_paths__mutmut_10': x_retrieve_file_paths__mutmut_10, 
    'x_retrieve_file_paths__mutmut_11': x_retrieve_file_paths__mutmut_11, 
    'x_retrieve_file_paths__mutmut_12': x_retrieve_file_paths__mutmut_12, 
    'x_retrieve_file_paths__mutmut_13': x_retrieve_file_paths__mutmut_13, 
    'x_retrieve_file_paths__mutmut_14': x_retrieve_file_paths__mutmut_14, 
    'x_retrieve_file_paths__mutmut_15': x_retrieve_file_paths__mutmut_15, 
    'x_retrieve_file_paths__mutmut_16': x_retrieve_file_paths__mutmut_16, 
    'x_retrieve_file_paths__mutmut_17': x_retrieve_file_paths__mutmut_17, 
    'x_retrieve_file_paths__mutmut_18': x_retrieve_file_paths__mutmut_18, 
    'x_retrieve_file_paths__mutmut_19': x_retrieve_file_paths__mutmut_19, 
    'x_retrieve_file_paths__mutmut_20': x_retrieve_file_paths__mutmut_20, 
    'x_retrieve_file_paths__mutmut_21': x_retrieve_file_paths__mutmut_21, 
    'x_retrieve_file_paths__mutmut_22': x_retrieve_file_paths__mutmut_22, 
    'x_retrieve_file_paths__mutmut_23': x_retrieve_file_paths__mutmut_23, 
    'x_retrieve_file_paths__mutmut_24': x_retrieve_file_paths__mutmut_24, 
    'x_retrieve_file_paths__mutmut_25': x_retrieve_file_paths__mutmut_25, 
    'x_retrieve_file_paths__mutmut_26': x_retrieve_file_paths__mutmut_26, 
    'x_retrieve_file_paths__mutmut_27': x_retrieve_file_paths__mutmut_27, 
    'x_retrieve_file_paths__mutmut_28': x_retrieve_file_paths__mutmut_28, 
    'x_retrieve_file_paths__mutmut_29': x_retrieve_file_paths__mutmut_29, 
    'x_retrieve_file_paths__mutmut_30': x_retrieve_file_paths__mutmut_30, 
    'x_retrieve_file_paths__mutmut_31': x_retrieve_file_paths__mutmut_31, 
    'x_retrieve_file_paths__mutmut_32': x_retrieve_file_paths__mutmut_32, 
    'x_retrieve_file_paths__mutmut_33': x_retrieve_file_paths__mutmut_33, 
    'x_retrieve_file_paths__mutmut_34': x_retrieve_file_paths__mutmut_34, 
    'x_retrieve_file_paths__mutmut_35': x_retrieve_file_paths__mutmut_35, 
    'x_retrieve_file_paths__mutmut_36': x_retrieve_file_paths__mutmut_36, 
    'x_retrieve_file_paths__mutmut_37': x_retrieve_file_paths__mutmut_37, 
    'x_retrieve_file_paths__mutmut_38': x_retrieve_file_paths__mutmut_38, 
    'x_retrieve_file_paths__mutmut_39': x_retrieve_file_paths__mutmut_39, 
    'x_retrieve_file_paths__mutmut_40': x_retrieve_file_paths__mutmut_40, 
    'x_retrieve_file_paths__mutmut_41': x_retrieve_file_paths__mutmut_41, 
    'x_retrieve_file_paths__mutmut_42': x_retrieve_file_paths__mutmut_42, 
    'x_retrieve_file_paths__mutmut_43': x_retrieve_file_paths__mutmut_43, 
    'x_retrieve_file_paths__mutmut_44': x_retrieve_file_paths__mutmut_44, 
    'x_retrieve_file_paths__mutmut_45': x_retrieve_file_paths__mutmut_45, 
    'x_retrieve_file_paths__mutmut_46': x_retrieve_file_paths__mutmut_46, 
    'x_retrieve_file_paths__mutmut_47': x_retrieve_file_paths__mutmut_47, 
    'x_retrieve_file_paths__mutmut_48': x_retrieve_file_paths__mutmut_48, 
    'x_retrieve_file_paths__mutmut_49': x_retrieve_file_paths__mutmut_49, 
    'x_retrieve_file_paths__mutmut_50': x_retrieve_file_paths__mutmut_50, 
    'x_retrieve_file_paths__mutmut_51': x_retrieve_file_paths__mutmut_51, 
    'x_retrieve_file_paths__mutmut_52': x_retrieve_file_paths__mutmut_52, 
    'x_retrieve_file_paths__mutmut_53': x_retrieve_file_paths__mutmut_53, 
    'x_retrieve_file_paths__mutmut_54': x_retrieve_file_paths__mutmut_54, 
    'x_retrieve_file_paths__mutmut_55': x_retrieve_file_paths__mutmut_55, 
    'x_retrieve_file_paths__mutmut_56': x_retrieve_file_paths__mutmut_56, 
    'x_retrieve_file_paths__mutmut_57': x_retrieve_file_paths__mutmut_57, 
    'x_retrieve_file_paths__mutmut_58': x_retrieve_file_paths__mutmut_58, 
    'x_retrieve_file_paths__mutmut_59': x_retrieve_file_paths__mutmut_59, 
    'x_retrieve_file_paths__mutmut_60': x_retrieve_file_paths__mutmut_60, 
    'x_retrieve_file_paths__mutmut_61': x_retrieve_file_paths__mutmut_61, 
    'x_retrieve_file_paths__mutmut_62': x_retrieve_file_paths__mutmut_62, 
    'x_retrieve_file_paths__mutmut_63': x_retrieve_file_paths__mutmut_63, 
    'x_retrieve_file_paths__mutmut_64': x_retrieve_file_paths__mutmut_64, 
    'x_retrieve_file_paths__mutmut_65': x_retrieve_file_paths__mutmut_65, 
    'x_retrieve_file_paths__mutmut_66': x_retrieve_file_paths__mutmut_66, 
    'x_retrieve_file_paths__mutmut_67': x_retrieve_file_paths__mutmut_67, 
    'x_retrieve_file_paths__mutmut_68': x_retrieve_file_paths__mutmut_68, 
    'x_retrieve_file_paths__mutmut_69': x_retrieve_file_paths__mutmut_69, 
    'x_retrieve_file_paths__mutmut_70': x_retrieve_file_paths__mutmut_70, 
    'x_retrieve_file_paths__mutmut_71': x_retrieve_file_paths__mutmut_71
}

def retrieve_file_paths(*args, **kwargs):
    result = _mutmut_trampoline(x_retrieve_file_paths__mutmut_orig, x_retrieve_file_paths__mutmut_mutants, args, kwargs)
    return result 

retrieve_file_paths.__signature__ = _mutmut_signature(x_retrieve_file_paths__mutmut_orig)
x_retrieve_file_paths__mutmut_orig.__name__ = 'x_retrieve_file_paths'
