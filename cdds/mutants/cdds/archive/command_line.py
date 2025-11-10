# (C) British Crown Copyright 2019-2025, Met Office.
# Please see LICENSE.md for license details.
# pylint: disable = no-member
"""
The :mod:`command_line` module contains the main functions for the
command line scripts in the ``bin`` directory.
"""
import argparse
import logging

from argparse import Namespace
from cdds.common import configure_logger

from cdds import __version__
from cdds.archive.store import store_mip_output_data
from cdds.archive.spice import run_store_spice_job
from cdds.common.constants import PRINT_STACK_TRACE

from cdds.common.cdds_files.cdds_directories import update_log_dir
from cdds.common.request.request import read_request
from typing import List

COMPONENT = 'archive'
CDDS_STORE_LOG_NAME = 'cdds_store'
CDDS_STORE_SPICE_LOG_NAME = 'cdds_store_spice'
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


def x_main_store__mutmut_orig(arguments: List[str] = None) -> int:
    """
    Archive the |output netCDF files| in MASS.

    :param arguments: The command line arguments to be parsed.
    :type arguments: List[str]
    :return: Exit code
    :rtype: int
    """
    # Parse the arguments.
    args = parse_args_store(arguments, CDDS_STORE_LOG_NAME)

    request = read_request(args.request)

    log_name = update_log_dir(args.log_name, request, COMPONENT)
    configure_logger(log_name, request.common.log_level, False, stream=args.stream)
    logger = logging.getLogger(__name__)
    logger.info('Using CDDS Transfer version {}'.format(__version__))

    exit_code = 0
    try:
        num_critical_issues = store_mip_output_data(request, args.stream, args.mip_approved_variables_path)
        if num_critical_issues > 0:
            exit_code = 1
    except BaseException as exc:
        logger.critical(exc, exc_info=PRINT_STACK_TRACE)
        exit_code = 2

    return exit_code


def x_main_store__mutmut_1(arguments: List[str] = None) -> int:
    """
    Archive the |output netCDF files| in MASS.

    :param arguments: The command line arguments to be parsed.
    :type arguments: List[str]
    :return: Exit code
    :rtype: int
    """
    # Parse the arguments.
    args = None

    request = read_request(args.request)

    log_name = update_log_dir(args.log_name, request, COMPONENT)
    configure_logger(log_name, request.common.log_level, False, stream=args.stream)
    logger = logging.getLogger(__name__)
    logger.info('Using CDDS Transfer version {}'.format(__version__))

    exit_code = 0
    try:
        num_critical_issues = store_mip_output_data(request, args.stream, args.mip_approved_variables_path)
        if num_critical_issues > 0:
            exit_code = 1
    except BaseException as exc:
        logger.critical(exc, exc_info=PRINT_STACK_TRACE)
        exit_code = 2

    return exit_code


def x_main_store__mutmut_2(arguments: List[str] = None) -> int:
    """
    Archive the |output netCDF files| in MASS.

    :param arguments: The command line arguments to be parsed.
    :type arguments: List[str]
    :return: Exit code
    :rtype: int
    """
    # Parse the arguments.
    args = parse_args_store(None, CDDS_STORE_LOG_NAME)

    request = read_request(args.request)

    log_name = update_log_dir(args.log_name, request, COMPONENT)
    configure_logger(log_name, request.common.log_level, False, stream=args.stream)
    logger = logging.getLogger(__name__)
    logger.info('Using CDDS Transfer version {}'.format(__version__))

    exit_code = 0
    try:
        num_critical_issues = store_mip_output_data(request, args.stream, args.mip_approved_variables_path)
        if num_critical_issues > 0:
            exit_code = 1
    except BaseException as exc:
        logger.critical(exc, exc_info=PRINT_STACK_TRACE)
        exit_code = 2

    return exit_code


def x_main_store__mutmut_3(arguments: List[str] = None) -> int:
    """
    Archive the |output netCDF files| in MASS.

    :param arguments: The command line arguments to be parsed.
    :type arguments: List[str]
    :return: Exit code
    :rtype: int
    """
    # Parse the arguments.
    args = parse_args_store(arguments, None)

    request = read_request(args.request)

    log_name = update_log_dir(args.log_name, request, COMPONENT)
    configure_logger(log_name, request.common.log_level, False, stream=args.stream)
    logger = logging.getLogger(__name__)
    logger.info('Using CDDS Transfer version {}'.format(__version__))

    exit_code = 0
    try:
        num_critical_issues = store_mip_output_data(request, args.stream, args.mip_approved_variables_path)
        if num_critical_issues > 0:
            exit_code = 1
    except BaseException as exc:
        logger.critical(exc, exc_info=PRINT_STACK_TRACE)
        exit_code = 2

    return exit_code


def x_main_store__mutmut_4(arguments: List[str] = None) -> int:
    """
    Archive the |output netCDF files| in MASS.

    :param arguments: The command line arguments to be parsed.
    :type arguments: List[str]
    :return: Exit code
    :rtype: int
    """
    # Parse the arguments.
    args = parse_args_store(CDDS_STORE_LOG_NAME)

    request = read_request(args.request)

    log_name = update_log_dir(args.log_name, request, COMPONENT)
    configure_logger(log_name, request.common.log_level, False, stream=args.stream)
    logger = logging.getLogger(__name__)
    logger.info('Using CDDS Transfer version {}'.format(__version__))

    exit_code = 0
    try:
        num_critical_issues = store_mip_output_data(request, args.stream, args.mip_approved_variables_path)
        if num_critical_issues > 0:
            exit_code = 1
    except BaseException as exc:
        logger.critical(exc, exc_info=PRINT_STACK_TRACE)
        exit_code = 2

    return exit_code


def x_main_store__mutmut_5(arguments: List[str] = None) -> int:
    """
    Archive the |output netCDF files| in MASS.

    :param arguments: The command line arguments to be parsed.
    :type arguments: List[str]
    :return: Exit code
    :rtype: int
    """
    # Parse the arguments.
    args = parse_args_store(arguments, )

    request = read_request(args.request)

    log_name = update_log_dir(args.log_name, request, COMPONENT)
    configure_logger(log_name, request.common.log_level, False, stream=args.stream)
    logger = logging.getLogger(__name__)
    logger.info('Using CDDS Transfer version {}'.format(__version__))

    exit_code = 0
    try:
        num_critical_issues = store_mip_output_data(request, args.stream, args.mip_approved_variables_path)
        if num_critical_issues > 0:
            exit_code = 1
    except BaseException as exc:
        logger.critical(exc, exc_info=PRINT_STACK_TRACE)
        exit_code = 2

    return exit_code


def x_main_store__mutmut_6(arguments: List[str] = None) -> int:
    """
    Archive the |output netCDF files| in MASS.

    :param arguments: The command line arguments to be parsed.
    :type arguments: List[str]
    :return: Exit code
    :rtype: int
    """
    # Parse the arguments.
    args = parse_args_store(arguments, CDDS_STORE_LOG_NAME)

    request = None

    log_name = update_log_dir(args.log_name, request, COMPONENT)
    configure_logger(log_name, request.common.log_level, False, stream=args.stream)
    logger = logging.getLogger(__name__)
    logger.info('Using CDDS Transfer version {}'.format(__version__))

    exit_code = 0
    try:
        num_critical_issues = store_mip_output_data(request, args.stream, args.mip_approved_variables_path)
        if num_critical_issues > 0:
            exit_code = 1
    except BaseException as exc:
        logger.critical(exc, exc_info=PRINT_STACK_TRACE)
        exit_code = 2

    return exit_code


def x_main_store__mutmut_7(arguments: List[str] = None) -> int:
    """
    Archive the |output netCDF files| in MASS.

    :param arguments: The command line arguments to be parsed.
    :type arguments: List[str]
    :return: Exit code
    :rtype: int
    """
    # Parse the arguments.
    args = parse_args_store(arguments, CDDS_STORE_LOG_NAME)

    request = read_request(None)

    log_name = update_log_dir(args.log_name, request, COMPONENT)
    configure_logger(log_name, request.common.log_level, False, stream=args.stream)
    logger = logging.getLogger(__name__)
    logger.info('Using CDDS Transfer version {}'.format(__version__))

    exit_code = 0
    try:
        num_critical_issues = store_mip_output_data(request, args.stream, args.mip_approved_variables_path)
        if num_critical_issues > 0:
            exit_code = 1
    except BaseException as exc:
        logger.critical(exc, exc_info=PRINT_STACK_TRACE)
        exit_code = 2

    return exit_code


def x_main_store__mutmut_8(arguments: List[str] = None) -> int:
    """
    Archive the |output netCDF files| in MASS.

    :param arguments: The command line arguments to be parsed.
    :type arguments: List[str]
    :return: Exit code
    :rtype: int
    """
    # Parse the arguments.
    args = parse_args_store(arguments, CDDS_STORE_LOG_NAME)

    request = read_request(args.request)

    log_name = None
    configure_logger(log_name, request.common.log_level, False, stream=args.stream)
    logger = logging.getLogger(__name__)
    logger.info('Using CDDS Transfer version {}'.format(__version__))

    exit_code = 0
    try:
        num_critical_issues = store_mip_output_data(request, args.stream, args.mip_approved_variables_path)
        if num_critical_issues > 0:
            exit_code = 1
    except BaseException as exc:
        logger.critical(exc, exc_info=PRINT_STACK_TRACE)
        exit_code = 2

    return exit_code


def x_main_store__mutmut_9(arguments: List[str] = None) -> int:
    """
    Archive the |output netCDF files| in MASS.

    :param arguments: The command line arguments to be parsed.
    :type arguments: List[str]
    :return: Exit code
    :rtype: int
    """
    # Parse the arguments.
    args = parse_args_store(arguments, CDDS_STORE_LOG_NAME)

    request = read_request(args.request)

    log_name = update_log_dir(None, request, COMPONENT)
    configure_logger(log_name, request.common.log_level, False, stream=args.stream)
    logger = logging.getLogger(__name__)
    logger.info('Using CDDS Transfer version {}'.format(__version__))

    exit_code = 0
    try:
        num_critical_issues = store_mip_output_data(request, args.stream, args.mip_approved_variables_path)
        if num_critical_issues > 0:
            exit_code = 1
    except BaseException as exc:
        logger.critical(exc, exc_info=PRINT_STACK_TRACE)
        exit_code = 2

    return exit_code


def x_main_store__mutmut_10(arguments: List[str] = None) -> int:
    """
    Archive the |output netCDF files| in MASS.

    :param arguments: The command line arguments to be parsed.
    :type arguments: List[str]
    :return: Exit code
    :rtype: int
    """
    # Parse the arguments.
    args = parse_args_store(arguments, CDDS_STORE_LOG_NAME)

    request = read_request(args.request)

    log_name = update_log_dir(args.log_name, None, COMPONENT)
    configure_logger(log_name, request.common.log_level, False, stream=args.stream)
    logger = logging.getLogger(__name__)
    logger.info('Using CDDS Transfer version {}'.format(__version__))

    exit_code = 0
    try:
        num_critical_issues = store_mip_output_data(request, args.stream, args.mip_approved_variables_path)
        if num_critical_issues > 0:
            exit_code = 1
    except BaseException as exc:
        logger.critical(exc, exc_info=PRINT_STACK_TRACE)
        exit_code = 2

    return exit_code


def x_main_store__mutmut_11(arguments: List[str] = None) -> int:
    """
    Archive the |output netCDF files| in MASS.

    :param arguments: The command line arguments to be parsed.
    :type arguments: List[str]
    :return: Exit code
    :rtype: int
    """
    # Parse the arguments.
    args = parse_args_store(arguments, CDDS_STORE_LOG_NAME)

    request = read_request(args.request)

    log_name = update_log_dir(args.log_name, request, None)
    configure_logger(log_name, request.common.log_level, False, stream=args.stream)
    logger = logging.getLogger(__name__)
    logger.info('Using CDDS Transfer version {}'.format(__version__))

    exit_code = 0
    try:
        num_critical_issues = store_mip_output_data(request, args.stream, args.mip_approved_variables_path)
        if num_critical_issues > 0:
            exit_code = 1
    except BaseException as exc:
        logger.critical(exc, exc_info=PRINT_STACK_TRACE)
        exit_code = 2

    return exit_code


def x_main_store__mutmut_12(arguments: List[str] = None) -> int:
    """
    Archive the |output netCDF files| in MASS.

    :param arguments: The command line arguments to be parsed.
    :type arguments: List[str]
    :return: Exit code
    :rtype: int
    """
    # Parse the arguments.
    args = parse_args_store(arguments, CDDS_STORE_LOG_NAME)

    request = read_request(args.request)

    log_name = update_log_dir(request, COMPONENT)
    configure_logger(log_name, request.common.log_level, False, stream=args.stream)
    logger = logging.getLogger(__name__)
    logger.info('Using CDDS Transfer version {}'.format(__version__))

    exit_code = 0
    try:
        num_critical_issues = store_mip_output_data(request, args.stream, args.mip_approved_variables_path)
        if num_critical_issues > 0:
            exit_code = 1
    except BaseException as exc:
        logger.critical(exc, exc_info=PRINT_STACK_TRACE)
        exit_code = 2

    return exit_code


def x_main_store__mutmut_13(arguments: List[str] = None) -> int:
    """
    Archive the |output netCDF files| in MASS.

    :param arguments: The command line arguments to be parsed.
    :type arguments: List[str]
    :return: Exit code
    :rtype: int
    """
    # Parse the arguments.
    args = parse_args_store(arguments, CDDS_STORE_LOG_NAME)

    request = read_request(args.request)

    log_name = update_log_dir(args.log_name, COMPONENT)
    configure_logger(log_name, request.common.log_level, False, stream=args.stream)
    logger = logging.getLogger(__name__)
    logger.info('Using CDDS Transfer version {}'.format(__version__))

    exit_code = 0
    try:
        num_critical_issues = store_mip_output_data(request, args.stream, args.mip_approved_variables_path)
        if num_critical_issues > 0:
            exit_code = 1
    except BaseException as exc:
        logger.critical(exc, exc_info=PRINT_STACK_TRACE)
        exit_code = 2

    return exit_code


def x_main_store__mutmut_14(arguments: List[str] = None) -> int:
    """
    Archive the |output netCDF files| in MASS.

    :param arguments: The command line arguments to be parsed.
    :type arguments: List[str]
    :return: Exit code
    :rtype: int
    """
    # Parse the arguments.
    args = parse_args_store(arguments, CDDS_STORE_LOG_NAME)

    request = read_request(args.request)

    log_name = update_log_dir(args.log_name, request, )
    configure_logger(log_name, request.common.log_level, False, stream=args.stream)
    logger = logging.getLogger(__name__)
    logger.info('Using CDDS Transfer version {}'.format(__version__))

    exit_code = 0
    try:
        num_critical_issues = store_mip_output_data(request, args.stream, args.mip_approved_variables_path)
        if num_critical_issues > 0:
            exit_code = 1
    except BaseException as exc:
        logger.critical(exc, exc_info=PRINT_STACK_TRACE)
        exit_code = 2

    return exit_code


def x_main_store__mutmut_15(arguments: List[str] = None) -> int:
    """
    Archive the |output netCDF files| in MASS.

    :param arguments: The command line arguments to be parsed.
    :type arguments: List[str]
    :return: Exit code
    :rtype: int
    """
    # Parse the arguments.
    args = parse_args_store(arguments, CDDS_STORE_LOG_NAME)

    request = read_request(args.request)

    log_name = update_log_dir(args.log_name, request, COMPONENT)
    configure_logger(None, request.common.log_level, False, stream=args.stream)
    logger = logging.getLogger(__name__)
    logger.info('Using CDDS Transfer version {}'.format(__version__))

    exit_code = 0
    try:
        num_critical_issues = store_mip_output_data(request, args.stream, args.mip_approved_variables_path)
        if num_critical_issues > 0:
            exit_code = 1
    except BaseException as exc:
        logger.critical(exc, exc_info=PRINT_STACK_TRACE)
        exit_code = 2

    return exit_code


def x_main_store__mutmut_16(arguments: List[str] = None) -> int:
    """
    Archive the |output netCDF files| in MASS.

    :param arguments: The command line arguments to be parsed.
    :type arguments: List[str]
    :return: Exit code
    :rtype: int
    """
    # Parse the arguments.
    args = parse_args_store(arguments, CDDS_STORE_LOG_NAME)

    request = read_request(args.request)

    log_name = update_log_dir(args.log_name, request, COMPONENT)
    configure_logger(log_name, None, False, stream=args.stream)
    logger = logging.getLogger(__name__)
    logger.info('Using CDDS Transfer version {}'.format(__version__))

    exit_code = 0
    try:
        num_critical_issues = store_mip_output_data(request, args.stream, args.mip_approved_variables_path)
        if num_critical_issues > 0:
            exit_code = 1
    except BaseException as exc:
        logger.critical(exc, exc_info=PRINT_STACK_TRACE)
        exit_code = 2

    return exit_code


def x_main_store__mutmut_17(arguments: List[str] = None) -> int:
    """
    Archive the |output netCDF files| in MASS.

    :param arguments: The command line arguments to be parsed.
    :type arguments: List[str]
    :return: Exit code
    :rtype: int
    """
    # Parse the arguments.
    args = parse_args_store(arguments, CDDS_STORE_LOG_NAME)

    request = read_request(args.request)

    log_name = update_log_dir(args.log_name, request, COMPONENT)
    configure_logger(log_name, request.common.log_level, None, stream=args.stream)
    logger = logging.getLogger(__name__)
    logger.info('Using CDDS Transfer version {}'.format(__version__))

    exit_code = 0
    try:
        num_critical_issues = store_mip_output_data(request, args.stream, args.mip_approved_variables_path)
        if num_critical_issues > 0:
            exit_code = 1
    except BaseException as exc:
        logger.critical(exc, exc_info=PRINT_STACK_TRACE)
        exit_code = 2

    return exit_code


def x_main_store__mutmut_18(arguments: List[str] = None) -> int:
    """
    Archive the |output netCDF files| in MASS.

    :param arguments: The command line arguments to be parsed.
    :type arguments: List[str]
    :return: Exit code
    :rtype: int
    """
    # Parse the arguments.
    args = parse_args_store(arguments, CDDS_STORE_LOG_NAME)

    request = read_request(args.request)

    log_name = update_log_dir(args.log_name, request, COMPONENT)
    configure_logger(log_name, request.common.log_level, False, stream=None)
    logger = logging.getLogger(__name__)
    logger.info('Using CDDS Transfer version {}'.format(__version__))

    exit_code = 0
    try:
        num_critical_issues = store_mip_output_data(request, args.stream, args.mip_approved_variables_path)
        if num_critical_issues > 0:
            exit_code = 1
    except BaseException as exc:
        logger.critical(exc, exc_info=PRINT_STACK_TRACE)
        exit_code = 2

    return exit_code


def x_main_store__mutmut_19(arguments: List[str] = None) -> int:
    """
    Archive the |output netCDF files| in MASS.

    :param arguments: The command line arguments to be parsed.
    :type arguments: List[str]
    :return: Exit code
    :rtype: int
    """
    # Parse the arguments.
    args = parse_args_store(arguments, CDDS_STORE_LOG_NAME)

    request = read_request(args.request)

    log_name = update_log_dir(args.log_name, request, COMPONENT)
    configure_logger(request.common.log_level, False, stream=args.stream)
    logger = logging.getLogger(__name__)
    logger.info('Using CDDS Transfer version {}'.format(__version__))

    exit_code = 0
    try:
        num_critical_issues = store_mip_output_data(request, args.stream, args.mip_approved_variables_path)
        if num_critical_issues > 0:
            exit_code = 1
    except BaseException as exc:
        logger.critical(exc, exc_info=PRINT_STACK_TRACE)
        exit_code = 2

    return exit_code


def x_main_store__mutmut_20(arguments: List[str] = None) -> int:
    """
    Archive the |output netCDF files| in MASS.

    :param arguments: The command line arguments to be parsed.
    :type arguments: List[str]
    :return: Exit code
    :rtype: int
    """
    # Parse the arguments.
    args = parse_args_store(arguments, CDDS_STORE_LOG_NAME)

    request = read_request(args.request)

    log_name = update_log_dir(args.log_name, request, COMPONENT)
    configure_logger(log_name, False, stream=args.stream)
    logger = logging.getLogger(__name__)
    logger.info('Using CDDS Transfer version {}'.format(__version__))

    exit_code = 0
    try:
        num_critical_issues = store_mip_output_data(request, args.stream, args.mip_approved_variables_path)
        if num_critical_issues > 0:
            exit_code = 1
    except BaseException as exc:
        logger.critical(exc, exc_info=PRINT_STACK_TRACE)
        exit_code = 2

    return exit_code


def x_main_store__mutmut_21(arguments: List[str] = None) -> int:
    """
    Archive the |output netCDF files| in MASS.

    :param arguments: The command line arguments to be parsed.
    :type arguments: List[str]
    :return: Exit code
    :rtype: int
    """
    # Parse the arguments.
    args = parse_args_store(arguments, CDDS_STORE_LOG_NAME)

    request = read_request(args.request)

    log_name = update_log_dir(args.log_name, request, COMPONENT)
    configure_logger(log_name, request.common.log_level, stream=args.stream)
    logger = logging.getLogger(__name__)
    logger.info('Using CDDS Transfer version {}'.format(__version__))

    exit_code = 0
    try:
        num_critical_issues = store_mip_output_data(request, args.stream, args.mip_approved_variables_path)
        if num_critical_issues > 0:
            exit_code = 1
    except BaseException as exc:
        logger.critical(exc, exc_info=PRINT_STACK_TRACE)
        exit_code = 2

    return exit_code


def x_main_store__mutmut_22(arguments: List[str] = None) -> int:
    """
    Archive the |output netCDF files| in MASS.

    :param arguments: The command line arguments to be parsed.
    :type arguments: List[str]
    :return: Exit code
    :rtype: int
    """
    # Parse the arguments.
    args = parse_args_store(arguments, CDDS_STORE_LOG_NAME)

    request = read_request(args.request)

    log_name = update_log_dir(args.log_name, request, COMPONENT)
    configure_logger(log_name, request.common.log_level, False, )
    logger = logging.getLogger(__name__)
    logger.info('Using CDDS Transfer version {}'.format(__version__))

    exit_code = 0
    try:
        num_critical_issues = store_mip_output_data(request, args.stream, args.mip_approved_variables_path)
        if num_critical_issues > 0:
            exit_code = 1
    except BaseException as exc:
        logger.critical(exc, exc_info=PRINT_STACK_TRACE)
        exit_code = 2

    return exit_code


def x_main_store__mutmut_23(arguments: List[str] = None) -> int:
    """
    Archive the |output netCDF files| in MASS.

    :param arguments: The command line arguments to be parsed.
    :type arguments: List[str]
    :return: Exit code
    :rtype: int
    """
    # Parse the arguments.
    args = parse_args_store(arguments, CDDS_STORE_LOG_NAME)

    request = read_request(args.request)

    log_name = update_log_dir(args.log_name, request, COMPONENT)
    configure_logger(log_name, request.common.log_level, True, stream=args.stream)
    logger = logging.getLogger(__name__)
    logger.info('Using CDDS Transfer version {}'.format(__version__))

    exit_code = 0
    try:
        num_critical_issues = store_mip_output_data(request, args.stream, args.mip_approved_variables_path)
        if num_critical_issues > 0:
            exit_code = 1
    except BaseException as exc:
        logger.critical(exc, exc_info=PRINT_STACK_TRACE)
        exit_code = 2

    return exit_code


def x_main_store__mutmut_24(arguments: List[str] = None) -> int:
    """
    Archive the |output netCDF files| in MASS.

    :param arguments: The command line arguments to be parsed.
    :type arguments: List[str]
    :return: Exit code
    :rtype: int
    """
    # Parse the arguments.
    args = parse_args_store(arguments, CDDS_STORE_LOG_NAME)

    request = read_request(args.request)

    log_name = update_log_dir(args.log_name, request, COMPONENT)
    configure_logger(log_name, request.common.log_level, False, stream=args.stream)
    logger = None
    logger.info('Using CDDS Transfer version {}'.format(__version__))

    exit_code = 0
    try:
        num_critical_issues = store_mip_output_data(request, args.stream, args.mip_approved_variables_path)
        if num_critical_issues > 0:
            exit_code = 1
    except BaseException as exc:
        logger.critical(exc, exc_info=PRINT_STACK_TRACE)
        exit_code = 2

    return exit_code


def x_main_store__mutmut_25(arguments: List[str] = None) -> int:
    """
    Archive the |output netCDF files| in MASS.

    :param arguments: The command line arguments to be parsed.
    :type arguments: List[str]
    :return: Exit code
    :rtype: int
    """
    # Parse the arguments.
    args = parse_args_store(arguments, CDDS_STORE_LOG_NAME)

    request = read_request(args.request)

    log_name = update_log_dir(args.log_name, request, COMPONENT)
    configure_logger(log_name, request.common.log_level, False, stream=args.stream)
    logger = logging.getLogger(None)
    logger.info('Using CDDS Transfer version {}'.format(__version__))

    exit_code = 0
    try:
        num_critical_issues = store_mip_output_data(request, args.stream, args.mip_approved_variables_path)
        if num_critical_issues > 0:
            exit_code = 1
    except BaseException as exc:
        logger.critical(exc, exc_info=PRINT_STACK_TRACE)
        exit_code = 2

    return exit_code


def x_main_store__mutmut_26(arguments: List[str] = None) -> int:
    """
    Archive the |output netCDF files| in MASS.

    :param arguments: The command line arguments to be parsed.
    :type arguments: List[str]
    :return: Exit code
    :rtype: int
    """
    # Parse the arguments.
    args = parse_args_store(arguments, CDDS_STORE_LOG_NAME)

    request = read_request(args.request)

    log_name = update_log_dir(args.log_name, request, COMPONENT)
    configure_logger(log_name, request.common.log_level, False, stream=args.stream)
    logger = logging.getLogger(__name__)
    logger.info(None)

    exit_code = 0
    try:
        num_critical_issues = store_mip_output_data(request, args.stream, args.mip_approved_variables_path)
        if num_critical_issues > 0:
            exit_code = 1
    except BaseException as exc:
        logger.critical(exc, exc_info=PRINT_STACK_TRACE)
        exit_code = 2

    return exit_code


def x_main_store__mutmut_27(arguments: List[str] = None) -> int:
    """
    Archive the |output netCDF files| in MASS.

    :param arguments: The command line arguments to be parsed.
    :type arguments: List[str]
    :return: Exit code
    :rtype: int
    """
    # Parse the arguments.
    args = parse_args_store(arguments, CDDS_STORE_LOG_NAME)

    request = read_request(args.request)

    log_name = update_log_dir(args.log_name, request, COMPONENT)
    configure_logger(log_name, request.common.log_level, False, stream=args.stream)
    logger = logging.getLogger(__name__)
    logger.info('Using CDDS Transfer version {}'.format(None))

    exit_code = 0
    try:
        num_critical_issues = store_mip_output_data(request, args.stream, args.mip_approved_variables_path)
        if num_critical_issues > 0:
            exit_code = 1
    except BaseException as exc:
        logger.critical(exc, exc_info=PRINT_STACK_TRACE)
        exit_code = 2

    return exit_code


def x_main_store__mutmut_28(arguments: List[str] = None) -> int:
    """
    Archive the |output netCDF files| in MASS.

    :param arguments: The command line arguments to be parsed.
    :type arguments: List[str]
    :return: Exit code
    :rtype: int
    """
    # Parse the arguments.
    args = parse_args_store(arguments, CDDS_STORE_LOG_NAME)

    request = read_request(args.request)

    log_name = update_log_dir(args.log_name, request, COMPONENT)
    configure_logger(log_name, request.common.log_level, False, stream=args.stream)
    logger = logging.getLogger(__name__)
    logger.info('XXUsing CDDS Transfer version {}XX'.format(__version__))

    exit_code = 0
    try:
        num_critical_issues = store_mip_output_data(request, args.stream, args.mip_approved_variables_path)
        if num_critical_issues > 0:
            exit_code = 1
    except BaseException as exc:
        logger.critical(exc, exc_info=PRINT_STACK_TRACE)
        exit_code = 2

    return exit_code


def x_main_store__mutmut_29(arguments: List[str] = None) -> int:
    """
    Archive the |output netCDF files| in MASS.

    :param arguments: The command line arguments to be parsed.
    :type arguments: List[str]
    :return: Exit code
    :rtype: int
    """
    # Parse the arguments.
    args = parse_args_store(arguments, CDDS_STORE_LOG_NAME)

    request = read_request(args.request)

    log_name = update_log_dir(args.log_name, request, COMPONENT)
    configure_logger(log_name, request.common.log_level, False, stream=args.stream)
    logger = logging.getLogger(__name__)
    logger.info('using cdds transfer version {}'.format(__version__))

    exit_code = 0
    try:
        num_critical_issues = store_mip_output_data(request, args.stream, args.mip_approved_variables_path)
        if num_critical_issues > 0:
            exit_code = 1
    except BaseException as exc:
        logger.critical(exc, exc_info=PRINT_STACK_TRACE)
        exit_code = 2

    return exit_code


def x_main_store__mutmut_30(arguments: List[str] = None) -> int:
    """
    Archive the |output netCDF files| in MASS.

    :param arguments: The command line arguments to be parsed.
    :type arguments: List[str]
    :return: Exit code
    :rtype: int
    """
    # Parse the arguments.
    args = parse_args_store(arguments, CDDS_STORE_LOG_NAME)

    request = read_request(args.request)

    log_name = update_log_dir(args.log_name, request, COMPONENT)
    configure_logger(log_name, request.common.log_level, False, stream=args.stream)
    logger = logging.getLogger(__name__)
    logger.info('USING CDDS TRANSFER VERSION {}'.format(__version__))

    exit_code = 0
    try:
        num_critical_issues = store_mip_output_data(request, args.stream, args.mip_approved_variables_path)
        if num_critical_issues > 0:
            exit_code = 1
    except BaseException as exc:
        logger.critical(exc, exc_info=PRINT_STACK_TRACE)
        exit_code = 2

    return exit_code


