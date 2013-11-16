import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import math
import commands
import scipy.io as sio
import os

from parameterized_algorithms import parameterized_encoder_predict_alg

# alg_optimizer is a class which runs an algorithm
#    at the close of every day, finds an optimal set of parameters for previous min(N, previous_days) days.
#    user must somehow specify which parameters to be optimized
#    for optimization we use scipy.optimize

# requires parameterized_alg class
#    which standardizes the passing of new parameters
#    then we can have a parameterized_encoder_predict_alg for example, and pass that in.

class alg_optimizer(object):
    def __init__(self, p_alg):
        self.p_alg = p_alg

    def step(self):
        self.p_alg.step()

        if self.p_alg.data_source.t % 23400==0:
            pass
            # get parameter ranges from algorithm

            # run optimization for previous min(N, previous_days) days

            # update paramerers in the algorithm


if __name__ == '__main__':

    alg_0 = parameterized_encoder_predict_alg(data_source_0, trading_interface_0, data_index=data_index)