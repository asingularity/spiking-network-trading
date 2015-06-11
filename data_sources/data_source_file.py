# Copyright ME

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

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

        use_filtered_data = False

        index = 0
        for data_file in data_file_list:

            fileName, fileExtension = os.path.splitext(data_file)
            if fileExtension == '' or fileExtension == '.mat':
                a = sio.loadmat(data_file + '.mat')
                if data_file == 'DATA/FAS_short':
                    a = np.array(a['FAS_short'][skip_steps::]).flatten()
                else:
                    a = np.array(a['close'][skip_steps::]).flatten()
            elif (fileExtension == '.dat' or fileExtension == '.DAT') and not data_file == 'DATA/IWM_7_days.dat':
                a = np.loadtxt(data_file)
                a = a[skip_steps::]
                if np.amin(a) < 0.0:
                    a += (-np.amin(a))
            else:
                if data_file == 'DATA/IWM_7_days.dat':
                    a = np.loadtxt(data_file)
                    a = a[skip_steps::]
                else:
                    a = np.loadtxt(data_file)
                    a = np.array(a['close'][skip_steps::]).flatten()

            if self.all_data is None:
                self.all_data = np.zeros((len(data_file_list), a.shape[0]))
                self.filtered_data = np.zeros((len(data_file_list), a.shape[0]))

            self.all_data[index, :] = a[:]

            self.data_names.append(data_file)
            print np.amax(a), np.amin(a), len(a)
            if max_time is None:
                self._max_time = a.shape[0] - 1
            else:
                self._max_time = min(a.shape[0] - 1, max_time)

            if use_filtered_data:
                filter_half_period = params_dict['filter_period'] / 2
                for k in range(filter_half_period * 2, a.shape[0]):
                    less_recent = self.all_data[index, k-filter_half_period * 2:k-filter_half_period]
                    more_recent = self.all_data[index, k-filter_half_period:k]
                    self.filtered_data[index, k] = (np.sum(more_recent) - np.sum(less_recent)) / (filter_half_period * 2.0)

            index += 1

        hack = False
        if hack:
            #self.all_data[0, :] = np.divide(self.all_data[1, :], self.all_data[2, :])
            self.all_data[0, :] = np.sum(self.all_data, axis=0) * 1.0 / 7.0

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


    def get_past_f_values(self, data_row, steps=1, step_size=1, offset=0, order=-1):
        # how many steps into the past?
        # returns array
        assert self.t >= step_size * steps + offset, 'Data request too long in past! t: ' + str(self.t) + ', req: ' + str(step_size * steps + offset)

        if order == -1:
            return self.filtered_data[data_row, self.t - offset:self.t - offset - step_size * steps:-step_size]
        else:
            return self.filtered_data[data_row, self.t - steps * step_size - offset:self.t - offset:step_size]

    def get_past_f_value(self, data_row, steps_back=0):
        return self.filtered_data[data_row, self.t - steps_back]

    def get_current_f_value(self, data_row):
        return self.filtered_data[data_row, self.t]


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

    def plot_filtered_data(self, folder, data_row=0, start_time=0, end_time=-1, additional_data=None, additional_v_lines=None, normalize_data=False, postfix=None):

        if postfix is None:
            postfix = ''

        fig1 = plt.figure(figsize=(20, 10))
        ax1 = fig1.add_subplot(1, 1, 1)

        ax1.plot(self.filtered_data[data_row, start_time:end_time], 'b-')

        if additional_data is not None:
            ax1.plot(additional_data, 'r-')

        if additional_v_lines is not None:
            for t in additional_v_lines:
                ax1.axvline(x=t, color='g')

        fig1.savefig(folder + '/' + 'DataSource' + postfix + '.png', dpi=100)


    def plot_all_data(self, folder, start_time=0, end_time=None):
        super(DataSourceFile, self).plot_all_data(folder, start_time, end_time)
        if end_time is None and self._max_time is None:
            pass
        else:
            if end_time is None:
                end_time = self._max_time
            else:
                end_time = min(end_time, self._max_time)

            for r in range(self.all_data.shape[0]):
                self.plot_filtered_data(folder, data_row=r, start_time=start_time, end_time=end_time, postfix='filtered_' + str(r))
                plt.close('all')
