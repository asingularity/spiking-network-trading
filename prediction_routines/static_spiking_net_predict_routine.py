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
            if predicted time series is same as input:
                curr_data_in == curr_data_out

            net should run in present, train on past

            reservoir input uses time-delay embedding of data, up to current (most recently recevied) curr_data_in
                                        HAVE

            linear output network trains on:
                history of reservoir states to present-predict_time -> history of data to present
                                                                            HAVE

        '''
        # (0) this is temporary
        
        current_output = curr_data_out  # None
        
        # (1) update data histories
        
        self._update_history(curr_data_in, curr_data_out)
        
        # (2) step reservoir with current data, use linear network if trained to get current prediction
        
        testing_input_data = self._get_embedded_input_history_for_testing()
        
        if testing_input_data is not None:
            rand_inputs = False
            
            if rand_inputs:
                input_firing_rate_hz = 10.0
                prob_fires = input_firing_rate_hz / 1000.0
                rand_array = np.random.random(self.net.num_input_units)
                input_spiked = np.nonzero(rand_array < prob_fires)[0]

                self.net.step(input_spiked)
            else:
                # input to network- temporal coding
                input_delays = (self._num_network_steps_per_input_step * 1.0 / 2.0) + testing_input_data * (self._num_network_steps_per_input_step * 1.0 / 2.0)
                input_delays = input_delays.astype(np.int)
                total_spike_neurons = np.zeros(self.net.num_reservoir_units)

                for times in range(4):  # 12
                    for net_step in range(self._num_network_steps_per_input_step):
                        input_spiked = np.nonzero(input_delays == net_step)[0]
                        spike_neurons_step = self.net.step(input_spiked)
                        total_spike_neurons[spike_neurons_step] = total_spike_neurons[spike_neurons_step] + 1

                print '***'
                print np.nonzero(total_spike_neurons)[0]
                print total_spike_neurons[np.nonzero(total_spike_neurons)[0]]
        
        # (3) update reservoir state history
        
        # (4) get reservoir history and data history for training linear network
        
        
        training_input_data = self._get_embedded_input_history_for_training()
        training_desired_output_data = self._get_output_history_for_training()

        if training_input_data is not None and training_desired_output_data is not None:
            pass
            #self._au_net.train(training_input_data, training_desired_output_data)

        testing_input_data = self._get_embedded_input_history_for_testing()

        if testing_input_data is not None:
            pass
            #testing_output = self._au_net.run(testing_input_data)
            #current_output = testing_output[-1]
            
        return current_output

    def plot_results(self):
        self.net.plot_results(self._output_folder)








