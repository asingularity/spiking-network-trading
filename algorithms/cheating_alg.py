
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
from networks import spiking_network_readout_feedback_train_direct
from encoders import derivative_encoder

from net.algorithms.algorithm import alg
from net.net_utils.set_results_folder import results_folder



# ************ Simple Testing algorithm ************

class cheating_alg(alg):
	def __init__(self, data_source, trading_interface, data_index=0):
		
		self.data_index = data_index
	
		super(cheating_alg, self).__init__(data_source, trading_interface)
		
	def step(self):
		
		if self.data_source.get_current_time() > 0:
			
			current_price = self.data_source.get_current_value(self.data_index)
			future_price = self.data_source.get_future_value(self.data_index, steps_ahead=127)
				
			if self.trading_interface.get_holding() and self.trading_interface.get_holding_time() > 127:
				self.trading_interface.close()
				
			if (not self.trading_interface.get_holding()) and future_price / current_price > 1.0 + 0.003:
				self.trading_interface.buy(self.data_index)
				
			if (not self.trading_interface.get_holding()) and future_price / current_price < 1.0 - 0.003:
				self.trading_interface.short_sell(self.data_index)
			
		super(cheating_alg, self).step()
