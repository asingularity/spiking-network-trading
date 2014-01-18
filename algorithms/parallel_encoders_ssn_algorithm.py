# -*- coding: utf-8 -*-

import numpy as np
np.set_printoptions(suppress=True)

from net.algorithms.parallel_encoder_zero_crossing_algorithm import ParallelEncoderZeroCrossingAlgorithm
from net.traders.ssn_c_trader import SSNTrader


class ParallelEncodersSSNAlgorithm(ParallelEncoderZeroCrossingAlgorithm):
    def __init__(self, data_source, params_dict, max_time=None):
        '''
            this algorithm will:
        '''
        
        super(ParallelEncodersSSNAlgorithm, self).__init__(data_source, params_dict, max_time)
        
        self._trader = SSNTrader(params_dict={'analysis_data_dimension': params_dict['num_units'],
                                              'action_threshold': params_dict['action_threshold'],
                                              'data_source': data_source,
                                              'trading_index': self._trading_index,
                                              'input_store_time': max_time,
                                              'units_per_half_signal': 10, #2,
                                              'network_timesteps_per_input_timestep': 10,
                                              'print_raster_per_input_timestep': 200,
                                              'learning_enabled': params_dict['learning_enabled']})
    
    def set_output_folder(self, output_folder):
        self._output_folder = output_folder
        self._trader.set_output_folder(output_folder)
    def step(self, holding, holding_time):
        t = self._data_source.get_current_time()

        action = None

        if t % 23400 == 1:
            self._net.reset_encoders(self._data_source.get_current_value(self._trading_index))
            self._trader.reset()

        [sum_z, x, z, data_spike_now, previous_desired_spike_was_buy] = self._net.step(self._data_source.get_current_value(self._trading_index))

        action = self._trader.step(analysis_data=z, holding_time=holding_time)

        return action, self._trading_index
