# Measurement coverage

The 10 configurations use different sampling grids. A nominal slot is a scheduled direction pair. Accepted records passed quality checks, and completion pairs are the subset used for benchmarking. The last column counts completion pairs for one incident direction.

| Configuration | Nominal slots | Accepted records | Completion pairs | Incident directions | Receivers per incidence |
| --- | ---: | ---: | ---: | ---: | ---: |
| Absorber panel · 0.5 m | 9,984 | 9,984 | 8,736 | 104 | 84 |
| PLA cube · 0.5 m | 9,984 | 9,984 | 8,736 | 104 | 84 |
| PLA cube · 0.7 m | 12,480 | 10,919 | 9,359 | 130 | 71–72 |
| Steel plate · 0.5 m | 9,984 | 9,977 | 8,730 | 104 | 81–84 |
| Steel plate · 0.7 m | 12,480 | 10,919 | 9,359 | 130 | 71–72 |
| Steel sphere (200 mm) · 0.5 m | 768 | 764 | 668 | 8 | 80–84 |
| Steel sphere (360 mm) · 0.7 m | 5,760 | 5,760 | 5,040 | 60 | 84 |
| Rectangular cardboard box · 0.5 m | 9,216 | 9,216 | 8,064 | 96 | 84 |
| Rectangular cardboard box · 0.7 m | 11,520 | 11,520 | 10,080 | 120 | 84 |
| Triangular cardboard box · 0.5 m | 9,216 | 9,215 | 8,063 | 96 | 83–84 |
| **Total** | **91,392** | **88,258** | **76,835** | | |

## Nominal angular grids

Angles are in degrees. The notation `start : step : end` includes both endpoints. Incident azimuths wrap modulo 360°. The receiver arc samples elevations −10°, 0°, 10°, 20°, 30°, 40°, 50°, and 90° at each of the 12 bottom turntable positions from 0° to 330° in 30° steps. Object-frame receiver azimuth adds the incident azimuth to the turntable angle modulo 360°.

| Configuration | Incident elevation | Incident azimuth | Nominal incident × receiver slots |
| --- | --- | --- | ---: |
| Absorber panel · 0.5 m | -35 : 10 : 35 | -90 : 15 : 90 | 104 × 96 = 9,984 |
| PLA cube · 0.5 m | -35 : 10 : 35 | -90 : 15 : 90 | 104 × 96 = 9,984 |
| PLA cube · 0.7 m | -35 : 10 : 55 | -90 : 15 : 90 | 130 × 96 = 12,480 |
| Steel plate · 0.5 m | -35 : 10 : 35 | -90 : 15 : 90 | 104 × 96 = 9,984 |
| Steel plate · 0.7 m | -35 : 10 : 55 | -90 : 15 : 90 | 130 × 96 = 12,480 |
| Steel sphere (200 mm) · 0.5 m | -35 : 10 : 35 | 0 | 8 × 96 = 768 |
| Steel sphere (360 mm) · 0.7 m | -35 : 10 : 55 | 0 : 60 : 300 | 60 × 96 = 5,760 |
| Rectangular cardboard box · 0.5 m | -35 : 10 : 35 | 0 : 30 : 330 | 96 × 96 = 9,216 |
| Rectangular cardboard box · 0.7 m | -35 : 10 : 55 | 0 : 30 : 330 | 120 × 96 = 11,520 |
| Triangular cardboard box · 0.5 m | -35 : 10 : 35 | 0 : 30 : 330 | 96 × 96 = 9,216 |

For the PLA cube and steel plate at 0.7 m, no −10° receiver records passed quality checks. The 12 measurements at the 90° receiver pole for one incident direction share a physical direction. The completion benchmark excludes those pole groups.
