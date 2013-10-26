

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
	
# ************ Main ************
if __name__ == "__main__":

	
	T = 5 * 23400
	num_units = 80
	plot_spike_lines = False
	
	data_source_0, data_index = init_data_source()
	
	net = parallel_encoder_network(num_units=num_units, input_weight=1.0, min_inter_weight=-0.01*2, 
									max_inter_weight=0.0, bandwidth=0.1*8.0/1024.0, pulse_rate=0.1*8.0/512.0, 
									max_deriv=0.002*0.2, data_0=data_source_0.get_current_value(data_index))
	
	trading_interface_0 = trading_interface_historical(data_source_0, use_commissions=False)
	
	
	x_store = np.zeros((T, num_units))
	sum_z_store = np.zeros(T)
	
	spike_times_unit_0 = []
	
	already_s_this_cycle = False
	already_b_this_cycle = True
	
	for t in range(0, T):
		
		do_not_sell = False
		if t%23400 == 23390:
			trading_interface_0.close()
			do_not_sell = True
		if t%23400 >23390:
			do_not_sell = True
		
		
		if t%23400 == 0:
			trading_interface_0.close()
			net.reset_encoders(data_source_0.get_current_value(data_index))
		
		[sum_z, x, z, data_spike_now, previous_desired_spike_was_buy] = net.step(data_source_0.get_current_value(data_index))
		
		if data_spike_now[0]:
			spike_times_unit_0.append(t)
		
		x_store[t, :] = -(1.0/net._encoder.g1)*x[:]
		sum_z_store[t] = sum_z # sum_z
		
		if sum_z > 75 and not already_s_this_cycle and not do_not_sell:
			trading_interface_0.close()
			trading_interface_0.short_sell(data_index)
			already_s_this_cycle = True
			already_b_this_cycle = False
		if sum_z < -75 and not already_b_this_cycle and not do_not_sell:
			already_s_this_cycle = False
			already_b_this_cycle = True
			trading_interface_0.close()
			trading_interface_0.buy(data_index)
			
		data_source_0.step()
		
	trading_interface_0.close()
	
	ratios = trading_interface_0.ratios
	ratio_times = trading_interface_0.ratio_times
	
	if len(ratios)>0:
		print 'Num RT trades: '+str(len(ratios))
		print 'Mean Ratios: '+str(np.mean(ratios))
		print 'Prod Ratios: '+str(np.prod(ratios))
		print 'Median Ratios: '+str(np.median(ratios))
		print 'Max Ratios: '+str(np.amax(ratios))
		print 'Min Ratios: '+str(np.amin(ratios))
		ratios=np.array(ratios)
		print 'Prop ratios > 1.0: '+str(len(ratios[np.nonzero(ratios>1.0)])*1.0/( len(ratios)*1.0 ))
		print 'Prop ratios < 1.0: '+str(len(ratios[np.nonzero(ratios<1.0)])*1.0/( len(ratios)*1.0 ))
		print 'Prop ratios = 1.0: '+str(len(ratios[np.nonzero(ratios==1.0)])*1.0/( len(ratios)*1.0 ))
		print 'mean holding time: '+str(np.mean(np.diff(ratio_times)))
		print 'median holding time: '+str(np.median(np.diff(ratio_times)))
	
	
	file_name = 'ratios_'
	fig1 = plt.figure(figsize=(14, 8))
	ax1 = fig1.add_subplot(1, 1, 1) 
	ax1.plot(ratio_times, np.cumprod(ratios), 'r.-')
	ax1.axhline(y=1.0)

	fig1.savefig(results_folder + '/' + file_name + '.png', dpi=100)
	
	fig = plt.figure(figsize=(20, 10))
	ax = fig.add_subplot(1, 1, 1)
	
	if not plot_spike_lines:
		spike_times_unit_0 = None
	
	add_data = x_store

	data_source_0.plot_data(folder=results_folder, data_row=data_index, start_time=0, end_time=T, additional_data=x_store, additional_v_lines=spike_times_unit_0)
	
	
	fig1 = plt.figure(figsize=(20, 10))
	ax1 = fig1.add_subplot(1,1,1)

	ax1.plot(sum_z_store, 'k.-')
	
	fig1.savefig(results_folder + '/' + 'Sum_Z' + '.png', dpi=100)
	


