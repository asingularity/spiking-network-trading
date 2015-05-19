import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

# -*- coding: utf-8 -*-

#import numpy as np
from net.algorithms.algorithm import Algorithm
from rl_cb_net.rl_cb_network import CBNetwork


class CBNetAlgorithm(Algorithm):

    def __init__(self, data_source, params_dict, max_time=None):
        super(CBNetAlgorithm, self).__init__(data_source, params_dict, max_time)

        # only applies for training, since this is not a prediction routine
        self.training_threshold_ratio = params_dict['training_threshold_ratio']
        self.trading_sink_unit_diff_threshold = params_dict['trading_sink_unit_diff_threshold']

        self.NUMSRC = params_dict['NUMSRC']
        self.NUMRSVR = params_dict['NUMRSVR']
        self.NUMSINK = params_dict['NUMSINK']

        self.m = params_dict['embedding_m']
        self.d = params_dict['embedding_d']

        self.time_J = params_dict['time_train']
        self.time_K = params_dict['time_run']
        self.t_predict = params_dict['t_predict']

        self.plot_every_k_steps = params_dict['plot_every_k_steps']

        self._trading_index = params_dict['trading_index']

        self.mode = 'train'
        self.time_in_mode = 0

        self.wait_steps = 0

        # this is temporary. must be a better way to normalize input
        # or, should slowly change / use a running average
        self.input_normalizing_factor = data_source.get_current_value(self._trading_index)

        self.fig = plt.figure(figsize=(20, 10))
        self.ax = self.fig.add_subplot(1, 1, 1)

        self.net = CBNetwork(params_dict=params_dict)

    def step(self, holding, holding_time):
        '''
            use start_t parameter of data file in data file init! with m and d to guarantee no data history failure
            use offset in get_past_values!

            step network one data point

            two ways:

                1. train network for J steps, run it for K
                        with conditions:
                            K > tau (predict time)
                                because network has to run up to current input time, since input for training is always tau behind current time
                            J > tau (predict time)
                                network has to wait before training to have training data
                            23400 % (J + K) == 0
                                so that you never train on previous day for current day
                            any open positions closed when training period begins OR wait until they are closed by the network

                    Train period:

                    Run period:


                2. copy of a network running in real time

        '''

        if self._data_source.t % 100 == 0:
            print 'Time: ' + str(self._data_source.t)

        # set mode
        if self.mode == 'train' and self.time_in_mode > self.time_J:
            self.mode = 'run'
            self.time_in_mode = 0
            print 'In run mode'
            for tmp_step in range(self.t_predict):
                # correct indexing for offset?
                input_delay_vector = self._data_source.get_past_values(self._trading_index, steps=self.m, step_size=self.d, offset=(self.t_predict - tmp_step))
                _, _ = self._step_network_one_data_pt(input_delay_vector=input_delay_vector, reward_buy_1_sell_n1_none_0=0)

        if self.mode == 'run' and self.time_in_mode > self.time_K:
            self.mode = 'train'
            self.time_in_mode = 0
            action = 'close'
            print 'In train mode'

            # HERE we have to set a variable telling network to wait t_predict steps without doing anything
            self.wait_steps = self.t_predict

        if self.mode == 'train':

            if self.wait_steps > 0:
                self.wait_steps -= 1
            else:
                # does offset work correctly in data source?
                input_delay_vector = self._data_source.get_past_values(self._trading_index, steps=self.m, step_size=self.d, offset=self.t_predict)
                price_current = self._data_source.get_current_value(self._trading_index)

                if price_current / input_delay_vector[-1] > (1.0 + self.training_threshold_ratio):
                    rew = 1.0
                elif price_current / input_delay_vector[-1] < (1.0 - self.training_threshold_ratio):
                    rew = -1.0
                else:
                    rew = 0

                _, _ = self._step_network_one_data_pt(input_delay_vector=input_delay_vector, reward_buy_1_sell_n1_none_0=rew)

            action = None

            self.time_in_mode += 1

        elif self.mode == 'run':
            input_delay_vector = self._data_source.get_past_values(self._trading_index, steps=self.m, step_size=self.d, offset=0)
            num_out_buy, num_out_sell = self._step_network_one_data_pt(input_delay_vector=input_delay_vector, reward_buy_1_sell_n1_none_0=0)
            if num_out_buy > num_out_sell + self.trading_sink_unit_diff_threshold:
                action = 'buy'
            elif num_out_sell > num_out_buy + self.trading_sink_unit_diff_threshold:
                action = 'short_sell'
            else:
                action = None

            self.time_in_mode += 1

        else:
            assert False, 'self.mode is invalid: ' + str(self.mode)

        if self._data_source.t % self.plot_every_k_steps == 0:
            self.net.print_spike_raster(self._output_folder, self.fig, self.ax, prefix=str(self._data_source.t))

        return action, self._trading_index

    def _step_network_one_data_pt(self, input_delay_vector, reward_buy_1_sell_n1_none_0):

        input_spike_times, input_spike_units, time_to_run_after_last_input_spike = self._convert_input_vector_to_input_spikes(num_units=self.NUMSRC, input_vector=input_delay_vector)

        num_out_buy, num_out_sell = self.net.step(input_spike_times, input_spike_units, reward_buy_1_sell_n1_none_0, time_to_run_after_last_input_spike)

        return num_out_buy, num_out_sell

    def _convert_input_vector_to_input_spikes(self, num_units, input_vector):
        '''
            This is the function that determines network time per unit input time
        '''

        self.input_normalizing_factor = input_vector[0]

        min_ratio = 0.9999
        min_spike_time = 0.1

        max_ratio = 1.0001
        max_spike_time = 0.9

        #print '************************'
        #print input_vector

        # for now, assert:
        assert num_units == len(input_vector), 'for now num input units ' + str(num_units) + ' must equal input vector length ' + str(len(input_vector)) + '! '

        sp_times = []
        sp_units = []
        for input_unit in range(len(input_vector)):
            ratio = input_vector[input_unit] / self.input_normalizing_factor
            #print ratio
            tmp_spike_time = min_spike_time + (max_spike_time - min_spike_time) * ((ratio - min_ratio) / (max_ratio - min_ratio))
            tmp_spike_time = min(max(min_spike_time, tmp_spike_time), max_spike_time)
            sp_times.append(tmp_spike_time)
            sp_units.append(input_unit)
            #print new_times
        input_spike_times = np.array(sp_times)
        input_spike_units = np.array(sp_units)

        input_spike_times = np.concatenate((input_spike_times, 1.0 + input_spike_times))
        input_spike_units = np.concatenate((input_spike_units, input_spike_units))

        #print input_spike_times
        # have to sort both arrays in order of input_spike_times
        sorted_indices = np.argsort(input_spike_times)
        input_spike_units = input_spike_units[sorted_indices]
        input_spike_times = input_spike_times[sorted_indices]

        #print input_spike_times

        time_to_run_after_last_input_spike = 1.0 - np.amax(input_spike_times)

        return input_spike_times, input_spike_units, time_to_run_after_last_input_spike

    def _convert_input_vector_to_input_spikes_CRAP(self, num_units, input_vector):
        '''
            This is the function that determines network time per unit input time
        '''

        self.input_normalizing_factor = input_vector[0]

        min_ratio = 0.9999
        min_spikes = 2

        max_ratio = 1.0001
        max_spikes = 4

        #print '************************'
        #print input_vector

        # for now, assert:
        assert num_units == len(input_vector), 'for now num input units ' + str(num_units) + ' must equal input vector length ' + str(len(input_vector)) + '! '

        sp_times = np.array([])
        sp_units = np.array([])
        for input_unit in range(len(input_vector)):
            ratio = input_vector[input_unit] / self.input_normalizing_factor
            #print ratio
            num_tmp_spikes = min_spikes + (max_spikes - min_spikes) * ((ratio - min_ratio) / (max_ratio - min_ratio))
            num_tmp_spikes = min(max(min_spikes, num_tmp_spikes), max_spikes)
            new_times = np.linspace(0, 1.0, int(num_tmp_spikes), endpoint=False)
            sp_times = np.concatenate((sp_times, new_times))
            sp_units = np.concatenate((sp_units, input_unit * np.ones(new_times.shape[0])))
            #print new_times
        input_spike_times = sp_times
        input_spike_units = sp_units
        # have to sort both arrays in order of input_spike_times
        sorted_indices = np.argsort(input_spike_times)
        input_spike_units = input_spike_units[sorted_indices]
        input_spike_times = input_spike_times[sorted_indices]
        time_to_run_after_last_input_spike = 1.0 - np.amax(input_spike_times)

        return input_spike_times, input_spike_units, time_to_run_after_last_input_spike

    def finalize_outputs(self):
        pass
