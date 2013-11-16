# Copyright ME

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import math
import commands
import scipy.io as sio
import os
import random

from net.net_utils.set_results_folder import results_folder

def alpha(dt, pre_alpha=1.0, tau=0.7):
    #    technically, dt should extend into the past, and this function should sum over all historical spikes.
    return pre_alpha * (dt/tau) * np.exp(1 - dt/tau)


class network(object):
    def __init__(self):
        pass

    def step(self):
        pass














