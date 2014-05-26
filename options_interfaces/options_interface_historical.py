# -*- coding: utf-8 -*-
# -*- coding: utf-8 -*-

from net.options_interfaces.options_interface import OptionsInterface, LONG


class OptionsInterfaceHistorical(OptionsInterface):
    def __init__(self, data_source, params_dict):
        '''
            'include_commissions': True
            'include_spread': True
            'trading_delay': 1
        '''
        super(OptionsInterfaceHistorical, self).__init__(data_source, params_dict)
        
        self._include_commissions = params_dict['include_commissions']
        self._include_spread = params_dict['include_spread']
        self._trading_delay = params_dict['trading_delay']
                
    def _buy(self, symbol):
        '''
        '''

    def _short_sell(self, symbol):
        '''
        '''

    def _close(self, symbol, position):
        '''
        '''

    def _calculate_ratio(self, symbol):
        '''
            NEED TO INCORPORATED COMMISSIONS, TRADING_DELAY, SPREAD!!!
            ONCE WE DO THAT: THIS NEEDS TO MOVE TO INTERFACE_HISTORICAL!!!

            calculate value of current position in this symbol
            one way is to use data_source.get_current_value and get_past_value,
            but another would be to get it in real-time directly

            self.close_price = self.data_source.get_future_value(self.holding_data_index, steps_ahead=self.trading_delay)

            if self.short_sell_now:
                if self.use_commissions:
                    commissions = max(0.01 * self.shares, 2.0)
                    self.ratios.append((self.open_price * self.shares - commissions - self.spread_amount * self.shares) / (self.close_price * self.shares))
                    self.ratio_times.append(self.data_source.get_current_time())
                else:
                    #print 'ratio: ' + str(self.open_price / self.close_price) + ', dt: ' + str(self.data_source.get_current_time() - self.open_time)
                    self.ratios.append(self.open_price / self.close_price)
                    self.ratio_times.append(self.data_source.get_current_time())
            else:
                if self.use_commissions:

                    commissions = max(0.01 * self.shares, 2.0)
                    self.ratios.append((self.close_price * self.shares - commissions - self.spread_amount * self.shares) / (self.open_price * self.shares))
                    self.ratio_times.append(self.data_source.get_current_time())
                else:
                    #print 'ratio: ' + str(self.close_price / self.open_price) + ', dt: ' + str(self.data_source.get_current_time() - self.open_time)
                    self.ratios.append(self.close_price / self.open_price)
                    self.ratio_times.append(self.data_source.get_current_time())

            NEED TO INCORPORATED COMMISSIONS, TRADING_DELAY, SPREAD!!!
        '''
        
        initial_price = self._initial_prices[symbol]
        current_price = self._data_source.get_current_value_list(symbol_list=[symbol])[0]
        
        cash = 100000.0
        shares_per_contract = 100
        spread_per_share = 0.01
        
        standard_commissions = True
        
        if self._include_commissions:
            if self._positions[symbol] == LONG:
                if standard_commissions:
                    if initial_price < 0.05:
                        initial_commission = 0.25
                    elif initial_price < 0.10:
                        initial_commission = 0.5
                    else:
                        initial_commission = 0.70

                    if current_price < 0.05:
                        current_commission = 0.25
                    elif current_price < 0.10:
                        current_commission = 0.5
                    else:
                        current_commission = 0.70
                else:
                    initial_commission = 0.075
                    current_commission = 0.075
                
                starting_amount = cash
                contracts = int(cash / (initial_price * shares_per_contract))
                
                cash -= 1.0 * contracts * (initial_price * shares_per_contract)
                cash -= contracts * initial_commission
                
                cash += 1.0 * contracts * ((current_price - spread_per_share) * shares_per_contract)
                cash -= contracts * current_commission
                
                money_left = cash
                    
                ratio = money_left / starting_amount
                
                return ratio
            else:
                assert False, 'For now, only LONG positions have commissions calculation'
        else:
            if self._positions[symbol] == LONG:
                return current_price / initial_price
            else:
                return initial_price / current_price