def x_main_store__mutmut_31(arguments: List[str] = None) -> int:
    """
    Archive the |output netCDF files| in MASS.

    :param arguments: The command line arguments to be parsed.
    :type arguments: List[str]
    :return: Exit code
    :rtype: int
    """
    # Parse the arguments.
    args = parse_args_store(arguments, CDDS_STORE_LOG_NAME)

    request = read_request(args.request)

    log_name = update_log_dir(args.log_name, request, COMPONENT)
    configure_logger(log_name, request.common.log_level, False, stream=args.stream)
    logger = logging.getLogger(__name__)
    logger.info('Using CDDS Transfer version {}'.format(__version__))

    exit_code = None
    try:
        num_critical_issues = store_mip_output_data(request, args.stream, args.mip_approved_variables_path)
        if num_critical_issues > 0:
            exit_code = 1
    except BaseException as exc:
        logger.critical(exc, exc_info=PRINT_STACK_TRACE)
        exit_code = 2

    return exit_code


def x_main_store__mutmut_32(arguments: List[str] = None) -> int:
    """
    Archive the |output netCDF files| in MASS.

    :param arguments: The command line arguments to be parsed.
    :type arguments: List[str]
    :return: Exit code
    :rtype: int
    """
    # Parse the arguments.
    args = parse_args_store(arguments, CDDS_STORE_LOG_NAME)

    request = read_request(args.request)

    log_name = update_log_dir(args.log_name, request, COMPONENT)
    configure_logger(log_name, request.common.log_level, False, stream=args.stream)
    logger = logging.getLogger(__name__)
    logger.info('Using CDDS Transfer version {}'.format(__version__))

    exit_code = 1
    try:
        num_critical_issues = store_mip_output_data(request, args.stream, args.mip_approved_variables_path)
        if num_critical_issues > 0:
            exit_code = 1
    except BaseException as exc:
        logger.critical(exc, exc_info=PRINT_STACK_TRACE)
        exit_code = 2

    return exit_code


def x_main_store__mutmut_33(arguments: List[str] = None) -> int:
    """
    Archive the |output netCDF files| in MASS.

    :param arguments: The command line arguments to be parsed.
    :type arguments: List[str]
    :return: Exit code
    :rtype: int
    """
    # Parse the arguments.
    args = parse_args_store(arguments, CDDS_STORE_LOG_NAME)

    request = read_request(args.request)

    log_name = update_log_dir(args.log_name, request, COMPONENT)
    configure_logger(log_name, request.common.log_level, False, stream=args.stream)
    logger = logging.getLogger(__name__)
    logger.info('Using CDDS Transfer version {}'.format(__version__))

    exit_code = 0
    try:
        num_critical_issues = None
        if num_critical_issues > 0:
            exit_code = 1
    except BaseException as exc:
        logger.critical(exc, exc_info=PRINT_STACK_TRACE)
        exit_code = 2

    return exit_code


def x_main_store__mutmut_34(arguments: List[str] = None) -> int:
    """
    Archive the |output netCDF files| in MASS.

    :param arguments: The command line arguments to be parsed.
    :type arguments: List[str]
    :return: Exit code
    :rtype: int
    """
    # Parse the arguments.
    args = parse_args_store(arguments, CDDS_STORE_LOG_NAME)

    request = read_request(args.request)

    log_name = update_log_dir(args.log_name, request, COMPONENT)
    configure_logger(log_name, request.common.log_level, False, stream=args.stream)
    logger = logging.getLogger(__name__)
    logger.info('Using CDDS Transfer version {}'.format(__version__))

    exit_code = 0
    try:
        num_critical_issues = store_mip_output_data(None, args.stream, args.mip_approved_variables_path)
        if num_critical_issues > 0:
            exit_code = 1
    except BaseException as exc:
        logger.critical(exc, exc_info=PRINT_STACK_TRACE)
        exit_code = 2

    return exit_code


def x_main_store__mutmut_35(arguments: List[str] = None) -> int:
    """
    Archive the |output netCDF files| in MASS.

    :param arguments: The command line arguments to be parsed.
    :type arguments: List[str]
    :return: Exit code
    :rtype: int
    """
    # Parse the arguments.
    args = parse_args_store(arguments, CDDS_STORE_LOG_NAME)

    request = read_request(args.request)

    log_name = update_log_dir(args.log_name, request, COMPONENT)
    configure_logger(log_name, request.common.log_level, False, stream=args.stream)
    logger = logging.getLogger(__name__)
    logger.info('Using CDDS Transfer version {}'.format(__version__))

    exit_code = 0
    try:
        num_critical_issues = store_mip_output_data(request, None, args.mip_approved_variables_path)
        if num_critical_issues > 0:
            exit_code = 1
    except BaseException as exc:
        logger.critical(exc, exc_info=PRINT_STACK_TRACE)
        exit_code = 2

    return exit_code


def x_main_store__mutmut_36(arguments: List[str] = None) -> int:
    """
    Archive the |output netCDF files| in MASS.

    :param arguments: The command line arguments to be parsed.
    :type arguments: List[str]
    :return: Exit code
    :rtype: int
    """
    # Parse the arguments.
    args = parse_args_store(arguments, CDDS_STORE_LOG_NAME)

    request = read_request(args.request)

    log_name = update_log_dir(args.log_name, request, COMPONENT)
    configure_logger(log_name, request.common.log_level, False, stream=args.stream)
    logger = logging.getLogger(__name__)
    logger.info('Using CDDS Transfer version {}'.format(__version__))

    exit_code = 0
    try:
        num_critical_issues = store_mip_output_data(request, args.stream, None)
        if num_critical_issues > 0:
            exit_code = 1
    except BaseException as exc:
        logger.critical(exc, exc_info=PRINT_STACK_TRACE)
        exit_code = 2

    return exit_code


def x_main_store__mutmut_37(arguments: List[str] = None) -> int:
    """
    Archive the |output netCDF files| in MASS.

    :param arguments: The command line arguments to be parsed.
    :type arguments: List[str]
    :return: Exit code
    :rtype: int
    """
    # Parse the arguments.
    args = parse_args_store(arguments, CDDS_STORE_LOG_NAME)

    request = read_request(args.request)

    log_name = update_log_dir(args.log_name, request, COMPONENT)
    configure_logger(log_name, request.common.log_level, False, stream=args.stream)
    logger = logging.getLogger(__name__)
    logger.info('Using CDDS Transfer version {}'.format(__version__))

    exit_code = 0
    try:
        num_critical_issues = store_mip_output_data(args.stream, args.mip_approved_variables_path)
        if num_critical_issues > 0:
            exit_code = 1
    except BaseException as exc:
        logger.critical(exc, exc_info=PRINT_STACK_TRACE)
        exit_code = 2

    return exit_code


def x_main_store__mutmut_38(arguments: List[str] = None) -> int:
    """
    Archive the |output netCDF files| in MASS.

    :param arguments: The command line arguments to be parsed.
    :type arguments: List[str]
    :return: Exit code
    :rtype: int
    """
    # Parse the arguments.
    args = parse_args_store(arguments, CDDS_STORE_LOG_NAME)

    request = read_request(args.request)

    log_name = update_log_dir(args.log_name, request, COMPONENT)
    configure_logger(log_name, request.common.log_level, False, stream=args.stream)
    logger = logging.getLogger(__name__)
    logger.info('Using CDDS Transfer version {}'.format(__version__))

    exit_code = 0
    try:
        num_critical_issues = store_mip_output_data(request, args.mip_approved_variables_path)
        if num_critical_issues > 0:
            exit_code = 1
    except BaseException as exc:
        logger.critical(exc, exc_info=PRINT_STACK_TRACE)
        exit_code = 2

    return exit_code


def x_main_store__mutmut_39(arguments: List[str] = None) -> int:
    """
    Archive the |output netCDF files| in MASS.

    :param arguments: The command line arguments to be parsed.
    :type arguments: List[str]
    :return: Exit code
    :rtype: int
    """
    # Parse the arguments.
    args = parse_args_store(arguments, CDDS_STORE_LOG_NAME)

    request = read_request(args.request)

    log_name = update_log_dir(args.log_name, request, COMPONENT)
    configure_logger(log_name, request.common.log_level, False, stream=args.stream)
    logger = logging.getLogger(__name__)
    logger.info('Using CDDS Transfer version {}'.format(__version__))

    exit_code = 0
    try:
        num_critical_issues = store_mip_output_data(request, args.stream, )
        if num_critical_issues > 0:
            exit_code = 1
    except BaseException as exc:
        logger.critical(exc, exc_info=PRINT_STACK_TRACE)
        exit_code = 2

    return exit_code


def x_main_store__mutmut_40(arguments: List[str] = None) -> int:
    """
    Archive the |output netCDF files| in MASS.

    :param arguments: The command line arguments to be parsed.
    :type arguments: List[str]
    :return: Exit code
    :rtype: int
    """
    # Parse the arguments.
    args = parse_args_store(arguments, CDDS_STORE_LOG_NAME)

    request = read_request(args.request)

    log_name = update_log_dir(args.log_name, request, COMPONENT)
    configure_logger(log_name, request.common.log_level, False, stream=args.stream)
    logger = logging.getLogger(__name__)
    logger.info('Using CDDS Transfer version {}'.format(__version__))

    exit_code = 0
    try:
        num_critical_issues = store_mip_output_data(request, args.stream, args.mip_approved_variables_path)
        if num_critical_issues >= 0:
            exit_code = 1
    except BaseException as exc:
        logger.critical(exc, exc_info=PRINT_STACK_TRACE)
        exit_code = 2

    return exit_code


def x_main_store__mutmut_41(arguments: List[str] = None) -> int:
    """
    Archive the |output netCDF files| in MASS.

    :param arguments: The command line arguments to be parsed.
    :type arguments: List[str]
    :return: Exit code
    :rtype: int
    """
    # Parse the arguments.
    args = parse_args_store(arguments, CDDS_STORE_LOG_NAME)

    request = read_request(args.request)

    log_name = update_log_dir(args.log_name, request, COMPONENT)
    configure_logger(log_name, request.common.log_level, False, stream=args.stream)
    logger = logging.getLogger(__name__)
    logger.info('Using CDDS Transfer version {}'.format(__version__))

    exit_code = 0
    try:
        num_critical_issues = store_mip_output_data(request, args.stream, args.mip_approved_variables_path)
        if num_critical_issues > 1:
            exit_code = 1
    except BaseException as exc:
        logger.critical(exc, exc_info=PRINT_STACK_TRACE)
        exit_code = 2

    return exit_code


def x_main_store__mutmut_42(arguments: List[str] = None) -> int:
    """
    Archive the |output netCDF files| in MASS.

    :param arguments: The command line arguments to be parsed.
    :type arguments: List[str]
    :return: Exit code
    :rtype: int
    """
    # Parse the arguments.
    args = parse_args_store(arguments, CDDS_STORE_LOG_NAME)

    request = read_request(args.request)

    log_name = update_log_dir(args.log_name, request, COMPONENT)
    configure_logger(log_name, request.common.log_level, False, stream=args.stream)
    logger = logging.getLogger(__name__)
    logger.info('Using CDDS Transfer version {}'.format(__version__))

    exit_code = 0
    try:
        num_critical_issues = store_mip_output_data(request, args.stream, args.mip_approved_variables_path)
        if num_critical_issues > 0:
            exit_code = None
    except BaseException as exc:
        logger.critical(exc, exc_info=PRINT_STACK_TRACE)
        exit_code = 2

    return exit_code


def x_main_store__mutmut_43(arguments: List[str] = None) -> int:
    """
    Archive the |output netCDF files| in MASS.

    :param arguments: The command line arguments to be parsed.
    :type arguments: List[str]
    :return: Exit code
    :rtype: int
    """
    # Parse the arguments.
    args = parse_args_store(arguments, CDDS_STORE_LOG_NAME)

    request = read_request(args.request)

    log_name = update_log_dir(args.log_name, request, COMPONENT)
    configure_logger(log_name, request.common.log_level, False, stream=args.stream)
    logger = logging.getLogger(__name__)
    logger.info('Using CDDS Transfer version {}'.format(__version__))

    exit_code = 0
    try:
        num_critical_issues = store_mip_output_data(request, args.stream, args.mip_approved_variables_path)
        if num_critical_issues > 0:
            exit_code = 2
    except BaseException as exc:
        logger.critical(exc, exc_info=PRINT_STACK_TRACE)
        exit_code = 2

    return exit_code


def x_main_store__mutmut_44(arguments: List[str] = None) -> int:
    """
    Archive the |output netCDF files| in MASS.

    :param arguments: The command line arguments to be parsed.
    :type arguments: List[str]
    :return: Exit code
    :rtype: int
    """
    # Parse the arguments.
    args = parse_args_store(arguments, CDDS_STORE_LOG_NAME)

    request = read_request(args.request)

    log_name = update_log_dir(args.log_name, request, COMPONENT)
    configure_logger(log_name, request.common.log_level, False, stream=args.stream)
    logger = logging.getLogger(__name__)
    logger.info('Using CDDS Transfer version {}'.format(__version__))

    exit_code = 0
    try:
        num_critical_issues = store_mip_output_data(request, args.stream, args.mip_approved_variables_path)
        if num_critical_issues > 0:
            exit_code = 1
    except BaseException as exc:
        logger.critical(None, exc_info=PRINT_STACK_TRACE)
        exit_code = 2

    return exit_code


def x_main_store__mutmut_45(arguments: List[str] = None) -> int:
    """
    Archive the |output netCDF files| in MASS.

    :param arguments: The command line arguments to be parsed.
    :type arguments: List[str]
    :return: Exit code
    :rtype: int
    """
    # Parse the arguments.
    args = parse_args_store(arguments, CDDS_STORE_LOG_NAME)

    request = read_request(args.request)

    log_name = update_log_dir(args.log_name, request, COMPONENT)
    configure_logger(log_name, request.common.log_level, False, stream=args.stream)
    logger = logging.getLogger(__name__)
    logger.info('Using CDDS Transfer version {}'.format(__version__))

    exit_code = 0
    try:
        num_critical_issues = store_mip_output_data(request, args.stream, args.mip_approved_variables_path)
        if num_critical_issues > 0:
            exit_code = 1
    except BaseException as exc:
        logger.critical(exc, exc_info=None)
        exit_code = 2

    return exit_code


def x_main_store__mutmut_46(arguments: List[str] = None) -> int:
    """
    Archive the |output netCDF files| in MASS.

    :param arguments: The command line arguments to be parsed.
    :type arguments: List[str]
    :return: Exit code
    :rtype: int
    """
    # Parse the arguments.
    args = parse_args_store(arguments, CDDS_STORE_LOG_NAME)

    request = read_request(args.request)

    log_name = update_log_dir(args.log_name, request, COMPONENT)
    configure_logger(log_name, request.common.log_level, False, stream=args.stream)
    logger = logging.getLogger(__name__)
    logger.info('Using CDDS Transfer version {}'.format(__version__))

    exit_code = 0
    try:
        num_critical_issues = store_mip_output_data(request, args.stream, args.mip_approved_variables_path)
        if num_critical_issues > 0:
            exit_code = 1
    except BaseException as exc:
        logger.critical(exc_info=PRINT_STACK_TRACE)
        exit_code = 2

    return exit_code


def x_main_store__mutmut_47(arguments: List[str] = None) -> int:
    """
    Archive the |output netCDF files| in MASS.

    :param arguments: The command line arguments to be parsed.
    :type arguments: List[str]
    :return: Exit code
    :rtype: int
    """
    # Parse the arguments.
    args = parse_args_store(arguments, CDDS_STORE_LOG_NAME)

    request = read_request(args.request)

    log_name = update_log_dir(args.log_name, request, COMPONENT)
    configure_logger(log_name, request.common.log_level, False, stream=args.stream)
    logger = logging.getLogger(__name__)
    logger.info('Using CDDS Transfer version {}'.format(__version__))

    exit_code = 0
    try:
        num_critical_issues = store_mip_output_data(request, args.stream, args.mip_approved_variables_path)
        if num_critical_issues > 0:
            exit_code = 1
    except BaseException as exc:
        logger.critical(exc, )
        exit_code = 2

    return exit_code


def x_main_store__mutmut_48(arguments: List[str] = None) -> int:
    """
    Archive the |output netCDF files| in MASS.

    :param arguments: The command line arguments to be parsed.
    :type arguments: List[str]
    :return: Exit code
    :rtype: int
    """
    # Parse the arguments.
    args = parse_args_store(arguments, CDDS_STORE_LOG_NAME)

    request = read_request(args.request)

    log_name = update_log_dir(args.log_name, request, COMPONENT)
    configure_logger(log_name, request.common.log_level, False, stream=args.stream)
    logger = logging.getLogger(__name__)
    logger.info('Using CDDS Transfer version {}'.format(__version__))

    exit_code = 0
    try:
        num_critical_issues = store_mip_output_data(request, args.stream, args.mip_approved_variables_path)
        if num_critical_issues > 0:
            exit_code = 1
    except BaseException as exc:
        logger.critical(exc, exc_info=PRINT_STACK_TRACE)
        exit_code = None

    return exit_code


def x_main_store__mutmut_49(arguments: List[str] = None) -> int:
    """
    Archive the |output netCDF files| in MASS.

    :param arguments: The command line arguments to be parsed.
    :type arguments: List[str]
    :return: Exit code
    :rtype: int
    """
    # Parse the arguments.
    args = parse_args_store(arguments, CDDS_STORE_LOG_NAME)

    request = read_request(args.request)

    log_name = update_log_dir(args.log_name, request, COMPONENT)
    configure_logger(log_name, request.common.log_level, False, stream=args.stream)
    logger = logging.getLogger(__name__)
    logger.info('Using CDDS Transfer version {}'.format(__version__))

    exit_code = 0
    try:
        num_critical_issues = store_mip_output_data(request, args.stream, args.mip_approved_variables_path)
        if num_critical_issues > 0:
            exit_code = 1
    except BaseException as exc:
        logger.critical(exc, exc_info=PRINT_STACK_TRACE)
        exit_code = 3

    return exit_code

x_main_store__mutmut_mutants : ClassVar[MutantDict] = {
'x_main_store__mutmut_1': x_main_store__mutmut_1, 
    'x_main_store__mutmut_2': x_main_store__mutmut_2, 
    'x_main_store__mutmut_3': x_main_store__mutmut_3, 
    'x_main_store__mutmut_4': x_main_store__mutmut_4, 
    'x_main_store__mutmut_5': x_main_store__mutmut_5, 
    'x_main_store__mutmut_6': x_main_store__mutmut_6, 
    'x_main_store__mutmut_7': x_main_store__mutmut_7, 
    'x_main_store__mutmut_8': x_main_store__mutmut_8, 
    'x_main_store__mutmut_9': x_main_store__mutmut_9, 
    'x_main_store__mutmut_10': x_main_store__mutmut_10, 
    'x_main_store__mutmut_11': x_main_store__mutmut_11, 
    'x_main_store__mutmut_12': x_main_store__mutmut_12, 
    'x_main_store__mutmut_13': x_main_store__mutmut_13, 
    'x_main_store__mutmut_14': x_main_store__mutmut_14, 
    'x_main_store__mutmut_15': x_main_store__mutmut_15, 
    'x_main_store__mutmut_16': x_main_store__mutmut_16, 
    'x_main_store__mutmut_17': x_main_store__mutmut_17, 
    'x_main_store__mutmut_18': x_main_store__mutmut_18, 
    'x_main_store__mutmut_19': x_main_store__mutmut_19, 
    'x_main_store__mutmut_20': x_main_store__mutmut_20, 
    'x_main_store__mutmut_21': x_main_store__mutmut_21, 
    'x_main_store__mutmut_22': x_main_store__mutmut_22, 
    'x_main_store__mutmut_23': x_main_store__mutmut_23, 
    'x_main_store__mutmut_24': x_main_store__mutmut_24, 
    'x_main_store__mutmut_25': x_main_store__mutmut_25, 
    'x_main_store__mutmut_26': x_main_store__mutmut_26, 
    'x_main_store__mutmut_27': x_main_store__mutmut_27, 
    'x_main_store__mutmut_28': x_main_store__mutmut_28, 
    'x_main_store__mutmut_29': x_main_store__mutmut_29, 
    'x_main_store__mutmut_30': x_main_store__mutmut_30, 
    'x_main_store__mutmut_31': x_main_store__mutmut_31, 
    'x_main_store__mutmut_32': x_main_store__mutmut_32, 
    'x_main_store__mutmut_33': x_main_store__mutmut_33, 
    'x_main_store__mutmut_34': x_main_store__mutmut_34, 
    'x_main_store__mutmut_35': x_main_store__mutmut_35, 
    'x_main_store__mutmut_36': x_main_store__mutmut_36, 
    'x_main_store__mutmut_37': x_main_store__mutmut_37, 
    'x_main_store__mutmut_38': x_main_store__mutmut_38, 
    'x_main_store__mutmut_39': x_main_store__mutmut_39, 
    'x_main_store__mutmut_40': x_main_store__mutmut_40, 
    'x_main_store__mutmut_41': x_main_store__mutmut_41, 
    'x_main_store__mutmut_42': x_main_store__mutmut_42, 
    'x_main_store__mutmut_43': x_main_store__mutmut_43, 
    'x_main_store__mutmut_44': x_main_store__mutmut_44, 
    'x_main_store__mutmut_45': x_main_store__mutmut_45, 
    'x_main_store__mutmut_46': x_main_store__mutmut_46, 
    'x_main_store__mutmut_47': x_main_store__mutmut_47, 
    'x_main_store__mutmut_48': x_main_store__mutmut_48, 
    'x_main_store__mutmut_49': x_main_store__mutmut_49
}

def main_store(*args, **kwargs):
    result = _mutmut_trampoline(x_main_store__mutmut_orig, x_main_store__mutmut_mutants, args, kwargs)
    return result 

main_store.__signature__ = _mutmut_signature(x_main_store__mutmut_orig)
x_main_store__mutmut_orig.__name__ = 'x_main_store'


def x_main_store_spice__mutmut_orig(arguments: List[str] = None) -> int:
    """
    Run a job on SPICE to archive the |output netCDF files| to MASS.

    :param arguments: The command line arguments to be parsed.
    :type arguments: List[str]
    :return: Exit code
    :rtype: int
    """
    # Parse the arguments.
    args = parse_args_store(arguments, CDDS_STORE_SPICE_LOG_NAME)

    request = read_request(args.request)

    log_name = update_log_dir(args.log_name, request, COMPONENT)
    configure_logger(log_name, request.common.log_level, False, stream=args.stream)

    # Retrieve the logger.
    logger = logging.getLogger(__name__)

    # Log version.
    logger.info('Using CDDS Transfer version {}'.format(__version__))

    try:
        run_store_spice_job(request)
        exit_code = 0
    except BaseException as exc:
        logger.critical(exc, exc_info=PRINT_STACK_TRACE)
        exit_code = 1

    return exit_code


def x_main_store_spice__mutmut_1(arguments: List[str] = None) -> int:
    """
    Run a job on SPICE to archive the |output netCDF files| to MASS.

    :param arguments: The command line arguments to be parsed.
    :type arguments: List[str]
    :return: Exit code
    :rtype: int
    """
    # Parse the arguments.
    args = None

    request = read_request(args.request)

    log_name = update_log_dir(args.log_name, request, COMPONENT)
    configure_logger(log_name, request.common.log_level, False, stream=args.stream)

    # Retrieve the logger.
    logger = logging.getLogger(__name__)

    # Log version.
    logger.info('Using CDDS Transfer version {}'.format(__version__))

    try:
        run_store_spice_job(request)
        exit_code = 0
    except BaseException as exc:
        logger.critical(exc, exc_info=PRINT_STACK_TRACE)
        exit_code = 1

    return exit_code


def x_main_store_spice__mutmut_2(arguments: List[str] = None) -> int:
    """
    Run a job on SPICE to archive the |output netCDF files| to MASS.

    :param arguments: The command line arguments to be parsed.
    :type arguments: List[str]
    :return: Exit code
    :rtype: int
    """
    # Parse the arguments.
    args = parse_args_store(None, CDDS_STORE_SPICE_LOG_NAME)

    request = read_request(args.request)

    log_name = update_log_dir(args.log_name, request, COMPONENT)
    configure_logger(log_name, request.common.log_level, False, stream=args.stream)

    # Retrieve the logger.
    logger = logging.getLogger(__name__)

    # Log version.
    logger.info('Using CDDS Transfer version {}'.format(__version__))

    try:
        run_store_spice_job(request)
        exit_code = 0
    except BaseException as exc:
        logger.critical(exc, exc_info=PRINT_STACK_TRACE)
        exit_code = 1

    return exit_code


def x_main_store_spice__mutmut_3(arguments: List[str] = None) -> int:
    """
    Run a job on SPICE to archive the |output netCDF files| to MASS.

    :param arguments: The command line arguments to be parsed.
    :type arguments: List[str]
    :return: Exit code
    :rtype: int
    """
    # Parse the arguments.
    args = parse_args_store(arguments, None)

    request = read_request(args.request)

    log_name = update_log_dir(args.log_name, request, COMPONENT)
    configure_logger(log_name, request.common.log_level, False, stream=args.stream)

    # Retrieve the logger.
    logger = logging.getLogger(__name__)

    # Log version.
    logger.info('Using CDDS Transfer version {}'.format(__version__))

    try:
        run_store_spice_job(request)
        exit_code = 0
    except BaseException as exc:
        logger.critical(exc, exc_info=PRINT_STACK_TRACE)
        exit_code = 1

    return exit_code


def x_main_store_spice__mutmut_4(arguments: List[str] = None) -> int:
    """
    Run a job on SPICE to archive the |output netCDF files| to MASS.

    :param arguments: The command line arguments to be parsed.
    :type arguments: List[str]
    :return: Exit code
    :rtype: int
    """
    # Parse the arguments.
    args = parse_args_store(CDDS_STORE_SPICE_LOG_NAME)

    request = read_request(args.request)

    log_name = update_log_dir(args.log_name, request, COMPONENT)
    configure_logger(log_name, request.common.log_level, False, stream=args.stream)

    # Retrieve the logger.
    logger = logging.getLogger(__name__)

    # Log version.
    logger.info('Using CDDS Transfer version {}'.format(__version__))

    try:
        run_store_spice_job(request)
        exit_code = 0
    except BaseException as exc:
        logger.critical(exc, exc_info=PRINT_STACK_TRACE)
        exit_code = 1

    return exit_code


def x_main_store_spice__mutmut_5(arguments: List[str] = None) -> int:
    """
    Run a job on SPICE to archive the |output netCDF files| to MASS.

    :param arguments: The command line arguments to be parsed.
    :type arguments: List[str]
    :return: Exit code
    :rtype: int
    """
    # Parse the arguments.
    args = parse_args_store(arguments, )

    request = read_request(args.request)

    log_name = update_log_dir(args.log_name, request, COMPONENT)
    configure_logger(log_name, request.common.log_level, False, stream=args.stream)

    # Retrieve the logger.
    logger = logging.getLogger(__name__)

    # Log version.
    logger.info('Using CDDS Transfer version {}'.format(__version__))

    try:
        run_store_spice_job(request)
        exit_code = 0
    except BaseException as exc:
        logger.critical(exc, exc_info=PRINT_STACK_TRACE)
        exit_code = 1

    return exit_code


def x_main_store_spice__mutmut_6(arguments: List[str] = None) -> int:
    """
    Run a job on SPICE to archive the |output netCDF files| to MASS.

    :param arguments: The command line arguments to be parsed.
    :type arguments: List[str]
    :return: Exit code
    :rtype: int
    """
    # Parse the arguments.
    args = parse_args_store(arguments, CDDS_STORE_SPICE_LOG_NAME)

    request = None

    log_name = update_log_dir(args.log_name, request, COMPONENT)
    configure_logger(log_name, request.common.log_level, False, stream=args.stream)

    # Retrieve the logger.
    logger = logging.getLogger(__name__)

    # Log version.
    logger.info('Using CDDS Transfer version {}'.format(__version__))

    try:
        run_store_spice_job(request)
        exit_code = 0
    except BaseException as exc:
        logger.critical(exc, exc_info=PRINT_STACK_TRACE)
        exit_code = 1

    return exit_code


def x_main_store_spice__mutmut_7(arguments: List[str] = None) -> int:
    """
    Run a job on SPICE to archive the |output netCDF files| to MASS.

    :param arguments: The command line arguments to be parsed.
    :type arguments: List[str]
    :return: Exit code
    :rtype: int
    """
    # Parse the arguments.
    args = parse_args_store(arguments, CDDS_STORE_SPICE_LOG_NAME)

    request = read_request(None)

    log_name = update_log_dir(args.log_name, request, COMPONENT)
    configure_logger(log_name, request.common.log_level, False, stream=args.stream)

    # Retrieve the logger.
    logger = logging.getLogger(__name__)

    # Log version.
    logger.info('Using CDDS Transfer version {}'.format(__version__))

    try:
        run_store_spice_job(request)
        exit_code = 0
    except BaseException as exc:
        logger.critical(exc, exc_info=PRINT_STACK_TRACE)
        exit_code = 1

    return exit_code


def x_main_store_spice__mutmut_8(arguments: List[str] = None) -> int:
    """
    Run a job on SPICE to archive the |output netCDF files| to MASS.

    :param arguments: The command line arguments to be parsed.
    :type arguments: List[str]
    :return: Exit code
    :rtype: int
    """
    # Parse the arguments.
    args = parse_args_store(arguments, CDDS_STORE_SPICE_LOG_NAME)

    request = read_request(args.request)

    log_name = None
    configure_logger(log_name, request.common.log_level, False, stream=args.stream)

    # Retrieve the logger.
    logger = logging.getLogger(__name__)

    # Log version.
    logger.info('Using CDDS Transfer version {}'.format(__version__))

    try:
        run_store_spice_job(request)
        exit_code = 0
    except BaseException as exc:
        logger.critical(exc, exc_info=PRINT_STACK_TRACE)
        exit_code = 1

    return exit_code


