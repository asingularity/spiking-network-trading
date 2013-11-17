# Copyright ME

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

from abc import ABCMeta
from abc import abstractmethod


class DataSource(object):
    __metaclass__ = ABCMeta

    def __init__(self, params_dict, max_time=None):
        self._output_folder = None
        self._max_time = max_time

    @abstractmethod
    def get_max_time(self):
        '''
            must be overridden
        '''

    @abstractmethod
    def step(self):
        '''
            must be overridden
        '''

    @abstractmethod
    def get_current_value(self, trading_index):
        '''
            must be overridden
        '''
        return 0.0

    @abstractmethod
    def get_past_value(self, data_row, steps_back=0):
        '''
        '''

    @abstractmethod
    def get_past_values(self, data_row, steps=1, step_size=1, order=-1):
        '''
        '''

    def get_future_value(self, trading_index, steps_ahead):
        '''
        not required, but if algorithm requires it (CheatingAlg for example, must override)
        '''
        return None

    def get_future_values(self, data_row, start_steps_ahead=1, steps=1, step_size=1):
        '''
        not required, but if algorithm requires it (CheatingAlg for example, must override)
        '''
        return None

    def finalize_outputs(self):
        if self._output_folder is not None:

            #self.plot_data(folder=self._output_folder, data_row=data_index, start_time=0, end_time=T, additional_data=add_data, additional_v_lines=None, postfix=pf)
            self.plot_all_data(folder=self._output_folder, start_time=0)
            
    def set_output_folder(self, output_folder):
        self._output_folder = output_folder

    def plot_data(self, folder, data_row=0, start_time=0, end_time=-1, additional_data=None, additional_v_lines=None, normalize_data=False, postfix=None):

        if postfix is None:
            postfix = ''

        fig1 = plt.figure(figsize=(20, 10))
        ax1 = fig1.add_subplot(1, 1, 1)

        ax1.plot(self.all_data[data_row, start_time:end_time], 'b-')

        if additional_data is not None:
            ax1.plot(additional_data, 'r-')

        if additional_v_lines is not None:
            for t in additional_v_lines:
                ax1.axvline(x=t, color='g')

        fig1.savefig(folder + '/' + 'DataSource' + postfix + '.png', dpi=100)

    def plot_all_data(self, folder, start_time=0, end_time=None):
        if end_time is None and self._max_time is None:
            pass
        else:
            if end_time is None:
                end_time = self._max_time
            else:
                end_time = min(end_time, self._max_time)
            
            for r in range(self.all_data.shape[0]):
                self.plot_data(folder, data_row=r, start_time=start_time, end_time=end_time, postfix=str(r))
                plt.close('all')