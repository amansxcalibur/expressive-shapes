from ..geometry.corner_rounding import CornerRounding

SHARP = CornerRounding()
VALLEY = CornerRounding(radius=0.2, smoothing=0.7)
SMALL_ROUND = CornerRounding(radius=0.1)
ROUND = CornerRounding(radius=0.2)
SEMI_MEDIUM_ROUND = CornerRounding(radius=0.3)
MEDIUM_ROUND = CornerRounding(radius=0.4)
LARGE_ROUND = CornerRounding(radius=0.6)
FULL_ROUND = CornerRounding(radius=1.0)

circle = [
    ((0.10, 0.10), FULL_ROUND),
    ((0.90, 0.10), FULL_ROUND),
    ((0.90, 0.90), FULL_ROUND),
    ((0.10, 0.90), FULL_ROUND),
]

oval = [
    ((0.287, 0.287), LARGE_ROUND),
    ((0.556, 0.130), MEDIUM_ROUND),
    ((0.856, 0.144), ROUND),  # top right
    ((0.870, 0.444), MEDIUM_ROUND),
    ((0.713, 0.713), LARGE_ROUND),
    ((0.444, 0.870), MEDIUM_ROUND),
    ((0.144, 0.856), ROUND),  # bottom left
    ((0.130, 0.556), MEDIUM_ROUND),
]

pill = [
    ((0.00, 0.55), MEDIUM_ROUND),
    ((0.55, 0.00), MEDIUM_ROUND),
    ((1.00, 0.45), MEDIUM_ROUND),
    ((0.45, 1.00), MEDIUM_ROUND),
]

semicircle = [
    ((0.90, 0.70), SMALL_ROUND),
    ((0.10, 0.70), SMALL_ROUND),
    ((0.10, 0.25), LARGE_ROUND),
    ((0.90, 0.25), LARGE_ROUND),
]

square = [
    ((0.10, 0.10), ROUND),
    ((0.90, 0.10), ROUND),
    ((0.90, 0.90), ROUND),
    ((0.10, 0.90), ROUND),
]

slanted = [
    ((0.15, 0.10), ROUND),
    ((0.95, 0.10), ROUND),
    ((0.85, 0.90), ROUND),
    ((0.05, 0.90), ROUND),
]

arch = [
    ((0.10, 0.10), FULL_ROUND),
    ((0.90, 0.10), FULL_ROUND),
    ((0.90, 0.90), SMALL_ROUND),
    ((0.10, 0.90), SMALL_ROUND),
]

fan = [
    ((0.90, 0.90), ROUND),
    ((0.10, 0.90), ROUND),
    ((0.10, 0.10), ROUND),
    ((0.90, 0.10), LARGE_ROUND),
]

triangle = [
    ((0.425, 0.150), ROUND),  # top
    ((0.575, 0.150), ROUND),
    ((0.900, 0.750), ROUND),  # right
    ((0.800, 0.850), ROUND),
    ((0.200, 0.850), ROUND),  # left
    ((0.100, 0.750), ROUND),
]

arrow = [
    ((0.50, 0.80), VALLEY),
    ((0.25, 0.90), ROUND),  # left
    ((0.10, 0.75), ROUND),
    ((0.40, 0.15), ROUND),  # top
    ((0.60, 0.15), ROUND),
    ((0.90, 0.75), ROUND),  # right
    ((0.75, 0.90), ROUND),
]

DIAMOND_ROUNDING = CornerRounding(radius=0.15)
diamond = [
    ((0.50, 0.00), DIAMOND_ROUNDING),
    ((0.85, 0.50), DIAMOND_ROUNDING),
    ((0.50, 1.00), DIAMOND_ROUNDING),
    ((0.15, 0.50), DIAMOND_ROUNDING),
]

shield = [
    ((0.14, 0.13), SMALL_ROUND),  # top left
    ((0.86, 0.13), SMALL_ROUND),  # top right
    ((0.86, 0.49), SMALL_ROUND),  # side
    ((0.50, 0.94), SMALL_ROUND),  # tip
    ((0.14, 0.49), SMALL_ROUND),  # side
]

PENTAGON_ROUNDING = CornerRounding(radius=0.12)
pentagon = [
    ((0.500, 0.100), PENTAGON_ROUNDING),
    ((0.920, 0.400), PENTAGON_ROUNDING),
    ((0.750, 0.875), PENTAGON_ROUNDING),
    ((0.250, 0.875), PENTAGON_ROUNDING),
    ((0.080, 0.400), PENTAGON_ROUNDING),
]

GEM_ROUNDING = CornerRounding(radius=0.12)
gem = [
    ((0.500, 0.100), GEM_ROUNDING),
    ((0.815, 0.300), GEM_ROUNDING),
    ((0.875, 0.715), GEM_ROUNDING),
    ((0.500, 0.900), GEM_ROUNDING),
    ((0.125, 0.715), GEM_ROUNDING),
    ((0.185, 0.300), GEM_ROUNDING),
]

