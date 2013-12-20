# -*- coding: utf-8 -*-

import numpy as np
np.set_printoptions(suppress=True)

from net.algorithms.parallel_encoder_zero_crossing_algorithm import ParallelEncoderZeroCrossingAlgorithm
from net.traders.switching_trader import SwitchingTrader


class ParallelEncoderToSwitchingTraderAlgorithm(ParallelEncoderZeroCrossingAlgorithm):
    def __init__(self, data_source, params_dict, max_time=None):
        '''
            this algorithm will:
                gather data for a running window, train an MLP, then run and trade for some time
                MLP is trained for buy/sell signal (+1 / -1)
                not trained for trades which are not above commissions
                data set it is trained for is selected for trades that are above.
                alternative would be to train all points, or to train some for zero.
        '''

        super(ParallelEncoderToSwitchingTraderAlgorithm, self).__init__(data_source, params_dict, max_time)
            
        if 'stdev_threshold' not in params_dict:
            params_dict['stdev_threshold'] = None
        
        self._trader = SwitchingTrader(params_dict={'analysis_data_dimension': params_dict['num_units'],
                                                    'cancelling_enabled': params_dict['cancelling_enabled'],
                                                    'stdev_threshold': params_dict['stdev_threshold']})

    def step(self, holding, holding_time):
        t = self._data_source.get_current_time()

        action = None

        if t % 23400 == 1:
            self._net.reset_encoders(self._data_source.get_current_value(self._trading_index))
            self._trader.reset()

        [sum_z, x, z, data_spike_now, previous_desired_spike_was_buy] = self._net.step(self._data_source.get_current_value(self._trading_index))

        action = self._trader.step(analysis_data=z, holding_time=holding_time)

        return action, self._trading_index
