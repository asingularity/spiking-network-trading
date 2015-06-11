# -*- coding: utf-8 -*-

#import os
#import datetime
#import numpy as np

#import matplotlib
#matplotlib.use('Agg')
#import matplotlib.pyplot as plt

#from net.net_utils.set_results_folder import results_folder

from net.batch_analyses.batch_analysis import BatchAnalysis
#from net.net_utils.set_results_folder import results_folder

# use in batch analysis instead
# from multiprocessing import Pool

# define as string for batch analysis instead
# from net.algorithms.au_net_algorithm import AuNetAlgorithm

# what will this do?
# it will test the au_net algorithm on data
# keep batch analysis - test on several data sources (artificial data, and actual stocks)
# can we do multiprocessing in batch analysis?
# need to write net.algorithms.au_net_algorithm
# get rid of algorithm params and put in batch analysis


# how do we make proper subclasses?
#    AuNetPredictionRoutine: takes a signal and creates a prediction, but leaves it up to the algorithm to trade on that.

def run_batch_analysis():
    '''

    '''

    max_time = 23400 * 19
    skip_steps = 0 * 23400
    num_processes = 4

    batch_analysis_name = 'net_EX_STD_ESN_test1'

    interface_classnames_list = ['interface_historical.InterfaceHistorical']
    interface_params_dicts_list = [{'use_commissions': False, 'trading_delay': 1, 'spread': 0.08}]

    data_source_classnames_list = ['data_source_file.DataSourceFile']
    data_source_params_dicts_list = [{'data_file_list': ['DATA/AAPL_20_days'], 'skip_steps': skip_steps}]

    algorithm_classnames_list = ['predict_algorithms.data_predict_algorithm.DataPredictAlgorithm',
                                 'predict_algorithms.data_predict_algorithm.DataPredictAlgorithm',
                                 'predict_algorithms.data_predict_algorithm.DataPredictAlgorithm',
                                 'predict_algorithms.data_predict_algorithm.DataPredictAlgorithm',

                                 'predict_algorithms.data_predict_algorithm.FilteredDataPredictAlgorithmm',
                                 'predict_algorithms.data_predict_algorithm.FilteredDataPredictAlgorithm',
                                 'predict_algorithms.data_predict_algorithm.FilteredDataPredictAlgorithm',
                                 'predict_algorithms.data_predict_algorithm.FilteredDataPredictAlgorithm']

    algorithm_params_dicts_list = [{'trading_threshold_ratio': 0.001,
                                    'prediction_routine': 'au_net_prediction_routine.AuNetPredictionRoutine',
                                    'predict_steps_ahead': 256, 'embedding_m': 16, 'embedding_d': 16,
                                    'training_window_steps': 256, 'steps_between_training': 128,
                                    'net_type': 'EX_STD_ESN'},
                                   {'trading_threshold_ratio': 0.001,
                                    'prediction_routine': 'au_net_prediction_routine.AuNetPredictionRoutine',
                                    'predict_steps_ahead': 256, 'embedding_m': 16, 'embedding_d': 16,
                                    'training_window_steps': 512, 'steps_between_training': 256,
                                    'net_type': 'EX_STD_ESN'},
                                   {'trading_threshold_ratio': 0.001,
                                    'prediction_routine': 'au_net_prediction_routine.AuNetPredictionRoutine',
                                    'predict_steps_ahead': 256, 'embedding_m': 16, 'embedding_d': 16,
                                    'training_window_steps': 1024, 'steps_between_training': 512,
                                    'net_type': 'EX_STD_ESN'},
                                   {'trading_threshold_ratio': 0.001,
                                    'prediction_routine': 'au_net_prediction_routine.AuNetPredictionRoutine',
                                    'predict_steps_ahead': 256, 'embedding_m': 16, 'embedding_d': 16,
                                    'training_window_steps': 2048, 'steps_between_training': 1024,
                                    'net_type': 'EX_STD_ESN'},

                                   {'filter_type': 'sine', 'filter_length': 1024,
                                    'prediction_routine': 'au_net_prediction_routine.AuNetPredictionRoutine',
                                    'predict_steps_ahead': 256, 'embedding_m': 16, 'embedding_d': 16,
                                    'training_window_steps': 256, 'steps_between_training': 128,
                                    'net_type': 'EX_STD_ESN'},
                                   {'filter_type': 'sine', 'filter_length': 1024,
                                    'prediction_routine': 'au_net_prediction_routine.AuNetPredictionRoutine',
                                    'predict_steps_ahead': 256, 'embedding_m': 16, 'embedding_d': 16,
                                    'training_window_steps': 512, 'steps_between_training': 256,
                                    'net_type': 'EX_STD_ESN'},
                                   {'filter_type': 'sine', 'filter_length': 1024,
                                    'prediction_routine': 'au_net_prediction_routine.AuNetPredictionRoutine',
                                    'predict_steps_ahead': 256, 'embedding_m': 16, 'embedding_d': 16,
                                    'training_window_steps': 1024, 'steps_between_training': 512,
                                    'net_type': 'EX_STD_ESN'},
                                   {'filter_type': 'sine', 'filter_length': 1024,
                                    'prediction_routine': 'au_net_prediction_routine.AuNetPredictionRoutine',
                                    'predict_steps_ahead': 256, 'embedding_m': 16, 'embedding_d': 16,
                                    'training_window_steps': 2048, 'steps_between_training': 1024,
                                    'net_type': 'EX_STD_ESN'}]

    batch_analysis = BatchAnalysis(batch_analysis_name,
                                   data_source_classnames_list, data_source_params_dicts_list,
                                   algorithm_classnames_list, algorithm_params_dicts_list,
                                   interface_classnames_list, interface_params_dicts_list,
                                   max_time)

    batch_analysis_foldername = batch_analysis.run(num_processes)
    print 'Analysis finished, foldername: ' + str(batch_analysis_foldername)


def run_batch_analysis_small():
    '''

    '''

    max_time = 23400 * 1
    skip_steps = 0 * 23400
    num_processes = 2

    batch_analysis_name = 'net_EX_STD_ESN_test1'

    interface_classnames_list = ['interface_historical.InterfaceHistorical']
    interface_params_dicts_list = [{'use_commissions': False, 'trading_delay': 1, 'spread': 0.0}]

    data_source_classnames_list = ['data_source_file.DataSourceFile']
    data_source_params_dicts_list = [{'data_file_list': ['DATA/AAPL_20_days'], 'skip_steps': skip_steps}]

    algorithm_classnames_list = ['predict_algorithms.data_predict_algorithm.DataPredictAlgorithm']

    algorithm_params_dicts_list = [{'trading_threshold_ratio': 0.001,
                                    'prediction_routine': 'au_net_prediction_routine.AuNetPredictionRoutine',
                                    'predict_steps_ahead': 256, 'embedding_m': 16, 'embedding_d': 16,
                                    'training_window_steps': 256, 'steps_between_training': 128,
                                    'net_type': 'EX_STD_ESN'}]

    batch_analysis = BatchAnalysis(batch_analysis_name,
                                   data_source_classnames_list, data_source_params_dicts_list,
                                   algorithm_classnames_list, algorithm_params_dicts_list,
                                   interface_classnames_list, interface_params_dicts_list,
                                   max_time)

    batch_analysis_foldername = batch_analysis.run(num_processes)
    print 'Analysis finished, foldername: ' + str(batch_analysis_foldername)


if __name__ == '__main__':

    run_batch_analysis_small()
