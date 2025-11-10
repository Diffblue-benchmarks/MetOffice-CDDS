# (C) British Crown Copyright 2019-2025, Met Office.
# Please see LICENSE.md for license details.
"""
Code to set up a batch script to run CDDS store on SPICE.
"""
import os
import sys

from cdds.archive.constants import (
    SPICE_STORE_MEMORY, SPICE_STORE_QUEUE,
    SPICE_STORE_SCRIPT_NAME, SPICE_STORE_WALLTIME, STORE_COMMAND)
from cdds.common.request.request import Request
from cdds.common.plugins.plugins import PluginStore
from cdds.common.cdds_files.cdds_directories import log_directory
from cdds.common.spice import submit_spice_job_script, write_spice_job_script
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


def x_run_store_spice_job__mutmut_orig(request: Request) -> None:
    """
    Run script to store output netCDF files for this package in MASS on SPICE via a batch job.

    :param request: Request configuration contains all necessary information to store netCDF files
    :type request: Request
    """
    plugin = PluginStore.instance().get_plugin()
    proc_directory = plugin.proc_directory(request)
    job_script_filename = SPICE_STORE_SCRIPT_NAME
    component_directory = os.path.join(proc_directory, 'archive')
    job_script_path = os.path.join(component_directory, job_script_filename)
    pass_through_args = ' '.join(sys.argv[1:])
    cmd_str = STORE_COMMAND.format(args=pass_through_args)

    substitutions = {
        'log_directory': log_directory(request, 'archive'),
        'component': 'transfer',
        'wall_time': SPICE_STORE_WALLTIME,
        'queue': SPICE_STORE_QUEUE,
        'memory': SPICE_STORE_MEMORY,
        'env_setup': os.environ['CDDS_ENV_COMMAND'],
        'command': cmd_str,
    }
    write_spice_job_script(job_script_path, substitutions)
    submit_spice_job_script(job_script_path)


def x_run_store_spice_job__mutmut_1(request: Request) -> None:
    """
    Run script to store output netCDF files for this package in MASS on SPICE via a batch job.

    :param request: Request configuration contains all necessary information to store netCDF files
    :type request: Request
    """
    plugin = None
    proc_directory = plugin.proc_directory(request)
    job_script_filename = SPICE_STORE_SCRIPT_NAME
    component_directory = os.path.join(proc_directory, 'archive')
    job_script_path = os.path.join(component_directory, job_script_filename)
    pass_through_args = ' '.join(sys.argv[1:])
    cmd_str = STORE_COMMAND.format(args=pass_through_args)

    substitutions = {
        'log_directory': log_directory(request, 'archive'),
        'component': 'transfer',
        'wall_time': SPICE_STORE_WALLTIME,
        'queue': SPICE_STORE_QUEUE,
        'memory': SPICE_STORE_MEMORY,
        'env_setup': os.environ['CDDS_ENV_COMMAND'],
        'command': cmd_str,
    }
    write_spice_job_script(job_script_path, substitutions)
    submit_spice_job_script(job_script_path)


def x_run_store_spice_job__mutmut_2(request: Request) -> None:
    """
    Run script to store output netCDF files for this package in MASS on SPICE via a batch job.

    :param request: Request configuration contains all necessary information to store netCDF files
    :type request: Request
    """
    plugin = PluginStore.instance().get_plugin()
    proc_directory = None
    job_script_filename = SPICE_STORE_SCRIPT_NAME
    component_directory = os.path.join(proc_directory, 'archive')
    job_script_path = os.path.join(component_directory, job_script_filename)
    pass_through_args = ' '.join(sys.argv[1:])
    cmd_str = STORE_COMMAND.format(args=pass_through_args)

    substitutions = {
        'log_directory': log_directory(request, 'archive'),
        'component': 'transfer',
        'wall_time': SPICE_STORE_WALLTIME,
        'queue': SPICE_STORE_QUEUE,
        'memory': SPICE_STORE_MEMORY,
        'env_setup': os.environ['CDDS_ENV_COMMAND'],
        'command': cmd_str,
    }
    write_spice_job_script(job_script_path, substitutions)
    submit_spice_job_script(job_script_path)


def x_run_store_spice_job__mutmut_3(request: Request) -> None:
    """
    Run script to store output netCDF files for this package in MASS on SPICE via a batch job.

    :param request: Request configuration contains all necessary information to store netCDF files
    :type request: Request
    """
    plugin = PluginStore.instance().get_plugin()
    proc_directory = plugin.proc_directory(None)
    job_script_filename = SPICE_STORE_SCRIPT_NAME
    component_directory = os.path.join(proc_directory, 'archive')
    job_script_path = os.path.join(component_directory, job_script_filename)
    pass_through_args = ' '.join(sys.argv[1:])
    cmd_str = STORE_COMMAND.format(args=pass_through_args)

    substitutions = {
        'log_directory': log_directory(request, 'archive'),
        'component': 'transfer',
        'wall_time': SPICE_STORE_WALLTIME,
        'queue': SPICE_STORE_QUEUE,
        'memory': SPICE_STORE_MEMORY,
        'env_setup': os.environ['CDDS_ENV_COMMAND'],
        'command': cmd_str,
    }
    write_spice_job_script(job_script_path, substitutions)
    submit_spice_job_script(job_script_path)


def x_run_store_spice_job__mutmut_4(request: Request) -> None:
    """
    Run script to store output netCDF files for this package in MASS on SPICE via a batch job.

    :param request: Request configuration contains all necessary information to store netCDF files
    :type request: Request
    """
    plugin = PluginStore.instance().get_plugin()
    proc_directory = plugin.proc_directory(request)
    job_script_filename = None
    component_directory = os.path.join(proc_directory, 'archive')
    job_script_path = os.path.join(component_directory, job_script_filename)
    pass_through_args = ' '.join(sys.argv[1:])
    cmd_str = STORE_COMMAND.format(args=pass_through_args)

    substitutions = {
        'log_directory': log_directory(request, 'archive'),
        'component': 'transfer',
        'wall_time': SPICE_STORE_WALLTIME,
        'queue': SPICE_STORE_QUEUE,
        'memory': SPICE_STORE_MEMORY,
        'env_setup': os.environ['CDDS_ENV_COMMAND'],
        'command': cmd_str,
    }
    write_spice_job_script(job_script_path, substitutions)
    submit_spice_job_script(job_script_path)


def x_run_store_spice_job__mutmut_5(request: Request) -> None:
    """
    Run script to store output netCDF files for this package in MASS on SPICE via a batch job.

    :param request: Request configuration contains all necessary information to store netCDF files
    :type request: Request
    """
    plugin = PluginStore.instance().get_plugin()
    proc_directory = plugin.proc_directory(request)
    job_script_filename = SPICE_STORE_SCRIPT_NAME
    component_directory = None
    job_script_path = os.path.join(component_directory, job_script_filename)
    pass_through_args = ' '.join(sys.argv[1:])
    cmd_str = STORE_COMMAND.format(args=pass_through_args)

    substitutions = {
        'log_directory': log_directory(request, 'archive'),
        'component': 'transfer',
        'wall_time': SPICE_STORE_WALLTIME,
        'queue': SPICE_STORE_QUEUE,
        'memory': SPICE_STORE_MEMORY,
        'env_setup': os.environ['CDDS_ENV_COMMAND'],
        'command': cmd_str,
    }
    write_spice_job_script(job_script_path, substitutions)
    submit_spice_job_script(job_script_path)


def x_run_store_spice_job__mutmut_6(request: Request) -> None:
    """
    Run script to store output netCDF files for this package in MASS on SPICE via a batch job.

    :param request: Request configuration contains all necessary information to store netCDF files
    :type request: Request
    """
    plugin = PluginStore.instance().get_plugin()
    proc_directory = plugin.proc_directory(request)
    job_script_filename = SPICE_STORE_SCRIPT_NAME
    component_directory = os.path.join(None, 'archive')
    job_script_path = os.path.join(component_directory, job_script_filename)
    pass_through_args = ' '.join(sys.argv[1:])
    cmd_str = STORE_COMMAND.format(args=pass_through_args)

    substitutions = {
        'log_directory': log_directory(request, 'archive'),
        'component': 'transfer',
        'wall_time': SPICE_STORE_WALLTIME,
        'queue': SPICE_STORE_QUEUE,
        'memory': SPICE_STORE_MEMORY,
        'env_setup': os.environ['CDDS_ENV_COMMAND'],
        'command': cmd_str,
    }
    write_spice_job_script(job_script_path, substitutions)
    submit_spice_job_script(job_script_path)


