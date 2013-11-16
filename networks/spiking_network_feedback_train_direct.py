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
        1)    reservoir -> readout
                delay=0, learning

                parameters:
                    reservoir_readout_init_weight_scale
                    reservoir_readout_init_weight_offset
                    reservoir_readout_learning_rate

        2)    reservoir -> delayed readouts
                multiple delays, static (copied weights)

                parameters:
                    num_delayed_readouts
                    reservoir_delayed_readouts_delay_step

        3)    delayed readouts -> reservoir
                delay=0, static random weights

                parameters:
                    delayed_readouts_reservoir_weight_scale
                    delayed_readouts_reservoir_weight_offset

        4)    reservoir -> reservoir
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
        reservoir_num_units, reservoir_reservoir_max_delay, reservoir_reservoir_spectral_radius, reservoir_reservoir_weight_offset,
        record_spikes_begin=0):


        reservoir_reservoir_max_delay = max(reservoir_reservoir_max_delay, num_delayed_readouts * reservoir_delayed_readouts_delay_step)

        super(spiking_network_readout_feedback_train_direct, self).__init__(reservoir_num_units, reservoir_reservoir_max_delay, reservoir_reservoir_spectral_radius, reservoir_reservoir_weight_offset)

        self._init_learning_params(reservoir_readout_learning_rate)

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

        self._init_spike_storing(record_spikes_begin = record_spikes_begin)

        self._kick_start_network()

    def _init_learning_params(self, reservoir_readout_learning_rate):
        self.stdp_timescale = 10
        self.reservoir_readout_learning_rate = reservoir_readout_learning_rate

    def _init_readout_unit(self):
        # !!! initialize !!!
        # self.readout_v
        # self.readout_spike_history

        self.readout_v = 0.0

    def _init_spike_storing(self, record_spikes_begin=0):
        self.record_readout_spikes_begin = record_spikes_begin
        self.store_readout_spike_times = []
        self.store_readout_spike_units = []

        self.record_delayed_readout_spikes_begin = record_spikes_begin
        self.store_delayed_readout_spike_times = []
        self.store_delayed_readout_spike_units = []

        self.record_spikes_begin = record_spikes_begin

    def _init_delayed_readout_units(self, num_delayed_readouts):
        # !!! initialize !!!
        # self.delayed_readouts_v
        # self.delayed_readouts_activity_spikes
        # self.delayed_readouts_activity_times
        # self.delayed_readouts_activity_times_flat

        self.delayed_readouts_activity_times = -1000 * np.ones((1, self.num_delayed_readouts))
        self.delayed_readouts_activity_spikes = np.zeros((1, self.num_delayed_readouts))
        self.delayed_readouts_activity_times_flat = self.delayed_readouts_activity_times.reshape((self.num_delayed_readouts * 1, 1))


        self.delayed_readouts_v = np.zeros((1, num_delayed_readouts))

    def _init_reservoir_readout_connectivity(self, reservoir_readout_init_weight_scale, reservoir_readout_init_weight_offset):

        self.W_reservoir_readout = reservoir_readout_init_weight_scale * ( np.random.random((1,self.num_reservoir_units)) + reservoir_readout_init_weight_offset )

        #print 'WFAPSJGASG'
        #print self.W_reservoir_readout

    def _init_reservoir_delayed_readouts_connectivity(self, num_delayed_readouts, reservoir_delayed_readouts_delay_step):
        pass
        #cloned_readout_max_delay = cloned_readout_delay_step * num_cloned_readouts
        #self.cloned_readout_W = np.zeros((num_cloned_readouts,num_reservoir_units * cloned_readout_max_delay))


    def _init_delayed_readouts_reservoir_connectivity(self, delayed_readouts_reservoir_weight_scale, delayed_readouts_reservoir_weight_offset):

        self.W_delayed_readouts_reservoir = delayed_readouts_reservoir_weight_scale * ( np.random.random((self.num_reservoir_units, self.num_delayed_readouts * 1)) + delayed_readouts_reservoir_weight_offset )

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

        input_I_to_readout = np.dot(self.W_reservoir_readout, alpha(self.t - self.delayed_reservoir_unit_activity_times_flat[0:self.num_reservoir_units]))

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


        # W_reservoir_readout shape is (1, num_reservoir_units)
        W_reservoir_readout = self.W_reservoir_readout

        num_reservoir_units = self.num_reservoir_units
        num_delayed_readouts = self.num_delayed_readouts
        delay_step = self.reservoir_delayed_readouts_delay_step
        max_delay = delay_step * num_delayed_readouts

        W_temp = np.zeros((num_delayed_readouts, num_reservoir_units * max_delay))
        index_array = np.tile(np.arange(num_reservoir_units), (num_delayed_readouts, 1))
        add_to_indices = np.zeros((num_delayed_readouts, 1))
        add_to_indices[:,0] = np.arange(num_delayed_readouts)*num_reservoir_units*delay_step
        index_array = index_array+add_to_indices

        row_indices = np.zeros((num_delayed_readouts, 1))
        row_indices[:, 0] = np.arange(num_delayed_readouts)
        row_indices = np.tile(row_indices, (1, num_reservoir_units))

        W_temp[row_indices.astype(int), index_array.astype(int)] = np.tile(W_reservoir_readout, (num_delayed_readouts, 1))

        input_I_to_delayed_readouts = np.dot(W_temp, alpha(self.t - self.delayed_reservoir_unit_activity_times_flat[0:W_temp.shape[1]]))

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

        # !!! need delayed_readouts_activity_times_flat !!!

        input_I_to_reservoir = np.dot(self.W_delayed_readouts_reservoir, alpha(self.t - self.delayed_readouts_activity_times_flat))

        return input_I_to_reservoir


    def _step_readout_neuron(self, input_I):
        '''
        receives input current to readout neuron
        steps readout neuron dynamics, checks for and stores spike
        '''

        # !!! initialize !!!
        # self.readout_v
        # self.readout_spike_history

        # update readout neuron
        #print 'input to readout: '+str(input_I)

        temp = input_I * (1.0/self.IF_C) * self.dt
        self.readout_v = self.readout_v + temp
        V = self.readout_v
        input_spiked = (V >= 1.0)

        self.readout_spike_history = np.roll(self.readout_spike_history, 1)
        self.readout_spike_history[0] = int(input_spiked)

        # determine if readout neuron spiked
        if input_spiked:
            self.readout_v = 0.0
            #print self.t

            spike_neurons_step = 0
            spike_times_step = self.t

            if self.t > self.record_readout_spikes_begin:
                self.store_readout_spike_units.extend([spike_neurons_step])
                self.store_readout_spike_times.extend([spike_times_step])


    def _step_delayed_readouts(self, input_I):
        '''
        receives input current to delayed readout neurons
        steps readout neuron dynamics, checks for and stores spikes
        '''

        # !!! initialize !!!
        # self.delayed_readouts_v
        # self.delayed_readouts_activity_spikes
        # self.delayed_readouts_activity_times
        # self.delayed_readouts_activity_times_flat

        temp = input_I * (1.0/self.IF_C) * self.dt

        self.delayed_readouts_v[0, :] = self.delayed_readouts_v[0, :] + temp[:, 0]

        # check if any fired
        V = self.delayed_readouts_v[0, :].flatten()
        spiked_units = np.nonzero(V >= 1.0)[0]

        self.delayed_readouts_v[0, spiked_units] = 0.0

        self.delayed_readouts_activity_spikes = np.roll(self.delayed_readouts_activity_spikes, 1, axis=0)
        self.delayed_readouts_activity_spikes[0, :] = 0
        self.delayed_readouts_activity_spikes[0, spiked_units] = 1

        # delayed unit activity times store last time this synapse became 1 for activity spike, after a roll
        # this works, because postsynatic arrival time is what matters- after delay

        self.delayed_readouts_activity_times[np.nonzero(self.delayed_readouts_activity_spikes)] = self.t

        max_delay_from_delayed_readouts = 1
        delayed_readouts_activity_times_flat = self.delayed_readouts_activity_times.reshape((self.num_delayed_readouts * max_delay_from_delayed_readouts, 1))
        self.delayed_readouts_activity_times_flat = delayed_readouts_activity_times_flat

        if len(spiked_units) > 0:
            spike_neurons_step = spiked_units
            spike_times_step = np.ones(len(spiked_units))*self.t

            if self.t > self.record_delayed_readout_spikes_begin:
                self.store_delayed_readout_spike_units.extend(spike_neurons_step)
                self.store_delayed_readout_spike_times.extend(spike_times_step)

    # TODO: implement these functions
    # TODO
    #    how are we storing unit, presynaptic input activity for learning?
    #    unit: use readout_spike_history_steps

    def output_spike(self, steps_back=0):
        return bool(self.readout_spike_history[steps_back])

    def learn_desired_spike(self, steps_back=10):
        print 'learning desired spike at: '+str(self.t-steps_back)
        self._learn_spike_at_time(steps_back, sign=1.0)

    def learn_actual_spike(self, steps_back=10):
        print 'learning actual spike at: '+str(self.t-steps_back)
        self._learn_spike_at_time(steps_back, sign=-1.0)

    def _learn_spike_at_time(self, steps_back=10, sign=1.0):
        '''
        what should this function do?
        should apply STDP to reservoir_readout connections, for a real or hypothetical input spike at t-steps_back
        needs last active time for all synapses before (t-steps_back)
            reservoir_units_last_active_before_post_spike

        sign is [1.0, -1.0]
        '''

        post_spike_time = self.t - steps_back

        reservoir_units_last_active_before_post_spike = self.delayed_unit_activity_times[0, :]

        delta_W = sign * self.reservoir_readout_learning_rate * np.exp(-(post_spike_time - reservoir_units_last_active_before_post_spike)/self.stdp_timescale)

        #print 'delta_W'
        #print delta_W

        #print [np.amin(delta_W), np.amax(delta_W)]
        #print 'before: '+str(np.sum(self.W_reservoir_readout))
        self.W_reservoir_readout[:] += delta_W
        #print 'after: '+str(np.sum(self.W_reservoir_readout))

    def print_spike_raster(self, folder, fig, ax, prefix='', extra_data=None):
        # if extra data not none: extra spike train to plot

        # self.store_readout_spike_times = []
        # self.store_readout_spike_units = []

        # self.store_delayed_readout_spike_times = []
        # self.store_delayed_readout_spike_units = []


        ax.cla()

        ax.set_xlim([self.record_spikes_begin, self.t])

        ax.plot(self.store_spike_times, self.store_spike_units, 'k.')
        ax.plot(self.store_delayed_readout_spike_times, np.array(self.store_delayed_readout_spike_units) + self.num_reservoir_units, 'b.')
        ax.plot(self.store_readout_spike_times, np.array(self.store_readout_spike_units) + self.num_reservoir_units + self.num_delayed_readouts, 'r.')

        if extra_data is not None:
            ax.plot(np.array(extra_data), (0 + 1 + self.num_reservoir_units + self.num_delayed_readouts) * np.ones(len(extra_data)), 'g.')


        ax.set_ylim([-1, self.num_reservoir_units + self.num_delayed_readouts + 2])



        #filename = folder + '/spikes_sr_'+str(self.target_spectral_radius)+'_randspike_'+str(self.inject_random_spikes)+'_W_offset_'+str(self.W_offset)+prefix+'.png'
        filename = folder + '/spikes_' + prefix + '.png'
        fig.savefig(filename, dpi=100)


    # the learning functions call the same exponential STDP function but one with negative

