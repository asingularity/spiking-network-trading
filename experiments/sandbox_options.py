# -*- coding: utf-8 -*-

# import pymysql as sql
# conn = sql.connect (host = "10.0.1.7", port = 3306, user = "remoteuser", passwd = "make34money4644", db = "money")

import os
#import pickle

from net.net_utils.set_results_folder import results_folder
from net.data_sources.data_source_historical_options_mysql import DataSourceHistoricalMysqlOptions
from net.interfaces.interface_historical_options import InterfaceHistoricalOptions
from net.strategies.parallel_encoder_options_strategy import ParallelEncoderStrategyOptions
from net.systems.option_system import SystemOptions

# need new base classes, with derived classes:
#    DataSourceOptions
#        DataSourceHistoricalMysqlOptions
#    InterfaceOptions
#        InterfaceHistoricalOptions
#    StrategyOptions
#        ParallelEncoderStrategyOptions
#    SystemOptions
#        SystemOptions


def run_trial(timescale_factor, base_foldername):
    data_source = DataSourceHistoricalMysqlOptions(params_dict={'symbol': 'IWM', 'date_start': '2014-05-14', 'date_end': '2014-05-15'})
    # need an analysis that shows for the above set of data what the available options are - chart or graph. how many options above, below the stock price

    # how should we specify spread? it changes for every option...
    # can we derive spread as a function of high, low?
    # we also have to handle missing data (query returns nothing) - either skip this trade, or assume price same as last price?

    interface = InterfaceHistoricalOptions(data_source=data_source,
                                           params_dict={'include_commissions': True, 'include_spread': True, 'trading_delay': 1})

    timescale_factor = timescale_factor
    num_units = 100
    weight_factor = 4.0  # 2.0

    # should the strategy check for enough data (options surrounding stock price over requested data length) to execute the strategy?

    strategy = ParallelEncoderStrategyOptions(data_source=data_source,
                                          params_dict={'trading_index': 0, 'bandwidth': (20.0 / 1024.0) * 0.025 * timescale_factor,
                                                       'num_units': num_units, 'input_weight': 1.0,
                                                       'min_inter_weight': -0.01 * 0.25 * weight_factor * (100.0 / float(num_units)),
                                                       'max_inter_weight': 0.0, 'pulse_rate': 2.0 * (20.0 / 1024.0) * 0.025 * timescale_factor,
                                                       'max_deriv': 0.0005 * 0.25 * timescale_factor, 'cancelling_enabled': False})

    trading_sys = SystemOptions(data_source=data_source, interface=interface, strategy=strategy, base_output_folder_name=base_foldername, output_folder_name=None)
    sys_foldername = trading_sys.run()
    assert os.path.exists(results_folder + '/' + base_foldername + '/' + sys_foldername + '/trading_stats.dat')

    #f = open(results_folder + '/' + base_foldername + '/' + sys_foldername + '/trading_stats.dat', 'r')
    #trading_stats = pickle.load(f)
    #f.close()


if __name__ == '__main__':
    run_trial(timescale_factor=0.25)
    run_trial(timescale_factor=0.25 * 0.25)
