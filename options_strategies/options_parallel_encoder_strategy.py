
from net.options_strategies.options_strategy import OptionsStrategy


class OptionsParallelEncoderStrategy(OptionsStrategy):
    '''
        some algorithms may return a different trading_index on each trade (different stock from basket)
    '''

    def __init__(self, data_source, params_dict):
        super(OptionsParallelEncoderStrategy, self).__init__(data_source, params_dict)

    def step(self, holding_symbols_list, holding_positions_list, holding_times_list):
        action_list = []
        symbol_list = []
        return action_list, symbol_list

    def finalize_outputs(self):
        pass
