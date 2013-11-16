

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import math
import commands
import scipy.io as sio
import os

from data_sources import data_source_file
from interfaces import trading_interface_historical
from networks.spiking_network_feedback_train_direct import spiking_network_readout_feedback_train_direct
from encoders import derivative_encoder

from net.algorithms.algorithm import alg
from net.net_utils.set_results_folder import results_folder





# ************ Encoder algorithm ************

class encoder_predict_alg(alg):
    def __init__(self, data_source_prediction, data_source_trading, trading_interface, data_index=0, trading_index=0):
        self.data_index = data_index
        self.trading_index = trading_index

        self.next_step_buy = False
        self.next_step_short_sell = False

        super(encoder_predict_alg, self).__init__(data_source_prediction, data_source_trading, trading_interface)

        self.encoder = None
        self.encoder = self._init_encoder()

    def _init_encoder(self):
        enc = derivative_encoder(bandwidth=4.1*8.0/1024.0, pulse_rate=4.1*8.0/512.0, max_deriv=0.0002*0.5, data_0=self.data_source_prediction.get_current_value(self.data_index))

        self.next_step_buy = False
        self.next_step_short_sell = False
        return enc

    def step(self):


        [data_spike_now, previous_desired_spike_was_buy] = self.encoder.step(self.data_source_prediction.get_current_value(self.data_index))

        if self.data_source_prediction.t % 23400 == 23395:
            self.trading_interface.close()

        do_not_trade = True

        if self.data_source_prediction.t % 23400 > 300 and self.data_source_prediction.t % 23400 < 23380:
            do_not_trade = False

        if self.data_source_prediction.t%23400 == 0:
            self.encoder = self._init_encoder()

        if self.next_step_buy:
            self.trading_interface.close()
            self.trading_interface.buy(self.trading_index)

        if self.next_step_short_sell:
            self.trading_interface.close()
            self.trading_interface.short_sell(self.trading_index)

        if self.data_source_prediction.t%23400 == 23998:
            self.trading_interface.close()

        self.next_step_buy = False
        self.next_step_short_sell = False

        if data_spike_now and previous_desired_spike_was_buy and not do_not_trade:
            self.next_step_buy=True

        if data_spike_now and not previous_desired_spike_was_buy and not do_not_trade:
            self.next_step_short_sell=True

        super(encoder_predict_alg, self).step()
