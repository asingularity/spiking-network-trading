import numpy as np
import commands
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import random
import math
from math import exp
from scipy.spatial import distance

from net.networks.network import alpha, network
from net.net_utils.set_results_folder import results_folder

class StaticSpikingNet(network):
    def __init__(self, parameters):
        self.num_input_units = parameters['num_inputs']
        self.num_reservoir_units = parameters['num_units']
        self.spectral_radius = parameters['spectral_radius']

        n_units = self.num_reservoir_units
        n_inputs = self.num_input_units
        target_spectral_radius = self.spectral_radius

        # I&F parameters
        self.IF_C = parameters['IF_C']

        #V = np.zeros(n_units)
        self.V = np.random.random(n_units)
        self.I = np.zeros(n_units)
        
        
        
        
        self.W = parameters['res_weight_scale'] * np.random.random((n_units, n_units)) + parameters['res_weight_offset']    
        w,v = np.linalg.eig(self.W)

        print np.amax(np.abs(w))
        self.W = self.W * 1.0/(np.amax(np.abs(w))*(1.0/target_spectral_radius))

        w,v = np.linalg.eig(self.W)
        print np.amax(np.abs(w))

        self.W_in = np.random.random((n_units, n_inputs))*parameters['input_weight_scale'] + parameters['input_weight_offset']  

        self.last_active_W_in = -2000*np.ones((n_units, n_inputs))
        self.last_active_W = -1000*np.ones((n_units, n_units))

        self.store_input_spike_times = []
        self.store_input_spike_units = []
        self.store_unit_spike_times = []
        self.store_unit_spike_units = []

        self.last_no_spike_ms = -1000

        self.dt = 1.0

        self.cluster_counts = []
        self.curr_cluster_count = 0

        self.ms = 0

    def step(self, input_spiked):
        ms = self.ms

        if len(input_spiked) > 0:
            spike_ineurons_step = input_spiked
            spike_itimes_step = np.ones(len(input_spiked))*ms

            self.store_input_spike_units.extend(spike_ineurons_step)
            self.store_input_spike_times.extend(spike_itimes_step)

        # update I from input
        self.I[:] = 0.0
        self.I[:] = np.sum(np.multiply(self.W_in, alpha(ms - self.last_active_W_in)), axis=1)

        # update I from lateral
        self.I[:] = self.I[:] + np.sum(np.multiply(self.W, alpha(ms - self.last_active_W)), axis=1)

        # update neural dynamics

        self.V[:] = self.V[:] + self.I * (1.0/self.IF_C) * self.dt

        # check if any fired

        spiked_units = np.nonzero(self.V>=1.0)[0]
        self.V[spiked_units] = 0.0

        self.curr_cluster_count += len(spiked_units)

        if len(spiked_units) > 0:
            spike_neurons_step = spiked_units
            spike_times_step = np.ones(len(spiked_units))*ms

            self.store_unit_spike_units.extend(spike_neurons_step)
            self.store_unit_spike_times.extend(spike_times_step)
        else:
            # if there have been no spikes for K steps, make a new bin to record incoming spikes

            spike_neurons_step = []

            self.cluster_counts.append(self.curr_cluster_count)
            self.curr_cluster_count = 0

        # do learning, if learning is on

        self.last_active_W_in[:, input_spiked] = ms
        self.last_active_W[:, spiked_units] = ms

        self.ms += 1

        return spike_neurons_step

    def plot_results(self, outpath, add_str=''):
        Fig = plt.figure(figsize=(20, 10))
        ax = Fig.add_subplot(1, 1, 1)

        n_inputs = self.num_input_units
        n_units = self.num_reservoir_units
        target_spectral_radius = self.spectral_radius

        ax.plot(self.store_input_spike_times, self.store_input_spike_units, 'k.')
        ax.plot(self.store_unit_spike_times, n_inputs+np.array(self.store_unit_spike_units), 'b.')
        ax.set_ylim([-1, n_inputs+n_units])

        Filename = outpath + '/1_spikes_sr_'+str(target_spectral_radius)+add_str+'.png'
        Fig.savefig(Filename, dpi=100)

        t = np.arange(0,50.0,0.01)

        #ax.cla()
        #ax.plot(t, alpha(t))
        #Filename = outpath + '/1_alpha.png'
        #Fig.savefig(Filename, dpi=100)


        ax.cla()

        ax.set_xscale('log')
        ax.set_yscale('log')

        colors=['b', 'g', 'r']

        cluster_counts = np.array(self.cluster_counts)
        cluster_counts = cluster_counts[np.nonzero(cluster_counts>0)]

        # now we bin cluster_counts and find probability of each bin
        if len(cluster_counts) > 0:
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

            ax.plot(cluster_count_bins, p_cluster_count_bins, colors[0]+'.')

            ax.set_xlim([1e-2, 1e2])

            Filename = outpath + '/1_clusters_'+str(target_spectral_radius)+add_str+'.png'
            Fig.savefig(Filename, dpi=100)


if __name__ == '__main__':

    folder = results_folder

    for add_spike in [True, False]:

        rseed = 8
        np.random.seed(rseed)
        random.seed(rseed)

        steps = 6000
        input_firing_rate_hz = 10

        parameters = {
            'num_inputs': 15,
            'num_units': 100,
            'spectral_radius': 2.0
        }

        net = StaticSpikingNet(parameters)

        for step in range(steps):
            prob_fires = input_firing_rate_hz/1000.0
            rand_array = np.random.random(parameters['num_inputs'])

            if step == 3000:
                if add_spike:
                    rand_array[14] = 0.0
                else:
                    rand_array[14] = 1.0

            input_spiked = np.nonzero(rand_array < prob_fires)[0]

            net.step(input_spiked)

        net.plot_results(folder, add_str='_add_spike_' + str(add_spike))