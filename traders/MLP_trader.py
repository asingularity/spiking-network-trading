# -*- coding: utf-8 -*-

import numpy as np

from pybrain.datasets import ClassificationDataSet
from pybrain.utilities import percentError
from pybrain.tools.shortcuts import buildNetwork
from pybrain.supervised.trainers import BackpropTrainer
from pybrain.structure.modules import SoftmaxLayer
from pybrain.structure import FeedForwardNetwork
from pybrain.structure import LinearLayer, SigmoidLayer
from pybrain.structure import FullConnection
from pybrain.supervised.trainers import BackpropTrainer
from pybrain.datasets import ClassificationDataSet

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
        self._train_action_delay = params_dict['train_action_delay']  # how much time delay between new analysis_data and last_desired_action in step()

        self._network_trained = False

        #self._init_network()
        self._network = buildNetwork(self._analysis_data_dimension, self._hidden_layer_dimension, 3, outclass=SoftmaxLayer)
        self._init_data_storage()

        self.t = 0
        self._last_reset_t = 0
        self._last_action = None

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
        self._data_store = np.zeros((self._training_window + self._train_action_delay, self._analysis_data_dimension))
        self._train_action_store = np.zeros((self._training_window + self._train_action_delay, 1))

    def step(self, analysis_data, last_desired_action):
        '''
        '''

        self._data_store = np.roll(self._data_store, 1, axis=0)
        self._data_store[0, :] = analysis_data[:]

        self._train_action_store = np.roll(self._train_action_store, 1, axis=0)
        self._train_action_store[0, 0] = last_desired_action

        outputs = self._network.activate(analysis_data)

        out = outputs.argmax()
        #print outputs, out
        action = None

        if self._network_trained and out == 1:
            action = 'buy'

        if self._network_trained and out == 2:
            action = 'short_sell'

        self.t = self.t + 1

        if self.t % self._train_every_k_steps == 0 and self.t > self._train_action_delay + self._training_window:
            self._train()

        action_to_take = action

        #print 'action: ' + str(action)
        #print 'self._last_action: ' + str(self._last_action)

        #if action == self._last_action:
            #print 'HERE'
        #    action_to_take = None

        self._last_action = action

        #if action_to_take is not None:
        #    print action_to_take + ' ' + str(self.t)

        return action_to_take

    def _train(self):

        # assemble training dataset
        # train outputs[0] for buy, outputs[1] for short_sell, based on future price value
        # can't train unless we have a predict_time and desired_ratio
        # or, algorithm must provide training_desired_trading_signals array
        print 'training, step: ' + str(self.t)
        trndata = ClassificationDataSet(self._analysis_data_dimension)

        for k in range(0, self._training_window):
            trndata.addSample(self._data_store[k + self._train_action_delay], self._train_action_store[k])

        trndata._convertToOneOfMany()

        trainer = BackpropTrainer(self._network, dataset=trndata, momentum=0.1, verbose=True, weightdecay=0.01)
        trainer.trainEpochs(self._train_epochs)

        self._network_trained = True

    def reset(self):
        '''
            should be a beginning of day reset
        '''

        self._network.reset()
        self._network_trained = False
        self._last_reset_t = self.t