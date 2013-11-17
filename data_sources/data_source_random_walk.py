# Copyright ME

import numpy as np
from random import randint

from net.data_sources.data_source import DataSource


class DataSourceRandomWalk(DataSource):
    def __init__(self, params_dict, max_time=23400):        
        super(DataSourceRandomWalk, self).__init__(params_dict, max_time)
        
        walk_drift = params_dict['walk_drift'] # 0.01
        
        num_points = max_time
        self._max_time = num_points
        self.all_data = None
        self.t = 0
        self.UsedAlready = False

        self.all_data = np.zeros((1, num_points))

        # here we construct the data
        a = np.zeros(num_points)
        a[0] = 40.0

        for pt in range(1, num_points):
            if randint(0, 1) == 1:
                a[pt] = a[pt - 1] + walk_drift
            else:
                a[pt] = a[pt - 1] - walk_drift

        self.all_data[0, :] = a[:]

    def step(self):
        self.t += 1

    def get_max_time(self):
        return self._max_time

    def get_current_time(self):
        return self.t

    def get_past_values(self, data_row, steps=1, step_size=1, order=-1):
        # how many steps into the past?
        # returns array

        if order == -1:
            return self.all_data[data_row, self.t:self.t - step_size * steps:-step_size]
        else:
            return self.all_data[data_row, self.t - steps * step_size:self.t:step_size]

    def get_past_value(self, data_row, steps_back=0):
        return self.all_data[data_row, self.t - steps_back]

    def get_current_value(self, data_row):
        return self.all_data[data_row, self.t]

    # should not be used except for sanity checks:
    def get_future_values(self, data_row, start_steps_ahead=0, steps=1, step_size=1):
        if not self.UsedAlready:
            print '!!! *** CAUTION: You are cheating! *** !!!'
            self.UsedAlready = True

        if steps == 1:
            return self.all_data[data_row, self.t + start_steps_ahead]
        else:
            return self.all_data[data_row, self.t + start_steps_ahead:self.t + start_steps_ahead + steps]

    def get_future_value(self, data_row, steps_ahead=0):
        return self.get_future_values(data_row, start_steps_ahead=steps_ahead)
