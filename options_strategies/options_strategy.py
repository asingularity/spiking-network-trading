# Copyright ME

import matplotlib
matplotlib.use('Agg')

from abc import ABCMeta
from abc import abstractmethod


class OptionsStrategy:
    __metaclass__ = ABCMeta
    '''
        some algorithms may return a different trading_index on each trade (different stock from basket)
    '''

    def __init__(self, data_source, params_dict):
        self._output_folder = None
        self._data_source = data_source

        # this may be overriden in some algorithms
        self._max_time = self._data_source.get_max_time()

    @abstractmethod
    def step(self, positions_dict, holding_symbols_list):
        action_list = []
        symbol_list = []
        close_all = False
        return action_list, symbol_list, close_all

    def set_output_folder(self, output_folder):
        self._output_folder = output_folder

    def get_max_time(self):
        return self._max_time

    def finalize_outputs(self):
        pass