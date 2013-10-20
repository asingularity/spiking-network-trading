import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import math
import commands
import scipy.io as sio
import os
import random

from net.networks.network import network
from net.networks.network import alpha

class parallel_encoder_network(network):
	'''
	fix random seed.
	
	also: use sum of 3 sine waves as an artifical data source.
		set up as data source type.
	
	network of parallel encoders with all-to-all connectivity, random, fixed delays (1 to start)
	one external input (same per encoder)
	sum and (optional) integration of output
	no learning
	
	for wr:
		>>> a = np.random.random((3,3))
		>>> a
		array([[ 0.11406851,  0.33612477,  0.76468697],
		       [ 0.28805521,  0.4202426 ,  0.9479862 ],
		       [ 0.23120481,  0.96756049,  0.81102732]])
		>>> 0.5 * (a - np.transpose(a))
		array([[ 0.        ,  0.02403478,  0.26674108],
		       [-0.02403478,  0.        , -0.00978714],
		       [-0.26674108,  0.00978714,  0.        ]])
	
	multiply output by Wr also (instead of summing with 1/N)
	
	fixed (vector) negative weight feedback of error (reconstructed (integrated) signal, actual signal) 
	- same delay, as reservoir (1 for exampe), then comparison
	
	as if you subtract from input the error in the past
	adapting the input?
	modulating the input so the output is correct?
	if I had added this much to input, output would have been correct
	could also feed back predicted value
	
	based on output derivative can make prediction - taylor expansion
	
	or, classify with bits
	
	and, recurrence-based prediction- bit distance
		how far ahead can we predict
		for higher dimensional - need bitwise distance measure
	
	'''
	def __init__(self, num_units, input_weight, min_inter_weight, max_inter_weight, bandwidth, pulse_rate, max_deriv, data_0):
		# define parameters
		self._num_units = num_units
		self._input_weight = input_weight
		
		self._min_inter_weight = min_inter_weight
		self._max_inter_weight = max_inter_weight
		
		max_inter_delay = 1
		self._max_inter_delay = max_inter_delay
		
		# simulation parameters 
		self.dt = 1.0
		self.t = 0
		
		self._init_connectivity(num_units, min_inter_weight, max_inter_weight, max_inter_delay)
		
		self._init_vectorized_encoders(num_units, bandwidth, pulse_rate, max_deriv, data_0)
		
		self.delayed_unit_activity_times = -1000 * np.ones((max_inter_delay, num_units))
		self.delayed_unit_activity_spikes = np.zeros((self.max_delay, self.num_reservoir_units))
		self.delayed_unit_activity_times_flat = self.delayed_unit_activity_times.reshape((self.num_reservoir_units * self.max_delay, 1))
		
		# storing activity
		self.record_spikes_begin = 0
		self.store_spike_times = []
		self.store_spike_units = []
		
		self.cluster_counts = []
		self.curr_cluster_count = 0
	
	
	def _init_connectivity(self, num_units, min_inter_weight, max_inter_weight, max_inter_delay):
		
		assert max_inter_delay == 1
		
		self.W = min_inter_weight +  (max_inter_weight - min_inter_weight) * np.random.random((num_units, num_units * max_inter_delay))
		self.W = 0.5 * (self.W - np.transpose(self.W))
		
		for k in range(num_units):
			self.W[k, k] = 0.0
	
	def _init_vectorized_encoders(self, num_units, bandwidth, pulse_rate, max_deriv, data_0):
		self._encoder = vectorized_derivative_encoder(num_units=num_units, bandwidth=bandwidth, pulse_rate=pulse_rate, max_deriv=max_deriv, data_0=data_0) 
		
	def step(self, data_value):
		
		# calculate all-to-all input
		
		
		# step all units
		[x, z, data_spike_now, previous_desired_spike_was_buy] = self._encoder.step(self._input_weight * data_value)
		
		# calculate sum output 
		
		
		
		
		# update I from input
		self.units_I[:] = 0.0
		self.units_I += input_I
		
		delayed_reservoir_unit_activity_times_flat = self.delayed_unit_activity_times.reshape((self.num_reservoir_units * self.max_delay, 1)) 
		self.delayed_reservoir_unit_activity_times_flat = delayed_reservoir_unit_activity_times_flat
		
		# update I from network with delayed connections
		self.units_I += np.dot(self.W, alpha(self.t - delayed_reservoir_unit_activity_times_flat))
		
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

		ax.set_ylim([-1, self.num_reservoir_units])

		#filename = folder + '/spikes_sr_'+str(self.target_spectral_radius)+'_randspike_'+str(self.inject_random_spikes)+'_W_offset_'+str(self.W_offset)+prefix+'.png'
		filename = folder + '/spikes_' + prefix + '.png'
		fig.savefig(filename, dpi=100)
