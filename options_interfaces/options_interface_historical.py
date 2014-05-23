# -*- coding: utf-8 -*-
# -*- coding: utf-8 -*-

from net.options_interfaces.options_interface import OptionsInterface


class OptionsInterfaceHistorical(OptionsInterface):
    def __init__(self, data_source, params_dict):
        super(OptionsInterfaceHistorical, self).__init__(data_source, params_dict)

    def _buy(self, symbol):
        '''
        '''

    def _short_sell(self, symbol):
        '''
        '''

    def _close(self, symbol, position):
        '''
        '''

    def _calculate_ratio(self, symbol, position, holding_time):
        '''
            calculate value of current position in this symbol
            one way is to use data_source.get_current_value and get_past_value,
            but another would be to get it in real-time directly
        '''
