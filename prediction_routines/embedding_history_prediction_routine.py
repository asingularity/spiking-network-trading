# -*- coding: utf-8 -*-

from abc import ABCMeta
from abc import abstractmethod

# -*- coding: utf-8 -*-
# -*- coding: utf-8 -*-

import time
import numpy as np

from net.prediction_routines.prediction_routine import PredictionRoutine


class EmbeddingHistoryPredictionRoutine(PredictionRoutine):
    __metaclass__ = ABCMeta

    def __init__(self, params_dict, max_time):
        '''
        params:
            'predict_steps_ahead': 256
            'embedding_m': 16
                num delay coordinates
            'embedding_d': 16
                unit delay (per coordinate)
            'training_window_steps': 256
                (how many time steps is the training window)
            'steps_between_training': 128
                (how many steps to run algorithm after each training)
                (i.e. how often to retrain)
                *** should we reset all network states / weights each training? ***
        '''

        self._output_folder = None
        self._trained_once = False

        self._predict_steps_ahead = params_dict['predict_steps_ahead']
        self._embedding_m = params_dict['embedding_m']
        self._embedding_d = params_dict['embedding_d']

        self._training_window_steps = params_dict['training_window_steps']
        self._steps_between_training = params_dict['steps_between_training']

        self._m = self._embedding_m
        self._d = self._embedding_d
        self._predict_steps = self._predict_steps_ahead

        # data storage of input data for delay coordinates
        self._input_data_history = np.zeros(self._training_window_steps + self._predict_steps + self._m * self._d).astype(np.double)

        # data storage of delay coordinates for training (one-step prediction)
#        self._delay_coord_history = np.zeros((self._training_window_steps + self._predict_steps + 1, self._m)).astype(np.double)
        self._delay_coord_history = np.zeros((1 + 1, self._m)).astype(np.double)

        # data storage of desired output history
        self._output_data_history = np.zeros(self._training_window_steps + self._predict_steps)

        # ??? Still need these ???
        # no
        self._tmp_input_data = np.zeros((self._m, self._training_window_steps)).astype(np.double)

        # SHOULD BE (_m, 1) FOR SIMULATING ONLY 1 STEP!!!!!
        self._tmp_curr_input_data = np.zeros((self._m, self._predict_steps_ahead))
        self._tmp_curr_input_data_short = np.zeros((self._m, 1))

        self._tmp_desired_output = np.zeros((1, self._training_window_steps)).astype(np.double)

        self._t = 0
        self._last_print_time = time.time()

    def _update_history(self, curr_data_in, curr_data_out):
        # update data storage for delay coordinates
        self._input_data_history = np.roll(self._input_data_history, 1, axis=0)
        self._input_data_history[0] = curr_data_in

        # update delay coordinate storage for training
        current_delay_coords = self._input_data_history[0:self._m * self._d:self._d]

        self._delay_coord_history = np.roll(self._delay_coord_history, 1, axis=0)
        self._delay_coord_history[0, :] = current_delay_coords[:]

        # update desired output data storage
        self._output_data_history = np.roll(self._output_data_history, 1, axis=0)
        self._output_data_history[0] = curr_data_out

        self._t += 1

    def _get_embedded_input_history_for_training(self):
        training_embedded_input_history = None

        # this checking should be elsewhere?? in au_net or here? --  in EmbeddingHistoryPredictionRoutine
        # CHECK THIS IS RIGHT
        if self._t % self._steps_between_training == 0 and self._t > self._training_window_steps + self._predict_steps + self._m * self._d:
            training_embedded_input_history = self._delay_coord_history[self._training_window_steps + self._predict_steps - 1:self._predict_steps - 1:-1, :].transpose()
            self._trained_once = True

        if training_embedded_input_history is not None:
            self._tmp_input_data[:, :] = training_embedded_input_history[:, :]
            return self._tmp_input_data
        else:
            return None

    def _get_output_history_for_training(self):
        training_desired_output_history = None

        if self._t % self._steps_between_training == 0 and self._t > self._training_window_steps + self._predict_steps + self._m * self._d:
            # WHAT ABOUT ordering of points?
            training_desired_output_history = self._output_data_history[self._training_window_steps - 1::-1]
            self._trained_once = True

        if training_desired_output_history is not None:
            self._tmp_desired_output[0, :] = training_desired_output_history[:]
            return self._tmp_desired_output
        else:
            return None

    # does it make a difference if this runs for all data points from t-t_predict to now, or only for now?
    def _get_long_embedded_input_history_for_testing(self):
        input_history_for_testing = None

        if self._trained_once:
            input_history_for_testing = self._delay_coord_history[self._predict_steps - 1::-1, :].transpose()

        if input_history_for_testing is not None:
            self._tmp_curr_input_data[:, :] = input_history_for_testing[:, :]
            return self._tmp_curr_input_data
        else:
            return None

    def _get_embedded_input_history_for_testing(self):
        input_history_for_testing = None

        if self._t > self._m * self._d: #self._trained_once:
            input_history_for_testing = self._delay_coord_history[0, :].transpose()
            #print input_history_for_testing
            
        if input_history_for_testing is not None:

            self._tmp_curr_input_data_short[:, 0] = input_history_for_testing[:]
            return self._tmp_curr_input_data_short
        else:
            return None

    @abstractmethod
    def step(self, curr_data_in, curr_data_out):
        '''
            one step of algorithm
            *** input data must be right shape ***
                - only one step of time, but multi-dimensional

            !!!This algorithm does not make sense for not (predict_steps == 1)!!!
            Why???
        '''
