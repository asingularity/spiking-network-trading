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
	def __init__(self, num_units, spectral_radius, weight_offset):
	
		# define weight matrix
	
		super(spiking_network, self).__init__()
		
	def step(self, input=0.0):
		# if input is scalar: assigned to all units
		# if input is array or list: assigned to individual units
		
		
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


class spiking_network_feedback_stochastic(spiking_network):
#	we define a single stochastic spiking input neuron and back-connect it to the network

	def __init__(self):
	
		super(spiking_network_readout_train_direct, self).__init__()
		
	def step(self):
		
		super(spiking_network_readout_train_direct, self).step()
	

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













