# Copyright ME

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




# ************ Network algorithm - Learn Prediction Directly ************

class net_alg_learn_predict(alg):
    def __init__(self, t_p, data_source_prediction, data_source_trading, trading_interface, data_index=0, trading_index=0, record_spikes_begin=0):
        self.data_index = data_index
        self.trading_index = trading_index

        # prediction time in seconds
        self.t_p = t_p

        # initialize network

        # this might be less wrong:
        self.net = spiking_network_readout_feedback_train_direct(readout_spike_history_steps=self.t_p*2,
            reservoir_readout_init_weight_scale=0.5, reservoir_readout_init_weight_offset=0.0, reservoir_readout_learning_rate=0.001, #0.0001, #0.000001, #1, #0.00001,
            num_delayed_readouts=20, reservoir_delayed_readouts_delay_step=1,
            delayed_readouts_reservoir_weight_scale=0.001, delayed_readouts_reservoir_weight_offset=-0.47,
            reservoir_num_units=100, reservoir_reservoir_max_delay=20, reservoir_reservoir_spectral_radius=1.9, reservoir_reservoir_weight_offset=-1.0,
            record_spikes_begin=record_spikes_begin)

        super(net_alg_learn_predict, self).__init__(data_source_prediction, data_source_trading, trading_interface)

        self.encoder = None
        self.encoder = self._init_encoder()

        self.desired_spike_store = []

    def _init_encoder(self):
        #enc = derivative_encoder(bandwidth=4.1*8.0/1024.0, pulse_rate=4.1*8.0/512.0, max_deriv=0.002*0.5, data_0=self.data_source_prediction.get_current_value(self.data_index))
        self.next_step_buy = False
        self.next_step_short_sell = False

        enc = derivative_encoder(bandwidth=.81*8.0/1024.0, pulse_rate=.81*8.0/512.0, max_deriv=0.0002*0.5, data_0=self.data_source_prediction.get_current_value(self.data_index))
        self.enc_x_store = []
        return enc

    def step(self):
        self.net.step()

        # updates data -> spike train function based on latest data (corresponds to t - t_p in network)
        #     assigns variable self.data_spike_now to True or False
        #    also responsible for setting self.previous_desired_spike_was_buy
        [self.data_spike_now, self.previous_desired_spike_was_buy] = self.encoder.step(data=self.data_source_prediction.get_current_value(self.data_index))
        self.enc_x_store.append(-(1.0/self.encoder.g1)*self.encoder.x)

        if self.data_source_prediction.t%23400 == 0:
            self.encoder = self._init_encoder()

        # get current network output (spike or no spike)
        spike = self.net.output_spike(steps_back=0)

        if self.data_source_prediction.t % 23400 == 23395:
            self.trading_interface.close()

        do_not_trade = True

        if self.data_source_prediction.t % 23400 > 300 and self.data_source_prediction.t % 23400 < 23380:
            do_not_trade = False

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

        # if there was a spike, buy or sell
        # TODO: implement this function in encoder (self.previous_spike_was_buy is meaningful)
        if self.encoder.prev_spike_buy_is_valid() and spike:
            # true if it was a "buy" spike, false if it was a "sell" spike

            if self.previous_desired_spike_was_buy:
                #self.trading_interface.close()
                #self.trading_interface.short_sell(self.data_index)
                self.next_step_buy=True
                #self.trading_interface.buy(self.data_index)
            else:
                #self.trading_interface.close()
                #self.trading_interface.buy(self.data_index)

                self.next_step_short_sell=True
                #self.trading_interface.short_sell(self.data_index)

        # learn for (t - t_p)
        # learn either if there was a desired spike at (t - t_p), or an actual spike at (t - t_p)
        # can't learn sooner spikes because spike train derived from data only goes up to (t - t_p) in network's timescale

        # algorithm determines here if current step corresponds to a desired spike time
        # desired spike: based on a function of input data calculated in encoder

        # self.data_spike_now is true if there was a spike, false otherwise
        desired_spike_t_minus_predict = self.data_spike_now

        # learning
        # assume network kept a record of input to last spike

        if desired_spike_t_minus_predict:
            # learn positive (exponential STDP)
            self.net.learn_desired_spike(steps_back=self.t_p)

            if self.net.t-self.t_p > 0:
                self.desired_spike_store.append(self.net.t-self.t_p)

        # actual spike depends on network
        if self.net.output_spike(steps_back=self.t_p):
            # learn negative (exponential STDP)
            self.net.learn_actual_spike(steps_back=self.t_p)

        super(net_alg_learn_predict, self).step()