def x_run_store_spice_job__mutmut_7(request: Request) -> None:
    """
    Run script to store output netCDF files for this package in MASS on SPICE via a batch job.

    :param request: Request configuration contains all necessary information to store netCDF files
    :type request: Request
    """
    plugin = PluginStore.instance().get_plugin()
    proc_directory = plugin.proc_directory(request)
    job_script_filename = SPICE_STORE_SCRIPT_NAME
    component_directory = os.path.join(proc_directory, None)
    job_script_path = os.path.join(component_directory, job_script_filename)
    pass_through_args = ' '.join(sys.argv[1:])
    cmd_str = STORE_COMMAND.format(args=pass_through_args)

    substitutions = {
        'log_directory': log_directory(request, 'archive'),
        'component': 'transfer',
        'wall_time': SPICE_STORE_WALLTIME,
        'queue': SPICE_STORE_QUEUE,
        'memory': SPICE_STORE_MEMORY,
        'env_setup': os.environ['CDDS_ENV_COMMAND'],
        'command': cmd_str,
    }
    write_spice_job_script(job_script_path, substitutions)
    submit_spice_job_script(job_script_path)


def x_run_store_spice_job__mutmut_8(request: Request) -> None:
    """
    Run script to store output netCDF files for this package in MASS on SPICE via a batch job.

    :param request: Request configuration contains all necessary information to store netCDF files
    :type request: Request
    """
    plugin = PluginStore.instance().get_plugin()
    proc_directory = plugin.proc_directory(request)
    job_script_filename = SPICE_STORE_SCRIPT_NAME
    component_directory = os.path.join('archive')
    job_script_path = os.path.join(component_directory, job_script_filename)
    pass_through_args = ' '.join(sys.argv[1:])
    cmd_str = STORE_COMMAND.format(args=pass_through_args)

    substitutions = {
        'log_directory': log_directory(request, 'archive'),
        'component': 'transfer',
        'wall_time': SPICE_STORE_WALLTIME,
        'queue': SPICE_STORE_QUEUE,
        'memory': SPICE_STORE_MEMORY,
        'env_setup': os.environ['CDDS_ENV_COMMAND'],
        'command': cmd_str,
    }
    write_spice_job_script(job_script_path, substitutions)
    submit_spice_job_script(job_script_path)


def x_run_store_spice_job__mutmut_9(request: Request) -> None:
    """
    Run script to store output netCDF files for this package in MASS on SPICE via a batch job.

    :param request: Request configuration contains all necessary information to store netCDF files
    :type request: Request
    """
    plugin = PluginStore.instance().get_plugin()
    proc_directory = plugin.proc_directory(request)
    job_script_filename = SPICE_STORE_SCRIPT_NAME
    component_directory = os.path.join(proc_directory, )
    job_script_path = os.path.join(component_directory, job_script_filename)
    pass_through_args = ' '.join(sys.argv[1:])
    cmd_str = STORE_COMMAND.format(args=pass_through_args)

    substitutions = {
        'log_directory': log_directory(request, 'archive'),
        'component': 'transfer',
        'wall_time': SPICE_STORE_WALLTIME,
        'queue': SPICE_STORE_QUEUE,
        'memory': SPICE_STORE_MEMORY,
        'env_setup': os.environ['CDDS_ENV_COMMAND'],
        'command': cmd_str,
    }
    write_spice_job_script(job_script_path, substitutions)
    submit_spice_job_script(job_script_path)


def x_run_store_spice_job__mutmut_10(request: Request) -> None:
    """
    Run script to store output netCDF files for this package in MASS on SPICE via a batch job.

    :param request: Request configuration contains all necessary information to store netCDF files
    :type request: Request
    """
    plugin = PluginStore.instance().get_plugin()
    proc_directory = plugin.proc_directory(request)
    job_script_filename = SPICE_STORE_SCRIPT_NAME
    component_directory = os.path.join(proc_directory, 'XXarchiveXX')
    job_script_path = os.path.join(component_directory, job_script_filename)
    pass_through_args = ' '.join(sys.argv[1:])
    cmd_str = STORE_COMMAND.format(args=pass_through_args)

    substitutions = {
        'log_directory': log_directory(request, 'archive'),
        'component': 'transfer',
        'wall_time': SPICE_STORE_WALLTIME,
        'queue': SPICE_STORE_QUEUE,
        'memory': SPICE_STORE_MEMORY,
        'env_setup': os.environ['CDDS_ENV_COMMAND'],
        'command': cmd_str,
    }
    write_spice_job_script(job_script_path, substitutions)
    submit_spice_job_script(job_script_path)


def x_run_store_spice_job__mutmut_11(request: Request) -> None:
    """
    Run script to store output netCDF files for this package in MASS on SPICE via a batch job.

    :param request: Request configuration contains all necessary information to store netCDF files
    :type request: Request
    """
    plugin = PluginStore.instance().get_plugin()
    proc_directory = plugin.proc_directory(request)
    job_script_filename = SPICE_STORE_SCRIPT_NAME
    component_directory = os.path.join(proc_directory, 'ARCHIVE')
    job_script_path = os.path.join(component_directory, job_script_filename)
    pass_through_args = ' '.join(sys.argv[1:])
    cmd_str = STORE_COMMAND.format(args=pass_through_args)

    substitutions = {
        'log_directory': log_directory(request, 'archive'),
        'component': 'transfer',
        'wall_time': SPICE_STORE_WALLTIME,
        'queue': SPICE_STORE_QUEUE,
        'memory': SPICE_STORE_MEMORY,
        'env_setup': os.environ['CDDS_ENV_COMMAND'],
        'command': cmd_str,
    }
    write_spice_job_script(job_script_path, substitutions)
    submit_spice_job_script(job_script_path)


def x_run_store_spice_job__mutmut_12(request: Request) -> None:
    """
    Run script to store output netCDF files for this package in MASS on SPICE via a batch job.

    :param request: Request configuration contains all necessary information to store netCDF files
    :type request: Request
    """
    plugin = PluginStore.instance().get_plugin()
    proc_directory = plugin.proc_directory(request)
    job_script_filename = SPICE_STORE_SCRIPT_NAME
    component_directory = os.path.join(proc_directory, 'archive')
    job_script_path = None
    pass_through_args = ' '.join(sys.argv[1:])
    cmd_str = STORE_COMMAND.format(args=pass_through_args)

    substitutions = {
        'log_directory': log_directory(request, 'archive'),
        'component': 'transfer',
        'wall_time': SPICE_STORE_WALLTIME,
        'queue': SPICE_STORE_QUEUE,
        'memory': SPICE_STORE_MEMORY,
        'env_setup': os.environ['CDDS_ENV_COMMAND'],
        'command': cmd_str,
    }
    write_spice_job_script(job_script_path, substitutions)
    submit_spice_job_script(job_script_path)


def x_run_store_spice_job__mutmut_13(request: Request) -> None:
    """
    Run script to store output netCDF files for this package in MASS on SPICE via a batch job.

    :param request: Request configuration contains all necessary information to store netCDF files
    :type request: Request
    """
    plugin = PluginStore.instance().get_plugin()
    proc_directory = plugin.proc_directory(request)
    job_script_filename = SPICE_STORE_SCRIPT_NAME
    component_directory = os.path.join(proc_directory, 'archive')
    job_script_path = os.path.join(None, job_script_filename)
    pass_through_args = ' '.join(sys.argv[1:])
    cmd_str = STORE_COMMAND.format(args=pass_through_args)

    substitutions = {
        'log_directory': log_directory(request, 'archive'),
        'component': 'transfer',
        'wall_time': SPICE_STORE_WALLTIME,
        'queue': SPICE_STORE_QUEUE,
        'memory': SPICE_STORE_MEMORY,
        'env_setup': os.environ['CDDS_ENV_COMMAND'],
        'command': cmd_str,
    }
    write_spice_job_script(job_script_path, substitutions)
    submit_spice_job_script(job_script_path)


