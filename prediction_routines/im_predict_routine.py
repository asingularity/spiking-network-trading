# -*- coding: utf-8 -*-
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

from math import tanh
import numpy as np
from net.prediction_routines.prediction_routine import PredictionRoutine
from net.net_utils.set_results_folder import results_folder


# abstract methods
class ImPredictionRoutine(PredictionRoutine):
    def __init__(self, params_dict, max_time):
        '''
        params:
            'predict_steps_ahead': 50
            'im_pixels': 30
            'num_training_points': 400
            'train_every_k_steps': 20
            'd_length': 1
            'plot_images': True
            'plot_images_interval': 200
        '''
        self._d_length = params_dict['d_length']
        self._predict_steps_ahead = params_dict['predict_steps_ahead']
        self._im_pixels = params_dict['im_pixels']
        self._num_training_points = params_dict['num_training_points']
        self._train_every_k_steps = params_dict['train_every_k_steps']
        self._max_delay_for_image = (self._im_pixels - 1) * self._d_length * 2 + 1
        self._max_time = max_time
        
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

        only store training image when enough points to create an image
        only train network when have enough training images stored
        only return non-None output when network is trained

        '''

        current_output = None

        # time step when enough points to create image: self._max_delay_for_image
        # time step when training can happen
        train_start_time = self._num_training_points + self._predict_steps_ahead + self._max_delay_for_image

        # store input data
        self._input_history = np.roll(self._input_history, 1)
        self._input_history[0] = curr_data_in

        # store output data
        self._output_history = np.roll(self._output_history, 1)
        self._output_history[0] = curr_data_out
        
        if self._t_step < self._max_delay_for_image:
            # THIS DOES NOT WORK- how can we make roll + any d_length work?
            # *d_length pixels in one axis, then [::d_length] indexing for that axis, always roll by 1
            self._im = np.roll(self._im, 1, axis=0)
            self._im[0, :] = np.tanh(self._G(self._input_history[0], self._input_history[self._d_length * np.arange(1, self._im_pixels + 1)]) * 10.0)
        
        # create image
        if self._t_step >= self._max_delay_for_image:
            self._im = np.roll(self._im, 1, axis=0)
            self._im[0, :] = np.tanh(self._G(self._input_history[0], self._input_history[self._d_length * np.arange(1, self._im_pixels + 1)]) * 10.0)
            
            im = self._im.copy()
            im = im[::self._d_length, :]
            im -= np.amin(im)
            im = im * 1.0 / np.amax(im)
            
            # plot input image
            if self._plot_images_on and self._t_step % self._plot_images_interval == 0:
                self._ax_1.cla()
                self._ax_1.imshow(im, interpolation='nearest')
                    
                self._ax_2.cla()
                W_im = self._W.copy().reshape((self._im_pixels, self._im_pixels))
                W_im -= np.amin(W_im)
                W_im = W_im * 1.0 / np.amax(W_im)

                self._ax_2.imshow(W_im, interpolation="nearest")
                
                Filename = self._output_folder + '/out_' + str(self._t_step) + '.png'
                self._fig.savefig(Filename, dpi=100)

            self._training_images_history[self._t_step, :] = im.flatten()
            
        # train on {assemble training images, desired outputs array}
        if self._t_step >= train_start_time:

            training_input = self._training_images_history[self._t_step - self._num_training_points - self._predict_steps_ahead + 1:self._t_step - self._predict_steps_ahead + 1, :]
            
            training_output = self._output_history[self._num_training_points - 1::-1]

            if self._t_step == train_start_time or self._t_step % self._train_every_k_steps == 0:
                print 'Training, step: ' + str(self._t_step)
                self._W = np.linalg.lstsq(training_input, training_output)[0]
            current_output = np.dot(self._W, im.flatten())

        self._t_step += 1

        return current_output

    def set_output_folder(self, output_folder):
        self._output_folder = output_folder

    def _G(self, a, b):
        return a - b
