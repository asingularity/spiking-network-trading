# Copyright ME

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import math
import commands
import scipy.io as sio
import os
from math import pi
from scipy.signal import chirp

from data_source import data_source

class data_source_sum_of_sines(data_source):
    def __init__(self, amplitude_list, period_list, phase_list, offset, num_points):

        self.all_data = None
        self.t = 0
        self.UsedAlready = False

        self.all_data = np.zeros((1, num_points))

        # here we construct the data
        x = np.arange(num_points)
        a = np.zeros(num_points) + offset

        n = len(amplitude_list)
        for k in range(n):
            a = a + amplitude_list[k] * np.sin(x * 1.0/(period_list[k] / (2.0 * pi)) + phase_list[k])

        self.all_data[0, :] = a[:]

        print self.all_data.shape

    def step(self):
        self.t+=1

    def get_current_time(self):
        return self.t

    def get_past_values(self, data_row, steps=1, step_size=1, order=-1):
        # how many steps into the past?
        # returns array

        if order==-1:
            return self.all_data[data_row, self.t:self.t - step_size * steps:-step_size]
        else:
            return self.all_data[data_row, self.t - steps * step_size:self.t:step_size]

    def get_past_value(self,data_row,steps_back=0):
        return self.all_data[data_row, self.t - steps_back]

    def get_current_value(self,data_row):
        return self.all_data[data_row, self.t]

    # should not be used except for sanity checks:
    def get_future_values(self,data_row, start_steps_ahead=0, steps=1, step_size=1):
        if not self.UsedAlready:
            print '!!! *** CAUTION: You are cheating! *** !!!'
            self.UsedAlready=True

        if steps==1:
            return self.all_data[data_row, self.t + start_steps_ahead]
        else:
            pass

    def get_future_value(self, data_row, steps_ahead=0):
        return self.get_future_values(data_row, start_steps_ahead=steps_ahead)





