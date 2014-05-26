# -*- coding: utf-8 -*-
from net.interfaces.interface import Interface


class InterfaceHistoricalABS(Interface):
    def __init__(self, data_source, params_dict):
        super(InterfaceHistoricalABS, self).__init__(data_source, params_dict)

        use_commissions = params_dict['use_commissions']  # False

        if 'trading_delay' in params_dict:
            self.trading_delay = params_dict['trading_delay']
        else:
            self.trading_delay = 1

        self.use_commissions = use_commissions

        if 'spread' in params_dict:
            self.spread_amount = params_dict['spread']
        else:
            self.spread_amount = 0.01

        self.shares = 1000

        self.holding = False
        self.short_sell_now = False

        self.open_price = 0.0
        self.open_time = 0

        self.ratios = []
        self.ratio_times = []

    def _close(self):
        if self.holding:
            self.holding = False
            #self.close_price = self.data_source.get_past_value(self.holding_data_index, steps_back=1)
            #self.close_price = self.data_source.get_current_value(self.holding_data_index)
            self.close_price = self.data_source.get_future_value(self.holding_data_index, steps_ahead=self.trading_delay)

            if self.short_sell_now:
                if self.use_commissions:
                    commissions = 2.0 * max(0.01 * self.shares, 2.0)
                    if self.open_price > self.close_price:
                        self.ratios.append((self.open_price * self.shares - commissions - self.spread_amount * self.shares) / (self.close_price * self.shares))
                    else:
                        self.ratios.append((self.close_price * self.shares - commissions - self.spread_amount * self.shares) / (self.open_price * self.shares))
                    self.ratio_times.append(self.data_source.get_current_time())
                else:
                    if self.close_price > self.open_price:
                        self.ratios.append(self.close_price / self.open_price)
                    else:
                        self.ratios.append(self.open_price / self.close_price)
                    
                    #self.ratios.append(max(self.open_price / self.close_price, self.close_price / self.open_price))
                    self.ratio_times.append(self.data_source.get_current_time())
            else:
                if self.use_commissions:

                    commissions = 2.0 * max(0.01 * self.shares, 2.0)
                    if self.open_price > self.close_price:
                        self.ratios.append((self.open_price * self.shares - commissions - self.spread_amount * self.shares) / (self.close_price * self.shares))
                    else:
                        self.ratios.append((self.close_price * self.shares - commissions - self.spread_amount * self.shares) / (self.open_price * self.shares))
                    self.ratio_times.append(self.data_source.get_current_time())
                else:
                    if self.close_price > self.open_price:
                        self.ratios.append(self.close_price / self.open_price)
                    else:
                        self.ratios.append(self.open_price / self.close_price)
                    
                    #self.ratios.append(max(self.open_price / self.close_price, self.close_price / self.open_price))
                    self.ratio_times.append(self.data_source.get_current_time())

    def _buy(self, data_index):

        self._close()
        self.holding_data_index = data_index

        self.holding = True
        self.short_sell_now = False

        #self.open_price = self.data_source.get_past_value(data_index, steps_back=1)
        #self.open_price = self.data_source.get_current_value(data_index)
        self.open_price = self.data_source.get_future_value(data_index, steps_ahead=self.trading_delay)

        self.open_time = self.data_source.get_current_time()

    def _short_sell(self, data_index):
        self._close()
        self.holding_data_index = data_index

        self.holding = True
        self.short_sell_now = True

        #self.open_price = self.data_source.get_past_value(data_index, steps_back=1)
        #self.open_price = self.data_source.get_current_value(data_index)
        self.open_price = self.data_source.get_future_value(data_index, steps_ahead=self.trading_delay)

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