

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
np.set_printoptions(suppress=True)

from net.algorithms.algorithm import Algorithm


from net.networks.parallel_encoder_network import ParallelEncoderNetwork


class ParallelEncoderZeroCrossingAlgorithm(Algorithm):
    def __init__(self, data_source, params_dict, max_time=None):
        '''
        params_dict = {'trading_index' : 0, 'bandwidth' : (20.0 / 1024.0) * 0.1, 'num_units' : 100,
                       'input_weight' : 1.0, 'min_inter_weight' : -0.01 * 0.25 * 2.0,
                       'max_inter_weight' : 0.0, 'pulse_rate' : 2.0 * (20.0 / 1024.0) * 0.1,
                       'max_deriv' : 0.0005}
        '''
        super(ParallelEncoderZeroCrossingAlgorithm, self).__init__(data_source, params_dict, max_time)

        if max_time is None:
            self._max_time = self._max_time - 1
        else:
            self._max_time = max_time

        self._data_source = data_source

        self._trading_index = params_dict['trading_index']  # 0
        bandwidth = params_dict['bandwidth']  # (20.0/1024.0) * 0.1
        num_units = params_dict['num_units']  # 100
        input_weight = params_dict['input_weight']  # 1.0
        min_inter_weight = params_dict['min_inter_weight']  # -0.01 * 0.25 * 2.0
        max_inter_weight = params_dict['max_inter_weight']  # 0.0
        pulse_rate = params_dict['pulse_rate']  # 2.0 * bandwidth
        max_deriv = params_dict['max_deriv']  # 0.0005
        
        if 'max_delay' in params_dict:
            max_delay = params_dict['max_delay']
        else:
            max_delay = 1
        
        initial_data = data_source.get_current_value(self._trading_index)
        self._initial_data = initial_data

        self._num_units = num_units
        self._net = ParallelEncoderNetwork(num_units=num_units, input_weight=input_weight, min_inter_weight=min_inter_weight,
                                           max_inter_weight=max_inter_weight, bandwidth=bandwidth, pulse_rate=pulse_rate,
                                           max_deriv=max_deriv, data_0=initial_data,
                                           store_data_time=self._max_time, max_delay=max_delay)

        self._last_norm_sum_z = None
        self._norm_sum_z = None
        #self.net, self.bandwidth = init_net_artificial_data(num_units, initial_data, T)

    def step(self, holding, holding_time):
        t = self._data_source.get_current_time()

        action = None

        if t % 23400 == 1:
            self._net.reset_encoders(self._data_source.get_current_value(self._trading_index))

        [sum_z, x, z, data_spike_now, previous_desired_spike_was_buy] = self._net.step(self._data_source.get_current_value(self._trading_index))

        self._last_norm_sum_z = self._norm_sum_z
        self._norm_sum_z = sum_z * (1.0 / self._num_units)
        if self._last_norm_sum_z is None:
            self._last_norm_sum_z = self._norm_sum_z

        if t % 23400 == 23395:
            action = 'close'

        do_not_trade = True

        if t % 23400 > 300 and t % 23400 < 23380:
            do_not_trade = False

        #reverse = False
        #if abs(self._norm_sum_z) < 0.2:
        reverse = True
        #else:
        #    print '!!! ' + str((self._norm_sum_z))

        if self._norm_sum_z > 0.0 and self._last_norm_sum_z <= 0.0 and not do_not_trade:
            #print abs(self._norm_sum_z)
            if not reverse:
                action = 'buy'
                #print 'NR buy'
            else:
                action = 'short_sell'

        if self._norm_sum_z < 0.0 and self._last_norm_sum_z >= 0.0 and not do_not_trade:
            #print abs(self._norm_sum_z)
            if not reverse:
                action = 'short_sell'
                #print 'NR short sell'
            else:
                action = 'buy'
            #assert False
        return action, self._trading_index

    def finalize_outputs(self):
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
