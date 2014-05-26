
import numpy as np
import matplotlib.pyplot as plt

from net.options_interfaces.options_interface import LONG, SHORT
from net.options_strategies.options_strategy import OptionsStrategy
from net.networks.parallel_encoder_network import ParallelEncoderNetwork


class OptionsParallelEncoderStrategy(OptionsStrategy):
    '''
        some algorithms may return a different trading_index on each trade (different stock from basket)
    '''

    def __init__(self, data_source, params_dict):
        '''
            'skip_begin_steps:' 600
            'skip_end_steps: ' 300
            'base_symbol': 'IWM'
            'call_strike_price_deviation': 3
            'put_strike_price_deviation': 3
            
            do not look ahead if looking ahead goes beyond data max time!!!
        '''
        super(OptionsParallelEncoderStrategy, self).__init__(data_source, params_dict)

        self._skip_begin_steps = params_dict['skip_begin_steps']
        self._skip_end_steps = params_dict['skip_end_steps']
        self._base_symbol = params_dict['base_symbol']
        self._call_strike_price_deviation = params_dict['call_strike_price_deviation']
        self._put_strike_price_deviation = params_dict['put_strike_price_deviation']

        # local variables used for options trading:
        self._last_buy_time = -1000
        self._trade_options = True
        
        # ********* encoder network *********

        max_time = self._data_source.get_max_time()

        bandwidth = params_dict['bandwidth']
        num_units = params_dict['num_units']
        input_weight = params_dict['input_weight']
        min_inter_weight = params_dict['min_inter_weight']
        max_inter_weight = params_dict['max_inter_weight']
        pulse_rate = params_dict['pulse_rate']
        max_deriv = params_dict['max_deriv']
        
        if 'max_delay' in params_dict:
            max_delay = params_dict['max_delay']
        else:
            max_delay = 1
        
        initial_data = self._data_source.get_current_value_list(symbol_list=[self._base_symbol])[0]
        self._initial_data = initial_data
        
        self._num_units = num_units
        self._net = ParallelEncoderNetwork(num_units=num_units, input_weight=input_weight, min_inter_weight=min_inter_weight,
                                           max_inter_weight=max_inter_weight, bandwidth=bandwidth, pulse_rate=pulse_rate,
                                           max_deriv=max_deriv, data_0=initial_data,
                                           store_data_time=max_time, max_delay=max_delay)

        self._last_norm_sum_z = None
        self._norm_sum_z = None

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

        # ******* encoder stuff *******
        
        current_value = self._data_source.get_current_value_list(symbol_list=[self._base_symbol])[0]
        assert not np.isnan(current_value), 'ERROR: FOUND NAN IN STOCK DATA'
                        
        if self._data_source.get_time_step_in_day() == 0:
            self._net.reset_encoders(current_value)

        [sum_z, x, z, data_spike_now, previous_desired_spike_was_buy] = self._net.step(current_value)

        self._last_norm_sum_z = self._norm_sum_z
        self._norm_sum_z = sum_z * (1.0 / self._num_units)
        if self._last_norm_sum_z is None:
            self._last_norm_sum_z = self._norm_sum_z

        # ******* end encoder stuff *******

        if self._data_source.get_time_step_in_day() > self._skip_begin_steps and self._data_source.get_time_step_in_day() < 23400 - self._skip_end_steps:
            if self._trade_options:
                # close all positions
                # pick option closest to stock price
                # buy both P and C
                

                buy_now = False
                if  self._norm_sum_z > 0.0 and self._last_norm_sum_z <= 0.0 or self._norm_sum_z < 0.0 and self._last_norm_sum_z >= 0.0:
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
                pass

        if self._data_source.get_time_step_in_day() >= 23400 - self._skip_end_steps:
            close_all = True
            action_list = []
            symbol_list = []

        return action_list, symbol_list, close_all

    def finalize_outputs(self):
        if self._output_folder is not None:

            initial_data = self._initial_data
            net = self._net
            T = self._max_time

            net.plot_pulse_sequence(folder=self._output_folder, unit=0, start_time=0, end_time=T, postfix=None)

            net.plot_sampled_reconstruction(folder=self._output_folder, unit=0, initial_data=initial_data, start_time=0, end_time=T,
                                            additional_data=None, postfix=None)

            net.plot_continuous_reconstruction(folder=self._output_folder, unit=0, initial_data=initial_data, start_time=0, end_time=T,
                                            additional_data=None, postfix=None)

            net.plot_continuous_reconstruction_from_sum(folder=self._output_folder, initial_data=initial_data, start_time=0, end_time=T,
                                            additional_data=None, postfix=None)

            net.plot_normalized_derivative_from_sum(folder=self._output_folder, start_time=0, end_time=T,
                                            additional_data=None)
            plt.close('all')
        