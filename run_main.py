# Copyright ME

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import math
import commands
import scipy.io as sio
import os

from data_sources import data_source_file
from interfaces import trading_interface_historical
from networks import spiking_network_readout_feedback_train_direct
from encoders import derivative_encoder

if __name__ == '__main__':
	print 'initializing network...'
	
	t_p = 128
	net = spiking_network_readout_feedback_train_direct(readout_spike_history_steps=t_p*2,
		feedback_input_weight_scale=0.5, feedback_input_weight_offset=-0.35, feedback_input_max_delay=10,
		readout_init_weight_scale=0.5, readout_init_weight_offset=-0.35, readout_max_delay=10, readout_learning_rate=0.1,
		num_units=100, max_delay=10, spectral_radius=0.5, weight_offset=-1.0
		)
	
	print 'starting simulation...'
	for k in range(0, 1000):
		net.step()
	
	fig = plt.figure(figsize=(20, 10))
	ax = fig.add_subplot(1, 1, 1)
	
	computer_name = 'ibolyaszuromi'
	folder = '/Users/'+computer_name+'/sp/plots'
	
	net.print_spike_raster(folder, fig, ax, prefix='')
	net.print_avalanche_plot(folder, fig, ax, prefix='')
	
	
	