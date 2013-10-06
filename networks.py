# Copyright ME

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import math
import commands
import scipy.io as sio
import os
import random

from set_results_folder import results_folder

def alpha(dt, pre_alpha=1.0, tau=0.7):
	#	technically, dt should extend into the past, and this function should sum over all historical spikes.	
	return pre_alpha * (dt/tau) * np.exp(1 - dt/tau)


class network(object):
	def __init__(self):
		pass
		
	def step(self):
		pass


class spiking_network(network):
	'''
	reservoir_num_units, reservoir_reservoir_max_delay, reservoir_reservoir_spectral_radius, reservoir_reservoir_weight_offset
	'''
	def __init__(self, reservoir_num_units, reservoir_reservoir_max_delay, reservoir_reservoir_spectral_radius, reservoir_reservoir_weight_offset=-1.0):
		# define parameters
		self.num_units = reservoir_num_units
		self.max_delay = reservoir_reservoir_max_delay
		self.spectral_radius = reservoir_reservoir_spectral_radius
		self.weight_offset = reservoir_reservoir_weight_offset
		
		# simulation parameters 
		self.dt = 1.0
		self.t = 0
		
		# depends on neural model
		self.num_unit_state_vars = 1
	
		# neuron model parameters (move elsewhere!)
		self.IF_C = 10.0
	
		# define weight matrix
		self.W = 2.0 * np.random.random((self.num_units, self.num_units * self.max_delay)) + self.weight_offset
		
		# how is spectral radius defined for delayed matrix?
		# for now, independently set spectral radius of each delay value
		for delay in range(self.max_delay):
			#print 'delay: '+str(delay)
			w,v = np.linalg.eig(self.W[:, self.num_units * delay : self.num_units * (delay+1) ])
			#print np.amax(np.abs(w))
			self.W[:, self.num_units * delay : self.num_units * (delay+1) ] = self.W[:, self.num_units * delay : self.num_units * (delay+1) ] * 1.0/(np.amax(np.abs(w))*(1.0/self.spectral_radius))
			w,v = np.linalg.eig(self.W[:, self.num_units * delay : self.num_units * (delay+1) ])
			#print np.amax(np.abs(w))
		
		# unit input array and state variables
		self.units_I = np.zeros((self.num_units, 1))
		self.units_S = np.zeros((self.num_unit_state_vars, self.num_units))
		
		# unit delayed activity matrix, and reshaped array (flattened matrix)
		# can't have reshape of this activity array for now because we have to .roll it, which can't be done in place.
		self.delayed_unit_activity_times = -1000 * np.ones((self.max_delay, self.num_units))
		self.delayed_unit_activity_spikes = np.zeros((self.max_delay, self.num_units))
		self.delayed_unit_activity_times_flat = self.delayed_unit_activity_times.reshape((self.num_units * self.max_delay, 1))
		
		# storing activity
		self.record_spikes_begin = 0
		self.store_spike_times = []
		self.store_spike_units = []
		
		self.cluster_counts = []
		self.curr_cluster_count = 0
		
		super(spiking_network, self).__init__()
		
	def step(self, input_I=0.0):
		# if input is scalar: assigned to all units
		# if input is array or list: assigned to individual units
		
		# update I from input
		self.units_I[:] = 0.0
		self.units_I += input_I
		
		delayed_unit_activity_times_flat = self.delayed_unit_activity_times.reshape((self.num_units * self.max_delay, 1)) 
		self.delayed_unit_activity_times_flat = delayed_unit_activity_times_flat
		
		# update I from network with delayed connections
		self.units_I += np.dot(self.W, alpha(self.t - delayed_unit_activity_times_flat))
		
		# update neural dynamics (move to separate function!)
		
		temp = self.units_I * (1.0/self.IF_C) * self.dt
		
		self.units_S[0, :] = self.units_S[0, :] + temp[:, 0]
		
		# check if any fired
		V = self.units_S[0, :].flatten()
		spiked_units = np.nonzero(V >= 1.0)[0]
		
		self.units_S[0, spiked_units] = 0.0
		
		self.delayed_unit_activity_spikes = np.roll(self.delayed_unit_activity_spikes, 1, axis=0)
		self.delayed_unit_activity_spikes[0, :] = 0
		self.delayed_unit_activity_spikes[0, spiked_units] = 1
		
		
		self.curr_cluster_count += len(spiked_units)
		
		if len(spiked_units) > 0:
			spike_neurons_step = spiked_units
			spike_times_step = np.ones(len(spiked_units))*self.t

			if self.t > self.record_spikes_begin:
				self.store_spike_units.extend(spike_neurons_step)
				self.store_spike_times.extend(spike_times_step)
		else:
			self.cluster_counts.append(self.curr_cluster_count)
			self.curr_cluster_count = 0
				
		# delayed unit activity times store last time this synapse became 1 for activity spike, after a roll
		# this works, because postsynatic arrival time is what matters- after delay
		
		self.delayed_unit_activity_times[np.nonzero(self.delayed_unit_activity_spikes)] = self.t
		
		self.t = self.t + self.dt
		
		super(spiking_network, self).step()

	def print_avalanche_plot(self, folder, fig, ax, prefix=''):
		ax.cla()

		ax.set_xscale('log')
		ax.set_yscale('log')

		cluster_counts = np.array(self.cluster_counts)
		cluster_counts = cluster_counts[np.nonzero(cluster_counts>0)]
		
		try:
			# now we bin cluster_counts and find probability of each bin
			max_count = np.amax(cluster_counts)
			bins = 400
			bin_size = max_count*1.0/(bins-1)
			binned_cluster_counts = np.zeros(bins)
			cluster_count_bins=np.arange(bins)*bin_size

			for cluster in range(len(cluster_counts)):
				# find bin
				bin = math.floor(cluster_counts[cluster]/bin_size)

				binned_cluster_counts[bin] += 1

			p_cluster_count_bins = binned_cluster_counts / np.sum(binned_cluster_counts)

			ax.plot(cluster_count_bins, p_cluster_count_bins, '.')

			ax.set_xlim([1e-2, 1e2])

			filename = folder + '/clusters_' + prefix + '.png'
			fig.savefig(filename, dpi=100)
		except:
			print 'Failed to make avalanche plot. Probably no spikes. cluster_counts: '
			print cluster_counts

	def print_spike_raster(self, folder, fig, ax, prefix=''):

		ax.cla()

		ax.plot(self.store_spike_times, self.store_spike_units, 'k.')

		ax.set_ylim([-1, self.num_units])

		#filename = folder + '/spikes_sr_'+str(self.target_spectral_radius)+'_randspike_'+str(self.inject_random_spikes)+'_W_offset_'+str(self.W_offset)+prefix+'.png'
		filename = folder + '/spikes_' + prefix + '.png'
		fig.savefig(filename, dpi=100)


