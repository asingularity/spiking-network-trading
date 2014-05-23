# Copyright ME

from abc import ABCMeta
from abc import abstractmethod


class OptionsDataSource(object):
    __metaclass__ = ABCMeta

    def __init__(self, params_dict):
        '''
        '''
        self._output_folder = None

    @abstractmethod
    def get_max_time(self):
        '''
            must be overridden
        '''
    @abstractmethod
    def get_time_step(self):
        '''
        '''

    @abstractmethod
    def step(self):
        '''
            must be overridden
        '''

    @abstractmethod
    def get_past_values_list(self, symbol_list, steps=1, step_size=1, order=-1):
        '''
        '''

    @abstractmethod
    def get_future_values_list(self, symbol_list, steps=1, step_size=1, order=-1):
        '''
        should return None if no future values exist yet.
        '''

    def get_current_value_list(self, symbol_list):
        '''
        '''
        return self.get_past_values_list(symbol_list, steps=1, step_size=1, order=-1)

    def get_past_value_list(self, symbol_list, steps_back=0):
        '''
        '''
        return self.get_past_values_list(symbol_list, steps=1, step_size=steps_back, order=-1)

    def get_future_value_list(self, symbol_list, steps_ahead):
        '''
        not required, but if algorithm requires it (CheatingAlg for example, must override)
        '''
        return self.get_future_values_list(symbol_list, steps=1, step_size=steps_ahead, order=-1)

    def finalize_outputs(self):
        '''
        not required, but if algorithm requires it (CheatingAlg for example, must override)
        '''

    def set_output_folder(self, output_folder):
        self._output_folder = output_folder