def x_main_store_spice__mutmut_9(arguments: List[str] = None) -> int:
    """
    Run a job on SPICE to archive the |output netCDF files| to MASS.

    :param arguments: The command line arguments to be parsed.
    :type arguments: List[str]
    :return: Exit code
    :rtype: int
    """
    # Parse the arguments.
    args = parse_args_store(arguments, CDDS_STORE_SPICE_LOG_NAME)

    request = read_request(args.request)

    log_name = update_log_dir(None, request, COMPONENT)
    configure_logger(log_name, request.common.log_level, False, stream=args.stream)

    # Retrieve the logger.
    logger = logging.getLogger(__name__)

    # Log version.
    logger.info('Using CDDS Transfer version {}'.format(__version__))

    try:
        run_store_spice_job(request)
        exit_code = 0
    except BaseException as exc:
        logger.critical(exc, exc_info=PRINT_STACK_TRACE)
        exit_code = 1

    return exit_code


def x_main_store_spice__mutmut_10(arguments: List[str] = None) -> int:
    """
    Run a job on SPICE to archive the |output netCDF files| to MASS.

    :param arguments: The command line arguments to be parsed.
    :type arguments: List[str]
    :return: Exit code
    :rtype: int
    """
    # Parse the arguments.
    args = parse_args_store(arguments, CDDS_STORE_SPICE_LOG_NAME)

    request = read_request(args.request)

    log_name = update_log_dir(args.log_name, None, COMPONENT)
    configure_logger(log_name, request.common.log_level, False, stream=args.stream)

    # Retrieve the logger.
    logger = logging.getLogger(__name__)

    # Log version.
    logger.info('Using CDDS Transfer version {}'.format(__version__))

    try:
        run_store_spice_job(request)
        exit_code = 0
    except BaseException as exc:
        logger.critical(exc, exc_info=PRINT_STACK_TRACE)
        exit_code = 1

    return exit_code


def x_main_store_spice__mutmut_11(arguments: List[str] = None) -> int:
    """
    Run a job on SPICE to archive the |output netCDF files| to MASS.

    :param arguments: The command line arguments to be parsed.
    :type arguments: List[str]
    :return: Exit code
    :rtype: int
    """
    # Parse the arguments.
    args = parse_args_store(arguments, CDDS_STORE_SPICE_LOG_NAME)

    request = read_request(args.request)

    log_name = update_log_dir(args.log_name, request, None)
    configure_logger(log_name, request.common.log_level, False, stream=args.stream)

    # Retrieve the logger.
    logger = logging.getLogger(__name__)

    # Log version.
    logger.info('Using CDDS Transfer version {}'.format(__version__))

    try:
        run_store_spice_job(request)
        exit_code = 0
    except BaseException as exc:
        logger.critical(exc, exc_info=PRINT_STACK_TRACE)
        exit_code = 1

    return exit_code


def x_main_store_spice__mutmut_12(arguments: List[str] = None) -> int:
    """
    Run a job on SPICE to archive the |output netCDF files| to MASS.

    :param arguments: The command line arguments to be parsed.
    :type arguments: List[str]
    :return: Exit code
    :rtype: int
    """
    # Parse the arguments.
    args = parse_args_store(arguments, CDDS_STORE_SPICE_LOG_NAME)

    request = read_request(args.request)

    log_name = update_log_dir(request, COMPONENT)
    configure_logger(log_name, request.common.log_level, False, stream=args.stream)

    # Retrieve the logger.
    logger = logging.getLogger(__name__)

    # Log version.
    logger.info('Using CDDS Transfer version {}'.format(__version__))

    try:
        run_store_spice_job(request)
        exit_code = 0
    except BaseException as exc:
        logger.critical(exc, exc_info=PRINT_STACK_TRACE)
        exit_code = 1

    return exit_code


def x_main_store_spice__mutmut_13(arguments: List[str] = None) -> int:
    """
    Run a job on SPICE to archive the |output netCDF files| to MASS.

    :param arguments: The command line arguments to be parsed.
    :type arguments: List[str]
    :return: Exit code
    :rtype: int
    """
    # Parse the arguments.
    args = parse_args_store(arguments, CDDS_STORE_SPICE_LOG_NAME)

    request = read_request(args.request)

    log_name = update_log_dir(args.log_name, COMPONENT)
    configure_logger(log_name, request.common.log_level, False, stream=args.stream)

    # Retrieve the logger.
    logger = logging.getLogger(__name__)

    # Log version.
    logger.info('Using CDDS Transfer version {}'.format(__version__))

    try:
        run_store_spice_job(request)
        exit_code = 0
    except BaseException as exc:
        logger.critical(exc, exc_info=PRINT_STACK_TRACE)
        exit_code = 1

    return exit_code


def x_main_store_spice__mutmut_14(arguments: List[str] = None) -> int:
    """
    Run a job on SPICE to archive the |output netCDF files| to MASS.

    :param arguments: The command line arguments to be parsed.
    :type arguments: List[str]
    :return: Exit code
    :rtype: int
    """
    # Parse the arguments.
    args = parse_args_store(arguments, CDDS_STORE_SPICE_LOG_NAME)

    request = read_request(args.request)

    log_name = update_log_dir(args.log_name, request, )
    configure_logger(log_name, request.common.log_level, False, stream=args.stream)

    # Retrieve the logger.
    logger = logging.getLogger(__name__)

    # Log version.
    logger.info('Using CDDS Transfer version {}'.format(__version__))

    try:
        run_store_spice_job(request)
        exit_code = 0
    except BaseException as exc:
        logger.critical(exc, exc_info=PRINT_STACK_TRACE)
        exit_code = 1

    return exit_code


def x_main_store_spice__mutmut_15(arguments: List[str] = None) -> int:
    """
    Run a job on SPICE to archive the |output netCDF files| to MASS.

    :param arguments: The command line arguments to be parsed.
    :type arguments: List[str]
    :return: Exit code
    :rtype: int
    """
    # Parse the arguments.
    args = parse_args_store(arguments, CDDS_STORE_SPICE_LOG_NAME)

    request = read_request(args.request)

    log_name = update_log_dir(args.log_name, request, COMPONENT)
    configure_logger(None, request.common.log_level, False, stream=args.stream)

    # Retrieve the logger.
    logger = logging.getLogger(__name__)

    # Log version.
    logger.info('Using CDDS Transfer version {}'.format(__version__))

    try:
        run_store_spice_job(request)
        exit_code = 0
    except BaseException as exc:
        logger.critical(exc, exc_info=PRINT_STACK_TRACE)
        exit_code = 1

    return exit_code


def x_main_store_spice__mutmut_16(arguments: List[str] = None) -> int:
    """
    Run a job on SPICE to archive the |output netCDF files| to MASS.

    :param arguments: The command line arguments to be parsed.
    :type arguments: List[str]
    :return: Exit code
    :rtype: int
    """
    # Parse the arguments.
    args = parse_args_store(arguments, CDDS_STORE_SPICE_LOG_NAME)

    request = read_request(args.request)

    log_name = update_log_dir(args.log_name, request, COMPONENT)
    configure_logger(log_name, None, False, stream=args.stream)

    # Retrieve the logger.
    logger = logging.getLogger(__name__)

    # Log version.
    logger.info('Using CDDS Transfer version {}'.format(__version__))

    try:
        run_store_spice_job(request)
        exit_code = 0
    except BaseException as exc:
        logger.critical(exc, exc_info=PRINT_STACK_TRACE)
        exit_code = 1

    return exit_code


def x_main_store_spice__mutmut_17(arguments: List[str] = None) -> int:
    """
    Run a job on SPICE to archive the |output netCDF files| to MASS.

    :param arguments: The command line arguments to be parsed.
    :type arguments: List[str]
    :return: Exit code
    :rtype: int
    """
    # Parse the arguments.
    args = parse_args_store(arguments, CDDS_STORE_SPICE_LOG_NAME)

    request = read_request(args.request)

    log_name = update_log_dir(args.log_name, request, COMPONENT)
    configure_logger(log_name, request.common.log_level, None, stream=args.stream)

    # Retrieve the logger.
    logger = logging.getLogger(__name__)

    # Log version.
    logger.info('Using CDDS Transfer version {}'.format(__version__))

    try:
        run_store_spice_job(request)
        exit_code = 0
    except BaseException as exc:
        logger.critical(exc, exc_info=PRINT_STACK_TRACE)
        exit_code = 1

    return exit_code


def x_main_store_spice__mutmut_18(arguments: List[str] = None) -> int:
    """
    Run a job on SPICE to archive the |output netCDF files| to MASS.

    :param arguments: The command line arguments to be parsed.
    :type arguments: List[str]
    :return: Exit code
    :rtype: int
    """
    # Parse the arguments.
    args = parse_args_store(arguments, CDDS_STORE_SPICE_LOG_NAME)

    request = read_request(args.request)

    log_name = update_log_dir(args.log_name, request, COMPONENT)
    configure_logger(log_name, request.common.log_level, False, stream=None)

    # Retrieve the logger.
    logger = logging.getLogger(__name__)

    # Log version.
    logger.info('Using CDDS Transfer version {}'.format(__version__))

    try:
        run_store_spice_job(request)
        exit_code = 0
    except BaseException as exc:
        logger.critical(exc, exc_info=PRINT_STACK_TRACE)
        exit_code = 1

    return exit_code


def x_main_store_spice__mutmut_19(arguments: List[str] = None) -> int:
    """
    Run a job on SPICE to archive the |output netCDF files| to MASS.

    :param arguments: The command line arguments to be parsed.
    :type arguments: List[str]
    :return: Exit code
    :rtype: int
    """
    # Parse the arguments.
    args = parse_args_store(arguments, CDDS_STORE_SPICE_LOG_NAME)

    request = read_request(args.request)

    log_name = update_log_dir(args.log_name, request, COMPONENT)
    configure_logger(request.common.log_level, False, stream=args.stream)

    # Retrieve the logger.
    logger = logging.getLogger(__name__)

    # Log version.
    logger.info('Using CDDS Transfer version {}'.format(__version__))

    try:
        run_store_spice_job(request)
        exit_code = 0
    except BaseException as exc:
        logger.critical(exc, exc_info=PRINT_STACK_TRACE)
        exit_code = 1

    return exit_code


def x_main_store_spice__mutmut_20(arguments: List[str] = None) -> int:
    """
    Run a job on SPICE to archive the |output netCDF files| to MASS.

    :param arguments: The command line arguments to be parsed.
    :type arguments: List[str]
    :return: Exit code
    :rtype: int
    """
    # Parse the arguments.
    args = parse_args_store(arguments, CDDS_STORE_SPICE_LOG_NAME)

    request = read_request(args.request)

    log_name = update_log_dir(args.log_name, request, COMPONENT)
    configure_logger(log_name, False, stream=args.stream)

    # Retrieve the logger.
    logger = logging.getLogger(__name__)

    # Log version.
    logger.info('Using CDDS Transfer version {}'.format(__version__))

    try:
        run_store_spice_job(request)
        exit_code = 0
    except BaseException as exc:
        logger.critical(exc, exc_info=PRINT_STACK_TRACE)
        exit_code = 1

    return exit_code


def x_main_store_spice__mutmut_21(arguments: List[str] = None) -> int:
    """
    Run a job on SPICE to archive the |output netCDF files| to MASS.

    :param arguments: The command line arguments to be parsed.
    :type arguments: List[str]
    :return: Exit code
    :rtype: int
    """
    # Parse the arguments.
    args = parse_args_store(arguments, CDDS_STORE_SPICE_LOG_NAME)

    request = read_request(args.request)

    log_name = update_log_dir(args.log_name, request, COMPONENT)
    configure_logger(log_name, request.common.log_level, stream=args.stream)

    # Retrieve the logger.
    logger = logging.getLogger(__name__)

    # Log version.
    logger.info('Using CDDS Transfer version {}'.format(__version__))

    try:
        run_store_spice_job(request)
        exit_code = 0
    except BaseException as exc:
        logger.critical(exc, exc_info=PRINT_STACK_TRACE)
        exit_code = 1

    return exit_code


def x_main_store_spice__mutmut_22(arguments: List[str] = None) -> int:
    """
    Run a job on SPICE to archive the |output netCDF files| to MASS.

    :param arguments: The command line arguments to be parsed.
    :type arguments: List[str]
    :return: Exit code
    :rtype: int
    """
    # Parse the arguments.
    args = parse_args_store(arguments, CDDS_STORE_SPICE_LOG_NAME)

    request = read_request(args.request)

    log_name = update_log_dir(args.log_name, request, COMPONENT)
    configure_logger(log_name, request.common.log_level, False, )

    # Retrieve the logger.
    logger = logging.getLogger(__name__)

    # Log version.
    logger.info('Using CDDS Transfer version {}'.format(__version__))

    try:
        run_store_spice_job(request)
        exit_code = 0
    except BaseException as exc:
        logger.critical(exc, exc_info=PRINT_STACK_TRACE)
        exit_code = 1

    return exit_code


def x_main_store_spice__mutmut_23(arguments: List[str] = None) -> int:
    """
    Run a job on SPICE to archive the |output netCDF files| to MASS.

    :param arguments: The command line arguments to be parsed.
    :type arguments: List[str]
    :return: Exit code
    :rtype: int
    """
    # Parse the arguments.
    args = parse_args_store(arguments, CDDS_STORE_SPICE_LOG_NAME)

    request = read_request(args.request)

    log_name = update_log_dir(args.log_name, request, COMPONENT)
    configure_logger(log_name, request.common.log_level, True, stream=args.stream)

    # Retrieve the logger.
    logger = logging.getLogger(__name__)

    # Log version.
    logger.info('Using CDDS Transfer version {}'.format(__version__))

    try:
        run_store_spice_job(request)
        exit_code = 0
    except BaseException as exc:
        logger.critical(exc, exc_info=PRINT_STACK_TRACE)
        exit_code = 1

    return exit_code


def x_main_store_spice__mutmut_24(arguments: List[str] = None) -> int:
    """
    Run a job on SPICE to archive the |output netCDF files| to MASS.

    :param arguments: The command line arguments to be parsed.
    :type arguments: List[str]
    :return: Exit code
    :rtype: int
    """
    # Parse the arguments.
    args = parse_args_store(arguments, CDDS_STORE_SPICE_LOG_NAME)

    request = read_request(args.request)

    log_name = update_log_dir(args.log_name, request, COMPONENT)
    configure_logger(log_name, request.common.log_level, False, stream=args.stream)

    # Retrieve the logger.
    logger = None

    # Log version.
    logger.info('Using CDDS Transfer version {}'.format(__version__))

    try:
        run_store_spice_job(request)
        exit_code = 0
    except BaseException as exc:
        logger.critical(exc, exc_info=PRINT_STACK_TRACE)
        exit_code = 1

    return exit_code


def x_main_store_spice__mutmut_25(arguments: List[str] = None) -> int:
    """
    Run a job on SPICE to archive the |output netCDF files| to MASS.

    :param arguments: The command line arguments to be parsed.
    :type arguments: List[str]
    :return: Exit code
    :rtype: int
    """
    # Parse the arguments.
    args = parse_args_store(arguments, CDDS_STORE_SPICE_LOG_NAME)

    request = read_request(args.request)

    log_name = update_log_dir(args.log_name, request, COMPONENT)
    configure_logger(log_name, request.common.log_level, False, stream=args.stream)

    # Retrieve the logger.
    logger = logging.getLogger(None)

    # Log version.
    logger.info('Using CDDS Transfer version {}'.format(__version__))

    try:
        run_store_spice_job(request)
        exit_code = 0
    except BaseException as exc:
        logger.critical(exc, exc_info=PRINT_STACK_TRACE)
        exit_code = 1

    return exit_code


def x_main_store_spice__mutmut_26(arguments: List[str] = None) -> int:
    """
    Run a job on SPICE to archive the |output netCDF files| to MASS.

    :param arguments: The command line arguments to be parsed.
    :type arguments: List[str]
    :return: Exit code
    :rtype: int
    """
    # Parse the arguments.
    args = parse_args_store(arguments, CDDS_STORE_SPICE_LOG_NAME)

    request = read_request(args.request)

    log_name = update_log_dir(args.log_name, request, COMPONENT)
    configure_logger(log_name, request.common.log_level, False, stream=args.stream)

    # Retrieve the logger.
    logger = logging.getLogger(__name__)

    # Log version.
    logger.info(None)

    try:
        run_store_spice_job(request)
        exit_code = 0
    except BaseException as exc:
        logger.critical(exc, exc_info=PRINT_STACK_TRACE)
        exit_code = 1

    return exit_code


def x_main_store_spice__mutmut_27(arguments: List[str] = None) -> int:
    """
    Run a job on SPICE to archive the |output netCDF files| to MASS.

    :param arguments: The command line arguments to be parsed.
    :type arguments: List[str]
    :return: Exit code
    :rtype: int
    """
    # Parse the arguments.
    args = parse_args_store(arguments, CDDS_STORE_SPICE_LOG_NAME)

    request = read_request(args.request)

    log_name = update_log_dir(args.log_name, request, COMPONENT)
    configure_logger(log_name, request.common.log_level, False, stream=args.stream)

    # Retrieve the logger.
    logger = logging.getLogger(__name__)

    # Log version.
    logger.info('Using CDDS Transfer version {}'.format(None))

    try:
        run_store_spice_job(request)
        exit_code = 0
    except BaseException as exc:
        logger.critical(exc, exc_info=PRINT_STACK_TRACE)
        exit_code = 1

    return exit_code


def x_main_store_spice__mutmut_28(arguments: List[str] = None) -> int:
    """
    Run a job on SPICE to archive the |output netCDF files| to MASS.

    :param arguments: The command line arguments to be parsed.
    :type arguments: List[str]
    :return: Exit code
    :rtype: int
    """
    # Parse the arguments.
    args = parse_args_store(arguments, CDDS_STORE_SPICE_LOG_NAME)

    request = read_request(args.request)

    log_name = update_log_dir(args.log_name, request, COMPONENT)
    configure_logger(log_name, request.common.log_level, False, stream=args.stream)

    # Retrieve the logger.
    logger = logging.getLogger(__name__)

    # Log version.
    logger.info('XXUsing CDDS Transfer version {}XX'.format(__version__))

    try:
        run_store_spice_job(request)
        exit_code = 0
    except BaseException as exc:
        logger.critical(exc, exc_info=PRINT_STACK_TRACE)
        exit_code = 1

    return exit_code


def x_main_store_spice__mutmut_29(arguments: List[str] = None) -> int:
    """
    Run a job on SPICE to archive the |output netCDF files| to MASS.

    :param arguments: The command line arguments to be parsed.
    :type arguments: List[str]
    :return: Exit code
    :rtype: int
    """
    # Parse the arguments.
    args = parse_args_store(arguments, CDDS_STORE_SPICE_LOG_NAME)

    request = read_request(args.request)

    log_name = update_log_dir(args.log_name, request, COMPONENT)
    configure_logger(log_name, request.common.log_level, False, stream=args.stream)

    # Retrieve the logger.
    logger = logging.getLogger(__name__)

    # Log version.
    logger.info('using cdds transfer version {}'.format(__version__))

    try:
        run_store_spice_job(request)
        exit_code = 0
    except BaseException as exc:
        logger.critical(exc, exc_info=PRINT_STACK_TRACE)
        exit_code = 1

    return exit_code


def x_main_store_spice__mutmut_30(arguments: List[str] = None) -> int:
    """
    Run a job on SPICE to archive the |output netCDF files| to MASS.

    :param arguments: The command line arguments to be parsed.
    :type arguments: List[str]
    :return: Exit code
    :rtype: int
    """
    # Parse the arguments.
    args = parse_args_store(arguments, CDDS_STORE_SPICE_LOG_NAME)

    request = read_request(args.request)

    log_name = update_log_dir(args.log_name, request, COMPONENT)
    configure_logger(log_name, request.common.log_level, False, stream=args.stream)

    # Retrieve the logger.
    logger = logging.getLogger(__name__)

    # Log version.
    logger.info('USING CDDS TRANSFER VERSION {}'.format(__version__))

    try:
        run_store_spice_job(request)
        exit_code = 0
    except BaseException as exc:
        logger.critical(exc, exc_info=PRINT_STACK_TRACE)
        exit_code = 1

    return exit_code


def x_main_store_spice__mutmut_31(arguments: List[str] = None) -> int:
    """
    Run a job on SPICE to archive the |output netCDF files| to MASS.

    :param arguments: The command line arguments to be parsed.
    :type arguments: List[str]
    :return: Exit code
    :rtype: int
    """
    # Parse the arguments.
    args = parse_args_store(arguments, CDDS_STORE_SPICE_LOG_NAME)

    request = read_request(args.request)

    log_name = update_log_dir(args.log_name, request, COMPONENT)
    configure_logger(log_name, request.common.log_level, False, stream=args.stream)

    # Retrieve the logger.
    logger = logging.getLogger(__name__)

    # Log version.
    logger.info('Using CDDS Transfer version {}'.format(__version__))

    try:
        run_store_spice_job(None)
        exit_code = 0
    except BaseException as exc:
        logger.critical(exc, exc_info=PRINT_STACK_TRACE)
        exit_code = 1

    return exit_code


def x_main_store_spice__mutmut_32(arguments: List[str] = None) -> int:
    """
    Run a job on SPICE to archive the |output netCDF files| to MASS.

    :param arguments: The command line arguments to be parsed.
    :type arguments: List[str]
    :return: Exit code
    :rtype: int
    """
    # Parse the arguments.
    args = parse_args_store(arguments, CDDS_STORE_SPICE_LOG_NAME)

    request = read_request(args.request)

    log_name = update_log_dir(args.log_name, request, COMPONENT)
    configure_logger(log_name, request.common.log_level, False, stream=args.stream)

    # Retrieve the logger.
    logger = logging.getLogger(__name__)

    # Log version.
    logger.info('Using CDDS Transfer version {}'.format(__version__))

    try:
        run_store_spice_job(request)
        exit_code = None
    except BaseException as exc:
        logger.critical(exc, exc_info=PRINT_STACK_TRACE)
        exit_code = 1

    return exit_code


def x_main_store_spice__mutmut_33(arguments: List[str] = None) -> int:
    """
    Run a job on SPICE to archive the |output netCDF files| to MASS.

    :param arguments: The command line arguments to be parsed.
    :type arguments: List[str]
    :return: Exit code
    :rtype: int
    """
    # Parse the arguments.
    args = parse_args_store(arguments, CDDS_STORE_SPICE_LOG_NAME)

    request = read_request(args.request)

    log_name = update_log_dir(args.log_name, request, COMPONENT)
    configure_logger(log_name, request.common.log_level, False, stream=args.stream)

    # Retrieve the logger.
    logger = logging.getLogger(__name__)

    # Log version.
    logger.info('Using CDDS Transfer version {}'.format(__version__))

    try:
        run_store_spice_job(request)
        exit_code = 1
    except BaseException as exc:
        logger.critical(exc, exc_info=PRINT_STACK_TRACE)
        exit_code = 1

    return exit_code


def x_main_store_spice__mutmut_34(arguments: List[str] = None) -> int:
    """
    Run a job on SPICE to archive the |output netCDF files| to MASS.

    :param arguments: The command line arguments to be parsed.
    :type arguments: List[str]
    :return: Exit code
    :rtype: int
    """
    # Parse the arguments.
    args = parse_args_store(arguments, CDDS_STORE_SPICE_LOG_NAME)

    request = read_request(args.request)

    log_name = update_log_dir(args.log_name, request, COMPONENT)
    configure_logger(log_name, request.common.log_level, False, stream=args.stream)

    # Retrieve the logger.
    logger = logging.getLogger(__name__)

    # Log version.
    logger.info('Using CDDS Transfer version {}'.format(__version__))

    try:
        run_store_spice_job(request)
        exit_code = 0
    except BaseException as exc:
        logger.critical(None, exc_info=PRINT_STACK_TRACE)
        exit_code = 1

    return exit_code


def x_main_store_spice__mutmut_35(arguments: List[str] = None) -> int:
    """
    Run a job on SPICE to archive the |output netCDF files| to MASS.

    :param arguments: The command line arguments to be parsed.
    :type arguments: List[str]
    :return: Exit code
    :rtype: int
    """
    # Parse the arguments.
    args = parse_args_store(arguments, CDDS_STORE_SPICE_LOG_NAME)

    request = read_request(args.request)

    log_name = update_log_dir(args.log_name, request, COMPONENT)
    configure_logger(log_name, request.common.log_level, False, stream=args.stream)

    # Retrieve the logger.
    logger = logging.getLogger(__name__)

    # Log version.
    logger.info('Using CDDS Transfer version {}'.format(__version__))

    try:
        run_store_spice_job(request)
        exit_code = 0
    except BaseException as exc:
        logger.critical(exc, exc_info=None)
        exit_code = 1

    return exit_code


def x_main_store_spice__mutmut_36(arguments: List[str] = None) -> int:
    """
    Run a job on SPICE to archive the |output netCDF files| to MASS.

    :param arguments: The command line arguments to be parsed.
    :type arguments: List[str]
    :return: Exit code
    :rtype: int
    """
    # Parse the arguments.
    args = parse_args_store(arguments, CDDS_STORE_SPICE_LOG_NAME)

    request = read_request(args.request)

    log_name = update_log_dir(args.log_name, request, COMPONENT)
    configure_logger(log_name, request.common.log_level, False, stream=args.stream)

    # Retrieve the logger.
    logger = logging.getLogger(__name__)

    # Log version.
    logger.info('Using CDDS Transfer version {}'.format(__version__))

    try:
        run_store_spice_job(request)
        exit_code = 0
    except BaseException as exc:
        logger.critical(exc_info=PRINT_STACK_TRACE)
        exit_code = 1

    return exit_code


def x_main_store_spice__mutmut_37(arguments: List[str] = None) -> int:
    """
    Run a job on SPICE to archive the |output netCDF files| to MASS.

    :param arguments: The command line arguments to be parsed.
    :type arguments: List[str]
    :return: Exit code
    :rtype: int
    """
    # Parse the arguments.
    args = parse_args_store(arguments, CDDS_STORE_SPICE_LOG_NAME)

    request = read_request(args.request)

    log_name = update_log_dir(args.log_name, request, COMPONENT)
    configure_logger(log_name, request.common.log_level, False, stream=args.stream)

    # Retrieve the logger.
    logger = logging.getLogger(__name__)

    # Log version.
    logger.info('Using CDDS Transfer version {}'.format(__version__))

    try:
        run_store_spice_job(request)
        exit_code = 0
    except BaseException as exc:
        logger.critical(exc, )
        exit_code = 1

    return exit_code


def x_main_store_spice__mutmut_38(arguments: List[str] = None) -> int:
    """
    Run a job on SPICE to archive the |output netCDF files| to MASS.

    :param arguments: The command line arguments to be parsed.
    :type arguments: List[str]
    :return: Exit code
    :rtype: int
    """
    # Parse the arguments.
    args = parse_args_store(arguments, CDDS_STORE_SPICE_LOG_NAME)

    request = read_request(args.request)

    log_name = update_log_dir(args.log_name, request, COMPONENT)
    configure_logger(log_name, request.common.log_level, False, stream=args.stream)

    # Retrieve the logger.
    logger = logging.getLogger(__name__)

    # Log version.
    logger.info('Using CDDS Transfer version {}'.format(__version__))

    try:
        run_store_spice_job(request)
        exit_code = 0
    except BaseException as exc:
        logger.critical(exc, exc_info=PRINT_STACK_TRACE)
        exit_code = None

    return exit_code


def x_main_store_spice__mutmut_39(arguments: List[str] = None) -> int:
    """
    Run a job on SPICE to archive the |output netCDF files| to MASS.

    :param arguments: The command line arguments to be parsed.
    :type arguments: List[str]
    :return: Exit code
    :rtype: int
    """
    # Parse the arguments.
    args = parse_args_store(arguments, CDDS_STORE_SPICE_LOG_NAME)

    request = read_request(args.request)

    log_name = update_log_dir(args.log_name, request, COMPONENT)
    configure_logger(log_name, request.common.log_level, False, stream=args.stream)

    # Retrieve the logger.
    logger = logging.getLogger(__name__)

    # Log version.
    logger.info('Using CDDS Transfer version {}'.format(__version__))

    try:
        run_store_spice_job(request)
        exit_code = 0
    except BaseException as exc:
        logger.critical(exc, exc_info=PRINT_STACK_TRACE)
        exit_code = 2

    return exit_code

