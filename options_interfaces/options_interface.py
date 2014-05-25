# -*- coding: utf-8 -*-

import numpy as np

from abc import ABCMeta
from abc import abstractmethod

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

LONG = 1
SHORT = -1


class OptionsInterface(object):
    __metaclass__ = ABCMeta

    def __init__(self, data_source, params_dict):
        '''
            we should keep track of cash directly, in addition to ratios
        '''

        self._data_source = data_source
        self._output_folder = None
        self._ratios = []
        self._ratio_time_start = []
        self._ratio_time_end = []

        self._positions = {}
        self._position_start_times = {}
        self._initial_prices = {}

    @abstractmethod
    def _buy(self, symbol):
        '''
        '''

    @abstractmethod
    def _short_sell(self, symbol):
        '''
        '''

    @abstractmethod
    def _close(self, symbol, position):
        '''
        '''

    @abstractmethod
    def _calculate_ratio(self, symbol):
        '''
            calculate value of current position in this symbol
            one way is to use data_source.get_current_value and get_past_value,
            but another would be to get it in real-time directly
        '''

    def get_holding_symbols_list(self):
        '''
            every symbol where symbol in self._positions and self._positions[symbol] is not None
        '''
        lst = []
        for symbol in self._positions:
            if self._positions[symbol] is not None:
                lst.append(symbol)
        return lst

    def get_holding_positions_list(self):
        '''
            self._positions[symbol] in order as above function
        '''
        lst = []
        for symbol in self._positions:
            if self._positions[symbol] is not None:
                lst.append(self._positions[symbol])
        return lst

    def get_holding_times_list(self):
        '''
            self._data_source.get_time_step() - self._position_start_times[symbol], in order as above functions
        '''
        lst = []
        for symbol in self._positions:
            if self._positions[symbol] is not None:
                lst.append(self._data_source.get_time_step() - self._position_start_times[symbol])
        return lst

    def get_positions_dict(self):
        return self._positions

    def _close_and_calc_profit(self, symbol):
        '''
        '''

        ratio = None
        if symbol in self._positions and self._positions[symbol] is not None:
            ratio = self._calculate_ratio(symbol)
            assert not np.isnan(ratio), 'ERROR: ratio should not be nan!'

            self._close(symbol, self._positions[symbol])
            self._positions[symbol] = None
            self._initial_prices[symbol] = None

        return ratio

    def execute(self, action_list, symbol_list, close_all):
        '''
            action_list: [action_1, action_2, ...] where each action is one of:
                buy
                short_sell
                close
            symbol_list: [symbol_1, symbol_2, ...]
                must be same length as action_list
            close_all:
                if True, closes all current positions before executing lists
        '''

        if close_all:
            k = 0

            sum_ratios = 0
            num_ratios = 0

            for symbol in self._positions:
                if self._positions[symbol] is not None:
                    if not np.isnan(self._data_source.get_current_value_list(symbol_list=[symbol])[0]):
                        sum_ratios += self._close_and_calc_profit(symbol)
                        num_ratios += 1
                        position_start_time = self._position_start_times[symbol]
            if num_ratios > 0:
                print 'closed all: '
                print self._data_source.get_time_step()
                
                assert num_ratios == 0 or num_ratios == 2, 'ERROR: strategy should make 2 trades at once'
                
                self._ratios.append((sum_ratios * 1.0) / (num_ratios * 1.0))
                self._ratio_time_start.append(position_start_time)
                self._ratio_time_end.append(self._data_source.get_time_step())
        
        assert len(action_list) == len(symbol_list), "ERROR: action and symbol list must be same length! " + str(action_list) + ' ' + str(symbol_list)

        k = 0
 
        any_nan = False
        for symbol in symbol_list:
             if np.isnan(self._data_source.get_current_value_list(symbol_list=[symbol])[0]):
                 any_nan = True
        
        if any_nan:
            print 'ERROR: NAN DETECTED ON BUY! t: ' + str(self._data_source.get_time_step_in_day())
            print 'symbol_list: ' + str(symbol_list)
            print 'action_list: ' + str(action_list)

        else:
            for action in action_list:
                symbol = symbol_list[k]

                if action == 'buy':
                    if not np.isnan(self._data_source.get_current_value_list(symbol_list=[symbol])[0]):
                        self._close_and_calc_profit(symbol)
                        self._buy(symbol)
                        [self._initial_prices[symbol]] = self._data_source.get_current_value_list(symbol_list=[symbol])
                        self._positions[symbol] = LONG
                        self._position_start_times[symbol] = self._data_source.get_time_step()
                elif action == 'short_sell':
                    if not np.isnan(self._data_source.get_current_value_list(symbol_list=[symbol])[0]):
                        self._close_and_calc_profit(symbol)
                        assert len(symbol) < 5, 'cannot short sell an option!'
                        self._short_sell(symbol)
                        [self._initial_prices[symbol]] = self._data_source.get_current_value_list(symbol_list=[symbol])
                        self._positions[symbol] = SHORT
                        self._position_start_times[symbol] = self._data_source.get_time_step()
                elif action == 'close':
                    if not np.isnan(self._data_source.get_current_value_list(symbol_list=[symbol])[0]):
                        self._close_and_calc_profit(symbol)
                else:
                    print 'WARNING: unrecognized action: ' + str(action) + ' for symbol: ' + str(symbol)

                k += 1

    def set_output_folder(self, output_folder):
        self._output_folder = output_folder

    def finalize_outputs(self):
        if self._output_folder is not None:
            ratios = np.array(self._ratios)
            ratio_time_start = np.array(self._ratio_time_start)
            # ratio_time_end = np.array(self._ratio_time_end)

            ratio_times = ratio_time_start

            file_name = 'ratios_'

            fig1 = plt.figure(figsize=(14, 8))

            ax1 = fig1.add_subplot(1, 1, 1)

            # THIS SHOULD BE AVERAGED FOR PARALLEL TRADES, NOT ALL MULTIPLIED
            ax1.plot(ratio_times, np.cumprod(ratios), 'r.-')
            ax1.axhline(y=1.0)

            fig1.savefig(self._output_folder + '/' + file_name + '_' + str(self._data_source.get_time_step()) + '_.png', dpi=100)
            plt.close('all')
