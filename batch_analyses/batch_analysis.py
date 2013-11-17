# -*- coding: utf-8 -*-

import os


def get_class( kls ):
    parts = kls.split('.')
    module = ".".join(parts[:-1])
    m = __import__( module )
    for comp in parts[1:]:
        m = getattr(m, comp)            
    return m

class batch_analysis(object):

    def __init__(self):
        '''
        some things
        '''

    def run(self, batch_analysis_name,
            data_source_classname, data_source_params_dict,
            algorithm_classname, algorithm_params_dicts_list, 
            interface_classname, max_time):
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

        # for each algorithm:
            # for each data_source:
                # initialize algorithm, data_source with provided parameters
                
                # initialize interface
                
                # create output folder
                
                # set output folder for algorithm and data_source
                
                # initialize a system(data_source, interface, algorithm, output_folder, plotting_on=True)
                
                # run system
        '''
                
        os.mkdir(results_folder + '/' + batch_analysis_name)
    
    def finalize_outputs(self):
        '''
        do post-analysis, such as plotting across configurations
        '''
        