x_main_store_spice__mutmut_mutants : ClassVar[MutantDict] = {
'x_main_store_spice__mutmut_1': x_main_store_spice__mutmut_1, 
    'x_main_store_spice__mutmut_2': x_main_store_spice__mutmut_2, 
    'x_main_store_spice__mutmut_3': x_main_store_spice__mutmut_3, 
    'x_main_store_spice__mutmut_4': x_main_store_spice__mutmut_4, 
    'x_main_store_spice__mutmut_5': x_main_store_spice__mutmut_5, 
    'x_main_store_spice__mutmut_6': x_main_store_spice__mutmut_6, 
    'x_main_store_spice__mutmut_7': x_main_store_spice__mutmut_7, 
    'x_main_store_spice__mutmut_8': x_main_store_spice__mutmut_8, 
    'x_main_store_spice__mutmut_9': x_main_store_spice__mutmut_9, 
    'x_main_store_spice__mutmut_10': x_main_store_spice__mutmut_10, 
    'x_main_store_spice__mutmut_11': x_main_store_spice__mutmut_11, 
    'x_main_store_spice__mutmut_12': x_main_store_spice__mutmut_12, 
    'x_main_store_spice__mutmut_13': x_main_store_spice__mutmut_13, 
    'x_main_store_spice__mutmut_14': x_main_store_spice__mutmut_14, 
    'x_main_store_spice__mutmut_15': x_main_store_spice__mutmut_15, 
    'x_main_store_spice__mutmut_16': x_main_store_spice__mutmut_16, 
    'x_main_store_spice__mutmut_17': x_main_store_spice__mutmut_17, 
    'x_main_store_spice__mutmut_18': x_main_store_spice__mutmut_18, 
    'x_main_store_spice__mutmut_19': x_main_store_spice__mutmut_19, 
    'x_main_store_spice__mutmut_20': x_main_store_spice__mutmut_20, 
    'x_main_store_spice__mutmut_21': x_main_store_spice__mutmut_21, 
    'x_main_store_spice__mutmut_22': x_main_store_spice__mutmut_22, 
    'x_main_store_spice__mutmut_23': x_main_store_spice__mutmut_23, 
    'x_main_store_spice__mutmut_24': x_main_store_spice__mutmut_24, 
    'x_main_store_spice__mutmut_25': x_main_store_spice__mutmut_25, 
    'x_main_store_spice__mutmut_26': x_main_store_spice__mutmut_26, 
    'x_main_store_spice__mutmut_27': x_main_store_spice__mutmut_27, 
    'x_main_store_spice__mutmut_28': x_main_store_spice__mutmut_28, 
    'x_main_store_spice__mutmut_29': x_main_store_spice__mutmut_29, 
    'x_main_store_spice__mutmut_30': x_main_store_spice__mutmut_30, 
    'x_main_store_spice__mutmut_31': x_main_store_spice__mutmut_31, 
    'x_main_store_spice__mutmut_32': x_main_store_spice__mutmut_32, 
    'x_main_store_spice__mutmut_33': x_main_store_spice__mutmut_33, 
    'x_main_store_spice__mutmut_34': x_main_store_spice__mutmut_34, 
    'x_main_store_spice__mutmut_35': x_main_store_spice__mutmut_35, 
    'x_main_store_spice__mutmut_36': x_main_store_spice__mutmut_36, 
    'x_main_store_spice__mutmut_37': x_main_store_spice__mutmut_37, 
    'x_main_store_spice__mutmut_38': x_main_store_spice__mutmut_38, 
    'x_main_store_spice__mutmut_39': x_main_store_spice__mutmut_39
}

def main_store_spice(*args, **kwargs):
    result = _mutmut_trampoline(x_main_store_spice__mutmut_orig, x_main_store_spice__mutmut_mutants, args, kwargs)
    return result 

main_store_spice.__signature__ = _mutmut_signature(x_main_store_spice__mutmut_orig)
x_main_store_spice__mutmut_orig.__name__ = 'x_main_store_spice'


def main_publish(arguments=None):
    """

    Parameters
    ----------
    arguments

    Returns
    -------

    """
    raise NotImplementedError()


def x_parse_args_store__mutmut_orig(user_arguments: List[str], default_log_name: str) -> Namespace:
    """
    Return the names of the command line arguments for ``cdds_store`` and their validated values.

    If this function is called from the Python interpreter with ``arguments`` that contains any
    of the ``--version``, ``-h`` or ``--help`` options, the Python interpreter will be terminated.

    :param user_arguments: The command line arguments to be parsed.
    :type user_arguments: List[str]
    :param default_log_name: The default log file name if not given by the arguments
    :type default_log_name: str
    :return: The names of the command line arguments and their validated values.
    :rtype: Namespace
    """
    arguments = user_arguments
    parser = argparse.ArgumentParser(
        description='Archive the output netCDF files in MASS.',
        formatter_class=argparse.ArgumentDefaultsHelpFormatter)
    parser.add_argument(
        'request', help=(
            'The full path to the configuration file containing the information from '
            'the request.'))
    help_msg = ('The full path to the file containing the MIP requested '
                'variables that have passed quality control and approved for '
                'archiving. The variables are listed in the form '
                '"<mip_table_id>/<mip_requested_variable_name>", one per '
                'line.')
    parser.add_argument('-m', '--mip_approved_variables_path', default='', help=help_msg)
    help_msg = ('Specify the stream from which to archive. If not specified, '
                'data from all streams present will be archived.')
    parser.add_argument('--stream', help=help_msg)

    # Only for functional tests:
    parser.add_argument(
        '-l', '--log_name', default=default_log_name, help=(
            'The name of the log file. The log file will be written to the '
            'current working directory unless the full path is provided. Set '
            'the value to an empty string to only send messages to the screen '
            'i.e., do not create a log file.'))
    args = parser.parse_args(arguments)
    return args


def x_parse_args_store__mutmut_1(user_arguments: List[str], default_log_name: str) -> Namespace:
    """
    Return the names of the command line arguments for ``cdds_store`` and their validated values.

    If this function is called from the Python interpreter with ``arguments`` that contains any
    of the ``--version``, ``-h`` or ``--help`` options, the Python interpreter will be terminated.

    :param user_arguments: The command line arguments to be parsed.
    :type user_arguments: List[str]
    :param default_log_name: The default log file name if not given by the arguments
    :type default_log_name: str
    :return: The names of the command line arguments and their validated values.
    :rtype: Namespace
    """
    arguments = None
    parser = argparse.ArgumentParser(
        description='Archive the output netCDF files in MASS.',
        formatter_class=argparse.ArgumentDefaultsHelpFormatter)
    parser.add_argument(
        'request', help=(
            'The full path to the configuration file containing the information from '
            'the request.'))
    help_msg = ('The full path to the file containing the MIP requested '
                'variables that have passed quality control and approved for '
                'archiving. The variables are listed in the form '
                '"<mip_table_id>/<mip_requested_variable_name>", one per '
                'line.')
    parser.add_argument('-m', '--mip_approved_variables_path', default='', help=help_msg)
    help_msg = ('Specify the stream from which to archive. If not specified, '
                'data from all streams present will be archived.')
    parser.add_argument('--stream', help=help_msg)

    # Only for functional tests:
    parser.add_argument(
        '-l', '--log_name', default=default_log_name, help=(
            'The name of the log file. The log file will be written to the '
            'current working directory unless the full path is provided. Set '
            'the value to an empty string to only send messages to the screen '
            'i.e., do not create a log file.'))
    args = parser.parse_args(arguments)
    return args


def x_parse_args_store__mutmut_2(user_arguments: List[str], default_log_name: str) -> Namespace:
    """
    Return the names of the command line arguments for ``cdds_store`` and their validated values.

    If this function is called from the Python interpreter with ``arguments`` that contains any
    of the ``--version``, ``-h`` or ``--help`` options, the Python interpreter will be terminated.

    :param user_arguments: The command line arguments to be parsed.
    :type user_arguments: List[str]
    :param default_log_name: The default log file name if not given by the arguments
    :type default_log_name: str
    :return: The names of the command line arguments and their validated values.
    :rtype: Namespace
    """
    arguments = user_arguments
    parser = None
    parser.add_argument(
        'request', help=(
            'The full path to the configuration file containing the information from '
            'the request.'))
    help_msg = ('The full path to the file containing the MIP requested '
                'variables that have passed quality control and approved for '
                'archiving. The variables are listed in the form '
                '"<mip_table_id>/<mip_requested_variable_name>", one per '
                'line.')
    parser.add_argument('-m', '--mip_approved_variables_path', default='', help=help_msg)
    help_msg = ('Specify the stream from which to archive. If not specified, '
                'data from all streams present will be archived.')
    parser.add_argument('--stream', help=help_msg)

    # Only for functional tests:
    parser.add_argument(
        '-l', '--log_name', default=default_log_name, help=(
            'The name of the log file. The log file will be written to the '
            'current working directory unless the full path is provided. Set '
            'the value to an empty string to only send messages to the screen '
            'i.e., do not create a log file.'))
    args = parser.parse_args(arguments)
    return args


def x_parse_args_store__mutmut_3(user_arguments: List[str], default_log_name: str) -> Namespace:
    """
    Return the names of the command line arguments for ``cdds_store`` and their validated values.

    If this function is called from the Python interpreter with ``arguments`` that contains any
    of the ``--version``, ``-h`` or ``--help`` options, the Python interpreter will be terminated.

    :param user_arguments: The command line arguments to be parsed.
    :type user_arguments: List[str]
    :param default_log_name: The default log file name if not given by the arguments
    :type default_log_name: str
    :return: The names of the command line arguments and their validated values.
    :rtype: Namespace
    """
    arguments = user_arguments
    parser = argparse.ArgumentParser(
        description=None,
        formatter_class=argparse.ArgumentDefaultsHelpFormatter)
    parser.add_argument(
        'request', help=(
            'The full path to the configuration file containing the information from '
            'the request.'))
    help_msg = ('The full path to the file containing the MIP requested '
                'variables that have passed quality control and approved for '
                'archiving. The variables are listed in the form '
                '"<mip_table_id>/<mip_requested_variable_name>", one per '
                'line.')
    parser.add_argument('-m', '--mip_approved_variables_path', default='', help=help_msg)
    help_msg = ('Specify the stream from which to archive. If not specified, '
                'data from all streams present will be archived.')
    parser.add_argument('--stream', help=help_msg)

    # Only for functional tests:
    parser.add_argument(
        '-l', '--log_name', default=default_log_name, help=(
            'The name of the log file. The log file will be written to the '
            'current working directory unless the full path is provided. Set '
            'the value to an empty string to only send messages to the screen '
            'i.e., do not create a log file.'))
    args = parser.parse_args(arguments)
    return args


def x_parse_args_store__mutmut_4(user_arguments: List[str], default_log_name: str) -> Namespace:
    """
    Return the names of the command line arguments for ``cdds_store`` and their validated values.

    If this function is called from the Python interpreter with ``arguments`` that contains any
    of the ``--version``, ``-h`` or ``--help`` options, the Python interpreter will be terminated.

    :param user_arguments: The command line arguments to be parsed.
    :type user_arguments: List[str]
    :param default_log_name: The default log file name if not given by the arguments
    :type default_log_name: str
    :return: The names of the command line arguments and their validated values.
    :rtype: Namespace
    """
    arguments = user_arguments
    parser = argparse.ArgumentParser(
        description='Archive the output netCDF files in MASS.',
        formatter_class=None)
    parser.add_argument(
        'request', help=(
            'The full path to the configuration file containing the information from '
            'the request.'))
    help_msg = ('The full path to the file containing the MIP requested '
                'variables that have passed quality control and approved for '
                'archiving. The variables are listed in the form '
                '"<mip_table_id>/<mip_requested_variable_name>", one per '
                'line.')
    parser.add_argument('-m', '--mip_approved_variables_path', default='', help=help_msg)
    help_msg = ('Specify the stream from which to archive. If not specified, '
                'data from all streams present will be archived.')
    parser.add_argument('--stream', help=help_msg)

    # Only for functional tests:
    parser.add_argument(
        '-l', '--log_name', default=default_log_name, help=(
            'The name of the log file. The log file will be written to the '
            'current working directory unless the full path is provided. Set '
            'the value to an empty string to only send messages to the screen '
            'i.e., do not create a log file.'))
    args = parser.parse_args(arguments)
    return args


def x_parse_args_store__mutmut_5(user_arguments: List[str], default_log_name: str) -> Namespace:
    """
    Return the names of the command line arguments for ``cdds_store`` and their validated values.

    If this function is called from the Python interpreter with ``arguments`` that contains any
    of the ``--version``, ``-h`` or ``--help`` options, the Python interpreter will be terminated.

    :param user_arguments: The command line arguments to be parsed.
    :type user_arguments: List[str]
    :param default_log_name: The default log file name if not given by the arguments
    :type default_log_name: str
    :return: The names of the command line arguments and their validated values.
    :rtype: Namespace
    """
    arguments = user_arguments
    parser = argparse.ArgumentParser(
        formatter_class=argparse.ArgumentDefaultsHelpFormatter)
    parser.add_argument(
        'request', help=(
            'The full path to the configuration file containing the information from '
            'the request.'))
    help_msg = ('The full path to the file containing the MIP requested '
                'variables that have passed quality control and approved for '
                'archiving. The variables are listed in the form '
                '"<mip_table_id>/<mip_requested_variable_name>", one per '
                'line.')
    parser.add_argument('-m', '--mip_approved_variables_path', default='', help=help_msg)
    help_msg = ('Specify the stream from which to archive. If not specified, '
                'data from all streams present will be archived.')
    parser.add_argument('--stream', help=help_msg)

    # Only for functional tests:
    parser.add_argument(
        '-l', '--log_name', default=default_log_name, help=(
            'The name of the log file. The log file will be written to the '
            'current working directory unless the full path is provided. Set '
            'the value to an empty string to only send messages to the screen '
            'i.e., do not create a log file.'))
    args = parser.parse_args(arguments)
    return args


def x_parse_args_store__mutmut_6(user_arguments: List[str], default_log_name: str) -> Namespace:
    """
    Return the names of the command line arguments for ``cdds_store`` and their validated values.

    If this function is called from the Python interpreter with ``arguments`` that contains any
    of the ``--version``, ``-h`` or ``--help`` options, the Python interpreter will be terminated.

    :param user_arguments: The command line arguments to be parsed.
    :type user_arguments: List[str]
    :param default_log_name: The default log file name if not given by the arguments
    :type default_log_name: str
    :return: The names of the command line arguments and their validated values.
    :rtype: Namespace
    """
    arguments = user_arguments
    parser = argparse.ArgumentParser(
        description='Archive the output netCDF files in MASS.',
        )
    parser.add_argument(
        'request', help=(
            'The full path to the configuration file containing the information from '
            'the request.'))
    help_msg = ('The full path to the file containing the MIP requested '
                'variables that have passed quality control and approved for '
                'archiving. The variables are listed in the form '
                '"<mip_table_id>/<mip_requested_variable_name>", one per '
                'line.')
    parser.add_argument('-m', '--mip_approved_variables_path', default='', help=help_msg)
    help_msg = ('Specify the stream from which to archive. If not specified, '
                'data from all streams present will be archived.')
    parser.add_argument('--stream', help=help_msg)

    # Only for functional tests:
    parser.add_argument(
        '-l', '--log_name', default=default_log_name, help=(
            'The name of the log file. The log file will be written to the '
            'current working directory unless the full path is provided. Set '
            'the value to an empty string to only send messages to the screen '
            'i.e., do not create a log file.'))
    args = parser.parse_args(arguments)
    return args


def x_parse_args_store__mutmut_7(user_arguments: List[str], default_log_name: str) -> Namespace:
    """
    Return the names of the command line arguments for ``cdds_store`` and their validated values.

    If this function is called from the Python interpreter with ``arguments`` that contains any
    of the ``--version``, ``-h`` or ``--help`` options, the Python interpreter will be terminated.

    :param user_arguments: The command line arguments to be parsed.
    :type user_arguments: List[str]
    :param default_log_name: The default log file name if not given by the arguments
    :type default_log_name: str
    :return: The names of the command line arguments and their validated values.
    :rtype: Namespace
    """
    arguments = user_arguments
    parser = argparse.ArgumentParser(
        description='XXArchive the output netCDF files in MASS.XX',
        formatter_class=argparse.ArgumentDefaultsHelpFormatter)
    parser.add_argument(
        'request', help=(
            'The full path to the configuration file containing the information from '
            'the request.'))
    help_msg = ('The full path to the file containing the MIP requested '
                'variables that have passed quality control and approved for '
                'archiving. The variables are listed in the form '
                '"<mip_table_id>/<mip_requested_variable_name>", one per '
                'line.')
    parser.add_argument('-m', '--mip_approved_variables_path', default='', help=help_msg)
    help_msg = ('Specify the stream from which to archive. If not specified, '
                'data from all streams present will be archived.')
    parser.add_argument('--stream', help=help_msg)

    # Only for functional tests:
    parser.add_argument(
        '-l', '--log_name', default=default_log_name, help=(
            'The name of the log file. The log file will be written to the '
            'current working directory unless the full path is provided. Set '
            'the value to an empty string to only send messages to the screen '
            'i.e., do not create a log file.'))
    args = parser.parse_args(arguments)
    return args


def x_parse_args_store__mutmut_8(user_arguments: List[str], default_log_name: str) -> Namespace:
    """
    Return the names of the command line arguments for ``cdds_store`` and their validated values.

    If this function is called from the Python interpreter with ``arguments`` that contains any
    of the ``--version``, ``-h`` or ``--help`` options, the Python interpreter will be terminated.

    :param user_arguments: The command line arguments to be parsed.
    :type user_arguments: List[str]
    :param default_log_name: The default log file name if not given by the arguments
    :type default_log_name: str
    :return: The names of the command line arguments and their validated values.
    :rtype: Namespace
    """
    arguments = user_arguments
    parser = argparse.ArgumentParser(
        description='archive the output netcdf files in mass.',
        formatter_class=argparse.ArgumentDefaultsHelpFormatter)
    parser.add_argument(
        'request', help=(
            'The full path to the configuration file containing the information from '
            'the request.'))
    help_msg = ('The full path to the file containing the MIP requested '
                'variables that have passed quality control and approved for '
                'archiving. The variables are listed in the form '
                '"<mip_table_id>/<mip_requested_variable_name>", one per '
                'line.')
    parser.add_argument('-m', '--mip_approved_variables_path', default='', help=help_msg)
    help_msg = ('Specify the stream from which to archive. If not specified, '
                'data from all streams present will be archived.')
    parser.add_argument('--stream', help=help_msg)

    # Only for functional tests:
    parser.add_argument(
        '-l', '--log_name', default=default_log_name, help=(
            'The name of the log file. The log file will be written to the '
            'current working directory unless the full path is provided. Set '
            'the value to an empty string to only send messages to the screen '
            'i.e., do not create a log file.'))
    args = parser.parse_args(arguments)
    return args


def x_parse_args_store__mutmut_9(user_arguments: List[str], default_log_name: str) -> Namespace:
    """
    Return the names of the command line arguments for ``cdds_store`` and their validated values.

    If this function is called from the Python interpreter with ``arguments`` that contains any
    of the ``--version``, ``-h`` or ``--help`` options, the Python interpreter will be terminated.

    :param user_arguments: The command line arguments to be parsed.
    :type user_arguments: List[str]
    :param default_log_name: The default log file name if not given by the arguments
    :type default_log_name: str
    :return: The names of the command line arguments and their validated values.
    :rtype: Namespace
    """
    arguments = user_arguments
    parser = argparse.ArgumentParser(
        description='ARCHIVE THE OUTPUT NETCDF FILES IN MASS.',
        formatter_class=argparse.ArgumentDefaultsHelpFormatter)
    parser.add_argument(
        'request', help=(
            'The full path to the configuration file containing the information from '
            'the request.'))
    help_msg = ('The full path to the file containing the MIP requested '
                'variables that have passed quality control and approved for '
                'archiving. The variables are listed in the form '
                '"<mip_table_id>/<mip_requested_variable_name>", one per '
                'line.')
    parser.add_argument('-m', '--mip_approved_variables_path', default='', help=help_msg)
    help_msg = ('Specify the stream from which to archive. If not specified, '
                'data from all streams present will be archived.')
    parser.add_argument('--stream', help=help_msg)

    # Only for functional tests:
    parser.add_argument(
        '-l', '--log_name', default=default_log_name, help=(
            'The name of the log file. The log file will be written to the '
            'current working directory unless the full path is provided. Set '
            'the value to an empty string to only send messages to the screen '
            'i.e., do not create a log file.'))
    args = parser.parse_args(arguments)
    return args


def x_parse_args_store__mutmut_10(user_arguments: List[str], default_log_name: str) -> Namespace:
    """
    Return the names of the command line arguments for ``cdds_store`` and their validated values.

    If this function is called from the Python interpreter with ``arguments`` that contains any
    of the ``--version``, ``-h`` or ``--help`` options, the Python interpreter will be terminated.

    :param user_arguments: The command line arguments to be parsed.
    :type user_arguments: List[str]
    :param default_log_name: The default log file name if not given by the arguments
    :type default_log_name: str
    :return: The names of the command line arguments and their validated values.
    :rtype: Namespace
    """
    arguments = user_arguments
    parser = argparse.ArgumentParser(
        description='Archive the output netCDF files in MASS.',
        formatter_class=argparse.ArgumentDefaultsHelpFormatter)
    parser.add_argument(
        None, help=(
            'The full path to the configuration file containing the information from '
            'the request.'))
    help_msg = ('The full path to the file containing the MIP requested '
                'variables that have passed quality control and approved for '
                'archiving. The variables are listed in the form '
                '"<mip_table_id>/<mip_requested_variable_name>", one per '
                'line.')
    parser.add_argument('-m', '--mip_approved_variables_path', default='', help=help_msg)
    help_msg = ('Specify the stream from which to archive. If not specified, '
                'data from all streams present will be archived.')
    parser.add_argument('--stream', help=help_msg)

    # Only for functional tests:
    parser.add_argument(
        '-l', '--log_name', default=default_log_name, help=(
            'The name of the log file. The log file will be written to the '
            'current working directory unless the full path is provided. Set '
            'the value to an empty string to only send messages to the screen '
            'i.e., do not create a log file.'))
    args = parser.parse_args(arguments)
    return args


def x_parse_args_store__mutmut_11(user_arguments: List[str], default_log_name: str) -> Namespace:
    """
    Return the names of the command line arguments for ``cdds_store`` and their validated values.

    If this function is called from the Python interpreter with ``arguments`` that contains any
    of the ``--version``, ``-h`` or ``--help`` options, the Python interpreter will be terminated.

    :param user_arguments: The command line arguments to be parsed.
    :type user_arguments: List[str]
    :param default_log_name: The default log file name if not given by the arguments
    :type default_log_name: str
    :return: The names of the command line arguments and their validated values.
    :rtype: Namespace
    """
    arguments = user_arguments
    parser = argparse.ArgumentParser(
        description='Archive the output netCDF files in MASS.',
        formatter_class=argparse.ArgumentDefaultsHelpFormatter)
    parser.add_argument(
        'request', help=None)
    help_msg = ('The full path to the file containing the MIP requested '
                'variables that have passed quality control and approved for '
                'archiving. The variables are listed in the form '
                '"<mip_table_id>/<mip_requested_variable_name>", one per '
                'line.')
    parser.add_argument('-m', '--mip_approved_variables_path', default='', help=help_msg)
    help_msg = ('Specify the stream from which to archive. If not specified, '
                'data from all streams present will be archived.')
    parser.add_argument('--stream', help=help_msg)

    # Only for functional tests:
    parser.add_argument(
        '-l', '--log_name', default=default_log_name, help=(
            'The name of the log file. The log file will be written to the '
            'current working directory unless the full path is provided. Set '
            'the value to an empty string to only send messages to the screen '
            'i.e., do not create a log file.'))
    args = parser.parse_args(arguments)
    return args


def x_parse_args_store__mutmut_12(user_arguments: List[str], default_log_name: str) -> Namespace:
    """
    Return the names of the command line arguments for ``cdds_store`` and their validated values.

    If this function is called from the Python interpreter with ``arguments`` that contains any
    of the ``--version``, ``-h`` or ``--help`` options, the Python interpreter will be terminated.

    :param user_arguments: The command line arguments to be parsed.
    :type user_arguments: List[str]
    :param default_log_name: The default log file name if not given by the arguments
    :type default_log_name: str
    :return: The names of the command line arguments and their validated values.
    :rtype: Namespace
    """
    arguments = user_arguments
    parser = argparse.ArgumentParser(
        description='Archive the output netCDF files in MASS.',
        formatter_class=argparse.ArgumentDefaultsHelpFormatter)
    parser.add_argument(
        help=(
            'The full path to the configuration file containing the information from '
            'the request.'))
    help_msg = ('The full path to the file containing the MIP requested '
                'variables that have passed quality control and approved for '
                'archiving. The variables are listed in the form '
                '"<mip_table_id>/<mip_requested_variable_name>", one per '
                'line.')
    parser.add_argument('-m', '--mip_approved_variables_path', default='', help=help_msg)
    help_msg = ('Specify the stream from which to archive. If not specified, '
                'data from all streams present will be archived.')
    parser.add_argument('--stream', help=help_msg)

    # Only for functional tests:
    parser.add_argument(
        '-l', '--log_name', default=default_log_name, help=(
            'The name of the log file. The log file will be written to the '
            'current working directory unless the full path is provided. Set '
            'the value to an empty string to only send messages to the screen '
            'i.e., do not create a log file.'))
    args = parser.parse_args(arguments)
    return args


def x_parse_args_store__mutmut_13(user_arguments: List[str], default_log_name: str) -> Namespace:
    """
    Return the names of the command line arguments for ``cdds_store`` and their validated values.

    If this function is called from the Python interpreter with ``arguments`` that contains any
    of the ``--version``, ``-h`` or ``--help`` options, the Python interpreter will be terminated.

    :param user_arguments: The command line arguments to be parsed.
    :type user_arguments: List[str]
    :param default_log_name: The default log file name if not given by the arguments
    :type default_log_name: str
    :return: The names of the command line arguments and their validated values.
    :rtype: Namespace
    """
    arguments = user_arguments
    parser = argparse.ArgumentParser(
        description='Archive the output netCDF files in MASS.',
        formatter_class=argparse.ArgumentDefaultsHelpFormatter)
    parser.add_argument(
        'request', )
    help_msg = ('The full path to the file containing the MIP requested '
                'variables that have passed quality control and approved for '
                'archiving. The variables are listed in the form '
                '"<mip_table_id>/<mip_requested_variable_name>", one per '
                'line.')
    parser.add_argument('-m', '--mip_approved_variables_path', default='', help=help_msg)
    help_msg = ('Specify the stream from which to archive. If not specified, '
                'data from all streams present will be archived.')
    parser.add_argument('--stream', help=help_msg)

    # Only for functional tests:
    parser.add_argument(
        '-l', '--log_name', default=default_log_name, help=(
            'The name of the log file. The log file will be written to the '
            'current working directory unless the full path is provided. Set '
            'the value to an empty string to only send messages to the screen '
            'i.e., do not create a log file.'))
    args = parser.parse_args(arguments)
    return args


def x_parse_args_store__mutmut_14(user_arguments: List[str], default_log_name: str) -> Namespace:
    """
    Return the names of the command line arguments for ``cdds_store`` and their validated values.

    If this function is called from the Python interpreter with ``arguments`` that contains any
    of the ``--version``, ``-h`` or ``--help`` options, the Python interpreter will be terminated.

    :param user_arguments: The command line arguments to be parsed.
    :type user_arguments: List[str]
    :param default_log_name: The default log file name if not given by the arguments
    :type default_log_name: str
    :return: The names of the command line arguments and their validated values.
    :rtype: Namespace
    """
    arguments = user_arguments
    parser = argparse.ArgumentParser(
        description='Archive the output netCDF files in MASS.',
        formatter_class=argparse.ArgumentDefaultsHelpFormatter)
    parser.add_argument(
        'XXrequestXX', help=(
            'The full path to the configuration file containing the information from '
            'the request.'))
    help_msg = ('The full path to the file containing the MIP requested '
                'variables that have passed quality control and approved for '
                'archiving. The variables are listed in the form '
                '"<mip_table_id>/<mip_requested_variable_name>", one per '
                'line.')
    parser.add_argument('-m', '--mip_approved_variables_path', default='', help=help_msg)
    help_msg = ('Specify the stream from which to archive. If not specified, '
                'data from all streams present will be archived.')
    parser.add_argument('--stream', help=help_msg)

    # Only for functional tests:
    parser.add_argument(
        '-l', '--log_name', default=default_log_name, help=(
            'The name of the log file. The log file will be written to the '
            'current working directory unless the full path is provided. Set '
            'the value to an empty string to only send messages to the screen '
            'i.e., do not create a log file.'))
    args = parser.parse_args(arguments)
    return args


def x_parse_args_store__mutmut_15(user_arguments: List[str], default_log_name: str) -> Namespace:
    """
    Return the names of the command line arguments for ``cdds_store`` and their validated values.

    If this function is called from the Python interpreter with ``arguments`` that contains any
    of the ``--version``, ``-h`` or ``--help`` options, the Python interpreter will be terminated.

    :param user_arguments: The command line arguments to be parsed.
    :type user_arguments: List[str]
    :param default_log_name: The default log file name if not given by the arguments
    :type default_log_name: str
    :return: The names of the command line arguments and their validated values.
    :rtype: Namespace
    """
    arguments = user_arguments
    parser = argparse.ArgumentParser(
        description='Archive the output netCDF files in MASS.',
        formatter_class=argparse.ArgumentDefaultsHelpFormatter)
    parser.add_argument(
        'REQUEST', help=(
            'The full path to the configuration file containing the information from '
            'the request.'))
    help_msg = ('The full path to the file containing the MIP requested '
                'variables that have passed quality control and approved for '
                'archiving. The variables are listed in the form '
                '"<mip_table_id>/<mip_requested_variable_name>", one per '
                'line.')
    parser.add_argument('-m', '--mip_approved_variables_path', default='', help=help_msg)
    help_msg = ('Specify the stream from which to archive. If not specified, '
                'data from all streams present will be archived.')
    parser.add_argument('--stream', help=help_msg)

    # Only for functional tests:
    parser.add_argument(
        '-l', '--log_name', default=default_log_name, help=(
            'The name of the log file. The log file will be written to the '
            'current working directory unless the full path is provided. Set '
            'the value to an empty string to only send messages to the screen '
            'i.e., do not create a log file.'))
    args = parser.parse_args(arguments)
    return args


def x_parse_args_store__mutmut_16(user_arguments: List[str], default_log_name: str) -> Namespace:
    """
    Return the names of the command line arguments for ``cdds_store`` and their validated values.

    If this function is called from the Python interpreter with ``arguments`` that contains any
    of the ``--version``, ``-h`` or ``--help`` options, the Python interpreter will be terminated.

    :param user_arguments: The command line arguments to be parsed.
    :type user_arguments: List[str]
    :param default_log_name: The default log file name if not given by the arguments
    :type default_log_name: str
    :return: The names of the command line arguments and their validated values.
    :rtype: Namespace
    """
    arguments = user_arguments
    parser = argparse.ArgumentParser(
        description='Archive the output netCDF files in MASS.',
        formatter_class=argparse.ArgumentDefaultsHelpFormatter)
    parser.add_argument(
        'request', help=(
            'XXThe full path to the configuration file containing the information from XX'
            'the request.'))
    help_msg = ('The full path to the file containing the MIP requested '
                'variables that have passed quality control and approved for '
                'archiving. The variables are listed in the form '
                '"<mip_table_id>/<mip_requested_variable_name>", one per '
                'line.')
    parser.add_argument('-m', '--mip_approved_variables_path', default='', help=help_msg)
    help_msg = ('Specify the stream from which to archive. If not specified, '
                'data from all streams present will be archived.')
    parser.add_argument('--stream', help=help_msg)

    # Only for functional tests:
    parser.add_argument(
        '-l', '--log_name', default=default_log_name, help=(
            'The name of the log file. The log file will be written to the '
            'current working directory unless the full path is provided. Set '
            'the value to an empty string to only send messages to the screen '
            'i.e., do not create a log file.'))
    args = parser.parse_args(arguments)
    return args


