# -*- coding: utf-8 -*-

import numpy as np
np.set_printoptions(suppress=True)

from net.algorithms.parallel_encoder_zero_crossing_algorithm import ParallelEncoderZeroCrossingAlgorithm
from net.traders.MLP_trader import MLPTrader


class ParallelEncoderToMLPAlgorithm(ParallelEncoderZeroCrossingAlgorithm):
    def __init__(self, data_source, params_dict, max_time=None):
        '''
            this algorithm will:
                gather data for a running window, train an MLP, then run and trade for some time
                MLP is trained for buy/sell signal (+1 / -1)
                not trained for trades which are not above commissions
                data set it is trained for is selected for trades that are above.
                alternative would be to train all points, or to train some for zero.
        '''

        super(ParallelEncoderToMLPAlgorithm, self).__init__(data_source, params_dict, max_time)

        self._predict_time = 128
        # initialize MLP
        self._trader = MLPTrader(params_dict={'training_window': 4000, 'train_every_k_steps': 1000,
                                              'hidden_layer_dimension': 20, 'analysis_data_dimension': params_dict['num_units'],
                                              'train_epochs': 5, 'action_threshold': 0.9, 'train_action_delay': self._predict_time})

        self._ratio_threshold = 0.00005

    def step(self, holding, holding_time):
        t = self._data_source.get_current_time()

        action = None

        if t % 23400 == 1:
            self._net.reset_encoders(self._data_source.get_current_value(self._trading_index))
            self._trader.reset()

        [sum_z, x, z, data_spike_now, previous_desired_spike_was_buy] = self._net.step(self._data_source.get_current_value(self._trading_index))

        self._last_norm_sum_z = self._norm_sum_z
        self._norm_sum_z = sum_z * (1.0 / self._num_units)
        if self._last_norm_sum_z is None:
            self._last_norm_sum_z = self._norm_sum_z

        # here, determine last_desired_action given self._trader._train_action_delay
        last_desired_action = 0

        past_value = self._data_source.get_past_value(self._trading_index, steps_back=self._predict_time)
        current_value = self._data_source.get_current_value(self._trading_index)

        if current_value / past_value > 1.0 + self._ratio_threshold:
            last_desired_action = 1

        if current_value / past_value < 1.0 - self._ratio_threshold:
            last_desired_action = 2

        action = self._trader.step(analysis_data=z, last_desired_action=last_desired_action)
        action_to_take = None

        if self._norm_sum_z > 0.0 and self._last_norm_sum_z <= 0.0:
            action_to_take = action

        if self._norm_sum_z < 0.0 and self._last_norm_sum_z >= 0.0:
            action_to_take = action

        return action_to_take, self._trading_index
