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
        
        self._debug_use_inputs = params_dict['debug_use_inputs']
        
        net_parameters = {
            'num_inputs': params_dict['embedding_m'],
            'num_units': params_dict['num_spiking_network_units'],
            'spectral_radius': params_dict['spectral_radius'],
            'IF_C': params_dict['IF_C'],
            'res_weight_scale': params_dict['res_weight_scale'],
            'res_weight_offset': params_dict['res_weight_offset'],
            'input_weight_scale': params_dict['input_weight_scale'],
            'input_weight_offset': params_dict['input_weight_offset']
        }
        
        self._clear_after_step = params_dict['clear_network_after_every_step']
        self._step_multiplier = params_dict['step_multiplier']
        self.net = StaticSpikingNet(net_parameters)
            
        self._W = None
        # data storage of reservoir state history for training (one-step prediction)
        if self._debug_use_inputs:
            self._reservoir_state_history = np.zeros((self._training_window_steps + self._predict_steps + 1, self.net.num_input_units)).astype(np.double)
        else:
            self._reservoir_state_history = np.zeros((self._training_window_steps + self._predict_steps + 1, self.net.num_reservoir_units)).astype(np.double)
            
        self._linear_output_trained_once = False
        
    def _update_reservoir_state_history(self, current_reservoir_state):
        self._reservoir_state_history = np.roll(self._reservoir_state_history, 1, axis=0)
        self._reservoir_state_history[0, :] = current_reservoir_state[:]

    def _get_reservoir_state_history_for_training(self):
        training_reservoir_state_history = None

        # this checking should be elsewhere?? in au_net or here? --  in EmbeddingHistoryPredictionRoutine
        # CHECK THIS IS RIGHT
        if self._t % self._steps_between_training == 0 and self._t > self._training_window_steps + self._predict_steps + self._m * self._d:
            training_reservoir_state_history = self._reservoir_state_history[self._training_window_steps + self._predict_steps - 1:self._predict_steps - 1:-1, :]
            self._trained_res_once = True

        return training_reservoir_state_history
        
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
        
        #print '********************************'
        #print 'curr_data_in, curr_data_out: '
        #print curr_data_in, curr_data_out
        
        # (0) this is temporary
        
        current_output = None #curr_data_out  # None
        
        # (1) update data histories
        
        #print curr_data_in, curr_data_out
        self._update_history(curr_data_in, curr_data_out)
        
        # (2) step reservoir with current data, use linear network if trained to get current prediction
        
        testing_input_data = self._get_embedded_input_history_for_testing()
        
        if testing_input_data is not None:
            
            #print 'input data used for running reservoir:'
            #print testing_input_data
            
            rand_inputs = False
            
            if rand_inputs:
                total_spike_neurons = np.zeros(self.net.num_reservoir_units)
                first_spike_time = np.ones(self.net.num_reservoir_units) * self._num_network_steps_per_input_step
                
                for times in range(1):
                    for net_step in range(self._num_network_steps_per_input_step * 1):                        
                        input_firing_rate_hz = 10.0
                        prob_fires = input_firing_rate_hz / 1000.0
                        rand_array = np.random.random(self.net.num_input_units)
                        input_spiked = np.nonzero(rand_array < prob_fires)[0]
                        
                        spike_neurons_step = self.net.step(input_spiked)
                        total_spike_neurons[spike_neurons_step] = total_spike_neurons[spike_neurons_step] + 1
                
                # FOR DEBUG:
                total_spike_neurons[0:len(testing_input_data)] = testing_input_data.flatten()[:]
                
            else:
                # input to network- temporal coding
                #print testing_input_data
                
                # allow network processing time
                step_multiplier = self._step_multiplier
                
                input_delays = (self._num_network_steps_per_input_step * 1.0 / 2.0) + testing_input_data * (self._num_network_steps_per_input_step * 1.0 / 2.0)
                input_delays = input_delays.astype(np.int)
                total_spike_neurons = np.zeros(self.net.num_reservoir_units)
                first_spike_time = np.ones(self.net.num_reservoir_units) * self._num_network_steps_per_input_step * step_multiplier
                
                #print input_delays    
                
                for times in range(1):
                    for net_step in range(self._num_network_steps_per_input_step * step_multiplier):
                        input_spiked = np.nonzero(input_delays == net_step)[0]
                        spike_neurons_step = self.net.step(input_spiked)
                        #total_spike_neurons[spike_neurons_step] = 1.0 / (net_step + 1)
                        first_spike_time[spike_neurons_step] = np.minimum(first_spike_time[spike_neurons_step], net_step * np.ones(len(spike_neurons_step)))
                        
                        #total_spike_neurons[spike_neurons_step] = total_spike_neurons[spike_neurons_step] + 1.0 #100.0 / (net_step + 1)
                
                if self._clear_after_step:
                    self.net.V[:] = 0.0
                
                if self._debug_use_inputs:
                    total_spike_neurons = input_delays.flatten()
                else:
                    total_spike_neurons = first_spike_time
                
                #print '***'
                #print np.nonzero(total_spike_neurons)[0]
                #print total_spike_neurons[np.nonzero(total_spike_neurons)[0]]
                
                #print total_spike_neurons
                
            # (3) use linear network if trained to get current prediction
            
            if self._linear_output_trained_once:
                current_output = np.dot(self._W, total_spike_neurons)
            
            # (4) update reservoir state history
        
            self._update_reservoir_state_history(total_spike_neurons)
        
            # (5) get reservoir history and data history for training linear network
        
            #training_input_data = self._get_embedded_input_history_for_training()
            training_input_data = self._get_reservoir_state_history_for_training()
            training_desired_output_data = self._get_output_history_for_training()

            if training_input_data is not None and training_desired_output_data is not None:
                
                #print 'TRAINING DATA'
                #print 'input'
                #print training_input_data
                #print 'output'
                #print training_desired_output_data
                
                #print training_input_data.shape
                #print training_desired_output_data.shape
                print 'Training...'
                self._W = np.linalg.lstsq(training_input_data, training_desired_output_data.flatten())[0]
                print 'Finished Training.'
                self._linear_output_trained_once = True
                
        return current_output

    def plot_results(self):
        print 'TIME AT END OF SIM: ' + str(self._t)
        self.net.plot_results(self._output_folder)