def x_parse_args_store__mutmut_17(user_arguments: List[str], default_log_name: str) -> Namespace:
    """
    Return the names of the command line arguments for ``cdds_store`` and their validated values.

    If this function is called from the Python interpreter with ``arguments`` that contains any
    of the ``--version``, ``-h`` or ``--help`` options, the Python interpreter will be terminated.

    :param user_arguments: The command line arguments to be parsed.
    :type user_arguments: List[str]
    :param default_log_name: The default log file name if not given by the arguments
    :type default_log_name: str
    :return: The names of the command line arguments and their validated values.
    :rtype: Namespace
    """
    arguments = user_arguments
    parser = argparse.ArgumentParser(
        description='Archive the output netCDF files in MASS.',
        formatter_class=argparse.ArgumentDefaultsHelpFormatter)
    parser.add_argument(
        'request', help=(
            'the full path to the configuration file containing the information from '
            'the request.'))
    help_msg = ('The full path to the file containing the MIP requested '
                'variables that have passed quality control and approved for '
                'archiving. The variables are listed in the form '
                '"<mip_table_id>/<mip_requested_variable_name>", one per '
                'line.')
    parser.add_argument('-m', '--mip_approved_variables_path', default='', help=help_msg)
    help_msg = ('Specify the stream from which to archive. If not specified, '
                'data from all streams present will be archived.')
    parser.add_argument('--stream', help=help_msg)

    # Only for functional tests:
    parser.add_argument(
        '-l', '--log_name', default=default_log_name, help=(
            'The name of the log file. The log file will be written to the '
            'current working directory unless the full path is provided. Set '
            'the value to an empty string to only send messages to the screen '
            'i.e., do not create a log file.'))
    args = parser.parse_args(arguments)
    return args


def x_parse_args_store__mutmut_18(user_arguments: List[str], default_log_name: str) -> Namespace:
    """
    Return the names of the command line arguments for ``cdds_store`` and their validated values.

    If this function is called from the Python interpreter with ``arguments`` that contains any
    of the ``--version``, ``-h`` or ``--help`` options, the Python interpreter will be terminated.

    :param user_arguments: The command line arguments to be parsed.
    :type user_arguments: List[str]
    :param default_log_name: The default log file name if not given by the arguments
    :type default_log_name: str
    :return: The names of the command line arguments and their validated values.
    :rtype: Namespace
    """
    arguments = user_arguments
    parser = argparse.ArgumentParser(
        description='Archive the output netCDF files in MASS.',
        formatter_class=argparse.ArgumentDefaultsHelpFormatter)
    parser.add_argument(
        'request', help=(
            'THE FULL PATH TO THE CONFIGURATION FILE CONTAINING THE INFORMATION FROM '
            'the request.'))
    help_msg = ('The full path to the file containing the MIP requested '
                'variables that have passed quality control and approved for '
                'archiving. The variables are listed in the form '
                '"<mip_table_id>/<mip_requested_variable_name>", one per '
                'line.')
    parser.add_argument('-m', '--mip_approved_variables_path', default='', help=help_msg)
    help_msg = ('Specify the stream from which to archive. If not specified, '
                'data from all streams present will be archived.')
    parser.add_argument('--stream', help=help_msg)

    # Only for functional tests:
    parser.add_argument(
        '-l', '--log_name', default=default_log_name, help=(
            'The name of the log file. The log file will be written to the '
            'current working directory unless the full path is provided. Set '
            'the value to an empty string to only send messages to the screen '
            'i.e., do not create a log file.'))
    args = parser.parse_args(arguments)
    return args


def x_parse_args_store__mutmut_19(user_arguments: List[str], default_log_name: str) -> Namespace:
    """
    Return the names of the command line arguments for ``cdds_store`` and their validated values.

    If this function is called from the Python interpreter with ``arguments`` that contains any
    of the ``--version``, ``-h`` or ``--help`` options, the Python interpreter will be terminated.

    :param user_arguments: The command line arguments to be parsed.
    :type user_arguments: List[str]
    :param default_log_name: The default log file name if not given by the arguments
    :type default_log_name: str
    :return: The names of the command line arguments and their validated values.
    :rtype: Namespace
    """
    arguments = user_arguments
    parser = argparse.ArgumentParser(
        description='Archive the output netCDF files in MASS.',
        formatter_class=argparse.ArgumentDefaultsHelpFormatter)
    parser.add_argument(
        'request', help=(
            'The full path to the configuration file containing the information from '
            'XXthe request.XX'))
    help_msg = ('The full path to the file containing the MIP requested '
                'variables that have passed quality control and approved for '
                'archiving. The variables are listed in the form '
                '"<mip_table_id>/<mip_requested_variable_name>", one per '
                'line.')
    parser.add_argument('-m', '--mip_approved_variables_path', default='', help=help_msg)
    help_msg = ('Specify the stream from which to archive. If not specified, '
                'data from all streams present will be archived.')
    parser.add_argument('--stream', help=help_msg)

    # Only for functional tests:
    parser.add_argument(
        '-l', '--log_name', default=default_log_name, help=(
            'The name of the log file. The log file will be written to the '
            'current working directory unless the full path is provided. Set '
            'the value to an empty string to only send messages to the screen '
            'i.e., do not create a log file.'))
    args = parser.parse_args(arguments)
    return args


def x_parse_args_store__mutmut_20(user_arguments: List[str], default_log_name: str) -> Namespace:
    """
    Return the names of the command line arguments for ``cdds_store`` and their validated values.

    If this function is called from the Python interpreter with ``arguments`` that contains any
    of the ``--version``, ``-h`` or ``--help`` options, the Python interpreter will be terminated.

    :param user_arguments: The command line arguments to be parsed.
    :type user_arguments: List[str]
    :param default_log_name: The default log file name if not given by the arguments
    :type default_log_name: str
    :return: The names of the command line arguments and their validated values.
    :rtype: Namespace
    """
    arguments = user_arguments
    parser = argparse.ArgumentParser(
        description='Archive the output netCDF files in MASS.',
        formatter_class=argparse.ArgumentDefaultsHelpFormatter)
    parser.add_argument(
        'request', help=(
            'The full path to the configuration file containing the information from '
            'THE REQUEST.'))
    help_msg = ('The full path to the file containing the MIP requested '
                'variables that have passed quality control and approved for '
                'archiving. The variables are listed in the form '
                '"<mip_table_id>/<mip_requested_variable_name>", one per '
                'line.')
    parser.add_argument('-m', '--mip_approved_variables_path', default='', help=help_msg)
    help_msg = ('Specify the stream from which to archive. If not specified, '
                'data from all streams present will be archived.')
    parser.add_argument('--stream', help=help_msg)

    # Only for functional tests:
    parser.add_argument(
        '-l', '--log_name', default=default_log_name, help=(
            'The name of the log file. The log file will be written to the '
            'current working directory unless the full path is provided. Set '
            'the value to an empty string to only send messages to the screen '
            'i.e., do not create a log file.'))
    args = parser.parse_args(arguments)
    return args


def x_parse_args_store__mutmut_21(user_arguments: List[str], default_log_name: str) -> Namespace:
    """
    Return the names of the command line arguments for ``cdds_store`` and their validated values.

    If this function is called from the Python interpreter with ``arguments`` that contains any
    of the ``--version``, ``-h`` or ``--help`` options, the Python interpreter will be terminated.

    :param user_arguments: The command line arguments to be parsed.
    :type user_arguments: List[str]
    :param default_log_name: The default log file name if not given by the arguments
    :type default_log_name: str
    :return: The names of the command line arguments and their validated values.
    :rtype: Namespace
    """
    arguments = user_arguments
    parser = argparse.ArgumentParser(
        description='Archive the output netCDF files in MASS.',
        formatter_class=argparse.ArgumentDefaultsHelpFormatter)
    parser.add_argument(
        'request', help=(
            'The full path to the configuration file containing the information from '
            'the request.'))
    help_msg = None
    parser.add_argument('-m', '--mip_approved_variables_path', default='', help=help_msg)
    help_msg = ('Specify the stream from which to archive. If not specified, '
                'data from all streams present will be archived.')
    parser.add_argument('--stream', help=help_msg)

    # Only for functional tests:
    parser.add_argument(
        '-l', '--log_name', default=default_log_name, help=(
            'The name of the log file. The log file will be written to the '
            'current working directory unless the full path is provided. Set '
            'the value to an empty string to only send messages to the screen '
            'i.e., do not create a log file.'))
    args = parser.parse_args(arguments)
    return args


def x_parse_args_store__mutmut_22(user_arguments: List[str], default_log_name: str) -> Namespace:
    """
    Return the names of the command line arguments for ``cdds_store`` and their validated values.

    If this function is called from the Python interpreter with ``arguments`` that contains any
    of the ``--version``, ``-h`` or ``--help`` options, the Python interpreter will be terminated.

    :param user_arguments: The command line arguments to be parsed.
    :type user_arguments: List[str]
    :param default_log_name: The default log file name if not given by the arguments
    :type default_log_name: str
    :return: The names of the command line arguments and their validated values.
    :rtype: Namespace
    """
    arguments = user_arguments
    parser = argparse.ArgumentParser(
        description='Archive the output netCDF files in MASS.',
        formatter_class=argparse.ArgumentDefaultsHelpFormatter)
    parser.add_argument(
        'request', help=(
            'The full path to the configuration file containing the information from '
            'the request.'))
    help_msg = ('XXThe full path to the file containing the MIP requested XX'
                'variables that have passed quality control and approved for '
                'archiving. The variables are listed in the form '
                '"<mip_table_id>/<mip_requested_variable_name>", one per '
                'line.')
    parser.add_argument('-m', '--mip_approved_variables_path', default='', help=help_msg)
    help_msg = ('Specify the stream from which to archive. If not specified, '
                'data from all streams present will be archived.')
    parser.add_argument('--stream', help=help_msg)

    # Only for functional tests:
    parser.add_argument(
        '-l', '--log_name', default=default_log_name, help=(
            'The name of the log file. The log file will be written to the '
            'current working directory unless the full path is provided. Set '
            'the value to an empty string to only send messages to the screen '
            'i.e., do not create a log file.'))
    args = parser.parse_args(arguments)
    return args


def x_parse_args_store__mutmut_23(user_arguments: List[str], default_log_name: str) -> Namespace:
    """
    Return the names of the command line arguments for ``cdds_store`` and their validated values.

    If this function is called from the Python interpreter with ``arguments`` that contains any
    of the ``--version``, ``-h`` or ``--help`` options, the Python interpreter will be terminated.

    :param user_arguments: The command line arguments to be parsed.
    :type user_arguments: List[str]
    :param default_log_name: The default log file name if not given by the arguments
    :type default_log_name: str
    :return: The names of the command line arguments and their validated values.
    :rtype: Namespace
    """
    arguments = user_arguments
    parser = argparse.ArgumentParser(
        description='Archive the output netCDF files in MASS.',
        formatter_class=argparse.ArgumentDefaultsHelpFormatter)
    parser.add_argument(
        'request', help=(
            'The full path to the configuration file containing the information from '
            'the request.'))
    help_msg = ('the full path to the file containing the mip requested '
                'variables that have passed quality control and approved for '
                'archiving. The variables are listed in the form '
                '"<mip_table_id>/<mip_requested_variable_name>", one per '
                'line.')
    parser.add_argument('-m', '--mip_approved_variables_path', default='', help=help_msg)
    help_msg = ('Specify the stream from which to archive. If not specified, '
                'data from all streams present will be archived.')
    parser.add_argument('--stream', help=help_msg)

    # Only for functional tests:
    parser.add_argument(
        '-l', '--log_name', default=default_log_name, help=(
            'The name of the log file. The log file will be written to the '
            'current working directory unless the full path is provided. Set '
            'the value to an empty string to only send messages to the screen '
            'i.e., do not create a log file.'))
    args = parser.parse_args(arguments)
    return args


def x_parse_args_store__mutmut_24(user_arguments: List[str], default_log_name: str) -> Namespace:
    """
    Return the names of the command line arguments for ``cdds_store`` and their validated values.

    If this function is called from the Python interpreter with ``arguments`` that contains any
    of the ``--version``, ``-h`` or ``--help`` options, the Python interpreter will be terminated.

    :param user_arguments: The command line arguments to be parsed.
    :type user_arguments: List[str]
    :param default_log_name: The default log file name if not given by the arguments
    :type default_log_name: str
    :return: The names of the command line arguments and their validated values.
    :rtype: Namespace
    """
    arguments = user_arguments
    parser = argparse.ArgumentParser(
        description='Archive the output netCDF files in MASS.',
        formatter_class=argparse.ArgumentDefaultsHelpFormatter)
    parser.add_argument(
        'request', help=(
            'The full path to the configuration file containing the information from '
            'the request.'))
    help_msg = ('THE FULL PATH TO THE FILE CONTAINING THE MIP REQUESTED '
                'variables that have passed quality control and approved for '
                'archiving. The variables are listed in the form '
                '"<mip_table_id>/<mip_requested_variable_name>", one per '
                'line.')
    parser.add_argument('-m', '--mip_approved_variables_path', default='', help=help_msg)
    help_msg = ('Specify the stream from which to archive. If not specified, '
                'data from all streams present will be archived.')
    parser.add_argument('--stream', help=help_msg)

    # Only for functional tests:
    parser.add_argument(
        '-l', '--log_name', default=default_log_name, help=(
            'The name of the log file. The log file will be written to the '
            'current working directory unless the full path is provided. Set '
            'the value to an empty string to only send messages to the screen '
            'i.e., do not create a log file.'))
    args = parser.parse_args(arguments)
    return args


def x_parse_args_store__mutmut_25(user_arguments: List[str], default_log_name: str) -> Namespace:
    """
    Return the names of the command line arguments for ``cdds_store`` and their validated values.

    If this function is called from the Python interpreter with ``arguments`` that contains any
    of the ``--version``, ``-h`` or ``--help`` options, the Python interpreter will be terminated.

    :param user_arguments: The command line arguments to be parsed.
    :type user_arguments: List[str]
    :param default_log_name: The default log file name if not given by the arguments
    :type default_log_name: str
    :return: The names of the command line arguments and their validated values.
    :rtype: Namespace
    """
    arguments = user_arguments
    parser = argparse.ArgumentParser(
        description='Archive the output netCDF files in MASS.',
        formatter_class=argparse.ArgumentDefaultsHelpFormatter)
    parser.add_argument(
        'request', help=(
            'The full path to the configuration file containing the information from '
            'the request.'))
    help_msg = ('The full path to the file containing the MIP requested '
                'XXvariables that have passed quality control and approved for XX'
                'archiving. The variables are listed in the form '
                '"<mip_table_id>/<mip_requested_variable_name>", one per '
                'line.')
    parser.add_argument('-m', '--mip_approved_variables_path', default='', help=help_msg)
    help_msg = ('Specify the stream from which to archive. If not specified, '
                'data from all streams present will be archived.')
    parser.add_argument('--stream', help=help_msg)

    # Only for functional tests:
    parser.add_argument(
        '-l', '--log_name', default=default_log_name, help=(
            'The name of the log file. The log file will be written to the '
            'current working directory unless the full path is provided. Set '
            'the value to an empty string to only send messages to the screen '
            'i.e., do not create a log file.'))
    args = parser.parse_args(arguments)
    return args


def x_parse_args_store__mutmut_26(user_arguments: List[str], default_log_name: str) -> Namespace:
    """
    Return the names of the command line arguments for ``cdds_store`` and their validated values.

    If this function is called from the Python interpreter with ``arguments`` that contains any
    of the ``--version``, ``-h`` or ``--help`` options, the Python interpreter will be terminated.

    :param user_arguments: The command line arguments to be parsed.
    :type user_arguments: List[str]
    :param default_log_name: The default log file name if not given by the arguments
    :type default_log_name: str
    :return: The names of the command line arguments and their validated values.
    :rtype: Namespace
    """
    arguments = user_arguments
    parser = argparse.ArgumentParser(
        description='Archive the output netCDF files in MASS.',
        formatter_class=argparse.ArgumentDefaultsHelpFormatter)
    parser.add_argument(
        'request', help=(
            'The full path to the configuration file containing the information from '
            'the request.'))
    help_msg = ('The full path to the file containing the MIP requested '
                'VARIABLES THAT HAVE PASSED QUALITY CONTROL AND APPROVED FOR '
                'archiving. The variables are listed in the form '
                '"<mip_table_id>/<mip_requested_variable_name>", one per '
                'line.')
    parser.add_argument('-m', '--mip_approved_variables_path', default='', help=help_msg)
    help_msg = ('Specify the stream from which to archive. If not specified, '
                'data from all streams present will be archived.')
    parser.add_argument('--stream', help=help_msg)

    # Only for functional tests:
    parser.add_argument(
        '-l', '--log_name', default=default_log_name, help=(
            'The name of the log file. The log file will be written to the '
            'current working directory unless the full path is provided. Set '
            'the value to an empty string to only send messages to the screen '
            'i.e., do not create a log file.'))
    args = parser.parse_args(arguments)
    return args


def x_parse_args_store__mutmut_27(user_arguments: List[str], default_log_name: str) -> Namespace:
    """
    Return the names of the command line arguments for ``cdds_store`` and their validated values.

    If this function is called from the Python interpreter with ``arguments`` that contains any
    of the ``--version``, ``-h`` or ``--help`` options, the Python interpreter will be terminated.

    :param user_arguments: The command line arguments to be parsed.
    :type user_arguments: List[str]
    :param default_log_name: The default log file name if not given by the arguments
    :type default_log_name: str
    :return: The names of the command line arguments and their validated values.
    :rtype: Namespace
    """
    arguments = user_arguments
    parser = argparse.ArgumentParser(
        description='Archive the output netCDF files in MASS.',
        formatter_class=argparse.ArgumentDefaultsHelpFormatter)
    parser.add_argument(
        'request', help=(
            'The full path to the configuration file containing the information from '
            'the request.'))
    help_msg = ('The full path to the file containing the MIP requested '
                'variables that have passed quality control and approved for '
                'XXarchiving. The variables are listed in the form XX'
                '"<mip_table_id>/<mip_requested_variable_name>", one per '
                'line.')
    parser.add_argument('-m', '--mip_approved_variables_path', default='', help=help_msg)
    help_msg = ('Specify the stream from which to archive. If not specified, '
                'data from all streams present will be archived.')
    parser.add_argument('--stream', help=help_msg)

    # Only for functional tests:
    parser.add_argument(
        '-l', '--log_name', default=default_log_name, help=(
            'The name of the log file. The log file will be written to the '
            'current working directory unless the full path is provided. Set '
            'the value to an empty string to only send messages to the screen '
            'i.e., do not create a log file.'))
    args = parser.parse_args(arguments)
    return args


def x_parse_args_store__mutmut_28(user_arguments: List[str], default_log_name: str) -> Namespace:
    """
    Return the names of the command line arguments for ``cdds_store`` and their validated values.

    If this function is called from the Python interpreter with ``arguments`` that contains any
    of the ``--version``, ``-h`` or ``--help`` options, the Python interpreter will be terminated.

    :param user_arguments: The command line arguments to be parsed.
    :type user_arguments: List[str]
    :param default_log_name: The default log file name if not given by the arguments
    :type default_log_name: str
    :return: The names of the command line arguments and their validated values.
    :rtype: Namespace
    """
    arguments = user_arguments
    parser = argparse.ArgumentParser(
        description='Archive the output netCDF files in MASS.',
        formatter_class=argparse.ArgumentDefaultsHelpFormatter)
    parser.add_argument(
        'request', help=(
            'The full path to the configuration file containing the information from '
            'the request.'))
    help_msg = ('The full path to the file containing the MIP requested '
                'variables that have passed quality control and approved for '
                'archiving. the variables are listed in the form '
                '"<mip_table_id>/<mip_requested_variable_name>", one per '
                'line.')
    parser.add_argument('-m', '--mip_approved_variables_path', default='', help=help_msg)
    help_msg = ('Specify the stream from which to archive. If not specified, '
                'data from all streams present will be archived.')
    parser.add_argument('--stream', help=help_msg)

    # Only for functional tests:
    parser.add_argument(
        '-l', '--log_name', default=default_log_name, help=(
            'The name of the log file. The log file will be written to the '
            'current working directory unless the full path is provided. Set '
            'the value to an empty string to only send messages to the screen '
            'i.e., do not create a log file.'))
    args = parser.parse_args(arguments)
    return args


def x_parse_args_store__mutmut_29(user_arguments: List[str], default_log_name: str) -> Namespace:
    """
    Return the names of the command line arguments for ``cdds_store`` and their validated values.

    If this function is called from the Python interpreter with ``arguments`` that contains any
    of the ``--version``, ``-h`` or ``--help`` options, the Python interpreter will be terminated.

    :param user_arguments: The command line arguments to be parsed.
    :type user_arguments: List[str]
    :param default_log_name: The default log file name if not given by the arguments
    :type default_log_name: str
    :return: The names of the command line arguments and their validated values.
    :rtype: Namespace
    """
    arguments = user_arguments
    parser = argparse.ArgumentParser(
        description='Archive the output netCDF files in MASS.',
        formatter_class=argparse.ArgumentDefaultsHelpFormatter)
    parser.add_argument(
        'request', help=(
            'The full path to the configuration file containing the information from '
            'the request.'))
    help_msg = ('The full path to the file containing the MIP requested '
                'variables that have passed quality control and approved for '
                'ARCHIVING. THE VARIABLES ARE LISTED IN THE FORM '
                '"<mip_table_id>/<mip_requested_variable_name>", one per '
                'line.')
    parser.add_argument('-m', '--mip_approved_variables_path', default='', help=help_msg)
    help_msg = ('Specify the stream from which to archive. If not specified, '
                'data from all streams present will be archived.')
    parser.add_argument('--stream', help=help_msg)

    # Only for functional tests:
    parser.add_argument(
        '-l', '--log_name', default=default_log_name, help=(
            'The name of the log file. The log file will be written to the '
            'current working directory unless the full path is provided. Set '
            'the value to an empty string to only send messages to the screen '
            'i.e., do not create a log file.'))
    args = parser.parse_args(arguments)
    return args


def x_parse_args_store__mutmut_30(user_arguments: List[str], default_log_name: str) -> Namespace:
    """
    Return the names of the command line arguments for ``cdds_store`` and their validated values.

    If this function is called from the Python interpreter with ``arguments`` that contains any
    of the ``--version``, ``-h`` or ``--help`` options, the Python interpreter will be terminated.

    :param user_arguments: The command line arguments to be parsed.
    :type user_arguments: List[str]
    :param default_log_name: The default log file name if not given by the arguments
    :type default_log_name: str
    :return: The names of the command line arguments and their validated values.
    :rtype: Namespace
    """
    arguments = user_arguments
    parser = argparse.ArgumentParser(
        description='Archive the output netCDF files in MASS.',
        formatter_class=argparse.ArgumentDefaultsHelpFormatter)
    parser.add_argument(
        'request', help=(
            'The full path to the configuration file containing the information from '
            'the request.'))
    help_msg = ('The full path to the file containing the MIP requested '
                'variables that have passed quality control and approved for '
                'archiving. The variables are listed in the form '
                'XX"<mip_table_id>/<mip_requested_variable_name>", one per XX'
                'line.')
    parser.add_argument('-m', '--mip_approved_variables_path', default='', help=help_msg)
    help_msg = ('Specify the stream from which to archive. If not specified, '
                'data from all streams present will be archived.')
    parser.add_argument('--stream', help=help_msg)

    # Only for functional tests:
    parser.add_argument(
        '-l', '--log_name', default=default_log_name, help=(
            'The name of the log file. The log file will be written to the '
            'current working directory unless the full path is provided. Set '
            'the value to an empty string to only send messages to the screen '
            'i.e., do not create a log file.'))
    args = parser.parse_args(arguments)
    return args


def x_parse_args_store__mutmut_31(user_arguments: List[str], default_log_name: str) -> Namespace:
    """
    Return the names of the command line arguments for ``cdds_store`` and their validated values.

    If this function is called from the Python interpreter with ``arguments`` that contains any
    of the ``--version``, ``-h`` or ``--help`` options, the Python interpreter will be terminated.

    :param user_arguments: The command line arguments to be parsed.
    :type user_arguments: List[str]
    :param default_log_name: The default log file name if not given by the arguments
    :type default_log_name: str
    :return: The names of the command line arguments and their validated values.
    :rtype: Namespace
    """
    arguments = user_arguments
    parser = argparse.ArgumentParser(
        description='Archive the output netCDF files in MASS.',
        formatter_class=argparse.ArgumentDefaultsHelpFormatter)
    parser.add_argument(
        'request', help=(
            'The full path to the configuration file containing the information from '
            'the request.'))
    help_msg = ('The full path to the file containing the MIP requested '
                'variables that have passed quality control and approved for '
                'archiving. The variables are listed in the form '
                '"<MIP_TABLE_ID>/<MIP_REQUESTED_VARIABLE_NAME>", ONE PER '
                'line.')
    parser.add_argument('-m', '--mip_approved_variables_path', default='', help=help_msg)
    help_msg = ('Specify the stream from which to archive. If not specified, '
                'data from all streams present will be archived.')
    parser.add_argument('--stream', help=help_msg)

    # Only for functional tests:
    parser.add_argument(
        '-l', '--log_name', default=default_log_name, help=(
            'The name of the log file. The log file will be written to the '
            'current working directory unless the full path is provided. Set '
            'the value to an empty string to only send messages to the screen '
            'i.e., do not create a log file.'))
    args = parser.parse_args(arguments)
    return args


def x_parse_args_store__mutmut_32(user_arguments: List[str], default_log_name: str) -> Namespace:
    """
    Return the names of the command line arguments for ``cdds_store`` and their validated values.

    If this function is called from the Python interpreter with ``arguments`` that contains any
    of the ``--version``, ``-h`` or ``--help`` options, the Python interpreter will be terminated.

    :param user_arguments: The command line arguments to be parsed.
    :type user_arguments: List[str]
    :param default_log_name: The default log file name if not given by the arguments
    :type default_log_name: str
    :return: The names of the command line arguments and their validated values.
    :rtype: Namespace
    """
    arguments = user_arguments
    parser = argparse.ArgumentParser(
        description='Archive the output netCDF files in MASS.',
        formatter_class=argparse.ArgumentDefaultsHelpFormatter)
    parser.add_argument(
        'request', help=(
            'The full path to the configuration file containing the information from '
            'the request.'))
    help_msg = ('The full path to the file containing the MIP requested '
                'variables that have passed quality control and approved for '
                'archiving. The variables are listed in the form '
                '"<mip_table_id>/<mip_requested_variable_name>", one per '
                'XXline.XX')
    parser.add_argument('-m', '--mip_approved_variables_path', default='', help=help_msg)
    help_msg = ('Specify the stream from which to archive. If not specified, '
                'data from all streams present will be archived.')
    parser.add_argument('--stream', help=help_msg)

    # Only for functional tests:
    parser.add_argument(
        '-l', '--log_name', default=default_log_name, help=(
            'The name of the log file. The log file will be written to the '
            'current working directory unless the full path is provided. Set '
            'the value to an empty string to only send messages to the screen '
            'i.e., do not create a log file.'))
    args = parser.parse_args(arguments)
    return args


def x_parse_args_store__mutmut_33(user_arguments: List[str], default_log_name: str) -> Namespace:
    """
    Return the names of the command line arguments for ``cdds_store`` and their validated values.

    If this function is called from the Python interpreter with ``arguments`` that contains any
    of the ``--version``, ``-h`` or ``--help`` options, the Python interpreter will be terminated.

    :param user_arguments: The command line arguments to be parsed.
    :type user_arguments: List[str]
    :param default_log_name: The default log file name if not given by the arguments
    :type default_log_name: str
    :return: The names of the command line arguments and their validated values.
    :rtype: Namespace
    """
    arguments = user_arguments
    parser = argparse.ArgumentParser(
        description='Archive the output netCDF files in MASS.',
        formatter_class=argparse.ArgumentDefaultsHelpFormatter)
    parser.add_argument(
        'request', help=(
            'The full path to the configuration file containing the information from '
            'the request.'))
    help_msg = ('The full path to the file containing the MIP requested '
                'variables that have passed quality control and approved for '
                'archiving. The variables are listed in the form '
                '"<mip_table_id>/<mip_requested_variable_name>", one per '
                'LINE.')
    parser.add_argument('-m', '--mip_approved_variables_path', default='', help=help_msg)
    help_msg = ('Specify the stream from which to archive. If not specified, '
                'data from all streams present will be archived.')
    parser.add_argument('--stream', help=help_msg)

    # Only for functional tests:
    parser.add_argument(
        '-l', '--log_name', default=default_log_name, help=(
            'The name of the log file. The log file will be written to the '
            'current working directory unless the full path is provided. Set '
            'the value to an empty string to only send messages to the screen '
            'i.e., do not create a log file.'))
    args = parser.parse_args(arguments)
    return args