clamshell = [
    ((0.20, 0.20), SMALL_ROUND),
    ((0.80, 0.20), SMALL_ROUND),
    ((1.00, 0.50), SMALL_ROUND),
    ((0.80, 0.80), SMALL_ROUND),
    ((0.20, 0.80), SMALL_ROUND),
    ((0.00, 0.50), SMALL_ROUND),
]

star = [
    ((0.500, 0.072), SHARP),  # top spike
    ((0.625, 0.373), VALLEY),
    ((0.950, 0.399), SHARP),  # right spike
    ((0.702, 0.611), VALLEY),
    ((0.778, 0.927), SHARP),  # bottom right
    ((0.500, 0.758), VALLEY),
    ((0.222, 0.927), SHARP),  # bottom left
    ((0.298, 0.611), VALLEY),
    ((0.050, 0.399), SHARP),  # left spike
    ((0.375, 0.373), VALLEY),
]

cookie_4 = [
    ((0.50, 0.20), ROUND),  # valley
    ((0.70, 0.10), ROUND),
    ((0.90, 0.30), ROUND),
    ((0.80, 0.50), ROUND),  # valley
    ((0.90, 0.70), ROUND),
    ((0.70, 0.90), ROUND),
    ((0.50, 0.80), ROUND),  # valley
    ((0.30, 0.90), ROUND),
    ((0.10, 0.70), ROUND),
    ((0.20, 0.50), ROUND),  # valley
    ((0.10, 0.30), ROUND),
    ((0.30, 0.10), ROUND),
]

cookie_6 = [
    ((0.500, 0.025), ROUND),  # peak, 0 degrees
    ((0.675, 0.197), ROUND),  # valley, 30 degrees
    ((0.912, 0.262), ROUND),  # peak, 60 degrees
    ((0.850, 0.500), ROUND),  # valley, 90 degrees
    ((0.912, 0.738), ROUND),  # peak, 120 degrees
    ((0.675, 0.803), ROUND),  # valley, 150 degrees
    ((0.500, 0.976), ROUND),  # peak, 180 degrees
    ((0.325, 0.803), ROUND),  # valley, 210 degrees
    ((0.088, 0.738), ROUND),  # peak, 240 degrees
    ((0.150, 0.500), ROUND),  # valley, 270 degrees
    ((0.088, 0.262), ROUND),  # peak, 300 degrees
    ((0.325, 0.197), ROUND),  # valley, 330 degrees
]

cookie_7 = [
    ((0.500, 0.028), ROUND),  # peak, 0 degrees
    ((0.654, 0.179), ROUND),  # valley, 25.7 degrees
    ((0.869, 0.205), ROUND),  # peak, 51.4 degrees
    ((0.847, 0.421), ROUND),  # valley, 77.1 degrees
    ((0.961, 0.605), ROUND),  # peak, 102.9 degrees
    ((0.778, 0.722), ROUND),  # valley, 128.6 degrees
    ((0.705, 0.926), ROUND),  # peak, 154.3 degrees
    ((0.500, 0.856), ROUND),  # valley, 180 degrees
    ((0.295, 0.926), ROUND),  # peak, 205.7 degrees
    ((0.222, 0.722), ROUND),  # valley, 231.4 degrees
    ((0.039, 0.605), ROUND),  # peak, 257.1 degrees
    ((0.153, 0.421), ROUND),  # valley, 282.9 degrees
    ((0.131, 0.205), ROUND),  # peak, 308.6 degrees
    ((0.346, 0.179), ROUND),  # valley, 334.3 degrees
]

cookie_8 = [
    ((0.500, 0.050), ROUND),  # peak, 0 degrees
    ((0.622, 0.204), ROUND),  # valley, 22.5 degrees
    ((0.818, 0.182), ROUND),  # peak, 45 degrees
    ((0.796, 0.378), ROUND),  # valley, 67.5 degrees
    ((0.950, 0.500), ROUND),  # peak, 90 degrees
    ((0.796, 0.622), ROUND),  # valley, 112.5 degrees
    ((0.818, 0.818), ROUND),  # peak, 135 degrees
    ((0.622, 0.796), ROUND),  # valley, 157.5 degrees
    ((0.500, 0.950), ROUND),  # peak, 180 degrees
    ((0.378, 0.796), ROUND),  # valley, 202.5 degrees
    ((0.182, 0.818), ROUND),  # peak, 225 degrees
    ((0.204, 0.622), ROUND),  # valley, 247.5 degrees
    ((0.050, 0.500), ROUND),  # peak, 270 degrees
    ((0.204, 0.378), ROUND),  # valley, 292.5 degrees
    ((0.182, 0.182), ROUND),  # peak, 315 degrees
    ((0.378, 0.204), ROUND),  # valley, 337.5 degrees
]

