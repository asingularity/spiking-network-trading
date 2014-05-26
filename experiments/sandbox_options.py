# -*- coding: utf-8 -*-

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

import shutil
import numpy as np
import os
#import pickle

from net.net_utils.set_results_folder import results_folder
from net.options_data_sources.options_data_source_historical_mysql import OptionsDataSourceHistoricalMysql
from net.options_interfaces.options_interface_historical import OptionsInterfaceHistorical
from net.options_strategies.options_parallel_encoder_strategy import OptionsParallelEncoderStrategy
from net.options_strategies.options_cheating_strategy import OptionsCheatingStrategy
from net.options_systems.options_system import OptionsSystem


def run_trial(base_foldername, date_list):
    max_time_steps=None
    #max_time_steps=23400
    
    use_cheating_strategy = False
    include_commissions = False
    
    data_source = OptionsDataSourceHistoricalMysql(params_dict={'date_list': date_list, 'max_time_steps': max_time_steps})
    # need an analysis that shows for the above set of data what the available options are - chart or graph. how many options above, below the stock price

    # how should we specify spread? it changes for every option...
    # can we derive spread as a function of high, low?
    # we also have to handle missing data (query returns nothing) - either skip this trade, or assume price same as last price?

    interface = OptionsInterfaceHistorical(data_source=data_source,
                                           params_dict={'include_commissions': include_commissions, 'include_spread': True, 'trading_delay': 1})

    # should the strategy check for enough data (options surrounding stock price over requested data length) to execute the strategy?

    if use_cheating_strategy:
        predict_time_steps = 1024
        strategy = OptionsCheatingStrategy(data_source=data_source,
                                           params_dict={'skip_begin_steps': 600, 'skip_end_steps': predict_time_steps + 1,
                                                        'base_symbol': 'IWM', 'ratio_trigger': 1.006,
                                                        'predict_time_steps': int(predict_time_steps), 'trade_options': True,
                                                        'call_strike_price_deviation': 3, 'put_strike_price_deviation': 3})
    else:
        num_units = 1
        weight_factor = 4.0
        #timescale_factor=0.25 #pow(0.25, 1) # max_deriv 0.0005 * 0.25 * timescale_factor
        timescale_factor=1.0
        
        strategy = OptionsParallelEncoderStrategy(data_source=data_source,
                                                  params_dict={'skip_begin_steps': 600,
                                                               'skip_end_steps': 600,
                                                               'base_symbol': 'IWM',
                                                               'trade_options': True,
                                                               'call_strike_price_deviation': 0,
                                                               'put_strike_price_deviation': 0,
                                                               'bandwidth': 0.5 * (20.0 / 1024.0) * 0.025 * timescale_factor,
                                                               'num_units': num_units, 
                                                               'input_weight': 1.0,
                                                               'min_inter_weight': -0.01 * 0.25 * weight_factor * (100.0 / float(num_units)),
                                                               'max_inter_weight': 0.0, 
                                                               'pulse_rate': 0.5 * 2.0 * (20.0 / 1024.0) * 0.025 * timescale_factor,
                                                               'max_deriv': 0.00005 * 0.25 * timescale_factor})

    trading_sys = OptionsSystem(data_source=data_source, interface=interface, strategy=strategy, base_output_folder_name=base_foldername, output_folder_name=None)
    sys_foldername = trading_sys.run()
    assert os.path.exists(results_folder + '/' + base_foldername + '/' + sys_foldername + '/trading_stats.dat')
    
    shutil.copyfile('./net/experiments/sandbox_options.py', results_folder + '/' + base_foldername + '/' + sys_foldername + '/sandbox_options.py')
    
    #f = open(results_folder + '/' + base_foldername + '/' + sys_foldername + '/trading_stats.dat', 'r')
    #trading_stats = pickle.load(f)
    #f.close()


def run_data_source_test(base_foldername, symbol_list, date_list, max_time_steps=None):
    '''
        steps through database and plots data at the end
    '''

    # create base_foldername if not exists
    base_output_folder = results_folder + '/' + base_foldername

    if not os.path.exists(base_output_folder):
        os.mkdir(base_output_folder)

    # initialize data source
    data_source = OptionsDataSourceHistoricalMysql(params_dict={'date_list': date_list, 'max_time_steps': max_time_steps})

    # step and save data for plotting
    data_for_plotting = np.zeros((data_source.get_max_time(), len(symbol_list)))
    new_data = np.zeros(len(symbol_list))
    
    for step in range(data_source.get_max_time()):
        new_data[:] = data_source.get_current_value_list(symbol_list)
        
        for k in range(len(symbol_list)):
            if np.isnan(new_data[k]):
                #if data_source.get_time_step_in_day() > 600:
                print 'missing data: ' + str(data_source._current_date) + ' ' + symbol_list[k] + ' ' + str(data_source.get_time_step_in_day())
            
        data_for_plotting[step, :] = new_data[:]
        if step % 5850 == 0:
            print 'STEP: ' + data_source._current_date + ' ' + str(step)
        data_source.step()

    fig1 = plt.figure(figsize=(20, 10))
    ax1 = fig1.add_subplot(2, 1, 1)
    ax1.plot(data_for_plotting[:, 0])
    if data_for_plotting.shape[1] > 1:
        ax2 = fig1.add_subplot(2, 1, 2)
        ax2.plot(data_for_plotting[:, 1::])
    fig1.savefig(base_output_folder + '/' + 'DataSource_symbol_start_' + str(symbol_list[0]) + '_date_start_' + str(date_list[0]) + '.png', dpi=100)
    plt.close('all')

    

if __name__ == '__main__':
    base_foldername = 'sandbox_options'

    date_list = ['2014-05-14', '2014-05-15', '2014-05-16', '2014-05-19', '2014-05-20', '2014-05-21', '2014-05-22']
    
    symbol_list = ["IWM", "IWM   140621P00106000", "IWM   140621C00106000", "IWM   140621P00107000",
                   "IWM   140621C00107000", "IWM   140621P00108000", "IWM   140621C00108000", 
                   "IWM   140621P00109000", "IWM   140621C00109000", "IWM   140621P00110000",
                   "IWM   140621C00110000", "IWM   140621P00111000", "IWM   140621C00111000",
                   "IWM   140621P00112000", "IWM   140621C00112000", "IWM   140621P00113000", 
                   "IWM   140621C00113000", "IWM   140621P00114000", "IWM   140621C00114000"]
    
    #for date in date_list:
    #    run_data_source_test(base_foldername=base_foldername, symbol_list=['IWM'], date_list=[date])
     
    #run_data_source_test(base_foldername=base_foldername, symbol_list=symbol_list, date_list=date_list)  # , max_time_steps=23400)

    run_trial(base_foldername=base_foldername, date_list=['2014-05-14', '2014-05-15', '2014-05-16', '2014-05-19', '2014-05-20', '2014-05-21', '2014-05-22'])
    #run_trial(timescale_factor=pow(0.25, 3), base_foldername=base_foldername, date_list=['2014-05-14'], max_time_steps=23400)
    
    #run_trial(timescale_factor=0.25, base_foldername=base_foldername, date_list=['2014-05-16', '2014-05-19', '2014-05-20', '2014-05-21', '2014-05-22'])
    #run_trial(timescale_factor=0.25, base_foldername=base_foldername, date_list=['2014-05-19'], max_time_steps=23400)
    
    # '2014-05-14', '2014-05-15',
    #run_trial(timescale_factor=0.25 * 0.25, base_foldername=base_foldername)
