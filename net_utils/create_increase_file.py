


from net.net_utils.set_results_folder import results_folder

if __name__ == '__main__':
    folder = results_folder
    
    f = open(folder + '/increase.dat', 'w')
    for k in range(10000):
        f.write(str(k) + '\n')
    f.close()