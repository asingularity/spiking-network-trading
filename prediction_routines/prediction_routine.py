# -*- coding: utf-8 -*-

from abc import ABCMeta
from abc import abstractmethod


# abstract methods
class PredictionRoutine(object):
    __metaclass__ = ABCMeta
    
    @abstractmethod
    def __init__(self, output_folder, params_dict):
    '''
    '''

    @abstractmethod
    def step(self, curr_data_in, curr_data_out):
    '''
    '''

    def set_output_folder(self, output_folder):
        self._output_folder = output_folder