def x_parse_args_store__mutmut_34(user_arguments: List[str], default_log_name: str) -> Namespace:
    """
    Return the names of the command line arguments for ``cdds_store`` and their validated values.

    If this function is called from the Python interpreter with ``arguments`` that contains any
    of the ``--version``, ``-h`` or ``--help`` options, the Python interpreter will be terminated.

    :param user_arguments: The command line arguments to be parsed.
    :type user_arguments: List[str]
    :param default_log_name: The default log file name if not given by the arguments
    :type default_log_name: str
    :return: The names of the command line arguments and their validated values.
    :rtype: Namespace
    """
    arguments = user_arguments
    parser = argparse.ArgumentParser(
        description='Archive the output netCDF files in MASS.',
        formatter_class=argparse.ArgumentDefaultsHelpFormatter)
    parser.add_argument(
        'request', help=(
            'The full path to the configuration file containing the information from '
            'the request.'))
    help_msg = ('The full path to the file containing the MIP requested '
                'variables that have passed quality control and approved for '
                'archiving. The variables are listed in the form '
                '"<mip_table_id>/<mip_requested_variable_name>", one per '
                'line.')
    parser.add_argument(None, '--mip_approved_variables_path', default='', help=help_msg)
    help_msg = ('Specify the stream from which to archive. If not specified, '
                'data from all streams present will be archived.')
    parser.add_argument('--stream', help=help_msg)

    # Only for functional tests:
    parser.add_argument(
        '-l', '--log_name', default=default_log_name, help=(
            'The name of the log file. The log file will be written to the '
            'current working directory unless the full path is provided. Set '
            'the value to an empty string to only send messages to the screen '
            'i.e., do not create a log file.'))
    args = parser.parse_args(arguments)
    return args


def x_parse_args_store__mutmut_35(user_arguments: List[str], default_log_name: str) -> Namespace:
    """
    Return the names of the command line arguments for ``cdds_store`` and their validated values.

    If this function is called from the Python interpreter with ``arguments`` that contains any
    of the ``--version``, ``-h`` or ``--help`` options, the Python interpreter will be terminated.

    :param user_arguments: The command line arguments to be parsed.
    :type user_arguments: List[str]
    :param default_log_name: The default log file name if not given by the arguments
    :type default_log_name: str
    :return: The names of the command line arguments and their validated values.
    :rtype: Namespace
    """
    arguments = user_arguments
    parser = argparse.ArgumentParser(
        description='Archive the output netCDF files in MASS.',
        formatter_class=argparse.ArgumentDefaultsHelpFormatter)
    parser.add_argument(
        'request', help=(
            'The full path to the configuration file containing the information from '
            'the request.'))
    help_msg = ('The full path to the file containing the MIP requested '
                'variables that have passed quality control and approved for '
                'archiving. The variables are listed in the form '
                '"<mip_table_id>/<mip_requested_variable_name>", one per '
                'line.')
    parser.add_argument('-m', None, default='', help=help_msg)
    help_msg = ('Specify the stream from which to archive. If not specified, '
                'data from all streams present will be archived.')
    parser.add_argument('--stream', help=help_msg)

    # Only for functional tests:
    parser.add_argument(
        '-l', '--log_name', default=default_log_name, help=(
            'The name of the log file. The log file will be written to the '
            'current working directory unless the full path is provided. Set '
            'the value to an empty string to only send messages to the screen '
            'i.e., do not create a log file.'))
    args = parser.parse_args(arguments)
    return args


def x_parse_args_store__mutmut_36(user_arguments: List[str], default_log_name: str) -> Namespace:
    """
    Return the names of the command line arguments for ``cdds_store`` and their validated values.

    If this function is called from the Python interpreter with ``arguments`` that contains any
    of the ``--version``, ``-h`` or ``--help`` options, the Python interpreter will be terminated.

    :param user_arguments: The command line arguments to be parsed.
    :type user_arguments: List[str]
    :param default_log_name: The default log file name if not given by the arguments
    :type default_log_name: str
    :return: The names of the command line arguments and their validated values.
    :rtype: Namespace
    """
    arguments = user_arguments
    parser = argparse.ArgumentParser(
        description='Archive the output netCDF files in MASS.',
        formatter_class=argparse.ArgumentDefaultsHelpFormatter)
    parser.add_argument(
        'request', help=(
            'The full path to the configuration file containing the information from '
            'the request.'))
    help_msg = ('The full path to the file containing the MIP requested '
                'variables that have passed quality control and approved for '
                'archiving. The variables are listed in the form '
                '"<mip_table_id>/<mip_requested_variable_name>", one per '
                'line.')
    parser.add_argument('-m', '--mip_approved_variables_path', default=None, help=help_msg)
    help_msg = ('Specify the stream from which to archive. If not specified, '
                'data from all streams present will be archived.')
    parser.add_argument('--stream', help=help_msg)

    # Only for functional tests:
    parser.add_argument(
        '-l', '--log_name', default=default_log_name, help=(
            'The name of the log file. The log file will be written to the '
            'current working directory unless the full path is provided. Set '
            'the value to an empty string to only send messages to the screen '
            'i.e., do not create a log file.'))
    args = parser.parse_args(arguments)
    return args


def x_parse_args_store__mutmut_37(user_arguments: List[str], default_log_name: str) -> Namespace:
    """
    Return the names of the command line arguments for ``cdds_store`` and their validated values.

    If this function is called from the Python interpreter with ``arguments`` that contains any
    of the ``--version``, ``-h`` or ``--help`` options, the Python interpreter will be terminated.

    :param user_arguments: The command line arguments to be parsed.
    :type user_arguments: List[str]
    :param default_log_name: The default log file name if not given by the arguments
    :type default_log_name: str
    :return: The names of the command line arguments and their validated values.
    :rtype: Namespace
    """
    arguments = user_arguments
    parser = argparse.ArgumentParser(
        description='Archive the output netCDF files in MASS.',
        formatter_class=argparse.ArgumentDefaultsHelpFormatter)
    parser.add_argument(
        'request', help=(
            'The full path to the configuration file containing the information from '
            'the request.'))
    help_msg = ('The full path to the file containing the MIP requested '
                'variables that have passed quality control and approved for '
                'archiving. The variables are listed in the form '
                '"<mip_table_id>/<mip_requested_variable_name>", one per '
                'line.')
    parser.add_argument('-m', '--mip_approved_variables_path', default='', help=None)
    help_msg = ('Specify the stream from which to archive. If not specified, '
                'data from all streams present will be archived.')
    parser.add_argument('--stream', help=help_msg)

    # Only for functional tests:
    parser.add_argument(
        '-l', '--log_name', default=default_log_name, help=(
            'The name of the log file. The log file will be written to the '
            'current working directory unless the full path is provided. Set '
            'the value to an empty string to only send messages to the screen '
            'i.e., do not create a log file.'))
    args = parser.parse_args(arguments)
    return args


def x_parse_args_store__mutmut_38(user_arguments: List[str], default_log_name: str) -> Namespace:
    """
    Return the names of the command line arguments for ``cdds_store`` and their validated values.

    If this function is called from the Python interpreter with ``arguments`` that contains any
    of the ``--version``, ``-h`` or ``--help`` options, the Python interpreter will be terminated.

    :param user_arguments: The command line arguments to be parsed.
    :type user_arguments: List[str]
    :param default_log_name: The default log file name if not given by the arguments
    :type default_log_name: str
    :return: The names of the command line arguments and their validated values.
    :rtype: Namespace
    """
    arguments = user_arguments
    parser = argparse.ArgumentParser(
        description='Archive the output netCDF files in MASS.',
        formatter_class=argparse.ArgumentDefaultsHelpFormatter)
    parser.add_argument(
        'request', help=(
            'The full path to the configuration file containing the information from '
            'the request.'))
    help_msg = ('The full path to the file containing the MIP requested '
                'variables that have passed quality control and approved for '
                'archiving. The variables are listed in the form '
                '"<mip_table_id>/<mip_requested_variable_name>", one per '
                'line.')
    parser.add_argument('--mip_approved_variables_path', default='', help=help_msg)
    help_msg = ('Specify the stream from which to archive. If not specified, '
                'data from all streams present will be archived.')
    parser.add_argument('--stream', help=help_msg)

    # Only for functional tests:
    parser.add_argument(
        '-l', '--log_name', default=default_log_name, help=(
            'The name of the log file. The log file will be written to the '
            'current working directory unless the full path is provided. Set '
            'the value to an empty string to only send messages to the screen '
            'i.e., do not create a log file.'))
    args = parser.parse_args(arguments)
    return args


def x_parse_args_store__mutmut_39(user_arguments: List[str], default_log_name: str) -> Namespace:
    """
    Return the names of the command line arguments for ``cdds_store`` and their validated values.

    If this function is called from the Python interpreter with ``arguments`` that contains any
    of the ``--version``, ``-h`` or ``--help`` options, the Python interpreter will be terminated.

    :param user_arguments: The command line arguments to be parsed.
    :type user_arguments: List[str]
    :param default_log_name: The default log file name if not given by the arguments
    :type default_log_name: str
    :return: The names of the command line arguments and their validated values.
    :rtype: Namespace
    """
    arguments = user_arguments
    parser = argparse.ArgumentParser(
        description='Archive the output netCDF files in MASS.',
        formatter_class=argparse.ArgumentDefaultsHelpFormatter)
    parser.add_argument(
        'request', help=(
            'The full path to the configuration file containing the information from '
            'the request.'))
    help_msg = ('The full path to the file containing the MIP requested '
                'variables that have passed quality control and approved for '
                'archiving. The variables are listed in the form '
                '"<mip_table_id>/<mip_requested_variable_name>", one per '
                'line.')
    parser.add_argument('-m', default='', help=help_msg)
    help_msg = ('Specify the stream from which to archive. If not specified, '
                'data from all streams present will be archived.')
    parser.add_argument('--stream', help=help_msg)

    # Only for functional tests:
    parser.add_argument(
        '-l', '--log_name', default=default_log_name, help=(
            'The name of the log file. The log file will be written to the '
            'current working directory unless the full path is provided. Set '
            'the value to an empty string to only send messages to the screen '
            'i.e., do not create a log file.'))
    args = parser.parse_args(arguments)
    return args


def x_parse_args_store__mutmut_40(user_arguments: List[str], default_log_name: str) -> Namespace:
    """
    Return the names of the command line arguments for ``cdds_store`` and their validated values.

    If this function is called from the Python interpreter with ``arguments`` that contains any
    of the ``--version``, ``-h`` or ``--help`` options, the Python interpreter will be terminated.

    :param user_arguments: The command line arguments to be parsed.
    :type user_arguments: List[str]
    :param default_log_name: The default log file name if not given by the arguments
    :type default_log_name: str
    :return: The names of the command line arguments and their validated values.
    :rtype: Namespace
    """
    arguments = user_arguments
    parser = argparse.ArgumentParser(
        description='Archive the output netCDF files in MASS.',
        formatter_class=argparse.ArgumentDefaultsHelpFormatter)
    parser.add_argument(
        'request', help=(
            'The full path to the configuration file containing the information from '
            'the request.'))
    help_msg = ('The full path to the file containing the MIP requested '
                'variables that have passed quality control and approved for '
                'archiving. The variables are listed in the form '
                '"<mip_table_id>/<mip_requested_variable_name>", one per '
                'line.')
    parser.add_argument('-m', '--mip_approved_variables_path', help=help_msg)
    help_msg = ('Specify the stream from which to archive. If not specified, '
                'data from all streams present will be archived.')
    parser.add_argument('--stream', help=help_msg)

    # Only for functional tests:
    parser.add_argument(
        '-l', '--log_name', default=default_log_name, help=(
            'The name of the log file. The log file will be written to the '
            'current working directory unless the full path is provided. Set '
            'the value to an empty string to only send messages to the screen '
            'i.e., do not create a log file.'))
    args = parser.parse_args(arguments)
    return args


def x_parse_args_store__mutmut_41(user_arguments: List[str], default_log_name: str) -> Namespace:
    """
    Return the names of the command line arguments for ``cdds_store`` and their validated values.

    If this function is called from the Python interpreter with ``arguments`` that contains any
    of the ``--version``, ``-h`` or ``--help`` options, the Python interpreter will be terminated.

    :param user_arguments: The command line arguments to be parsed.
    :type user_arguments: List[str]
    :param default_log_name: The default log file name if not given by the arguments
    :type default_log_name: str
    :return: The names of the command line arguments and their validated values.
    :rtype: Namespace
    """
    arguments = user_arguments
    parser = argparse.ArgumentParser(
        description='Archive the output netCDF files in MASS.',
        formatter_class=argparse.ArgumentDefaultsHelpFormatter)
    parser.add_argument(
        'request', help=(
            'The full path to the configuration file containing the information from '
            'the request.'))
    help_msg = ('The full path to the file containing the MIP requested '
                'variables that have passed quality control and approved for '
                'archiving. The variables are listed in the form '
                '"<mip_table_id>/<mip_requested_variable_name>", one per '
                'line.')
    parser.add_argument('-m', '--mip_approved_variables_path', default='', )
    help_msg = ('Specify the stream from which to archive. If not specified, '
                'data from all streams present will be archived.')
    parser.add_argument('--stream', help=help_msg)

    # Only for functional tests:
    parser.add_argument(
        '-l', '--log_name', default=default_log_name, help=(
            'The name of the log file. The log file will be written to the '
            'current working directory unless the full path is provided. Set '
            'the value to an empty string to only send messages to the screen '
            'i.e., do not create a log file.'))
    args = parser.parse_args(arguments)
    return args


def x_parse_args_store__mutmut_42(user_arguments: List[str], default_log_name: str) -> Namespace:
    """
    Return the names of the command line arguments for ``cdds_store`` and their validated values.

    If this function is called from the Python interpreter with ``arguments`` that contains any
    of the ``--version``, ``-h`` or ``--help`` options, the Python interpreter will be terminated.

    :param user_arguments: The command line arguments to be parsed.
    :type user_arguments: List[str]
    :param default_log_name: The default log file name if not given by the arguments
    :type default_log_name: str
    :return: The names of the command line arguments and their validated values.
    :rtype: Namespace
    """
    arguments = user_arguments
    parser = argparse.ArgumentParser(
        description='Archive the output netCDF files in MASS.',
        formatter_class=argparse.ArgumentDefaultsHelpFormatter)
    parser.add_argument(
        'request', help=(
            'The full path to the configuration file containing the information from '
            'the request.'))
    help_msg = ('The full path to the file containing the MIP requested '
                'variables that have passed quality control and approved for '
                'archiving. The variables are listed in the form '
                '"<mip_table_id>/<mip_requested_variable_name>", one per '
                'line.')
    parser.add_argument('XX-mXX', '--mip_approved_variables_path', default='', help=help_msg)
    help_msg = ('Specify the stream from which to archive. If not specified, '
                'data from all streams present will be archived.')
    parser.add_argument('--stream', help=help_msg)

    # Only for functional tests:
    parser.add_argument(
        '-l', '--log_name', default=default_log_name, help=(
            'The name of the log file. The log file will be written to the '
            'current working directory unless the full path is provided. Set '
            'the value to an empty string to only send messages to the screen '
            'i.e., do not create a log file.'))
    args = parser.parse_args(arguments)
    return args


def x_parse_args_store__mutmut_43(user_arguments: List[str], default_log_name: str) -> Namespace:
    """
    Return the names of the command line arguments for ``cdds_store`` and their validated values.

    If this function is called from the Python interpreter with ``arguments`` that contains any
    of the ``--version``, ``-h`` or ``--help`` options, the Python interpreter will be terminated.

    :param user_arguments: The command line arguments to be parsed.
    :type user_arguments: List[str]
    :param default_log_name: The default log file name if not given by the arguments
    :type default_log_name: str
    :return: The names of the command line arguments and their validated values.
    :rtype: Namespace
    """
    arguments = user_arguments
    parser = argparse.ArgumentParser(
        description='Archive the output netCDF files in MASS.',
        formatter_class=argparse.ArgumentDefaultsHelpFormatter)
    parser.add_argument(
        'request', help=(
            'The full path to the configuration file containing the information from '
            'the request.'))
    help_msg = ('The full path to the file containing the MIP requested '
                'variables that have passed quality control and approved for '
                'archiving. The variables are listed in the form '
                '"<mip_table_id>/<mip_requested_variable_name>", one per '
                'line.')
    parser.add_argument('-M', '--mip_approved_variables_path', default='', help=help_msg)
    help_msg = ('Specify the stream from which to archive. If not specified, '
                'data from all streams present will be archived.')
    parser.add_argument('--stream', help=help_msg)

    # Only for functional tests:
    parser.add_argument(
        '-l', '--log_name', default=default_log_name, help=(
            'The name of the log file. The log file will be written to the '
            'current working directory unless the full path is provided. Set '
            'the value to an empty string to only send messages to the screen '
            'i.e., do not create a log file.'))
    args = parser.parse_args(arguments)
    return args


def x_parse_args_store__mutmut_44(user_arguments: List[str], default_log_name: str) -> Namespace:
    """
    Return the names of the command line arguments for ``cdds_store`` and their validated values.

    If this function is called from the Python interpreter with ``arguments`` that contains any
    of the ``--version``, ``-h`` or ``--help`` options, the Python interpreter will be terminated.

    :param user_arguments: The command line arguments to be parsed.
    :type user_arguments: List[str]
    :param default_log_name: The default log file name if not given by the arguments
    :type default_log_name: str
    :return: The names of the command line arguments and their validated values.
    :rtype: Namespace
    """
    arguments = user_arguments
    parser = argparse.ArgumentParser(
        description='Archive the output netCDF files in MASS.',
        formatter_class=argparse.ArgumentDefaultsHelpFormatter)
    parser.add_argument(
        'request', help=(
            'The full path to the configuration file containing the information from '
            'the request.'))
    help_msg = ('The full path to the file containing the MIP requested '
                'variables that have passed quality control and approved for '
                'archiving. The variables are listed in the form '
                '"<mip_table_id>/<mip_requested_variable_name>", one per '
                'line.')
    parser.add_argument('-m', 'XX--mip_approved_variables_pathXX', default='', help=help_msg)
    help_msg = ('Specify the stream from which to archive. If not specified, '
                'data from all streams present will be archived.')
    parser.add_argument('--stream', help=help_msg)

    # Only for functional tests:
    parser.add_argument(
        '-l', '--log_name', default=default_log_name, help=(
            'The name of the log file. The log file will be written to the '
            'current working directory unless the full path is provided. Set '
            'the value to an empty string to only send messages to the screen '
            'i.e., do not create a log file.'))
    args = parser.parse_args(arguments)
    return args


def x_parse_args_store__mutmut_45(user_arguments: List[str], default_log_name: str) -> Namespace:
    """
    Return the names of the command line arguments for ``cdds_store`` and their validated values.

    If this function is called from the Python interpreter with ``arguments`` that contains any
    of the ``--version``, ``-h`` or ``--help`` options, the Python interpreter will be terminated.

    :param user_arguments: The command line arguments to be parsed.
    :type user_arguments: List[str]
    :param default_log_name: The default log file name if not given by the arguments
    :type default_log_name: str
    :return: The names of the command line arguments and their validated values.
    :rtype: Namespace
    """
    arguments = user_arguments
    parser = argparse.ArgumentParser(
        description='Archive the output netCDF files in MASS.',
        formatter_class=argparse.ArgumentDefaultsHelpFormatter)
    parser.add_argument(
        'request', help=(
            'The full path to the configuration file containing the information from '
            'the request.'))
    help_msg = ('The full path to the file containing the MIP requested '
                'variables that have passed quality control and approved for '
                'archiving. The variables are listed in the form '
                '"<mip_table_id>/<mip_requested_variable_name>", one per '
                'line.')
    parser.add_argument('-m', '--MIP_APPROVED_VARIABLES_PATH', default='', help=help_msg)
    help_msg = ('Specify the stream from which to archive. If not specified, '
                'data from all streams present will be archived.')
    parser.add_argument('--stream', help=help_msg)

    # Only for functional tests:
    parser.add_argument(
        '-l', '--log_name', default=default_log_name, help=(
            'The name of the log file. The log file will be written to the '
            'current working directory unless the full path is provided. Set '
            'the value to an empty string to only send messages to the screen '
            'i.e., do not create a log file.'))
    args = parser.parse_args(arguments)
    return args


def x_parse_args_store__mutmut_46(user_arguments: List[str], default_log_name: str) -> Namespace:
    """
    Return the names of the command line arguments for ``cdds_store`` and their validated values.

    If this function is called from the Python interpreter with ``arguments`` that contains any
    of the ``--version``, ``-h`` or ``--help`` options, the Python interpreter will be terminated.

    :param user_arguments: The command line arguments to be parsed.
    :type user_arguments: List[str]
    :param default_log_name: The default log file name if not given by the arguments
    :type default_log_name: str
    :return: The names of the command line arguments and their validated values.
    :rtype: Namespace
    """
    arguments = user_arguments
    parser = argparse.ArgumentParser(
        description='Archive the output netCDF files in MASS.',
        formatter_class=argparse.ArgumentDefaultsHelpFormatter)
    parser.add_argument(
        'request', help=(
            'The full path to the configuration file containing the information from '
            'the request.'))
    help_msg = ('The full path to the file containing the MIP requested '
                'variables that have passed quality control and approved for '
                'archiving. The variables are listed in the form '
                '"<mip_table_id>/<mip_requested_variable_name>", one per '
                'line.')
    parser.add_argument('-m', '--mip_approved_variables_path', default='XXXX', help=help_msg)
    help_msg = ('Specify the stream from which to archive. If not specified, '
                'data from all streams present will be archived.')
    parser.add_argument('--stream', help=help_msg)

    # Only for functional tests:
    parser.add_argument(
        '-l', '--log_name', default=default_log_name, help=(
            'The name of the log file. The log file will be written to the '
            'current working directory unless the full path is provided. Set '
            'the value to an empty string to only send messages to the screen '
            'i.e., do not create a log file.'))
    args = parser.parse_args(arguments)
    return args


def x_parse_args_store__mutmut_47(user_arguments: List[str], default_log_name: str) -> Namespace:
    """
    Return the names of the command line arguments for ``cdds_store`` and their validated values.

    If this function is called from the Python interpreter with ``arguments`` that contains any
    of the ``--version``, ``-h`` or ``--help`` options, the Python interpreter will be terminated.

    :param user_arguments: The command line arguments to be parsed.
    :type user_arguments: List[str]
    :param default_log_name: The default log file name if not given by the arguments
    :type default_log_name: str
    :return: The names of the command line arguments and their validated values.
    :rtype: Namespace
    """
    arguments = user_arguments
    parser = argparse.ArgumentParser(
        description='Archive the output netCDF files in MASS.',
        formatter_class=argparse.ArgumentDefaultsHelpFormatter)
    parser.add_argument(
        'request', help=(
            'The full path to the configuration file containing the information from '
            'the request.'))
    help_msg = ('The full path to the file containing the MIP requested '
                'variables that have passed quality control and approved for '
                'archiving. The variables are listed in the form '
                '"<mip_table_id>/<mip_requested_variable_name>", one per '
                'line.')
    parser.add_argument('-m', '--mip_approved_variables_path', default='', help=help_msg)
    help_msg = None
    parser.add_argument('--stream', help=help_msg)

    # Only for functional tests:
    parser.add_argument(
        '-l', '--log_name', default=default_log_name, help=(
            'The name of the log file. The log file will be written to the '
            'current working directory unless the full path is provided. Set '
            'the value to an empty string to only send messages to the screen '
            'i.e., do not create a log file.'))
    args = parser.parse_args(arguments)
    return args


def x_parse_args_store__mutmut_48(user_arguments: List[str], default_log_name: str) -> Namespace:
    """
    Return the names of the command line arguments for ``cdds_store`` and their validated values.

    If this function is called from the Python interpreter with ``arguments`` that contains any
    of the ``--version``, ``-h`` or ``--help`` options, the Python interpreter will be terminated.

    :param user_arguments: The command line arguments to be parsed.
    :type user_arguments: List[str]
    :param default_log_name: The default log file name if not given by the arguments
    :type default_log_name: str
    :return: The names of the command line arguments and their validated values.
    :rtype: Namespace
    """
    arguments = user_arguments
    parser = argparse.ArgumentParser(
        description='Archive the output netCDF files in MASS.',
        formatter_class=argparse.ArgumentDefaultsHelpFormatter)
    parser.add_argument(
        'request', help=(
            'The full path to the configuration file containing the information from '
            'the request.'))
    help_msg = ('The full path to the file containing the MIP requested '
                'variables that have passed quality control and approved for '
                'archiving. The variables are listed in the form '
                '"<mip_table_id>/<mip_requested_variable_name>", one per '
                'line.')
    parser.add_argument('-m', '--mip_approved_variables_path', default='', help=help_msg)
    help_msg = ('XXSpecify the stream from which to archive. If not specified, XX'
                'data from all streams present will be archived.')
    parser.add_argument('--stream', help=help_msg)

    # Only for functional tests:
    parser.add_argument(
        '-l', '--log_name', default=default_log_name, help=(
            'The name of the log file. The log file will be written to the '
            'current working directory unless the full path is provided. Set '
            'the value to an empty string to only send messages to the screen '
            'i.e., do not create a log file.'))
    args = parser.parse_args(arguments)
    return args


def x_parse_args_store__mutmut_49(user_arguments: List[str], default_log_name: str) -> Namespace:
    """
    Return the names of the command line arguments for ``cdds_store`` and their validated values.

    If this function is called from the Python interpreter with ``arguments`` that contains any
    of the ``--version``, ``-h`` or ``--help`` options, the Python interpreter will be terminated.

    :param user_arguments: The command line arguments to be parsed.
    :type user_arguments: List[str]
    :param default_log_name: The default log file name if not given by the arguments
    :type default_log_name: str
    :return: The names of the command line arguments and their validated values.
    :rtype: Namespace
    """
    arguments = user_arguments
    parser = argparse.ArgumentParser(
        description='Archive the output netCDF files in MASS.',
        formatter_class=argparse.ArgumentDefaultsHelpFormatter)
    parser.add_argument(
        'request', help=(
            'The full path to the configuration file containing the information from '
            'the request.'))
    help_msg = ('The full path to the file containing the MIP requested '
                'variables that have passed quality control and approved for '
                'archiving. The variables are listed in the form '
                '"<mip_table_id>/<mip_requested_variable_name>", one per '
                'line.')
    parser.add_argument('-m', '--mip_approved_variables_path', default='', help=help_msg)
    help_msg = ('specify the stream from which to archive. if not specified, '
                'data from all streams present will be archived.')
    parser.add_argument('--stream', help=help_msg)

    # Only for functional tests:
    parser.add_argument(
        '-l', '--log_name', default=default_log_name, help=(
            'The name of the log file. The log file will be written to the '
            'current working directory unless the full path is provided. Set '
            'the value to an empty string to only send messages to the screen '
            'i.e., do not create a log file.'))
    args = parser.parse_args(arguments)
    return args


def x_parse_args_store__mutmut_50(user_arguments: List[str], default_log_name: str) -> Namespace:
    """
    Return the names of the command line arguments for ``cdds_store`` and their validated values.

    If this function is called from the Python interpreter with ``arguments`` that contains any
    of the ``--version``, ``-h`` or ``--help`` options, the Python interpreter will be terminated.

    :param user_arguments: The command line arguments to be parsed.
    :type user_arguments: List[str]
    :param default_log_name: The default log file name if not given by the arguments
    :type default_log_name: str
    :return: The names of the command line arguments and their validated values.
    :rtype: Namespace
    """
    arguments = user_arguments
    parser = argparse.ArgumentParser(
        description='Archive the output netCDF files in MASS.',
        formatter_class=argparse.ArgumentDefaultsHelpFormatter)
    parser.add_argument(
        'request', help=(
            'The full path to the configuration file containing the information from '
            'the request.'))
    help_msg = ('The full path to the file containing the MIP requested '
                'variables that have passed quality control and approved for '
                'archiving. The variables are listed in the form '
                '"<mip_table_id>/<mip_requested_variable_name>", one per '
                'line.')
    parser.add_argument('-m', '--mip_approved_variables_path', default='', help=help_msg)
    help_msg = ('SPECIFY THE STREAM FROM WHICH TO ARCHIVE. IF NOT SPECIFIED, '
                'data from all streams present will be archived.')
    parser.add_argument('--stream', help=help_msg)

    # Only for functional tests:
    parser.add_argument(
        '-l', '--log_name', default=default_log_name, help=(
            'The name of the log file. The log file will be written to the '
            'current working directory unless the full path is provided. Set '
            'the value to an empty string to only send messages to the screen '
            'i.e., do not create a log file.'))
    args = parser.parse_args(arguments)
    return args


def x_parse_args_store__mutmut_51(user_arguments: List[str], default_log_name: str) -> Namespace:
    """
    Return the names of the command line arguments for ``cdds_store`` and their validated values.

    If this function is called from the Python interpreter with ``arguments`` that contains any
    of the ``--version``, ``-h`` or ``--help`` options, the Python interpreter will be terminated.

    :param user_arguments: The command line arguments to be parsed.
    :type user_arguments: List[str]
    :param default_log_name: The default log file name if not given by the arguments
    :type default_log_name: str
    :return: The names of the command line arguments and their validated values.
    :rtype: Namespace
    """
    arguments = user_arguments
    parser = argparse.ArgumentParser(
        description='Archive the output netCDF files in MASS.',
        formatter_class=argparse.ArgumentDefaultsHelpFormatter)
    parser.add_argument(
        'request', help=(
            'The full path to the configuration file containing the information from '
            'the request.'))
    help_msg = ('The full path to the file containing the MIP requested '
                'variables that have passed quality control and approved for '
                'archiving. The variables are listed in the form '
                '"<mip_table_id>/<mip_requested_variable_name>", one per '
                'line.')
    parser.add_argument('-m', '--mip_approved_variables_path', default='', help=help_msg)
    help_msg = ('Specify the stream from which to archive. If not specified, '
                'XXdata from all streams present will be archived.XX')
    parser.add_argument('--stream', help=help_msg)

    # Only for functional tests:
    parser.add_argument(
        '-l', '--log_name', default=default_log_name, help=(
            'The name of the log file. The log file will be written to the '
            'current working directory unless the full path is provided. Set '
            'the value to an empty string to only send messages to the screen '
            'i.e., do not create a log file.'))
    args = parser.parse_args(arguments)
    return args


