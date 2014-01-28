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


class CascadeParallelEncoderNetwork(network):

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

        N = self._num_units_per_layer
        g3 = self._feedback_gain
        num_units = self._num_layers * self._num_units_per_layer
        num_layers = self._num_layers
        
        # for cascade: instead of this, assign to sparse matrix
        # sparse matrix has only one delay (square) - the constant delay will be built in elsewhere
        self._Wr_all = lil_matrix((num_units, num_units))
        self._Wout_all = lil_matrix((num_layers, num_units))
        
        for layer in range(self._num_layers):
            Win, Wr, Wout = self._init_weight_matrices(N=self._num_units_per_layer, g3=self._feedback_gain, 
                                                                             desired_spectral_radius=1.0)
            # here, assign to self._Wr_all, self._Wout_all
            
        self._Wr_all = self._Wr_all.tocsr()
        self._Wout_all = self._Wout_all.tocsr()
        

    def _init_weight_matrices(self, N, g3, desired_spectral_radius):
        # THIS IS BETWEEN [0, 1] is this right???
        Wrand = np.random.random((N, N))
        w, v = np.linalg.eig(Wrand)
        Wrand = Wrand * 1.0 / (np.amax(np.abs(w)) * (1.0 / desired_spectral_radius))
        
        Win = 1
        Wr = g3 * np.eye(N) + (1.0 / (2.0 * N)) * (Wrand - Wrand.transpose())
        Wout = (1.0 / N) * Wr
        
        return [Win, Wr, Wout]
        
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
        

    
