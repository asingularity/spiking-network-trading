# -*- coding: utf-8 -*-

from net.data_sources.data_source_file import DataSourceFile
from net.algorithms.parallel_encoder_zero_crossing_algorithm import ParallelEncoderZeroCrossingAlgorithm
from net.interfaces.interface_historical import InterfaceHistorical
from net.systems.system import System

# here we will run a single system on a single data, to try to figure out why buy/sell is flipped


if __name__ == '__main__':
    max_time = 30 * 23400

    #data_source = DataSourceFile(params_dict={'data_file_list': ['DATA/AAPL_20_days'], 'skip_steps': 0 * 23400}, max_time=max_time)
    #data_source = DataSourceFile(params_dict={'data_file_list': ['DATA/SPY_20_days'], 'skip_steps': 0 * 23400}, max_time=max_time)
    #data_source = DataSourceFile(params_dict={'data_file_list': ['DATA/MRK_21_days'], 'skip_steps': 0 * 23400}, max_time=max_time)

    data_source = DataSourceFile(params_dict={'data_file_list': ['DATA/FAS_short'], 'skip_steps': 0 * 23400}, max_time=max_time)

    algorithm = ParallelEncoderZeroCrossingAlgorithm(data_source=data_source,
                                                       params_dict={'trading_index': 0, 'bandwidth': (80.0 / 1024.0) * 0.1, 'num_units': 1,
                                                                      'input_weight': 1.0, 'min_inter_weight': -0.01 * 0.25 * 2.0,
                                                                      'max_inter_weight': 0.0, 'pulse_rate': 2.0 * (80.0 / 1024.0) * 0.1,
                                                                      'max_deriv': 0.0005},
                                                       max_time=max_time)

    intf = InterfaceHistorical(data_source=data_source, params_dict={'use_commissions': False})

    trading_sys = System(data_source=data_source, interface=intf, algorithm=algorithm)

    sys_foldername = trading_sys.run()
