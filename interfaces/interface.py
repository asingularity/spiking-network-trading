# -*- coding: utf-8 -*-

import numpy as np

from abc import ABCMeta
from abc import abstractmethod

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt


class Interface(object):
    __metaclass__ = ABCMeta

    def __init__(self, data_source, params_dict):
        self.data_source = data_source
        self._output_folder = None
        self.ratios = []
        self.ratio_times = []

    @abstractmethod
    def _buy(self, trading_index):
        '''
        '''

    @abstractmethod
    def _short_sell(self, trading_index):
        '''
        '''

    @abstractmethod
    def _close(self):
        '''
        '''

    @abstractmethod
    def get_holding(self):
        '''
        '''

    @abstractmethod
    def get_holding_time(self):
        '''
        '''

    def execute(self, action, trading_index):
        if action == 'buy':
            self._buy(trading_index)
        if action == 'short_sell':
            self._short_sell(trading_index)
        if action == 'close':
            self._close()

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
        
        