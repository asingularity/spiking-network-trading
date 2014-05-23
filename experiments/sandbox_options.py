# -*- coding: utf-8 -*-

# import pymysql as sql
# conn = sql.connect (host = "10.0.1.7", port = 3306, user = "remoteuser", passwd = "make34money4644", db = "money")

import os
#import pickle

from net.net_utils.set_results_folder import results_folder
from net.options_data_sources.options_data_source_historical_mysql import OptionsDataSourceHistoricalMysql
from net.options_interfaces.options_interface_historical import OptionsInterfaceHistorical
from net.options_strategies.options_parallel_encoder_strategy import OptionsCheatingStrategy, OptionsParallelEncoderStrategy
from net.options_systems.options_system import OptionsSystem

# need new base classes, with derived classes:
#    OptionsDataSource
#        OptionsDataSourceHistoricalMysql
#    OptionsInterface
#        OptionsInterfaceHistorical
#    OptionsStrategy
#        OptionsParallelEncoderStrategy
#    OptionsSystem


def run_trial(timescale_factor, base_foldername):
    data_source = OptionsDataSourceHistoricalMysql(params_dict={'date_start': '2014-05-14', 'date_end': '2014-05-15'})
    # need an analysis that shows for the above set of data what the available options are - chart or graph. how many options above, below the stock price

    # how should we specify spread? it changes for every option...
    # can we derive spread as a function of high, low?
    # we also have to handle missing data (query returns nothing) - either skip this trade, or assume price same as last price?

    interface = OptionsInterfaceHistorical(data_source=data_source,
                                           params_dict={'include_commissions': True, 'include_spread': True, 'trading_delay': 1})

    use_cheating_strategy = True
    timescale_factor = timescale_factor
    num_units = 100
    weight_factor = 4.0  # 2.0

    # should the strategy check for enough data (options surrounding stock price over requested data length) to execute the strategy?

    if use_cheating_strategy:
        strategy = OptionsCheatingStrategy(data_source=data_source,
                                           params_dict={'base_symbol': 'IWM', 'ratio_trigger': 1.001})
    else:
        strategy = OptionsParallelEncoderStrategy(data_source=data_source,
                                                  params_dict={'base_symbol': 'IWM', 'bandwidth': (20.0 / 1024.0) * 0.025 * timescale_factor,
                                                               'num_units': num_units, 'input_weight': 1.0,
                                                               'min_inter_weight': -0.01 * 0.25 * weight_factor * (100.0 / float(num_units)),
                                                               'max_inter_weight': 0.0, 'pulse_rate': 2.0 * (20.0 / 1024.0) * 0.025 * timescale_factor,
                                                               'max_deriv': 0.0005 * 0.25 * timescale_factor})

    trading_sys = OptionsSystem(data_source=data_source, interface=interface, strategy=strategy, base_output_folder_name=base_foldername, output_folder_name=None)
    sys_foldername = trading_sys.run()
    assert os.path.exists(results_folder + '/' + base_foldername + '/' + sys_foldername + '/trading_stats.dat')

    #f = open(results_folder + '/' + base_foldername + '/' + sys_foldername + '/trading_stats.dat', 'r')
    #trading_stats = pickle.load(f)
    #f.close()


def run_data_source_test(base_foldername):
    '''
        steps through database and plots data at the end
    '''

    data_source = OptionsDataSourceHistoricalMysql(params_dict={'date_start': '2014-05-14', 'date_end': '2014-05-15'})


if __name__ == '__main__':
    base_foldername = 'sandbox_options'

    run_data_source_test(base_foldername=base_foldername)
    #run_trial(timescale_factor=0.25, base_foldername=base_foldername)
    #run_trial(timescale_factor=0.25 * 0.25, base_foldername=base_foldername)
