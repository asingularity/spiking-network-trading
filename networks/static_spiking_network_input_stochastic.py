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

class spiking_network_input_stochastic(spiking_network):
#    we define a single stochastic spiking neuron and connect it to the network as input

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



def old_demo():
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


if __name__ == '__main__':
    old_demo()



