"""Bake pool centers and travel from the shoreline toward each center. Run after the meadow mesh export."""
import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import distance_transform_edt, gaussian_filter, label
from bake import cache, depth_map, source


def basins():
    # Clip the terrain's below-zero areas to the rendered water geometry.
    pools = np.load(cache / "SM_Pools.npz")["v"].reshape(-1, 49, 3)
    mask = Image.new("L", (1024, 1024))
    pen = ImageDraw.Draw(mask)
    for pool in pools:
        boundary = (pool[1:, :2] + 32) * 16 - .5
        pen.polygon(boundary.ravel().tolist(), fill=1)
    regions, count = label((depth_map() > .1) & (np.asarray(mask) > 0))
    bank = distance_transform_edt(regions > 0)
    return regions, count, bank


def basin_centers():
    regions, count, bank = basins()
    codes = np.zeros((count + 1, 3), np.uint8)
    for k in range(1, count + 1):
        y, x = np.where(regions == k)
        # Prefer the area centroid. Pull it into open water on concave banks.
        edge = bank[y, x]
        cost = (x - x.mean())**2 + (y - y.mean())**2
        cost += 12 * np.maximum(0, .67 * edge.max() - edge)**2
        best = cost.argmin()
        i, j = x[best], y[best]
        radius = int(np.clip(np.rint(edge[best] / 4), 1, 15))
        # Two 10-bit pixel indices and four bits of clear radius in 25 cm units.
        codes[k] = [i >> 2, j >> 2, (i & 3) + 4*(j & 3) + 16*radius]
        print(k, 'center (cm)', ((i+.5)*6.25-3200, (j+.5)*6.25-3200), 'radius', radius*25)

    # Every wet pixel in a cell must resolve to the same origin, even on a thin bank.
    for block in [4, 2, 1]:
        size = 1024 // block
        grid = regions.reshape(size, block, size, block).max(axis=(1, 3))
        expanded = grid.repeat(block, axis=0).repeat(block, axis=1)
        if np.array_equal(expanded[regions > 0], regions[regions > 0]):
            break
    # Extend labels under the banks for the terrain's sub-texel edges.
    nearest = distance_transform_edt(grid == 0, return_distances=False, return_indices=True)
    return codes[grid[tuple(nearest)]]


def basin_inflow(field):
    """R is arrival progress, GB the inward surface gradient in world XY."""
    regions, count, bank = basins()
    # Decode the actual anchor that the material uses for each connected pool.
    scale = len(regions) // len(field)
    code = field.repeat(scale, axis=0).repeat(scale, axis=1).astype(float)
    cx = 4 * code[..., 0] + code[..., 2] % 4
    cy = 4 * code[..., 1] + (code[..., 2] // 4) % 4
    y, x = np.indices(regions.shape)
    radius = np.hypot(x - cx, y - cy)
    # Distance to the shore is zero at the waterline. Normalize against the
    # distance still to go so a long bank and a short bank meet at one center.
    # Smooth the distance before division to soften ridges between opposing banks.
    wet = regions > 0
    signed = np.where(wet, bank - .5, .5 - distance_transform_edt(~wet))
    edge = np.maximum(0., gaussian_filter(signed, 1.55))
    # Keep the irregular bank at the start and round off the inner contours.
    broad = gaussian_filter(signed, 5.)
    blend = np.clip(edge / 10., 0., 1.)
    edge += (broad - edge) * blend**2 * (3 - 2*blend)
    edge = np.maximum(0., edge)
    travel = np.where(wet, edge / np.maximum(edge + radius, .001), 0.)
    # The gradient rotates with each shoreline. Average it at the convergence
    # point to avoid a hard change of normal when the crest dies away.
    dy, dx = np.gradient(gaussian_filter(travel, 1.2))
    length = np.maximum(np.hypot(dx, dy), .006)
    data = np.stack((travel, .5 + .5*dx/length, .5 + .5*dy/length), axis=-1)
    assert np.count_nonzero(travel == 1.) == count
    return np.rint(255 * data.clip(0, 1)).astype(np.uint8)


if __name__ == "__main__":
    field = basin_centers()
    Image.fromarray(field).save(source / "T_BasinCenters.png")
    print("T_BasinCenters", field.shape)
    inflow = basin_inflow(field)
    Image.fromarray(inflow).save(source / "T_BasinInflow.png")
    print("T_BasinInflow", inflow.shape)
