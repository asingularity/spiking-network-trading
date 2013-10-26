import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import math
import commands
import scipy.io as sio
import os
import random

from net.networks.network import network
from net.networks.network import alpha
from net.encoders.vectorized_derivative_encoder import vectorized_derivative_encoder

class parallel_encoder_network(network):
	'''
	fix random seed.
	
	also: use sum of 3 sine waves as an artifical data source.
		set up as data source type.
	
	network of parallel encoders with all-to-all connectivity, random, fixed delays (1 to start)
	one external input (same per encoder)
	sum and (optional) integration of output
	no learning
	
	for wr:
		>>> a = np.random.random((3,3))
		>>> a
		array([[ 0.11406851,  0.33612477,  0.76468697],
		       [ 0.28805521,  0.4202426 ,  0.9479862 ],
		       [ 0.23120481,  0.96756049,  0.81102732]])
		>>> 0.5 * (a - np.transpose(a))
		array([[ 0.        ,  0.02403478,  0.26674108],
		       [-0.02403478,  0.        , -0.00978714],
		       [-0.26674108,  0.00978714,  0.        ]])
	
	multiply output by Wr also (instead of summing with 1/N)
	
	fixed (vector) negative weight feedback of error (reconstructed (integrated) signal, actual signal) 
	- same delay, as reservoir (1 for exampe), then comparison
	
	as if you subtract from input the error in the past
	adapting the input?
	modulating the input so the output is correct?
	if I had added this much to input, output would have been correct
	could also feed back predicted value
	
	based on output derivative can make prediction - taylor expansion
	
	or, classify with bits
	
	and, recurrence-based prediction- bit distance
		how far ahead can we predict
		for higher dimensional - need bitwise distance measure
	
	'''
	def __init__(self, num_units, input_weight, min_inter_weight, max_inter_weight, bandwidth, pulse_rate, max_deriv, data_0):
		# define parameters
		self._num_units = num_units
		self._input_weight = input_weight
		
		self._min_inter_weight = min_inter_weight
		self._max_inter_weight = max_inter_weight
		
		max_inter_delay = 1
		self._max_inter_delay = max_inter_delay
		
		self._bandwidth = bandwidth
		self._pulse_rate = pulse_rate
		self._max_deriv = max_deriv
		
		# simulation parameters 
		self.dt = 1.0
		self.t = 0
		
		self._init_connectivity(num_units, min_inter_weight, max_inter_weight, max_inter_delay)
		
		self._init_vectorized_encoders(num_units, bandwidth, pulse_rate, max_deriv, data_0)
		
		
		# storing activity
		self.record_spikes_begin = 0
		self.store_spike_times = []
		self.store_spike_units = []
		
		self.cluster_counts = []
		self.curr_cluster_count = 0
	
	
	def _init_connectivity(self, num_units, min_inter_weight, max_inter_weight, max_inter_delay):
		
		assert max_inter_delay == 1
		
		self.W = min_inter_weight +  (max_inter_weight - min_inter_weight) * np.random.random((num_units, num_units * max_inter_delay))
		self.W = 0.5 * (self.W - np.transpose(self.W))
		
		for k in range(num_units):
			self.W[k, k] = 0.0
	
	def _init_vectorized_encoders(self, num_units, bandwidth, pulse_rate, max_deriv, data_0):
		self._encoder = vectorized_derivative_encoder(num_units=num_units, bandwidth=bandwidth, pulse_rate=pulse_rate, max_deriv=max_deriv, data_0=data_0) 
		self.last_z = np.zeros(num_units)
	
	def reset_encoders(self, data_0):
		self._init_vectorized_encoders(self._num_units, self._bandwidth, self._pulse_rate, self._max_deriv, data_0)
		
	def step(self, data_value):
		
		# calculate all-to-all input
		all_input = np.dot(self.W, self.last_z)
		
		# step all units
		[x, z, data_spike_now, previous_desired_spike_was_buy] = self._encoder.step(self._input_weight * data_value + all_input)
		
		# history
		self.last_z[:] = z[:]
		
		self.t = self.t + self.dt
		
		# calculate sum output 
		return [np.sum(z), x, z, data_spike_now, previous_desired_spike_was_buy]
		