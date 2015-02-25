
import matlab.engine
import numpy as np
from time import time

np.random.seed(0)

if __name__ == '__main__':
    x = np.random.random(100)
    x_lst = matlab.double(x.tolist())

    #octave.addpath('/home/intec/Dropbox/csaba_workspace/net/experiments')
    eng = matlab.engine.start_matlab()

    #oc = oct2py.Oct2Py()

    t0 = time()
    for k in range(1000):
        the_ave = np.mean(x)
        if k % 100 == 0:
            print k

    print 'PYTHON'
    print time() - t0
    print the_ave

    t0 = time()
    for k in range(1000):
        the_ave = eng.an_m_function(x_lst)
        #the_ave = octave.an_m_function(x)
        if k % 100 == 0:
            print k

    print 'MATLAB'
    print time() - t0
    print the_ave

    eng.quit()

