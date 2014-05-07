# -*- coding: utf-8 -*-

from abc import ABCMeta
from abc import abstractmethod


# abstract methods
class PredictionRoutine(object):
    __metaclass__ = ABCMeta

    @abstractmethod
    def __init__(self, params_dict, max_time):
        '''
        params (for example):
            'predict_steps_ahead': 256
        '''

    @abstractmethod
    def step(self, curr_data_in, curr_data_out):
        '''
        returns current_output
        '''

    def set_output_folder(self, output_folder):
        self._output_folder = output_folder
