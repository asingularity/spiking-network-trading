# -*- coding: utf-8 -*-

import numpy as np

from net.traders.trader import Trader


class SwitchingTrader(Trader):
    def __init__(self, params_dict):
        '''
            this is an object which takes a multidimensional input, and returns a trading (buy/sell) signal
            Network should be renamed to Analyst to complete the analogy

            network should not be used before training!!! also important after reset()!!!
        '''

        self._analysis_data_dimension = params_dict['analysis_data_dimension']

        self._network_trained = False

        self._init_data_storage()

        self.t = 0
        self._last_reset_t = 0
        self._last_action = None

    def _init_data_storage(self):
        self._store_window = 2
        self._data_store = np.zeros((self._store_window, self._analysis_data_dimension))

        self._last_norm_sum_z = None
        self._norm_sum_z = None

    def step(self, analysis_data):
        '''
        '''

        self._data_store = np.roll(self._data_store, 1, axis=0)
        self._data_store[0, :] = analysis_data[:]

        sum_z = np.sum(analysis_data)
        self._last_norm_sum_z = self._norm_sum_z
        self._norm_sum_z = sum_z * (1.0 / self._analysis_data_dimension)
        if self._last_norm_sum_z is None:
            self._last_norm_sum_z = self._norm_sum_z

        action = None
        t = self.t

        if t % 23400 == 23395:
            action = 'close'

        do_not_trade = True

        if t % 23400 > 300 and t % 23400 < 23380:
            do_not_trade = False

        reverse = True

        if self._norm_sum_z > 0.0 and self._last_norm_sum_z <= 0.0 and not do_not_trade:
            if not reverse:
                action = 'buy'
            else:
                action = 'short_sell'

        if self._norm_sum_z < 0.0 and self._last_norm_sum_z >= 0.0 and not do_not_trade:
            if not reverse:
                action = 'short_sell'
            else:
                action = 'buy'

        self.t = self.t + 1

        return action

    def reset(self):
        '''
            should be a beginning of day reset
        '''

        self._last_reset_t = self.t
