# -*- coding: utf-8 -*-

from net.systems.system import System
from net.data_sources.data_source_file import DataSourceFile
from net.interfaces.interface_historical import InterfaceHistorical

from net.algorithms.parallel_encoder_to_switching_trader_alg import ParallelEncoderToSwitchingTraderAlgorithm

if __name__ == '__main__':

    max_time = 23400 * 20  # 23400

    ds_1 = DataSourceFile(params_dict={'data_file_list': ['DATA/ABT_21_days', 'DATA/ESRX_21_days',
                                                                   'DATA/HLF_21_days', 'DATA/HOLX_21_days',
                                                                   'DATA/JNJ_21_days', 'DATA/MRK_21_days',
                                                                   'DATA/PFE_21_days'], 'skip_steps': 2 * 23400}, max_time=max_time)

    ds_2 = DataSourceFile(params_dict={'data_file_list': ['DATA/AAPL_20_days'], 'skip_steps': 0 * 23400}, max_time=max_time)

    ds_3 = DataSourceFile(params_dict={'data_file_list': ['DATA/SPY_20_days'], 'skip_steps': 0 * 23400}, max_time=max_time)

    ds = ds_2

    intf = InterfaceHistorical(data_source=ds, params_dict={'use_commissions': False, 'trading_delay': 1})

    timescale_factor = 0.25 * 0.25
    num_units = 100
    weight_factor = 4.0  # 2.0
    cancelling_enabled = False

    alg = ParallelEncoderToSwitchingTraderAlgorithm(data_source=ds,
                                                    params_dict={'trading_index': 0, 'bandwidth': (20.0 / 1024.0) * 0.025 * timescale_factor,
                                                                 'num_units': num_units, 'input_weight': 1.0,
                                                                 'min_inter_weight': -0.01 * 0.25 * weight_factor * (100.0 / float(num_units)),
                                                                 'max_inter_weight': 0.0, 'pulse_rate': 2.0 * (20.0 / 1024.0) * 0.025 * timescale_factor,
                                                                 'max_deriv': 0.0005 * 0.25 * timescale_factor, 'cancelling_enabled': cancelling_enabled},
                                                    max_time=max_time)

    trading_sys = System(data_source=ds, interface=intf, algorithm=alg, base_output_folder_name=None, output_folder_name=None)
    sys_foldername = trading_sys.run()