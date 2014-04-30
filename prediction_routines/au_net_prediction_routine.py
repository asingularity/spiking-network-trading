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

        self._update_history(curr_data_in, curr_data_out)

        # this checking should be elsewhere?? in au_net or here? --  in EmbeddingHistoryPredictionRoutine
        if self._t % self._steps_between_training == 0 and self._t > self._training_window_steps + self._predict_steps + self._m * self._d:

            input_data = self._get_embedded_input_history_for_training()
            desired_output_data = self._get_output_history_for_training()
            self._au_net.train(input_data, desired_output_data)

        if self._t > self._training_window_steps + self._predict_steps + self._m * self._d:
            # does it make a difference if this runs for all data points from t-t_predict to now, or only for now?
            current_output = self._au_net.run(input_data=self._tmp_curr_input_data)
        else:
            current_output = 0

        return current_output