cookie_9 = [
    ((0.500, 0.025), ROUND),  # peak, 0 degrees
    ((0.630, 0.143), ROUND),  # valley, 20 degrees
    ((0.805, 0.136), ROUND),  # peak, 40 degrees
    ((0.829, 0.310), ROUND),  # valley, 60 degrees
    ((0.968, 0.418), ROUND),  # peak, 80 degrees
    ((0.874, 0.566), ROUND),  # valley, 100 degrees
    ((0.911, 0.737), ROUND),  # peak, 120 degrees
    ((0.744, 0.791), ROUND),  # valley, 140 degrees
    ((0.662, 0.946), ROUND),  # peak, 160 degrees
    ((0.500, 0.880), ROUND),  # valley, 180 degrees
    ((0.338, 0.946), ROUND),  # peak, 200 degrees
    ((0.256, 0.791), ROUND),  # valley, 220 degrees
    ((0.089, 0.738), ROUND),  # peak, 240 degrees
    ((0.126, 0.566), ROUND),  # valley, 260 degrees
    ((0.032, 0.418), ROUND),  # peak, 280 degrees
    ((0.171, 0.310), ROUND),  # valley, 300 degrees
    ((0.195, 0.136), ROUND),  # peak, 320 degrees
    ((0.370, 0.143), ROUND),  # valley, 340 degrees
]

cookie_12 = [
    ((0.500, 0.050), ROUND),  # peak, 0 degrees
    ((0.593, 0.152), ROUND),  # valley, 15 degrees
    ((0.725, 0.110), ROUND),  # peak, 30 degrees
    ((0.755, 0.245), ROUND),  # valley, 45 degrees
    ((0.890, 0.275), ROUND),  # peak, 60 degrees
    ((0.848, 0.407), ROUND),  # valley, 75 degrees
    ((0.950, 0.500), ROUND),  # peak, 90 degrees
    ((0.848, 0.593), ROUND),  # valley, 105 degrees
    ((0.890, 0.725), ROUND),  # peak, 120 degrees
    ((0.755, 0.755), ROUND),  # valley, 135 degrees
    ((0.725, 0.890), ROUND),  # peak, 150 degrees
    ((0.593, 0.848), ROUND),  # valley, 165 degrees
    ((0.500, 0.950), ROUND),  # peak, 180 degrees
    ((0.407, 0.848), ROUND),  # valley, 195 degrees
    ((0.275, 0.890), ROUND),  # peak, 210 degrees
    ((0.245, 0.755), ROUND),  # valley, 225 degrees
    ((0.110, 0.725), ROUND),  # peak, 240 degrees
    ((0.152, 0.593), ROUND),  # valley, 255 degrees
    ((0.050, 0.500), ROUND),  # peak, 270 degrees
    ((0.152, 0.407), ROUND),  # valley, 285 degrees
    ((0.110, 0.275), ROUND),  # peak, 300 degrees
    ((0.245, 0.245), ROUND),  # valley, 315 degrees
    ((0.275, 0.110), ROUND),  # peak, 330 degrees
    ((0.407, 0.152), ROUND),  # valley, 345 degrees
]

VERY_SUNNY_ROUNDING = CornerRounding(radius=0.075)
very_sunny = [
    ((0.500, 0.050), VERY_SUNNY_ROUNDING),  # peak, 0 degrees
    ((0.622, 0.204), VERY_SUNNY_ROUNDING),  # valley, 22.5 degrees
    ((0.818, 0.182), VERY_SUNNY_ROUNDING),  # peak, 45 degrees
    ((0.796, 0.378), VERY_SUNNY_ROUNDING),  # valley, 67.5 degrees
    ((0.950, 0.500), VERY_SUNNY_ROUNDING),  # peak, 90 degrees
    ((0.796, 0.622), VERY_SUNNY_ROUNDING),  # valley, 112.5 degrees
    ((0.818, 0.818), VERY_SUNNY_ROUNDING),  # peak, 135 degrees
    ((0.622, 0.796), VERY_SUNNY_ROUNDING),  # valley, 157.5 degrees
    ((0.500, 0.950), VERY_SUNNY_ROUNDING),  # peak, 180 degrees
    ((0.378, 0.796), VERY_SUNNY_ROUNDING),  # valley, 202.5 degrees
    ((0.182, 0.818), VERY_SUNNY_ROUNDING),  # peak, 225 degrees
    ((0.204, 0.622), VERY_SUNNY_ROUNDING),  # valley, 247.5 degrees
    ((0.050, 0.500), VERY_SUNNY_ROUNDING),  # peak, 270 degrees
    ((0.204, 0.378), VERY_SUNNY_ROUNDING),  # valley, 292.5 degrees
    ((0.182, 0.182), VERY_SUNNY_ROUNDING),  # peak, 315 degrees
    ((0.378, 0.204), VERY_SUNNY_ROUNDING),  # valley, 337.5 degrees
]

