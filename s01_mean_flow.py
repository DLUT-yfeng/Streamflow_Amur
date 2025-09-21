import xarray as xr

# Modelling scenario: naturalized (Nat-M) and human-influenced (Trans-M)
case = 'Trans_M'

# Open dataset
ds = xr.open_dataset(f"/Streamflow/Amur_streamflow_1902_2022_{case}.nc")

flow = ds["q"]

# long-term annual_flow
annual_flow = flow.mean(dim="time")
annual_flow.to_netcdf(f"/Mean_flow/Amur_annual_flow_{case}.nc")

# Wet_season_flow
wet_season_flow = flow.sel(time=flow["time.month"].isin([5, 6, 7, 8, 9, 10]))
mean_wet_season_flow = wet_season_flow.mean(dim="time")
mean_wet_season_flow.to_netcdf(f"/Mean_flow/Amur_wet_season_flow_{case}.nc")

# Dry_season_flow
dry_season_flow = flow.sel(time=flow["time.month"].isin([1, 2, 3, 4, 11, 12]))
mean_dry_season_flow = dry_season_flow.mean(dim="time")
mean_dry_season_flow.to_netcdf(f"/Mean_flow/Amur_dry_season_flow_{case}.nc")