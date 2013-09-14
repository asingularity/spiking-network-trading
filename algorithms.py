# Copyright ME

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import math
import commands
import scipy.io as sio
import os

from data_sources import DataSourceFile
from interfaces import TradingInterfaceHistorical
from networks import spiking_network_readout_feedback_train_direct


# ************ Algorithm Base Class ************

class Alg(object):
	def __init__(self, data_source, trading_interface, alg_params=None):
		self.data_source = data_source
		self.trading_interface = trading_interface
		self.alg_params = alg_params
		
	def step(self):
		self.data_source.step()

# ************ Simple Testing Algorithm ************

class CheatingAlg(Alg):
	def __init__(self, data_source, trading_interface, data_index=0):
		
		self.data_index = data_index
	
		super(CheatingAlg, self).__init__(data_source, trading_interface)
		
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
			
		super(CheatingAlg, self).step()



# ************ Network Algorithm - Learn Prediction Directly ************

class NetAlgLearnPredict(Alg):
	def __init__(self, data_source, trading_interface, data_index=0):
		# which stock to trade
		self.data_index = data_index
		
		# prediction time in seconds
		self.t_p = 128
		
		# initialize network
		self.net = spiking_network_readout_feedback_train_direct(input_weight_scale=0.5, 
			input_weight_offset=-0.35, input_max_delay=10, num_units=100, max_delay=10, spectral_radius=2.0, weight_offset=-1.0)
		
		super(NetAlgLearnPredict, self).__init__(data_source, trading_interface)

	def _step_data_to_spike_train(self):
		# TODO: implement spike train function in to_do.txt as a function, use it here
		
		# both of these variables must be set:
		self.data_spike_now = False
		self.previous_desired_spike_was_buy = False

	def step(self):
		# step network (includes output/feedback neuron)
		self.net.step()

		# updates data -> spike train function based on latest data (corresponds to t - t_p in network)
		# 	assigns variable self.data_spike_now to True or False
		#	also responsible for setting self.previous_desired_spike_was_buy
		self._step_data_to_spike_train()

		# get current network output (spike or no spike)
		spike = self.net.output_spike(steps_back=0)

		# if there was a spike, buy or sell
		# TODO: and there was a previous spike that was learned (self.previous_spike_was_buy is meaningful)
		if self.data_source.get_current_time() > 0 and spike:
			
			# this is previous desired spike (last desired spike that was learned)
			# true if it was a "buy" spike, false if it was a "sell" spike
			
			# TODO: at the beginning this is undefined
			if self.previous_desired_spike_was_buy:
				self.trading_interface.close()
				self.trading_interface.short_sell(self.data_index)
			else:
				self.trading_interface.close()
				self.trading_interface.buy(self.data_index)

		# learn for (t - t_p)
		# learn either if there was a desired spike at (t - t_p), or an actual spike at (t - t_p)
		# can't learn sooner spikes because spike train derived from data only goes up to (t - t_p) in network's timescale
		
		# algorithm determines here if current step corresponds to a desired spike time
		# desired spike: based on a function of input data calculated here, in the algorithm		
		
		# self.data_spike_now is true if there was a spike, false otherwise
		desired_spike_t_minus_predict = self.data_spike_now
		
		# learning
		# assume network kept a record of input to last spike
		
		if desired_spike_t_minus_predict:
			# learn positive (exponential STDP)
			self.net.learn_desired_spike(steps_back=self.t_p)
		
		# actual spike depends on network
		if self.output_spike(steps_back=self.t_p)
			# learn negative (exponential STDP)
			self.net.learn_actual_spike(steps_back=self.t_p)
					
		super(NetAlgLearnPredict, self).step()

		
# ************ Main ************
if __name__ == "__main__":
	T = 20 * 23400 #15*23400
	
	data_source_0 = DataSourceFile(['ABT_21_days', 'ESRX_21_days', 'HLF_21_days', 'HOLX_21_days',
		'JNJ_21_days', 'MRK_21_days', 'PFE_21_days'], skip_steps=0*23400)
	
	trading_interface_0 = TradingInterfaceHistorical(data_source_0)
	
	alg_0 = NetAlgLearningPredict(data_source_0, trading_interface_0)
	
	for t in range(0,T):
		alg_0.step()

	alg_0.trading_interface.close()

	# ***** post-analysis *****

	ratios = alg_0.trading_interface.ratios
	ratio_times = alg_0.trading_interface.ratio_times
	print 'Mean Ratios: '+str(np.mean(ratios))
	print 'Prod Ratios: '+str(np.prod(ratios))
	
	results_folder = '/Users/ibolyaszuromi/sp/plots/'
	
	# if ResultsFolder does not exist, create it
	if not os.path.exists(results_folder):
		print 'Creating '+results_folder
		os.mkdir(results_folder)

	file_name = 'Test_'

	fig1 = plt.figure(figsize=(14, 8))

	ax1 = fig1.add_subplot(1, 1, 1) 
	ax1.plot(ratio_times, np.cumprod(ratios), 'r.-')
	ax1.axhline(y=1.0)
	
	fig1.savefig(results_folder + '/' + file_name + '.png', dpi=100)
	commands.getstatusoutput('open -a Preview ' + results_folder + '/' + file_name + '.png')

