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

    def _calculate_ratio(self, symbol):
        '''
            NEED TO INCORPORATED COMMISSIONS, TRADING_DELAY, SPREAD!!!

            calculate value of current position in this symbol
            one way is to use data_source.get_current_value and get_past_value,
            but another would be to get it in real-time directly

            self.close_price = self.data_source.get_future_value(self.holding_data_index, steps_ahead=self.trading_delay)

            if self.short_sell_now:
                if self.use_commissions:
                    commissions = max(0.01 * self.shares, 2.0)
                    self.ratios.append((self.open_price * self.shares - commissions - self.spread_amount * self.shares) / (self.close_price * self.shares))
                    self.ratio_times.append(self.data_source.get_current_time())
                else:
                    #print 'ratio: ' + str(self.open_price / self.close_price) + ', dt: ' + str(self.data_source.get_current_time() - self.open_time)
                    self.ratios.append(self.open_price / self.close_price)
                    self.ratio_times.append(self.data_source.get_current_time())
            else:
                if self.use_commissions:

                    commissions = max(0.01 * self.shares, 2.0)
                    self.ratios.append((self.close_price * self.shares - commissions - self.spread_amount * self.shares) / (self.open_price * self.shares))
                    self.ratio_times.append(self.data_source.get_current_time())
                else:
                    #print 'ratio: ' + str(self.close_price / self.open_price) + ', dt: ' + str(self.data_source.get_current_time() - self.open_time)
                    self.ratios.append(self.close_price / self.open_price)
                    self.ratio_times.append(self.data_source.get_current_time())

            NEED TO INCORPORATED COMMISSIONS, TRADING_DELAY, SPREAD!!!
        '''

        [current_price] = self._data_source.get_current_value_list(symbol_list=[symbol])

        if self._positions[symbol] == LONG:
            return current_price / self._initial_prices[symbol]
        else:
            return self._initial_prices[symbol] / current_price

    def _close_and_calc_profit(self, symbol):
        '''
        '''
        if symbol in self._positions and self._positions[symbol] is not None:
            self._ratios.append(self._calculate_ratio(symbol))
            self._ratio_time_start.append(self._position_start_times[symbol])
            self._ratio_time_end.append(self._data_source.get_time_step())
            self._close(symbol, self._positions[symbol])
            self._positions[symbol] = None
            self._initial_prices[symbol] = None

    def execute(self, action_list, symbol_list=None):
        if symbol_list is None:
            if action_list[0] == 'close_all':
                # do something here!
                pass
            else:
                print 'WARNING: unrecognized action: ' + str(action_list[0])
        else:
            assert len(action_list) == len(symbol_list), "ERROR: action and symbol list must be same length!"

            k = 0
            for action in action_list:
                symbol = symbol_list[k]
                # What to do if we have a position already for the symbol?
                if action == 'buy':
                    self._close_and_calc_profit(symbol)
                    self._buy(symbol)
                    [self._initial_prices[symbol]] = self._data_source.get_current_value_list(symbol_list=[symbol])
                    self._positions[symbol] = LONG
                    self._position_start_times[symbol] = self._data_source.get_time_step()
                if action == 'short_sell':
                    self._close_and_calc_profit(symbol)
                    assert len(symbol) < 5, 'cannot short sell an option!'
                    self._short_sell(symbol)
                    [self._initial_prices[symbol]] = self._data_source.get_current_value_list(symbol_list=[symbol])
                    self._positions[symbol] = SHORT
                    self._position_start_times[symbol] = self._data_source.get_time_step()
                if action == 'close':
                    self._close_and_calc_profit(symbol)
                else:
                    print 'WARNING: unrecognized action: ' + str(action)

                k += 1

    def set_output_folder(self, output_folder):
        self._output_folder = output_folder

    def finalize_outputs(self):
        if self._output_folder is not None:
            self._ratios = np.array(self._ratios)
            self._ratio_time_start = np.array(self._ratio_time_start)
            self._ratio_time_end = np.array(self._ratio_time_end)

            ratios = self._ratios
            ratio_times = self._ratio_time_start

            file_name = 'ratios_'

            fig1 = plt.figure(figsize=(14, 8))

            ax1 = fig1.add_subplot(1, 1, 1)
            ax1.plot(ratio_times, np.cumprod(ratios), 'r.-')
            ax1.axhline(y=1.0)

            fig1.savefig(self._output_folder + '/' + file_name + '.png', dpi=100)
            plt.close('all')
