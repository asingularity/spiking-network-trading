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

from net.data_sources.data_source import DataSource


class DataSourceSumOfSines(DataSource):
    def __init__(self, params_dict, max_time):
        super(DataSourceSumOfSines, self).__init__(params_dict, max_time)

        #def __init__(self, amplitude_list, period_list, phase_list, offset, num_points):
        num_points = max(params_dict['num_points'], max_time)
        amplitude_list = params_dict['amplitude_list']
        period_list = params_dict['period_list']
        phase_list = params_dict['phase_list']
        offset = params_dict['offset']

        self.all_data = None
        self.t = 0
        if 'start_t' in params_dict:
            self.t = params_dict['start_t']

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
        self.t += 1

    def get_max_time(self):
        return self._max_time

    def get_current_time(self):
        return self.t

    def get_past_values(self, data_row, steps=1, step_size=1, offset=0, order=-1):
        # how many steps into the past?
        # returns array

        assert self.t >= step_size * steps + offset, 'Data request too long in past! t: ' + str(self.t) + ', req: ' + str(step_size * steps + offset)

        if order == -1:
            return self.all_data[data_row, self.t - offset:self.t - offset - step_size * steps:-step_size]
        else:
            return self.all_data[data_row, self.t - steps * step_size - offset:self.t - offset:step_size]

    def get_past_value(self, data_row, steps_back=0):
        return self.all_data[data_row, self.t - steps_back]

    def get_current_value(self, data_row):
        return self.all_data[data_row, self.t]

    # should not be used except for sanity checks:
    def get_future_values(self, data_row, start_steps_ahead=1, steps=1, step_size=1):
        if not self.UsedAlready:
            print '!!! *** CAUTION: You are cheating! *** !!!'
            self.UsedAlready = True

        if steps == 1:
            return self.all_data[data_row, self.t + start_steps_ahead]
        else:
            return self.all_data[data_row, self.t + start_steps_ahead:self.t + start_steps_ahead + steps]

    def get_future_value(self, data_row, steps_ahead=0):
        return self.get_future_values(data_row, start_steps_ahead=steps_ahead)