def x_run_store_spice_job__mutmut_14(request: Request) -> None:
    """
    Run script to store output netCDF files for this package in MASS on SPICE via a batch job.

    :param request: Request configuration contains all necessary information to store netCDF files
    :type request: Request
    """
    plugin = PluginStore.instance().get_plugin()
    proc_directory = plugin.proc_directory(request)
    job_script_filename = SPICE_STORE_SCRIPT_NAME
    component_directory = os.path.join(proc_directory, 'archive')
    job_script_path = os.path.join(component_directory, None)
    pass_through_args = ' '.join(sys.argv[1:])
    cmd_str = STORE_COMMAND.format(args=pass_through_args)

    substitutions = {
        'log_directory': log_directory(request, 'archive'),
        'component': 'transfer',
        'wall_time': SPICE_STORE_WALLTIME,
        'queue': SPICE_STORE_QUEUE,
        'memory': SPICE_STORE_MEMORY,
        'env_setup': os.environ['CDDS_ENV_COMMAND'],
        'command': cmd_str,
    }
    write_spice_job_script(job_script_path, substitutions)
    submit_spice_job_script(job_script_path)


def x_run_store_spice_job__mutmut_15(request: Request) -> None:
    """
    Run script to store output netCDF files for this package in MASS on SPICE via a batch job.

    :param request: Request configuration contains all necessary information to store netCDF files
    :type request: Request
    """
    plugin = PluginStore.instance().get_plugin()
    proc_directory = plugin.proc_directory(request)
    job_script_filename = SPICE_STORE_SCRIPT_NAME
    component_directory = os.path.join(proc_directory, 'archive')
    job_script_path = os.path.join(job_script_filename)
    pass_through_args = ' '.join(sys.argv[1:])
    cmd_str = STORE_COMMAND.format(args=pass_through_args)

    substitutions = {
        'log_directory': log_directory(request, 'archive'),
        'component': 'transfer',
        'wall_time': SPICE_STORE_WALLTIME,
        'queue': SPICE_STORE_QUEUE,
        'memory': SPICE_STORE_MEMORY,
        'env_setup': os.environ['CDDS_ENV_COMMAND'],
        'command': cmd_str,
    }
    write_spice_job_script(job_script_path, substitutions)
    submit_spice_job_script(job_script_path)


def x_run_store_spice_job__mutmut_16(request: Request) -> None:
    """
    Run script to store output netCDF files for this package in MASS on SPICE via a batch job.

    :param request: Request configuration contains all necessary information to store netCDF files
    :type request: Request
    """
    plugin = PluginStore.instance().get_plugin()
    proc_directory = plugin.proc_directory(request)
    job_script_filename = SPICE_STORE_SCRIPT_NAME
    component_directory = os.path.join(proc_directory, 'archive')
    job_script_path = os.path.join(component_directory, )
    pass_through_args = ' '.join(sys.argv[1:])
    cmd_str = STORE_COMMAND.format(args=pass_through_args)

    substitutions = {
        'log_directory': log_directory(request, 'archive'),
        'component': 'transfer',
        'wall_time': SPICE_STORE_WALLTIME,
        'queue': SPICE_STORE_QUEUE,
        'memory': SPICE_STORE_MEMORY,
        'env_setup': os.environ['CDDS_ENV_COMMAND'],
        'command': cmd_str,
    }
    write_spice_job_script(job_script_path, substitutions)
    submit_spice_job_script(job_script_path)


def x_run_store_spice_job__mutmut_17(request: Request) -> None:
    """
    Run script to store output netCDF files for this package in MASS on SPICE via a batch job.

    :param request: Request configuration contains all necessary information to store netCDF files
    :type request: Request
    """
    plugin = PluginStore.instance().get_plugin()
    proc_directory = plugin.proc_directory(request)
    job_script_filename = SPICE_STORE_SCRIPT_NAME
    component_directory = os.path.join(proc_directory, 'archive')
    job_script_path = os.path.join(component_directory, job_script_filename)
    pass_through_args = None
    cmd_str = STORE_COMMAND.format(args=pass_through_args)

    substitutions = {
        'log_directory': log_directory(request, 'archive'),
        'component': 'transfer',
        'wall_time': SPICE_STORE_WALLTIME,
        'queue': SPICE_STORE_QUEUE,
        'memory': SPICE_STORE_MEMORY,
        'env_setup': os.environ['CDDS_ENV_COMMAND'],
        'command': cmd_str,
    }
    write_spice_job_script(job_script_path, substitutions)
    submit_spice_job_script(job_script_path)


def x_run_store_spice_job__mutmut_18(request: Request) -> None:
    """
    Run script to store output netCDF files for this package in MASS on SPICE via a batch job.

    :param request: Request configuration contains all necessary information to store netCDF files
    :type request: Request
    """
    plugin = PluginStore.instance().get_plugin()
    proc_directory = plugin.proc_directory(request)
    job_script_filename = SPICE_STORE_SCRIPT_NAME
    component_directory = os.path.join(proc_directory, 'archive')
    job_script_path = os.path.join(component_directory, job_script_filename)
    pass_through_args = ' '.join(None)
    cmd_str = STORE_COMMAND.format(args=pass_through_args)

    substitutions = {
        'log_directory': log_directory(request, 'archive'),
        'component': 'transfer',
        'wall_time': SPICE_STORE_WALLTIME,
        'queue': SPICE_STORE_QUEUE,
        'memory': SPICE_STORE_MEMORY,
        'env_setup': os.environ['CDDS_ENV_COMMAND'],
        'command': cmd_str,
    }
    write_spice_job_script(job_script_path, substitutions)
    submit_spice_job_script(job_script_path)


def x_run_store_spice_job__mutmut_19(request: Request) -> None:
    """
    Run script to store output netCDF files for this package in MASS on SPICE via a batch job.

    :param request: Request configuration contains all necessary information to store netCDF files
    :type request: Request
    """
    plugin = PluginStore.instance().get_plugin()
    proc_directory = plugin.proc_directory(request)
    job_script_filename = SPICE_STORE_SCRIPT_NAME
    component_directory = os.path.join(proc_directory, 'archive')
    job_script_path = os.path.join(component_directory, job_script_filename)
    pass_through_args = 'XX XX'.join(sys.argv[1:])
    cmd_str = STORE_COMMAND.format(args=pass_through_args)

    substitutions = {
        'log_directory': log_directory(request, 'archive'),
        'component': 'transfer',
        'wall_time': SPICE_STORE_WALLTIME,
        'queue': SPICE_STORE_QUEUE,
        'memory': SPICE_STORE_MEMORY,
        'env_setup': os.environ['CDDS_ENV_COMMAND'],
        'command': cmd_str,
    }
    write_spice_job_script(job_script_path, substitutions)
    submit_spice_job_script(job_script_path)


def x_run_store_spice_job__mutmut_20(request: Request) -> None:
    """
    Run script to store output netCDF files for this package in MASS on SPICE via a batch job.

    :param request: Request configuration contains all necessary information to store netCDF files
    :type request: Request
    """
    plugin = PluginStore.instance().get_plugin()
    proc_directory = plugin.proc_directory(request)
    job_script_filename = SPICE_STORE_SCRIPT_NAME
    component_directory = os.path.join(proc_directory, 'archive')
    job_script_path = os.path.join(component_directory, job_script_filename)
    pass_through_args = ' '.join(sys.argv[2:])
    cmd_str = STORE_COMMAND.format(args=pass_through_args)

    substitutions = {
        'log_directory': log_directory(request, 'archive'),
        'component': 'transfer',
        'wall_time': SPICE_STORE_WALLTIME,
        'queue': SPICE_STORE_QUEUE,
        'memory': SPICE_STORE_MEMORY,
        'env_setup': os.environ['CDDS_ENV_COMMAND'],
        'command': cmd_str,
    }
    write_spice_job_script(job_script_path, substitutions)
    submit_spice_job_script(job_script_path)


