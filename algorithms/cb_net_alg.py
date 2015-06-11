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

        self.debug_data_input = np.zeros(23400 * 20)
        self.debug_data_steps = 0

        # we want to correlate future ratio with current sink spikes
        # we will need to distinguish training / testing periods
        self.debug_all_net_sink_spike_ratio = np.ones(23400 * 20)
        self.debug_all_future_gain = np.ones(23400 * 20)
        self.debug_all_steps = 0

        self.debug_train_net_sink_spike_ratio = np.ones(23400 * 20)
        self.debug_train_future_gain = np.ones(23400 * 20)
        self.debug_train_steps = 0

        self.debug_run_net_sink_spike_ratio = np.ones(23400 * 20)
        self.debug_run_future_gain = np.ones(23400 * 20)
        self.debug_run_steps = 0

        self.mode = 'run'
        self.time_in_mode = self.time_K + self.time_J + 1

        self.wait_steps = 0

        # this is temporary. must be a better way to normalize input
        # or, should slowly change / use a running average
        # self.input_normalizing_factor = data_source.get_current_value(self._trading_index)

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
        action = None

        #if holding_time > 17:
        #    assert holding_time < 18, 'ERROR!!!! HOLDING TIME = ' + str(holding_time) + ', mode: ' + str(self.mode) + ', time in mode: ' + str(self.time_in_mode)

        use_filtered_data = False

        if self._data_source.t % 100 == 0:
            print 'Time: ' + str(self._data_source.t)

        # set mode
        if self.mode == 'train' and self.time_in_mode > self.time_J:
            self.mode = 'run'
            self.time_in_mode = 0
            print 'Switching to run mode: ' + str(self._data_source.t)

            if True:
                for tmp_step in range(self.t_predict):
                    # correct indexing for offset?
                    if use_filtered_data:
                        input_delay_vector = self._data_source.get_past_f_values(self._trading_index, steps=self.m, step_size=self.d, offset=(self.t_predict - tmp_step))
                    else:
                        input_delay_vector = self._data_source.get_past_values(self._trading_index, steps=self.m, step_size=self.d, offset=(self.t_predict - tmp_step))

                    _, _ = self._step_network_one_data_pt(input_delay_vector=input_delay_vector, reward_buy_1_sell_n1_none_0=0)
                    self.net.signal_restart_spike_files = True

        if self.mode == 'run' and self.time_in_mode > self.time_K:
            self.mode = 'train'
            self.time_in_mode = 0
            #action = 'close'
            #print 'close because switching to train'
            #print 'holding: ' + str(holding_time)
            print 'Switching to train mode: ' + str(self._data_source.t)

            # HERE we have to set a variable telling network to wait t_predict steps without doing anything
            self.wait_steps = self.t_predict

            # we will cheat here. algorithm would technically have to wait until having all training data without doing anything, then do all training at once
            #    so that data can be normalized

            data_for_training = self._data_source.get_future_values(self._trading_index, steps=self.time_J)
            self.data_min = np.amin(data_for_training)
            self.data_max = np.amax(data_for_training)
            print 'data min max: ' + str((self.data_min, self.data_max))
            # we will use future data and assert our trading takes place later than last data point used here.

            # self.time_J is training time steps

        if self.mode == 'train':
            if holding and holding_time > self.t_predict:
                action = 'close'

            if self.wait_steps > 0:
                self.wait_steps -= 1
                self.net.signal_restart_spike_files = True
            else:
                # does offset work correctly in data source?
                if use_filtered_data:
                    input_delay_vector = self._data_source.get_past_f_values(self._trading_index, steps=self.m, step_size=self.d, offset=self.t_predict)
                else:
                    input_delay_vector = self._data_source.get_past_values(self._trading_index, steps=self.m, step_size=self.d, offset=self.t_predict)

                price_past = self._data_source.get_past_value(self._trading_index, steps_back=self.t_predict)
                price_current = self._data_source.get_current_value(self._trading_index)

                if price_current / price_past > (1.0 + self.training_threshold_ratio):
                    rew = 1.0
                    #print 'TRAINING BUY!'
                elif price_current / price_past < (1.0 - self.training_threshold_ratio):
                    rew = -1.0
                    #print 'TRAINING S SELL!'
                else:
                    rew = 0

                #print price_current, input_delay_vector[-1], price_current / input_delay_vector[-1], (1.0 - self.training_threshold_ratio), rew
                #print np.amin(input_delay_vector), np.amax(input_delay_vector), len(input_delay_vector)
                debug_num_out_buy, debug_num_out_sell = self._step_network_one_data_pt(input_delay_vector=input_delay_vector, reward_buy_1_sell_n1_none_0=rew)

                self.debug_data_input[self.debug_data_steps] = price_past
                self.debug_data_steps += 1

                if debug_num_out_buy + debug_num_out_sell > 0:
                    self.debug_all_net_sink_spike_ratio[self.debug_all_steps] = (debug_num_out_buy * 1.0 - debug_num_out_sell * 1.0) / (debug_num_out_buy * 1.0 + debug_num_out_sell * 1.0)
                    self.debug_all_future_gain[self.debug_all_steps] = price_current / price_past
                    self.debug_all_steps += 1

                    self.debug_train_net_sink_spike_ratio[self.debug_train_steps] = (debug_num_out_buy * 1.0 - debug_num_out_sell * 1.0) / (debug_num_out_buy * 1.0 + debug_num_out_sell * 1.0)
                    self.debug_train_future_gain[self.debug_train_steps] = price_current / price_past
                    self.debug_train_steps += 1

            self.time_in_mode += 1

        elif self.mode == 'run':

            price_current = self._data_source.get_current_value(self._trading_index)
            price_future = self._data_source.get_future_value(self._trading_index, steps_ahead=self.t_predict)

            if use_filtered_data:
                input_delay_vector = self._data_source.get_past_f_values(self._trading_index, steps=self.m, step_size=self.d, offset=0)
            else:
                input_delay_vector = self._data_source.get_past_values(self._trading_index, steps=self.m, step_size=self.d, offset=0)

            num_out_buy, num_out_sell = self._step_network_one_data_pt(input_delay_vector=input_delay_vector, reward_buy_1_sell_n1_none_0=0)

            self.debug_data_input[self.debug_data_steps] = price_current
            self.debug_data_steps += 1

            if num_out_buy + num_out_sell > 0:
                self.debug_all_net_sink_spike_ratio[self.debug_all_steps] = (num_out_buy * 1.0 - num_out_sell * 1.0) / (num_out_buy * 1.0 + num_out_sell * 1.0)
                self.debug_all_future_gain[self.debug_all_steps] = price_future / price_current
                self.debug_all_steps += 1

                self.debug_run_net_sink_spike_ratio[self.debug_run_steps] = (num_out_buy * 1.0 - num_out_sell * 1.0) / (num_out_buy * 1.0 + num_out_sell * 1.0)
                self.debug_run_future_gain[self.debug_run_steps] = price_future / price_current
                self.debug_run_steps += 1

            action = None
            if holding and holding_time > self.t_predict:
                action = 'close'
                #print 'close because over t_predict'
                #print 'holding: ' + str(holding_time)

            if not holding:
                # BUG HERE ERROR!!!!!!!!!!!!!! THESE ARE REVERSED!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!
                if num_out_buy > num_out_sell + self.trading_sink_unit_diff_threshold:

                    action = 'buy'
                    #action = 'short_sell'
                    #print 'holding: ' + str(holding_time)
                    #print 'BUY! ' + str(num_out_buy - num_out_sell)
                elif num_out_sell > num_out_buy + self.trading_sink_unit_diff_threshold:
                    action = 'short_sell'
                    #print 'holding: ' + str(holding_time)
                    #action = 'buy'
                    #print 'SH SELL! ' + str(num_out_sell - num_out_buy)
                else:
                    action = None

            self.time_in_mode += 1

        else:
            assert False, 'self.mode is invalid: ' + str(self.mode)

        if self._data_source.t % self.plot_every_k_steps == 0:
            self._plot_corr()
            self.net.print_spike_raster(self._output_folder, self.fig, self.ax, prefix=str(self._data_source.t))

        if (self._data_source.t % 23400) > (23400 - self.t_predict):
            action = 'close'

        return action, self._trading_index

    def _plot_corr(self):

        self.ax.cla()
        self.ax.plot(self.debug_data_input[0:self.debug_data_steps])
        Filename = self._output_folder + '/debug_data_' + str(self._data_source.t) + '_steps.png'
        self.fig.savefig(Filename, dpi=100)

        self.debug_data_steps = 0

        if self.debug_all_steps > 0:

            s = self.debug_all_net_sink_spike_ratio[0:self.debug_all_steps]
            g = self.debug_all_future_gain[0:self.debug_all_steps] - 1.0

            corr_coef = np.corrcoef(np.array([list(s), list(g)]))[0, 1]

            self.ax.cla()
            self.ax.plot(s, 'k.-')
            self.ax.set_title(str(corr_coef))
            self.ax.axhline(y=0, color='r')
            #self.ax.set_ylim([-1.0, 1.0])
            Filename = self._output_folder + '/debug_s_ratio_ALL_' + str(self._data_source.t) + '_steps.png'
            self.fig.savefig(Filename, dpi=100)

            self.ax.cla()
            self.ax.plot(g, 'g.-')
            self.ax.set_title(str(corr_coef))
            self.ax.axhline(y=0, color='r')
            #self.ax.set_ylim([-1.0, 1.0])
            Filename = self._output_folder + '/debug_g_ratio_ALL_' + str(self._data_source.t) + '_steps.png'
            self.fig.savefig(Filename, dpi=100)

            self.debug_all_steps = 0

        if self.debug_train_steps > 0:

            s = self.debug_train_net_sink_spike_ratio[0:self.debug_train_steps]
            g = self.debug_train_future_gain[0:self.debug_train_steps] - 1.0

            self.ax.cla()
            corr_coef = np.corrcoef(np.array([list(s), list(g)]))[0, 1]
            self.ax.plot(s, 'k.-')
            self.ax.set_title(str(corr_coef))
            self.ax.axhline(y=0, color='r')
            #self.ax.set_ylim([-1.0, 1.0])
            Filename = self._output_folder + '/debug_s_TRAIN_' + str(self._data_source.t) + '_steps.png'
            self.fig.savefig(Filename, dpi=100)

            if True:
                self.ax.cla()
                self.ax.plot(g, 'g.-')
                self.ax.set_title(str(corr_coef))
                self.ax.axhline(y=0, color='r')
                #self.ax.set_ylim([-1.0, 1.0])
                Filename = self._output_folder + '/debug_g_TRAIN_' + str(self._data_source.t) + '_steps.png'
                self.fig.savefig(Filename, dpi=100)

            self.debug_train_steps = 0

        if self.debug_run_steps > 0:

            s = self.debug_run_net_sink_spike_ratio[0:self.debug_run_steps]
            g = self.debug_run_future_gain[0:self.debug_run_steps] - 1.0

            corr_coef = np.corrcoef(np.array([list(s), list(g)]))[0, 1]
            self.ax.cla()
            self.ax.plot(s, 'k.-')
            self.ax.set_title(str(corr_coef))
            self.ax.axhline(y=0, color='r')
            #self.ax.set_ylim([-1.0, 1.0])
            Filename = self._output_folder + '/debug_s_ratio_RUN_' + str(self._data_source.t) + '_steps.png'
            self.fig.savefig(Filename, dpi=100)

            if True:
                self.ax.cla()
                self.ax.plot(g, 'g.-')
                self.ax.set_title(str(corr_coef))
                self.ax.axhline(y=0, color='r')
                #self.ax.set_ylim([-1.0, 1.0])
                Filename = self._output_folder + '/debug_g_ratio_RUN_' + str(self._data_source.t) + '_steps.png'
                self.fig.savefig(Filename, dpi=100)

            self.debug_run_steps = 0

        plt.close()

    def _step_network_one_data_pt(self, input_delay_vector, reward_buy_1_sell_n1_none_0):

        input_spike_times, input_spike_units, time_to_run_after_last_input_spike = self._convert_input_vector_to_input_spikes(num_units=self.NUMSRC, input_vector=input_delay_vector)

        num_out_buy, num_out_sell = self.net.step(input_spike_times, input_spike_units, reward_buy_1_sell_n1_none_0, time_to_run_after_last_input_spike)
        #print num_out_buy, num_out_sell
        #assert num_out_sell == 0, 'WOAODJNFJAOS'
        return num_out_buy, num_out_sell

    def _convert_input_vector_to_input_spikes_ISI(self, num_units, input_vector):
        '''
            This is the function that determines network time per unit input time
        '''

        min_val = 4.0 #self.data_min  # np.amin(input_vector) #-1.0
        min_isi = 0.1

        max_val = 7.0 #self.data_max  # np.amax(input_vector)
        max_isi = 0.5

        max_input_run_time = 1.0

        # for now, assert:
        assert num_units == len(input_vector), 'for now num input units ' + str(num_units) + ' must equal input vector length ' + str(len(input_vector)) + '! '

        sp_times = []
        sp_units = []
        for input_unit in range(len(input_vector)):
            val = input_vector[input_unit]
            #print ratio
            #assert val
            tmp_isi = min_isi + (max_isi - min_isi) * ((val - min_val) / (max_val - min_val))
            tmp_isi = min(max(min_isi, tmp_isi), max_isi)

            tmp_spike_time = 0
            while tmp_spike_time < max_input_run_time:
                sp_times.append(tmp_spike_time)  # + (1e-3 * input_unit))
                sp_units.append(input_unit)

                tmp_spike_time += tmp_isi

            #print new_times
        input_spike_times = np.array(sp_times)
        input_spike_units = np.array(sp_units)

        #print input_spike_times
        # have to sort both arrays in order of input_spike_times
        sorted_indices = np.argsort(input_spike_times)
        input_spike_units = input_spike_units[sorted_indices]
        input_spike_times = input_spike_times[sorted_indices]

        time_to_run_after_last_input_spike = max_input_run_time - np.amax(input_spike_times)
        assert np.amin(input_spike_times) >= 0.0 and np.amin(input_spike_times) <= np.amax(input_spike_times) and np.amax(input_spike_times) <= max_input_run_time, 'asdfaojsfnas'
        return input_spike_times, input_spike_units, time_to_run_after_last_input_spike

    def _convert_input_vector_to_input_spikes(self, num_units, input_vector):
        '''
            This is the function that determines network time per unit input time
        '''

        min_val = self.data_min  # np.amin(input_vector) #-1.0
        min_spike_time = 0.01

        max_val = self.data_max  # np.amax(input_vector)
        max_spike_time = 0.99

        max_input_run_time = 1.0

        # for now, assert:
        assert num_units == len(input_vector), 'for now num input units ' + str(num_units) + ' must equal input vector length ' + str(len(input_vector)) + '! '
        
        sp_times = []
        sp_units = []
        for input_unit in range(len(input_vector)):
            val = input_vector[input_unit]
            #print ratio
            #assert val
            tmp_spike_time = min_spike_time + (max_spike_time - min_spike_time) * ((val - min_val) / (max_val - min_val))
            tmp_spike_time = min(max(min_spike_time, tmp_spike_time), max_spike_time)
            sp_times.append(tmp_spike_time)  # + (1e-3 * input_unit))
            sp_units.append(input_unit)
            #print new_times
        input_spike_times = np.array(sp_times)
        input_spike_units = np.array(sp_units)
        
        # DEBUGGING ONLY
        #input_spike_times = np.arange(len(input_vector)) * (1.0 / len(input_vector))
        #input_spike_units = np.arange(len(input_vector))

        #input_spike_times = np.concatenate((input_spike_times, 1.0 + input_spike_times))
        #input_spike_units = np.concatenate((input_spike_units, input_spike_units))

        #print input_spike_times
        # have to sort both arrays in order of input_spike_times
        sorted_indices = np.argsort(input_spike_times)
        input_spike_units = input_spike_units[sorted_indices]
        input_spike_times = input_spike_times[sorted_indices]

        #print input_spike_times
        time_to_run_after_last_input_spike = max_input_run_time - np.amax(input_spike_times)
        assert np.amin(input_spike_times) >= 0.0 and np.amin(input_spike_times) <= np.amax(input_spike_times) and np.amax(input_spike_times) <= max_input_run_time, 'asdfaojsfnas'
        return input_spike_times, input_spike_units, time_to_run_after_last_input_spike

    def finalize_outputs(self):
        pass
