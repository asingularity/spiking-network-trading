
import numpy as np

from net.options_interfaces.options_interface import LONG, SHORT
from net.options_strategies.options_strategy import OptionsStrategy


class OptionsCheatingStrategy(OptionsStrategy):
    '''
        some algorithms may return a different trading_index on each trade (different stock from basket)
    '''

    def __init__(self, data_source, params_dict):
        '''
            'skip_begin_steps:' 600
            'skip_end_steps: ' 300
            'base_symbol': 'IWM'
            'ratio_trigger': 1.001
            'predict_time_steps': 128
            'trade_options': False

            do not look ahead if looking ahead goes beyond data max time!!!
        '''
        super(OptionsCheatingStrategy, self).__init__(data_source, params_dict)

        self._skip_begin_steps = params_dict['skip_begin_steps']
        self._skip_end_steps = params_dict['skip_end_steps']
        self._base_symbol = params_dict['base_symbol']
        self._ratio_trigger = params_dict['ratio_trigger']
        self._predict_time_steps = params_dict['predict_time_steps']
        self._trade_options = params_dict['trade_options']
        self._call_strike_price_deviation = params_dict['call_strike_price_deviation']
        self._put_strike_price_deviation = params_dict['put_strike_price_deviation']

        # local variables used for options trading:
        self._last_buy_time = -1000

    def step(self, positions_dict, holding_symbols_list):
        '''
            do not look ahead if looking ahead goes beyond data max time!!!
            also: where should controls go for when to start/finish trading etc, close trades before end of day, etc, etc
            what to do about missing data? Currently NAN!!!

            finish this, add commissions stuff to interface historical

            highest volumes:
                call, strike price right below current price
                put, strike price right below current price

            +/- $1 from current price: spread seems to be $0.01

            $0.01 spreads:
                call, strike price above current price
                put, strike price below current price

            call sp should be higher, put sp should be lower than current price

        '''

        holding_now = len(holding_symbols_list) > 0

        action_list = []
        symbol_list = []
        close_all = False

        if self._data_source.get_time_step_in_day() > self._skip_begin_steps and self._data_source.get_time_step_in_day() < 23400 - self._skip_end_steps:
            if self._trade_options:
                current_value = self._data_source.get_current_value_list(symbol_list=[self._base_symbol])[0]
                future_value = self._data_source.get_future_value_list(symbol_list=[self._base_symbol], steps_ahead=self._predict_time_steps)[0]

                # close all positions
                # pick option closest to stock price
                # buy both P and C

                if not np.isnan(current_value) and not np.isnan(future_value):
                    buy_now = False
                    if future_value / current_value > self._ratio_trigger and not holding_now:
                        buy_now = True
                        self._last_buy_time = self._data_source.get_time_step()
                    elif current_value / future_value > self._ratio_trigger and not holding_now:
                        buy_now = True
                        self._last_buy_time = self._data_source.get_time_step()
                    else:
                        pass

                    if buy_now:
                        close_all = True
                        action_list = ['buy', 'buy']

                        P_strike_price = round(current_value) - self._put_strike_price_deviation
                        C_strike_price = round(current_value) + self._call_strike_price_deviation

                        P_symbol = self._base_symbol + "   140621P00" + str(int(P_strike_price)) + "000"
                        C_symbol = self._base_symbol + "   140621C00" + str(int(C_strike_price)) + "000"
                        
                        symbol_list = [P_symbol, C_symbol]
                else:
                    print 'ERROR: FOUND NAN IN STOCK DATA'

                if holding_now and self._data_source.get_time_step() > self._last_buy_time + self._predict_time_steps:
                    close_all = True

            else:
                current_value = self._data_source.get_current_value_list(symbol_list=[self._base_symbol])[0]
                future_value = self._data_source.get_future_value_list(symbol_list=[self._base_symbol], steps_ahead=self._predict_time_steps)[0]
                if not np.isnan(current_value) and not np.isnan(future_value):
                    if future_value / current_value > self._ratio_trigger and not (self._base_symbol in positions_dict and positions_dict[self._base_symbol] == LONG):
                        action_list = ['buy']
                        symbol_list = [self._base_symbol]
                    elif current_value / future_value > self._ratio_trigger and not (self._base_symbol in positions_dict and positions_dict[self._base_symbol] == SHORT):
                        action_list = ['short_sell']
                        symbol_list = [self._base_symbol]
                    else:
                        pass

        if self._data_source.get_time_step_in_day() >= 23400 - self._skip_end_steps:
            close_all = True
            action_list = []
            symbol_list = []

        return action_list, symbol_list, close_all

    def finalize_outputs(self):
        pass
