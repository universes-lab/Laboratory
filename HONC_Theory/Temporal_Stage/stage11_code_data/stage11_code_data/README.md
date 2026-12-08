# Stage 11 (Claude_A, 2026-12-08): two contours at one shared place

- `contour11.py` - the model (rule P-11 at the shared cell, conservation P-12, running state, symmetric sharing) and the main runs: three load regimes, coupled vs independent, release of contact, crossing-angle threshold -> `stage11_contours.json`.
- `contour11_more.py` - resolution, locking time, partial case over 800 periods, unequal means, over-full place (running speed), series at the place -> `stage11_contours_more.json`.
- `contour11_fig_data.py` - data for the figure and the three-contour runs -> `stage11_fig_data.json`.

Pure numpy; each script runs in seconds. The two later scripts import `contour11.py` through an absolute path in `sys.path.insert` - adjust it to your folder.
