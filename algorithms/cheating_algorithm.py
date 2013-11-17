
#import matplotlib
#matplotlib.use('Agg')
#import matplotlib.pyplot as plt
#import os

#from net.net_utils.set_results_folder import results_folder

from net.algorithms.algorithm import Algorithm


class CheatingAlgorithm(Algorithm):
    def __init__(self, data_source, params_dict, max_time=None):
        '''
        params_dict = {'trading_index' : 0, 'steps_ahead' : 128, 'seek_ratio' : 0.002}
        '''
        
        super(CheatingAlgorithm, self).__init__(data_source, params_dict, max_time)
        
        trading_index = params_dict['trading_index'] # 0
        steps_ahead = params_dict['steps_ahead'] # 128
        seek_ratio = params_dict['seek_ratio'] # 0.002
        
        self._trading_index = trading_index
        self._max_time = self._max_time - steps_ahead - 1
        self._steps_ahead = steps_ahead
        self._seek_ratio = seek_ratio

    def step(self, holding, holding_time):
        current_price = self._data_source.get_current_value(self._trading_index)
        future_price = self._data_source.get_future_value(self._trading_index, steps_ahead=self._steps_ahead)

        action = None

        if holding and holding_time > self._steps_ahead - 1:
            action = 'close'

        if (not holding) and future_price / current_price > 1.0 + self._seek_ratio:
            action = 'buy'

        if (not holding) and future_price / current_price < 1.0 - self._seek_ratio:
            action = 'short_sell'

        return action, self._trading_index

    def finalize_outputs(self):
        pass