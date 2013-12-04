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

        super(ParallelEncoderZeroCrossingAlgorithm, self).__init__(data_source, params_dict, max_time)

        # initialize MLP
        self._trader = MLPTrader(params_dict={})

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
        last_desired_action = ???
        action = self._trader.step(analysis_data=z, last_desired_action)

        return action, self._trading_index
