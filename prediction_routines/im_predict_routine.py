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
        '''

        self._predict_steps_ahead = params_dict['predict_steps_ahead']
        self._im_pixels = params_dict['im_pixels']
        self._num_training_points = params_dict['num_training_points']
        self._train_every_k_steps = params_dict['train_every_k_steps']
        N = self._im_pixels * self._im_pixels
        self._training_images_history = np.zeros((self._num_training_points + self._predict_steps_ahead, N))
        self._input_history = np.zeros(N)
        self._output_history = np.zeros(N)

        self._plot_images_on = False
        self._fig = plt.figure(figsize=(10, 10))
        self._ax = self._fig.add_subplot(1, 1, 1)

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

            d_length = 1
            for r in range(self._im_pixels):
                delay_1 = r * d_length
                for c in range(self._im_pixels):
                    delay_2 = c * d_length
                    f_r = self._input_history[delay_1]
                    f_c = self._input_history[delay_1 + delay_2]
                    #print [f_r, f_c]
                    assert delay_1 + delay_2 < self._input_history.shape[0]
                    #print [self._G(f_r, f_c), self._G(f_r, f_c) * 10.0, tanh(self._G(f_r, f_c) * 10.0)]
                    im[r, c] = tanh(self._G(f_r, f_c) * 10.0)

#            r = 0
#            for t in np.arange(self._t - self._im_pixels, self._t):  # THIS COULD BE IMPROVED: actually include current time
#                c = 0
#                for dt in np.arange(0, self._im_pixels):
#                    f_t = self._input_history[-(t - self._t)]  # f(t)
#                    f_t_min_dt = self._input_history[-(t - self._t - dt)]  # f(t - dt)
#                    im[r, c] = tanh(self._G(f_t, f_t_min_dt, dt, (r, c)) * 0.0001)
#                    c += 1
#                r += 1

            im -= np.amin(im)
            im = im * 1.0 / np.amax(im)

            if self._plot_images_on and self._t % 27 == 0:
                self._ax.cla()
                self._ax.imshow(im)

                Filename = results_folder + '/out_' + str(self._t) + '.png'
                self._fig.savefig(Filename, dpi=100)

        # update training images history, desired outputs history
        self._training_images_history = np.roll(self._training_images_history, 1, 0)
        self._training_images_history[0, :] = im.flatten()

        self._output_history = np.roll(self._output_history, 1)
        self._output_history[0] = curr_data_out

        # train on {assemble training images, desired outputs array}
        training_input = self._training_images_history[self._num_training_points - 1 + self._predict_steps_ahead:self._predict_steps_ahead - 1:-1, :]
        training_output = self._output_history[self._num_training_points - 1::-1]

        train_start_time = self._num_training_points + self._predict_steps_ahead + self._im_pixels * 2
        if self._t > train_start_time:
            if self._t == train_start_time + 1 or self._t % self._train_every_k_steps == 0:
                self._W = np.linalg.lstsq(training_input, training_output)[0]
            current_output = np.dot(self._W, im.flatten())

        self._t += 1

        return current_output

    def set_output_folder(self, output_folder):
        self._output_folder = output_folder

    def _G(self, a, b):
        #return a
        return a - b
        #return (a + b)
