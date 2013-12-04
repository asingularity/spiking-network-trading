# -*- coding: utf-8 -*-

from pybrain.structure import FeedForwardNetwork
from pybrain.structure import LinearLayer, SigmoidLayer
from pybrain.structure import FullConnection

from net.traders.trader import Trader


class MLPTrader(Trader):
    def __init__(self, params_dict):
        '''
            this is an object which takes a multidimensional input, and returns a trading (buy/sell) signal
            Network should be renamed to Analyst to complete the analogy
        '''

        self._training_window = params_dict['training_window']
        self._train_every_k_steps = params_dict['train_every_k_steps']
        self._hidden_layer_dimension = params_dict['hidden_layer_dimension']
        self._analysis_data_dimension = params_dict['analysis_data_dimension']

        self._network = FeedForwardNetwork()

        inLayer = LinearLayer(self._analysis_data_dimension)
        hiddenLayer = SigmoidLayer(self._hidden_layer_dimension)
        outLayer = LinearLayer(1)

        self._network.addInputModule(inLayer)
        self._network.addModule(hiddenLayer)
        self._network.addOutputModule(outLayer)

        in_to_hidden = FullConnection(inLayer, hiddenLayer)
        hidden_to_out = FullConnection(hiddenLayer, outLayer)

        self._network.addConnection(in_to_hidden)
        self._network.addConnection(hidden_to_out)

        self._network.sortModules()

    def step(self, analysis_data):
        '''
        '''
        action = None

        return action

    def _train(self):
        pass

    def reset(self):
        '''
        '''

        self._network.reset()