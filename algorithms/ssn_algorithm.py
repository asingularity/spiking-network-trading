
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
#import os
import numpy as np
import math
#import random

#from net.net_utils.set_results_folder import results_folder

from net.algorithms.algorithm import Algorithm
from net.networks.simple_mapping_network import SimpleMappingNetwork as Network


class SSNAlgorithm(Algorithm):
    def __init__(self, data_source, params_dict, max_time=None):
        '''
        this algorithm will encode a (filtered) data input signal to the network, and run the network
        should it map to prediction (future) of same signal?

        params_dict = {'trading_index' : 0}
        '''

        super(SSNAlgorithm, self).__init__(data_source, params_dict, max_time)

        trading_index = params_dict['trading_index']

        self._trading_index = trading_index

        # how many quantized states to use for signal?
        # THIS IS NOT USED MUST FIX
        signal_dimension = 20
        num_delayed_inputs = 10
        self._delay_step = 5

        self._signal_dimension = signal_dimension
        self._num_delayed_inputs = num_delayed_inputs

        self._binary_input_dimension = signal_dimension * num_delayed_inputs
        self._binary_output_dimension = signal_dimension

        self._TEMP = 0

        self._TEMP_MIN = 9e9
        self._TEMP_MAX = -9e9

        self._prev_data_bin = 0

        self._t = 0

    def init(self):
        self._map_params = self._get_mapping_network_parameters()
        self._net = Network(params_dict=self._map_params)

    def _get_mapping_network_parameters(self):
        map_params = {}
        map_params['steps_behind'] = 0  # prediction time! 4? 128
        map_params['input_store_time'] = 23400 * 40
        map_params['binary_input_dimension'] = self._binary_input_dimension
        map_params['binary_output_dimension'] = self._binary_output_dimension
        map_params['units_per_signal'] = 5
        map_params['network_timesteps_per_input_timestep'] = 1
        print 'self._output_folder: ' + str(self._output_folder)
        map_params['output_folder'] = self._output_folder

        map_params['network_params'] = self._get_network_parameters(self._binary_input_dimension, self._binary_output_dimension, map_params['units_per_signal'])

        return map_params

    def _get_network_parameters(self, binary_input_dimension, binary_output_dimension, units_per_signal):

        network_params = {}

        network_params['recompute_connectivity'] = True

        network_params['num_units'] = 1024 * 2  # * 5
        network_params['num_input_units'] = binary_input_dimension * units_per_signal + binary_output_dimension * units_per_signal  # for display in different color
        network_params['active_proportion_per_step'] = 0.05
        network_params['unit_threshold'] = 0.5
        network_params['active_proportion_fixed'] = True  # if False, it acts as a max and threshold is as set above

        network_params['allow_self_connection'] = False  # NEED TO IMPLEMENT THIS!

        network_params['connection_proportion'] = 0.05
        network_params['connection_max_delay'] = 5
        network_params['learning_rate'] = 0.005 * 0.25  # * 0.5  # * 0.25
        network_params['learning_pre_decay'] = 0.0  # 0.65 stable, 0.75 unstable

        network_params['initial_weights_randomized'] = True
        network_params['initial_weights'] = 0.4

        network_params['initial_state_randomized'] = True
        network_params['initial_state'] = 0.5

        return network_params

    def f(self, x):
        # np.sin(x * 0.2)  # + np.sin(x * 0.31)  # - np.cos(x * 0.11)
        return np.sin(x * 0.2) + np.sin(x * 0.31)

    def min_max_f(self):
        #return[-1.0, 1.0]
        return[-2.0, 2.0]

    def step(self, holding, holding_time):
        # current_price = self._data_source.get_current_value(self._trading_index)
        # past_prices = self._data_source.get_past_values(self._trading_index, steps=self._filter_timescale)
        # curr_data_value = (np.sum(past_prices[self._filter_timescale / 2:self._filter_timescale]) - np.sum(past_prices[0:self._filter_timescale / 2])) / (self._filter_timescale * 1.0)
        # self._filter_timescale = 16
        #current_output[self._prev_data_bin] = 1
        #self._prev_data_bin = data_bin
        #current_input[self._TEMP] = 1
        #current_output[self._TEMP] = 1
        # current_price = self._data_source.get_current_value(self._trading_index)
        # past_prices = self._data_source.get_past_values(self._trading_index, steps=self._filter_timescale)
        # curr_data_value = (np.sum(past_prices[self._filter_timescale / 2:self._filter_timescale]) - np.sum(past_prices[0:self._filter_timescale / 2])) / (self._filter_timescale * 1.0)
        #if self._t > self._filter_timescale:
        #if False:
        #    if curr_data_value > self._TEMP_MAX:
        #        self._TEMP_MAX = curr_data_value
        #        print 'min: ' + str(self._TEMP_MIN)
        #        print 'max: ' + str(self._TEMP_MAX)
        #
        #    if curr_data_value < self._TEMP_MIN:
        #        self._TEMP_MIN = curr_data_value
        #        print 'min: ' + str(self._TEMP_MIN)
        #        print 'max: ' + str(self._TEMP_MAX)

        # use self._num_delayed_inputs, self._signal_dimension,
        #     self._binary_input_dimension, self._binary_output_dimension
        #     self._delay_step

        self._data_min = self.min_max_f()[0]
        self._data_max = self.min_max_f()[1]
        num_bins = self._signal_dimension
        bin_size = (self._data_max - self._data_min) / num_bins

        # get data values to use for input and output (not counting prediction)
        input_data_values = self.f(np.arange(self._t - self._delay_step * (self._num_delayed_inputs - 1),
                                             self._t + self._delay_step, self._delay_step))
        output_data_value = self.f(self._t)

        input_data_bins = np.floor((input_data_values - self._data_min) / bin_size)

        for k in range(input_data_bins.shape[0]):
            if input_data_bins[k] < 0:
                input_data_bins[k] = 0
            if input_data_bins[k] > num_bins - 1:
                input_data_bins[k] = num_bins - 1

        input_data_bins = input_data_bins + np.arange(0, num_bins * self._num_delayed_inputs, num_bins)

        output_data_bin = math.floor((output_data_value - self._data_min) / bin_size)

        if output_data_bin < 0:
            output_data_bin = 0
        if output_data_bin > num_bins - 1:
            output_data_bin = num_bins - 1

        current_input = np.zeros(num_bins * self._num_delayed_inputs)
        current_output = np.zeros(num_bins)

        current_input[input_data_bins.astype(np.int)] = 1
        current_output[int(output_data_bin)] = 1

        self._net.step(current_input, current_output)

        # use predicted_future_data_value to determine action

        action = None

        #if holding and holding_time > self._steps_ahead - 1:
        #    action = 'close'

        #if (not holding) and future_price / current_price > 1.0 + self._seek_ratio:
        #    action = 'buy'

        #if (not holding) and future_price / current_price < 1.0 - self._seek_ratio:
        #    action = 'short_sell'

        self._t += 1
        return action, self._trading_index

    def finalize_outputs(self):
        if self._output_folder is not None:

            fig1 = plt.figure(figsize=(20, 10))
            ax1 = fig1.add_subplot(1, 1, 1)
            some_data = []
            ax1.plot(some_data, 'r-')
            fig1.savefig(self._output_folder + '/' + 'some_data.png', dpi=100)

            plt.close('all')
