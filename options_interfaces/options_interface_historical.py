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
