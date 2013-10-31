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
		
		self._last_state_vector = state_vector
		self._state_vector_history[self.t, :] = state_vector[:]
		self._signal_data_history[self.t] = signal_data
		
		self.t += 1
	
	def do_signal_change_prediction(self, analysis_window, prediction_time, distance_threshold = 1.0):
		'''
		does the actual distance calculation, recurrence-based prediction
		'''
		
		# calculated distance
		window_time_indices = np.arange(max(self.t - analysis_window - prediction_time, 0), self.t - prediction_time)
		window_state_vector_history = self._state_vector_history[window_time_indices, :]
		
		distance = np.sum(np.fabs(self._last_state_vector - window_state_vector_history), 1)
		
		# find indices closest in distance
		window_indices_within_threshold = np.nonzero(distance < distance_threshold)[0]
		
		if window_indices_within_threshold.shape[0] > 0:
			absolute_indices_within_threshold = window_time_indices[window_indices_within_threshold]
		
			# find predicted_change average value
			t_signal_values = self._signal_data_history[absolute_indices_within_threshold]
			t_p_signal_values = self._signal_data_history[absolute_indices_within_threshold + prediction_time]
			
			predicted_change = np.mean(np.divide(t_p_signal_values, t_signal_values))
			stats =  window_indices_within_threshold.shape[0]
			
		else:
			predicted_change = None
			stats = 0
			
		return [predicted_change, stats]
		
	
	