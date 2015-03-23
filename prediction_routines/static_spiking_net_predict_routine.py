# -*- coding: utf-8 -*-
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

from math import tanh
import numpy as np
from net.prediction_routines.embedding_history_prediction_routine import EmbeddingHistoryPredictionRoutine
from net.net_utils.set_results_folder import results_folder
from net.networks.static_spiking_network import StaticSpikingNet

class StaticSpikingNetPredictionRoutine(EmbeddingHistoryPredictionRoutine):

    def __init__(self, params_dict, max_time=None):
        '''
            super class params:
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
            params:
                'num_network_steps_per_input_step': 1

        '''
        super(StaticSpikingNetPredictionRoutine, self).__init__(params_dict, max_time)
            
        self._num_network_steps_per_input_step = params_dict['num_network_steps_per_input_step']
        self._max_time = max_time
        
        net_parameters = {
            'num_inputs': params_dict['embedding_m'],
            'num_units': 100,
            'spectral_radius': 2.0
        }

        self.net = StaticSpikingNet(net_parameters)
        
    def step(self, curr_data_in, curr_data_out):
        '''
        '''

        current_output = curr_data_in #None

        self._update_history(curr_data_in, curr_data_out)

        training_input_data = self._get_embedded_input_history_for_training()
        training_desired_output_data = self._get_output_history_for_training()
        
        if training_input_data is not None and training_desired_output_data is not None:
            pass
            #self._au_net.train(training_input_data, training_desired_output_data)
        
        testing_input_data = self._get_embedded_input_history_for_testing()

        if testing_input_data is not None:
            rand_inputs = False
            
            #testing_output = self._au_net.run(testing_input_data)
            #current_output = testing_output[-1]
            if rand_inputs:
                input_firing_rate_hz = 10.0
                prob_fires = input_firing_rate_hz/1000.0
                rand_array = np.random.random(self.net.num_input_units)
                input_spiked = np.nonzero(rand_array < prob_fires)[0]
        
                self.net.step(input_spiked)
            else:
                # input to network- temporal coding
                input_delays = (self._num_network_steps_per_input_step * 1.0 / 2.0) + testing_input_data *  (self._num_network_steps_per_input_step * 1.0 / 2.0)
                input_delays = input_delays.astype(np.int)
                
                for net_step in range(self._num_network_steps_per_input_step * 2):
                    input_spiked = np.nonzero(input_delays==net_step)[0]
                    self.net.step(input_spiked)
                
                
        return current_output

    def plot_results(self):
        self.net.plot_results(self._output_folder)








