

import pickle

from net.batch_analyses.batch_analysis import BatchAnalysis
from net.net_utils.set_results_folder import results_folder

# set random seeds for reproducibility
import random
import numpy as np
random.seed(0)
np.random.seed(0)

if __name__ == '__main__':
    # set up and run an experiment
    # set it up so we can append to param_dicts_list
    
    
    batch_analysis_name = 'encoder_network_alg_with_file_data'
    max_time = 23400 * 5
    
    data_source_classnames_list = ['data_source_file.DataSourceFile']
    
    # data_source_params_dicts_list = [{'data_file_list' : ['DATA/ABT_21_days', 'DATA/ESRX_21_days',
    #                                     'DATA/HLF_21_days', 'DATA/HOLX_21_days',
    #                                     'DATA/JNJ_21_days', 'DATA/MRK_21_days',
    #                                     'DATA/PFE_21_days'], 'skip_steps' : 0 * 23400}]
    #     
    
    #data_source_params_dicts_list = [{'data_file_list' : ['DATA/SPY_20_days'], 'skip_steps' : 2 * 23400}]
    
    data_source_params_dicts_list = [{'data_file_list' : ['DATA/AAPL_20_days'], 'skip_steps' : 0 * 23400}]
    
    algorithm_classnames_list = ['parallel_encoder_zero_crossing_algorithm.ParallelEncoderZeroCrossingAlgorithm',
                                 'parallel_encoder_zero_crossing_algorithm.ParallelEncoderZeroCrossingAlgorithm',
                                 'parallel_encoder_zero_crossing_algorithm.ParallelEncoderZeroCrossingAlgorithm',
                                 'parallel_encoder_zero_crossing_algorithm.ParallelEncoderZeroCrossingAlgorithm',
                                 'parallel_encoder_zero_crossing_algorithm.ParallelEncoderZeroCrossingAlgorithm',
                                 'parallel_encoder_zero_crossing_algorithm.ParallelEncoderZeroCrossingAlgorithm',
                                 'parallel_encoder_zero_crossing_algorithm.ParallelEncoderZeroCrossingAlgorithm',
                                 'parallel_encoder_zero_crossing_algorithm.ParallelEncoderZeroCrossingAlgorithm',
                                 'parallel_encoder_zero_crossing_algorithm.ParallelEncoderZeroCrossingAlgorithm',
                                 'parallel_encoder_zero_crossing_algorithm.ParallelEncoderZeroCrossingAlgorithm']
    
    algorithm_params_dicts_list = [
                                   {'trading_index' : 0, 'bandwidth' : (20.0 / 1024.0) * 0.0125, 'num_units' : 25,
                                    'input_weight' : 1.0, 'min_inter_weight' : -0.01 * 0.25 * 10.0, 
                                    'max_inter_weight' : 0.0, 'pulse_rate' : 2.0 * (20.0 / 1024.0) * 0.0125,
                                    'max_deriv' : 0.0005/16},
                                   {'trading_index' : 0, 'bandwidth' : (20.0 / 1024.0) * 0.0125, 'num_units' : 25,
                                    'input_weight' : 1.0, 'min_inter_weight' : -0.01 * 0.25 * 10.0, 
                                    'max_inter_weight' : 0.0, 'pulse_rate' : 2.0 * (20.0 / 1024.0) * 0.0125,
                                    'max_deriv' : 0.0005/8},
                                   {'trading_index' : 0, 'bandwidth' : (20.0 / 1024.0) * 0.0125, 'num_units' : 25,
                                    'input_weight' : 1.0, 'min_inter_weight' : -0.01 * 0.25 * 10.0, 
                                    'max_inter_weight' : 0.0, 'pulse_rate' : 2.0 * (20.0 / 1024.0) * 0.0125,
                                    'max_deriv' : 0.0005/4},
                                   {'trading_index' : 0, 'bandwidth' : (20.0 / 1024.0) * 0.0125, 'num_units' : 25,
                                    'input_weight' : 1.0, 'min_inter_weight' : -0.01 * 0.25 * 10.0, 
                                    'max_inter_weight' : 0.0, 'pulse_rate' : 2.0 * (20.0 / 1024.0) * 0.0125,
                                    'max_deriv' : 0.0005/2},
                                   {'trading_index' : 0, 'bandwidth' : (20.0 / 1024.0) * 0.0125, 'num_units' : 25,
                                    'input_weight' : 1.0, 'min_inter_weight' : -0.01 * 0.25 * 10.0, 
                                    'max_inter_weight' : 0.0, 'pulse_rate' : 2.0 * (20.0 / 1024.0) * 0.0125,
                                    'max_deriv' : 0.0005}, # ORIGINAL
                                   {'trading_index' : 0, 'bandwidth' : (20.0 / 1024.0) * 0.0125, 'num_units' : 25,
                                    'input_weight' : 1.0, 'min_inter_weight' : -0.01 * 0.25 * 10.0, 
                                    'max_inter_weight' : 0.0, 'pulse_rate' : 2.0 * (20.0 / 1024.0) * 0.0125,
                                    'max_deriv' : 0.0005*2},
                                   {'trading_index' : 0, 'bandwidth' : (20.0 / 1024.0) * 0.0125, 'num_units' : 25,
                                    'input_weight' : 1.0, 'min_inter_weight' : -0.01 * 0.25 * 10.0, 
                                    'max_inter_weight' : 0.0, 'pulse_rate' : 2.0 * (20.0 / 1024.0) * 0.0125,
                                    'max_deriv' : 0.0005*4},
                                   {'trading_index' : 0, 'bandwidth' : (20.0 / 1024.0) * 0.0125, 'num_units' : 25,
                                    'input_weight' : 1.0, 'min_inter_weight' : -0.01 * 0.25 * 10.0, 
                                    'max_inter_weight' : 0.0, 'pulse_rate' : 2.0 * (20.0 / 1024.0) * 0.0125,
                                    'max_deriv' : 0.0005*8},
                                   {'trading_index' : 0, 'bandwidth' : (20.0 / 1024.0) * 0.0125, 'num_units' : 25,
                                    'input_weight' : 1.0, 'min_inter_weight' : -0.01 * 0.25 * 10.0, 
                                    'max_inter_weight' : 0.0, 'pulse_rate' : 2.0 * (20.0 / 1024.0) * 0.0125,
                                    'max_deriv' : 0.0005*16},
                                   {'trading_index' : 0, 'bandwidth' : (20.0 / 1024.0) * 0.0125, 'num_units' : 25,
                                    'input_weight' : 1.0, 'min_inter_weight' : -0.01 * 0.25 * 10.0, 
                                    'max_inter_weight' : 0.0, 'pulse_rate' : 2.0 * (20.0 / 1024.0) * 0.0125,
                                    'max_deriv' : 0.0005*32}
                                    ]
    
    interface_classnames_list = ['interface_historical.InterfaceHistorical']
    interface_params_dicts_list = [{'use_commissions' : False}]
    
    batch_analysis = BatchAnalysis(batch_analysis_name,
                                   data_source_classnames_list, data_source_params_dicts_list,
                                   algorithm_classnames_list, algorithm_params_dicts_list, 
                                   interface_classnames_list, interface_params_dicts_list,
                                   max_time)
    
    batch_analysis_foldername = batch_analysis.run()
    