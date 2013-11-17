# -*- coding: utf-8 -*-
from net.interfaces.interface import Interface


class InterfaceHistorical(Interface):
    def __init__(self, data_source, params_dict):
        super(InterfaceHistorical, self).__init__(data_source, params_dict)
        
        use_commissions = params_dict['use_commissions'] # False
        self.use_commissions = use_commissions
        self.spread_amount = 0.01
        self.shares = 100

        self.holding = False
        self.short_sell_now = False

        self.open_price = 0.0
        self.open_time = 0

        self.ratios = []
        self.ratio_times = []

    def _close(self):
        if self.holding:
            self.holding = False
            self.close_price = self.data_source.get_current_value(self.holding_data_index)

            if self.short_sell_now:
                if self.use_commissions:
                    commissions = max(0.01 * self.shares, 2.0)
                    self.ratios.append((self.open_price * self.shares - commissions - self.spread_amount * self.shares) / (self.close_price * self.shares))
                    self.ratio_times.append(self.data_source.get_current_time())
                else:
                    self.ratios.append(self.open_price / self.close_price)
                    self.ratio_times.append(self.data_source.get_current_time())
            else:
                if self.use_commissions:

                    commissions = max(0.01 * self.shares, 2.0)
                    self.ratios.append((self.close_price * self.shares - commissions - self.spread_amount * self.shares) / (self.open_price * self.shares))
                    self.ratio_times.append(self.data_source.get_current_time())
                else:
                    self.ratios.append(self.close_price / self.open_price)
                    self.ratio_times.append(self.data_source.get_current_time())

    def _buy(self, data_index):

        self._close()
        self.holding_data_index = data_index

        self.holding = True
        self.short_sell_now = False

        self.open_price = self.data_source.get_current_value(data_index)
        self.open_time = self.data_source.get_current_time()

    def _short_sell(self, data_index):
        self._close()
        self.holding_data_index = data_index

        self.holding = True
        self.short_sell_now = True

        self.open_price = self.data_source.get_current_value(data_index)
        self.open_time = self.data_source.get_current_time()

    def get_holding(self):
        '''
            returns True/False
        '''
        return self.holding

    def get_holding_time(self):
        if self.holding:
            return self.data_source.get_current_time() - self.open_time
        else:
            return -1

    def get_last_trade_ratio(self):
        return self.ratios[-1]

    def get_all_trade_ratios(self):
        return self.ratios