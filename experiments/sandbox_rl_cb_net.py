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
from math import pi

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

def run_one_sim():
    skip_steps = 0 * 23400
    num_processes = 1

    NUMSRC = 160 * 1
    NUMRSVR = 12000 * 1
    NUMSINK = 800 * 1

    detailed_short_sim = False

    if False: # good sim:
        max_time = 19000
        time_train = 2000
        time_run = 1000
        t_predict = 16
        embedding_d = 1
        embedding_m = NUMSRC

        signal_period = 16

        training_threshold_ratio = 0.00
        trading_sink_unit_diff_threshold = 100

        raster_plot_src = 0
        raster_plot_rsvr = 0
        raster_plot_sink = 0

        plot_every_k_steps = 500


    if detailed_short_sim:
        max_time = 3005
        time_train = 2000
        time_run = 1000
        t_predict = 16
        embedding_d = 2
        embedding_m = NUMSRC

        signal_period = 16

        training_threshold_ratio = 0.00
        trading_sink_unit_diff_threshold = 100

        raster_plot_src = 1
        raster_plot_rsvr = 0
        raster_plot_sink = 1

        plot_every_k_steps = 20
    else:
        max_time = 23400 * 6 #19000
        time_train = 2000
        time_run = 1000
        t_predict = 8
        embedding_d = 3
        embedding_m = NUMSRC

        signal_period = 16

        training_threshold_ratio = 0.00
        trading_sink_unit_diff_threshold = 100

        raster_plot_src = 0
        raster_plot_rsvr = 0
        raster_plot_sink = 0

        plot_every_k_steps = 500

    start_t = t_predict + embedding_m * embedding_d

    batch_analysis_name = 'cb_net_alg_batch_test'

    interface_classnames_list = ['interface_historical.InterfaceHistorical']
    interface_params_dicts_list = [{'use_commissions': False, 'trading_delay': 1, 'spread': 0.0}]
    #interface_params_dicts_list = [{'use_commissions': True, 'trading_delay': 1, 'spread': 0.08}]

    data_source_classnames_list = ['data_source_file.DataSourceFile']
    #data_source_params_dicts_list = [{'data_file_list': ['DATA/AAPL_20_days'], 'skip_steps': skip_steps, 'start_t': start_t, 'filter_period': signal_period}]
    #data_source_params_dicts_list = [{'data_file_list': ['DATA/options/IWM/IWM__7_days.dat'], 'skip_steps': skip_steps, 'start_t': start_t, 'filter_period': signal_period}]
    data_source_params_dicts_list = [{'data_file_list': ['DATA/example_time_series/IWM__7_days.dat_filtered_32.dat'], 'skip_steps': skip_steps, 'start_t': start_t, 'filter_period': signal_period}]

    #data_source_params_dicts_list = [{'data_file_list': ['DATA/ABT_21_days', 'DATA/ESRX_21_days',
    #                                                     'DATA/HLF_21_days', 'DATA/HOLX_21_days',
    #                                                     'DATA/JNJ_21_days', 'DATA/MRK_21_days',
    #                                                     'DATA/PFE_21_days'], 'skip_steps': 2 * 23400, 'start_t': start_t, 'filter_period': signal_period}]

    #data_source_params_dicts_list = [{'data_file_list': ['DATA/example_time_series/MackyG17.dat'], 'skip_steps': skip_steps, 'start_t': start_t, 'filter_period': signal_period}]
    #data_source_params_dicts_list = [{'data_file_list': ['DATA/example_time_series/EXPTQP3.DAT'], 'skip_steps': skip_steps, 'start_t': start_t, 'filter_period': signal_period}]
    #data_source_classnames_list = ['data_source_sum_of_sines.DataSourceSumOfSines']
    #data_source_params_dicts_list = [{'amplitude_list': [1.0, 0.5], 'period_list': [signal_period, signal_period * 2], 'phase_list': [0.0, 121.17], 'num_points': max_time * 2, 'offset': 2.00, 'start_t': start_t}]

    algorithm_classnames_list = ['cb_net_alg.CBNetAlgorithm']
    algorithm_params_dicts_list = [{'training_threshold_ratio': training_threshold_ratio, 'trading_sink_unit_diff_threshold': trading_sink_unit_diff_threshold,
                                    'NUMSRC': NUMSRC, 'NUMRSVR': NUMRSVR, 'NUMSINK': NUMSINK,
                                    'embedding_m': embedding_m, 'embedding_d': embedding_d, 'time_train': time_train, 'time_run': time_run, 't_predict': t_predict,
                                    'raster_plot_src': raster_plot_src, 'raster_plot_rsvr': raster_plot_rsvr, 'raster_plot_sink': raster_plot_sink, 'plot_every_k_steps': plot_every_k_steps,
                                    'trading_index': 0}]

    batch_analysis = BatchAnalysis(batch_analysis_name,
                                   data_source_classnames_list, data_source_params_dicts_list,
                                   algorithm_classnames_list, algorithm_params_dicts_list,
                                   interface_classnames_list, interface_params_dicts_list,
                                   max_time)

    batch_analysis_foldername = batch_analysis.run(num_processes)
    print 'Analysis finished, foldername: ' + str(batch_analysis_foldername)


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

if __name__ == '__main__':

    #run_batch_analysis()
    run_one_sim()
