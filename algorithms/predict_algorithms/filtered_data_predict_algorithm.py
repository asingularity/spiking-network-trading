
from algorithm import Algorithm


class FilteredDataPredictAlgorithm(PredictAlgorithm):
    def __init__(self, data_source, params_dict, max_time=None):
        '''
        '''

        super(AuNetFilteredDataAlgorithm, self).__init__(data_source, params_dict, max_time)

    def step(self, holding, holding_time):

        action = None
        trading_index = 0

        #action = 'close'
        #action = 'buy'
        #action = 'short_sell'

        return action, trading_index

    def finalize_outputs(self):
        pass