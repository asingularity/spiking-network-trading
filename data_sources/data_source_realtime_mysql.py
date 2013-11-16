
from data_source import data_source

class data_source_realtime_mysql(data_source):
    def __init__(self):
        pass

    def step(self):
        self.t+=1
        # TODO - has to wait until next time step

    def get_current_time(self):
        return self.t

    def get_past_values(self, data_row, steps=1, step_size=1, order=-1):
        # how many steps into the past?
        # returns array
        pass

    def get_past_value(self,data_row,steps_back=0):
        pass

    def get_current_value(self,data_row):
        # [open,close,high,low]=mysql(['select open,close,high,low from tickdata where symbol = "' symbol '" order by data_date desc limit 1']);
        pass

    def plot_data(self, folder, data_row=0, start_time=0, end_time=-1):

        fig1 = plt.figure(figsize=(14,8))
        ax1 = fig1.add_subplot(1,1,1)

        #ax1.plot(self.all_data[data_row, start_time:end_time], '-')
        fig1.savefig(folder + '/' + self.data_names[data_row] + '.png', dpi=100)