SUNNY_ROUNDING = CornerRounding(radius=0.05)
sunny = [
    ((0.500, 0.050), SUNNY_ROUNDING),  # peak, 0 degrees
    ((0.640, 0.160), SUNNY_ROUNDING),  # valley, 22.5 degrees
    ((0.818, 0.182), SUNNY_ROUNDING),  # peak, 45 degrees
    ((0.840, 0.360), SUNNY_ROUNDING),  # valley, 67.5 degrees
    ((0.950, 0.500), SUNNY_ROUNDING),  # peak, 90 degrees
    ((0.840, 0.640), SUNNY_ROUNDING),  # valley, 112.5 degrees
    ((0.818, 0.818), SUNNY_ROUNDING),  # peak, 135 degrees
    ((0.640, 0.840), SUNNY_ROUNDING),  # valley, 157.5 degrees
    ((0.500, 0.950), SUNNY_ROUNDING),  # peak, 180 degrees
    ((0.360, 0.840), SUNNY_ROUNDING),  # valley, 202.5 degrees
    ((0.182, 0.818), SUNNY_ROUNDING),  # peak, 225 degrees
    ((0.160, 0.640), SUNNY_ROUNDING),  # valley, 247.5 degrees
    ((0.050, 0.500), SUNNY_ROUNDING),  # peak, 270 degrees
    ((0.160, 0.360), SUNNY_ROUNDING),  # valley, 292.5 degrees
    ((0.182, 0.182), SUNNY_ROUNDING),  # peak, 315 degrees
    ((0.360, 0.160), SUNNY_ROUNDING),  # valley, 337.5 degrees
]

BOOM_ROUNDING = CornerRounding(radius=0.005)
burst = [
    ((0.500, 0.075), BOOM_ROUNDING),
    ((0.577, 0.214), BOOM_ROUNDING),  # valley
    ((0.712, 0.132), BOOM_ROUNDING),
    ((0.710, 0.290), BOOM_ROUNDING),  # valley
    ((0.868, 0.287), BOOM_ROUNDING),
    ((0.786, 0.423), BOOM_ROUNDING),  # valley
    ((0.925, 0.500), BOOM_ROUNDING),
    ((0.786, 0.577), BOOM_ROUNDING),  # valley
    ((0.868, 0.712), BOOM_ROUNDING),
    ((0.710, 0.710), BOOM_ROUNDING),  # valley
    ((0.712, 0.868), BOOM_ROUNDING),
    ((0.577, 0.786), BOOM_ROUNDING),  # valley
    ((0.500, 0.925), BOOM_ROUNDING),
    ((0.423, 0.786), BOOM_ROUNDING),  # valley
    ((0.287, 0.868), BOOM_ROUNDING),
    ((0.290, 0.710), BOOM_ROUNDING),  # valley
    ((0.132, 0.713), BOOM_ROUNDING),
    ((0.214, 0.577), BOOM_ROUNDING),  # valley
    ((0.075, 0.500), BOOM_ROUNDING),
    ((0.214, 0.423), BOOM_ROUNDING),  # valley
    ((0.132, 0.287), BOOM_ROUNDING),
    ((0.290, 0.290), BOOM_ROUNDING),  # valley
    ((0.287, 0.132), BOOM_ROUNDING),
    ((0.423, 0.214), BOOM_ROUNDING),  # valley
]

SOFT_BURST_ROUNDING = CornerRounding(radius=0.045)
soft_burst = [
    ((0.500, 0.033), SOFT_BURST_ROUNDING),
    ((0.599, 0.196), SOFT_BURST_ROUNDING),  # valley
    ((0.774, 0.122), SOFT_BURST_ROUNDING),
    ((0.759, 0.312), SOFT_BURST_ROUNDING),  # valley
    ((0.944, 0.356), SOFT_BURST_ROUNDING),
    ((0.820, 0.500), SOFT_BURST_ROUNDING),  # valley
    ((0.944, 0.644), SOFT_BURST_ROUNDING),
    ((0.759, 0.688), SOFT_BURST_ROUNDING),  # valley
    ((0.774, 0.878), SOFT_BURST_ROUNDING),
    ((0.599, 0.804), SOFT_BURST_ROUNDING),  # valley
    ((0.500, 0.967), SOFT_BURST_ROUNDING),
    ((0.401, 0.804), SOFT_BURST_ROUNDING),  # valley
    ((0.226, 0.878), SOFT_BURST_ROUNDING),
    ((0.241, 0.688), SOFT_BURST_ROUNDING),  # valley
    ((0.056, 0.644), SOFT_BURST_ROUNDING),
    ((0.180, 0.500), SOFT_BURST_ROUNDING),  # valley
    ((0.056, 0.356), SOFT_BURST_ROUNDING),
    ((0.241, 0.312), SOFT_BURST_ROUNDING),  # valley
    ((0.226, 0.122), SOFT_BURST_ROUNDING),
    ((0.401, 0.196), SOFT_BURST_ROUNDING),  # valley
]

