

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
from math import pi


from net.data_sources.data_source_file import data_source_file
from net.net_utils.set_results_folder import results_folder
from net.networks.parallel_encoder_network import parallel_encoder_network
from net.interfaces import trading_interface_historical

def init_data_source():
	start_time = 0
	
	#data_index = 6
	#data_source_0 = data_source_file(['transfer/SPNET_SHARE/DATA/ABT_21_days', 'transfer/SPNET_SHARE/DATA/ESRX_21_days', 'transfer/SPNET_SHARE/DATA/HLF_21_days', 'transfer/SPNET_SHARE/DATA/HOLX_21_days',
	#	'transfer/SPNET_SHARE/DATA/JNJ_21_days', 'transfer/SPNET_SHARE/DATA/MRK_21_days', 'transfer/SPNET_SHARE/DATA/PFE_21_days'], skip_steps=start_time)
	
	data_index = 0
	#data_source_0 = data_source_file(['transfer/SPNET_SHARE/DATA/testing_data/MackeyGlass_t17.txt'], skip_steps=start_time)
	data_source_0 = data_source_file(['transfer/SPNET_SHARE/DATA/SPY_20_days'], skip_steps=0*23400)
	
	#amplitude_list = [1.0, 0.01, 0.02]
	#period_list = [1501.0, 43.0, 71.0]
	#phase_list = [pi/2.0, 1.1*pi/4.0, 0*pi]
	#offset = 100.0
	#data_source_0 = data_source_sum_of_sines(amplitude_list, period_list, phase_list, offset, num_points=T)

	return [data_source_0, data_index]


def test_single_encoder():
	"""
	this function will test a single encoder on some data
	- show pulse sequence 
	- show sampled reconstruction (at switching points)
		plot with signal
	- show continuous reconstruction
		plot with signal
	- show simple prediction of signal
		plot with signal
	"""
	
	T = 10000
	num_units = 1
	
	data_source_0, data_index = init_data_source()
	initial_data = data_source_0.get_current_value(data_index)
	
	net = parallel_encoder_network(num_units=num_units, input_weight=1.0, min_inter_weight=-0.01*2, 
									max_inter_weight=0.0, bandwidth=0.1*8.0/1024.0, pulse_rate=0.1*8.0/512.0, 
									max_deriv=0.002*0.2, data_0=initial_data,
									store_data_time=T)
	
	for t in range(0, T):
		if t%23400 == 1:
			net.reset_encoders(data_source_0.get_current_value(data_index))
		
		[sum_z, x, z, data_spike_now, previous_desired_spike_was_buy] = net.step(data_source_0.get_current_value(data_index))
		
		data_source_0.step()
	
	#add_data = net.get_x_store()
	#pf = '_with_xstore_'
	add_data = None
	pf = None
	
	data_source_0.plot_data(folder=results_folder, data_row=data_index, start_time=0, end_time=T, additional_data=add_data, additional_v_lines=None, postfix=pf)
	
	net.plot_pulse_sequence(folder=results_folder, unit=0, start_time=0, end_time=T, postfix=None)
	net.plot_sampled_reconstruction(folder=results_folder, unit=0, initial_data=initial_data, start_time=0, end_time=T, additional_data=data_source_0.get_past_values(data_index, steps=T, step_size=1, order=1), postfix=None)
	net.plot_continuous_reconstruction(folder=results_folder, unit=0, initial_data=initial_data, start_time=0, end_time=T, additional_data=data_source_0.get_past_values(data_index, steps=T, step_size=1, order=1), postfix=None)
	
def test_parallel_encoders():
	
	T = 1000 #5 * 23400
	num_units = 280
	plot_spike_lines = False
	
	data_source_0, data_index = init_data_source()
	
	net = parallel_encoder_network(num_units=num_units, input_weight=1.0, min_inter_weight=-0.01*2, 
									max_inter_weight=0.0, bandwidth=0.1*8.0/1024.0, pulse_rate=0.1*8.0/512.0, 
									max_deriv=0.002*0.2, data_0=data_source_0.get_current_value(data_index),
									store_data=True)
	
	x_store = np.zeros((T, num_units))
	sum_z_store = np.zeros(T)
	
	spike_times_unit_0 = []
	
	for t in range(0, T):
		
		if t%23400 == 0:
			net.reset_encoders(data_source_0.get_current_value(data_index))
		
		[sum_z, x, z, data_spike_now, previous_desired_spike_was_buy] = net.step(data_source_0.get_current_value(data_index))
		
		if data_spike_now[0]:
			spike_times_unit_0.append(t)
		
		x_store[t, :] = -(1.0/net._encoder.g1)*x[:]
		sum_z_store[t] = sum_z # sum_z
			
		data_source_0.step()

	fig = plt.figure(figsize=(20, 10))
	ax = fig.add_subplot(1, 1, 1)
	
	if not plot_spike_lines:
		spike_times_unit_0 = None
	
	add_data = x_store

	data_source_0.plot_data(folder=results_folder, data_row=data_index, start_time=0, end_time=T, additional_data=x_store, additional_v_lines=spike_times_unit_0, postfix='_with_xstore_')
	
	
	fig1 = plt.figure(figsize=(20, 10))
	ax1 = fig1.add_subplot(1,1,1)

	ax1.plot(sum_z_store, 'k.-')
	ax1.axhline(y=0, color='r')
	
	fig1.savefig(results_folder + '/' + 'Sum_Z' + '.png', dpi=100)
	
	
	data_source_0.plot_data(folder=results_folder, data_row=data_index, start_time=0, end_time=T, additional_data=sum_z_store, normalize_data=True, postfix='_with_sum_zstore_')
	



# ************ Main ************
if __name__ == "__main__":
	test_single_encoder()
