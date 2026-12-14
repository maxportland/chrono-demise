"""Bake the shallow-water depth field and seamless wind slopes for Prehistoric Period Forest Clearing."""
import os
from pathlib import Path
import numpy as np
from PIL import Image


root = Path(__file__).resolve().parents[3]
source = root / "Source" / "Meadow"
cache = Path(os.environ.get("TEMP_M", root / "build" / "meadow"))


def depth_map():
    # The central meadow is a regular grid, split from (0,0) to (1,1) on each quad.
    # Read its actual vertices so the depth mask tracks the rendered shoreline.
    v = np.load(cache / "SM_Meadow.npz")["v"]
    side = round(np.sqrt(len(v)))
    xyz = v.reshape(side, side, 3)
    x = xyz[0, :, 0]
    assert np.allclose(x, xyz[:, 0, 1]) and np.all(np.diff(x) > 0)
    centers = (np.arange(1024) + .5) / 1024 * 64 - 32
    i = np.searchsorted(x, centers) - 1
    f = (centers - x[i]) / (x[i+1] - x[i])
    u, w = f[None, :], f[:, None]
    j, i = i[:, None], i[None, :]
    z = xyz[:, :, 2]
    bed = z[j, i] * (1 - np.maximum(u, w)) + z[j+1, i+1] * np.minimum(u, w)
    bed += z[j, i+1] * np.maximum(0, u-w) + z[j+1, i] * np.maximum(0, w-u)
    # 2 cm above to 18 cm below the waterline. Preserve the slope past the edge.
    return (.02 - bed) / .20


def wave_map():
    # Band-limited periodic waves. Each pair of slopes is the gradient of one
    # height field. Shorter wavelets have a broader spread of directions.
    size = 256
    rng = np.random.default_rng(5472)
    v, u = np.mgrid[:size, :size] / size
    dx = np.zeros_like(u)
    dy = np.zeros_like(v)
    for lower, upper, width, weight in [(4,10,.44,1.), (10,27,.63,.81), (26,48,.85,.37)]:
        for _ in range(24):
            heading = rng.normal(.46, width)
            frequency = rng.uniform(lower, upper)
            k, l = np.rint([frequency*np.cos(heading), frequency*np.sin(heading)])
            slope = np.cos(2*np.pi*(k*u + l*v + rng.random())) * weight / np.hypot(k, l)
            dx += k*slope
            dy += l*slope
    shelter = np.sin(2*np.pi*(u+v)) * .18 + np.cos(2*np.pi*(u-2*v+.2)) * .13
    shelter += .09*np.sin(2*np.pi*(3*u+v+.4))
    slope_scale = .145 / np.std(dx)
    return np.stack([.5 + slope_scale*dx, .5 + slope_scale*dy, .5 + shelter], axis=-1)


if __name__ == "__main__":
    for name, field in [('T_BasinDepth', depth_map()), ('T_WindSlopes', wave_map())]:
        data = np.rint(255 * field.clip(0, 1)).astype(np.uint8)
        Image.fromarray(data).save(source / (name + ".png"))
        print(name, data.shape, data.min(), data.max())
