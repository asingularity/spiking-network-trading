# -*- coding: utf-8 -*-
import numpy as np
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
        '''

        self._tau = params_dict['tau']
        self._b = params_dict['nonlinearity_threshold']
        self._num_units_per_layer = params_dict['num_units_per_layer']
        self._num_layers = params_dict['num_layers']
        self._feedback_gain = params_dict['feedback_gain']

        N = self._num_units_per_layer
        self._Win = 1

        desired_spectral_radius = 1.0
        Wrand = np.random.random((N, N))
        w, v = np.linalg.eig(Wrand)
        Wrand = Wrand * 1.0 / (np.amax(np.abs(w)) * (1.0 / desired_spectral_radius))

        g3 = self._feedback_gain

        # self._Wr = g3 *

    def step(self, input_signal_value):

        derivative_value = 0.0
        predicted_signal_value = 0.0
        denoised_signal_value = 0.0

        return derivative_value, predicted_signal_value, denoised_signal_value