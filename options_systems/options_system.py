# -*- coding: utf-8 -*-

import os
import numpy as np

import datetime
from net.net_utils.set_results_folder import results_folder
import pickle


class OptionsSystem(object):
    '''
    MUST contain these and only these:
        data_source
        interface
        algorithm

    run must have:
        while loop:
            data_source.step()
            action_list, symbol_list = strategy.step()
            if action_list is not None:
                interface.execute(action_list, symbol_list)
    '''

    def __init__(self, data_source, interface, strategy, base_output_folder_name=None, output_folder_name=None):
        self._data_source = data_source
        self._interface = interface
        self._strategy = strategy

        if output_folder_name is None:
            output_folder_name = str(datetime.datetime.now()).replace(' ', '_').replace(':', '_')

        # if base_output_folder_name is None: exclude this level of heirarchy
        if base_output_folder_name is None:
            base_output_folder_name = ''

        base_output_folder = results_folder + '/' + base_output_folder_name
        output_folder = results_folder + '/' + base_output_folder_name + '/' + output_folder_name

        if not os.path.exists(base_output_folder):
            os.mkdir(base_output_folder)

        if not os.path.exists(output_folder):
            os.mkdir(output_folder)

        self._base_output_folder_name = base_output_folder_name
        self._base_output_folder = base_output_folder
        self._output_folder_name = output_folder_name
        self._output_folder = output_folder

        self._data_source.set_output_folder(output_folder)
        self._interface.set_output_folder(output_folder)
        self._strategy.set_output_folder(output_folder)

        self.t = 0

    def run(self, run_time=None):
        run_time_max = self._data_source.get_max_time()
        if run_time is None:
            run_time = run_time_max
        else:
            run_time = min(run_time_max, run_time)
        self._run_time = run_time

        for dt in range(0, run_time):
            #action_list, symbol_list = self._strategy.step(self._interface.get_holding_symbols_list(), self._interface.get_holding_positions_list(), self._interface.get_holding_times_list())
            action_list, symbol_list, close_all = self._strategy.step(self._interface.get_positions_dict(), self._interface.get_holding_symbols_list())
            if action_list is not None:
                self._interface.execute(action_list, symbol_list, close_all)
            self._data_source.step()
            self.t += 1

            if self.t % 5850 == 0:
                print 't: ' + str(self.t)
                self._interface.finalize_outputs()
            
            if self.t % 23400 == 0:
                self._strategy.finalize_outputs()
            
        # in interface, symbol_list=None by default, and if it is none, check for "close_all"
        self._interface.execute(action_list=[], symbol_list=[], close_all=True)

        self._interface.finalize_outputs()
        self._strategy.finalize_outputs()

        ratios = np.array(self._interface._ratios)

        trading_stats = {}
        if len(ratios) > 0:
            trading_stats['num_rt_trades'] = len(ratios)
            trading_stats['mean_ratios'] = np.mean(ratios)

            # this has to be cumulative (average of ratios for a given set of parallel trades, multiply these averages over time)
            trading_stats['prod_ratios'] = np.prod(ratios)
            trading_stats['median_ratios'] = np.median(ratios)
            trading_stats['max_ratios'] = np.amax(ratios)
            trading_stats['min_ratios'] = np.amin(ratios)

            trading_stats['prop_ratios_greater_than_one'] = len(ratios[np.nonzero(ratios > 1.0)]) * 1.0 / (len(ratios) * 1.0)
            trading_stats['prop_ratios_less_than_one'] = len(ratios[np.nonzero(ratios < 1.0)]) * 1.0 / (len(ratios) * 1.0)
            trading_stats['prop_ratios_equal_to_one'] = len(ratios[np.nonzero(ratios == 1.0)]) * 1.0 / (len(ratios) * 1.0)
            trading_stats['mean_holding_time'] = np.mean(np.array(self._interface._ratio_time_end) - np.array(self._interface._ratio_time_start))
            trading_stats['median_holding_time'] = np.median(np.array(self._interface._ratio_time_end) - np.array(self._interface._ratio_time_start))

            trading_stats['ratios'] = ratios
            trading_stats['ratio_times'] = np.array(self._interface._ratio_time_start)
        else:
            trading_stats = None

        # create trading_stats.dat
        f = open(self._output_folder + '/trading_stats.dat', 'wb')
        pickle.dump(trading_stats, f)
        f.close()

        f = open(self._output_folder + '/trading_stats.txt', 'w')
        if trading_stats is not None:
            for stat in trading_stats:
                if stat is not 'ratios' and stat is not 'ratio_times':
                    f.write(stat + ': ' + str(trading_stats[stat]) + '\n')
        f.close()

        #print self._interface._ratios

        return self._output_folder_name