boom = [
    ((0.500, 0.040), BOOM_ROUNDING),
    ((0.536, 0.331), BOOM_ROUNDING),  # valley
    ((0.687, 0.080), BOOM_ROUNDING),
    ((0.602, 0.360), BOOM_ROUNDING),  # valley
    ((0.842, 0.192), BOOM_ROUNDING),
    ((0.650, 0.413), BOOM_ROUNDING),  # valley
    ((0.937, 0.358), BOOM_ROUNDING),
    ((0.672, 0.482), BOOM_ROUNDING),  # valley
    ((0.957, 0.548), BOOM_ROUNDING),
    ((0.665, 0.554), BOOM_ROUNDING),  # valley
    ((0.898, 0.730), BOOM_ROUNDING),
    ((0.629, 0.616), BOOM_ROUNDING),  # valley
    ((0.770, 0.872), BOOM_ROUNDING),
    ((0.570, 0.658), BOOM_ROUNDING),  # valley
    ((0.596, 0.950), BOOM_ROUNDING),
    ((0.500, 0.673), BOOM_ROUNDING),  # valley
    ((0.404, 0.950), BOOM_ROUNDING),
    ((0.430, 0.658), BOOM_ROUNDING),  # valley
    ((0.230, 0.872), BOOM_ROUNDING),
    ((0.371, 0.616), BOOM_ROUNDING),  # valley
    ((0.102, 0.730), BOOM_ROUNDING),
    ((0.335, 0.554), BOOM_ROUNDING),  # valley
    ((0.043, 0.548), BOOM_ROUNDING),
    ((0.328, 0.482), BOOM_ROUNDING),  # valley
    ((0.063, 0.358), BOOM_ROUNDING),
    ((0.350, 0.413), BOOM_ROUNDING),  # valley
    ((0.158, 0.192), BOOM_ROUNDING),
    ((0.398, 0.360), BOOM_ROUNDING),  # valley
    ((0.313, 0.080), BOOM_ROUNDING),
    ((0.464, 0.331), BOOM_ROUNDING),  # valley
]

SOFT_BOOM_ROUNDING = CornerRounding(radius=0.032)
soft_boom = [
    ((0.447, 0.148), ROUND),
    ((0.500, 0.031), SOFT_BOOM_ROUNDING),  # tip
    ((0.553, 0.148), ROUND),
    ((0.547, 0.264), SHARP),  # valley
    ((0.586, 0.155), ROUND),
    ((0.680, 0.067), SOFT_BOOM_ROUNDING),  # tip
    ((0.684, 0.195), ROUND),
    ((0.633, 0.300), SHARP),  # valley
    ((0.711, 0.214), ROUND),
    ((0.832, 0.168), SOFT_BOOM_ROUNDING),  # tip
    ((0.786, 0.289), ROUND),
    ((0.700, 0.367), SHARP),  # valley
    ((0.805, 0.316), ROUND),
    ((0.933, 0.320), SOFT_BOOM_ROUNDING),  # tip
    ((0.845, 0.414), ROUND),
    ((0.736, 0.453), SHARP),  # valley
    ((0.852, 0.447), ROUND),
    ((0.969, 0.500), SOFT_BOOM_ROUNDING),  # tip
    ((0.852, 0.553), ROUND),
    ((0.736, 0.547), SHARP),  # valley
    ((0.845, 0.586), ROUND),
    ((0.933, 0.680), SOFT_BOOM_ROUNDING),  # tip
    ((0.805, 0.684), ROUND),
    ((0.700, 0.633), SHARP),  # valley
    ((0.786, 0.711), ROUND),
    ((0.832, 0.832), SOFT_BOOM_ROUNDING),  # tip
    ((0.711, 0.786), ROUND),
    ((0.633, 0.700), SHARP),  # valley
    ((0.684, 0.805), ROUND),
    ((0.680, 0.933), SOFT_BOOM_ROUNDING),  # tip
    ((0.586, 0.845), ROUND),
    ((0.547, 0.736), SHARP),  # valley
    ((0.553, 0.852), ROUND),
    ((0.500, 0.969), SOFT_BOOM_ROUNDING),  # tip
    ((0.447, 0.852), ROUND),
    ((0.453, 0.736), SHARP),  # valley
    ((0.414, 0.845), ROUND),
    ((0.320, 0.933), SOFT_BOOM_ROUNDING),  # tip
    ((0.316, 0.805), ROUND),
    ((0.367, 0.700), SHARP),  # valley
    ((0.289, 0.786), ROUND),
    ((0.168, 0.832), SOFT_BOOM_ROUNDING),  # tip
    ((0.214, 0.711), ROUND),
    ((0.300, 0.633), SHARP),  # valley
    ((0.195, 0.684), ROUND),
    ((0.067, 0.680), SOFT_BOOM_ROUNDING),  # tip
    ((0.155, 0.586), ROUND),
    ((0.264, 0.547), SHARP),  # valley
    ((0.148, 0.553), ROUND),
    ((0.031, 0.500), SOFT_BOOM_ROUNDING),  # tip
    ((0.148, 0.447), ROUND),
    ((0.264, 0.453), SHARP),  # valley
    ((0.155, 0.414), ROUND),
    ((0.067, 0.320), SOFT_BOOM_ROUNDING),  # tip
    ((0.195, 0.316), ROUND),
    ((0.300, 0.367), SHARP),  # valley
    ((0.214, 0.289), ROUND),
    ((0.168, 0.168), SOFT_BOOM_ROUNDING),  # tip
    ((0.289, 0.214), ROUND),
    ((0.367, 0.300), SHARP),  # valley
    ((0.316, 0.195), ROUND),
    ((0.320, 0.067), SOFT_BOOM_ROUNDING),  # tip
    ((0.414, 0.155), ROUND),
    ((0.453, 0.264), SHARP),  # valley
]

