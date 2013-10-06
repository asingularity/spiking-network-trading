import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import math
import commands
import scipy.io as sio
import os
import random

from net.net_utils.set_results_folder import results_folder
from net.networks.spiking_network import spiking_network
from net.networks.network import alpha


class spiking_network_readout_feedback_train_direct(spiking_network):
	'''
	Connectivity in this network:		
		1)	reservoir -> readout
				delay=0, learning
				
				parameters: 
					reservoir_readout_init_weight_scale
					reservoir_readout_init_weight_offset
					reservoir_readout_learning_rate
				
		2)	reservoir -> delayed readouts
				multiple delays, static (copied weights)
				
				parameters:
					num_delayed_readouts
					reservoir_delayed_readouts_delay_step
					
		3)	delayed readouts -> reservoir
				delay=0, static random weights
				
				parameters:
					delayed_readouts_reservoir_weight_scale
					delayed_readouts_reservoir_weight_offset
					
		4)	reservoir -> reservoir
				multiple delays, static random weights
	
				parameters:
					reservoir_num_units
					reservoir_reservoir_max_delay
					reservoir_reservoir_spectral_radius
					reservoir_reservoir_weight_offset
	'''
	def __init__(self, readout_spike_history_steps, 
		reservoir_readout_init_weight_scale, reservoir_readout_init_weight_offset, reservoir_readout_learning_rate, 
		num_delayed_readouts, reservoir_delayed_readouts_delay_step,
		delayed_readouts_reservoir_weight_scale, delayed_readouts_reservoir_weight_offset,
		reservoir_num_units, reservoir_reservoir_max_delay, reservoir_reservoir_spectral_radius, reservoir_reservoir_weight_offset):
		
		self.num_delayed_readouts = num_delayed_readouts
		self.reservoir_delayed_readouts_delay_step = reservoir_delayed_readouts_delay_step
		
		# !!! Where should this go? !!!
		self.readout_spike_history_steps = reservoir_delayed_readouts_delay_step * num_delayed_readouts
		self.readout_spike_history=np.zeros(readout_spike_history_steps)
		
		self._init_readout_unit()
		self._init_delayed_readout_units(num_delayed_readouts)
		
		self._init_reservoir_readout_connectivity(reservoir_readout_init_weight_scale, reservoir_readout_init_weight_offset)
		self._init_reservoir_delayed_readouts_connectivity(num_delayed_readouts, reservoir_delayed_readouts_delay_step)
		self._init_delayed_readouts_reservoir_connectivity(delayed_readouts_reservoir_weight_scale, delayed_readouts_reservoir_weight_offset)
		
		super(spiking_network_readout_feedback_train_direct, self).__init__(reservoir_num_units, reservoir_reservoir_max_delay, reservoir_reservoir_spectral_radius, reservoir_reservoir_weight_offset)
		
		self._kick_start_network()
	
	def _init_readout_unit(self):
		self.readout_S = 0.0
		
	def _init_delayed_readout_units(self, num_delayed_readouts):
		pass
	
	def _init_reservoir_readout_connectivity(self, reservoir_readout_init_weight_scale, reservoir_readout_init_weight_offset):
		
		self.readout_W = readout_init_weight_scale * ( np.random.random((1,num_reservoir_units)) + readout_init_weight_offset )
	
	def _init_reservoir_delayed_readouts_connectivity(self, num_delayed_readouts, reservoir_delayed_readouts_delay_step):

		cloned_readout_max_delay = cloned_readout_delay_step * num_cloned_readouts
		self.cloned_readout_W = np.zeros((num_cloned_readouts,num_reservoir_units * cloned_readout_max_delay))
		
	
	def _init_delayed_readouts_reservoir_connectivity(self, delayed_readouts_reservoir_weight_scale, delayed_readouts_reservoir_weight_offset):
		
		self.feedback_input_W = feedback_input_weight_scale * ( np.random.random((num_reservoir_units, num_cloned_readouts * feedback_input_max_delay)) + feedback_input_weight_offset )
		
		self.delayed_input_activity_times = -1000 * np.ones((feedback_input_max_delay, num_cloned_readouts))
		self.delayed_input_activity_spikes = np.zeros((feedback_input_max_delay, num_cloned_readouts))
	
	def _kick_start_network(self):
		self.units_S += 1.1*np.random.random((self.num_unit_state_vars, self.num_reservoir_units))
	
	def step(self, learn=None):
		
		input_to_readout_neuron = self._step_reservoir_readout_connectivity()
		self._step_readout_neuron(input_to_readout_neuron)
		
		input_to_delayed_readouts = self._step_reservoir_delayed_readouts_connectivity()
		self._step_delayed_readouts(input_to_delayed_readouts)
		
		input_to_reservoir = self._step_delayed_readouts_reservoir_connectivity()
		
		super(spiking_network_readout_feedback_train_direct, self).step(input_I=input_to_reservoir)
	
	def _step_reservoir_readout_connectivity(self):
		'''
		calculates W_reservoir_readout * activity of reservoir
		returns input current I to readout neuron
		
		connectivity:
			delay=0, learning
		
			parameters: 
				reservoir_readout_init_weight_scale
				reservoir_readout_init_weight_offset
				reservoir_readout_learning_rate
		'''
		
		input_I_to_readout = np.dot(self.W_reservoir_readout, alpha(self.t - self.delayed_reservoir_unit_activity_times_flat))
		
		return input_I_to_readout
		
	def _step_reservoir_delayed_readouts_connectivity(self):
		'''
		calculates copied W_reservoir_readout * activity of reservoir (delayed in steps) 
		returns input current vector I to delayed readouts
		 
		connectivity:
			multiple delays, static (copied weights)
		
			parameters:
				num_delayed_readouts
				reservoir_delayed_readouts_delay_step
		'''
		
		# !!! Here, copy W_reservoir_readout for each delay step to W_reservoir_delayed_readouts !!!
		# 	W_reservoir_delayed_readouts = np.tile(readout_W, (num_delayed_readouts, 1))
		#		but the above won't work because need to skip based on reservoir_delayed_readouts_delay_step
		#		it doesn't work even then. does not actually have delay, need to have more delay
		
		#	question is: what does a stepped delay connectivity matrix look like? all delays between steps are zero
		
		#	5 reservoir units
		#	3 delayed readouts
		#	delay step = 4
		
		#	[w1 w2 w3 w4 w5	/ 0 0 0 0 0 	 / 0 0 0 0 0	]
		#	[0 0 0 0 0		/ 0 0 0 0 0 	 / 0 0 0 0 0	]
		#	[0 0 0 0 0     	/ 0 0 0 0 0 	 / 0 0 0 0 0	]
		#	[0 0 0 0 0     	/ 0 0 0 0 0 	 / 0 0 0 0 0	]
		#	[0 0 0 0 0     	/ w1 w2 w3 w4 w5 / 0 0 0 0 0	]
		#	[0 0 0 0 0		/ 0 0 0 0 0 	 / 0 0 0 0 0	]
		#	[0 0 0 0 0     	/ 0 0 0 0 0 	 / 0 0 0 0 0	]
		#	[0 0 0 0 0		/ 0 0 0 0 0 	 / 0 0 0 0 0	]
		#	[0 0 0 0 0     	/ 0 0 0 0 0 	 / w1 w2 w3 w4 w5]

		# does this correspond to the way we use flatten for activity??
		# yes:
		# >>> max_delay=6
		# >>> num_reservoir_units=4
		# >>> delayed_unit_activity_times=np.random.random((max_delay, num_reservoir_units))
		# >>> delayed_unit_activity_times
		#			unit 1 			unit 2		unit 3		unit 4
		# array([[ 0.9575122 ,  0.18633628,  0.3653624 ,  0.47768722],	delay 1
		#        [ 0.63794599,  0.14991412,  0.43869839,  0.32833303],	delay 2
		#        [ 0.67512418,  0.38705918,  0.22904804,  0.46912911],	delay 3
		#        [ 0.85790547,  0.81133504,  0.21855592,  0.66180229],	delay 4
		#        [ 0.11238244,  0.88911976,  0.83759623,  0.25556721],	delay 5
		#        [ 0.06458099,  0.75459446,  0.2080672 ,  0.11666728]])	delay 6
		# >>> delayed_unit_activity_times_flat = delayed_unit_activity_times.reshape((num_reservoir_units * max_delay, 1))
		# >>> delayed_unit_activity_times_flat
		# array([[ 0.9575122 ],	unit 1, delay 1
		#        [ 0.18633628],	unit 2, delay 1
		#        [ 0.3653624 ],	unit 3, delay 1
		#        [ 0.47768722],	unit 4, delay 1
		#        [ 0.63794599],	unit 1, delay 2
		#        [ 0.14991412],	unit 2, delay 2
		#        [ 0.43869839],	unit 3, delay 2
		#        [ 0.32833303], unit 4, delay 2
		#        [ 0.67512418],
		#        [ 0.38705918],
		#        [ 0.22904804],
		#        [ 0.46912911],
		#        [ 0.85790547],
		#        [ 0.81133504],
		#        [ 0.21855592],
		#        [ 0.66180229],
		#        [ 0.11238244],
		#        [ 0.88911976],
		#        [ 0.83759623],
		#        [ 0.25556721],
		#        [ 0.06458099], unit 1, delay 6
		#        [ 0.75459446], unit 2, delay 6
		#        [ 0.2080672 ], unit 3, delay 6
		#        [ 0.11666728]]) unit 4, delay 6
		# 
		
		# W_reservoir_readout shape is (1, num_reservoir_units)
		
		
		input_I_to_delayed_readouts = np.dot(self.W_reservoir_delayed_readouts, alpha(self.t - self.delayed_reservoir_unit_activity_times_flat))
		
		return input_I_to_delayed_readouts
		
	def _step_delayed_readouts_reservoir_connectivity(self):
		'''
		calculates W_delayed_readouts_reservoir * activity vector of delayed readouts
		returns input current vector I to reservoir
		
		connectivity:
			delay=0, static random weights
		
			parameters:
				delayed_readouts_reservoir_weight_scale
				delayed_readouts_reservoir_weight_offset
		'''
		
		# !!! need delayed_readout_units_activity_times_flat !!!
		
		input_I_to_reservoir = np.dot(self.W_delayed_readouts_reservoir, alpha(self.t - self.delayed_readout_units_activity_times_flat))
		
		return input_I_to_reservoir
		
	
	def _step_readout_neuron(self, input_I):
		'''
		receives input current to readout neuron
		steps readout neuron dynamics, checks for and stores spike
		'''
		
		# update readout neuron
		temp = input_I * (1.0/self.IF_C) * self.dt
		self.readout_S = self.readout_S + temp
		V = self.readout_S
		input_spiked = (V >= 1.0)
		
		self.readout_spike_history = np.roll(self.readout_spike_history, 1)
		self.readout_spike_history[0] = int(input_spiked)
		
		# determine if readout neuron spiked
		if input_spiked:
			self.readout_S = 0.0
			#print self.t
	
	def _step_delayed_readouts(self, input_I):
		'''
		receives input current to delayed readout neurons
		steps readout neuron dynamics, checks for and stores spikes
		'''
		
		delayed_input_activity_times_flat = self.delayed_input_activity_times

		# update I from network with delayed connections
		input_I = np.dot(self.feedback_input_W, alpha(self.t - delayed_input_activity_times_flat))

		self.delayed_input_activity_spikes = np.roll(self.delayed_input_activity_spikes, 1, axis=0)

		if input_spiked:
			self.delayed_input_activity_spikes[0, 0] = 1
		else:
			self.delayed_input_activity_spikes[0, 0] = 0

		self.delayed_input_activity_times[np.nonzero(self.delayed_input_activity_spikes)] = self.t
		
	
	# TODO: implement these functions
	# TODO
	#	how are we storing unit, presynaptic input activity for learning?
	#	unit: use readout_spike_history_steps
	
	def output_spike(self, steps_back=0):
		return bool(self.readout_spike_history[steps_back])
	
	def learn_desired_spike(self, steps_back=10):
		pass
	
	def learn_actual_spike(self, steps_back=10):
		pass
	
	# the learning functions call the same exponential STDP function but one with negative
	
