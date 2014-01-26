import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
np.set_printoptions(suppress=True)
import math
import commands
import scipy.io as sio
import os
import random

from net.networks.network import network
from net.networks.network import alpha
from net.encoders.vectorized_derivative_encoder import vectorized_derivative_encoder

class ParallelEncoderNetwork(network):
    '''
    fix random seed.

    also: use sum of 3 sine waves as an artifical data source.
        set up as data source type.

    network of parallel encoders with all-to-all connectivity, random, fixed delays (1 to start)
    one external input (same per encoder)
    sum and (optional) integration of output
    no learning

    for wr:
        >>> a = np.random.random((3,3))
        >>> a
        array([[ 0.11406851,  0.33612477,  0.76468697],
               [ 0.28805521,  0.4202426 ,  0.9479862 ],
               [ 0.23120481,  0.96756049,  0.81102732]])
        >>> 0.5 * (a - np.transpose(a))
        array([[ 0.        ,  0.02403478,  0.26674108],
               [-0.02403478,  0.        , -0.00978714],
               [-0.26674108,  0.00978714,  0.        ]])

    multiply output by Wr also (instead of summing with 1/N)

    fixed (vector) negative weight feedback of error (reconstructed (integrated) signal, actual signal)
    - same delay, as reservoir (1 for exampe), then comparison

    as if you subtract from input the error in the past
    adapting the input?
    modulating the input so the output is correct?
    if I had added this much to input, output would have been correct
    could also feed back predicted value

    based on output derivative can make prediction - taylor expansion

    or, classify with bits

    and, recurrence-based prediction- bit distance
        how far ahead can we predict
        for higher dimensional - need bitwise distance measure

    '''
    def __init__(self, num_units, input_weight, min_inter_weight, max_inter_weight, bandwidth, pulse_rate, max_deriv, data_0, max_delay=1, store_data_time=None):
        # define parameters
        self._num_units = num_units
        self._input_weight = input_weight

        self._min_inter_weight = min_inter_weight
        self._max_inter_weight = max_inter_weight

        max_inter_delay = 1
        self._max_inter_delay = max_inter_delay

        self._bandwidth = bandwidth
        self._pulse_rate = pulse_rate
        self._max_deriv = max_deriv

        # simulation parameters
        self.dt = 1.0
        self.t = 0

        self._init_connectivity(num_units, min_inter_weight, max_inter_weight, max_inter_delay)

        self._init_vectorized_encoders(num_units, bandwidth, pulse_rate, max_deriv, data_0)


        # storing activity
        self.record_spikes_begin = 0
        self.store_spike_times = []
        self.store_spike_units = []

        self.cluster_counts = []
        self.curr_cluster_count = 0

        self._store_data_time = store_data_time
        if store_data_time is not None:
            self._x_store = np.zeros((store_data_time, num_units))
            self._z_store = np.zeros((store_data_time, num_units))
            self._sum_z_store = np.zeros(store_data_time)

    def _init_connectivity(self, num_units, min_inter_weight, max_inter_weight, max_inter_delay):

        assert max_inter_delay == 1

        self.W = min_inter_weight +  (max_inter_weight - min_inter_weight) * np.random.random((num_units, num_units * max_inter_delay))
        self.W = 0.5 * (self.W - np.transpose(self.W))

        for k in range(num_units):
            self.W[k, k] = 0.0

    def _init_vectorized_encoders(self, num_units, bandwidth, pulse_rate, max_deriv, data_0):
        self._encoder = vectorized_derivative_encoder(num_units=num_units, bandwidth=bandwidth, pulse_rate=pulse_rate, max_deriv=max_deriv, data_0=data_0)
        self.last_z = np.zeros(num_units)

    def reset_encoders(self, data_0):
        self._init_vectorized_encoders(self._num_units, self._bandwidth, self._pulse_rate, self._max_deriv, data_0)

    def step(self, data_value):

        # calculate all-to-all input
        all_input = np.dot(self.W, self.last_z)

        # step all units
        [x, z, data_spike_now, previous_desired_spike_was_buy] = self._encoder.step(self._input_weight * data_value + all_input)

        # history
        self.last_z[:] = z[:]


        if self._store_data_time is not None:
            self._x_store[self.t, :] = -(1.0/self._encoder.g1) * x[:]
            self._z_store[self.t, :] = z[:]


            self._sum_z_store[self.t] = np.sum(z)
            #self._sum_z_store[self.t] = np.sum(np.dot(self.W, z))


        self.t = self.t + self.dt

        # calculate sum output
        return [np.sum(z), x, z, data_spike_now, previous_desired_spike_was_buy]

    def get_x_store(self):
        return self._x_store

    def get_z_store(self):
        return self._z_store

    def print_z_store_to_file(self, folder, postfix=None):
        #f = open(folder + '/z_store.txt', 'w')
        #for t in range(0, self._store_data_time):
        #    f.write()
        np.savetxt(folder + '/z_store.txt', self._z_store, fmt='%d')

    def plot_pulse_sequence(self, folder, unit=0, start_time=0, end_time=-1, postfix=None):
        if self._store_data_time is not None:
            if postfix is None:
                postfix = ''

            fig1 = plt.figure(figsize=(20, 10))
            ax1 = fig1.add_subplot(1,1,1)

            ax1.plot(self._z_store[start_time:end_time, unit], 'r-')
            ax1.set_ylim([-1.1, 1.1])
            ax1.axhline(y=0, color='b')

            fig1.savefig(folder + '/' + 'z_unit_' + str(unit) + postfix +  '.png', dpi=100)
        else:
            pass

    def plot_sampled_reconstruction(self, folder, unit=0, initial_data=0, start_time=0, end_time=-1, additional_data=None, postfix=None):
        if self._store_data_time is not None:
            pass
        else:
            pass

    def plot_continuous_reconstruction(self, folder, unit=0, initial_data=0, start_time=0, end_time=-1, additional_data=None, postfix=None):
        if self._store_data_time is not None:
            if postfix is None:
                postfix = ''

            fig1 = plt.figure(figsize=(20, 10))
            ax1 = fig1.add_subplot(1,1,1)

            reconstructed_signal = np.zeros(self._store_data_time)

            s1 = initial_data


            for t in range(0, self._store_data_time):
                s1 += self._z_store[t, unit] * self.dt * self._encoder.bStar
                reconstructed_signal[t] = s1

            ax1.plot(reconstructed_signal, 'r-')

            if additional_data is not None:
                ax1.plot(additional_data, 'b-')

            fig1.savefig(folder + '/' + 'continuous_reconstruction_unit_' + str(unit) + postfix +  '.png', dpi=100)
        else:
            pass

    def plot_continuous_reconstruction_from_sum(self, folder, initial_data=0, start_time=0, end_time=-1, additional_data=None, postfix=None):
        if self._store_data_time is not None:
            if postfix is None:
                postfix = ''

            fig1 = plt.figure(figsize=(20, 10))
            ax1 = fig1.add_subplot(1,1,1)

            reconstructed_signal = np.zeros(self._store_data_time)

            s1 = initial_data


            for t in range(0, self._store_data_time):
                s1 += self._sum_z_store[t] * self.dt * self._encoder.bStar / self._num_units
                reconstructed_signal[t] = s1

            ax1.plot(reconstructed_signal, 'r-')

            if additional_data is not None:
                ax1.plot(additional_data, 'b-')

            fig1.savefig(folder + '/' + 'continuous_reconstruction_sum_' + postfix +  '.png', dpi=100)
        else:
            pass


    def plot_prediction_from_unit(self, folder, actual_data, unit=0, start_time=0, end_time=-1, prediction_scale=1.0, postfix=None):
        if self._store_data_time is not None:
            if postfix is None:
                postfix = ''

            fig1 = plt.figure(figsize=(20, 10))
            ax1 = fig1.add_subplot(1,1,1)

            predicted_signal = np.zeros(self._store_data_time)

            for t in range(0, self._store_data_time):
                change = prediction_scale * self._z_store[t, unit] * self.dt * self._encoder.bStar
                predicted_signal[t] = actual_data[t] + change

            ax1.plot(predicted_signal, 'r-')

            ax1.plot(actual_data, 'b-')

            fig1.savefig(folder + '/' + 'prediction_from_unit_' + str(unit) + postfix +  '.png', dpi=100)
        else:
            pass


    def plot_prediction_from_sum(self, folder, actual_data, start_time=0, end_time=-1, prediction_scale=1.0, postfix=None):
        if self._store_data_time is not None:
            if postfix is None:
                postfix = ''

            fig1 = plt.figure(figsize=(20, 10))
            ax1 = fig1.add_subplot(1,1,1)

            predicted_signal = np.zeros(self._store_data_time)

            for t in range(0, self._store_data_time):
                change = prediction_scale * self._sum_z_store[t] * self.dt * 1.0/self._num_units * self._encoder.bStar
                predicted_signal[t] = actual_data[t] + change

            ax1.plot(predicted_signal, 'r-')

            ax1.plot(actual_data, 'b-')

            fig1.savefig(folder + '/' + 'prediction_from_sum_' + postfix +  '.png', dpi=100)
        else:
            pass

    def plot_normalized_derivative_from_sum(self, folder, start_time=0, end_time=-1, additional_data=None):
        if self._store_data_time is not None:
            fig1 = plt.figure(figsize=(20, 10))

            if additional_data is not None:
                ax1 = fig1.add_subplot(2,1,1)
                ax2 = fig1.add_subplot(2,1,2)
            else:
                ax1 = fig1.add_subplot(1,1,1)

            ax1.plot( (1.0/self._num_units) * self._sum_z_store[start_time:end_time], 'k-')
            ax1.axhline(y=0, color='green')
            ax1.set_ylim([-1.2, 1.2])

            if additional_data is not None:
                ax2.plot(additional_data, 'b-')

            fig1.savefig(folder + '/' + 'normalized_derivative.png', dpi=100)

        else:
            pass










