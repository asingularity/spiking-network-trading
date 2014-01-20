import numpy as np

from net.networks.ssn import SimpleSpikingNetwork as Network


class SimpleMappingNetwork(object):
    def __init__(self, params_dict):
        '''
            two networks, one is always a fixed number of steps behind other one
            receives multi-dimensional input, learns mapping to one-dimensional output (value, not binary)
            who does encoding?
            maybe this network only cares about binary inputs/outputs and dimensionality refers to binary dimensionality
            params:
                steps_behind
                input_store_time (max_time)
                binary_input_dimension (should input be binary? encoded already?)
                binary_output_dimension (should output be binary? encoded already?)
                <network_params>
        '''

        self._net_for_output = Network(network_params=params_dict['network_params'])
        self._net_for_learning = Network(network_params=params_dict['network_params'])

        self._t = 0
        self._steps_behind = params_dict['steps_behind']
        self._input_store_time = params_dict['input_store_time']
        self._binary_input_dimension = params_dict['binary_input_dimension']
        self._binary_output_dimension = params_dict['binary_output_dimension']
        self._units_per_signal = params_dict['units_per_signal']
        self._network_timesteps_per_input_timestep = params_dict['network_timesteps_per_input_timestep']
        self._output_folder = params_dict['output_folder']
            
        self._input_history = np.zeros((self._input_store_time, self._binary_input_dimension))
        
        self._input_off_probability = 0.0
        self._print_raster_per_input_timestep = 100
        
    def step(self, current_input, current_output):
        # stores current_input
        self._input_history[self._t, :] = current_input[:]

        # updates _net_for_output with current_input, gets predicted_future_output
        predicted_future_output = self._step_one_input(net=self._net_for_output, input_signals=current_input,
                                                       output_signals=None, postfix='_net_for_output')

        # trains _net_for_learning on past input, current_output
        self._step_one_input(net=self._net_for_learning, input_signals=self._input_history[self._t - self._steps_behind],
                             output_signals=current_output, postfix='_net_for_learning')

        # copy learned weights
        self._copy_learned_weights()

        # update time step
        self._t += 1
        if self._t % 10 == 0:
            print 'time: ' + str(self._t)

        return predicted_future_output

    def _copy_learned_weights(self):
        '''
        '''

        self._net_for_output.W = self._net_for_learning.W.copy()

    def _step_one_input(self, net, input_signals, output_signals, postfix=''):
        '''
            accepts binary input and (optional) output signals
            returns binary output signals

            needs functions:
                _get_binary_input_spike_unit_list
                _get_binary_output_spike_unit_list
                _decode_output_spikes
        '''
        all_actual_output_spikes = []

        input_I = self._get_binary_input_spike_unit_list(input_signals)
        if output_signals is not None:
            if input_I is not None:
                input_I.extend(self._get_binary_output_spike_unit_list(output_signals))
            else:
                input_I = self._get_binary_output_spike_unit_list(output_signals)

        for step in range(self._network_timesteps_per_input_timestep):

            force_spike_range = [self._binary_input_dimension * self._units_per_signal,
                                 self._binary_input_dimension * self._units_per_signal + self._binary_output_dimension * self._units_per_signal]

            force_spike_num = self._units_per_signal  # should always one signal be active for output?

            if output_signals is None:
                [spiked, recurrent_input] = net.step(input_I=input_I, force_spike_range=force_spike_range, force_spike_num=force_spike_num, enable_learn=False)
            else:
                [spiked, recurrent_input] = net.step(input_I=input_I, force_spike_range=force_spike_range, force_spike_num=force_spike_num, enable_learn=True)

            spiked = np.nonzero(spiked)[0]
            step_output_spikes = spiked[np.nonzero(np.logical_and(spiked >= self._binary_input_dimension * self._units_per_signal,
                                                                  spiked < self._binary_input_dimension * self._units_per_signal + self._units_per_signal * self._binary_output_dimension))]

            all_actual_output_spikes.extend(step_output_spikes)

        output_signals = self._decode_output_spikes(spike_unit_list=all_actual_output_spikes)

        #print 'net.t: ' + str(net.t)
        #print 'self._output_folder: ' + str(self._output_folder)
        if net.t % self._print_raster_per_input_timestep == 0 and self._output_folder is not None:
            #print 'printing raster for net: ' + str(postfix) + ' to folder: ' + self._output_folder
            net.make_raster_plot(outpath=self._output_folder, postfix='sequence_raster' + postfix)

        return output_signals

    def _decode_output_spikes(self, spike_unit_list):

        bins = ((np.array(spike_unit_list) - self._binary_input_dimension * self._units_per_signal) * (1.0 / (self._units_per_signal))).astype(int)

        count_spikes_per_bin = []
        for b in range(self._binary_output_dimension):
            count_spikes_per_bin.append(np.nonzero(bins == b)[0].shape[0])

        output_signals = np.zeros(self._binary_output_dimension)

        output_signals[np.argmax(count_spikes_per_bin)] = 1.0

        return output_signals

    def _get_binary_input_spike_unit_list(self, input_signals):
        return self._get_binary_unit_list(signals=input_signals, unit_offset=0)

    def _get_binary_output_spike_unit_list(self, output_signals):
        return self._get_binary_unit_list(signals=output_signals, unit_offset=self._binary_input_dimension * self._units_per_signal)

    def _get_binary_unit_list(self, signals, unit_offset):
        '''
            need to rewrite this!
        '''

        spike_unit_list = []
        for k in range(len(signals)):
            if signals[k] > 0.5:

                unit_range_start = unit_offset + k * self._units_per_signal
                unit_range_end = unit_range_start + self._units_per_signal

                units_fire = np.arange(unit_range_start, unit_range_end)

                indices_on = np.nonzero(np.random.random(len(units_fire)) > self._input_off_probability)[0]
                units_fire = units_fire[indices_on]

                spike_unit_list.extend(units_fire)

        return spike_unit_list