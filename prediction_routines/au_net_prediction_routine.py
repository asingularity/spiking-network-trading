# -*- coding: utf-8 -*-
# -*- coding: utf-8 -*-

import time
import numpy as np

from net.prediction_routines.embedding_history_prediction_routine import EmbeddingHistoryPredictionRoutine
from au_net.au_net import AuNet


class AuNetPredictionRoutine(EmbeddingHistoryPredictionRoutine):

    def __init__(self, params_dict, max_time=None):
        '''
            params:
                'net_type': 'EX_STD_ESN'

        '''
        super(AuNetPredictionRoutine, self).__init__(params_dict, max_time)

        self._au_net = AuNet(params_dict=params_dict)

    def step(self, curr_data_in, curr_data_out):
        '''
        '''

        # get history delay coordinates from superclass

        # this checking should be elsewhere?? in au_net or here?
        if self._t % self._steps_between_training == 0 and self._t > self._training_window_steps + self._predict_steps + self._m * self._d:
            self._au_net.train(input_data=self._tmp_input_data, desired_output_data=self._tmp_desired_output)

        if self._t > self._training_window_steps + self._predict_steps + self._m * self._d:
            current_output = self._au_net.run(input_data=self._tmp_curr_input_data)
        else:
            current_output = 0

        return current_output
