

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
from math import factorial
from math import pow
from math import pi
np.set_printoptions(suppress=True)

from net.algorithms.algorithm import Algorithm


from net.networks.parallel_delayed_encoder_network import ParallelDelayedEncoderNetwork


class ParallelDelayedEncoderAlgorithm(Algorithm):
    def __init__(self, data_source, params_dict, max_time=None):
        '''
        params_dict = {'trading_index' : 0, }
        '''
        super(ParallelDelayedEncoderAlgorithm, self).__init__(data_source, params_dict, max_time)

        if max_time is None:
            self._max_time = self._max_time - 1
        else:
            self._max_time = max_time

        self._data_source = data_source

        self._trading_index = params_dict['trading_index']

        initial_data = data_source.get_current_value(self._trading_index)
        self._initial_data = initial_data

        self._num_units = params_dict['num_units']
        self._tau = params_dict['tau']
        self._dt = params_dict['dt']
        self._label = params_dict['label']
        self._filter_timescale = params_dict['filter_wavelength']

        self._input_gain = params_dict['input_gain']

        if 'num_layers' in params_dict:
            self._num_layers = params_dict['num_layers']
        else:
            self._num_layers = 1

        if 'prediction_factor' in params_dict:
            self._prediction_factor = params_dict['prediction_factor']  # should be 1.0!
        else:
            self._prediction_factor = 1.0  # should be 1.0!

        self._nets = []
        for k in range(self._num_layers):
            self._nets.append(ParallelDelayedEncoderNetwork(params_dict))
            #print 'before: ' + str(params_dict['du_max'])
            params_dict['du_max'] = params_dict['du_max'] * (2.0 * pi * params_dict['BW'])
            #params_dict['label'] = str(int(params_dict['label']) + 1)
            #print 'after: ' + str(params_dict['du_max'])
            #params_dict['num_units'] = 2 * params_dict['num_units']

        self._t_value = []
        self._filtered_input = []
        self._derivative_output = []
        self._predicted_output = []

        self._last_zero_crossing_search_value = None

        # algorithm settings
        self._data_type = params_dict['input_data_type']  # 'original', 'filtered'
        self._zero_crossing_signal = params_dict['zero_crossing_signal']  # 'input_signal', 'derivative', 'predicted_signal'

    def step(self, holding, holding_time):
        t = self._data_source.get_current_time()

        action = None

        an_offset = 0.0

        #if t % 23400 == 1:
        #    self._net.reset_encoders(self._data_source.get_current_value(self._trading_index))

        current_price = self._data_source.get_current_value(self._trading_index)
        past_prices = self._data_source.get_past_values(self._trading_index, steps=self._filter_timescale)

        if self._data_type is 'original':
            y_value = current_price
        elif self._data_type is 'filtered':
            y_value = self._input_gain * (np.sum(past_prices[self._filter_timescale / 2:self._filter_timescale]) - np.sum(past_prices[0:self._filter_timescale / 2])) / (self._filter_timescale * 1.0)
            y_value += an_offset
        else:
            print 'unknown signal type for input: ' + self._data_type
            assert(False)

        temp_input_signal_value = y_value
        predicted_signal_value = y_value
        for k in range(self._num_layers):
            derivative_value, _, _ = self._nets[k].step(input_signal_value=temp_input_signal_value)
            temp_input_signal_value = derivative_value
            predicted_signal_value += (derivative_value / factorial(k + 1)) * pow((self._tau * self._prediction_factor), (k + 1))

        self._t_value.append(t)
        self._filtered_input.append(y_value)
        self._derivative_output.append(derivative_value)
        self._predicted_output.append(predicted_signal_value)

        if t % 23400 == 23395:
            action = 'close'

        do_not_trade = True

        if t % 23400 > 300 and t % 23400 < 23380:
            do_not_trade = False

        reverse = False

        if self._zero_crossing_signal is 'input_signal':
            zero_crossing_search_value = y_value
        elif self._zero_crossing_signal is 'derivative':
            zero_crossing_search_value = derivative_value
        elif self._zero_crossing_signal is 'predicted_signal':
            zero_crossing_search_value = predicted_signal_value
        else:
            print 'unknown signal typ for zero crossing: ' + self._zero_crossing_signal
            assert(False)

        if self._last_zero_crossing_search_value is not None:
            if zero_crossing_search_value > an_offset and self._last_zero_crossing_search_value <= an_offset and not do_not_trade:
                if not reverse:
                    action = 'buy'
                else:
                    action = 'short_sell'

            if zero_crossing_search_value < an_offset and self._last_zero_crossing_search_value >= an_offset and not do_not_trade:
                if not reverse:
                    action = 'short_sell'
                else:
                    action = 'buy'

        self._last_zero_crossing_search_value = zero_crossing_search_value

        return action, self._trading_index

    def finalize_outputs(self):
        '''
            #print 'finalize outputs'
            #print self._t_value[plot_t[0]:plot_t[1]]
            #print self._filtered_input[plot_t[0]:plot_t[1]]
            #print self._derivative_output[plot_t[0]:plot_t[1]]
            #print self._predicted_output[plot_t[0]:plot_t[1]]
        '''

        if self._output_folder is not None:
            max_t = self._max_time
            plot_t = [max_t - 8000.0, max_t]

            fig = plt.figure(figsize=(20, 10))
            ax = fig.add_subplot(2, 1, 1)

            plot_t[0] = int(plot_t[0])
            plot_t[1] = int(plot_t[1])

            ax.plot(self._t_value[plot_t[0]:plot_t[1]], self._predicted_output[plot_t[0]:plot_t[1]], 'g-')
            #ax.axhline(y=0, color='r')
            #ax = fig.add_subplot(3, 1, 2)

            ax.plot(self._t_value[plot_t[0]:plot_t[1]], self._filtered_input[plot_t[0]:plot_t[1]], 'k-')

            #ax.set_ylim([-1.1, 1.1])
            ax = fig.add_subplot(2, 1, 2)
            ax.plot(self._t_value[plot_t[0]:plot_t[1]], self._derivative_output[plot_t[0]:plot_t[1]], 'b-')
            ax.axhline(y=0, color='r')

            Filename = self._output_folder + '/temp_' + self._label + '.png'
            fig.savefig(Filename, dpi=100)
            plt.close()

    def _finalize_outputs(self):
        '''
            fix and rename to finalize_outputs(self)
        '''

        if self._output_folder is not None:

            initial_data = self._initial_data
            net = self._net
            data_source_0 = self._data_source
            T = self._max_time
            data_index = self._trading_index

            net.plot_pulse_sequence(folder=self._output_folder, unit=0, start_time=0, end_time=T, postfix=None)

            net.plot_sampled_reconstruction(folder=self._output_folder, unit=0, initial_data=initial_data, start_time=0, end_time=T,
                                            additional_data=data_source_0.get_past_values(data_index, steps=T, step_size=1, order=1), postfix=None)

            net.plot_continuous_reconstruction(folder=self._output_folder, unit=0, initial_data=initial_data, start_time=0, end_time=T,
                                            additional_data=data_source_0.get_past_values(data_index, steps=T, step_size=1, order=1), postfix=None)

            net.plot_continuous_reconstruction_from_sum(folder=self._output_folder, initial_data=initial_data, start_time=0, end_time=T,
                                            additional_data=data_source_0.get_past_values(data_index, steps=T, step_size=1, order=1), postfix=None)

            #net.plot_prediction_from_sum(folder=results_folder, actual_data=data_source_0.get_past_values(data_index, steps=T, step_size=1, order=1),
            #                                start_time=0, end_time=T, prediction_scale=prediction_scale, postfix=None)

            #net.plot_prediction_from_unit(folder=results_folder, actual_data=data_source_0.get_past_values(data_index, steps=T, step_size=1, order=1),
            #                                unit=0, start_time=0, end_time=T, prediction_scale=prediction_scale, postfix=None)

            net.plot_normalized_derivative_from_sum(folder=self._output_folder, start_time=0, end_time=T,
                                            additional_data=data_source_0.get_past_values(data_index, steps=T, step_size=1, order=1))
            plt.close('all')
