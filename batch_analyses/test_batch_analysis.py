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

def test_batch_analysis_cheating_alg_with_random_walk_data():
    
    batch_analysis_name = 'cheating_alg_with_random_walk_data'
    
    data_source_classnames_list = ['data_source_random_walk.DataSourceRandomWalk']
    data_source_params_dicts_list = [{'walk_drift' : 0.01}]
    
    algorithm_classnames_list = ['cheating_algorithm.CheatingAlgorithm',
                                 'cheating_algorithm.CheatingAlgorithm']
    
    algorithm_params_dicts_list = [{'trading_index' : 0, 'steps_ahead' : 128, 'seek_ratio' : 0.002},
                                   {'trading_index' : 0, 'steps_ahead' : 128, 'seek_ratio' : 0.002}]
    
    interface_classnames_list = ['interface_historical.InterfaceHistorical']
    interface_params_dicts_list = [{'use_commissions' : False}]
    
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
    assert abs((trading_stats['prod_ratios'] - desired_prod) / desired_prod) < 1.0e-8
    
    run_foldername = 'alg_1_ds_0_intf_0'
    f = open(results_folder + '/' + batch_analysis_foldername + '/' + run_foldername + '/trading_stats.dat', 'r')
    trading_stats = pickle.load(f)
    f.close()
    desired_prod = 1.59715977867
    assert abs((trading_stats['prod_ratios'] - desired_prod) / desired_prod) < 1.0e-8
    
    
    assert(os.path.exists(results_folder + '/' + batch_analysis_foldername))
    shutil.rmtree(results_folder + '/' + batch_analysis_foldername)
    assert(not os.path.exists(results_folder + '/' + batch_analysis_foldername))
        
def test_batch_analysis_encoders_network_with_data_file():
    pass


if __name__ == '__main__':
    test_batch_analysis_cheating_alg_with_random_walk_data()
    test_batch_analysis_encoders_network_with_data_file()