def x_parse_args_store__mutmut_52(user_arguments: List[str], default_log_name: str) -> Namespace:
    """
    Return the names of the command line arguments for ``cdds_store`` and their validated values.

    If this function is called from the Python interpreter with ``arguments`` that contains any
    of the ``--version``, ``-h`` or ``--help`` options, the Python interpreter will be terminated.

    :param user_arguments: The command line arguments to be parsed.
    :type user_arguments: List[str]
    :param default_log_name: The default log file name if not given by the arguments
    :type default_log_name: str
    :return: The names of the command line arguments and their validated values.
    :rtype: Namespace
    """
    arguments = user_arguments
    parser = argparse.ArgumentParser(
        description='Archive the output netCDF files in MASS.',
        formatter_class=argparse.ArgumentDefaultsHelpFormatter)
    parser.add_argument(
        'request', help=(
            'The full path to the configuration file containing the information from '
            'the request.'))
    help_msg = ('The full path to the file containing the MIP requested '
                'variables that have passed quality control and approved for '
                'archiving. The variables are listed in the form '
                '"<mip_table_id>/<mip_requested_variable_name>", one per '
                'line.')
    parser.add_argument('-m', '--mip_approved_variables_path', default='', help=help_msg)
    help_msg = ('Specify the stream from which to archive. If not specified, '
                'DATA FROM ALL STREAMS PRESENT WILL BE ARCHIVED.')
    parser.add_argument('--stream', help=help_msg)

    # Only for functional tests:
    parser.add_argument(
        '-l', '--log_name', default=default_log_name, help=(
            'The name of the log file. The log file will be written to the '
            'current working directory unless the full path is provided. Set '
            'the value to an empty string to only send messages to the screen '
            'i.e., do not create a log file.'))
    args = parser.parse_args(arguments)
    return args


def x_parse_args_store__mutmut_53(user_arguments: List[str], default_log_name: str) -> Namespace:
    """
    Return the names of the command line arguments for ``cdds_store`` and their validated values.

    If this function is called from the Python interpreter with ``arguments`` that contains any
    of the ``--version``, ``-h`` or ``--help`` options, the Python interpreter will be terminated.

    :param user_arguments: The command line arguments to be parsed.
    :type user_arguments: List[str]
    :param default_log_name: The default log file name if not given by the arguments
    :type default_log_name: str
    :return: The names of the command line arguments and their validated values.
    :rtype: Namespace
    """
    arguments = user_arguments
    parser = argparse.ArgumentParser(
        description='Archive the output netCDF files in MASS.',
        formatter_class=argparse.ArgumentDefaultsHelpFormatter)
    parser.add_argument(
        'request', help=(
            'The full path to the configuration file containing the information from '
            'the request.'))
    help_msg = ('The full path to the file containing the MIP requested '
                'variables that have passed quality control and approved for '
                'archiving. The variables are listed in the form '
                '"<mip_table_id>/<mip_requested_variable_name>", one per '
                'line.')
    parser.add_argument('-m', '--mip_approved_variables_path', default='', help=help_msg)
    help_msg = ('Specify the stream from which to archive. If not specified, '
                'data from all streams present will be archived.')
    parser.add_argument(None, help=help_msg)

    # Only for functional tests:
    parser.add_argument(
        '-l', '--log_name', default=default_log_name, help=(
            'The name of the log file. The log file will be written to the '
            'current working directory unless the full path is provided. Set '
            'the value to an empty string to only send messages to the screen '
            'i.e., do not create a log file.'))
    args = parser.parse_args(arguments)
    return args


def x_parse_args_store__mutmut_54(user_arguments: List[str], default_log_name: str) -> Namespace:
    """
    Return the names of the command line arguments for ``cdds_store`` and their validated values.

    If this function is called from the Python interpreter with ``arguments`` that contains any
    of the ``--version``, ``-h`` or ``--help`` options, the Python interpreter will be terminated.

    :param user_arguments: The command line arguments to be parsed.
    :type user_arguments: List[str]
    :param default_log_name: The default log file name if not given by the arguments
    :type default_log_name: str
    :return: The names of the command line arguments and their validated values.
    :rtype: Namespace
    """
    arguments = user_arguments
    parser = argparse.ArgumentParser(
        description='Archive the output netCDF files in MASS.',
        formatter_class=argparse.ArgumentDefaultsHelpFormatter)
    parser.add_argument(
        'request', help=(
            'The full path to the configuration file containing the information from '
            'the request.'))
    help_msg = ('The full path to the file containing the MIP requested '
                'variables that have passed quality control and approved for '
                'archiving. The variables are listed in the form '
                '"<mip_table_id>/<mip_requested_variable_name>", one per '
                'line.')
    parser.add_argument('-m', '--mip_approved_variables_path', default='', help=help_msg)
    help_msg = ('Specify the stream from which to archive. If not specified, '
                'data from all streams present will be archived.')
    parser.add_argument('--stream', help=None)

    # Only for functional tests:
    parser.add_argument(
        '-l', '--log_name', default=default_log_name, help=(
            'The name of the log file. The log file will be written to the '
            'current working directory unless the full path is provided. Set '
            'the value to an empty string to only send messages to the screen '
            'i.e., do not create a log file.'))
    args = parser.parse_args(arguments)
    return args


def x_parse_args_store__mutmut_55(user_arguments: List[str], default_log_name: str) -> Namespace:
    """
    Return the names of the command line arguments for ``cdds_store`` and their validated values.

    If this function is called from the Python interpreter with ``arguments`` that contains any
    of the ``--version``, ``-h`` or ``--help`` options, the Python interpreter will be terminated.

    :param user_arguments: The command line arguments to be parsed.
    :type user_arguments: List[str]
    :param default_log_name: The default log file name if not given by the arguments
    :type default_log_name: str
    :return: The names of the command line arguments and their validated values.
    :rtype: Namespace
    """
    arguments = user_arguments
    parser = argparse.ArgumentParser(
        description='Archive the output netCDF files in MASS.',
        formatter_class=argparse.ArgumentDefaultsHelpFormatter)
    parser.add_argument(
        'request', help=(
            'The full path to the configuration file containing the information from '
            'the request.'))
    help_msg = ('The full path to the file containing the MIP requested '
                'variables that have passed quality control and approved for '
                'archiving. The variables are listed in the form '
                '"<mip_table_id>/<mip_requested_variable_name>", one per '
                'line.')
    parser.add_argument('-m', '--mip_approved_variables_path', default='', help=help_msg)
    help_msg = ('Specify the stream from which to archive. If not specified, '
                'data from all streams present will be archived.')
    parser.add_argument(help=help_msg)

    # Only for functional tests:
    parser.add_argument(
        '-l', '--log_name', default=default_log_name, help=(
            'The name of the log file. The log file will be written to the '
            'current working directory unless the full path is provided. Set '
            'the value to an empty string to only send messages to the screen '
            'i.e., do not create a log file.'))
    args = parser.parse_args(arguments)
    return args


def x_parse_args_store__mutmut_56(user_arguments: List[str], default_log_name: str) -> Namespace:
    """
    Return the names of the command line arguments for ``cdds_store`` and their validated values.

    If this function is called from the Python interpreter with ``arguments`` that contains any
    of the ``--version``, ``-h`` or ``--help`` options, the Python interpreter will be terminated.

    :param user_arguments: The command line arguments to be parsed.
    :type user_arguments: List[str]
    :param default_log_name: The default log file name if not given by the arguments
    :type default_log_name: str
    :return: The names of the command line arguments and their validated values.
    :rtype: Namespace
    """
    arguments = user_arguments
    parser = argparse.ArgumentParser(
        description='Archive the output netCDF files in MASS.',
        formatter_class=argparse.ArgumentDefaultsHelpFormatter)
    parser.add_argument(
        'request', help=(
            'The full path to the configuration file containing the information from '
            'the request.'))
    help_msg = ('The full path to the file containing the MIP requested '
                'variables that have passed quality control and approved for '
                'archiving. The variables are listed in the form '
                '"<mip_table_id>/<mip_requested_variable_name>", one per '
                'line.')
    parser.add_argument('-m', '--mip_approved_variables_path', default='', help=help_msg)
    help_msg = ('Specify the stream from which to archive. If not specified, '
                'data from all streams present will be archived.')
    parser.add_argument('--stream', )

    # Only for functional tests:
    parser.add_argument(
        '-l', '--log_name', default=default_log_name, help=(
            'The name of the log file. The log file will be written to the '
            'current working directory unless the full path is provided. Set '
            'the value to an empty string to only send messages to the screen '
            'i.e., do not create a log file.'))
    args = parser.parse_args(arguments)
    return args


def x_parse_args_store__mutmut_57(user_arguments: List[str], default_log_name: str) -> Namespace:
    """
    Return the names of the command line arguments for ``cdds_store`` and their validated values.

    If this function is called from the Python interpreter with ``arguments`` that contains any
    of the ``--version``, ``-h`` or ``--help`` options, the Python interpreter will be terminated.

    :param user_arguments: The command line arguments to be parsed.
    :type user_arguments: List[str]
    :param default_log_name: The default log file name if not given by the arguments
    :type default_log_name: str
    :return: The names of the command line arguments and their validated values.
    :rtype: Namespace
    """
    arguments = user_arguments
    parser = argparse.ArgumentParser(
        description='Archive the output netCDF files in MASS.',
        formatter_class=argparse.ArgumentDefaultsHelpFormatter)
    parser.add_argument(
        'request', help=(
            'The full path to the configuration file containing the information from '
            'the request.'))
    help_msg = ('The full path to the file containing the MIP requested '
                'variables that have passed quality control and approved for '
                'archiving. The variables are listed in the form '
                '"<mip_table_id>/<mip_requested_variable_name>", one per '
                'line.')
    parser.add_argument('-m', '--mip_approved_variables_path', default='', help=help_msg)
    help_msg = ('Specify the stream from which to archive. If not specified, '
                'data from all streams present will be archived.')
    parser.add_argument('XX--streamXX', help=help_msg)

    # Only for functional tests:
    parser.add_argument(
        '-l', '--log_name', default=default_log_name, help=(
            'The name of the log file. The log file will be written to the '
            'current working directory unless the full path is provided. Set '
            'the value to an empty string to only send messages to the screen '
            'i.e., do not create a log file.'))
    args = parser.parse_args(arguments)
    return args


def x_parse_args_store__mutmut_58(user_arguments: List[str], default_log_name: str) -> Namespace:
    """
    Return the names of the command line arguments for ``cdds_store`` and their validated values.

    If this function is called from the Python interpreter with ``arguments`` that contains any
    of the ``--version``, ``-h`` or ``--help`` options, the Python interpreter will be terminated.

    :param user_arguments: The command line arguments to be parsed.
    :type user_arguments: List[str]
    :param default_log_name: The default log file name if not given by the arguments
    :type default_log_name: str
    :return: The names of the command line arguments and their validated values.
    :rtype: Namespace
    """
    arguments = user_arguments
    parser = argparse.ArgumentParser(
        description='Archive the output netCDF files in MASS.',
        formatter_class=argparse.ArgumentDefaultsHelpFormatter)
    parser.add_argument(
        'request', help=(
            'The full path to the configuration file containing the information from '
            'the request.'))
    help_msg = ('The full path to the file containing the MIP requested '
                'variables that have passed quality control and approved for '
                'archiving. The variables are listed in the form '
                '"<mip_table_id>/<mip_requested_variable_name>", one per '
                'line.')
    parser.add_argument('-m', '--mip_approved_variables_path', default='', help=help_msg)
    help_msg = ('Specify the stream from which to archive. If not specified, '
                'data from all streams present will be archived.')
    parser.add_argument('--STREAM', help=help_msg)

    # Only for functional tests:
    parser.add_argument(
        '-l', '--log_name', default=default_log_name, help=(
            'The name of the log file. The log file will be written to the '
            'current working directory unless the full path is provided. Set '
            'the value to an empty string to only send messages to the screen '
            'i.e., do not create a log file.'))
    args = parser.parse_args(arguments)
    return args


def x_parse_args_store__mutmut_59(user_arguments: List[str], default_log_name: str) -> Namespace:
    """
    Return the names of the command line arguments for ``cdds_store`` and their validated values.

    If this function is called from the Python interpreter with ``arguments`` that contains any
    of the ``--version``, ``-h`` or ``--help`` options, the Python interpreter will be terminated.

    :param user_arguments: The command line arguments to be parsed.
    :type user_arguments: List[str]
    :param default_log_name: The default log file name if not given by the arguments
    :type default_log_name: str
    :return: The names of the command line arguments and their validated values.
    :rtype: Namespace
    """
    arguments = user_arguments
    parser = argparse.ArgumentParser(
        description='Archive the output netCDF files in MASS.',
        formatter_class=argparse.ArgumentDefaultsHelpFormatter)
    parser.add_argument(
        'request', help=(
            'The full path to the configuration file containing the information from '
            'the request.'))
    help_msg = ('The full path to the file containing the MIP requested '
                'variables that have passed quality control and approved for '
                'archiving. The variables are listed in the form '
                '"<mip_table_id>/<mip_requested_variable_name>", one per '
                'line.')
    parser.add_argument('-m', '--mip_approved_variables_path', default='', help=help_msg)
    help_msg = ('Specify the stream from which to archive. If not specified, '
                'data from all streams present will be archived.')
    parser.add_argument('--stream', help=help_msg)

    # Only for functional tests:
    parser.add_argument(
        None, '--log_name', default=default_log_name, help=(
            'The name of the log file. The log file will be written to the '
            'current working directory unless the full path is provided. Set '
            'the value to an empty string to only send messages to the screen '
            'i.e., do not create a log file.'))
    args = parser.parse_args(arguments)
    return args


def x_parse_args_store__mutmut_60(user_arguments: List[str], default_log_name: str) -> Namespace:
    """
    Return the names of the command line arguments for ``cdds_store`` and their validated values.

    If this function is called from the Python interpreter with ``arguments`` that contains any
    of the ``--version``, ``-h`` or ``--help`` options, the Python interpreter will be terminated.

    :param user_arguments: The command line arguments to be parsed.
    :type user_arguments: List[str]
    :param default_log_name: The default log file name if not given by the arguments
    :type default_log_name: str
    :return: The names of the command line arguments and their validated values.
    :rtype: Namespace
    """
    arguments = user_arguments
    parser = argparse.ArgumentParser(
        description='Archive the output netCDF files in MASS.',
        formatter_class=argparse.ArgumentDefaultsHelpFormatter)
    parser.add_argument(
        'request', help=(
            'The full path to the configuration file containing the information from '
            'the request.'))
    help_msg = ('The full path to the file containing the MIP requested '
                'variables that have passed quality control and approved for '
                'archiving. The variables are listed in the form '
                '"<mip_table_id>/<mip_requested_variable_name>", one per '
                'line.')
    parser.add_argument('-m', '--mip_approved_variables_path', default='', help=help_msg)
    help_msg = ('Specify the stream from which to archive. If not specified, '
                'data from all streams present will be archived.')
    parser.add_argument('--stream', help=help_msg)

    # Only for functional tests:
    parser.add_argument(
        '-l', None, default=default_log_name, help=(
            'The name of the log file. The log file will be written to the '
            'current working directory unless the full path is provided. Set '
            'the value to an empty string to only send messages to the screen '
            'i.e., do not create a log file.'))
    args = parser.parse_args(arguments)
    return args


def x_parse_args_store__mutmut_61(user_arguments: List[str], default_log_name: str) -> Namespace:
    """
    Return the names of the command line arguments for ``cdds_store`` and their validated values.

    If this function is called from the Python interpreter with ``arguments`` that contains any
    of the ``--version``, ``-h`` or ``--help`` options, the Python interpreter will be terminated.

    :param user_arguments: The command line arguments to be parsed.
    :type user_arguments: List[str]
    :param default_log_name: The default log file name if not given by the arguments
    :type default_log_name: str
    :return: The names of the command line arguments and their validated values.
    :rtype: Namespace
    """
    arguments = user_arguments
    parser = argparse.ArgumentParser(
        description='Archive the output netCDF files in MASS.',
        formatter_class=argparse.ArgumentDefaultsHelpFormatter)
    parser.add_argument(
        'request', help=(
            'The full path to the configuration file containing the information from '
            'the request.'))
    help_msg = ('The full path to the file containing the MIP requested '
                'variables that have passed quality control and approved for '
                'archiving. The variables are listed in the form '
                '"<mip_table_id>/<mip_requested_variable_name>", one per '
                'line.')
    parser.add_argument('-m', '--mip_approved_variables_path', default='', help=help_msg)
    help_msg = ('Specify the stream from which to archive. If not specified, '
                'data from all streams present will be archived.')
    parser.add_argument('--stream', help=help_msg)

    # Only for functional tests:
    parser.add_argument(
        '-l', '--log_name', default=None, help=(
            'The name of the log file. The log file will be written to the '
            'current working directory unless the full path is provided. Set '
            'the value to an empty string to only send messages to the screen '
            'i.e., do not create a log file.'))
    args = parser.parse_args(arguments)
    return args


def x_parse_args_store__mutmut_62(user_arguments: List[str], default_log_name: str) -> Namespace:
    """
    Return the names of the command line arguments for ``cdds_store`` and their validated values.

    If this function is called from the Python interpreter with ``arguments`` that contains any
    of the ``--version``, ``-h`` or ``--help`` options, the Python interpreter will be terminated.

    :param user_arguments: The command line arguments to be parsed.
    :type user_arguments: List[str]
    :param default_log_name: The default log file name if not given by the arguments
    :type default_log_name: str
    :return: The names of the command line arguments and their validated values.
    :rtype: Namespace
    """
    arguments = user_arguments
    parser = argparse.ArgumentParser(
        description='Archive the output netCDF files in MASS.',
        formatter_class=argparse.ArgumentDefaultsHelpFormatter)
    parser.add_argument(
        'request', help=(
            'The full path to the configuration file containing the information from '
            'the request.'))
    help_msg = ('The full path to the file containing the MIP requested '
                'variables that have passed quality control and approved for '
                'archiving. The variables are listed in the form '
                '"<mip_table_id>/<mip_requested_variable_name>", one per '
                'line.')
    parser.add_argument('-m', '--mip_approved_variables_path', default='', help=help_msg)
    help_msg = ('Specify the stream from which to archive. If not specified, '
                'data from all streams present will be archived.')
    parser.add_argument('--stream', help=help_msg)

    # Only for functional tests:
    parser.add_argument(
        '-l', '--log_name', default=default_log_name, help=None)
    args = parser.parse_args(arguments)
    return args


def x_parse_args_store__mutmut_63(user_arguments: List[str], default_log_name: str) -> Namespace:
    """
    Return the names of the command line arguments for ``cdds_store`` and their validated values.

    If this function is called from the Python interpreter with ``arguments`` that contains any
    of the ``--version``, ``-h`` or ``--help`` options, the Python interpreter will be terminated.

    :param user_arguments: The command line arguments to be parsed.
    :type user_arguments: List[str]
    :param default_log_name: The default log file name if not given by the arguments
    :type default_log_name: str
    :return: The names of the command line arguments and their validated values.
    :rtype: Namespace
    """
    arguments = user_arguments
    parser = argparse.ArgumentParser(
        description='Archive the output netCDF files in MASS.',
        formatter_class=argparse.ArgumentDefaultsHelpFormatter)
    parser.add_argument(
        'request', help=(
            'The full path to the configuration file containing the information from '
            'the request.'))
    help_msg = ('The full path to the file containing the MIP requested '
                'variables that have passed quality control and approved for '
                'archiving. The variables are listed in the form '
                '"<mip_table_id>/<mip_requested_variable_name>", one per '
                'line.')
    parser.add_argument('-m', '--mip_approved_variables_path', default='', help=help_msg)
    help_msg = ('Specify the stream from which to archive. If not specified, '
                'data from all streams present will be archived.')
    parser.add_argument('--stream', help=help_msg)

    # Only for functional tests:
    parser.add_argument(
        '--log_name', default=default_log_name, help=(
            'The name of the log file. The log file will be written to the '
            'current working directory unless the full path is provided. Set '
            'the value to an empty string to only send messages to the screen '
            'i.e., do not create a log file.'))
    args = parser.parse_args(arguments)
    return args


def x_parse_args_store__mutmut_64(user_arguments: List[str], default_log_name: str) -> Namespace:
    """
    Return the names of the command line arguments for ``cdds_store`` and their validated values.

    If this function is called from the Python interpreter with ``arguments`` that contains any
    of the ``--version``, ``-h`` or ``--help`` options, the Python interpreter will be terminated.

    :param user_arguments: The command line arguments to be parsed.
    :type user_arguments: List[str]
    :param default_log_name: The default log file name if not given by the arguments
    :type default_log_name: str
    :return: The names of the command line arguments and their validated values.
    :rtype: Namespace
    """
    arguments = user_arguments
    parser = argparse.ArgumentParser(
        description='Archive the output netCDF files in MASS.',
        formatter_class=argparse.ArgumentDefaultsHelpFormatter)
    parser.add_argument(
        'request', help=(
            'The full path to the configuration file containing the information from '
            'the request.'))
    help_msg = ('The full path to the file containing the MIP requested '
                'variables that have passed quality control and approved for '
                'archiving. The variables are listed in the form '
                '"<mip_table_id>/<mip_requested_variable_name>", one per '
                'line.')
    parser.add_argument('-m', '--mip_approved_variables_path', default='', help=help_msg)
    help_msg = ('Specify the stream from which to archive. If not specified, '
                'data from all streams present will be archived.')
    parser.add_argument('--stream', help=help_msg)

    # Only for functional tests:
    parser.add_argument(
        '-l', default=default_log_name, help=(
            'The name of the log file. The log file will be written to the '
            'current working directory unless the full path is provided. Set '
            'the value to an empty string to only send messages to the screen '
            'i.e., do not create a log file.'))
    args = parser.parse_args(arguments)
    return args


def x_parse_args_store__mutmut_65(user_arguments: List[str], default_log_name: str) -> Namespace:
    """
    Return the names of the command line arguments for ``cdds_store`` and their validated values.

    If this function is called from the Python interpreter with ``arguments`` that contains any
    of the ``--version``, ``-h`` or ``--help`` options, the Python interpreter will be terminated.

    :param user_arguments: The command line arguments to be parsed.
    :type user_arguments: List[str]
    :param default_log_name: The default log file name if not given by the arguments
    :type default_log_name: str
    :return: The names of the command line arguments and their validated values.
    :rtype: Namespace
    """
    arguments = user_arguments
    parser = argparse.ArgumentParser(
        description='Archive the output netCDF files in MASS.',
        formatter_class=argparse.ArgumentDefaultsHelpFormatter)
    parser.add_argument(
        'request', help=(
            'The full path to the configuration file containing the information from '
            'the request.'))
    help_msg = ('The full path to the file containing the MIP requested '
                'variables that have passed quality control and approved for '
                'archiving. The variables are listed in the form '
                '"<mip_table_id>/<mip_requested_variable_name>", one per '
                'line.')
    parser.add_argument('-m', '--mip_approved_variables_path', default='', help=help_msg)
    help_msg = ('Specify the stream from which to archive. If not specified, '
                'data from all streams present will be archived.')
    parser.add_argument('--stream', help=help_msg)

    # Only for functional tests:
    parser.add_argument(
        '-l', '--log_name', help=(
            'The name of the log file. The log file will be written to the '
            'current working directory unless the full path is provided. Set '
            'the value to an empty string to only send messages to the screen '
            'i.e., do not create a log file.'))
    args = parser.parse_args(arguments)
    return args


def x_parse_args_store__mutmut_66(user_arguments: List[str], default_log_name: str) -> Namespace:
    """
    Return the names of the command line arguments for ``cdds_store`` and their validated values.

    If this function is called from the Python interpreter with ``arguments`` that contains any
    of the ``--version``, ``-h`` or ``--help`` options, the Python interpreter will be terminated.

    :param user_arguments: The command line arguments to be parsed.
    :type user_arguments: List[str]
    :param default_log_name: The default log file name if not given by the arguments
    :type default_log_name: str
    :return: The names of the command line arguments and their validated values.
    :rtype: Namespace
    """
    arguments = user_arguments
    parser = argparse.ArgumentParser(
        description='Archive the output netCDF files in MASS.',
        formatter_class=argparse.ArgumentDefaultsHelpFormatter)
    parser.add_argument(
        'request', help=(
            'The full path to the configuration file containing the information from '
            'the request.'))
    help_msg = ('The full path to the file containing the MIP requested '
                'variables that have passed quality control and approved for '
                'archiving. The variables are listed in the form '
                '"<mip_table_id>/<mip_requested_variable_name>", one per '
                'line.')
    parser.add_argument('-m', '--mip_approved_variables_path', default='', help=help_msg)
    help_msg = ('Specify the stream from which to archive. If not specified, '
                'data from all streams present will be archived.')
    parser.add_argument('--stream', help=help_msg)

    # Only for functional tests:
    parser.add_argument(
        '-l', '--log_name', default=default_log_name, )
    args = parser.parse_args(arguments)
    return args


def x_parse_args_store__mutmut_67(user_arguments: List[str], default_log_name: str) -> Namespace:
    """
    Return the names of the command line arguments for ``cdds_store`` and their validated values.

    If this function is called from the Python interpreter with ``arguments`` that contains any
    of the ``--version``, ``-h`` or ``--help`` options, the Python interpreter will be terminated.

    :param user_arguments: The command line arguments to be parsed.
    :type user_arguments: List[str]
    :param default_log_name: The default log file name if not given by the arguments
    :type default_log_name: str
    :return: The names of the command line arguments and their validated values.
    :rtype: Namespace
    """
    arguments = user_arguments
    parser = argparse.ArgumentParser(
        description='Archive the output netCDF files in MASS.',
        formatter_class=argparse.ArgumentDefaultsHelpFormatter)
    parser.add_argument(
        'request', help=(
            'The full path to the configuration file containing the information from '
            'the request.'))
    help_msg = ('The full path to the file containing the MIP requested '
                'variables that have passed quality control and approved for '
                'archiving. The variables are listed in the form '
                '"<mip_table_id>/<mip_requested_variable_name>", one per '
                'line.')
    parser.add_argument('-m', '--mip_approved_variables_path', default='', help=help_msg)
    help_msg = ('Specify the stream from which to archive. If not specified, '
                'data from all streams present will be archived.')
    parser.add_argument('--stream', help=help_msg)

    # Only for functional tests:
    parser.add_argument(
        'XX-lXX', '--log_name', default=default_log_name, help=(
            'The name of the log file. The log file will be written to the '
            'current working directory unless the full path is provided. Set '
            'the value to an empty string to only send messages to the screen '
            'i.e., do not create a log file.'))
    args = parser.parse_args(arguments)
    return args


def x_parse_args_store__mutmut_68(user_arguments: List[str], default_log_name: str) -> Namespace:
    """
    Return the names of the command line arguments for ``cdds_store`` and their validated values.

    If this function is called from the Python interpreter with ``arguments`` that contains any
    of the ``--version``, ``-h`` or ``--help`` options, the Python interpreter will be terminated.

    :param user_arguments: The command line arguments to be parsed.
    :type user_arguments: List[str]
    :param default_log_name: The default log file name if not given by the arguments
    :type default_log_name: str
    :return: The names of the command line arguments and their validated values.
    :rtype: Namespace
    """
    arguments = user_arguments
    parser = argparse.ArgumentParser(
        description='Archive the output netCDF files in MASS.',
        formatter_class=argparse.ArgumentDefaultsHelpFormatter)
    parser.add_argument(
        'request', help=(
            'The full path to the configuration file containing the information from '
            'the request.'))
    help_msg = ('The full path to the file containing the MIP requested '
                'variables that have passed quality control and approved for '
                'archiving. The variables are listed in the form '
                '"<mip_table_id>/<mip_requested_variable_name>", one per '
                'line.')
    parser.add_argument('-m', '--mip_approved_variables_path', default='', help=help_msg)
    help_msg = ('Specify the stream from which to archive. If not specified, '
                'data from all streams present will be archived.')
    parser.add_argument('--stream', help=help_msg)

    # Only for functional tests:
    parser.add_argument(
        '-L', '--log_name', default=default_log_name, help=(
            'The name of the log file. The log file will be written to the '
            'current working directory unless the full path is provided. Set '
            'the value to an empty string to only send messages to the screen '
            'i.e., do not create a log file.'))
    args = parser.parse_args(arguments)
    return args


def x_parse_args_store__mutmut_69(user_arguments: List[str], default_log_name: str) -> Namespace:
    """
    Return the names of the command line arguments for ``cdds_store`` and their validated values.

    If this function is called from the Python interpreter with ``arguments`` that contains any
    of the ``--version``, ``-h`` or ``--help`` options, the Python interpreter will be terminated.

    :param user_arguments: The command line arguments to be parsed.
    :type user_arguments: List[str]
    :param default_log_name: The default log file name if not given by the arguments
    :type default_log_name: str
    :return: The names of the command line arguments and their validated values.
    :rtype: Namespace
    """
    arguments = user_arguments
    parser = argparse.ArgumentParser(
        description='Archive the output netCDF files in MASS.',
        formatter_class=argparse.ArgumentDefaultsHelpFormatter)
    parser.add_argument(
        'request', help=(
            'The full path to the configuration file containing the information from '
            'the request.'))
    help_msg = ('The full path to the file containing the MIP requested '
                'variables that have passed quality control and approved for '
                'archiving. The variables are listed in the form '
                '"<mip_table_id>/<mip_requested_variable_name>", one per '
                'line.')
    parser.add_argument('-m', '--mip_approved_variables_path', default='', help=help_msg)
    help_msg = ('Specify the stream from which to archive. If not specified, '
                'data from all streams present will be archived.')
    parser.add_argument('--stream', help=help_msg)

    # Only for functional tests:
    parser.add_argument(
        '-l', 'XX--log_nameXX', default=default_log_name, help=(
            'The name of the log file. The log file will be written to the '
            'current working directory unless the full path is provided. Set '
            'the value to an empty string to only send messages to the screen '
            'i.e., do not create a log file.'))
    args = parser.parse_args(arguments)
    return args