def x_run_store_spice_job__mutmut_21(request: Request) -> None:
    """
    Run script to store output netCDF files for this package in MASS on SPICE via a batch job.

    :param request: Request configuration contains all necessary information to store netCDF files
    :type request: Request
    """
    plugin = PluginStore.instance().get_plugin()
    proc_directory = plugin.proc_directory(request)
    job_script_filename = SPICE_STORE_SCRIPT_NAME
    component_directory = os.path.join(proc_directory, 'archive')
    job_script_path = os.path.join(component_directory, job_script_filename)
    pass_through_args = ' '.join(sys.argv[1:])
    cmd_str = None

    substitutions = {
        'log_directory': log_directory(request, 'archive'),
        'component': 'transfer',
        'wall_time': SPICE_STORE_WALLTIME,
        'queue': SPICE_STORE_QUEUE,
        'memory': SPICE_STORE_MEMORY,
        'env_setup': os.environ['CDDS_ENV_COMMAND'],
        'command': cmd_str,
    }
    write_spice_job_script(job_script_path, substitutions)
    submit_spice_job_script(job_script_path)


def x_run_store_spice_job__mutmut_22(request: Request) -> None:
    """
    Run script to store output netCDF files for this package in MASS on SPICE via a batch job.

    :param request: Request configuration contains all necessary information to store netCDF files
    :type request: Request
    """
    plugin = PluginStore.instance().get_plugin()
    proc_directory = plugin.proc_directory(request)
    job_script_filename = SPICE_STORE_SCRIPT_NAME
    component_directory = os.path.join(proc_directory, 'archive')
    job_script_path = os.path.join(component_directory, job_script_filename)
    pass_through_args = ' '.join(sys.argv[1:])
    cmd_str = STORE_COMMAND.format(args=None)

    substitutions = {
        'log_directory': log_directory(request, 'archive'),
        'component': 'transfer',
        'wall_time': SPICE_STORE_WALLTIME,
        'queue': SPICE_STORE_QUEUE,
        'memory': SPICE_STORE_MEMORY,
        'env_setup': os.environ['CDDS_ENV_COMMAND'],
        'command': cmd_str,
    }
    write_spice_job_script(job_script_path, substitutions)
    submit_spice_job_script(job_script_path)


def x_run_store_spice_job__mutmut_23(request: Request) -> None:
    """
    Run script to store output netCDF files for this package in MASS on SPICE via a batch job.

    :param request: Request configuration contains all necessary information to store netCDF files
    :type request: Request
    """
    plugin = PluginStore.instance().get_plugin()
    proc_directory = plugin.proc_directory(request)
    job_script_filename = SPICE_STORE_SCRIPT_NAME
    component_directory = os.path.join(proc_directory, 'archive')
    job_script_path = os.path.join(component_directory, job_script_filename)
    pass_through_args = ' '.join(sys.argv[1:])
    cmd_str = STORE_COMMAND.format(args=pass_through_args)

    substitutions = None
    write_spice_job_script(job_script_path, substitutions)
    submit_spice_job_script(job_script_path)


def x_run_store_spice_job__mutmut_24(request: Request) -> None:
    """
    Run script to store output netCDF files for this package in MASS on SPICE via a batch job.

    :param request: Request configuration contains all necessary information to store netCDF files
    :type request: Request
    """
    plugin = PluginStore.instance().get_plugin()
    proc_directory = plugin.proc_directory(request)
    job_script_filename = SPICE_STORE_SCRIPT_NAME
    component_directory = os.path.join(proc_directory, 'archive')
    job_script_path = os.path.join(component_directory, job_script_filename)
    pass_through_args = ' '.join(sys.argv[1:])
    cmd_str = STORE_COMMAND.format(args=pass_through_args)

    substitutions = {
        'XXlog_directoryXX': log_directory(request, 'archive'),
        'component': 'transfer',
        'wall_time': SPICE_STORE_WALLTIME,
        'queue': SPICE_STORE_QUEUE,
        'memory': SPICE_STORE_MEMORY,
        'env_setup': os.environ['CDDS_ENV_COMMAND'],
        'command': cmd_str,
    }
    write_spice_job_script(job_script_path, substitutions)
    submit_spice_job_script(job_script_path)


def x_run_store_spice_job__mutmut_25(request: Request) -> None:
    """
    Run script to store output netCDF files for this package in MASS on SPICE via a batch job.

    :param request: Request configuration contains all necessary information to store netCDF files
    :type request: Request
    """
    plugin = PluginStore.instance().get_plugin()
    proc_directory = plugin.proc_directory(request)
    job_script_filename = SPICE_STORE_SCRIPT_NAME
    component_directory = os.path.join(proc_directory, 'archive')
    job_script_path = os.path.join(component_directory, job_script_filename)
    pass_through_args = ' '.join(sys.argv[1:])
    cmd_str = STORE_COMMAND.format(args=pass_through_args)

    substitutions = {
        'LOG_DIRECTORY': log_directory(request, 'archive'),
        'component': 'transfer',
        'wall_time': SPICE_STORE_WALLTIME,
        'queue': SPICE_STORE_QUEUE,
        'memory': SPICE_STORE_MEMORY,
        'env_setup': os.environ['CDDS_ENV_COMMAND'],
        'command': cmd_str,
    }
    write_spice_job_script(job_script_path, substitutions)
    submit_spice_job_script(job_script_path)


def x_run_store_spice_job__mutmut_26(request: Request) -> None:
    """
    Run script to store output netCDF files for this package in MASS on SPICE via a batch job.

    :param request: Request configuration contains all necessary information to store netCDF files
    :type request: Request
    """
    plugin = PluginStore.instance().get_plugin()
    proc_directory = plugin.proc_directory(request)
    job_script_filename = SPICE_STORE_SCRIPT_NAME
    component_directory = os.path.join(proc_directory, 'archive')
    job_script_path = os.path.join(component_directory, job_script_filename)
    pass_through_args = ' '.join(sys.argv[1:])
    cmd_str = STORE_COMMAND.format(args=pass_through_args)

    substitutions = {
        'log_directory': log_directory(None, 'archive'),
        'component': 'transfer',
        'wall_time': SPICE_STORE_WALLTIME,
        'queue': SPICE_STORE_QUEUE,
        'memory': SPICE_STORE_MEMORY,
        'env_setup': os.environ['CDDS_ENV_COMMAND'],
        'command': cmd_str,
    }
    write_spice_job_script(job_script_path, substitutions)
    submit_spice_job_script(job_script_path)


def x_run_store_spice_job__mutmut_27(request: Request) -> None:
    """
    Run script to store output netCDF files for this package in MASS on SPICE via a batch job.

    :param request: Request configuration contains all necessary information to store netCDF files
    :type request: Request
    """
    plugin = PluginStore.instance().get_plugin()
    proc_directory = plugin.proc_directory(request)
    job_script_filename = SPICE_STORE_SCRIPT_NAME
    component_directory = os.path.join(proc_directory, 'archive')
    job_script_path = os.path.join(component_directory, job_script_filename)
    pass_through_args = ' '.join(sys.argv[1:])
    cmd_str = STORE_COMMAND.format(args=pass_through_args)

    substitutions = {
        'log_directory': log_directory(request, None),
        'component': 'transfer',
        'wall_time': SPICE_STORE_WALLTIME,
        'queue': SPICE_STORE_QUEUE,
        'memory': SPICE_STORE_MEMORY,
        'env_setup': os.environ['CDDS_ENV_COMMAND'],
        'command': cmd_str,
    }
    write_spice_job_script(job_script_path, substitutions)
    submit_spice_job_script(job_script_path)


def x_run_store_spice_job__mutmut_28(request: Request) -> None:
    """
    Run script to store output netCDF files for this package in MASS on SPICE via a batch job.

    :param request: Request configuration contains all necessary information to store netCDF files
    :type request: Request
    """
    plugin = PluginStore.instance().get_plugin()
    proc_directory = plugin.proc_directory(request)
    job_script_filename = SPICE_STORE_SCRIPT_NAME
    component_directory = os.path.join(proc_directory, 'archive')
    job_script_path = os.path.join(component_directory, job_script_filename)
    pass_through_args = ' '.join(sys.argv[1:])
    cmd_str = STORE_COMMAND.format(args=pass_through_args)

    substitutions = {
        'log_directory': log_directory('archive'),
        'component': 'transfer',
        'wall_time': SPICE_STORE_WALLTIME,
        'queue': SPICE_STORE_QUEUE,
        'memory': SPICE_STORE_MEMORY,
        'env_setup': os.environ['CDDS_ENV_COMMAND'],
        'command': cmd_str,
    }
    write_spice_job_script(job_script_path, substitutions)
    submit_spice_job_script(job_script_path)


