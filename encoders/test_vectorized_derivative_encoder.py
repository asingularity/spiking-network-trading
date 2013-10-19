import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

from vectorized_derivative_encoder import vectorized_derivative_encoder
from net.data_sources import data_source_file


# ************ Main ************
if __name__ == "__main__":

	start_time = 0
	T = 1 * 23400
	num_units = 3
	data_index = 6
	
	
	data_source_0 = data_source_file(['transfer/SPNET_SHARE/DATA/ABT_21_days', 'transfer/SPNET_SHARE/DATA/ESRX_21_days', 'transfer/SPNET_SHARE/DATA/HLF_21_days', 'transfer/SPNET_SHARE/DATA/HOLX_21_days',
		'transfer/SPNET_SHARE/DATA/JNJ_21_days', 'transfer/SPNET_SHARE/DATA/MRK_21_days', 'transfer/SPNET_SHARE/DATA/PFE_21_days'], skip_steps=start_time)
	
	
	encoder = vectorized_derivative_encoder(num_units=num_units, bandwidth=1.0/1024.0, pulse_rate=1.0/512.0, max_deriv=0.00002, data_0=data_source_0.get_current_value(data_index)) 

	x_store = np.zeros((T, num_units))

	for t in range(0, T):
		[data_spike_now, previous_desired_spike_was_buy] = encoder.step(data_source_0.get_current_value(data_index))
		x_store[t, :] = -(1.0/encoder.g1)*encoder.x[:]
		data_source_0.step()

	fig = plt.figure(figsize=(20, 10))
	ax = fig.add_subplot(1, 1, 1)

	computer_name = 'ibolyaszuromi'
	folder = '/Users/'+computer_name+'/sp/plots'
	
	data_source_0.plot_data(folder=folder, data_row=data_index, start_time=0, end_time=T, additional_data=x_store)


# 

# ax.cla()
# 
# ax.plot(x_store)
# 
# prefix = '_'
# filename = folder + '/encoder' + prefix + '.png'
# fig.savefig(filename, dpi=100)
	

# BW = 0.1 Hz
# fp = 0.2 Hz
# uindMax = |uin(t) / dt| max < 0.2245 V/sec


# ************ derivative encoder ************

# level=8
# dts=256
# fp=1/512
# Nday=3
# dtcut=128
# BW=fp/2
# dtp=108 (prediction time)
# uindMax=0.0002


# BW = 0.1 Hz
# fp = 0.2 Hz
# uindMax = |uin(t) / dt| max < 0.2245 V/sec
# 
# b = 1
# g1 = 1
# 
# m = (1-BW/fp) = 0.5
# bStar=uindMax/m = 0.4491
# deltaStar = bStar/(4*fp) = 0.5613
# 
# g3 = g1 * (bStar / b) = 0.4491
# delta = g1 * deltaStar = 0.5613

# TODO
#	guarantee minimum inter-spike distance here? need manual discarding of too soon spikes.
#	do we need to worry? we unlearn all real spikes anyways? but we still need to know what desired spike was?
#		no... problem is we need to know what current spike is for current real-time action