FLOWER_ROUNDING = CornerRounding(radius=0.1, smoothing=0.2)
flower = [
    ((0.340, 0.100), FLOWER_ROUNDING),  # peak, 0 degrees
    ((0.660, 0.100), FLOWER_ROUNDING),  # peak, 0 degrees
    ((0.577, 0.315), SHARP),  # valley, 22.5 degrees
    ((0.670, 0.104), FLOWER_ROUNDING),  # peak, 45 degrees
    ((0.896, 0.330), FLOWER_ROUNDING),  # peak, 45 degrees
    ((0.685, 0.423), SHARP),  # valley, 67.5 degrees
    ((0.900, 0.340), FLOWER_ROUNDING),  # peak, 90 degrees
    ((0.900, 0.660), FLOWER_ROUNDING),  # peak, 90 degrees
    ((0.685, 0.577), SHARP),  # valley, 112.5 degrees
    ((0.896, 0.670), FLOWER_ROUNDING),  # peak, 135 degrees
    ((0.670, 0.896), FLOWER_ROUNDING),  # peak, 135 degrees
    ((0.577, 0.685), SHARP),  # valley, 157.5 degrees
    ((0.660, 0.900), FLOWER_ROUNDING),  # peak, 180 degrees
    ((0.340, 0.900), FLOWER_ROUNDING),  # peak, 180 degrees
    ((0.423, 0.685), SHARP),  # valley, 202.5 degrees
    ((0.330, 0.896), FLOWER_ROUNDING),  # peak, 225 degrees
    ((0.104, 0.670), FLOWER_ROUNDING),  # peak, 225 degrees
    ((0.315, 0.577), SHARP),  # valley, 247.5 degrees
    ((0.100, 0.660), FLOWER_ROUNDING),  # peak, 270 degrees
    ((0.100, 0.340), FLOWER_ROUNDING),  # peak, 270 degrees
    ((0.315, 0.423), SHARP),  # valley, 292.5 degrees
    ((0.104, 0.330), FLOWER_ROUNDING),  # peak, 315 degrees
    ((0.330, 0.104), FLOWER_ROUNDING),  # peak, 315 degrees
    ((0.423, 0.315), SHARP),  # valley, 337.5 degrees
]

leaf_clover_4 = [
    ((0.50, 0.20), SHARP),  # valley
    ((0.65, 0.10), SEMI_MEDIUM_ROUND),
    ((0.90, 0.35), SEMI_MEDIUM_ROUND),
    ((0.80, 0.50), SHARP),  # valley
    ((0.90, 0.65), SEMI_MEDIUM_ROUND),
    ((0.65, 0.90), SEMI_MEDIUM_ROUND),
    ((0.50, 0.80), SHARP),  # valley
    ((0.35, 0.90), SEMI_MEDIUM_ROUND),
    ((0.10, 0.65), SEMI_MEDIUM_ROUND),
    ((0.20, 0.50), SHARP),  # valley
    ((0.10, 0.35), SEMI_MEDIUM_ROUND),
    ((0.35, 0.10), SEMI_MEDIUM_ROUND),
]

