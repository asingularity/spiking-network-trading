

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
np.set_printoptions(suppress=True)
from math import pi


from net.data_sources.data_source_file import data_source_file
from net.data_sources.data_source_sum_of_sines import data_source_sum_of_sines
from net.data_sources.data_source_random_walk import data_source_random_walk
from net.net_utils.set_results_folder import results_folder
from net.networks.parallel_encoder_network import parallel_encoder_network
from net.interfaces import trading_interface_historical

# for real data:

def init_net_real_data(num_units, initial_data, T):
	bandwidth = 0.1*(0.8/1024.0)
	
	net = parallel_encoder_network(num_units=num_units, input_weight=1.0, min_inter_weight=-0.01*2, 
									max_inter_weight=0.0, bandwidth=bandwidth, pulse_rate=2.0 * bandwidth, 
									max_deriv=0.001 * 0.07, data_0=initial_data,
									store_data_time=T)
	return [net, bandwidth]
	
def init_net_artificial_data(num_units, initial_data, T):
	bandwidth = (20.0/1024.0) * 100.0
	
	net = parallel_encoder_network(num_units=num_units, input_weight=1.0, min_inter_weight=-0.01*2, 
									max_inter_weight=0.0, bandwidth=bandwidth, pulse_rate=2.0 * bandwidth, 
									max_deriv=0.005, data_0=initial_data,
									store_data_time=T)
	return [net, bandwidth]
	
def init_data_source_artificial():
	start_time = 0
	
	data_index = 0
	
	amplitude_list = [1.0, 0.51, 0.12]
	period_list = [1501.0, 430.0, 715.0]
	phase_list = [pi/2.0, 1.1*pi/4.0, 0*pi]
	offset = 0.0
	data_source_0 = data_source_sum_of_sines(amplitude_list, period_list, phase_list, offset, num_points=23400*20)

	return [data_source_0, data_index]

def init_data_source_real():
	#data_index = 6
	#data_source_0 = data_source_file(['transfer/SPNET_SHARE/DATA/ABT_21_days', 'transfer/SPNET_SHARE/DATA/ESRX_21_days', 'transfer/SPNET_SHARE/DATA/HLF_21_days', 'transfer/SPNET_SHARE/DATA/HOLX_21_days',
	#	'transfer/SPNET_SHARE/DATA/JNJ_21_days', 'transfer/SPNET_SHARE/DATA/MRK_21_days', 'transfer/SPNET_SHARE/DATA/PFE_21_days'], skip_steps=start_time)
	
	data_index = 0
	data_source_0 = data_source_file(['transfer/SPNET_SHARE/DATA/SPY_20_days'], skip_steps=0*23400)
	
	return [data_source_0, data_index]

def init_data_source_random():
	data_index = 0
	data_source_0 = data_source_random_walk(num_points=23400*20)
	
	return [data_source_0, data_index]
	
def test_parallel_encoders(num_units=1):
	"""
	this function will test vectorized encoders on some data
	- show pulse sequence 
	- show sampled reconstruction (at switching points)
		plot with signal
	- show continuous reconstruction
		plot with signal
	- show simple prediction of signal
		plot with signal
	"""
	
	#T = 20000
	T = 5000
	prediction_scale = 100.0
	
	num_units = num_units
	
	data_source_0, data_index = init_data_source_artificial()
	#data_source_0, data_index = init_data_source_real()
	#data_source_0, data_index = init_data_source_random()
	
	initial_data = data_source_0.get_current_value(data_index)
	
	[net, bandwidth] = init_net_artificial_data(num_units, initial_data, T)
	#[net, bandwidth] = init_net_real_data(num_units, initial_data, T)
	
	for t in range(0, T):
		if t%23400 == 1:
			net.reset_encoders(data_source_0.get_current_value(data_index))
		
		[sum_z, x, z, data_spike_now, previous_desired_spike_was_buy] = net.step(data_source_0.get_current_value(data_index))
		
		data_source_0.step()
	
	add_data = None
	pf = None
	
	
	net.print_z_store_to_file(folder=results_folder, postfix=None)
	
	
	data_source_0.plot_data(folder=results_folder, data_row=data_index, start_time=0, end_time=T, additional_data=add_data, additional_v_lines=None, postfix=pf)
	
	#net.plot_pulse_sequence(folder=results_folder, unit=0, start_time=0, end_time=T, postfix=None)
	net.plot_sampled_reconstruction(folder=results_folder, unit=0, initial_data=initial_data, start_time=0, end_time=T, additional_data=data_source_0.get_past_values(data_index, steps=T, step_size=1, order=1), postfix=None)
	net.plot_continuous_reconstruction(folder=results_folder, unit=0, initial_data=initial_data, start_time=0, end_time=T, additional_data=data_source_0.get_past_values(data_index, steps=T, step_size=1, order=1), postfix=None)
	net.plot_continuous_reconstruction_from_sum(folder=results_folder, initial_data=initial_data, start_time=0, end_time=T, additional_data=data_source_0.get_past_values(data_index, steps=T, step_size=1, order=1), postfix=None)
	net.plot_prediction_from_sum(folder=results_folder, actual_data=data_source_0.get_past_values(data_index, steps=T, step_size=1, order=1), start_time=0, end_time=T, prediction_scale=prediction_scale, postfix=None)
	net.plot_prediction_from_unit(folder=results_folder, actual_data=data_source_0.get_past_values(data_index, steps=T, step_size=1, order=1), unit=0, start_time=0, end_time=T, prediction_scale=prediction_scale, postfix=None)
	


# ************ Main ************
if __name__ == "__main__":
	test_parallel_encoders(num_units=100)
	
	# 20
	#test_parallel_encoders(num_units=180 * 4)
	