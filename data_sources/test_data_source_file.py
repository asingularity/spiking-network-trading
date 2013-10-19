from data_source_file import data_source_file
from net.set_results_folder import results_folder

if __name__ == '__main__':
	
	
	# has inconsistent length of data:
	#data_source_1 = data_source_file(['ABT_21_days', 'BMY_21_days', 'ESRX_21_days', 'GILD_21_days', 'HCA_21_days', 'HLF_21_days', 'HOLX_21_days',
	#	'HUM_21_days', 'JNJ_21_days', 'KERX_21_days', 'MDT_21_days', 'MRK_21_days', 'PFE_21_days', 'STJ_21_days', 'TMO_21_days', 'UNH_21_days'])		
			
	# KERX and GILD have weird data:
	#data_source_1 = data_source_file(['ABT_21_days', 'ESRX_21_days', 'GILD_21_days', 'HLF_21_days', 'HOLX_21_days',
	#	'JNJ_21_days', 'KERX_21_days', 'MRK_21_days', 'PFE_21_days'])		
	
	# consistent data
	data_source_1 = data_source_file(['transfer/SPNET_SHARE/DATA/ABT_21_days', 'transfer/SPNET_SHARE/DATA/ESRX_21_days', 'transfer/SPNET_SHARE/DATA/HLF_21_days', 'transfer/SPNET_SHARE/DATA/HOLX_21_days',
		'transfer/SPNET_SHARE/DATA/JNJ_21_days', 'transfer/SPNET_SHARE/DATA/MRK_21_days', 'transfer/SPNET_SHARE/DATA/PFE_21_days'], skip_steps=0*23400)
	
	
	#data_source_1.plot_all_data(folder='/Users/ibolyaszuromi/sp/plots/', start_time=0, end_time=-1)
	data_source_1.plot_all_data(folder=results_folder, start_time=23400*14, end_time=23400*15)
		
			
			
