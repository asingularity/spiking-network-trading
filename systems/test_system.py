# -*- coding: utf-8 -*-

import os
import numpy as np
import shutil
import pickle

from net.systems.system import System
from net.data_sources.data_source_random_walk import DataSourceRandomWalk
from net.data_sources.data_source_file import DataSourceFile
from net.algorithms.parallel_encoder_zero_crossing_algorithm import ParallelEncoderZeroCrossingAlgorithm
from net.algorithms.cheating_algorithm import CheatingAlgorithm
from net.interfaces.interface_historical import InterfaceHistorical
from net.net_utils.set_results_folder import results_folder


# set random seeds for reproducibility
import random
random.seed(0)
np.random.seed(0)


def test_system_with_no_base_folder():
    system_foldername = _run_example_system(base_foldername=None, desired_prod=1.62994814816)

    assert(os.path.exists(results_folder + '/' + system_foldername))
    shutil.rmtree(results_folder + '/' + system_foldername)
    assert(not os.path.exists(results_folder + '/' + system_foldername))


def test_system_with_base_folder():
    assert(not os.path.exists(results_folder + '/hello'))
    os.mkdir(results_folder + '/hello')
    system_foldername = _run_example_system(base_foldername='hello', desired_prod=1.59715977867)
    assert(os.path.exists(results_folder + '/hello/' + system_foldername))

    shutil.rmtree(results_folder + '/hello')

    assert(not os.path.exists(results_folder + '/hello/' + system_foldername))


def test_system_with_data_source_file():
    data_source_1 = DataSourceFile(params_dict = {'data_file_list' : ['DATA/ABT_21_days', 'DATA/ESRX_21_days',
                                    'DATA/HLF_21_days', 'DATA/HOLX_21_days',
                                    'DATA/JNJ_21_days', 'DATA/MRK_21_days',
                                    'DATA/PFE_21_days'], 'skip_steps' : 19 * 23400})

    system_foldername = _run_example_system(base_foldername=None, desired_prod=1.03794987687, data_source=data_source_1)

    assert(os.path.exists(results_folder + '/' + system_foldername))
    shutil.rmtree(results_folder + '/' + system_foldername)
    assert(not os.path.exists(results_folder + '/' + system_foldername))


def test_system_with_parallel_encoders_alg_and_data_file(keep_folder=False, use_commissions=False):
    max_time = 4000 
    
    #1.00374543006 for 4000, 1.0614231435 for 23400
    desired_prod = 1.00374543006
    
    data_source_1 = DataSourceFile(params_dict = {'data_file_list' : ['DATA/ABT_21_days', 'DATA/ESRX_21_days',
                                    'DATA/HLF_21_days', 'DATA/HOLX_21_days',
                                    'DATA/JNJ_21_days', 'DATA/MRK_21_days',
                                    'DATA/PFE_21_days'], 'skip_steps' : 0 * 23400}, max_time=max_time)

    algorithm_1 = ParallelEncoderZeroCrossingAlgorithm(data_source=data_source_1, 
                                                       params_dict = {'trading_index' : 0, 'bandwidth' : (20.0 / 1024.0) * 0.1, 'num_units' : 100,
                                                                      'input_weight' : 1.0, 'min_inter_weight' : -0.01 * 0.25 * 2.0, 
                                                                      'max_inter_weight' : 0.0, 'pulse_rate' : 2.0 * (20.0 / 1024.0) * 0.1,
                                                                      'max_deriv' : 0.0005},
                                                       max_time=max_time) 
    
    system_foldername = _run_example_system(base_foldername=None, desired_prod=desired_prod, data_source=data_source_1, algorithm=algorithm_1, use_commissions=use_commissions)
    
    if not keep_folder:
        assert(os.path.exists(results_folder + '/' + system_foldername))
        shutil.rmtree(results_folder + '/' + system_foldername)
        assert(not os.path.exists(results_folder + '/' + system_foldername))


def _run_example_system(base_foldername, desired_prod, data_source=None, algorithm=None, use_commissions=False):
    '''
    this is an example of a high-level system test with a specific data_source, interface, and algorithm
    by default, every trading system has one data_source, one interface, and one algorithm
        data_source
            may have multiple actual data_indices - for multiple stocks for example
            every data_source type should have a default init()
        interface
            allows buy/sell functionality
            every interface type should have a default init(data_source)
        algorithm
            every algorithm type should have a default init(data_source)
            algorithm can verify that algorithms that require an input dimension > K have at least K data_indices in data_source
    '''
    if data_source is None:
        ds = DataSourceRandomWalk(params_dict = {'walk_drift' : 0.01})
    else:
        ds = data_source

    intf = InterfaceHistorical(data_source=ds, params_dict = {'use_commissions' : use_commissions})

    if algorithm is None:
        alg = CheatingAlgorithm(data_source=ds, params_dict = {'trading_index' : 0, 'steps_ahead' : 128, 'seek_ratio' : 0.002})
    else:
        alg = algorithm

    trading_sys = System(data_source=ds, interface=intf, algorithm=alg, base_output_folder_name=base_foldername, output_folder_name=None)

    sys_foldername = trading_sys.run()

    if base_foldername is None:
        base_foldername = ''

    assert os.path.exists(results_folder + '/' + base_foldername + '/' + sys_foldername + '/trading_stats.dat')

    f = open(results_folder + '/' + base_foldername + '/' + sys_foldername + '/trading_stats.dat', 'r')
    trading_stats = pickle.load(f)
    f.close()

    assert np.prod(trading_sys._interface.ratios) == trading_stats['prod_ratios']
    #print np.prod(trading_sys._interface.ratios)
    
    assert abs((np.prod(trading_sys._interface.ratios) - desired_prod) / desired_prod) < 1.0e-8

    return sys_foldername


if __name__ == '__main__':
    print 'Running: test_system_with_no_base_folder()'
    test_system_with_no_base_folder()
    
    print 'Running: test_system_with_base_folder()'
    test_system_with_base_folder()
    
    print 'Running: test_system_with_data_source_file()'
    test_system_with_data_source_file()
    
    print 'Running: test_system_with_parallel_encoders_alg_and_data_file()'
    test_system_with_parallel_encoders_alg_and_data_file(keep_folder=False, use_commissions=False)
