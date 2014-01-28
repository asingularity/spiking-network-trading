# -*- coding: utf-8 -*-
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

import numpy as np
from scipy.io import savemat
from scipy.io import loadmat
from scipy.sparse import lil_matrix
from scipy.sparse import coo_matrix
from scipy.sparse import find

from net.networks.network import network


class CascadeParallelDelayedEncoderNetwork(object):

    def __init__(self, params_dict):
        '''
            initializes connectivity matrices

            define Win, Wr, b, tau

            Win = 1
            Wr = g3 * Ident + (1/(2*N)) * (Wrand - Wrand^T)
            Wout = (1/N) * Wr * (1?)
            ||Wrand||_2 ~= 1

            b determines threshold of nonlinearity

            tau is delay - also determines prediction time

            params_dict:
                tau
                nonlinearity_threshold
                num_units_per_layer
                num_layers
                feedback_gain
                
            how is cascade built?
            fastest would be to make it one sparse-matrix multiplication?
        '''

        self._tau = params_dict['tau']
        self._b = params_dict['nonlinearity_threshold']
        self._num_units_per_layer = params_dict['num_units_per_layer']
        self._num_layers = params_dict['num_layers']
        self._feedback_gain = params_dict['feedback_gain']

              
    def step(self, input_signal_value):

        derivative_value = 0.0
        predicted_signal_value = 0.0
        denoised_signal_value = 0.0
        
        # 1. assemble input array for network, from input_signal_value and stored y(t) values
        input_array = np.zeros()
        input_array[0] = input_signal_value
        input_array[1::] = self._stored_y[0:self._stored_y.shape[0]-1]
          
        
        # 2. multiply by Win

        # 3. subtract delayed feedback
        
        # 4. threshold resulting value -> z(t)
        
        # 4.a. multiply z(t) by Wout (or Wout transpose??? - look) -> y(t) -> [storing for input, derivative, prediction, denoise]
        
        # 4.b. integrate z(t) -> x(t)
        
        # 5. multiply x(t) * Wr -> stored as feedback for delay of tau
        
    
        return derivative_value, predicted_signal_value, denoised_signal_value
        

    
