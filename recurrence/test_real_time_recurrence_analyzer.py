import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
np.set_printoptions(suppress=True)
from bitstring import BitArray
from scipy.cluster.vq import kmeans2

from net.recurrence.real_time_recurrence_analyzer import real_time_recurrence_analyzer
from net.net_utils.set_results_folder import results_folder

from net.data_sources.sample_inits import init_data_source_artificial, init_data_source_real, init_data_source_random
from net.networks.sample_inits import init_net_real_data, init_net_artificial_data


def test_recurrence_analysis(num_units):
	T = 20000
	prediction_time = 512
	analysis_window = 4000
	
	# initialize data source
	
	#data_source_0, data_index, initial_data = init_data_source_artificial(offset=10.0)
	data_source_0, data_index, initial_data = init_data_source_real()
	#data_source_0, data_index, initial_data = init_data_source_random()
	
	# initialize encoder network
	
	net, bandwidth = init_net_artificial_data(num_units, initial_data, T)
	
	# initialize analyzer
	
	analyzer = real_time_recurrence_analyzer(max_time=T, state_vector_size=num_units)
	
	# run loop
	for t in range(0, T):
		if t%23400 == 1:
			net.reset_encoders(data_source_0.get_current_value(data_index))
		
		[sum_z, x, z, data_spike_now, previous_desired_spike_was_buy] = net.step(data_source_0.get_current_value(data_index))
		analyzer.step_data(state_vector=z, signal_data=data_source_0.get_current_value(data_index))
		predicted_change, stats = analyzer.do_signal_change_prediction(analysis_window, prediction_time, distance_threshold = 4.1)
		
		# here we compare with actual change vs. predicted change by cheating in the data
		actual_change_CHEATING = data_source_0.get_future_value(data_index, steps_ahead=prediction_time) / data_source_0.get_current_value(data_index)
		
		if stats > 0 and t > analysis_window and predicted_change > 1.0001:
			
			print 't: ' + str(t) + ', actual_change: ' + str(actual_change_CHEATING) +  ', predicted_change: ' + str(predicted_change) + ', stats: ' + str(stats)
			
		
		
		data_source_0.step()
		
		
	# print plots
	
	add_data = data_source_0.get_past_values(data_index, steps=T, step_size=1, order=1)
	net.plot_continuous_reconstruction_from_sum(folder=results_folder, initial_data=initial_data, start_time=0, end_time=T, additional_data=add_data, postfix=None)
	
	
	pass
	
if __name__ == '__main__':
	test_recurrence_analysis(num_units=100)
	
	
	
	
	
	

	
	