def x_run_store_spice_job__mutmut_29(request: Request) -> None:
    """
    Run script to store output netCDF files for this package in MASS on SPICE via a batch job.

    :param request: Request configuration contains all necessary information to store netCDF files
    :type request: Request
    """
    plugin = PluginStore.instance().get_plugin()
    proc_directory = plugin.proc_directory(request)
    job_script_filename = SPICE_STORE_SCRIPT_NAME
    component_directory = os.path.join(proc_directory, 'archive')
    job_script_path = os.path.join(component_directory, job_script_filename)
    pass_through_args = ' '.join(sys.argv[1:])
    cmd_str = STORE_COMMAND.format(args=pass_through_args)

    substitutions = {
        'log_directory': log_directory(request, ),
        'component': 'transfer',
        'wall_time': SPICE_STORE_WALLTIME,
        'queue': SPICE_STORE_QUEUE,
        'memory': SPICE_STORE_MEMORY,
        'env_setup': os.environ['CDDS_ENV_COMMAND'],
        'command': cmd_str,
    }
    write_spice_job_script(job_script_path, substitutions)
    submit_spice_job_script(job_script_path)


def x_run_store_spice_job__mutmut_30(request: Request) -> None:
    """
    Run script to store output netCDF files for this package in MASS on SPICE via a batch job.

    :param request: Request configuration contains all necessary information to store netCDF files
    :type request: Request
    """
    plugin = PluginStore.instance().get_plugin()
    proc_directory = plugin.proc_directory(request)
    job_script_filename = SPICE_STORE_SCRIPT_NAME
    component_directory = os.path.join(proc_directory, 'archive')
    job_script_path = os.path.join(component_directory, job_script_filename)
    pass_through_args = ' '.join(sys.argv[1:])
    cmd_str = STORE_COMMAND.format(args=pass_through_args)

    substitutions = {
        'log_directory': log_directory(request, 'XXarchiveXX'),
        'component': 'transfer',
        'wall_time': SPICE_STORE_WALLTIME,
        'queue': SPICE_STORE_QUEUE,
        'memory': SPICE_STORE_MEMORY,
        'env_setup': os.environ['CDDS_ENV_COMMAND'],
        'command': cmd_str,
    }
    write_spice_job_script(job_script_path, substitutions)
    submit_spice_job_script(job_script_path)


def x_run_store_spice_job__mutmut_31(request: Request) -> None:
    """
    Run script to store output netCDF files for this package in MASS on SPICE via a batch job.

    :param request: Request configuration contains all necessary information to store netCDF files
    :type request: Request
    """
    plugin = PluginStore.instance().get_plugin()
    proc_directory = plugin.proc_directory(request)
    job_script_filename = SPICE_STORE_SCRIPT_NAME
    component_directory = os.path.join(proc_directory, 'archive')
    job_script_path = os.path.join(component_directory, job_script_filename)
    pass_through_args = ' '.join(sys.argv[1:])
    cmd_str = STORE_COMMAND.format(args=pass_through_args)

    substitutions = {
        'log_directory': log_directory(request, 'ARCHIVE'),
        'component': 'transfer',
        'wall_time': SPICE_STORE_WALLTIME,
        'queue': SPICE_STORE_QUEUE,
        'memory': SPICE_STORE_MEMORY,
        'env_setup': os.environ['CDDS_ENV_COMMAND'],
        'command': cmd_str,
    }
    write_spice_job_script(job_script_path, substitutions)
    submit_spice_job_script(job_script_path)


def x_run_store_spice_job__mutmut_32(request: Request) -> None:
    """
    Run script to store output netCDF files for this package in MASS on SPICE via a batch job.

    :param request: Request configuration contains all necessary information to store netCDF files
    :type request: Request
    """
    plugin = PluginStore.instance().get_plugin()
    proc_directory = plugin.proc_directory(request)
    job_script_filename = SPICE_STORE_SCRIPT_NAME
    component_directory = os.path.join(proc_directory, 'archive')
    job_script_path = os.path.join(component_directory, job_script_filename)
    pass_through_args = ' '.join(sys.argv[1:])
    cmd_str = STORE_COMMAND.format(args=pass_through_args)

    substitutions = {
        'log_directory': log_directory(request, 'archive'),
        'XXcomponentXX': 'transfer',
        'wall_time': SPICE_STORE_WALLTIME,
        'queue': SPICE_STORE_QUEUE,
        'memory': SPICE_STORE_MEMORY,
        'env_setup': os.environ['CDDS_ENV_COMMAND'],
        'command': cmd_str,
    }
    write_spice_job_script(job_script_path, substitutions)
    submit_spice_job_script(job_script_path)


def x_run_store_spice_job__mutmut_33(request: Request) -> None:
    """
    Run script to store output netCDF files for this package in MASS on SPICE via a batch job.

    :param request: Request configuration contains all necessary information to store netCDF files
    :type request: Request
    """
    plugin = PluginStore.instance().get_plugin()
    proc_directory = plugin.proc_directory(request)
    job_script_filename = SPICE_STORE_SCRIPT_NAME
    component_directory = os.path.join(proc_directory, 'archive')
    job_script_path = os.path.join(component_directory, job_script_filename)
    pass_through_args = ' '.join(sys.argv[1:])
    cmd_str = STORE_COMMAND.format(args=pass_through_args)

    substitutions = {
        'log_directory': log_directory(request, 'archive'),
        'COMPONENT': 'transfer',
        'wall_time': SPICE_STORE_WALLTIME,
        'queue': SPICE_STORE_QUEUE,
        'memory': SPICE_STORE_MEMORY,
        'env_setup': os.environ['CDDS_ENV_COMMAND'],
        'command': cmd_str,
    }
    write_spice_job_script(job_script_path, substitutions)
    submit_spice_job_script(job_script_path)


def x_run_store_spice_job__mutmut_34(request: Request) -> None:
    """
    Run script to store output netCDF files for this package in MASS on SPICE via a batch job.

    :param request: Request configuration contains all necessary information to store netCDF files
    :type request: Request
    """
    plugin = PluginStore.instance().get_plugin()
    proc_directory = plugin.proc_directory(request)
    job_script_filename = SPICE_STORE_SCRIPT_NAME
    component_directory = os.path.join(proc_directory, 'archive')
    job_script_path = os.path.join(component_directory, job_script_filename)
    pass_through_args = ' '.join(sys.argv[1:])
    cmd_str = STORE_COMMAND.format(args=pass_through_args)

    substitutions = {
        'log_directory': log_directory(request, 'archive'),
        'component': 'XXtransferXX',
        'wall_time': SPICE_STORE_WALLTIME,
        'queue': SPICE_STORE_QUEUE,
        'memory': SPICE_STORE_MEMORY,
        'env_setup': os.environ['CDDS_ENV_COMMAND'],
        'command': cmd_str,
    }
    write_spice_job_script(job_script_path, substitutions)
    submit_spice_job_script(job_script_path)


def x_run_store_spice_job__mutmut_35(request: Request) -> None:
    """
    Run script to store output netCDF files for this package in MASS on SPICE via a batch job.

    :param request: Request configuration contains all necessary information to store netCDF files
    :type request: Request
    """
    plugin = PluginStore.instance().get_plugin()
    proc_directory = plugin.proc_directory(request)
    job_script_filename = SPICE_STORE_SCRIPT_NAME
    component_directory = os.path.join(proc_directory, 'archive')
    job_script_path = os.path.join(component_directory, job_script_filename)
    pass_through_args = ' '.join(sys.argv[1:])
    cmd_str = STORE_COMMAND.format(args=pass_through_args)

    substitutions = {
        'log_directory': log_directory(request, 'archive'),
        'component': 'TRANSFER',
        'wall_time': SPICE_STORE_WALLTIME,
        'queue': SPICE_STORE_QUEUE,
        'memory': SPICE_STORE_MEMORY,
        'env_setup': os.environ['CDDS_ENV_COMMAND'],
        'command': cmd_str,
    }
    write_spice_job_script(job_script_path, substitutions)
    submit_spice_job_script(job_script_path)


