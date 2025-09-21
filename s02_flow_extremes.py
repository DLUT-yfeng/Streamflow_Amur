import xarray as xr
import numpy as np

period = '1902_1960'
case = 'Trans_M'

# Open SSI dataset
SSI_file = f"/Flow_extremes/SSI_Amur_{period}_{case}.nc"

ds_SSI = xr.open_dataset(SSI_file)

var_name = "SSI" 
SSI_data = ds_SSI[var_name]

drought_threshold = -1  # Threshold  for droughts (SSI < -1)
drought_count = (SSI_data < drought_threshold).sum(dim="time")  
drought_count.name = 'drought_count'


flood_threshold = 1 # Threshold  for floods (SSI > 1)
flood_count = (SSI_data > flood_threshold).sum(dim="time") 
flood_count.name = 'flood_count'

# Save results to NetCDF
drought_output_path = f"/Flow_extremes/Amur_{period}_droughts_{case}.nc"
drought_count.to_netcdf(drought_output_path)

flood_output_path = f"/Flow_extremes/Amur_{period}_floods_{case}.nc"
flood_count.to_netcdf(flood_output_path)

