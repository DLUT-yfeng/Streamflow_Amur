import xarray as xr
import matplotlib.patches as patches
import numpy as np
import geopandas as gpd
import matplotlib.pyplot as plt
import matplotlib as mpl
from matplotlib.colors import LinearSegmentedColormap, BoundaryNorm, ListedColormap
from shapely.geometry import box

case = 'Trans_M'
time = 'wet_season'
#time = 'annual'

# ==== Function: Ensure CRS exists and convert ====
def ensure_crs(gdf, target_epsg=4326):
    if gdf.crs is None:
        gdf = gdf.set_crs(epsg=target_epsg, allow_override=True)
    if gdf.crs.to_epsg() != target_epsg:
        gdf = gdf.to_crs(epsg=target_epsg)
    return gdf

# ==== Load Geospatial Data ====
basin_shp = "/gis/amur_basin.shp"
basin = gpd.read_file(basin_shp)
land = gpd.read_file("https://naturalearth.s3.amazonaws.com/10m_physical/ne_10m_land.zip")
basin = ensure_crs(basin)
land = ensure_crs(land)

# ==== Ocean Layer Construction ====
global_bounds = box(-180, -90, 180, 90)
ocean_poly = global_bounds.difference(land.unary_union.union(basin.unary_union))
ocean_gdf = gpd.GeoDataFrame(geometry=[ocean_poly], crs="EPSG:4326")

# ==== Spatial Extent ====
bounds = basin.total_bounds
xlim = [bounds[0] - 4, bounds[2] + 4]
ylim = [bounds[1] - 1, bounds[3] + 1]

# ==== Load Flow Data ====
netcdf_file = f"/Mean_flow/Amur_{time}_flow_{case}.nc"
ds = xr.open_dataset(netcdf_file)

dis = ds["q"]
lon = ds["lon"].values
lat = ds["lat"].values
lon2d, lat2d = np.meshgrid(lon, lat)
dis_values = dis.values

# ==== Custom Color Mapping ====
bounds = [0, 50, 100, 500, 1000, 2500, 5000, 10000, 15000, 20000]
colors = ['#D1E4F3', '#A5D8FF', '#4DA6FF', '#00CC99', '#66FF66', '#FFCC00', '#FF6600', '#FF3333', '#CC0000']
cmap = ListedColormap(colors)
norm = BoundaryNorm(bounds, cmap.N)

# ==== Font Configuration ====
mpl.rcParams['font.family'] = 'Arial'
mpl.rcParams['font.size'] = 11

# ==== Data Masking ==== 
normal_mask = (dis_values >= bounds[0]) & (dis_values <= bounds[-1])
over_mask = dis_values > bounds[-1]

# ==== Plotting Setup ==== 
fig, ax = plt.subplots(figsize=(8, 3))
fig.patch.set_facecolor('white')
ax.set_facecolor('white')

# ==== Background layers: Ocean, Land, Basin ==== 
ocean_gdf.plot(ax=ax, color='lightblue', edgecolor='none')
land.plot(ax=ax, color='white', edgecolor='none')

# ==== Normal flow range (discrete colors) ==== 
mesh = ax.pcolormesh(
    lon2d, lat2d,
    np.where(normal_mask, dis_values, np.nan),
    cmap=cmap, norm=norm, shading='auto'
)

# ==== Out-of-range flow (dark red) ==== 
ax.pcolormesh(
    lon2d, lat2d,
    np.where(over_mask, dis_values, np.nan),
    cmap=ListedColormap(['#800000']),
    shading='auto',
)

# ==== Basin boundary ==== 
basin.plot(ax=ax, facecolor='none', edgecolor='grey', linewidth=0.5)


ax.set_xlim(xlim)
ax.set_ylim(ylim)

# ==== Coordinate labels ==== 
xticks = [110, 120, 130, 140]
yticks = [45, 50, 55]
ax.set_xticks(xticks)
ax.set_yticks(yticks)
ax.set_xticklabels([f"{t}°" for t in xticks])
ax.set_yticklabels([f"{t}°" for t in yticks])

# ==== Colorbar Configuration ====
pos = ax.get_position()
cbar_height = pos.height
cbar_ax = fig.add_axes([pos.x1 + 0.02, pos.y0 + 0.04, 0.013, cbar_height])

# ==== Create discrete colorbar ==== 
cbar = plt.colorbar(mesh, cax=cbar_ax, boundaries=bounds, ticks=bounds)
cbar.set_ticklabels([str(t) for t in bounds])  
for label in cbar.ax.get_yticklabels():
    label.set_fontsize(10)

plt.tight_layout()
plt.show()