# -*- coding: utf-8 -*-


class batch_analysis(object):

    def __init__(self):
        '''
        some things
        '''

    def run(self, algorithm_configurations, data_source_configurations, interface):
        '''
        runs multiple systems with every combination of different configurations.
            algorithm_configurations: specifies algorithm name and parameter combinations to run
            data_source_configurations: specifies data_source names and parameter combinations to run
            interface: what trading interface to use (this does not make sense for interface_realtime_mysql)
        '''

        # for each algorithm configuration:
            # initialize algorithm
            # for each data_source configuration:
                # initialize data_source
                # initialize interface
                # create output folder
                # initialize system(algorithm, data_source, interface, output_folder, plotting_on=True)
                # run system