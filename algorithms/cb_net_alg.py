# -*- coding: utf-8 -*-


from net.algorithms.algorithm import Algorithm
from rl_cb_net.rl_cb_network import CBNetwork


class CBNetAlgorithm(Algorithm):

    def __init__(self, data_source, params_dict, max_time=None):
        super(CBNetAlgorithm, self).__init__(data_source, params_dict, max_time)

        self.mode = 'train'
        self.time_in_mode = 0
        self.num_input_units = params_dict['num_input_units']

    def step(self, holding, holding_time):
        '''
            step network one data point

            two ways:

                1. train network for J steps, run it for K
                        with conditions:
                            K > tau (predict time)
                                because network has to run up to current input time, since input for training is always tau behind current time
                            23400 % (J + K) == 0
                                so that you never train on previous day for current day
                            any open positions closed when training period begins OR wait until they are closed by the network

                    Train period:

                    Run period:


                2. copy of a network running in real time

        '''

        # set mode
        if self.mode == 'train' and self.time_in_mode > self.time_J:
            self.mode = 'run'
            self.time_in_mode = 0

            # HERE, we need to run ahead to current time (catch up!)

        if self.mode == 'run' and self.time_in_mode > self.time_K:
            self.mode = 'train'
            self.time_in_mode = 0

        price_history_current = self._data_source.get_past_values(self._trading_index, steps=self.m, step_size=self.d)

        # for this, we need to add an offset parameter to data_source.get_past_values, and set that offset to t_predict
        price_history_for_training = self._data_source.get_past_values(self._trading_index, steps=self.m, step_size=self.d)

        input_spike_times, input_spike_units = self._convert_price_history_to_input_spikes(num_units=self.num_input_units, price_history=price_history)

        if self.mode == 'train':


            ouput_units_to_reward = []
        elif self.mode == 'run':
            output_units_to_reward = None
        else:
            assert False, 'self.mode is invalid: ' + str(self.mode)


        c_resp_string = net.step(input_spike_times, input_spike_units, output_units_to_reward, time_to_run_after_last_input_spike)

        c_resp_split = (c_resp_string.replace('\x00', '')).split()

        num_out_buy = int(c_resp_split[0])
        num_out_sell = int(c_resp_split[1])


    def finalize_outputs(self):
        pass
