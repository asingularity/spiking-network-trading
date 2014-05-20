# -*- coding: utf-8 -*-

import numpy as np

from abc import ABCMeta
from abc import abstractmethod

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt


class OptionsInterface(object):
    __metaclass__ = ABCMeta

    def __init__(self, data_source, params_dict):
        self.data_source = data_source
        self._output_folder = None
        self.ratios = []
        self.ratio_times = []

        self._positions = {}

    @abstractmethod
    def _buy(self, symbol):
        '''
        '''

    @abstractmethod
    def _short_sell(self, symbol):
        '''
        '''

    @abstractmethod
    def _close(self, symbol):
        '''
        '''

    @abstractmethod
    def get_holding_list(self):
        '''
        '''

    @abstractmethod
    def get_holding_time_list(self):
        '''
        '''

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
                    self._close(symbol)
                    self._positions[symbol + '']
                    self._buy(symbol)
                if action == 'short_sell':
                    assert len(symbol) < 5, 'cannot short sell an option!'
                    self._short_sell(symbol)
                if action == 'close':
                    self._close(symbol)
                else:
                    print 'WARNING: unrecognized action: ' + str(action)

                k += 1

    def set_output_folder(self, output_folder):
        self._output_folder = output_folder

    def finalize_outputs(self):
        if self._output_folder is not None:
            self.ratios = np.array(self.ratios)
            self.ratio_times = np.array(self.ratio_times)

            ratios = self.ratios
            ratio_times = self.ratio_times

            file_name = 'ratios_'

            fig1 = plt.figure(figsize=(14, 8))

            ax1 = fig1.add_subplot(1, 1, 1)
            ax1.plot(ratio_times, np.cumprod(ratios), 'r.-')
            ax1.axhline(y=1.0)

            fig1.savefig(self._output_folder + '/' + file_name + '.png', dpi=100)
            plt.close('all')
