# -*- coding: utf-8 -*-
import shutil
import os
import pickle

from net.batch_analyses.batch_analysis import BatchAnalysis
from net.net_utils.set_results_folder import results_folder

# set random seeds for reproducibility
import random
import numpy as np
random.seed(0)
np.random.seed(0)

assertions_on = True


def test_batch_analysis_cheating_alg_with_random_walk_data(keep_folder=False):

    batch_analysis_name = 'cheating_alg_with_random_walk_data'

    data_source_classnames_list = ['data_source_random_walk.DataSourceRandomWalk']
    data_source_params_dicts_list = [{'walk_drift' : 0.01}]

    algorithm_classnames_list = ['cheating_algorithm.CheatingAlgorithm',
                                 'cheating_algorithm.CheatingAlgorithm',
                                 'cheating_algorithm.CheatingAlgorithm',
                                 'cheating_algorithm.CheatingAlgorithm']

    algorithm_params_dicts_list = [{'trading_index' : 0, 'steps_ahead' : 128, 'seek_ratio' : 0.002},
                                   {'trading_index' : 0, 'steps_ahead' : 128, 'seek_ratio' : 0.002},
                                   {'trading_index' : 0, 'steps_ahead' : 256, 'seek_ratio' : 0.002},
                                   {'trading_index' : 0, 'steps_ahead' : 128, 'seek_ratio' : 0.001}]

    interface_classnames_list = ['interface_historical.InterfaceHistorical']
    interface_params_dicts_list = [{'use_commissions': False, 'trading_delay': 0}]

    max_time = 23400

    batch_analysis = BatchAnalysis(batch_analysis_name,
                                   data_source_classnames_list, data_source_params_dicts_list,
                                   algorithm_classnames_list, algorithm_params_dicts_list,
                                   interface_classnames_list, interface_params_dicts_list,
                                   max_time)
    batch_analysis_foldername = batch_analysis.run()

    run_foldername = 'alg_0_ds_0_intf_0'
    f = open(results_folder + '/' + batch_analysis_foldername + '/' + run_foldername + '/trading_stats.dat', 'r')
    trading_stats = pickle.load(f)
    f.close()
    desired_prod = 1.62994814816
    if assertions_on:
        assert abs((trading_stats['prod_ratios'] - desired_prod) / desired_prod) < 1.0e-8
    else:
        print abs((trading_stats['prod_ratios'] - desired_prod) / desired_prod)

    run_foldername = 'alg_1_ds_0_intf_0'
    f = open(results_folder + '/' + batch_analysis_foldername + '/' + run_foldername + '/trading_stats.dat', 'r')
    trading_stats = pickle.load(f)
    f.close()
    desired_prod = 1.59715977867
    if assertions_on:
        assert abs((trading_stats['prod_ratios'] - desired_prod) / desired_prod) < 1.0e-8
    else:
        print abs((trading_stats['prod_ratios'] - desired_prod) / desired_prod)

    run_foldername = 'alg_2_ds_0_intf_0'
    f = open(results_folder + '/' + batch_analysis_foldername + '/' + run_foldername + '/trading_stats.dat', 'r')
    trading_stats = pickle.load(f)
    f.close()
    desired_prod = 1.33999795916
    if assertions_on:
        assert abs((trading_stats['prod_ratios'] - desired_prod) / desired_prod) < 1.0e-8
    else:
        print abs((trading_stats['prod_ratios'] - desired_prod) / desired_prod)

    run_foldername = 'alg_3_ds_0_intf_0'
    f = open(results_folder + '/' + batch_analysis_foldername + '/' + run_foldername + '/trading_stats.dat', 'r')
    trading_stats = pickle.load(f)
    f.close()
    desired_prod = 1.52132518547
    if assertions_on:
        assert abs((trading_stats['prod_ratios'] - desired_prod) / desired_prod) < 1.0e-8
    else:
        print abs((trading_stats['prod_ratios'] - desired_prod) / desired_prod)

    assert(os.path.exists(results_folder + '/' + batch_analysis_foldername))

    if not keep_folder:
        shutil.rmtree(results_folder + '/' + batch_analysis_foldername)
        assert(not os.path.exists(results_folder + '/' + batch_analysis_foldername))


