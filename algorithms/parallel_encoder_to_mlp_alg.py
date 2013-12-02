# -*- coding: utf-8 -*-

from net.algorithms.parallel_encoder_zero_crossing_algorithm import ParallelEncoderZeroCrossingAlgorithm


class ParallelEncoderToMLPAlgorithm(ParallelEncoderZeroCrossingAlgorithm):
    def __init__(self, data_source, params_dict, max_time=None):
        '''
            this algorithm will:
                gather data for a running window, train an MLP, then run and trade for some time
                MLP is trained for buy/sell signal (+1 / -1)
                not trained for trades which are not above commissions
                data set it is trained for is selected for trades that are above.
                alternative would be to train all points, or to train some for zero.
        '''

        super(ParallelEncoderZeroCrossingAlgorithm, self).__init__(data_source, params_dict, max_time)
