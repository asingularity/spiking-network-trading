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

        net = StaticSpikingNet(net_parameters)
        
    def step(self, curr_data_in, curr_data_out):
        '''
        '''

        current_output = curr_data_in #None

        self._update_history(curr_data_in, curr_data_out)

        #print '*****'
        training_input_data = self._get_embedded_input_history_for_training()
        #print training_input_data is not None
        training_desired_output_data = self._get_output_history_for_training()
        #print training_desired_output_data is not None
        #print training_input_data
        #print training_desired_output_data
        
        if training_input_data is not None and training_desired_output_data is not None:
            #self._au_net.train(training_input_data, training_desired_output_data)
            print '****'
            print 'INPUT:'
            print training_input_data
            print 'OUTPUT:'
            print training_desired_output_data
            
            # does it make a difference if this runs for all data points from t-t_predict to now, or only for now?
        
        testing_input_data = self._get_embedded_input_history_for_testing()

        if testing_input_data is not None:
            pass
            #testing_output = self._au_net.run(testing_input_data)
            #current_output = testing_output[-1]

        return current_output










