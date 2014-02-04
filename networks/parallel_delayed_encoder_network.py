# -*- coding: utf-8 -*-
#import matplotlib
#matplotlib.use('Agg')
#import matplotlib.pyplot as plt

import numpy as np

from net.networks.network import network


class ParallelDelayedEncoderNetwork(network):

    def __init__(self, params_dict, calc_denoise=True, calc_prediction=True):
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
                num_units
                feedback_gain

        '''

        self._dt = params_dict['dt']

        b = 1
        g1 = 1.0

        BW = params_dict['BW']
        fp = params_dict['fp']
        du_max = params_dict['du_max']

        m = (1.0 - BW / fp)
        b_star = du_max / m
        delta_star = b_star / (4.0 * fp)
        g3 = g1 * (b_star / b)
        tau = delta_star / b_star

        print '*** NETWORK INIT ***'
        print 'BW: ' + str(BW)
        print 'fp: ' + str(fp)
        print 'du_max: ' + str(du_max)
        print 'tau: ' + str(tau)

        self._tau_real = tau
        self._tau = int(tau * 1.0 / params_dict['dt'])
        self._b = b
        self._num_units = params_dict['num_units']
        self._feedback_gain = g3

        self._Win, self._Wr, self._Wout = self._init_weight_matrices(N=self._num_units, g3=self._feedback_gain,
                                                                     desired_spectral_radius=1.0)

        self._x = np.zeros(self._num_units)
        self._delayed_feedback = np.zeros((self._tau, self._num_units))

        self._t = 0

        if 'prediction_factor' in params_dict:
            self._prediction_factor = params_dict['prediction_factor']  # should be 1.0!
        else:
            self._prediction_factor = 1.0  # should be 1.0!

    def _init_weight_matrices(self, N, g3, desired_spectral_radius):
        # THIS IS BETWEEN [0, 1] is this right???
        Wrand = 1.0 - 2.0 * np.random.random((N, N))
        w, v = np.linalg.eig(Wrand)
        Wrand = Wrand * 1.0 / (np.amax(np.abs(w)) * (1.0 / desired_spectral_radius))

        Win = np.ones(N)
        Wr = g3 * np.eye(N) + (1.0 / (2.0 * N)) * (Wrand - Wrand.transpose())
        Wout = np.dot(np.ones(N), (1.0 / N) * Wr)
        # TRANSPOSE???

        return [Win, Wr, Wout]

    def _f(self, input_array):
        input_array_modified = input_array
        input_array_modified[np.nonzero(input_array <= 0)] = -self._b
        input_array_modified[np.nonzero(input_array > 0)] = self._b
        return input_array_modified

    def step(self, input_signal_value):
        '''
            requires:
                self._x (array)
                self._delayed_feedback(tau, num_units)
        '''

        dt = self._dt

        #if self._t == 0:
        #    self._x = input_signal_value
        #    self._delayed_feedback[-1, :] = np.dot(self._x, self._Wr)

        derivative_value = 0.0
        predicted_signal_value = 0.0
        denoised_signal_value = 0.0

        # 1. get input scalar
        # 2. multiply by Win -> becomes array

        input_array = input_signal_value * self._Win

        # 3. subtract delayed feedback
        # 4. nonlinear transform resulting value -> z(t)

        z = self._f(input_array - self._delayed_feedback[-1, :])

        # 4.a. multiply z(t) by Wout (or Wout transpose??? - look) -> y(t) -> [derivative, prediction, denoise]

        y = np.dot(z, self._Wout.transpose())

        # 4.b. integrate z(t) -> x(t)
        self._x = self._x + z * dt

        # 5. multiply x(t) * Wr -> feedback value
        feedback = np.dot(self._x, self._Wr)

        # 6. roll delayed feedback and store new value for delay
        self._delayed_feedback = np.roll(self._delayed_feedback, 1, axis=0)
        self._delayed_feedback[0, :] = feedback[:]

        derivative_value = y
        #print 'input_signal: ' + str(input_signal_value)
        #print 'derivative: ' + str(derivative_value)

        predicted_signal_value = input_signal_value + derivative_value * self._tau_real * self._prediction_factor
        #print '*** predicted signal: *** ' + str(predicted_signal_value)

        return derivative_value, predicted_signal_value, denoised_signal_value
