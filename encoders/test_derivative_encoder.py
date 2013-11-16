
from derivative_encoder import derivative_encoder


# ************ Main ************
if __name__ == "__main__":

    T = 1 * 23400 #15*23400

    data_source_0 = data_source_file(['ABT_21_days'], skip_steps=0*23400)

    data_index = 0

    encoder = derivative_encoder(data_0=data_source_0.get_current_value(data_index))
    #derivative_encoder(bandwidth=0.1, pulse_rate=0.2, max_deriv=0.2245)

    x_store = []

    for t in range(0, T):
        [data_spike_now, previous_desired_spike_was_buy] = encoder.step(data_source_0.get_current_value(data_index))
        x_store.append(-(1.0/encoder.g1)*encoder.x)
        data_source_0.step()

    fig = plt.figure(figsize=(20, 10))
    ax = fig.add_subplot(1, 1, 1)

    computer_name = 'ibolyaszuromi'
    folder = '/Users/'+computer_name+'/sp/plots'

    ax.cla()

    ax.plot(x_store, 'k-')

    prefix = '_'
    filename = folder + '/encoder' + prefix + '.png'
    fig.savefig(filename, dpi=100)



    data_source_0.plot_data(folder=folder, data_row=0, start_time=0, end_time=-1)


