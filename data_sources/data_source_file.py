# Copyright ME

import numpy as np
import os
import scipy.io as sio

from net.data_sources.data_source import DataSource


class DataSourceFile(DataSource):
    def __init__(self, params_dict, max_time=None):
        super(DataSourceFile, self).__init__(params_dict, max_time)

        data_file_list = params_dict['data_file_list']
        skip_steps = params_dict['skip_steps']

        self.t = 0
        if 'start_t' in params_dict:
            self.t = params_dict['start_t']

        self.all_data = None
        self.data_names = []

        self.UsedAlready = False

        index = 0
        for data_file in data_file_list:

            fileName, fileExtension = os.path.splitext(data_file)
            if fileExtension == '' or fileExtension == '.mat':
                a = sio.loadmat(data_file + '.mat')
                if data_file == 'DATA/FAS_short':
                    a = np.array(a['FAS_short'][skip_steps::]).flatten()
                else:
                    a = np.array(a['close'][skip_steps::]).flatten()
            else:
                if data_file == 'DATA/IWM_7_days.dat':
                    a = np.loadtxt(data_file)
                    a = a[skip_steps::]
                else:
                    a = np.loadtxt(data_file)
                    a = np.array(a['close'][skip_steps::]).flatten()

            if self.all_data is None:
                self.all_data = np.zeros((len(data_file_list), a.shape[0]))

            self.all_data[index, :] = a[:]

            self.data_names.append(data_file)
            print np.amax(a), np.amin(a), len(a)
            if max_time is None:
                self._max_time = a.shape[0] - 1
            else:
                self._max_time = min(a.shape[0] - 1, max_time)

            index += 1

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
            #print '!!! *** CAUTION: You are cheating! *** !!!'
            self.UsedAlready = True

        if steps == 1:
            return self.all_data[data_row, self.t + start_steps_ahead]
        else:
            return self.all_data[data_row, self.t + start_steps_ahead:self.t + start_steps_ahead + steps]

    def get_future_value(self, data_row, steps_ahead=0):
        return self.get_future_values(data_row, start_steps_ahead=steps_ahead)
