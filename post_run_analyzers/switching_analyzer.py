# -*- coding: utf-8 -*-

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

import numpy as np


class SwitchingAnalyzer(object):
    def __init__(self):
        '''
            something that does something (or other)
        '''

    def run_analysis(self, trading_sys, data_index=0):
        '''
            should plot on one graph:
                normalize derivative
                profit curve (modified: different color line or no line when not holding)
                others quantities such as sums of standards deviations
        '''

        intf = trading_sys._interface
        alg = trading_sys._algorithm
        #ds = trading_sys._data_source
        T = trading_sys._run_time
        self._T = T

        #original_data = ds.get_past_values(data_index, steps=T, step_size=1, order=1)
        normalized_deriv = (1.0 / alg._net._num_units) * alg._net._sum_z_store[0:T]
        ratios = intf.ratios
        ratio_times = intf.ratio_times

        [data_x, data_y] = self._get_analysis_data(trading_sys)

        fig1 = plt.figure(figsize=(30, 20))

        ax1 = fig1.add_subplot(3, 1, 1)
        ax2 = fig1.add_subplot(3, 1, 2)
        ax3 = fig1.add_subplot(3, 1, 3)

        ax1.plot(normalized_deriv, 'k-')
        ax1.axhline(y=0, color='green')
        ax1.set_ylim([-1.1, 1.1])
        ax1.set_xlim([0, T])

        ax2.plot(data_x, data_y, 'b.-')
        ax2.set_ylim([-0.1, 1.1])
        ax2.set_xlim([0, T])

        ax3.plot(ratio_times, np.cumprod(ratios), 'r.-')
        ax3.set_xlim([0, T])

        fig1.savefig(trading_sys._output_folder + '/' + 'switching_analysis.png', dpi=200)

    def _get_analysis_data(self, trading_sys):

        timescale = 20

        all_z = trading_sys._algorithm._net._z_store

        the_data_x = []
        the_data_y = []

        for t in range(timescale, self._T):
            the_data_x.append(t)
            the_data_y.append(np.std(all_z[t - timescale:t, :]))

        return [np.array(the_data_x), np.array(the_data_y)]
