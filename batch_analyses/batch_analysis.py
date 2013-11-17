# -*- coding: utf-8 -*-

import os
import datetime

from net.net_utils.set_results_folder import results_folder
from net.systems.system import System

def get_class( kls ):
    parts = kls.split('.')
    module = ".".join(parts[:-1])
    m = __import__( module )
    for comp in parts[1:]:
        m = getattr(m, comp)            
    return m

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
        self._batch_analysis_name = batch_analysis_name + str(datetime.datetime.now()).replace(' ', '_').replace(':', '_')
        
        self._data_source_classnames_list = data_source_classnames_list
        self._data_source_params_dicts_list = data_source_params_dicts_list
        
        self._algorithm_classnames_list = algorithm_classnames_list
        self._algorithm_params_dicts_list = algorithm_params_dicts_list
        
        self._interface_classnames_list = interface_classnames_list
        self._interface_params_dicts_list = interface_params_dicts_list
        
        self._max_time = max_time
        
    def run(self, ):
        '''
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
        algorithms_base = 'net.algorithms.'
        data_sources_base = 'net.data_sources.'
        interfaces_base = 'net.interfaces.'
        
        num_algorithms = len(self._algorithm_classnames_list)
        num_data_sources = len(self._data_source_classnames_list)
        num_interfaces = len(self._interface_classnames_list)
        
        os.mkdir(results_folder + '/' + self._batch_analysis_name )
        base_output_folder_name = self._batch_analysis_name 
        
        for alg_index in range(num_algorithms):
            for ds_index in range(num_data_sources):
                for int_index in range(num_interfaces):
                    # create output folder
                    output_folder_name = 'alg_' + str(alg_index) + '_ds_' + str(ds_index) + '_intf_' + str(int_index)
                    
                    # initialize data_source
                    data_source_name = self._data_source_classnames_list[ds_index]
                    data_source_params_dict = self._data_source_params_dicts_list[ds_index]
                    data_source = get_class(data_sources_base + data_source_name)(params_dict=data_source_params_dict, max_time=self._max_time)
                    
                    # initialize interface
                    interface_name = self._interface_classnames_list[int_index]
                    interface_params_dict = self._interface_params_dicts_list[int_index]
                    interface = get_class(interfaces_base + interface_name)(data_source=data_source, params_dict=interface_params_dict)
                    
                    # initialize algorithm with provided parameters
                    algorithm_name = self._algorithm_classnames_list[alg_index]
                    algorithm_params_dict = self._algorithm_params_dicts_list[alg_index]
                    algorithm = get_class(algorithms_base + algorithm_name)(data_source=data_source, params_dict=algorithm_params_dict, 
                                                                            max_time=self._max_time)
                    
                    # initialize a system(data_source, interface, algorithm, output_folder, plotting_on=True)
                    trading_sys = System(data_source, interface, algorithm, base_output_folder_name=base_output_folder_name, output_folder_name=output_folder_name)
                    
                    # run system
                    trading_sys.run()
        
        return self._batch_analysis_name
        
    def finalize_outputs(self):
        '''
        do post-analysis, such as plotting across configurations
        '''
        