def x_run_store_spice_job__mutmut_36(request: Request) -> None:
    """
    Run script to store output netCDF files for this package in MASS on SPICE via a batch job.

    :param request: Request configuration contains all necessary information to store netCDF files
    :type request: Request
    """
    plugin = PluginStore.instance().get_plugin()
    proc_directory = plugin.proc_directory(request)
    job_script_filename = SPICE_STORE_SCRIPT_NAME
    component_directory = os.path.join(proc_directory, 'archive')
    job_script_path = os.path.join(component_directory, job_script_filename)
    pass_through_args = ' '.join(sys.argv[1:])
    cmd_str = STORE_COMMAND.format(args=pass_through_args)

    substitutions = {
        'log_directory': log_directory(request, 'archive'),
        'component': 'transfer',
        'XXwall_timeXX': SPICE_STORE_WALLTIME,
        'queue': SPICE_STORE_QUEUE,
        'memory': SPICE_STORE_MEMORY,
        'env_setup': os.environ['CDDS_ENV_COMMAND'],
        'command': cmd_str,
    }
    write_spice_job_script(job_script_path, substitutions)
    submit_spice_job_script(job_script_path)


def x_run_store_spice_job__mutmut_37(request: Request) -> None:
    """
    Run script to store output netCDF files for this package in MASS on SPICE via a batch job.

    :param request: Request configuration contains all necessary information to store netCDF files
    :type request: Request
    """
    plugin = PluginStore.instance().get_plugin()
    proc_directory = plugin.proc_directory(request)
    job_script_filename = SPICE_STORE_SCRIPT_NAME
    component_directory = os.path.join(proc_directory, 'archive')
    job_script_path = os.path.join(component_directory, job_script_filename)
    pass_through_args = ' '.join(sys.argv[1:])
    cmd_str = STORE_COMMAND.format(args=pass_through_args)

    substitutions = {
        'log_directory': log_directory(request, 'archive'),
        'component': 'transfer',
        'WALL_TIME': SPICE_STORE_WALLTIME,
        'queue': SPICE_STORE_QUEUE,
        'memory': SPICE_STORE_MEMORY,
        'env_setup': os.environ['CDDS_ENV_COMMAND'],
        'command': cmd_str,
    }
    write_spice_job_script(job_script_path, substitutions)
    submit_spice_job_script(job_script_path)


def x_run_store_spice_job__mutmut_38(request: Request) -> None:
    """
    Run script to store output netCDF files for this package in MASS on SPICE via a batch job.

    :param request: Request configuration contains all necessary information to store netCDF files
    :type request: Request
    """
    plugin = PluginStore.instance().get_plugin()
    proc_directory = plugin.proc_directory(request)
    job_script_filename = SPICE_STORE_SCRIPT_NAME
    component_directory = os.path.join(proc_directory, 'archive')
    job_script_path = os.path.join(component_directory, job_script_filename)
    pass_through_args = ' '.join(sys.argv[1:])
    cmd_str = STORE_COMMAND.format(args=pass_through_args)

    substitutions = {
        'log_directory': log_directory(request, 'archive'),
        'component': 'transfer',
        'wall_time': SPICE_STORE_WALLTIME,
        'XXqueueXX': SPICE_STORE_QUEUE,
        'memory': SPICE_STORE_MEMORY,
        'env_setup': os.environ['CDDS_ENV_COMMAND'],
        'command': cmd_str,
    }
    write_spice_job_script(job_script_path, substitutions)
    submit_spice_job_script(job_script_path)


def x_run_store_spice_job__mutmut_39(request: Request) -> None:
    """
    Run script to store output netCDF files for this package in MASS on SPICE via a batch job.

    :param request: Request configuration contains all necessary information to store netCDF files
    :type request: Request
    """
    plugin = PluginStore.instance().get_plugin()
    proc_directory = plugin.proc_directory(request)
    job_script_filename = SPICE_STORE_SCRIPT_NAME
    component_directory = os.path.join(proc_directory, 'archive')
    job_script_path = os.path.join(component_directory, job_script_filename)
    pass_through_args = ' '.join(sys.argv[1:])
    cmd_str = STORE_COMMAND.format(args=pass_through_args)

    substitutions = {
        'log_directory': log_directory(request, 'archive'),
        'component': 'transfer',
        'wall_time': SPICE_STORE_WALLTIME,
        'QUEUE': SPICE_STORE_QUEUE,
        'memory': SPICE_STORE_MEMORY,
        'env_setup': os.environ['CDDS_ENV_COMMAND'],
        'command': cmd_str,
    }
    write_spice_job_script(job_script_path, substitutions)
    submit_spice_job_script(job_script_path)


def x_run_store_spice_job__mutmut_40(request: Request) -> None:
    """
    Run script to store output netCDF files for this package in MASS on SPICE via a batch job.

    :param request: Request configuration contains all necessary information to store netCDF files
    :type request: Request
    """
    plugin = PluginStore.instance().get_plugin()
    proc_directory = plugin.proc_directory(request)
    job_script_filename = SPICE_STORE_SCRIPT_NAME
    component_directory = os.path.join(proc_directory, 'archive')
    job_script_path = os.path.join(component_directory, job_script_filename)
    pass_through_args = ' '.join(sys.argv[1:])
    cmd_str = STORE_COMMAND.format(args=pass_through_args)

    substitutions = {
        'log_directory': log_directory(request, 'archive'),
        'component': 'transfer',
        'wall_time': SPICE_STORE_WALLTIME,
        'queue': SPICE_STORE_QUEUE,
        'XXmemoryXX': SPICE_STORE_MEMORY,
        'env_setup': os.environ['CDDS_ENV_COMMAND'],
        'command': cmd_str,
    }
    write_spice_job_script(job_script_path, substitutions)
    submit_spice_job_script(job_script_path)


def x_run_store_spice_job__mutmut_41(request: Request) -> None:
    """
    Run script to store output netCDF files for this package in MASS on SPICE via a batch job.

    :param request: Request configuration contains all necessary information to store netCDF files
    :type request: Request
    """
    plugin = PluginStore.instance().get_plugin()
    proc_directory = plugin.proc_directory(request)
    job_script_filename = SPICE_STORE_SCRIPT_NAME
    component_directory = os.path.join(proc_directory, 'archive')
    job_script_path = os.path.join(component_directory, job_script_filename)
    pass_through_args = ' '.join(sys.argv[1:])
    cmd_str = STORE_COMMAND.format(args=pass_through_args)

    substitutions = {
        'log_directory': log_directory(request, 'archive'),
        'component': 'transfer',
        'wall_time': SPICE_STORE_WALLTIME,
        'queue': SPICE_STORE_QUEUE,
        'MEMORY': SPICE_STORE_MEMORY,
        'env_setup': os.environ['CDDS_ENV_COMMAND'],
        'command': cmd_str,
    }
    write_spice_job_script(job_script_path, substitutions)
    submit_spice_job_script(job_script_path)


def x_run_store_spice_job__mutmut_42(request: Request) -> None:
    """
    Run script to store output netCDF files for this package in MASS on SPICE via a batch job.

    :param request: Request configuration contains all necessary information to store netCDF files
    :type request: Request
    """
    plugin = PluginStore.instance().get_plugin()
    proc_directory = plugin.proc_directory(request)
    job_script_filename = SPICE_STORE_SCRIPT_NAME
    component_directory = os.path.join(proc_directory, 'archive')
    job_script_path = os.path.join(component_directory, job_script_filename)
    pass_through_args = ' '.join(sys.argv[1:])
    cmd_str = STORE_COMMAND.format(args=pass_through_args)

    substitutions = {
        'log_directory': log_directory(request, 'archive'),
        'component': 'transfer',
        'wall_time': SPICE_STORE_WALLTIME,
        'queue': SPICE_STORE_QUEUE,
        'memory': SPICE_STORE_MEMORY,
        'XXenv_setupXX': os.environ['CDDS_ENV_COMMAND'],
        'command': cmd_str,
    }
    write_spice_job_script(job_script_path, substitutions)
    submit_spice_job_script(job_script_path)


