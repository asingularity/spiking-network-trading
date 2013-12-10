# -*- coding: utf-8 -*-

from math import pi

from net.data_sources.data_source_file import DataSourceFile
from net.data_sources.data_source_sum_of_sines import DataSourceSumOfSines
from net.algorithms.parallel_encoder_zero_crossing_algorithm import ParallelEncoderZeroCrossingAlgorithm
from net.interfaces.interface_historical import InterfaceHistorical
from net.systems.system import System

# here we will run a single system on a single data, to try to figure out why buy/sell is flipped


def backup():
    max_time = 2 * 23400

    #data_source = DataSourceFile(params_dict={'data_file_list': ['DATA/AAPL_20_days'], 'skip_steps': 0 * 23400}, max_time=max_time)
    #data_source = DataSourceFile(params_dict={'data_file_list': ['DATA/SPY_20_days'], 'skip_steps': 0 * 23400}, max_time=max_time)
    #data_source = DataSourceFile(params_dict={'data_file_list': ['DATA/MRK_21_days'], 'skip_steps': 0 * 23400}, max_time=max_time)
    #data_source = DataSourceFile(params_dict={'data_file_list': ['DATA/FAS_short'], 'skip_steps': 0 * 23400}, max_time=max_time)

    period_factor = 0.15  # 0.1: switches to positive...
    data_source = DataSourceSumOfSines(params_dict={'amplitude_list': [1.0, 0.51, 0.12],
                                                    'period_list': [period_factor * 1501.0, period_factor * 430.0, period_factor * 715.0],
                                                    'phase_list': [pi / 2.0, 1.1 * pi / 4.0, 0 * pi],
                                                    'offset': 10.0},
                                       max_time=max_time)

    factor = 4.0

    algorithm = ParallelEncoderZeroCrossingAlgorithm(data_source=data_source,
                                                       params_dict={'trading_index': 0, 'bandwidth': (1.0 / 512.0) * factor, 'num_units': 1,
                                                                      'input_weight': 1.0, 'min_inter_weight': 0.0,
                                                                      'max_inter_weight': 0.0, 'pulse_rate': 2.0 * (1.0 / 512.0) * factor,
                                                                      'max_deriv': 0.0002 * factor},
                                                       max_time=max_time)

    intf = InterfaceHistorical(data_source=data_source, params_dict={'use_commissions': False})

    trading_sys = System(data_source=data_source, interface=intf, algorithm=algorithm)

    sys_foldername = trading_sys.run()
    print sys_foldername


if __name__ == '__main__':
    max_time = 20 * 23400  # 4000  # 2 * 23400

    data_source = DataSourceFile(params_dict={'data_file_list': ['DATA/AAPL_20_days'], 'skip_steps': 0 * 23400}, max_time=max_time)
    #data_source = DataSourceFile(params_dict={'data_file_list': ['DATA/SPY_20_days'], 'skip_steps': 0 * 23400}, max_time=max_time)
    #data_source = DataSourceFile(params_dict={'data_file_list': ['DATA/MRK_21_days'], 'skip_steps': 0 * 23400}, max_time=max_time)
    #data_source = DataSourceFile(params_dict={'data_file_list': ['DATA/FAS_short'], 'skip_steps': 0 * 23400}, max_time=max_time)

    #period_factor = 1.0  # 0.1: switches to positive...
    #data_source = DataSourceSumOfSines(params_dict={'amplitude_list': [1.0, 0.51, 0.12],
    #                                                'period_list': [period_factor * 1501.0, period_factor * 430.0, period_factor * 715.0],
    #                                                'phase_list': [pi / 2.0, 1.1 * pi / 4.0, 0 * pi],
    #                                                'offset': 10.0},
    #                                   max_time=max_time)

    factor = 0.01

    # FIXED BUG IN ALG: always was 0.0005 for max_deriv

    algorithm = ParallelEncoderZeroCrossingAlgorithm(data_source=data_source,
                                                       params_dict={'trading_index': 0, 'bandwidth': (1.0 / 512.0) * factor, 'num_units': 80,
                                                                      'input_weight': 1.0, 'min_inter_weight': -0.2,
                                                                      'max_inter_weight': 0.0, 'pulse_rate': 2.0 * (1.0 / 512.0) * factor,
                                                                      'max_deriv': 0.0002 * 0.1},
                                                       max_time=max_time - 100 - 128)

    intf = InterfaceHistorical(data_source=data_source, params_dict={'use_commissions': False})

    trading_sys = System(data_source=data_source, interface=intf, algorithm=algorithm)

    sys_foldername = trading_sys.run()
