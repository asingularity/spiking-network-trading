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

# ************ Network Algorithm - Stochastic ************

class NetAlgLearnStochastic(Alg):
	def __init__(self, data_source, trading_interface, data_index=0):
		
		self.data_index = data_index
		
		# initialize network
		
		super(NetAlgLearnStochastic, self).__init__(data_source, trading_interface)
		
	def step(self):
		
		self.net.step()
		
		# get current output (+ spike, - spike, or no spike)
		# spike is -1, 1, or 0
		spike = self.net.last_step_spike()
		
		if self.data_source.get_current_time() > 0:
			if spike == 1:
				if self.net.previous_spike() == 1:
					pass
				else:
					self.trading_interface.close()
					self.trading_interface.buy(self.data_index)
				
					if self.net.previous_spike == -1:
						# learn with price now, price at time of previous spike
						# assume network kept a record of input to last spike
					
						price_now = self.data_source.get_current_value(self.data_index)
						price_previous = self.data_source.get_past_values(self.data_index, steps=1, step_size=self.net.previous_spike_time(), order=-1)
						
						self.net.learn_previous_spike(price_now, price_previous)
			if spike == -1:
				if self.net.previous_spike() == -1:
					pass
				else:
					self.trading_interface.close()
					self.trading_interface.short_sell(self.data_index)
			
					# learn with price now, price at time of previous spike
					# assume network kept a record of input to last spike
					
					if self.net.previous_spike == 1:
						# learn with price now, price at time of previous spike
						# assume network kept a record of input to last spike
					
						price_now = self.data_source.get_current_value(self.data_index)
						price_previous = self.data_source.get_past_values(self.data_index, steps=1, step_size=self.net.previous_spike_time(), order=-1)
						
						self.net.learn_previous_spike(price_now, price_previous)
			else:
				pass
		
		super(NetAlgLearnStochastic, self).step()



# ************ Network Algorithm - Learn Prediction Directly ************

class NetAlgLearnPredict(Alg):
	def __init__(self, data_source, trading_interface, data_index=0):
		# which stock to trade
		self.data_index = data_index
		
		# prediction time in seconds
		self.t_p = 128
		
		# initialize network
		self.net = spiking_network_readout_feedback_train_direct(input_firing_rate_hz=80, input_weight_scale=0.5, 
			input_weight_offset=-0.35, input_max_delay=10, num_units=100, max_delay=10, spectral_radius=2.0, weight_offset=-1.0)
		
		super(NetAlgLearnPredict, self).__init__(data_source, trading_interface)

	def step(self):
		
		self.net.step()

		# get current output (spike or no spike)
		spike = self.net.last_step_spike()

		# if there was a spike, buy or sell
		# NEED TO ADD: and there was a previous spike that was learned (self.previous_spike_was_buy is meaningful)
		if self.data_source.get_current_time() > 0 and spike:
			
			# this is previous desired spike (last desired spike that was learned)
			# true if it was a "buy" spike, false if it was a "sell" spike
			
			if self.previous_desired_spike_was_buy:
				self.trading_interface.close()
				self.trading_interface.short_sell(self.data_index)
			else:
				self.trading_interface.close()
				self.trading_interface.buy(self.data_index)

		# learn for (t - t_p)
		# learn either if there was a desired spike at (t - t_p), or an actual spike at (t - t_p)	
		
		# algorithm determines here if current step corresponds to a desired spike time
		# desired spike: based on a function of input data calculated here, in the algorithm		
		if desired_spike_t_minus_predict:
			# learn with price now, price at time of previous spike
			# assume network kept a record of input to last spike
			
			price_now = self.data_source.get_current_value(self.data_index)
			price_previous = self.data_source.get_past_values(self.data_index, steps=1, step_size=self.net.previous_spike_time(), order=-1)
			
			# learn positive (exponential STDP)
			self.net.learn_desired_spike(price_now, price_previous)
		
		# actual spike depends on network
		#actual_spike_t_minus_predict:
		if self.net.output_spike_in_past(self.t_p):
			# learn with price now, price at time of previous spike
			# assume network kept a record of input to last spike

			price_now = self.data_source.get_current_value(self.data_index)
			price_previous = self.data_source.get_past_values(self.data_index, steps=1, step_size=self.net.previous_spike_time(), order=-1)

			# learn negative (exponential STDP)
			self.net.learn_actual_spike(price_now, price_previous)
					
		super(NetAlgLearnPredict, self).step()

		
# ************ Main ************
if __name__ == "__main__":
	T = 20 * 23400 #15*23400
	
	data_source_0 = DataSourceFile(['ABT_21_days', 'ESRX_21_days', 'HLF_21_days', 'HOLX_21_days',
		'JNJ_21_days', 'MRK_21_days', 'PFE_21_days'], skip_steps=0*23400)
	
	trading_interface_0 = TradingInterfaceHistorical(data_source_0)
	
	alg_0 = CheatingAlg(data_source_0, trading_interface_0)
	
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