def x_run_store_spice_job__mutmut_43(request: Request) -> None:
    """
    Run script to store output netCDF files for this package in MASS on SPICE via a batch job.

    :param request: Request configuration contains all necessary information to store netCDF files
    :type request: Request
    """
    plugin = PluginStore.instance().get_plugin()
    proc_directory = plugin.proc_directory(request)
    job_script_filename = SPICE_STORE_SCRIPT_NAME
    component_directory = os.path.join(proc_directory, 'archive')
    job_script_path = os.path.join(component_directory, job_script_filename)
    pass_through_args = ' '.join(sys.argv[1:])
    cmd_str = STORE_COMMAND.format(args=pass_through_args)

    substitutions = {
        'log_directory': log_directory(request, 'archive'),
        'component': 'transfer',
        'wall_time': SPICE_STORE_WALLTIME,
        'queue': SPICE_STORE_QUEUE,
        'memory': SPICE_STORE_MEMORY,
        'ENV_SETUP': os.environ['CDDS_ENV_COMMAND'],
        'command': cmd_str,
    }
    write_spice_job_script(job_script_path, substitutions)
    submit_spice_job_script(job_script_path)


def x_run_store_spice_job__mutmut_44(request: Request) -> None:
    """
    Run script to store output netCDF files for this package in MASS on SPICE via a batch job.

    :param request: Request configuration contains all necessary information to store netCDF files
    :type request: Request
    """
    plugin = PluginStore.instance().get_plugin()
    proc_directory = plugin.proc_directory(request)
    job_script_filename = SPICE_STORE_SCRIPT_NAME
    component_directory = os.path.join(proc_directory, 'archive')
    job_script_path = os.path.join(component_directory, job_script_filename)
    pass_through_args = ' '.join(sys.argv[1:])
    cmd_str = STORE_COMMAND.format(args=pass_through_args)

    substitutions = {
        'log_directory': log_directory(request, 'archive'),
        'component': 'transfer',
        'wall_time': SPICE_STORE_WALLTIME,
        'queue': SPICE_STORE_QUEUE,
        'memory': SPICE_STORE_MEMORY,
        'env_setup': os.environ['XXCDDS_ENV_COMMANDXX'],
        'command': cmd_str,
    }
    write_spice_job_script(job_script_path, substitutions)
    submit_spice_job_script(job_script_path)


def x_run_store_spice_job__mutmut_45(request: Request) -> None:
    """
    Run script to store output netCDF files for this package in MASS on SPICE via a batch job.

    :param request: Request configuration contains all necessary information to store netCDF files
    :type request: Request
    """
    plugin = PluginStore.instance().get_plugin()
    proc_directory = plugin.proc_directory(request)
    job_script_filename = SPICE_STORE_SCRIPT_NAME
    component_directory = os.path.join(proc_directory, 'archive')
    job_script_path = os.path.join(component_directory, job_script_filename)
    pass_through_args = ' '.join(sys.argv[1:])
    cmd_str = STORE_COMMAND.format(args=pass_through_args)

    substitutions = {
        'log_directory': log_directory(request, 'archive'),
        'component': 'transfer',
        'wall_time': SPICE_STORE_WALLTIME,
        'queue': SPICE_STORE_QUEUE,
        'memory': SPICE_STORE_MEMORY,
        'env_setup': os.environ['cdds_env_command'],
        'command': cmd_str,
    }
    write_spice_job_script(job_script_path, substitutions)
    submit_spice_job_script(job_script_path)


def x_run_store_spice_job__mutmut_46(request: Request) -> None:
    """
    Run script to store output netCDF files for this package in MASS on SPICE via a batch job.

    :param request: Request configuration contains all necessary information to store netCDF files
    :type request: Request
    """
    plugin = PluginStore.instance().get_plugin()
    proc_directory = plugin.proc_directory(request)
    job_script_filename = SPICE_STORE_SCRIPT_NAME
    component_directory = os.path.join(proc_directory, 'archive')
    job_script_path = os.path.join(component_directory, job_script_filename)
    pass_through_args = ' '.join(sys.argv[1:])
    cmd_str = STORE_COMMAND.format(args=pass_through_args)

    substitutions = {
        'log_directory': log_directory(request, 'archive'),
        'component': 'transfer',
        'wall_time': SPICE_STORE_WALLTIME,
        'queue': SPICE_STORE_QUEUE,
        'memory': SPICE_STORE_MEMORY,
        'env_setup': os.environ['CDDS_ENV_COMMAND'],
        'XXcommandXX': cmd_str,
    }
    write_spice_job_script(job_script_path, substitutions)
    submit_spice_job_script(job_script_path)


def x_run_store_spice_job__mutmut_47(request: Request) -> None:
    """
    Run script to store output netCDF files for this package in MASS on SPICE via a batch job.

    :param request: Request configuration contains all necessary information to store netCDF files
    :type request: Request
    """
    plugin = PluginStore.instance().get_plugin()
    proc_directory = plugin.proc_directory(request)
    job_script_filename = SPICE_STORE_SCRIPT_NAME
    component_directory = os.path.join(proc_directory, 'archive')
    job_script_path = os.path.join(component_directory, job_script_filename)
    pass_through_args = ' '.join(sys.argv[1:])
    cmd_str = STORE_COMMAND.format(args=pass_through_args)

    substitutions = {
        'log_directory': log_directory(request, 'archive'),
        'component': 'transfer',
        'wall_time': SPICE_STORE_WALLTIME,
        'queue': SPICE_STORE_QUEUE,
        'memory': SPICE_STORE_MEMORY,
        'env_setup': os.environ['CDDS_ENV_COMMAND'],
        'COMMAND': cmd_str,
    }
    write_spice_job_script(job_script_path, substitutions)
    submit_spice_job_script(job_script_path)


def x_run_store_spice_job__mutmut_48(request: Request) -> None:
    """
    Run script to store output netCDF files for this package in MASS on SPICE via a batch job.

    :param request: Request configuration contains all necessary information to store netCDF files
    :type request: Request
    """
    plugin = PluginStore.instance().get_plugin()
    proc_directory = plugin.proc_directory(request)
    job_script_filename = SPICE_STORE_SCRIPT_NAME
    component_directory = os.path.join(proc_directory, 'archive')
    job_script_path = os.path.join(component_directory, job_script_filename)
    pass_through_args = ' '.join(sys.argv[1:])
    cmd_str = STORE_COMMAND.format(args=pass_through_args)

    substitutions = {
        'log_directory': log_directory(request, 'archive'),
        'component': 'transfer',
        'wall_time': SPICE_STORE_WALLTIME,
        'queue': SPICE_STORE_QUEUE,
        'memory': SPICE_STORE_MEMORY,
        'env_setup': os.environ['CDDS_ENV_COMMAND'],
        'command': cmd_str,
    }
    write_spice_job_script(None, substitutions)
    submit_spice_job_script(job_script_path)


def x_run_store_spice_job__mutmut_49(request: Request) -> None:
    """
    Run script to store output netCDF files for this package in MASS on SPICE via a batch job.

    :param request: Request configuration contains all necessary information to store netCDF files
    :type request: Request
    """
    plugin = PluginStore.instance().get_plugin()
    proc_directory = plugin.proc_directory(request)
    job_script_filename = SPICE_STORE_SCRIPT_NAME
    component_directory = os.path.join(proc_directory, 'archive')
    job_script_path = os.path.join(component_directory, job_script_filename)
    pass_through_args = ' '.join(sys.argv[1:])
    cmd_str = STORE_COMMAND.format(args=pass_through_args)

    substitutions = {
        'log_directory': log_directory(request, 'archive'),
        'component': 'transfer',
        'wall_time': SPICE_STORE_WALLTIME,
        'queue': SPICE_STORE_QUEUE,
        'memory': SPICE_STORE_MEMORY,
        'env_setup': os.environ['CDDS_ENV_COMMAND'],
        'command': cmd_str,
    }
    write_spice_job_script(job_script_path, None)
    submit_spice_job_script(job_script_path)


def x_run_store_spice_job__mutmut_50(request: Request) -> None:
    """
    Run script to store output netCDF files for this package in MASS on SPICE via a batch job.

    :param request: Request configuration contains all necessary information to store netCDF files
    :type request: Request
    """
    plugin = PluginStore.instance().get_plugin()
    proc_directory = plugin.proc_directory(request)
    job_script_filename = SPICE_STORE_SCRIPT_NAME
    component_directory = os.path.join(proc_directory, 'archive')
    job_script_path = os.path.join(component_directory, job_script_filename)
    pass_through_args = ' '.join(sys.argv[1:])
    cmd_str = STORE_COMMAND.format(args=pass_through_args)

    substitutions = {
        'log_directory': log_directory(request, 'archive'),
        'component': 'transfer',
        'wall_time': SPICE_STORE_WALLTIME,
        'queue': SPICE_STORE_QUEUE,
        'memory': SPICE_STORE_MEMORY,
        'env_setup': os.environ['CDDS_ENV_COMMAND'],
        'command': cmd_str,
    }
    write_spice_job_script(substitutions)
    submit_spice_job_script(job_script_path)