def x_parse_args_store__mutmut_70(user_arguments: List[str], default_log_name: str) -> Namespace:
    """
    Return the names of the command line arguments for ``cdds_store`` and their validated values.

    If this function is called from the Python interpreter with ``arguments`` that contains any
    of the ``--version``, ``-h`` or ``--help`` options, the Python interpreter will be terminated.

    :param user_arguments: The command line arguments to be parsed.
    :type user_arguments: List[str]
    :param default_log_name: The default log file name if not given by the arguments
    :type default_log_name: str
    :return: The names of the command line arguments and their validated values.
    :rtype: Namespace
    """
    arguments = user_arguments
    parser = argparse.ArgumentParser(
        description='Archive the output netCDF files in MASS.',
        formatter_class=argparse.ArgumentDefaultsHelpFormatter)
    parser.add_argument(
        'request', help=(
            'The full path to the configuration file containing the information from '
            'the request.'))
    help_msg = ('The full path to the file containing the MIP requested '
                'variables that have passed quality control and approved for '
                'archiving. The variables are listed in the form '
                '"<mip_table_id>/<mip_requested_variable_name>", one per '
                'line.')
    parser.add_argument('-m', '--mip_approved_variables_path', default='', help=help_msg)
    help_msg = ('Specify the stream from which to archive. If not specified, '
                'data from all streams present will be archived.')
    parser.add_argument('--stream', help=help_msg)

    # Only for functional tests:
    parser.add_argument(
        '-l', '--LOG_NAME', default=default_log_name, help=(
            'The name of the log file. The log file will be written to the '
            'current working directory unless the full path is provided. Set '
            'the value to an empty string to only send messages to the screen '
            'i.e., do not create a log file.'))
    args = parser.parse_args(arguments)
    return args


def x_parse_args_store__mutmut_71(user_arguments: List[str], default_log_name: str) -> Namespace:
    """
    Return the names of the command line arguments for ``cdds_store`` and their validated values.

    If this function is called from the Python interpreter with ``arguments`` that contains any
    of the ``--version``, ``-h`` or ``--help`` options, the Python interpreter will be terminated.

    :param user_arguments: The command line arguments to be parsed.
    :type user_arguments: List[str]
    :param default_log_name: The default log file name if not given by the arguments
    :type default_log_name: str
    :return: The names of the command line arguments and their validated values.
    :rtype: Namespace
    """
    arguments = user_arguments
    parser = argparse.ArgumentParser(
        description='Archive the output netCDF files in MASS.',
        formatter_class=argparse.ArgumentDefaultsHelpFormatter)
    parser.add_argument(
        'request', help=(
            'The full path to the configuration file containing the information from '
            'the request.'))
    help_msg = ('The full path to the file containing the MIP requested '
                'variables that have passed quality control and approved for '
                'archiving. The variables are listed in the form '
                '"<mip_table_id>/<mip_requested_variable_name>", one per '
                'line.')
    parser.add_argument('-m', '--mip_approved_variables_path', default='', help=help_msg)
    help_msg = ('Specify the stream from which to archive. If not specified, '
                'data from all streams present will be archived.')
    parser.add_argument('--stream', help=help_msg)

    # Only for functional tests:
    parser.add_argument(
        '-l', '--log_name', default=default_log_name, help=(
            'XXThe name of the log file. The log file will be written to the XX'
            'current working directory unless the full path is provided. Set '
            'the value to an empty string to only send messages to the screen '
            'i.e., do not create a log file.'))
    args = parser.parse_args(arguments)
    return args


def x_parse_args_store__mutmut_72(user_arguments: List[str], default_log_name: str) -> Namespace:
    """
    Return the names of the command line arguments for ``cdds_store`` and their validated values.

    If this function is called from the Python interpreter with ``arguments`` that contains any
    of the ``--version``, ``-h`` or ``--help`` options, the Python interpreter will be terminated.

    :param user_arguments: The command line arguments to be parsed.
    :type user_arguments: List[str]
    :param default_log_name: The default log file name if not given by the arguments
    :type default_log_name: str
    :return: The names of the command line arguments and their validated values.
    :rtype: Namespace
    """
    arguments = user_arguments
    parser = argparse.ArgumentParser(
        description='Archive the output netCDF files in MASS.',
        formatter_class=argparse.ArgumentDefaultsHelpFormatter)
    parser.add_argument(
        'request', help=(
            'The full path to the configuration file containing the information from '
            'the request.'))
    help_msg = ('The full path to the file containing the MIP requested '
                'variables that have passed quality control and approved for '
                'archiving. The variables are listed in the form '
                '"<mip_table_id>/<mip_requested_variable_name>", one per '
                'line.')
    parser.add_argument('-m', '--mip_approved_variables_path', default='', help=help_msg)
    help_msg = ('Specify the stream from which to archive. If not specified, '
                'data from all streams present will be archived.')
    parser.add_argument('--stream', help=help_msg)

    # Only for functional tests:
    parser.add_argument(
        '-l', '--log_name', default=default_log_name, help=(
            'the name of the log file. the log file will be written to the '
            'current working directory unless the full path is provided. Set '
            'the value to an empty string to only send messages to the screen '
            'i.e., do not create a log file.'))
    args = parser.parse_args(arguments)
    return args


def x_parse_args_store__mutmut_73(user_arguments: List[str], default_log_name: str) -> Namespace:
    """
    Return the names of the command line arguments for ``cdds_store`` and their validated values.

    If this function is called from the Python interpreter with ``arguments`` that contains any
    of the ``--version``, ``-h`` or ``--help`` options, the Python interpreter will be terminated.

    :param user_arguments: The command line arguments to be parsed.
    :type user_arguments: List[str]
    :param default_log_name: The default log file name if not given by the arguments
    :type default_log_name: str
    :return: The names of the command line arguments and their validated values.
    :rtype: Namespace
    """
    arguments = user_arguments
    parser = argparse.ArgumentParser(
        description='Archive the output netCDF files in MASS.',
        formatter_class=argparse.ArgumentDefaultsHelpFormatter)
    parser.add_argument(
        'request', help=(
            'The full path to the configuration file containing the information from '
            'the request.'))
    help_msg = ('The full path to the file containing the MIP requested '
                'variables that have passed quality control and approved for '
                'archiving. The variables are listed in the form '
                '"<mip_table_id>/<mip_requested_variable_name>", one per '
                'line.')
    parser.add_argument('-m', '--mip_approved_variables_path', default='', help=help_msg)
    help_msg = ('Specify the stream from which to archive. If not specified, '
                'data from all streams present will be archived.')
    parser.add_argument('--stream', help=help_msg)

    # Only for functional tests:
    parser.add_argument(
        '-l', '--log_name', default=default_log_name, help=(
            'THE NAME OF THE LOG FILE. THE LOG FILE WILL BE WRITTEN TO THE '
            'current working directory unless the full path is provided. Set '
            'the value to an empty string to only send messages to the screen '
            'i.e., do not create a log file.'))
    args = parser.parse_args(arguments)
    return args


def x_parse_args_store__mutmut_74(user_arguments: List[str], default_log_name: str) -> Namespace:
    """
    Return the names of the command line arguments for ``cdds_store`` and their validated values.

    If this function is called from the Python interpreter with ``arguments`` that contains any
    of the ``--version``, ``-h`` or ``--help`` options, the Python interpreter will be terminated.

    :param user_arguments: The command line arguments to be parsed.
    :type user_arguments: List[str]
    :param default_log_name: The default log file name if not given by the arguments
    :type default_log_name: str
    :return: The names of the command line arguments and their validated values.
    :rtype: Namespace
    """
    arguments = user_arguments
    parser = argparse.ArgumentParser(
        description='Archive the output netCDF files in MASS.',
        formatter_class=argparse.ArgumentDefaultsHelpFormatter)
    parser.add_argument(
        'request', help=(
            'The full path to the configuration file containing the information from '
            'the request.'))
    help_msg = ('The full path to the file containing the MIP requested '
                'variables that have passed quality control and approved for '
                'archiving. The variables are listed in the form '
                '"<mip_table_id>/<mip_requested_variable_name>", one per '
                'line.')
    parser.add_argument('-m', '--mip_approved_variables_path', default='', help=help_msg)
    help_msg = ('Specify the stream from which to archive. If not specified, '
                'data from all streams present will be archived.')
    parser.add_argument('--stream', help=help_msg)

    # Only for functional tests:
    parser.add_argument(
        '-l', '--log_name', default=default_log_name, help=(
            'The name of the log file. The log file will be written to the '
            'XXcurrent working directory unless the full path is provided. Set XX'
            'the value to an empty string to only send messages to the screen '
            'i.e., do not create a log file.'))
    args = parser.parse_args(arguments)
    return args


def x_parse_args_store__mutmut_75(user_arguments: List[str], default_log_name: str) -> Namespace:
    """
    Return the names of the command line arguments for ``cdds_store`` and their validated values.

    If this function is called from the Python interpreter with ``arguments`` that contains any
    of the ``--version``, ``-h`` or ``--help`` options, the Python interpreter will be terminated.

    :param user_arguments: The command line arguments to be parsed.
    :type user_arguments: List[str]
    :param default_log_name: The default log file name if not given by the arguments
    :type default_log_name: str
    :return: The names of the command line arguments and their validated values.
    :rtype: Namespace
    """
    arguments = user_arguments
    parser = argparse.ArgumentParser(
        description='Archive the output netCDF files in MASS.',
        formatter_class=argparse.ArgumentDefaultsHelpFormatter)
    parser.add_argument(
        'request', help=(
            'The full path to the configuration file containing the information from '
            'the request.'))
    help_msg = ('The full path to the file containing the MIP requested '
                'variables that have passed quality control and approved for '
                'archiving. The variables are listed in the form '
                '"<mip_table_id>/<mip_requested_variable_name>", one per '
                'line.')
    parser.add_argument('-m', '--mip_approved_variables_path', default='', help=help_msg)
    help_msg = ('Specify the stream from which to archive. If not specified, '
                'data from all streams present will be archived.')
    parser.add_argument('--stream', help=help_msg)

    # Only for functional tests:
    parser.add_argument(
        '-l', '--log_name', default=default_log_name, help=(
            'The name of the log file. The log file will be written to the '
            'current working directory unless the full path is provided. set '
            'the value to an empty string to only send messages to the screen '
            'i.e., do not create a log file.'))
    args = parser.parse_args(arguments)
    return args


def x_parse_args_store__mutmut_76(user_arguments: List[str], default_log_name: str) -> Namespace:
    """
    Return the names of the command line arguments for ``cdds_store`` and their validated values.

    If this function is called from the Python interpreter with ``arguments`` that contains any
    of the ``--version``, ``-h`` or ``--help`` options, the Python interpreter will be terminated.

    :param user_arguments: The command line arguments to be parsed.
    :type user_arguments: List[str]
    :param default_log_name: The default log file name if not given by the arguments
    :type default_log_name: str
    :return: The names of the command line arguments and their validated values.
    :rtype: Namespace
    """
    arguments = user_arguments
    parser = argparse.ArgumentParser(
        description='Archive the output netCDF files in MASS.',
        formatter_class=argparse.ArgumentDefaultsHelpFormatter)
    parser.add_argument(
        'request', help=(
            'The full path to the configuration file containing the information from '
            'the request.'))
    help_msg = ('The full path to the file containing the MIP requested '
                'variables that have passed quality control and approved for '
                'archiving. The variables are listed in the form '
                '"<mip_table_id>/<mip_requested_variable_name>", one per '
                'line.')
    parser.add_argument('-m', '--mip_approved_variables_path', default='', help=help_msg)
    help_msg = ('Specify the stream from which to archive. If not specified, '
                'data from all streams present will be archived.')
    parser.add_argument('--stream', help=help_msg)

    # Only for functional tests:
    parser.add_argument(
        '-l', '--log_name', default=default_log_name, help=(
            'The name of the log file. The log file will be written to the '
            'CURRENT WORKING DIRECTORY UNLESS THE FULL PATH IS PROVIDED. SET '
            'the value to an empty string to only send messages to the screen '
            'i.e., do not create a log file.'))
    args = parser.parse_args(arguments)
    return args


def x_parse_args_store__mutmut_77(user_arguments: List[str], default_log_name: str) -> Namespace:
    """
    Return the names of the command line arguments for ``cdds_store`` and their validated values.

    If this function is called from the Python interpreter with ``arguments`` that contains any
    of the ``--version``, ``-h`` or ``--help`` options, the Python interpreter will be terminated.

    :param user_arguments: The command line arguments to be parsed.
    :type user_arguments: List[str]
    :param default_log_name: The default log file name if not given by the arguments
    :type default_log_name: str
    :return: The names of the command line arguments and their validated values.
    :rtype: Namespace
    """
    arguments = user_arguments
    parser = argparse.ArgumentParser(
        description='Archive the output netCDF files in MASS.',
        formatter_class=argparse.ArgumentDefaultsHelpFormatter)
    parser.add_argument(
        'request', help=(
            'The full path to the configuration file containing the information from '
            'the request.'))
    help_msg = ('The full path to the file containing the MIP requested '
                'variables that have passed quality control and approved for '
                'archiving. The variables are listed in the form '
                '"<mip_table_id>/<mip_requested_variable_name>", one per '
                'line.')
    parser.add_argument('-m', '--mip_approved_variables_path', default='', help=help_msg)
    help_msg = ('Specify the stream from which to archive. If not specified, '
                'data from all streams present will be archived.')
    parser.add_argument('--stream', help=help_msg)

    # Only for functional tests:
    parser.add_argument(
        '-l', '--log_name', default=default_log_name, help=(
            'The name of the log file. The log file will be written to the '
            'current working directory unless the full path is provided. Set '
            'XXthe value to an empty string to only send messages to the screen XX'
            'i.e., do not create a log file.'))
    args = parser.parse_args(arguments)
    return args


def x_parse_args_store__mutmut_78(user_arguments: List[str], default_log_name: str) -> Namespace:
    """
    Return the names of the command line arguments for ``cdds_store`` and their validated values.

    If this function is called from the Python interpreter with ``arguments`` that contains any
    of the ``--version``, ``-h`` or ``--help`` options, the Python interpreter will be terminated.

    :param user_arguments: The command line arguments to be parsed.
    :type user_arguments: List[str]
    :param default_log_name: The default log file name if not given by the arguments
    :type default_log_name: str
    :return: The names of the command line arguments and their validated values.
    :rtype: Namespace
    """
    arguments = user_arguments
    parser = argparse.ArgumentParser(
        description='Archive the output netCDF files in MASS.',
        formatter_class=argparse.ArgumentDefaultsHelpFormatter)
    parser.add_argument(
        'request', help=(
            'The full path to the configuration file containing the information from '
            'the request.'))
    help_msg = ('The full path to the file containing the MIP requested '
                'variables that have passed quality control and approved for '
                'archiving. The variables are listed in the form '
                '"<mip_table_id>/<mip_requested_variable_name>", one per '
                'line.')
    parser.add_argument('-m', '--mip_approved_variables_path', default='', help=help_msg)
    help_msg = ('Specify the stream from which to archive. If not specified, '
                'data from all streams present will be archived.')
    parser.add_argument('--stream', help=help_msg)

    # Only for functional tests:
    parser.add_argument(
        '-l', '--log_name', default=default_log_name, help=(
            'The name of the log file. The log file will be written to the '
            'current working directory unless the full path is provided. Set '
            'THE VALUE TO AN EMPTY STRING TO ONLY SEND MESSAGES TO THE SCREEN '
            'i.e., do not create a log file.'))
    args = parser.parse_args(arguments)
    return args


def x_parse_args_store__mutmut_79(user_arguments: List[str], default_log_name: str) -> Namespace:
    """
    Return the names of the command line arguments for ``cdds_store`` and their validated values.

    If this function is called from the Python interpreter with ``arguments`` that contains any
    of the ``--version``, ``-h`` or ``--help`` options, the Python interpreter will be terminated.

    :param user_arguments: The command line arguments to be parsed.
    :type user_arguments: List[str]
    :param default_log_name: The default log file name if not given by the arguments
    :type default_log_name: str
    :return: The names of the command line arguments and their validated values.
    :rtype: Namespace
    """
    arguments = user_arguments
    parser = argparse.ArgumentParser(
        description='Archive the output netCDF files in MASS.',
        formatter_class=argparse.ArgumentDefaultsHelpFormatter)
    parser.add_argument(
        'request', help=(
            'The full path to the configuration file containing the information from '
            'the request.'))
    help_msg = ('The full path to the file containing the MIP requested '
                'variables that have passed quality control and approved for '
                'archiving. The variables are listed in the form '
                '"<mip_table_id>/<mip_requested_variable_name>", one per '
                'line.')
    parser.add_argument('-m', '--mip_approved_variables_path', default='', help=help_msg)
    help_msg = ('Specify the stream from which to archive. If not specified, '
                'data from all streams present will be archived.')
    parser.add_argument('--stream', help=help_msg)

    # Only for functional tests:
    parser.add_argument(
        '-l', '--log_name', default=default_log_name, help=(
            'The name of the log file. The log file will be written to the '
            'current working directory unless the full path is provided. Set '
            'the value to an empty string to only send messages to the screen '
            'XXi.e., do not create a log file.XX'))
    args = parser.parse_args(arguments)
    return args


def x_parse_args_store__mutmut_80(user_arguments: List[str], default_log_name: str) -> Namespace:
    """
    Return the names of the command line arguments for ``cdds_store`` and their validated values.

    If this function is called from the Python interpreter with ``arguments`` that contains any
    of the ``--version``, ``-h`` or ``--help`` options, the Python interpreter will be terminated.

    :param user_arguments: The command line arguments to be parsed.
    :type user_arguments: List[str]
    :param default_log_name: The default log file name if not given by the arguments
    :type default_log_name: str
    :return: The names of the command line arguments and their validated values.
    :rtype: Namespace
    """
    arguments = user_arguments
    parser = argparse.ArgumentParser(
        description='Archive the output netCDF files in MASS.',
        formatter_class=argparse.ArgumentDefaultsHelpFormatter)
    parser.add_argument(
        'request', help=(
            'The full path to the configuration file containing the information from '
            'the request.'))
    help_msg = ('The full path to the file containing the MIP requested '
                'variables that have passed quality control and approved for '
                'archiving. The variables are listed in the form '
                '"<mip_table_id>/<mip_requested_variable_name>", one per '
                'line.')
    parser.add_argument('-m', '--mip_approved_variables_path', default='', help=help_msg)
    help_msg = ('Specify the stream from which to archive. If not specified, '
                'data from all streams present will be archived.')
    parser.add_argument('--stream', help=help_msg)

    # Only for functional tests:
    parser.add_argument(
        '-l', '--log_name', default=default_log_name, help=(
            'The name of the log file. The log file will be written to the '
            'current working directory unless the full path is provided. Set '
            'the value to an empty string to only send messages to the screen '
            'I.E., DO NOT CREATE A LOG FILE.'))
    args = parser.parse_args(arguments)
    return args


def x_parse_args_store__mutmut_81(user_arguments: List[str], default_log_name: str) -> Namespace:
    """
    Return the names of the command line arguments for ``cdds_store`` and their validated values.

    If this function is called from the Python interpreter with ``arguments`` that contains any
    of the ``--version``, ``-h`` or ``--help`` options, the Python interpreter will be terminated.

    :param user_arguments: The command line arguments to be parsed.
    :type user_arguments: List[str]
    :param default_log_name: The default log file name if not given by the arguments
    :type default_log_name: str
    :return: The names of the command line arguments and their validated values.
    :rtype: Namespace
    """
    arguments = user_arguments
    parser = argparse.ArgumentParser(
        description='Archive the output netCDF files in MASS.',
        formatter_class=argparse.ArgumentDefaultsHelpFormatter)
    parser.add_argument(
        'request', help=(
            'The full path to the configuration file containing the information from '
            'the request.'))
    help_msg = ('The full path to the file containing the MIP requested '
                'variables that have passed quality control and approved for '
                'archiving. The variables are listed in the form '
                '"<mip_table_id>/<mip_requested_variable_name>", one per '
                'line.')
    parser.add_argument('-m', '--mip_approved_variables_path', default='', help=help_msg)
    help_msg = ('Specify the stream from which to archive. If not specified, '
                'data from all streams present will be archived.')
    parser.add_argument('--stream', help=help_msg)

    # Only for functional tests:
    parser.add_argument(
        '-l', '--log_name', default=default_log_name, help=(
            'The name of the log file. The log file will be written to the '
            'current working directory unless the full path is provided. Set '
            'the value to an empty string to only send messages to the screen '
            'i.e., do not create a log file.'))
    args = None
    return args


def x_parse_args_store__mutmut_82(user_arguments: List[str], default_log_name: str) -> Namespace:
    """
    Return the names of the command line arguments for ``cdds_store`` and their validated values.

    If this function is called from the Python interpreter with ``arguments`` that contains any
    of the ``--version``, ``-h`` or ``--help`` options, the Python interpreter will be terminated.

    :param user_arguments: The command line arguments to be parsed.
    :type user_arguments: List[str]
    :param default_log_name: The default log file name if not given by the arguments
    :type default_log_name: str
    :return: The names of the command line arguments and their validated values.
    :rtype: Namespace
    """
    arguments = user_arguments
    parser = argparse.ArgumentParser(
        description='Archive the output netCDF files in MASS.',
        formatter_class=argparse.ArgumentDefaultsHelpFormatter)
    parser.add_argument(
        'request', help=(
            'The full path to the configuration file containing the information from '
            'the request.'))
    help_msg = ('The full path to the file containing the MIP requested '
                'variables that have passed quality control and approved for '
                'archiving. The variables are listed in the form '
                '"<mip_table_id>/<mip_requested_variable_name>", one per '
                'line.')
    parser.add_argument('-m', '--mip_approved_variables_path', default='', help=help_msg)
    help_msg = ('Specify the stream from which to archive. If not specified, '
                'data from all streams present will be archived.')
    parser.add_argument('--stream', help=help_msg)

    # Only for functional tests:
    parser.add_argument(
        '-l', '--log_name', default=default_log_name, help=(
            'The name of the log file. The log file will be written to the '
            'current working directory unless the full path is provided. Set '
            'the value to an empty string to only send messages to the screen '
            'i.e., do not create a log file.'))
    args = parser.parse_args(None)
    return args

x_parse_args_store__mutmut_mutants : ClassVar[MutantDict] = {
'x_parse_args_store__mutmut_1': x_parse_args_store__mutmut_1, 
    'x_parse_args_store__mutmut_2': x_parse_args_store__mutmut_2, 
    'x_parse_args_store__mutmut_3': x_parse_args_store__mutmut_3, 
    'x_parse_args_store__mutmut_4': x_parse_args_store__mutmut_4, 
    'x_parse_args_store__mutmut_5': x_parse_args_store__mutmut_5, 
    'x_parse_args_store__mutmut_6': x_parse_args_store__mutmut_6, 
    'x_parse_args_store__mutmut_7': x_parse_args_store__mutmut_7, 
    'x_parse_args_store__mutmut_8': x_parse_args_store__mutmut_8, 
    'x_parse_args_store__mutmut_9': x_parse_args_store__mutmut_9, 
    'x_parse_args_store__mutmut_10': x_parse_args_store__mutmut_10, 
    'x_parse_args_store__mutmut_11': x_parse_args_store__mutmut_11, 
    'x_parse_args_store__mutmut_12': x_parse_args_store__mutmut_12, 
    'x_parse_args_store__mutmut_13': x_parse_args_store__mutmut_13, 
    'x_parse_args_store__mutmut_14': x_parse_args_store__mutmut_14, 
    'x_parse_args_store__mutmut_15': x_parse_args_store__mutmut_15, 
    'x_parse_args_store__mutmut_16': x_parse_args_store__mutmut_16, 
    'x_parse_args_store__mutmut_17': x_parse_args_store__mutmut_17, 
    'x_parse_args_store__mutmut_18': x_parse_args_store__mutmut_18, 
    'x_parse_args_store__mutmut_19': x_parse_args_store__mutmut_19, 
    'x_parse_args_store__mutmut_20': x_parse_args_store__mutmut_20, 
    'x_parse_args_store__mutmut_21': x_parse_args_store__mutmut_21, 
    'x_parse_args_store__mutmut_22': x_parse_args_store__mutmut_22, 
    'x_parse_args_store__mutmut_23': x_parse_args_store__mutmut_23, 
    'x_parse_args_store__mutmut_24': x_parse_args_store__mutmut_24, 
    'x_parse_args_store__mutmut_25': x_parse_args_store__mutmut_25, 
    'x_parse_args_store__mutmut_26': x_parse_args_store__mutmut_26, 
    'x_parse_args_store__mutmut_27': x_parse_args_store__mutmut_27, 
    'x_parse_args_store__mutmut_28': x_parse_args_store__mutmut_28, 
    'x_parse_args_store__mutmut_29': x_parse_args_store__mutmut_29, 
    'x_parse_args_store__mutmut_30': x_parse_args_store__mutmut_30, 
    'x_parse_args_store__mutmut_31': x_parse_args_store__mutmut_31, 
    'x_parse_args_store__mutmut_32': x_parse_args_store__mutmut_32, 
    'x_parse_args_store__mutmut_33': x_parse_args_store__mutmut_33, 
    'x_parse_args_store__mutmut_34': x_parse_args_store__mutmut_34, 
    'x_parse_args_store__mutmut_35': x_parse_args_store__mutmut_35, 
    'x_parse_args_store__mutmut_36': x_parse_args_store__mutmut_36, 
    'x_parse_args_store__mutmut_37': x_parse_args_store__mutmut_37, 
    'x_parse_args_store__mutmut_38': x_parse_args_store__mutmut_38, 
    'x_parse_args_store__mutmut_39': x_parse_args_store__mutmut_39, 
    'x_parse_args_store__mutmut_40': x_parse_args_store__mutmut_40, 
    'x_parse_args_store__mutmut_41': x_parse_args_store__mutmut_41, 
    'x_parse_args_store__mutmut_42': x_parse_args_store__mutmut_42, 
    'x_parse_args_store__mutmut_43': x_parse_args_store__mutmut_43, 
    'x_parse_args_store__mutmut_44': x_parse_args_store__mutmut_44, 
    'x_parse_args_store__mutmut_45': x_parse_args_store__mutmut_45, 
    'x_parse_args_store__mutmut_46': x_parse_args_store__mutmut_46, 
    'x_parse_args_store__mutmut_47': x_parse_args_store__mutmut_47, 
    'x_parse_args_store__mutmut_48': x_parse_args_store__mutmut_48, 
    'x_parse_args_store__mutmut_49': x_parse_args_store__mutmut_49, 
    'x_parse_args_store__mutmut_50': x_parse_args_store__mutmut_50, 
    'x_parse_args_store__mutmut_51': x_parse_args_store__mutmut_51, 
    'x_parse_args_store__mutmut_52': x_parse_args_store__mutmut_52, 
    'x_parse_args_store__mutmut_53': x_parse_args_store__mutmut_53, 
    'x_parse_args_store__mutmut_54': x_parse_args_store__mutmut_54, 
    'x_parse_args_store__mutmut_55': x_parse_args_store__mutmut_55, 
    'x_parse_args_store__mutmut_56': x_parse_args_store__mutmut_56, 
    'x_parse_args_store__mutmut_57': x_parse_args_store__mutmut_57, 
    'x_parse_args_store__mutmut_58': x_parse_args_store__mutmut_58, 
    'x_parse_args_store__mutmut_59': x_parse_args_store__mutmut_59, 
    'x_parse_args_store__mutmut_60': x_parse_args_store__mutmut_60, 
    'x_parse_args_store__mutmut_61': x_parse_args_store__mutmut_61, 
    'x_parse_args_store__mutmut_62': x_parse_args_store__mutmut_62, 
    'x_parse_args_store__mutmut_63': x_parse_args_store__mutmut_63, 
    'x_parse_args_store__mutmut_64': x_parse_args_store__mutmut_64, 
    'x_parse_args_store__mutmut_65': x_parse_args_store__mutmut_65, 
    'x_parse_args_store__mutmut_66': x_parse_args_store__mutmut_66, 
    'x_parse_args_store__mutmut_67': x_parse_args_store__mutmut_67, 
    'x_parse_args_store__mutmut_68': x_parse_args_store__mutmut_68, 
    'x_parse_args_store__mutmut_69': x_parse_args_store__mutmut_69, 
    'x_parse_args_store__mutmut_70': x_parse_args_store__mutmut_70, 
    'x_parse_args_store__mutmut_71': x_parse_args_store__mutmut_71, 
    'x_parse_args_store__mutmut_72': x_parse_args_store__mutmut_72, 
    'x_parse_args_store__mutmut_73': x_parse_args_store__mutmut_73, 
    'x_parse_args_store__mutmut_74': x_parse_args_store__mutmut_74, 
    'x_parse_args_store__mutmut_75': x_parse_args_store__mutmut_75, 
    'x_parse_args_store__mutmut_76': x_parse_args_store__mutmut_76, 
    'x_parse_args_store__mutmut_77': x_parse_args_store__mutmut_77, 
    'x_parse_args_store__mutmut_78': x_parse_args_store__mutmut_78, 
    'x_parse_args_store__mutmut_79': x_parse_args_store__mutmut_79, 
    'x_parse_args_store__mutmut_80': x_parse_args_store__mutmut_80, 
    'x_parse_args_store__mutmut_81': x_parse_args_store__mutmut_81, 
    'x_parse_args_store__mutmut_82': x_parse_args_store__mutmut_82
}

def parse_args_store(*args, **kwargs):
    result = _mutmut_trampoline(x_parse_args_store__mutmut_orig, x_parse_args_store__mutmut_mutants, args, kwargs)
    return result 

parse_args_store.__signature__ = _mutmut_signature(x_parse_args_store__mutmut_orig)
x_parse_args_store__mutmut_orig.__name__ = 'x_parse_args_store'
