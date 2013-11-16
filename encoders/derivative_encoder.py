import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

from data_sources import data_source_file

# ************ derivative encoder ************

# level=8
# dts=256
# fp=1/512
# Nday=3
# dtcut=128
# BW=fp/2
# dtp=108 (prediction time)
# uindMax=0.0002


# BW = 0.1 Hz
# fp = 0.2 Hz
# uindMax = |uin(t) / dt| max < 0.2245 V/sec
#
# b = 1
# g1 = 1
#
# m = (1-BW/fp) = 0.5
# bStar=uindMax/m = 0.4491
# deltaStar = bStar/(4*fp) = 0.5613
#
# g3 = g1 * (bStar / b) = 0.4491
# delta = g1 * deltaStar = 0.5613

# TODO
#    guarantee minimum inter-spike distance here? need manual discarding of too soon spikes.
#    do we need to worry? we unlearn all real spikes anyways? but we still need to know what desired spike was?
#        no... problem is we need to know what current spike is for current real-time action

class derivative_encoder(object):
    def __init__(self, bandwidth=1.0/1024.0, pulse_rate=1.0/512.0, max_deriv=0.0002, data_0=0.0):
        BW = bandwidth
        fp = pulse_rate
        uindMax = max_deriv

        # BW = 0.1 Hz
        # fp = 0.2 Hz
        # uindMax = |uin(t) / dt| max < 0.2245 V/sec

        b = 1.0
        g1 = 19.5312
        self.g1 = g1
        self.b = b

        m = (1-BW/fp) # = 0.5
        bStar=uindMax/m # = 0.4491
        deltaStar = bStar/(4*fp) #= 0.5613
        #
        self.g3 = g1 * (bStar / b) # = 0.4491
        self.delta = g1 * deltaStar # = 0.5613

        self.dt = 1.0

        self.x = -g1*data_0
        self.z = -b

        self.gf1 = 0.0

        self.last_spike_valid = False

        self.encoder_t = 0

    def step(self, data):

        self.encoder_t += 1

        x_updated = (1.0 - self.dt * self.gf1) * self.x - self.dt * self.g3 * self.z
        x_pred = (1.0 - 1.5 * self.dt * self.gf1) * self.x - 1.5 * self.dt * self.g3 * self.z
        y_pred = x_pred + self.g1 * data
        z_updated = self.z

        spike = False
        spike_is_buy = False

        if y_pred >= self.delta:
            z_updated = self.b
            self.last_spike_valid = True

        if y_pred <= -self.delta:
            z_updated = -self.b
            self.last_spike_valid = True

        out=z_updated

        if self.z > 0 and z_updated < 0:
            spike = True
            spike_is_buy = True

        if self.z < 0 and z_updated > 0:
            spike = True
            spike_is_buy = False


        self.z = z_updated
        self.x = x_updated

        return [spike, spike_is_buy]

    def prev_spike_buy_is_valid(self):
    '''
    return True if there has been at least one spike, so we have determined spike_is_buy at least once
    '''

        return self.last_spike_valid









