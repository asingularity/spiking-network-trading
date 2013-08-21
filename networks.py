# Copyright ME

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import math
import commands
import scipy.io as sio
import os

def alpha(dt, pre_alpha=1.0, tau=0.7):
	#	technically, dt should extend into the past, and this function should sum over all historical spikes.	
	return pre_alpha * (dt/tau) * np.exp(1 - dt/tau)


class network(object):
	def __init__(self):
		pass
		
	def step(self):
		pass


class spiking_network(network):
	def __init__(self, num_units, max_delay, spectral_radius, weight_offset):
		# define parameters
		self.num_units = num_units
		self.max_delay = max_delay
		self.spectral_radius = spectral_radius
		self.weight_offset = weight_offset
		
		# simulation parameters 
		self.dt = 1.0
		self.t = 0
		
		# depends on neural model
		self.num_unit_state_vars = 1
	
		# define weight matrix
		self.W = 2.0 * np.random.random((self.num_units, self.num_units * self.max_delay)) + self.weight_offset
		
		# how is spectral radius defined for delayed matrix?
		# for now, independently set spectral radius of each delay value
		for delay in range(self.max_delay):
			print 'delay: '+str(delay)
			w,v = np.linalg.eig(self.W[:, self.num_units * delay : self.num_units * (delay+1) ])
			print np.amax(np.abs(w))
			self.W[:, self.num_units * delay : self.num_units * (delay+1) ] = self.W[:, self.num_units * delay : self.num_units * (delay+1) ] * 1.0/(np.amax(np.abs(w))*(1.0/self.spectral_radius))
			w,v = np.linalg.eig(self.W[:, self.num_units * delay : self.num_units * (delay+1) ])
			print np.amax(np.abs(w))
		
		# unit input array and state variables
		self.units_I = np.zeros(self.n_units)
		self.units_S = np.zeros(self.n_units, self.num_unit_state_vars)
		
		# unit delayed activity matrix, and reshaped array (flattened matrix)
		# can't have reshape of this activity array for now because we have to .roll it, which can't be done in place.
		self.delayed_unit_activity_times = np.zeros((self.max_delay, self.num_units))
		self.delayed_unit_activity_spikes = np.zeros((self.max_delay, self.num_units))
		
		super(spiking_network, self).__init__()
		
	def step(self, input_I=0.0):
		# if input is scalar: assigned to all units
		# if input is array or list: assigned to individual units
		
		# update I from input
		self.units_I[:] = 0.0
		self.units_I += input_I
		
		delayed_unit_activity_times_flat = self.delayed_unit_activity_times.reshape((self.num_units * self.max_delay, 1)) 
		
		# update I from network with delayed connections
		self.units_I += self.W * alpha(t - delayed_unit_activity_times_flat)
		
		# update neural dynamics (move to separate function!)
		self.units_S[:, 0] = self.units_S[:, 0] + self.units_I * (1.0/self.IF_C) * self.dt
		
		# check if any fired
		spiked_units = np.nonzero(self.V_temp >= 1.0)[0]
		self.V[spiked_units] = 0.0
		
		self.delayed_unit_activity_spikes = np.roll(self.delayed_unit_activity, 1, axis=0)
		self.delayed_unit_activity_spikes[0, spiked_units] = 1
				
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

		filename = folder + '/clusters_sr_'+str(self.target_spectral_radius)+'_randspike_'+str(self.inject_random_spikes)+'_W_offset_'+str(self.W_offset)+prefix+'.png'
		fig.savefig(filename, dpi=100)


	def print_spike_raster(self, folder, fig, ax, prefix='', print_vert_lines_for_force=False, store_applied_force=None):

		ax.cla()

		ax.plot(self.store_input_spike_times, self.store_input_spike_units, 'k.')
		ax.plot(self.store_unit_spike_times, self.n_inputs+np.array(self.store_unit_spike_units), 'b.')


		if print_vert_lines_for_force:
			f_nnz = np.nonzero(store_applied_force)[0]
			for step in f_nnz:
				if store_applied_force[step]>0.0:
					ax.axvline(x=step, color='g')
				else:
					ax.axvline(x=step, color='k')

		ax.set_ylim([-1, self.n_inputs + self.n_units])

		filename = folder + '/spikes_sr_'+str(self.target_spectral_radius)+'_randspike_'+str(self.inject_random_spikes)+'_W_offset_'+str(self.W_offset)+prefix+'.png'
		fig.savefig(filename, dpi=100)


class spiking_network_input_stochastic(spiking_network):
#	we define a single stochastic spiking neuron and connect it to the network as input

	def __init__(self, num_units, spectral_radius, weight_offset):
	
		# define delayed connectivity matrix for stochastic neuron to network neurons
		
		
		
		super(spiking_network_readout_train_direct, self).__init__(num_units, spectral_radius, weight_offset)
		
	def step(self):
		
		# determine if stochastic neuron spiked
		
		# calculate input_array using alpha function and delays
		
		super(spiking_network_readout_train_direct, self).step(input=input_array)
	

class spiking_network_readout_feedback_train_direct(spiking_network):
	def __init__(self):
	
		super(spiking_network_readout_train_direct, self).__init__()
		
	def step(self):
		
		super(spiking_network_readout_train_direct, self).step()

class spiking_network_readout_feedback_train_explore(spiking_network):
	def __init__(self):

		super(spiking_network_readout_train_explore, self).__init__()

	def step(self):

		super(spiking_network_readout_train_explore, self).step()


if __name__ == '__main__':
	pass
	
	# test spiking_network with random input, measure criticality
	#	spiking_network_feedback_stochastic
	
	
	
	# test spiking_network_readout_train_direct, spiking_network_readout_train_explore on chaotic time series













