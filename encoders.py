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
#	guarantee minimum inter-spike distance here? need manual discarding of too soon spikes.
#	do we need to worry? we unlearn all real spikes anyways? but we still need to know what desired spike was?
#		no... problem is we need to know what current spike is for current real-time action

class derivative_encoder(object):
	def __init__(self, bandwidth=1.0/1024.0, pulse_rate=1.0/512.0, max_deriv=0.0002, data_0=0.0):
		#specify: bandwidth (BW), pulse rate (fp), uindMax (max derivative)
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
		
		
		if False:
			print 'bandwidth: '+str(bandwidth)
			print 'pulse_rate: '+str(pulse_rate)
			print 'max_deriv: '+str(max_deriv)

		
		
			print 'm: '+str(m)
			print 'bStar: '+str(bStar)
			print 'deltaStar: '+str(deltaStar)
			print 'g3: '+str(self.g3)
			print 'delta: '+str(self.delta)
			print 'g1: '+str(self.g1)
		
		self.dt = 1.0
			
		self.x = -g1*data_0
		self.z = -b
		
		self.gf1 = 0.0
		
		self.last_spike_valid = False
		
		self.encoder_t = 0
		
		
		#self.x_store = []
		
	def step(self, data):
		
		
		# gf1=0
		self.encoder_t += 1
		# [out, x_updated, z_updated]=
		# function(x_current, z_current, in, dt, gf1=0, g1, g3, b, delta)
		# 	% out- binary output, +1/-1
		# 	% x_updates - new state var x
		# 	% z_updates - updated z
		# 	% in- input
		# 	% gf1 >= 0
		# 	% g1 <> 0
		# 	% g3 > 0
		# 	% delta > 0
		# 
		# 	x_updated = (1-dt*gf1)*x_current-dt*g3*z_current
		# 	x_pred=(1-1.5*dt*gf1)*x_current-1.5*dt*g3*z_current
		# 	y_pred=x_pred+g1*in
		# 	z_updated=z_current
		# 	z_updated(y_pred>=delta)=b
		# 	z_updated(y_pred<=-delta)=-b
		# 	out=z_updated
		# 
		# 
		
		
		# print '**********DEBUG**************'
		# 		print 'g3: '+str(self.g3)
		# 		print 'delta: '+str(self.delta)
		# 		print 'g1: '+str(self.g1)
		# 		
		# 		print '*********************'
		# 		print 'data: '+str(data)
		# 		print 'self.x '+str(self.x)
		# 		print 'self.z '+str(self.z)
		# 		
		
		x_updated = (1.0 - self.dt * self.gf1) * self.x - self.dt * self.g3 * self.z
		#print 'x_updated: '+str(x_updated)
		x_pred = (1.0 - 1.5 * self.dt * self.gf1) * self.x - 1.5 * self.dt * self.g3 * self.z
		#print 'x_pred: '+str(x_pred)
		y_pred = x_pred + self.g1 * data
		#print 'y_pred: '+str(y_pred)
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
			#print 'BUY SPIKE'
			spike = True
			spike_is_buy = True
			#print self.encoder_t
			
		if self.z < 0 and z_updated > 0:
			#print 'SELL SPIKE'
			spike = True
			spike_is_buy = False
			#print self.encoder_t
			
		
		self.z = z_updated
		self.x = x_updated
		
		
		#self.x_store.append(-(1.0/self.g1)*self.x)
		
		return [spike, spike_is_buy]
		
	def prev_spike_buy_is_valid(self):
		# return True if there has been at least one spike, so we have determined spike_is_buy at least once
		
		return self.last_spike_valid
		
		
# ************ Main ************
if __name__ == "__main__":
	
	# test encoder - look at spike train vs. data
	T = 1 * 23400 #15*23400
	
	#data_source_0 = data_source_file(['ABT_21_days', 'ESRX_21_days', 'HLF_21_days', 'HOLX_21_days',
	#	'JNJ_21_days', 'MRK_21_days', 'PFE_21_days'], skip_steps=0*23400)
	
	data_source_0 = data_source_file(['ABT_21_days'], skip_steps=0*23400)
	
	data_index = 0
	
	encoder = derivative_encoder(data_0=data_source_0.get_current_value(data_index)) 
	#derivative_encoder(bandwidth=0.1, pulse_rate=0.2, max_deriv=0.2245)
	
	x_store = []
	
	for t in range(0, T):
		#[data_spike_now, previous_desired_spike_was_buy] = encoder.step(1.0) #data_source_0.get_current_value(data_index))
		[data_spike_now, previous_desired_spike_was_buy] = encoder.step(data_source_0.get_current_value(data_index))
		x_store.append(-(1.0/encoder.g1)*encoder.x)
		#print data_source_0.get_current_value(data_index)
		data_source_0.step()
		#if data_spike_now:
		#	print 'spike at '+str(t)+' type: '+str(previous_desired_spike_was_buy)
	
	#print encoder.x_store
	fig = plt.figure(figsize=(20, 10))
	ax = fig.add_subplot(1, 1, 1)
	
	computer_name = 'ibolyaszuromi'
	folder = '/Users/'+computer_name+'/sp/plots'
	
	ax.cla()

	ax.plot(x_store, 'k-')
	
	prefix = '_'
	#filename = folder + '/spikes_sr_'+str(self.target_spectral_radius)+'_randspike_'+str(self.inject_random_spikes)+'_W_offset_'+str(self.W_offset)+prefix+'.png'
	filename = folder + '/encoder' + prefix + '.png'
	fig.savefig(filename, dpi=100)
	
	
	
	data_source_0.plot_data(folder=folder, data_row=0, start_time=0, end_time=23400)
	
	
	
	
	
	
	
	
		
		
		