class spiking_network_input_stochastic(spiking_network):
#	we define a single stochastic spiking neuron and connect it to the network as input

	def __init__(self, input_firing_rate_hz, input_weight_scale, input_weight_offset, input_max_delay, num_units, max_delay, spectral_radius, weight_offset):
		
		self.input_firing_rate_hz = input_firing_rate_hz
		self.input_W = input_weight_scale * ( np.random.random((num_units, 1 * input_max_delay)) + input_weight_offset )
		
		self.delayed_input_activity_times = -1000 * np.ones((input_max_delay, 1))
		self.delayed_input_activity_spikes = np.zeros((input_max_delay, 1))
		
		super(spiking_network_input_stochastic, self).__init__(reservoir_num_units=num_units, reservoir_reservoir_max_delay=max_delay, reservoir_reservoir_spectral_radius=spectral_radius, reservoir_reservoir_weight_offset=weight_offset)
		
	def step(self):
		
		# determine if stochastic neuron spiked
		spike_prob = self.input_firing_rate_hz / 1000.0
		
		input_spiked = False
		if random.random() < spike_prob:
			input_spiked = True
			print self.t
		
		# calculate input_array using alpha function and delays
		
		delayed_input_activity_times_flat = self.delayed_input_activity_times
		
		# update I from network with delayed connections
		input_I = np.dot(self.input_W, alpha(self.t - delayed_input_activity_times_flat))
		
		self.delayed_input_activity_spikes = np.roll(self.delayed_input_activity_spikes, 1, axis=0)
		
		if input_spiked:
			self.delayed_input_activity_spikes[0, 0] = 1
		else:
			self.delayed_input_activity_spikes[0, 0] = 0
			
		self.delayed_input_activity_times[np.nonzero(self.delayed_input_activity_spikes)] = self.t
		
		#input_I = 0.0
		super(spiking_network_input_stochastic, self).step(input_I=input_I)
	


