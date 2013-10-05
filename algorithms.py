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
from networks import spiking_network_readout_feedback_train_direct
from encoders import derivative_encoder

# ************ algorithm Base Class ************

class alg(object):
	def __init__(self, data_source, trading_interface, alg_params=None):
		self.data_source = data_source
		self.trading_interface = trading_interface
		self.alg_params = alg_params
		
	def step(self):
		self.data_source.step()
		self.trading_interface.step()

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


# ************ Encoder algorithm ************

class encoder_predict_alg(alg):
	def __init__(self, data_source, trading_interface, data_index=0, trading_index=0):
		self.data_index = data_index
		self.trading_index = trading_index
		#self.encoder = derivative_encoder(bandwidth=0.1*8.0/1024.0, pulse_rate=0.1*8.0/512.0, max_deriv=0.0002*0.5, data_0=data_source.get_current_value(data_index)) 
		
		self.next_step_buy = False
		self.next_step_short_sell = False
		
		super(encoder_predict_alg, self).__init__(data_source, trading_interface)
		
		self.encoder = None
		self.encoder = self._init_encoder()
		
	def _init_encoder(self):
		#if self.encoder is None:
		enc = derivative_encoder(bandwidth=4.1*8.0/1024.0, pulse_rate=4.1*8.0/512.0, max_deriv=0.0002*0.5, data_0=self.data_source.get_current_value(self.data_index)) 
		#else:
		#	enc = self.encoder
			
		self.next_step_buy = False
		self.next_step_short_sell = False
		return enc
		
	def step(self):
		
		
		[data_spike_now, previous_desired_spike_was_buy] = self.encoder.step(self.data_source.get_current_value(self.data_index))
		
		if self.data_source.t % 23400 == 23395:
			self.trading_interface.close()
			
		do_not_trade = True
		#do_not_trade = False
			
		if self.data_source.t % 23400 > 300 and self.data_source.t % 23400 < 23380:
			do_not_trade = False
		
		if self.data_source.t%23400 == 0:
			self.encoder = self._init_encoder()
			
		#do_not_trade = False
			
		if self.next_step_buy:
			self.trading_interface.close()
			self.trading_interface.buy(self.trading_index) #self.data_index)
			#print 'BUY: '+str(self.data_source.t)
			
		if self.next_step_short_sell:	
			self.trading_interface.close()
			self.trading_interface.short_sell(self.trading_index) #self.data_index)
			#print 'SELL: '+str(self.data_source.t)
		if self.data_source.t%23400 == 23998: #or self.trading_interface.get_holding_time() > 30:
			self.trading_interface.close()
			
		self.next_step_buy = False
		self.next_step_short_sell = False
		
		if data_spike_now and previous_desired_spike_was_buy and not do_not_trade:
			self.next_step_buy=True
		
		if data_spike_now and not previous_desired_spike_was_buy and not do_not_trade:
			self.next_step_short_sell=True
		
		#x_store.append(-(1.0/encoder.g1)*encoder.x)
		
		super(encoder_predict_alg, self).step()	
		
# ************ Network algorithm - Learn Prediction Directly ************

class net_alg_learn_predict(alg):
	def __init__(self, data_source, trading_interface, data_index=0):
		# which stock to trade
		self.data_index = data_index
		
		# prediction time in seconds
		self.t_p = 128
		
		# initialize network		
		self.net = spiking_network_readout_feedback_train_direct(readout_spike_history_steps=self.t_p*2,
			feedback_input_weight_scale=0.5, feedback_input_weight_offset=-0.35, feedback_input_max_delay=10,
			readout_init_weight_scale=0.5, readout_init_weight_offset=-0.35, readout_max_delay=10, readout_learning_rate=0.1,
			num_units=100, max_delay=10, spectral_radius=2.0, weight_offset=-1.0
			)
		
		# initialize data -> spike train encoder
		# TODO: finish and test this class
		self.encoder = derivative_encoder(bandwidth=1.0/1024.0, pulse_rate=1.0/512.0, max_deriv=0.0002)
		
		super(net_alg_learn_predict, self).__init__(data_source, trading_interface)
	
	def step(self):
		# step network (includes output/feedback neuron)
		# TODO: should this happen before/after interface/data is stepped?
		self.net.step()

		# updates data -> spike train function based on latest data (corresponds to t - t_p in network)
		# 	assigns variable self.data_spike_now to True or False
		#	also responsible for setting self.previous_desired_spike_was_buy
		[self.data_spike_now, self.previous_desired_spike_was_buy] = self.encoder.step(data=self.data_source.get_current_value(self.data_index))
		
		# get current network output (spike or no spike)
		spike = self.net.output_spike(steps_back=0)

		# if there was a spike, buy or sell
		# TODO: implement this function in encoder (self.previous_spike_was_buy is meaningful)
		if self.encoder.prev_spike_buy_is_valid() and spike:
			# true if it was a "buy" spike, false if it was a "sell" spike
			
			if self.previous_desired_spike_was_buy:
				print 'short sell!'
				self.trading_interface.close()
				self.trading_interface.short_sell(self.data_index)
			else:
				print 'buy!'
				self.trading_interface.close()
				self.trading_interface.buy(self.data_index)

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
		
		# actual spike depends on network
		if self.net.output_spike(steps_back=self.t_p):
			# learn negative (exponential STDP)
			self.net.learn_actual_spike(steps_back=self.t_p)
					
		super(net_alg_learn_predict, self).step()

		
# ************ Main ************
if __name__ == "__main__":
	T = 20 * 23400 #15*23400
	
	data_source_0 = data_source_file(['ABT_21_days', 'ESRX_21_days', 'HLF_21_days', 'HOLX_21_days',
		'JNJ_21_days', 'MRK_21_days', 'PFE_21_days'], skip_steps=0*23400)
	
	trading_interface_0 = trading_interface_historical(data_source_0)
	
	alg_0 = cheating_alg(data_source_0, trading_interface_0)
	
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

