# Salon scene

The home hero is a 3D model of the salon. Everything here runs offline; the site
only downloads the result in `public/hero/salon-scene/v<n>`.

Needs Blender 5.2 with a Cycles GPU, and Python with numpy, opencv-python and
Pillow. `<work>` is any folder outside the repository.

```bash
python textures.py <work>/tex <nail bar reference image> --neon
blender -b --factory-startup -P build.py -- <work>
blender -b <work>/scene.blend -P still.py -- <out> 960 32 0 5 10
blender -b <work>/scene.blend -P bake.py -- <work> <work>/web 300
python pack.py <work> ../../public/hero/salon-scene/v<n> <n>
```

| File                    | What                                                      |
| ----------------------- | --------------------------------------------------------- |
| `rooms.py`, `shapes.py` | Geometry of the reception, hall, treatment room, nail bar |
| `palette.json`          | Materials: colour, texture, shine, light                  |
| `camera.json`           | Camera path over the scroll, Blender coordinates          |
| `build.py`              | Builds `scene.blend` with its lamps                       |
| `bake.py`               | Bakes light and reflections, writes the geometry          |
| `pack.py`               | Compresses everything for the web                         |

The posters `poster-desktop.jpg` and `poster-mobile.jpg` are the first view of
the running scene. With a production build on port 3031:

```bash
pnpm hero:scene --posters public/hero/salon-scene/v<n>
pnpm hero:scene --shots <folder>     # frame times and screenshots, 4x CPU included
```
