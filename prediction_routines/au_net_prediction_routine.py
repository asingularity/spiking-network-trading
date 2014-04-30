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

        current_output = None
        
        self._update_history(curr_data_in, curr_data_out)

        training_input_data = self._get_embedded_input_history_for_training()
        training_desired_output_data = self._get_output_history_for_training()
        
        if training_input_data is not None and training_desired_output_data is not None:
            self._au_net.train(training_input_data, training_desired_output_data)

            # does it make a difference if this runs for all data points from t-t_predict to now, or only for now?
            testing_input_data = self._get_embedded_input_history_for_testing()
            testing_output = self._au_net.run(testing_input_data)
            current_output = testing_output[-1]
            
        return current_output
