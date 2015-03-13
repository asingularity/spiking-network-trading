# -*- coding: utf-8 -*-

import matlab.engine
from time import time
import numpy as np


def test_interface_speed(steps=100, array_len=100):
    x = np.random.random(array_len)
    x_lst = matlab.double(x.tolist())

    #octave.addpath('/home/intec/Dropbox/csaba_workspace/net/experiments')
    eng = matlab.engine.start_matlab()

    #oc = oct2py.Oct2Py()

    t0 = time()
    for k in range(steps):
        the_ave = np.mean(x)
        if k % 100 == 0:
            print k

    print 'PYTHON'
    print time() - t0
    print the_ave

    t0 = time()
    for k in range(steps):
        the_ave = eng.an_m_function(x_lst)
        #the_ave = octave.an_m_function(x)
        if k % 100 == 0:
            print k

    print 'MATLAB'
    print time() - t0
    print the_ave

    eng.quit()


def test_run_algorithm():
    eng = matlab.engine.start_matlab()

    parameters = matlab.double([14])
    data_array = matlab.double([14.4, 15.5, 16.6])

    #[buy_sell_pts, first_point_buy] =
    a = eng.run_algorithm(data_array, parameters)
    a = a[0]
    buy_sell_pts = a[0:len(a)-1]
    first_point_buy = a[-1]

    #print a
    print buy_sell_pts, first_point_buy

    eng.quit()


if __name__ == '__main__':
    #test_interface_speed(steps=1000, array_len=100)
    test_run_algorithm()
