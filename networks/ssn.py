import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

import numpy as np
from scipy.io import savemat
from scipy.io import loadmat
from scipy.sparse import lil_matrix
from scipy.sparse import coo_matrix
from scipy.sparse import find

import logging
import os
import errno


def mkdir_p(path):
    try:
        os.makedirs(path)
    except OSError as exc:
        if exc.errno == errno.EEXIST and os.path.isdir(path):
            pass
        else:
            raise


class SimpleSpikingNetwork(object):
    def __init__(self, network_params):
        '''
        network_params['recompute_connectivity'] = True

        network_params['num_units'] = 1024
        network_params['num_input_units'] = 512 # for display in different color
        network_params['active_proportion_per_step'] = 0.1
        network_params['unit_threshold'] = 0.5
        network_params['active_proportion_fixed'] = False # if False, it acts as a max and threshold is as set above

        <<NOT IMPLEMENTED>> network_params['allow_self_connection'] = False <<NOT IMPLEMENTED>>

        network_params['connection_proportion'] = 0.05
        network_params['connection_max_delay'] = 1
        network_params['learning_rate'] = 0.01
        network_params['learning_pre_decay'] = 0.0

        network_params['initial_weights_randomized'] = True
        network_params['initial_weights'] = 0.4

        <<NOT USED>> network_params['initial_state_randomized'] = True <<NOT USED>>
        <<NOT USED>> network_params['initial_state'] = 0.5 <<NOT USED>>
        '''
        recompute_connectivity = network_params['recompute_connectivity']

        self._num_units = network_params['num_units']
        self._num_input_units = network_params['num_input_units']

        self._active_proportion_per_step = network_params['active_proportion_per_step']
        self._unit_threshold = network_params['unit_threshold']
        self._active_proportion_fixed = network_params['active_proportion_fixed']
        self._allow_self_connection = network_params['allow_self_connection']
        self._connection_proportion = network_params['connection_proportion']
        self._connection_max_delay = network_params['connection_max_delay']
        self._learning_rate = network_params['learning_rate']
        self._learning_pre_decay = network_params['learning_pre_decay']
        self._initial_weights_randomized = network_params['initial_weights_randomized']
        self._initial_weights = network_params['initial_weights']
        self._initial_state_randomized = network_params['initial_state_randomized']
        self._initial_state = network_params['initial_state']

        self._include_negative_no_post_spike = False

        self.t = 0

        self._learning_enabled = False

        logging.info('initializing connectivity matrix...')

        if recompute_connectivity:
            m1 = lil_matrix((self._num_units * self._connection_max_delay, self._num_units))

            num_connections = int(self._num_units * self._connection_max_delay * self._num_units * self._connection_proportion)
            logging.info('num_connections: ' + str(num_connections))

            n_pre = np.random.randint(0, self._num_units * self._connection_max_delay, num_connections)
            n_post = np.random.randint(0, self._num_units, num_connections)

            if self._initial_weights_randomized:
                sometmp = np.random.random(num_connections) * self._initial_weights
                m1[n_pre, n_post] = sometmp[:]
            else:
                m1[n_pre, n_post] = np.ones(num_connections) * self._initial_weights

            m1 = m1.tocsr()
            savemat('connect_m1.mat', {'m1': m1})
            logging.info('connectivity defined.')
        else:
            logging.info('loading connectivity...')
            m_d1 = loadmat('connect_m1.mat')
            m1 = m_d1['m1']
            logging.info('connectivity loaded.')

        self.spike_history = np.zeros((self._connection_max_delay, self._num_units))
        self._pre_activity_trace = np.zeros(self._connection_max_delay * self._num_units)

        self.store_input_spike_times = []
        self.store_input_spike_units = []

        self.store_unit_spike_times = []
        self.store_unit_spike_units = []

        self.W = m1

        self.last_spiked = np.zeros(self._num_units)
        self.previous_spiked = np.zeros(self._num_units)

    def enable_learning(self):
        self._learning_enabled = True

    def disable_learning(self):
        self._learning_enabled = False

    def step(self, input_I, force_spike_range=None, force_spike_num=None, enable_learn=False):
        '''
            input_I: indices of neurons that are made to fire
            return: all that spiked, and recurrent input to spiked neurons

            force_spike_range (min, max) - unit indices
            force_spike_num - how many in that range should be guaranteed to fire
        '''
        V = np.zeros(self._num_units)
        V[input_I] = 9e9

        spike_history_flattened = self.spike_history.flatten()
        recurrent_input = spike_history_flattened * self.W

        self._pre_activity_trace = self._learning_pre_decay * self._pre_activity_trace + spike_history_flattened
        self._pre_activity_trace[np.nonzero(self._pre_activity_trace > 1.0)] = 1.0

        V[:] += recurrent_input[:]

        if force_spike_range is not None:
            sorted_force_indices = np.argsort(V[force_spike_range[0]:force_spike_range[1]])[::-1]
            V[force_spike_range[0]:force_spike_range[1]][sorted_force_indices[0:force_spike_num]] = 9e9

            # not clear if we should use this. if we do, we need to enforce it for output too:
            # V[force_spike_range[0]:force_spike_range[1]][sorted_force_indices[force_spike_num::]] = 0.0

        self.previous_spiked[:] = self.last_spiked[:]
        self.last_spiked = np.zeros(self._num_units)

        sorted_V_indices = np.argsort(V)[::-1]

        self.last_spiked[sorted_V_indices[0:self._active_proportion_per_step * self._num_units]] = 1.0

        if not self._active_proportion_fixed:
            self.last_spiked[np.nonzero(V < self._unit_threshold)] = 0.0

        if self._learning_rate > 0.0 and enable_learn:
            self.learn(self.last_spiked.copy(), self._pre_activity_trace)

        self.spike_history = np.roll(self.spike_history, 1, axis=0)
        self.spike_history[0, :] = self.last_spiked[:]

        spike_ineurons_step = np.nonzero(self.last_spiked[0:self._num_input_units])[0]
        spike_itimes_step = np.ones(len(spike_ineurons_step)) * self.t

        self.store_input_spike_times.extend(spike_itimes_step)
        self.store_input_spike_units.extend(spike_ineurons_step)

        spike_neurons_step = np.nonzero(self.last_spiked[self._num_input_units::])[0]
        spike_times_step = np.ones(len(spike_neurons_step)) * self.t

        self.store_unit_spike_times.extend(spike_times_step)
        self.store_unit_spike_units.extend(spike_neurons_step)

        self.t += 1

        return self.last_spiked, recurrent_input

    def reset_activity(self):
        '''
        resets between input sequences (initializes units to random or set initial values)
        '''
        self.spike_history = np.zeros((self._connection_max_delay, self._num_units))
        self._pre_activity_trace = np.zeros(self._connection_max_delay * self._num_units)

        self.last_spiked = np.zeros(self._num_units)
        self.previous_spiked = np.zeros(self._num_units)

    def learn(self, was_last_active, previous_delayed_active_trace):
        num_units = self._num_units

        W_dense_arrays = find(self.W)

        delayed_pre_unit_list = W_dense_arrays[0]
        post_unit_list = W_dense_arrays[1]
        weights = W_dense_arrays[2]

        dw = self._learning_rate * np.multiply(was_last_active[post_unit_list], (previous_delayed_active_trace[delayed_pre_unit_list] - weights))

        was_not_last_active = was_last_active.copy()
        was_not_last_active[np.nonzero(was_last_active == 0.0)] = 1.0
        was_not_last_active[np.nonzero(was_last_active == 1.0)] = 0.0

        weights = weights + dw

        if self._include_negative_no_post_spike:
            dw_2 = self._learning_rate * np.multiply(np.multiply(was_not_last_active[post_unit_list], previous_delayed_active_trace[delayed_pre_unit_list]), (- weights))
            weights = weights + dw_2

        self.W = coo_matrix((weights, (delayed_pre_unit_list, post_unit_list)), shape=(num_units * self._connection_max_delay, num_units))

    def make_raster_plot(self, outpath, postfix):
        mkdir_p(outpath)

        fig = plt.figure(figsize=(20, 10))
        ax = fig.add_subplot(1, 1, 1)

        ax.plot(self.store_input_spike_times, self.store_input_spike_units, 'k.')
        ax.plot(self.store_unit_spike_times, self._num_input_units + np.array(self.store_unit_spike_units), 'b.')
        ax.set_ylim([-1, self._num_units])

        Filename = outpath + '/raster_t_' + str(self.t) + '_' + postfix + '.png'
        fig.savefig(Filename, dpi=100)
        plt.close()

        fig = plt.figure(figsize=(10, 10))
        ax = fig.add_subplot(1, 1, 1)

        ax.plot(self.store_input_spike_times, self.store_input_spike_units, 'k.')
        ax.set_ylim([-1, self._num_input_units + 1])

        Filename = outpath + '/raster_input_only_t_' + str(self.t) + '_' + postfix + '.png'
        fig.savefig(Filename, dpi=100)
        plt.close()

        self.store_input_spike_times = []
        self.store_input_spike_units = []

        self.store_unit_spike_times = []
        self.store_unit_spike_units = []
