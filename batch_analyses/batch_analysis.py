# -*- coding: utf-8 -*-

import os
import datetime
import pickle
import numpy as np

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from multiprocessing import Pool

from net.net_utils.set_results_folder import results_folder
from net.systems.system import System


def get_class(kls):
    parts = kls.split('.')
    module = ".".join(parts[:-1])
    m = __import__(module)
    for comp in parts[1:]:
        m = getattr(m, comp)
    return m


def f(input_list):
    input_list[0].run_one(input_list[1], input_list[2], input_list[3])


class BatchAnalysis(object):
    def __init__(self, batch_analysis_name,
                 data_source_classnames_list, data_source_params_dicts_list,
                 algorithm_classnames_list, algorithm_params_dicts_list,
                 interface_classnames_list, interface_params_dicts_list,
                 max_time):
        '''
            assume that data_source_classnames are in reference to net.data_sources
                            ex. 'data_source_file.DataSourceFile'
                        algorithm classnames are in reference to net.algorithms
                            ex. 'cheating_algorithm.CheatingAlgorithm'
                        interface classnames are in reference to net.interfaces
                            ex. 'interface_historical.InterfaceHistorical'
        '''
        self._batch_analysis_name = batch_analysis_name + '_' + str(datetime.datetime.now()).replace(' ', '_').replace(':', '_')

        self._data_source_classnames_list = data_source_classnames_list
        self._data_source_params_dicts_list = data_source_params_dicts_list

        self._algorithm_classnames_list = algorithm_classnames_list
        self._algorithm_params_dicts_list = algorithm_params_dicts_list

        self._interface_classnames_list = interface_classnames_list
        self._interface_params_dicts_list = interface_params_dicts_list

        self._max_time = max_time

        self.algorithms_base = 'net.algorithms.'
        self.data_sources_base = 'net.data_sources.'
        self.interfaces_base = 'net.interfaces.'

        self.base_output_folder_name = self._batch_analysis_name

    def run_one(self, alg_index, ds_index, int_index):
        # create output folder
        output_folder_name = 'alg_' + str(alg_index) + '_ds_' + str(ds_index) + '_intf_' + str(int_index)

        # initialize data_source
        data_source_name = self._data_source_classnames_list[ds_index]
        data_source_params_dict = self._data_source_params_dicts_list[ds_index]
        data_source = get_class(self.data_sources_base + data_source_name)(params_dict=data_source_params_dict, max_time=self._max_time)

        # initialize interface
        interface_name = self._interface_classnames_list[int_index]
        interface_params_dict = self._interface_params_dicts_list[int_index]
        interface = get_class(self.interfaces_base + interface_name)(data_source=data_source, params_dict=interface_params_dict)

        # initialize algorithm with provided parameters
        algorithm_name = self._algorithm_classnames_list[alg_index]
        algorithm_params_dict = self._algorithm_params_dicts_list[alg_index]
        algorithm = get_class(self.algorithms_base + algorithm_name)(data_source=data_source, params_dict=algorithm_params_dict,
                                                                max_time=self._max_time)

        # initialize a system(data_source, interface, algorithm, output_folder, plotting_on=True)
        trading_sys = System(data_source, interface, algorithm, base_output_folder_name=self.base_output_folder_name, output_folder_name=output_folder_name)

        # run system
        trading_sys.run()

    def run(self, cores=1):
        '''
        one core: 25 seconds
        four cores: 14 seconds
        eight cores: 14 seconds

        this class is for testing a single algorithm on a single data_source across algorithm parameters, given by a dict.
            so, for simplicity, let's assume you are always using a single algorithm and data_source for a batch_analysis

        is there a general way to do this? for any algorithm
        providing configurations instead of initialized algorithms and data_sources is better because:
            - saves memory to initialize when needed
            - eliminates making and testing reset() functionality for algorithms and data_sources

        runs multiple systems with every combination of different configurations.
            algorithm_configuration_list: list of lists: list of algorithm names and init parameters to run
            data_source_configuration_list: list of lists: list of data_source names and init parameters to run
            (assume step() for algorithms, data_sources is set- does not change)
            interface: what trading interface to use (this does not make sense for interface_realtime_mysql)


        '''
        assert cores > 0, 'number of cores must be greater than zero'

        num_algorithms = len(self._algorithm_classnames_list)
        num_data_sources = len(self._data_source_classnames_list)
        num_interfaces = len(self._interface_classnames_list)

        self._num_algorithms = num_algorithms
        self._num_data_sources = num_data_sources
        self._num_interfaces = num_interfaces

        os.mkdir(results_folder + '/' + self._batch_analysis_name)

        if cores == 1:
            for alg_index in range(num_algorithms):
                for ds_index in range(num_data_sources):
                    for int_index in range(num_interfaces):
                        self.run_one(alg_index, ds_index, int_index)
        else:
            self_list = []
            alg_indices = []
            ds_indices = []
            int_indices = []

            inputs_list = []

            for alg_index in range(num_algorithms):
                for ds_index in range(num_data_sources):
                    for int_index in range(num_interfaces):
                        self_list.append(self)
                        alg_indices.append(alg_index)
                        ds_indices.append(ds_index)
                        int_indices.append(int_index)

                        inputs_list.append([self, alg_index, ds_index, int_index])

            p = Pool(len(alg_indices))
            p.map(f, inputs_list)

        self._finalize_outputs()

        return self._batch_analysis_name

    def _finalize_outputs(self):
        '''
        do post-analysis, such as plotting across configurations
        plot everything in trading_stats except ratios, ratio_times

        load pickle from each system folder

        first, create a plot of variable vs. algorithm number, for each interface & data_source
        '''

        vars_to_plot = ['num_rt_trades', 'mean_ratios', 'prod_ratios', 'median_ratios', 'max_ratios',
                        'min_ratios', 'prop_ratios_greater_than_one', 'prop_ratios_less_than_one',
                        'prop_ratios_equal_to_one', 'mean_holding_time', 'median_holding_time']
        #num_plots_per_ds_intf_pair = len(vars_to_plot)

        plots_output_folder = results_folder + '/' + self._batch_analysis_name + '/batch_output_plots'
        os.mkdir(plots_output_folder)

        for ds_index in range(self._num_data_sources):
            for int_index in range(self._num_interfaces):

                data_to_plot = {}
                for var in vars_to_plot:
                    data_to_plot[var] = []

                for alg_index in range(self._num_algorithms):
                    run_foldername = 'alg_' + str(alg_index) + '_ds_' + str(ds_index) + '_intf_' + str(int_index)
                    f = open(results_folder + '/' + self._batch_analysis_name + '/' + run_foldername + '/trading_stats.dat', 'r')
                    trading_stats = pickle.load(f)
                    f.close()

                    if trading_stats is not None:
                        for var in vars_to_plot:
                            data_to_plot[var].append(trading_stats[var])

                for var in vars_to_plot:
                    if len(data_to_plot[var]) > 0:
                        fig1 = plt.figure(figsize=(10, 10))
                        ax1 = fig1.add_subplot(1, 1, 1)
                        ax1.plot(data_to_plot[var], 'r.-')
                        plt.gca().get_yaxis().get_major_formatter().set_useOffset(False)
                        ax1.set_title(var + ', ds: ' + str(ds_index) + ', intf: ' + str(int_index))
                        #ax1.axhline(y=1.0)
                        ax1.set_xlim([-1, self._num_algorithms])

                        data_np = np.array(data_to_plot[var])
                        y_range = np.amax(data_np) - np.amin(data_np)
                        ax1.set_ylim([np.amin(data_np) - 0.05 * y_range, np.amax(data_np) + 0.05 * y_range])

                        file_name = var + '_ds_' + str(ds_index) + '_inf_' + str(int_index)
                        fig1.savefig(plots_output_folder + '/' + file_name + '.png', dpi=100)
                        plt.close('all')