def x_run_store_spice_job__mutmut_51(request: Request) -> None:
    """
    Run script to store output netCDF files for this package in MASS on SPICE via a batch job.

    :param request: Request configuration contains all necessary information to store netCDF files
    :type request: Request
    """
    plugin = PluginStore.instance().get_plugin()
    proc_directory = plugin.proc_directory(request)
    job_script_filename = SPICE_STORE_SCRIPT_NAME
    component_directory = os.path.join(proc_directory, 'archive')
    job_script_path = os.path.join(component_directory, job_script_filename)
    pass_through_args = ' '.join(sys.argv[1:])
    cmd_str = STORE_COMMAND.format(args=pass_through_args)

    substitutions = {
        'log_directory': log_directory(request, 'archive'),
        'component': 'transfer',
        'wall_time': SPICE_STORE_WALLTIME,
        'queue': SPICE_STORE_QUEUE,
        'memory': SPICE_STORE_MEMORY,
        'env_setup': os.environ['CDDS_ENV_COMMAND'],
        'command': cmd_str,
    }
    write_spice_job_script(job_script_path, )
    submit_spice_job_script(job_script_path)


def x_run_store_spice_job__mutmut_52(request: Request) -> None:
    """
    Run script to store output netCDF files for this package in MASS on SPICE via a batch job.

    :param request: Request configuration contains all necessary information to store netCDF files
    :type request: Request
    """
    plugin = PluginStore.instance().get_plugin()
    proc_directory = plugin.proc_directory(request)
    job_script_filename = SPICE_STORE_SCRIPT_NAME
    component_directory = os.path.join(proc_directory, 'archive')
    job_script_path = os.path.join(component_directory, job_script_filename)
    pass_through_args = ' '.join(sys.argv[1:])
    cmd_str = STORE_COMMAND.format(args=pass_through_args)

    substitutions = {
        'log_directory': log_directory(request, 'archive'),
        'component': 'transfer',
        'wall_time': SPICE_STORE_WALLTIME,
        'queue': SPICE_STORE_QUEUE,
        'memory': SPICE_STORE_MEMORY,
        'env_setup': os.environ['CDDS_ENV_COMMAND'],
        'command': cmd_str,
    }
    write_spice_job_script(job_script_path, substitutions)
    submit_spice_job_script(None)

x_run_store_spice_job__mutmut_mutants : ClassVar[MutantDict] = {
'x_run_store_spice_job__mutmut_1': x_run_store_spice_job__mutmut_1, 
    'x_run_store_spice_job__mutmut_2': x_run_store_spice_job__mutmut_2, 
    'x_run_store_spice_job__mutmut_3': x_run_store_spice_job__mutmut_3, 
    'x_run_store_spice_job__mutmut_4': x_run_store_spice_job__mutmut_4, 
    'x_run_store_spice_job__mutmut_5': x_run_store_spice_job__mutmut_5, 
    'x_run_store_spice_job__mutmut_6': x_run_store_spice_job__mutmut_6, 
    'x_run_store_spice_job__mutmut_7': x_run_store_spice_job__mutmut_7, 
    'x_run_store_spice_job__mutmut_8': x_run_store_spice_job__mutmut_8, 
    'x_run_store_spice_job__mutmut_9': x_run_store_spice_job__mutmut_9, 
    'x_run_store_spice_job__mutmut_10': x_run_store_spice_job__mutmut_10, 
    'x_run_store_spice_job__mutmut_11': x_run_store_spice_job__mutmut_11, 
    'x_run_store_spice_job__mutmut_12': x_run_store_spice_job__mutmut_12, 
    'x_run_store_spice_job__mutmut_13': x_run_store_spice_job__mutmut_13, 
    'x_run_store_spice_job__mutmut_14': x_run_store_spice_job__mutmut_14, 
    'x_run_store_spice_job__mutmut_15': x_run_store_spice_job__mutmut_15, 
    'x_run_store_spice_job__mutmut_16': x_run_store_spice_job__mutmut_16, 
    'x_run_store_spice_job__mutmut_17': x_run_store_spice_job__mutmut_17, 
    'x_run_store_spice_job__mutmut_18': x_run_store_spice_job__mutmut_18, 
    'x_run_store_spice_job__mutmut_19': x_run_store_spice_job__mutmut_19, 
    'x_run_store_spice_job__mutmut_20': x_run_store_spice_job__mutmut_20, 
    'x_run_store_spice_job__mutmut_21': x_run_store_spice_job__mutmut_21, 
    'x_run_store_spice_job__mutmut_22': x_run_store_spice_job__mutmut_22, 
    'x_run_store_spice_job__mutmut_23': x_run_store_spice_job__mutmut_23, 
    'x_run_store_spice_job__mutmut_24': x_run_store_spice_job__mutmut_24, 
    'x_run_store_spice_job__mutmut_25': x_run_store_spice_job__mutmut_25, 
    'x_run_store_spice_job__mutmut_26': x_run_store_spice_job__mutmut_26, 
    'x_run_store_spice_job__mutmut_27': x_run_store_spice_job__mutmut_27, 
    'x_run_store_spice_job__mutmut_28': x_run_store_spice_job__mutmut_28, 
    'x_run_store_spice_job__mutmut_29': x_run_store_spice_job__mutmut_29, 
    'x_run_store_spice_job__mutmut_30': x_run_store_spice_job__mutmut_30, 
    'x_run_store_spice_job__mutmut_31': x_run_store_spice_job__mutmut_31, 
    'x_run_store_spice_job__mutmut_32': x_run_store_spice_job__mutmut_32, 
    'x_run_store_spice_job__mutmut_33': x_run_store_spice_job__mutmut_33, 
    'x_run_store_spice_job__mutmut_34': x_run_store_spice_job__mutmut_34, 
    'x_run_store_spice_job__mutmut_35': x_run_store_spice_job__mutmut_35, 
    'x_run_store_spice_job__mutmut_36': x_run_store_spice_job__mutmut_36, 
    'x_run_store_spice_job__mutmut_37': x_run_store_spice_job__mutmut_37, 
    'x_run_store_spice_job__mutmut_38': x_run_store_spice_job__mutmut_38, 
    'x_run_store_spice_job__mutmut_39': x_run_store_spice_job__mutmut_39, 
    'x_run_store_spice_job__mutmut_40': x_run_store_spice_job__mutmut_40, 
    'x_run_store_spice_job__mutmut_41': x_run_store_spice_job__mutmut_41, 
    'x_run_store_spice_job__mutmut_42': x_run_store_spice_job__mutmut_42, 
    'x_run_store_spice_job__mutmut_43': x_run_store_spice_job__mutmut_43, 
    'x_run_store_spice_job__mutmut_44': x_run_store_spice_job__mutmut_44, 
    'x_run_store_spice_job__mutmut_45': x_run_store_spice_job__mutmut_45, 
    'x_run_store_spice_job__mutmut_46': x_run_store_spice_job__mutmut_46, 
    'x_run_store_spice_job__mutmut_47': x_run_store_spice_job__mutmut_47, 
    'x_run_store_spice_job__mutmut_48': x_run_store_spice_job__mutmut_48, 
    'x_run_store_spice_job__mutmut_49': x_run_store_spice_job__mutmut_49, 
    'x_run_store_spice_job__mutmut_50': x_run_store_spice_job__mutmut_50, 
    'x_run_store_spice_job__mutmut_51': x_run_store_spice_job__mutmut_51, 
    'x_run_store_spice_job__mutmut_52': x_run_store_spice_job__mutmut_52
}

def run_store_spice_job(*args, **kwargs):
    result = _mutmut_trampoline(x_run_store_spice_job__mutmut_orig, x_run_store_spice_job__mutmut_mutants, args, kwargs)
    return result 

run_store_spice_job.__signature__ = _mutmut_signature(x_run_store_spice_job__mutmut_orig)
x_run_store_spice_job__mutmut_orig.__name__ = 'x_run_store_spice_job'