leaf_clover_8 = [
    ((0.500, 0.050), ROUND),  # peak, 0 degrees
    ((0.638, 0.167), SHARP),  # valley, 22.5 degrees
    ((0.818, 0.182), ROUND),  # peak, 45 degrees
    ((0.833, 0.362), SHARP),  # valley, 67.5 degrees
    ((0.950, 0.500), ROUND),  # peak, 90 degrees
    ((0.833, 0.638), SHARP),  # valley, 112.5 degrees
    ((0.818, 0.818), ROUND),  # peak, 135 degrees
    ((0.638, 0.833), SHARP),  # valley, 157.5 degrees
    ((0.500, 0.950), ROUND),  # peak, 180 degrees
    ((0.362, 0.833), SHARP),  # valley, 202.5 degrees
    ((0.182, 0.818), ROUND),  # peak, 225 degrees
    ((0.167, 0.638), SHARP),  # valley, 247.5 degrees
    ((0.050, 0.500), ROUND),  # peak, 270 degrees
    ((0.167, 0.362), SHARP),  # valley, 292.5 degrees
    ((0.182, 0.182), ROUND),  # peak, 315 degrees
    ((0.362, 0.167), SHARP),  # valley, 337.5 degrees
]

PUFFY_DIAMOND_ROUNDING = CornerRounding(radius=0.15)
puffy_diamond = [
    ((0.500, 0.000), PUFFY_DIAMOND_ROUNDING),
    ((0.660, 0.160), PUFFY_DIAMOND_ROUNDING),
    ((0.590, 0.252), SHARP),
    ((0.680, 0.180), PUFFY_DIAMOND_ROUNDING),
    ((0.820, 0.320), PUFFY_DIAMOND_ROUNDING),
    ((0.748, 0.415), SHARP),
    ((0.840, 0.340), PUFFY_DIAMOND_ROUNDING),
    ((1.000, 0.500), PUFFY_DIAMOND_ROUNDING),
    ((0.840, 0.660), PUFFY_DIAMOND_ROUNDING),
    ((0.748, 0.585), SHARP),
    ((0.820, 0.680), PUFFY_DIAMOND_ROUNDING),
    ((0.680, 0.820), PUFFY_DIAMOND_ROUNDING),
    ((0.585, 0.748), SHARP),
    ((0.660, 0.840), PUFFY_DIAMOND_ROUNDING),
    ((0.500, 1.000), PUFFY_DIAMOND_ROUNDING),
    ((0.340, 0.840), PUFFY_DIAMOND_ROUNDING),
    ((0.410, 0.748), SHARP),
    ((0.320, 0.820), PUFFY_DIAMOND_ROUNDING),
    ((0.180, 0.680), PUFFY_DIAMOND_ROUNDING),
    ((0.252, 0.590), SHARP),
    ((0.160, 0.660), PUFFY_DIAMOND_ROUNDING),
    ((0.000, 0.500), PUFFY_DIAMOND_ROUNDING),
    ((0.160, 0.340), PUFFY_DIAMOND_ROUNDING),
    ((0.252, 0.410), SHARP),
    ((0.180, 0.320), PUFFY_DIAMOND_ROUNDING),
    ((0.320, 0.180), PUFFY_DIAMOND_ROUNDING),
    ((0.415, 0.252), SHARP),
    ((0.340, 0.160), PUFFY_DIAMOND_ROUNDING),
]

puffy = [
    ((0.530, 0.117), FULL_ROUND),
    ((0.716, 0.171), FULL_ROUND),
    ((0.692, 0.265), SHARP),  # valley
    ((0.759, 0.160), FULL_ROUND),
    ((0.935, 0.336), FULL_ROUND),
    ((0.830, 0.403), SHARP),  # valley
    ((0.955, 0.371), FULL_ROUND),
    ((0.955, 0.629), FULL_ROUND),
    ((0.830, 0.597), SHARP),  # valley
    ((0.935, 0.664), FULL_ROUND),
    ((0.759, 0.840), FULL_ROUND),
    ((0.692, 0.735), SHARP),  # valley
    ((0.716, 0.829), FULL_ROUND),
    ((0.530, 0.883), FULL_ROUND),
    ((0.500, 0.791), SHARP),  # valley
    ((0.470, 0.883), FULL_ROUND),
    ((0.284, 0.829), FULL_ROUND),
    ((0.308, 0.735), SHARP),  # valley
    ((0.241, 0.840), FULL_ROUND),
    ((0.065, 0.664), FULL_ROUND),
    ((0.170, 0.597), SHARP),  # valley
    ((0.045, 0.629), FULL_ROUND),
    ((0.045, 0.371), FULL_ROUND),
    ((0.170, 0.403), SHARP),  # valley
    ((0.065, 0.336), FULL_ROUND),
    ((0.241, 0.160), FULL_ROUND),
    ((0.308, 0.265), SHARP),  # valley
    ((0.284, 0.171), FULL_ROUND),
    ((0.470, 0.117), FULL_ROUND),
    ((0.500, 0.209), SHARP),  # valley
]

BUN_ROUNDING = CornerRounding(radius=0.175)
bun = [
    # top bun
    ((0.15, 0.15), BUN_ROUNDING),
    ((0.85, 0.15), BUN_ROUNDING),
    ((0.85, 0.50), BUN_ROUNDING),
    ((0.65, 0.50), SHARP),
    # bottom bun
    ((0.85, 0.50), BUN_ROUNDING),
    ((0.85, 0.85), BUN_ROUNDING),
    ((0.15, 0.85), BUN_ROUNDING),
    ((0.15, 0.50), BUN_ROUNDING),
    ((0.35, 0.50), SHARP),
    ((0.15, 0.50), BUN_ROUNDING),
]

