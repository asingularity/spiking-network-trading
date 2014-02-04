# -*- coding: utf-8 -*-

import os
import shutil
# import pickle
import numpy as np
from math import pi

from net.systems.system import System
from net.data_sources.data_source_file import DataSourceFile
from net.data_sources.data_source_sum_of_sines import DataSourceSumOfSines
from net.interfaces.interface_historical import InterfaceHistorical
from net.algorithms.parallel_delayed_encoder_algorithm import ParallelDelayedEncoderAlgorithm
from net.net_utils.set_results_folder import results_folder

# set random seeds for reproducibility
import random
random.seed(0)
np.random.seed(0)


def get_algorithm_params():
    params_dict = {}

    params_dict['input_data_type'] = 'filtered'  # 'original', 'filtered'
    params_dict['zero_crossing_signal'] = 'predicted_signal'  # 'input_signal', 'derivative', 'predicted_signal'

    # ************************* THESE CHANGE TOGETHER ***********************

    parameter_set = 1

    if parameter_set == 0:
        params_dict['input_data_type'] = 'filtered'  # 'original', 'filtered'
        params_dict['zero_crossing_signal'] = 'predicted_signal'  # 'input_signal', 'derivative', 'predicted_signal'
        filter_wavelength = 512
        du_max = 0.2245 / 100.0
        params_dict['input_gain'] = 100.0

    elif parameter_set == 1:
        params_dict['input_data_type'] = 'filtered'  # 'original', 'filtered'
        params_dict['zero_crossing_signal'] = 'predicted_signal'  # 'input_signal', 'derivative', 'predicted_signal'
        filter_wavelength = 512
        du_max = 0.2245 / 100.0
        params_dict['input_gain'] = 1.0

    else:
        print 'undefined parameter set: ' + str(parameter_set)
        assert False

    # ************************ /THESE CHANGE TOGETHER/ **********************

    params_dict['prediction_factor'] = 1.0

    params_dict['filter_wavelength'] = filter_wavelength

    BW = 1.0 / (filter_wavelength * 0.5)
    fp = 2.0 * BW

    b = 1
    g1 = 1

    m = (1.0 - BW / fp)
    b_star = du_max / m
    delta_star = b_star / (4.0 * fp)
    g3 = g1 * (b_star / b)
    tau = delta_star / b_star

    print 'tau: ' + str(tau)

    params_dict['trading_index'] = 0
    params_dict['num_units'] = 100

    params_dict['tau'] = tau

    params_dict['nonlinearity_threshold'] = b
    params_dict['feedback_gain'] = g3

    params_dict['num_units'] = 100  # 100, 200 work, 400 fails
    params_dict['dt'] = 1.0

    return params_dict


def run_trial(use_commissions, base_foldername, desired_prod):

    max_time = 23400 * 1
    use_data_source = 3

    ds_0 = DataSourceFile(params_dict={'data_file_list': ['DATA/ABT_21_days', 'DATA/ESRX_21_days',
                                                          'DATA/HLF_21_days', 'DATA/HOLX_21_days',
                                                          'DATA/JNJ_21_days', 'DATA/MRK_21_days',
                                                          'DATA/PFE_21_days'], 'skip_steps': 2 * 23400}, max_time=max_time)

    ds_1 = DataSourceFile(params_dict={'data_file_list': ['DATA/AAPL_20_days'], 'skip_steps': 10 * 23400}, max_time=max_time)

    ds_2 = DataSourceFile(params_dict={'data_file_list': ['DATA/SPY_20_days'], 'skip_steps': 0 * 23400}, max_time=max_time)

    ds_params = {}
    ds_params['offset'] = 5.0
    ds_params['amplitude_list'] = [1.0, 0.51, 0.12]
    ds_params['period_list'] = [1501.0 * 1.1, 430.0 * 1.1, 715.0 * 1.1]
    ds_params['phase_list'] = [pi / 2.0, 1.1 * pi / 4.0, 0 * pi]

    ds_3 = DataSourceSumOfSines(ds_params, max_time=23400 * 20)

    if use_data_source == 0:
        ds = ds_0
        spread_amount = 0.02
    elif use_data_source == 1:
        ds = ds_1
        spread_amount = 0.08
    elif use_data_source == 2:
        ds = ds_2
        spread_amount = 0.01
    elif use_data_source == 3:
        ds = ds_3
        spread_amount = 0.01

    intf = InterfaceHistorical(data_source=ds, params_dict={'use_commissions': use_commissions, 'trading_delay': 1, 'spread': spread_amount})

    alg = ParallelDelayedEncoderAlgorithm(data_source=ds,
                                          params_dict=get_algorithm_params(),
                                          max_time=max_time)

    trading_sys = System(data_source=ds, interface=intf, algorithm=alg, base_output_folder_name=base_foldername, output_folder_name=None)
    sys_foldername = trading_sys.run()

    assert os.path.exists(results_folder + '/' + base_foldername + '/' + sys_foldername + '/trading_stats.dat')
    f = open(results_folder + '/' + base_foldername + '/' + sys_foldername + '/trading_stats.dat', 'r')
    # trading_stats = pickle.load(f)
    f.close()

    #assert np.prod(trading_sys._interface.ratios) == trading_stats['prod_ratios']
    if desired_prod is not None:
        assert abs((np.prod(trading_sys._interface.ratios) - desired_prod) / desired_prod) < 1.0e-8


def run_experiment(delete_output_folders):

    base_foldername = 'sandbox'

    # artificial data: no prediction, low profit
    # (if factor=0, use input_signal as zero crossing signal)
    run_trial(use_data_source=3, prediction_factor=0.0, use_commissions=False, base_foldername=base_foldername, desired_prod=None)

    # artificial data: with prediction, better profit
    run_trial(use_data_source=3, prediction_factor=1.0, use_commissions=False, base_foldername=base_foldername, desired_prod=None)
    
    # articial data: more prediction, more profit
    run_trial(use_data_source=3, prediction_factor=2.0, use_commissions=False, base_foldername=base_foldername, desired_prod=None)
    
    # AAPL data: no prediction, no profit
    # (if factor=0, use input_signal as zero crossing signal)
    run_trial(use_data_source=1, prediction_factor=0.0, use_commissions=False, base_foldername=base_foldername, desired_prod=None)

    # AAPL data: with prediction, no profit
    run_trial(use_data_source=1, prediction_factor=1.0, use_commissions=False, base_foldername=base_foldername, desired_prod=None)
    
    # AAPL data: more prediction, no profit
    run_trial(use_data_source=1, prediction_factor=2.0, use_commissions=False, base_foldername=base_foldername, desired_prod=None)
    

    if delete_output_folders and base_foldername is not 'sandbox':
        assert(os.path.exists(results_folder + '/' + base_foldername))
        shutil.rmtree(results_folder + '/' + base_foldername)
        assert(not os.path.exists(results_folder + '/' + base_foldername))


if __name__ == '__main__':

    delete_output_folders = False

    run_experiment(delete_output_folders)
