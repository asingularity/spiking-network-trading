import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np


class vectorized_derivative_encoder(object):
    def __init__(self, num_units=1, bandwidth=1.0/1024.0, pulse_rate=1.0/512.0, max_deriv=0.0002, data_0=0.0):
        BW = bandwidth
        fp = pulse_rate
        uindMax = max_deriv

        # vectorized state variables:
        #    x, z
        # parameters (one only):
        #    gf1, g3, z, x, g1


        b = 1.0
        g1 = 19.5312
        self.g1 = g1
        self.b = b

        m = (1-BW/fp) # = 0.5
        bStar=uindMax/m # = 0.4491
        self.bStar = bStar
        deltaStar = bStar/(4*fp) #= 0.5613
        #
        self.g3 = g1 * (bStar / b) # = 0.4491
        self.delta = g1 * deltaStar # = 0.5613

        self.dt = 1.0

        self.x = -g1 * data_0 * np.ones(num_units)
        self.z = -b * np.ones(num_units)

        self.spike = np.zeros(num_units)
        self.spike_is_buy = np.zeros(num_units)
        self.z_updated = self.z.copy()

        self.gf1 = 0.0

        self.last_spike_valid = np.zeros(num_units)

        self.encoder_t = 0

    def step(self, data):

        self.encoder_t += 1

        x_updated = (1.0 - self.dt * self.gf1) * self.x - self.dt * self.g3 * self.z
        x_pred = (1.0 - 1.5 * self.dt * self.gf1) * self.x - 1.5 * self.dt * self.g3 * self.z
        y_pred = x_pred + self.g1 * data
        self.z_updated[:] = self.z[:]

        self.spike[:] = 0
        self.spike_is_buy[:] = 0

        self.z_updated[np.nonzero(y_pred >= self.delta)] = self.b
        self.last_spike_valid[np.nonzero(y_pred >= self.delta)] = 1
        self.z_updated[np.nonzero(y_pred <= -self.delta)] = -self.b
        self.last_spike_valid[np.nonzero(y_pred <= -self.delta)] = 1

        out = self.z_updated

        self.spike[np.nonzero(np.logical_and(self.z > 0, self.z_updated < 0))] = 1
        self.spike_is_buy[np.nonzero(np.logical_and(self.z > 0, self.z_updated < 0))] = 1

        self.spike[np.nonzero(np.logical_and(self.z < 0, self.z_updated > 0))] = 1
        self.spike_is_buy[np.nonzero(np.logical_and(self.z < 0, self.z_updated > 0))] = 0

        self.z[:] = self.z_updated[:]
        self.x[:] = x_updated[:]

        return [self.x, self.z, self.spike, self.spike_is_buy]

    def prev_spike_buy_is_valid(self):
        '''
        return True if there has been at least one spike, so we have determined spike_is_buy at least once
        '''

        return self.last_spike_valid









