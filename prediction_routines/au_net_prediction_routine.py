# -*- coding: utf-8 -*-
# -*- coding: utf-8 -*-

import time
import numpy as np
from au_net.au_net import AuNet


class AuNetPredictionRoutine(object):

    def __init__(self, output_folder, params_dict):
        '''
            params:
                'net_type': 'EX_STD_ESN'

        '''

        self._output_folder = output_folder

        self._au_net = AuNet(params_dict=params_dict)

    def step(self, input_data):
        '''
            one step of algorithm
            *** input data must be right shape ***
                - only one step of time, but multi-dimensional

            !!!This algorithm does not make sense for not (predict_steps == 1)!!!
            Why???
        '''

        current_output = None

        return current_output
