
import numpy as np

from net.traders.trader import Trader
from net.networks.ssn import SimpleSpikingNetwork as Network
outpath = './plots/'


class SSNTrader(Trader):
    def __init__(self, params_dict):
        '''
            params['input_dimension'] = input_dimension
            params['output_dimension'] = output_dimension

            params['units_per_input_signal'] = 20
            params['units_per_output_signal'] = 20
            params['network_timesteps_per_input_timestep'] = 10

            params['print_raster_per_input_timestep'] = print_raster_per_input_timestep

            Need a weight copy implementation for the network!
            
            ********************************************************************************************************
                
            this algorithm is based on building an association between input and output

            input:
                (K * nd) -dimensional binary vector in each timestep
                    K: input_vector dimensionality
                    nd: number of delayed versions of input_vector to concatenate as total input
                each binary input is encoded with two input spike blocks, upper or lower

            output:
                2-dimensional trading signal: 
                    buy [0, 1]
                    sell [0, 1]

            input_output_time_delay
                how many timesteps are needed to evaluate what the trading signal should have been
                what if this changes over time?
                    this just needs to be the max value

            this class needs to implement a variable time delay between the two network copies

            network for output
                t = tau -> produces output action to take: buy/short_sell(/nothing/close)
                    an action counts as buy, shortsell, or close, based on which previous action can be evaluated
                t = tau_prev_1 -> last time an action was produced
                t = tau_prev_2 -> time before that
                ...

            network for learning
                at t = tau, this network:
                    knows that previous action must be evaluated now.
                    runs from t = (tau_prev_1 - 1) to t = (tau - 1)
                        these are in input_time_step units. there can be multiple network_time_steps per input_time_step
                    forces correct associated action at (t = tau_prev_1) so network learns this association
                    then, updated weights copied to network_for_output

            how should binary input and output signals be encoded in network?
                binary inputs
                    two blocks of neurons encode each binary input. 1: upper block fires, 0: lower block fires
                action output
                    single binary output. buy: upper block fires, short_sell: lower block fires
                    output block continues to fire until next action, such that it continues to encode the last action
                    there is no encoding for no action
            
            << maybe data_store should be a matrix of length max_time, so we don't have to roll, >>
            <<    and don't have to worry about not storing enough data >>
            << also since we need to use this to get delayed values for input to network >>
            << net could be only 1 time step per input time step so there is more going on in network. >>
            
        '''
        
        self._learning_enabled = params_dict['learning_enabled']
        
        self._action_threshold = params_dict['action_threshold']
        self._data_source = params_dict['data_source']
        self._trading_index = params_dict['trading_index']
        
        if 'input_store_time' in params_dict:
            self._input_store_time = params_dict['input_store_time']
        else:
            self._input_store_time = 23400 * 20
            

        self._last_reset_t = 0
        self._last_action = None
         

        # how many dimensional is the binary input signal?
        self._binary_input_dimension = params_dict['analysis_data_dimension']
        # how many dimensional is the binary output signal?
        self._binary_output_dimension = 1
        
        self._units_per_half_signal = params_dict['units_per_half_signal']
        
        self._network_timesteps_per_input_timestep = params_dict['network_timesteps_per_input_timestep']
        self._print_raster_per_input_timestep = params_dict['print_raster_per_input_timestep']

        self._init_data_storage()

        self._network_params = self._get_network_parameters(self._binary_input_dimension, self._binary_output_dimension, self._units_per_half_signal)

        self._net_for_output = Network(network_params=self._network_params)
        self._net_for_learning = Network(network_params=self._network_params)

        self._input_off_probability = 0.5

        self._prev_input_I = None

        self._input_t = 0
        self._learning_t = 0

        self._last_event_t = 0

    def _init_data_storage(self):
        self._data_store = np.zeros((self._input_store_time, self._binary_input_dimension))

        self._last_norm_sum_z = None
        self._norm_sum_z = None
        
    def _get_network_parameters(self, binary_input_dimension, binary_output_dimension, units_per_half_signal):

        network_params = {}

        network_params['recompute_connectivity'] = True

        network_params['num_units'] = 1024
        network_params['num_input_units'] = binary_input_dimension * units_per_half_signal * 2 + binary_output_dimension * units_per_half_signal * 2  # for display in different color
        network_params['active_proportion_per_step'] = 0.05
        network_params['unit_threshold'] = 0.5
        network_params['active_proportion_fixed'] = True  # if False, it acts as a max and threshold is as set above

        network_params['allow_self_connection'] = False  # NEED TO IMPLEMENT THIS!

        network_params['connection_proportion'] = 0.05
        network_params['connection_max_delay'] = 5
        network_params['learning_rate'] = 0.005 * 0.25
        network_params['learning_pre_decay'] = 0.0  # 0.65 stable, 0.75 unstable

        network_params['initial_weights_randomized'] = True
        network_params['initial_weights'] = 0.4

        network_params['initial_state_randomized'] = True
        network_params['initial_state'] = 0.5

        return network_params

    def step(self, analysis_data, holding_time):
        '''
        
        step net_for_output
        if there is an event on this step (zero crossing)
            get current action from net_for_output and action_threshold
                if above action_threshold than do close & buy / short_sell
                otherwise do close only
            evaluate last_desired_action
            set this action as output for net_for_learning
            step net_for_learning up to input_t - 1
        
            
        << maybe data_store should be a matrix of length max_time, so we don't have to roll, >>
        <<    and don't have to worry about not storing enough data >>
        << also since we need to use this to get delayed values for input to network >>
        << net could be only 1 time step per input time step so there is more going on in network. >>
        
        we'll need to handle having enough data for all delayed inputs. until then, network doesn't run, no action
        
        also: we can place the action before or after the switching point, to try to force the system to anticipate the switching point.
        first, place it after.
        
        '''
    
        event = self._step_data_store(analysis_data)
        
        action = None
        
        [desired_action, confidence] = self._step_net_for_output()
                        
        if self._input_t % 23400 == 23395:
            action = 'close'

        do_not_trade = True

        if self._input_t % 23400 > 300 and self._input_t % 23400 < 23380:
            do_not_trade = False
        
        if event is not None:
            #print 'action: ' + str(desired_action)
            if not do_not_trade and desired_action is not None and confidence > self._action_threshold:
                action = desired_action
                #print 'DOING IT'
            last_optimal_action = self._get_last_optimal_action()
            
            #print 'aaa######'
            if self._learning_enabled:
                self._step_net_for_learning_to_last_timestep(last_optimal_action)
                self._copy_learned_weights()
            
            self._last_event_t = self._input_t
             
        self._input_t += 1
        
        if self._input_t % 100 == 0:
            print 'step: ' + str(self._input_t)
        
        return action
        
    def _step_data_store(self, analysis_data):
        #self._data_store = np.roll(self._data_store, 1, axis=0)

        a_data = analysis_data.copy()
        a_data[np.nonzero(a_data < 0)] = 0.0
        a_data[np.nonzero(a_data > 0)] = 1.0
        
        self._data_store[self._input_t, :] = a_data[:]

        sum_z = np.sum(analysis_data)
        #print 'analysis_data: ' + str(analysis_data)
        
        self._last_norm_sum_z = self._norm_sum_z
        self._norm_sum_z = sum_z * (1.0 / self._binary_input_dimension)
        if self._last_norm_sum_z is None:
            self._last_norm_sum_z = self._norm_sum_z
        
        #print 'sum_z: ' + str(sum_z) + ', norm_sum_z: ' + str(self._norm_sum_z) + " last: " + str(self._last_norm_sum_z)
        
        event = None
        
        if self._norm_sum_z > 0 and self._last_norm_sum_z <= 0:
            event = 1
        if self._norm_sum_z < 0 and self._last_norm_sum_z >= 0:
            event = -1
        
        return event
    
    def _step_net_for_output(self):
        '''
        '''
        
        desired_action = None
        confidence = 0.0
        
        output_signals, output_values = self._step_one_input(self._net_for_output, input_signals=self._data_store[self._input_t, :], output_signals=None)
        
        # get desired_action from binary output_signals
        if output_signals[0] == 1.0:
            desired_action = 'buy'
            confidence = output_values[0]
        else: 
            desired_action = 'short_sell'
            confidence = output_values[0]
            
        return [desired_action, confidence]
        
    def _step_net_for_learning_to_last_timestep(self, last_optimal_action):
        ''' 
            encode last_optimal_action to output_signals
        ''' 
        
        last_optimal_output_signals = np.zeros(1)
        
        if last_optimal_action == 'buy':
            last_optimal_output_signals[0] = 1.0
        else:
            last_optimal_output_signals[0] = 0.0
            
        while self._learning_t < self._input_t - 1:
            # stops when self._learning_t == self_input_t - 1
            #           and does not step for that time
            
            if self._learning_t % 100 == 0:
                print 'learning_t: ' + str(self._learning_t) + '_of_' + str(self._input_t)
                
            _, _ = self._step_one_input(self._net_for_learning, input_signals=self._data_store[self._learning_t, :], output_signals=last_optimal_output_signals)
            
            self._learning_t += 1
            
    def _step_one_input(self, net, input_signals, output_signals):
        ''' 
            accepts binary input and (optional) output signals
            returns binary output signals, and output values (between [0.0, 1.0])
        ''' 
        all_actual_output_spikes = []
        
        input_I = self._get_binary_input_spike_unit_list(input_signals)
        if output_signals is not None:
            if input_I is not None:
                input_I.extend(self._get_binary_output_spike_unit_list(output_signals))
            else:
                input_I = self._get_binary_output_spike_unit_list(output_signals)
        
        for step in range(self._network_timesteps_per_input_timestep):
            
            if output_signals is None:
                force_spike_range = [self._binary_input_dimension * self._units_per_half_signal * 2,
                                     self._binary_input_dimension * self._units_per_half_signal * 2 + self._binary_output_dimension * self._units_per_half_signal * 2]
                force_spike_num = self._units_per_half_signal
                #print 'force_spike_range: ' + str(force_spike_range)
                #print 'force_spike_num: ' + str(force_spike_num)
                
                [spiked, recurrent_input] = net.step(input_I=input_I, force_spike_range=force_spike_range, force_spike_num=force_spike_num, enable_learn=False)
            else:
                [spiked, recurrent_input] = net.step(input_I=input_I, enable_learn=True)
                
            spiked = np.nonzero(spiked)[0]
            step_output_spikes = spiked[np.nonzero(np.logical_and(spiked >= self._binary_input_dimension * self._units_per_half_signal * 2,
                                                                  spiked < self._binary_input_dimension * self._units_per_half_signal * 2 + self._units_per_half_signal * self._binary_output_dimension * 2))]

            all_actual_output_spikes.extend(step_output_spikes)

        # output_signals
        # output_values
        output_signals, output_values = self._decode_output_spikes(spike_unit_list=all_actual_output_spikes)
        #output_signals = np.zeros(self._output_dimension)
        
        # << CHANGE THIS >>
        # output_signals[np.argmax(output_binned_spikes)] = 1.0
        
        # argmax per pair of signals
        
        if self._input_t % self._print_raster_per_input_timestep == 0:
            self.make_raster_plot(outpath=outpath, postfix='sequence_raster')

        return output_signals, output_values
        
    def _get_last_optimal_action(self):
        '''
            this should be based on self._data_source and last event time
        '''
        
        ratio = self._data_source.get_current_value(self._trading_index) / self._data_source.get_past_value(data_row=self._trading_index, steps_back=self._input_t - self._last_event_t)
        
        if ratio > 1.0:
            last_optimal_action = 'buy'
        else:
            last_optimal_action = 'sell'
        
        return last_optimal_action
            
    def _copy_learned_weights(self):
        '''
        '''
        
        self._net_for_output.W = self._net_for_learning.W.copy()
        
    def _decode_output_spikes(self, spike_unit_list):
        bins = ((np.array(spike_unit_list) - self._binary_input_dimension * self._units_per_half_signal * 2) * (1.0 /(self._units_per_half_signal * 2))).astype(int)
        count_spikes_per_bin = []
        for b in range(self._binary_output_dimension * 2):
            count_spikes_per_bin.append(np.nonzero(bins == b)[0].shape[0])
        
        # now every 2 bins we need to store winner, and normalized ratio of spike counts (as confidence)
        output_signals = np.zeros(self._binary_output_dimension)
        output_values = np.zeros(self._binary_output_dimension)
        output_index = 0
        
        for b in range(0, self._binary_output_dimension * 2, 2):
            
            if count_spikes_per_bin[b] > count_spikes_per_bin[b + 1]:
                output_signals[output_index] = 1.0
            
            output_values[output_index] = 1.0
            output_index += 1
        #return np.array(count_spikes_per_bin)

        return output_signals, output_values
        
    def _get_binary_input_spike_unit_list(self, input_signals):
        return self._get_binary_unit_list(signals=input_signals, unit_offset=0)
        
    def _get_binary_output_spike_unit_list(self, output_signals):
        #print '<<< OUTPUT >>>'
        return self._get_binary_unit_list(signals=output_signals, unit_offset=self._binary_input_dimension * self._units_per_half_signal * 2)
        
    def _get_binary_unit_list(self, signals, unit_offset):
        
        spike_unit_list = []
        for k in range(len(signals)):
            if signals[k] > 0.5:
                p_index = k * 2
            else:
                p_index = (k * 2) + 1
                
            unit_range_start = unit_offset + p_index * self._units_per_half_signal
            unit_range_end = unit_range_start + self._units_per_half_signal
            #print 'signals: ' + str(signals) + ' start: ' + str(unit_range_start) + ' end: ' + str(unit_range_end)
            units_fire = np.arange(unit_range_start, unit_range_end)
            #print 'offset: ' + str(unit_offset)
            #print 'input off probability: ' + str(self._input_off_probability)
            indices_on = np.nonzero(np.random.random(len(units_fire)) > self._input_off_probability)[0]
            units_fire = units_fire[indices_on]

            spike_unit_list.extend(units_fire)
                
        return spike_unit_list
        
    def reset(self):
        self._last_reset_t = self._input_t
        # this is disabled beacause it screws up learning for last element in sequence
        if False:
            self._prev_input_I = None
            self._net_for_learning.reset_activity()
            self._net_for_output.reset_activity()

    def make_raster_plot(self, outpath, postfix=''):
        self._net_for_output.make_raster_plot(outpath=outpath, postfix=postfix + '_actual_output')
        self._net_for_learning.make_raster_plot(outpath=outpath, postfix=postfix + '_desired_output')


    def OLD_STEP(self):

          input_I_current = self._get_input_spike_unit_list(input_signals)
          input_I_past = self._prev_input_I  # may be None

          if desired_previous_output_signals is not None and input_I_past is not None:
              input_I_past.extend(self._get_output_spike_unit_list(desired_previous_output_signals))

          all_actual_output_spikes = []
          for step in range(self._network_timesteps_per_input_timestep):
              force_spike_range = [self._input_dimension * self._units_per_input_signal,
                                   self._input_dimension * self._units_per_input_signal + self._output_dimension * self._units_per_output_signal]
              force_spike_num = self._units_per_output_signal
              [spiked, recurrent_input] = self._net_for_output.step(input_I=input_I_current, force_spike_range=force_spike_range, force_spike_num=force_spike_num, enable_learn=False)

              spiked = np.nonzero(spiked)[0]
              step_output_spikes = spiked[np.nonzero(np.logical_and(spiked >= self._input_dimension * self._units_per_input_signal,
                                                                    spiked < self._input_dimension * self._units_per_input_signal + self._units_per_output_signal * self._output_dimension))]

              all_actual_output_spikes.extend(step_output_spikes)

              if desired_previous_output_signals is not None and input_I_past is not None:
                  [spiked, recurrent_input] = self._net_for_learning.step(input_I=input_I_past, enable_learn=True)

                  # copy weights
                  self._net_for_output.W = self._net_for_learning.W.copy()

          self._prev_input_I = input_I_current

          output_binned_spikes = self._get_output_binned_spikes(all_actual_output_spikes)
          output_signals = np.zeros(self._output_dimension)
          output_signals[np.argmax(output_binned_spikes)] = 1.0

          if self._input_t % self._print_raster_per_input_timestep == 0:
              self.make_raster_plot(outpath=outpath, postfix='sequence_raster')

          self._input_t += 1

          return output_signals
