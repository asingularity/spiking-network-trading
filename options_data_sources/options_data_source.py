# Copyright ME

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

from abc import ABCMeta
from abc import abstractmethod


class OptionsDataSource(object):
    __metaclass__ = ABCMeta

    def __init__(self, params_dict):
        '''
        must calculate self._max_time
        '''
        self._output_folder = None

    @abstractmethod
    def get_max_time(self):
        '''
            must be overridden
        '''

    @abstractmethod
    def step(self):
        '''
            must be overridden
        '''

    @abstractmethod
    def get_stock_current_value(self, symbol):
        '''
            must be overridden
        '''
        return 0.0
        
    def get_options_current_value(self, symbol, strike_price_list, p_c_list, expiry_list):
        '''
            must be overridden
        '''
        return 0.0

    @abstractmethod
    def get_stock_past_value(self, symbol, steps_back=0):
        '''
        '''

    @abstractmethod
    def get_stock_past_values(self, symbol, steps=1, step_size=1, order=-1):
        '''
        '''

    @abstractmethod
    def get_options_past_value(self, symbol, steps_back=0):
        '''
        '''

    @abstractmethod
    def get_options_past_values(self, symbol, steps=1, step_size=1, order=-1):
        '''
        '''

    def get_future_value(self, trading_index, steps_ahead):
        '''
        not required, but if algorithm requires it (CheatingAlg for example, must override)
        '''
        return None

    def get_future_values(self, data_row, start_steps_ahead=1, steps=1, step_size=1):
        '''
        not required, but if algorithm requires it (CheatingAlg for example, must override)
        '''
        return None

    def finalize_outputs(self):
        '''
        not required, but if algorithm requires it (CheatingAlg for example, must override)
        '''
        
    def set_output_folder(self, output_folder):
        self._output_folder = output_folder

