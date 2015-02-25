# -*- coding: utf-8 -*-

import _pytave as pytave
import numpy as np
from time import time

np.random.seed(0)

if __name__ == '__main__':
    #octave.addpath('/home/intec/Dropbox/csaba_workspace/net/experiments')
    #oc = oct2py.Oct2Py()

    x = np.random.random(100)

    t0 = time()
    for k in range(1000):
        the_ave = np.mean(x)
        #if k % 10 == 0:
        #    print k

    print 'PYTHON'
    print time() - t0
    print the_ave

    t0 = time()
    for k in range(1000):
        tup = (x)
        the_ave = pytave.feval(1, 'an_m_function', tup)
        if k % 10 == 0:
            print k

    print 'OCTAVE'
    print time() - t0
    print the_ave
