# -*- coding: utf-8 -*-

import matlab.engine
from time import time
import numpy as np

def test_interface_speed(steps, use_matlab):

    lst = []
    for k in range(20000):
        lst.append(k * 1.0)

    if use_matlab:
        eng = matlab.engine.start_matlab()
        #a = matlab.double([1, 4, 9, 16, 25])
        a = matlab.double(lst)
        t1 = time()
        for step in range(steps):
            b = eng.sqrt(a)
        t2 = time()
        eng.quit()
    else:
        #a = np.array([1., 4., 9., 16., 25.])
        a = np.array(lst)
        t1 = time()
        for step in range(steps):
            b = np.sqrt(a)
        t2 = time()

    #print b
    print 'time diff: ' + str((t2 - t1) / 1000.0)


if __name__ == '__main__':
    print 'no matlab:'
    test_interface_speed(steps=100, use_matlab=False)
    print 'with matlab:'
    test_interface_speed(steps=100, use_matlab=True)

