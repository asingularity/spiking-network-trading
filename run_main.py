# Copyright ME

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import math
import commands
import scipy.io as sio
import os

from net.data_sources import data_source_file
from net.interfaces import trading_interface_historical
from net.networks.spiking_network_feedback_train_direct import spiking_network_readout_feedback_train_direct
from net.encoders import derivative_encoder
from net.algorithms.net_alg_learn_predict import net_alg_learn_predict
from net.algorithms.encoder_predict_alg import encoder_predict_alg

from set_results_folder import results_folder

# def test_network():
# 	print 'initializing network...'
# 	
# 	t_p = 128
# 	net = spiking_network_readout_feedback_train_direct(readout_spike_history_steps=t_p*2,
# 		feedback_input_weight_scale=0.5, feedback_input_weight_offset=-0.35, feedback_input_max_delay=10,
# 		readout_init_weight_scale=0.5, readout_init_weight_offset=-0.35, readout_max_delay=10, readout_learning_rate=0.001,
# 		num_units=100, max_delay=10, spectral_radius=0.5, weight_offset=-1.0
# 		)
# 	
# 	print 'starting simulation...'
# 	for k in range(0, 1000):
# 		net.step()
# 	
# 	fig = plt.figure(figsize=(20, 10))
# 	ax = fig.add_subplot(1, 1, 1)
# 	
# 	folder = results_folder
# 	
# 	net.print_spike_raster(folder, fig, ax, prefix='')
# 	net.print_avalanche_plot(folder, fig, ax, prefix='')

def test_alg():
	
	#T = 20*23400
	#data_source_0 = data_source_file(['FAS_original'], skip_steps=0*23400)
	
	
	#T = 1 * 23400 #21*23400
	data_source_prediction = data_source_file(['transfer/SPNET_SHARE/DATA/ABT_21_days', 'transfer/SPNET_SHARE/DATA/ESRX_21_days', 'transfer/SPNET_SHARE/DATA/HLF_21_days', 'transfer/SPNET_SHARE/DATA/HOLX_21_days',
		'transfer/SPNET_SHARE/DATA/JNJ_21_days', 'transfer/SPNET_SHARE/DATA/MRK_21_days', 'transfer/SPNET_SHARE/DATA/PFE_21_days'], skip_steps=0*23400)
	#data_source_trading = data_source_file(['transfer/SPNET_SHARE/DATA/ABT_21_days', 'transfer/SPNET_SHARE/DATA/ESRX_21_days', 'transfer/SPNET_SHARE/DATA/HLF_21_days', 'transfer/SPNET_SHARE/DATA/HOLX_21_days',
	#	'transfer/SPNET_SHARE/DATA/JNJ_21_days', 'transfer/SPNET_SHARE/DATA/MRK_21_days', 'transfer/SPNET_SHARE/DATA/PFE_21_days'], skip_steps=0*23400)
	
	# PFE IS THE BEST: 6
	# data_index=6
	
	
	#data_source_0 = data_source_file(['transfer/SPNET_SHARE/DATA/FREE_ETFS/SOCL_20_days_CLOSE'], skip_steps=19*23400)
	#data_source_0 = data_source_file(['transfer/SPNET_SHARE/DATA/FREE_ETFS/SDIV_21_days_MISSING_1SEC_SOMEDAYS'], skip_steps=19*23400)
	#data_source_0 = data_source_file(['transfer/SPNET_SHARE/DATA/FREE_ETFS/SIL_21_days_MISSING_1SEC_SOMEDAYS'], skip_steps=0*23400)
	
	#data_source_prediction = data_source_file(['transfer/SPNET_SHARE/DATA/SPY_20_days'], skip_steps=0*23400)
	#data_source_trading = data_source_file(['transfer/SPNET_SHARE/DATA/SPY_20_days'], skip_steps=0*23400)
	
	#data_source_prediction = data_source_file(['transfer/SPNET_SHARE/DATA/testing_data/MackeyGlass_t17.txt'], skip_steps=0)
	
	data_source_trading = data_source_prediction
	
	
	#data_source_prediction = data_source_file(['transfer/SPNET_SHARE/DATA/AAPL_20_days'], skip_steps=0*23400)
	#data_source_trading = data_source_file(['transfer/SPNET_SHARE/DATA/AAPL_20_days'], skip_steps=0*23400)
	
	
	data_index = 6
	trading_index = 6
	
	T = 1*23400 #20 * 23400-10
	record_spikes_begin = 4100
	t_p = 30 #128
	trading_interface_0 = trading_interface_historical(data_source_trading, use_commissions=False)
	
	initial_price = data_source_trading.get_current_value(trading_index)
	
	#alg_0 = encoder_predict_alg(data_source_prediction, data_source_trading, trading_interface_0, data_index=data_index, trading_index=trading_index)
	alg_0 = net_alg_learn_predict(t_p, data_source_prediction, data_source_trading, trading_interface_0, data_index=data_index, trading_index=trading_index, record_spikes_begin=record_spikes_begin)
	
	
	for t in range(0,T):
		if t % 100 == 0:
			print 't: '+str(t)+' of '+str(T)
		
		if t==T-1:
			alg_0.trading_interface.close()
			final_price = data_source_trading.get_current_value(trading_index)
			
		alg_0.step()

	#alg_0.trading_interface.close()
	
	
	# ***** post-analysis *****

	ratios = alg_0.trading_interface.ratios
	ratio_times = alg_0.trading_interface.ratio_times
	#print ratios
	print 'initial price'
	print initial_price
	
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
		print 'Final/initial price: '+str(final_price/initial_price)
		print 'mean holding time: '+str(np.mean(np.diff(ratio_times)))
		print 'median holding time: '+str(np.median(np.diff(ratio_times)))
	
	#if len(ratio_times>0):
	#	print 'min holding time: '+str(np.min(np.diff(ratio_times)))
	#	print 'max holding time: '+str(np.max(np.diff(ratio_times)))
	
	
	# if ResultsFolder does not exist, create it
	if not os.path.exists(results_folder):
		print 'Creating '+results_folder
		os.mkdir(results_folder)

	file_name = 'ratios_'

	fig1 = plt.figure(figsize=(14, 8))

	ax1 = fig1.add_subplot(1, 1, 1) 
	ax1.plot(ratio_times, np.cumprod(ratios), 'r.-')
	ax1.axhline(y=1.0)
	
	fig1.savefig(results_folder + '/' + file_name + '.png', dpi=100)
	#commands.getstatusoutput('open -a Preview ' + results_folder + '/' + file_name + '.png')
	
	if True:
		fig = plt.figure(figsize=(20, 10))
		ax = fig.add_subplot(1, 1, 1)

		folder = results_folder

		alg_0.net.print_spike_raster(folder, fig, ax, prefix='', extra_data=alg_0.desired_spike_store)
		alg_0.net.print_avalanche_plot(folder, fig, ax, prefix='')
		
		
		# encoder output
		
		ax.cla()
		ax.plot(alg_0.enc_x_store, 'k-')
		filename = folder + '/encoder_output.png'
		fig.savefig(filename, dpi=100)

		alg_0.data_source_prediction.plot_data(folder, data_row=data_index, start_time=0, end_time=T)
		

		
if __name__ == '__main__':
	#test_network()
	test_alg()











	
	