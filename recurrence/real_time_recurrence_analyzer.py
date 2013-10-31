import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
np.set_printoptions(suppress=True)

from net.net_utils.set_results_folder import results_folder
from net.recurrence.recurrence_analyzer import recurrence_analyzer

class real_time_recurrence_analyzer(recurrence_analyzer):
	def __init__(self, max_time, state_vector_size):
		'''
		two algorithms:
			find state vectors within some distance, use resulting vector trajectories (future vectors) to predict a trajectory of state
			find state vectors within some distance, estimate average ratio for current point based on 
				statistics of ratios for these state vectors (future price / current price, given a prediction time)
				use this to make buy/sell decision in algorithm
		'''
		
		self.t = 0
		self._max_time = max_time
		self._state_vector_size = state_vector_size
		
		self._state_vector_history = np.zeros((max_time, state_vector_size))
		self._signal_data_history = np.zeros(max_time)
		
	def step_data(self, state_vector, signal_data):
		'''
		gets a state vector, and one-dimensional signal data to predict, as an input
		store it in internal memory
		'''
		
		self._state_vector_history[self.t, :] = state_vector[:]
		self._signal_data_history[self.t] = signal_data
		
		self.t += 1
	
	def do_signal_change_prediction(self, analysis_window, prediction_time):
		'''
		does the actual distance calculation, recurrence-based prediction
		'''
		
		predicted_signal = 0.0
		predicted_change = 0.0
		stats = None
		
		return [predicted_signal, predicted_change, stats]
		
	
	