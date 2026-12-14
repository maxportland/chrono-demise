"""Check the two saved Prehistoric Period Forest Clearing textures against the exported basin geometry."""
from PIL import Image
import numpy as np
from scipy.ndimage import binary_erosion
from centers import basins, source

regions, count, _ = basins()
codes = np.array(Image.open(source / 'T_BasinCenters.png'), dtype=int)
inflow = np.array(Image.open(source / 'T_BasinInflow.png'), dtype=float) / 255
assert inflow.shape == (*regions.shape, 3)
assert not np.any(inflow[regions == 0, 0])
scale = len(regions) // len(codes)
codes = codes.repeat(scale, axis=0).repeat(scale, axis=1)
edge = (regions > 0) & ~binary_erosion(regions > 0)

for pool in range(1, count+1):
    mask = regions == pool
    (r, g, b), = np.unique(codes[mask], axis=0)
    cx, cy = r*4 + b%4, g*4 + (b//4)%4
    assert regions[cy, cx] == pool and inflow[cy, cx, 0] == 1
    assert np.count_nonzero(inflow[mask, 0] == 1) == 1
    assert inflow[mask & edge, 0].max() < .3
    # Compare the position of three successive crests across irregular outlines.
    y, x = np.where(mask)
    radius = np.hypot(x - cx, y - cy)
    progress = inflow[mask, 0]
    fronts = [np.abs(progress - phase) < .065 for phase in (.15, .45, .74)]
    distances = [np.mean(radius[m]) for m in fronts]
    assert distances[0] > distances[1] > distances[2], (pool, distances)
    direction = inflow[mask, 1:] * 2 - 1
    toward = (cx-x)*direction[:,0] + (cy-y)*direction[:,1]
    assert all(np.median(toward[m]) > 0 for m in fronts), pool

print('Checked inward motion at three distances in', count, 'connected pools.')
