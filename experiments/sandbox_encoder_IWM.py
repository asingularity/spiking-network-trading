# -*- coding: utf-8 -*-

import os
import shutil
import pickle
import numpy as np

from net.systems.system import System
from net.data_sources.data_source_file import DataSourceFile
from net.interfaces.interface_historical import InterfaceHistorical
from net.interfaces.interface_historical_ABS import InterfaceHistoricalABS
from net.algorithms.parallel_encoder_to_switching_trader_alg import ParallelEncoderToSwitchingTraderAlgorithm
from net.net_utils.set_results_folder import results_folder

# set random seeds for reproducibility
import random
random.seed(0)
np.random.seed(0)


def run_trial(use_commissions, timescale_factor, base_foldername, desired_prod):

    use_abs = True
    max_time = 23400 * 7
    
    ds_1 = DataSourceFile(params_dict={'data_file_list': ['DATA/IWM_7_days.dat'], 'skip_steps': 0 * 23400}, max_time=max_time)
    #ds_1 = DataSourceFile(params_dict={'data_file_list': ['DATA/AAPL_20_days'], 'skip_steps': 0 * 23400}, max_time=max_time)
    
    ds = ds_1

    if use_abs:
        intf = InterfaceHistoricalABS(data_source=ds, params_dict={'use_commissions': use_commissions, 'trading_delay': 1, 'spread': 0.08})
    else:
        intf = InterfaceHistorical(data_source=ds, params_dict={'use_commissions': use_commissions, 'trading_delay': 1})
        
    timescale_factor = timescale_factor
    num_units = 1
    weight_factor = 4.0  # 2.0

    alg = ParallelEncoderToSwitchingTraderAlgorithm(data_source=ds,
                                                    params_dict={'trading_index': 0, 'bandwidth': 0.25 * (20.0 / 1024.0) * 0.025 * timescale_factor,
                                                                 'num_units': num_units, 'input_weight': 1.0,
                                                                 'min_inter_weight': -0.01 * 0.25 * weight_factor * (100.0 / float(num_units)),
                                                                 'max_inter_weight': 0.0, 'pulse_rate': 0.25 * 2.0 * (20.0 / 1024.0) * 0.025 * timescale_factor,
                                                                 'max_deriv': 0.0005 * 0.25 * timescale_factor, 'cancelling_enabled': False},
                                                    max_time=max_time)

    trading_sys = System(data_source=ds, interface=intf, algorithm=alg, base_output_folder_name=base_foldername, output_folder_name=None)
    sys_foldername = trading_sys.run()

    assert os.path.exists(results_folder + '/' + base_foldername + '/' + sys_foldername + '/trading_stats.dat')

    f = open(results_folder + '/' + base_foldername + '/' + sys_foldername + '/trading_stats.dat', 'r')
    trading_stats = pickle.load(f)
    f.close()

    assert np.prod(trading_sys._interface.ratios) == trading_stats['prod_ratios']
    #assert abs((np.prod(trading_sys._interface.ratios) - desired_prod) / desired_prod) < 1.0e-8


def run_experiment(delete_output_folders):

    base_foldername = 'sandbox_encoder_IWM'

    #run_trial(use_commissions=False, timescale_factor=0.25, base_foldername=base_foldername, desired_prod=None)
    #run_trial(use_commissions=False, timescale_factor=0.25 * 0.25, base_foldername=base_foldername, desired_prod=None)
    run_trial(use_commissions=False, timescale_factor=pow(0.25, 3), base_foldername=base_foldername, desired_prod=None)

    if delete_output_folders:
        assert(os.path.exists(results_folder + '/' + base_foldername))
        shutil.rmtree(results_folder + '/' + base_foldername)
        assert(not os.path.exists(results_folder + '/' + base_foldername))


if __name__ == '__main__':

    delete_output_folders = False

    run_experiment(delete_output_folders)
