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

class spiking_network(network):
    '''
    reservoir_num_units, reservoir_reservoir_max_delay, reservoir_reservoir_spectral_radius, reservoir_reservoir_weight_offset
    '''
    def __init__(self, input_num_units, reservoir_num_units, reservoir_reservoir_max_delay, reservoir_reservoir_spectral_radius, reservoir_reservoir_weight_offset=-1.0):
        # define parameters
        self.input_num_units = input_num_units
        self.num_reservoir_units = reservoir_num_units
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
        self.W = 2.0 * np.random.random((self.num_reservoir_units, self.num_reservoir_units * self.max_delay)) + self.weight_offset

        # how is spectral radius defined for delayed matrix?
        # for now, independently set spectral radius of each delay value
        for delay in range(self.max_delay):
            #print 'delay: '+str(delay)
            w,v = np.linalg.eig(self.W[:, self.num_reservoir_units * delay : self.num_reservoir_units * (delay+1) ])
            #print np.amax(np.abs(w))
            self.W[:, self.num_reservoir_units * delay : self.num_reservoir_units * (delay+1) ] = self.W[:, self.num_reservoir_units * delay : self.num_reservoir_units * (delay+1) ] * 1.0/(np.amax(np.abs(w))*(1.0/self.spectral_radius))
            w,v = np.linalg.eig(self.W[:, self.num_reservoir_units * delay : self.num_reservoir_units * (delay+1) ])
            #print np.amax(np.abs(w))

        # input weights


        # unit input array and state variables
        self.units_I = np.zeros((self.num_reservoir_units, 1))
        self.units_S = np.zeros((self.num_unit_state_vars, self.num_reservoir_units))

        # unit delayed activity matrix, and reshaped array (flattened matrix)
        # can't have reshape of this activity array for now because we have to .roll it, which can't be done in place.
        self.delayed_unit_activity_times = -1000 * np.ones((self.max_delay, self.num_reservoir_units))
        self.delayed_unit_activity_spikes = np.zeros((self.max_delay, self.num_reservoir_units))
        self.delayed_reservoir_unit_activity_times_flat = self.delayed_unit_activity_times.reshape((self.num_reservoir_units * self.max_delay, 1))

        # storing activity
        self.record_spikes_begin = 0
        self.store_spike_times = []
        self.store_spike_units = []

        self.cluster_counts = []
        self.curr_cluster_count = 0

        super(spiking_network, self).__init__()

    def step(self, input_spiked):
        # if input is scalar: assigned to all units
        # if input is array or list: assigned to individual units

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

        ax.set_ylim([-1, self.num_reservoir_units])

        #filename = folder + '/spikes_sr_'+str(self.target_spectral_radius)+'_randspike_'+str(self.inject_random_spikes)+'_W_offset_'+str(self.W_offset)+prefix+'.png'
        filename = folder + '/spikes_' + prefix + '.png'
        fig.savefig(filename, dpi=100)
