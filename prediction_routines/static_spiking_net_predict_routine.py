# -*- coding: utf-8 -*-
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

from math import tanh
import numpy as np
from net.prediction_routines.prediction_routine import PredictionRoutine
from net.net_utils.set_results_folder import results_folder

class StaticSpikingNetPredictionRoutine(PredictionRoutine):

    def __init__(self, params_dict, max_time):
        '''
        params_dict={'predict_steps_ahead': 50, 
                     'num_training_points': 1800,
                     'train_every_k_steps': 80,
                     'delay_length_steps': 1,
                     'num_delayed_inputs': 10}
        
        params (for example):
            'predict_steps_ahead': 256
        '''
        
        self._predict_steps_ahead = params_dict['predict_steps_ahead']
        self._num_training_points = params_dict['num_training_points']
        self._train_every_k_steps = params_dict['train_every_k_steps']
        self._d_length = params_dict['delay_length_steps']
        self._num_delayed_inputs = params_dict['num_delayed_inputs']
        
        #self._max_delay_for_image = (self._im_pixels - 1) * self._d_length * 2 + 1
        self._max_time = max_time
        
        if False:
            self._training_images_history = np.zeros((max_time, self._im_pixels * self._im_pixels))
            self._input_history = np.zeros(self._max_delay_for_image)  # has to be enough points exatly to make an image, which is max_delay_for_image
            self._output_history = np.zeros(self._num_training_points)  # used as desired output, for training. need num training points length.

            self._plot_images_on = params_dict['plot_images']
            self._plot_images_interval = params_dict['plot_images_interval']
            self._fig = plt.figure(figsize=(20, 10))
            self._ax_1 = self._fig.add_subplot(1, 2, 1)
            self._ax_2 = self._fig.add_subplot(1, 2, 2)
        
            self._im = np.zeros((self._im_pixels * self._d_length, self._im_pixels))
            self._W = np.zeros(self._im_pixels * self._im_pixels)
        
        self._t_step = 0

    def step(self, curr_data_in, curr_data_out):
        '''
        returns current_output

        only start running network when enough delayed points for delay-embedded input
        only train network when have enough training points stored (network reservoir activity)
        only return non-None output when network is trained

        '''
        
        return curr_data_out
        

        
        
        
        
        
        
        
        