def test_batch_analysis_encoders_network_with_file_data(keep_folder=False):
    batch_analysis_name = 'encoder_network_alg_with_file_data'
    max_time = 4001

    data_source_classnames_list = ['data_source_file.DataSourceFile']
    data_source_params_dicts_list = [{'data_file_list' : ['DATA/ABT_21_days', 'DATA/ESRX_21_days',
                                    'DATA/HLF_21_days', 'DATA/HOLX_21_days',
                                    'DATA/JNJ_21_days', 'DATA/MRK_21_days',
                                    'DATA/PFE_21_days'], 'skip_steps' : 0 * 23400}]

    algorithm_classnames_list = ['parallel_encoder_zero_crossing_algorithm.ParallelEncoderZeroCrossingAlgorithm',
                                 'parallel_encoder_zero_crossing_algorithm.ParallelEncoderZeroCrossingAlgorithm',
                                 'parallel_encoder_zero_crossing_algorithm.ParallelEncoderZeroCrossingAlgorithm']

    algorithm_params_dicts_list = [{'trading_index' : 0, 'bandwidth' : (20.0 / 1024.0) * 0.1, 'num_units' : 100,
                                    'input_weight' : 1.0, 'min_inter_weight' : -0.01 * 0.25 * 2.0,
                                    'max_inter_weight' : 0.0, 'pulse_rate' : 2.0 * (20.0 / 1024.0) * 0.1,
                                    'max_deriv' : 0.0005},
                                   {'trading_index' : 0, 'bandwidth' : (20.0 / 1024.0) * 0.1, 'num_units' : 200,
                                    'input_weight' : 1.0, 'min_inter_weight' : -0.01 * 0.25 * 1.0,
                                    'max_inter_weight' : 0.0, 'pulse_rate' : 2.0 * (20.0 / 1024.0) * 0.1,
                                    'max_deriv' : 0.0005},
                                   {'trading_index' : 0, 'bandwidth' : (20.0 / 1024.0) * 0.1, 'num_units' : 400,
                                    'input_weight' : 1.0, 'min_inter_weight' : -0.01 * 0.25 * 0.5,
                                    'max_inter_weight' : 0.0, 'pulse_rate' : 2.0 * (20.0 / 1024.0) * 0.1,
                                    'max_deriv' : 0.0005}]

    interface_classnames_list = ['interface_historical.InterfaceHistorical']
    interface_params_dicts_list = [{'use_commissions': False, 'trading_delay': 0}]

    batch_analysis = BatchAnalysis(batch_analysis_name,
                                   data_source_classnames_list, data_source_params_dicts_list,
                                   algorithm_classnames_list, algorithm_params_dicts_list,
                                   interface_classnames_list, interface_params_dicts_list,
                                   max_time)
    batch_analysis_foldername = batch_analysis.run()

    run_foldername = 'alg_0_ds_0_intf_0'
    f = open(results_folder + '/' + batch_analysis_foldername + '/' + run_foldername + '/trading_stats.dat', 'r')
    trading_stats = pickle.load(f)
    f.close()
    desired_prod = 1.00374543006
    #print trading_stats['prod_ratios']
    if assertions_on:
        assert abs((trading_stats['prod_ratios'] - desired_prod) / desired_prod) < 1.0e-8
    else:
        print abs((trading_stats['prod_ratios'] - desired_prod) / desired_prod)

    run_foldername = 'alg_1_ds_0_intf_0'
    f = open(results_folder + '/' + batch_analysis_foldername + '/' + run_foldername + '/trading_stats.dat', 'r')
    trading_stats = pickle.load(f)
    f.close()
    desired_prod = 1.00627322544
    #print trading_stats['prod_ratios']
    if assertions_on:
        assert abs((trading_stats['prod_ratios'] - desired_prod) / desired_prod) < 1.0e-8
    else:
        print abs((trading_stats['prod_ratios'] - desired_prod) / desired_prod)

    run_foldername = 'alg_2_ds_0_intf_0'
    f = open(results_folder + '/' + batch_analysis_foldername + '/' + run_foldername + '/trading_stats.dat', 'r')
    trading_stats = pickle.load(f)
    f.close()
    desired_prod = 1.0050181525
    #print trading_stats['prod_ratios']
    if assertions_on:
        assert abs((trading_stats['prod_ratios'] - desired_prod) / desired_prod) < 1.0e-8
    else:
        print abs((trading_stats['prod_ratios'] - desired_prod) / desired_prod)

    assert(os.path.exists(results_folder + '/' + batch_analysis_foldername))

    if not keep_folder:
        shutil.rmtree(results_folder + '/' + batch_analysis_foldername)
        assert(not os.path.exists(results_folder + '/' + batch_analysis_foldername))

if __name__ == '__main__':
    test_batch_analysis_cheating_alg_with_random_walk_data(keep_folder=False)
    test_batch_analysis_encoders_network_with_file_data(keep_folder=False)
