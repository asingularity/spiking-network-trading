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
		
		self.readout_W = readout_init_weight_scale * ( np.random.random((1, num_units)) + readout_init_weight_offset )
	
	def _init_reservoir_delayed_readouts_connectivity(self, num_delayed_readouts, reservoir_delayed_readouts_delay_step):
		# 	can we make these directly point to readout_W?
		#	do we need to do a tile on every time step?
		#	need to copy readout_W at every time step to correct locations in cloned_readout_W
		
		cloned_readout_max_delay = cloned_readout_delay_step * num_cloned_readouts
		self.cloned_readout_W = np.zeros((num_cloned_readouts, num_units * cloned_readout_max_delay))
		
	
	def _init_delayed_readouts_reservoir_connectivity(self, delayed_readouts_reservoir_weight_scale, delayed_readouts_reservoir_weight_offset):
		
		self.feedback_input_W = feedback_input_weight_scale * ( np.random.random((num_units, num_cloned_readouts * feedback_input_max_delay)) + feedback_input_weight_offset )
		
		self.delayed_input_activity_times = -1000 * np.ones((feedback_input_max_delay, num_cloned_readouts))
		self.delayed_input_activity_spikes = np.zeros((feedback_input_max_delay, num_cloned_readouts))
	
	def _kick_start_network(self):
		self.units_S += 1.1*np.random.random((self.num_unit_state_vars, self.num_units))
	
	def step(self, learn=None):
		
		input_to_readout_neuron = self._step_reservoir_readout_connectivity()
		self._step_readout_neuron(input_to_readout_neuron)
		
		# weights must be copied each step for delayed readouts. their inputs must be delayed however.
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
		
		# input to readout neuron
		input_I_to_readout = np.dot(self.readout_W, alpha(self.t - self.delayed_unit_activity_times_flat))
		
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
		pass
	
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
		pass
	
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
	
