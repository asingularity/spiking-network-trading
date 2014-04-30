
from predict_algorithm import PredictAlgorithm


class DataPredictAlgorithm(PredictAlgorithm):
    def __init__(self, data_source, params_dict, max_time=None):
        '''
            params:
                'trading_threshold_ratio': 0.001
                'trading_index': 0
                    which index from the data source is being predicted
                'predict_steps_ahead'
                    shared with prediction_routines
                    needed to establish when to close a trade
        '''

        if 'trading_index' in params_dict:
            self._trading_index = params_dict['trading_index']
        else:
            self._trading_index = 0

        self._trading_threshold_ratio = params_dict['trading_threshold_ratio']
        self._predict_steps_ahead = params_dict['predict_steps_ahead']

        super(DataPredictAlgorithm, self).__init__(data_source, params_dict, max_time)

    def step(self, holding, holding_time):

        predicted_value = self._step_prediction(curr_data_in=self._data_source.get_current_value(self._trading_index),
                                                curr_data_out=self._data_source.get_current_value(self._trading_index))

        current_value = self._data_source.get_current_value(self._trading_index)
        trading_index = self._trading_index

        action = None

        if holding:
            if holding_time > self._predict_steps_ahead:
                action = 'close'

        else:
            if predicted_value is not None:
                if predicted_value / current_value >= 1.0 + self._trading_threshold_ratio:
                    action = 'buy'
                elif predicted_value / current_value <= 1.0 - self._trading_threshold_ratio:
                    action = 'short_sell'
                else:
                    action = None

        return action, trading_index

    def finalize_outputs(self):
        pass