# initialize network		
# self.net = spiking_network_readout_feedback_train_direct(readout_spike_history_steps=self.t_p*2,
#	feedback_input_weight_scale=0.5, feedback_input_weight_offset=-0.35, feedback_input_max_delay=10,
#	readout_init_weight_scale=0.5, readout_init_weight_offset=-0.35, readout_max_delay=10, readout_learning_rate=0.1,
#	reservoir_num_units, reservoir_reservoir_max_delay, reservoir_reservoir_spectral_radius, reservoir_reservoir_weight_offset=-1.0):

#	)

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
		delay=0, learning
		
		parameters: 
			reservoir_readout_init_weight_scale
			reservoir_readout_init_weight_offset
			reservoir_readout_learning_rate
		'''
		
		pass
	
	def _step_reservoir_delayed_readouts_connectivity(self):
		'''
		multiple delays, static (copied weights)
		
		parameters:
			num_delayed_readouts
			reservoir_delayed_readouts_delay_step
		'''
		pass
	
	def _step_delayed_readouts_reservoir_connectivity(self):
		'''
		delay=0, static random weights
		
		parameters:
			delayed_readouts_reservoir_weight_scale
			delayed_readouts_reservoir_weight_offset
		'''
		pass
	
	def _step_readout_neuron(self):
		# input to readout neuron
		input_I_to_readout = np.dot(self.readout_W, alpha(self.t - self.delayed_unit_activity_times_flat))
		
		# update readout neuron
		temp = input_I_to_readout * (1.0/self.IF_C) * self.dt
		self.readout_S = self.readout_S + temp
		V = self.readout_S
		input_spiked = (V >= 1.0)
		
		self.readout_spike_history = np.roll(self.readout_spike_history, 1)
		self.readout_spike_history[0] = int(input_spiked)
		
		# determine if readout neuron spiked
		if input_spiked:
			self.readout_S = 0.0
			#print self.t
	
	def _step_delayed_readouts(self):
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
	

class spiking_network_readout_feedback_train_explore(spiking_network):
	def __init__(self):

		super(spiking_network_readout_train_explore, self).__init__()

	def step(self):

		super(spiking_network_readout_train_explore, self).step()


if __name__ == '__main__':
	# test spiking_network with random input, measure criticality
	
	print 'initializing network...'
	net = spiking_network_input_stochastic(input_firing_rate_hz=80, input_weight_scale=0.5, 
		input_weight_offset=-0.35, input_max_delay=10, num_units=100, max_delay=10, spectral_radius=2.0, weight_offset=-1.0)
	
	print 'starting simulation...'
	for k in range(0, 1000):
		net.step()
	
	fig = plt.figure(figsize=(20, 10))
	ax = fig.add_subplot(1, 1, 1)
	
	folder = results_folder
	
	net.print_spike_raster(folder, fig, ax, prefix='')
	net.print_avalanche_plot(folder, fig, ax, prefix='')
	
	
	
	# test spiking_network_readout_train_direct, spiking_network_readout_train_explore on chaotic time series













