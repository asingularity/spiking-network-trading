# -*- coding: utf-8 -*-

from abc import ABCMeta
from abc import abstractmethod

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


# -*- coding: utf-8 -*-
# -*- coding: utf-8 -*-

import time
import numpy as np
from au_net.au_net import AuNet


class EmbeddingHistoryPredictionRoutine(PredictionRoutine):
    __metaclass__ = ABCMeta

    def __init__(self, output_folder, params_dict):
        '''
            params:
                'net_type': 'EX_STD_ESN'

        '''

        self._output_folder = None

        self._m = params_dict['m']
        self._d = params_dict['d']

        self._training_window_steps = params_dict['training_window_steps']
        self._steps_between_training = params_dict['steps_between_training']

        # current step function only makes sense for 1
        self._predict_steps = 1

        # data storage of input data for delay coordinates
        self._input_data_history = np.zeros(self._training_window_steps + self._predict_steps + self._m * self._d).astype(np.double)

        # data storage of delay coordinates for training (one-step prediction)
        self._delay_coord_history = np.zeros((self._training_window_steps + self._predict_steps + 1, self._m)).astype(np.double)

        self._au_net = AuNet(params_dict=params_dict)

        self._tmp_input_data = np.zeros((self._m, self._training_window_steps)).astype(np.double)
        self._tmp_curr_input_data = np.zeros((self._m, 1))
        self._tmp_desired_output = np.zeros((1, self._training_window_steps)).astype(np.double)

        self._t = 0
        self._last_print_time = time.time()


    def self._update_history(curr_data_in, curr_data_out)

    def input_data = self._get_embedded_input_history_for_training()
    def desired_output_data = self._get_output_history_for_training()


    def step(self, input_data):
        '''
            one step of algorithm
            *** input data must be right shape ***
                - only one step of time, but multi-dimensional

            !!!This algorithm does not make sense for not (predict_steps == 1)!!!
            Why???
        '''

        # update data storage for delay coordinates
        self._input_data_history = np.roll(self._input_data_history, 1, axis=0)
        self._input_data_history[0] = input_data

        # update delay coordinate storage for training
        current_delay_coords = self._input_data_history[0:self._m * self._d:self._d]

        self._delay_coord_history = np.roll(self._delay_coord_history, 1, axis=0)
        self._delay_coord_history[0, :] = current_delay_coords[:]

        if self._t % self._steps_between_training == 0 and self._t > self._training_window_steps + self._predict_steps + self._m * self._d:
            # train one step
            self._tmp_input_data[:, :] = self._delay_coord_history[self._training_window_steps + self._predict_steps - 1:self._predict_steps - 1:-1, :].transpose()

            #print self._input_data_history.shape
            #print np.arange(self._training_window_steps - 1 , 0 - 1 , -1)

            self._tmp_desired_output[0, :] = self._input_data_history[self._training_window_steps - 1::-1]

            # (n_vars x timesteps)
            self._au_net.train(input_data=self._tmp_input_data, desired_output_data=self._tmp_desired_output)

        # simulate one step and get output

        self._tmp_curr_input_data[:, 0] = self._delay_coord_history[0, :].transpose()

        if self._t > self._training_window_steps + self._predict_steps + self._m * self._d:
            current_output = self._au_net.run(input_data=self._tmp_curr_input_data)
        else:
            current_output = 0

        self._t += 1

        if self._t % 1000 == 0:
            temp_str = str([self._m, self._d, self._training_window_steps, self._steps_between_training])
            print 't: ' + str(self._t) + ', [params]: ' + temp_str + ', dt: ' + str(time.time() - self._last_print_time)
            self._last_print_time = time.time()

        return current_output