GHOST_ROUNDING = CornerRounding(radius=0.125)
ghost_ish = [
    ((0.15, 0.10), FULL_ROUND),  # top
    ((0.85, 0.10), FULL_ROUND),
    ((0.85, 0.75), ROUND),  # right
    ((0.75, 0.85), ROUND),
    ((0.50, 0.70), ROUND),  # valley
    ((0.25, 0.85), GHOST_ROUNDING),  # left
    ((0.15, 0.75), GHOST_ROUNDING),
    ((0.15, 0.50), SHARP),
]

BLOB_ROUNDING = CornerRounding(radius=0.29, smoothing=0.6)
organic_blob = [
    ((0.50, 0.07), BLOB_ROUNDING),
    ((0.96, 0.24), BLOB_ROUNDING),
    ((0.79, 1.04), BLOB_ROUNDING),
    ((0.16, 0.70), BLOB_ROUNDING),
    ((0.04, 0.36), BLOB_ROUNDING),
]

HEART_ROUNDING = CornerRounding(radius=0.15)
heart = [
    ((0.10, 0.30), HEART_ROUNDING),
    ((0.30, 0.10), HEART_ROUNDING),
    ((0.50, 0.35), SHARP),
    ((0.70, 0.10), HEART_ROUNDING),
    ((0.90, 0.30), HEART_ROUNDING),
    ((0.50, 0.85), SHARP),
]

DROP_ROUNDING = CornerRounding(radius=0.31)
DROP_TIP_ROUNDING = CornerRounding(radius=0.05)
drop = [
    ((0.50, 0.05), DROP_TIP_ROUNDING),
    ((1.09, 0.91), DROP_ROUNDING),  # these two meet as a circle
    ((-0.09, 0.91), DROP_ROUNDING),
]

pixel_circle = [
    # top
    ((0.34, 0.10), SHARP),
    ((0.66, 0.10), SHARP),
    # top right
    ((0.66, 0.15), SHARP),
    ((0.77, 0.15), SHARP),
    ((0.77, 0.22), SHARP),
    ((0.84, 0.22), SHARP),
    ((0.84, 0.34), SHARP),
    ((0.90, 0.34), SHARP),
    # right
    ((0.90, 0.66), SHARP),
    # bottom right
    ((0.84, 0.66), SHARP),
    ((0.84, 0.78), SHARP),
    ((0.77, 0.78), SHARP),
    ((0.77, 0.85), SHARP),
    ((0.66, 0.85), SHARP),
    ((0.66, 0.90), SHARP),
    # bottom
    ((0.34, 0.90), SHARP),
    # bottom left
    ((0.34, 0.85), SHARP),
    ((0.23, 0.85), SHARP),
    ((0.23, 0.78), SHARP),
    ((0.16, 0.78), SHARP),
    ((0.16, 0.66), SHARP),
    ((0.10, 0.66), SHARP),
    # left
    ((0.10, 0.34), SHARP),
    # top left
    ((0.16, 0.34), SHARP),
    ((0.16, 0.22), SHARP),
    ((0.23, 0.22), SHARP),
    ((0.23, 0.15), SHARP),
    ((0.34, 0.15), SHARP),
]

pixel_triangle = [
    # back
    ((0.20, 0.10), SHARP),
    # steps to the nose
    ((0.33, 0.10), SHARP),
    ((0.33, 0.17), SHARP),  # step 1
    ((0.44, 0.17), SHARP),
    ((0.44, 0.24), SHARP),  # step 2
    ((0.55, 0.24), SHARP),
    ((0.55, 0.31), SHARP),  # step 3
    ((0.64, 0.31), SHARP),
    ((0.64, 0.38), SHARP),  # step 4
    ((0.73, 0.38), SHARP),
    ((0.73, 0.45), SHARP),  # step 5
    # nose
    ((0.81, 0.45), SHARP),
    ((0.81, 0.55), SHARP),
    # steps from the nose
    ((0.73, 0.55), SHARP),
    ((0.73, 0.62), SHARP),  # step 5
    ((0.64, 0.62), SHARP),
    ((0.64, 0.69), SHARP),  # step 4
    ((0.55, 0.69), SHARP),
    ((0.55, 0.76), SHARP),  # step 3
    ((0.44, 0.76), SHARP),
    ((0.44, 0.83), SHARP),  # step 2
    ((0.33, 0.83), SHARP),
    ((0.33, 0.90), SHARP),  # step 1
    # back
    ((0.20, 0.90), SHARP),
    ((0.20, 0.50), SHARP),  # middle of the back
]
