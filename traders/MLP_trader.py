# -*- coding: utf-8 -*-

import numpy as np

from pybrain.structure import FeedForwardNetwork
from pybrain.structure import LinearLayer, SigmoidLayer
from pybrain.structure import FullConnection
from pybrain.supervised.trainers import BackpropTrainer

from net.traders.trader import Trader


class MLPTrader(Trader):
    def __init__(self, params_dict):
        '''
            this is an object which takes a multidimensional input, and returns a trading (buy/sell) signal
            Network should be renamed to Analyst to complete the analogy

            network should not be used before training!!! also important after reset()!!!
        '''

        self._training_window = params_dict['training_window']
        self._train_every_k_steps = params_dict['train_every_k_steps']
        self._hidden_layer_dimension = params_dict['hidden_layer_dimension']
        self._analysis_data_dimension = params_dict['analysis_data_dimension']
        self._train_epochs = params_dict['train_epochs']
        self._action_threshold = params_dict['action_threshold']

        # how much time delay between new analysis_data and last_desired_action in step()
        self._train_action_delay = params_dict['train_action_delay']

        self._network_trained = False

        self._init_network()
        self._init_data_storage()

        self.t = 0
        self._last_reset_t = 0

    def _init_network(self):
        self._network = FeedForwardNetwork()

        inLayer = LinearLayer(self._analysis_data_dimension)
        hiddenLayer = SigmoidLayer(self._hidden_layer_dimension)
        outLayer = LinearLayer(2)

        self._network.addInputModule(inLayer)
        self._network.addModule(hiddenLayer)
        self._network.addOutputModule(outLayer)

        in_to_hidden = FullConnection(inLayer, hiddenLayer)
        hidden_to_out = FullConnection(hiddenLayer, outLayer)

        self._network.addConnection(in_to_hidden)
        self._network.addConnection(hidden_to_out)

        self._network.sortModules()

    def _init_data_storage(self):
        self._data_store = np.zeros(self._training_window + self._train_action_delay, self._analysis_data_dimension)
        self._train_action_store = np.zeros(self._training_window + self._train_action_delay, 1)

    def step(self, analysis_data, last_desired_action):
        '''
        '''

        self._data_store = np.roll(self._data_store, 1, axis=0)
        self._data_store[0, :] = analysis_data[:]

        self._train_action_store = np.roll(self._train_action_store, 1, axis=0)
        self._train_action_store[0, 0] = last_desired_action

        outputs = self._network.activate(analysis_data)

        action = None

        if self._network_trained and outputs[0] > outputs[1] and outputs[0] > self._action_threshold:
            action = 'buy'

        if self._network_trained and outputs[1] > outputs[0] and outputs[1] > self._action_threshold:
            action = 'short_sell'

        self.t = self.t + 1

        if self.t % self._train_every_k_steps == 0 and self.t - self._last_reset_t > self._train_action_delay + self._training_window:
            self._train()

        return action

    def _train(self):

        # assemble training dataset
        # train outputs[0] for buy, outputs[1] for short_sell, based on future price value
        # can't train unless we have a predict_time and desired_ratio
        # or, algorithm must provide training_desired_trading_signals array

        trainer = BackpropTrainer(self._network, dataset=trndata, momentum=0.1, verbose=True, weightdecay=0.01)
        trainer.trainEpochs(self._train_epochs)

        self._network_trained = True

    def reset(self):
        '''
        '''

        self._network.reset()
        self._network_trained = False
        self._last_reset_t = self.t