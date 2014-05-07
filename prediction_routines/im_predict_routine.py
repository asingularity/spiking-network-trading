# -*- coding: utf-8 -*-

from math import tanh
import numpy as np
from net.prediction_routines.prediction_routine import PredictionRoutine


# abstract methods
class ImPredictionRoutine(PredictionRoutine):
    def __init__(self, params_dict, max_time):
        '''
        params:
            'predict_steps_ahead': 50
            'im_pixels': 60
            'num_training_points': 400
        '''

        self._predict_steps_ahead = params_dict['predict_steps_ahead']
        self._im_pixels = params_dict['im_pixels']
        self._num_training_points = params_dict['num_training_points']
        N = self._im_pixels * self._im_pixels
        self._training_images_history = np.zeros((self._num_training_points + self._predict_steps_ahead, N))
        self._input_history = np.zeros(N)
        self._output_history = np.zeros(N)

        self._t = 0

    def step(self, curr_data_in, curr_data_out):
        '''
        returns current_output
        '''
        current_output = None

        self._input_history = np.roll(self._input_history, 1)
        self._input_history[0] = curr_data_in
        im = np.zeros((self._im_pixels, self._im_pixels))

        if self._t > self._im_pixels:
            im = np.zeros((self._im_pixels, self._im_pixels))
            r = 0
            for t in np.arange(self._t - self._im_pixels, self._t):  # THIS COULD BE IMPROVED: actually include current time
                c = 0
                for dt in np.arange(0, self._im_pixels):
                    f_t = self._input_history[self._t - t]  # f(t)
                    f_t_min_dt = self._input_history[self._t - t - dt]  # f(t - dt)
                    im[r, c] = tanh(self._G(f_t, f_t_min_dt, dt, (r, c)) * 0.0001)
                    c += 1
                r += 1

            im -= np.amin(im)
            im = im * 1.0 / np.amax(im)

        # update training images history, desired outputs history
        self._training_images_history = np.roll(self._training_images_history, 1, 0)
        self._training_images_history[0, :] = im.flatten()

        self._output_history = np.roll(self._output_history, 1)
        self._output_history[0] = curr_data_out

        # train on {assemble training images, desired outputs array}
        training_input = self._training_images_history[self._num_training_points - 1 + self._predict_steps_ahead:self._predict_steps_ahead - 1:-1, :]
        training_output = self._output_history[self._num_training_points - 1::-1]

        if self._t > self._num_training_points + self._predict_steps_ahead + self._im_pixels * 2:
            W = np.linalg.lstsq(training_input, training_output)[0]
            current_output = np.dot(W, im.flatten())

        self._t += 1

        return current_output

    def set_output_folder(self, output_folder):
        self._output_folder = output_folder

    def _G(self, a, b, dt, (r, c)):
        #return a + b
        return (a + b) * (r * c)
