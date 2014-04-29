
from abc import ABCMeta
from abc import abstractmethod

from net.net_utils.class_by_name import get_class
from net.algorithms.algorithm import Algorithm


class PredictAlgorithm(Algorithm):
    __metaclass__ = ABCMeta

    def __init__(self, data_source, params_dict, max_time=None):
        '''
            params:
                'prediction_routine': 'au_net_prediction_routine'
        '''

        super(PredictAlgorithm, self).__init__(data_source, params_dict, max_time)

        self._prediction_routines_base = 'net.prediction_routines.'
        self._prediction_routine_name = params_dict['prediction_routine']

        # MAY NEED TO MODIFY THIS FOR PROPER PARAMS?
        self._prediction_routine = get_class(self._prediction_routines_base + self._prediction_routine_name)(params_dict=params_dict, max_time=self._max_time)

    def _step_prediction(self, curr_data_in, curr_data_out):
        return self._prediction_routine.step(curr_data_in, curr_data_out)

    @abstractmethod
    def step(self, holding, holding_time):
        '''
            responsible for stepping algorithm
        '''
        action = None
        trading_index = 0

        return action, trading_index

    def set_output_folder(self, output_folder):
        super(PredictAlgorithm, self).set_output_folder(output_folder)
        self._prediction_routine.set_output_folder(output_folder)

    def finalize_outputs(self):
        pass