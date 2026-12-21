"""Original procedural LC-GT3 engine-bay and cooling-system detail.

Coordinates are Blender metres: +X car-left, +Z up, nose toward -Y. The car is front-mid engine: the front axle is
at Y=-1.35 m and the engine block sits just behind it, forward of the cabin firewall. All parts are static BODY
geometry. The v2 car already has an animated BONNET node (42-degree opening on extra switch B); this module adds the static
engine components visible beneath it, not moving internals or a service/repair simulation.
"""
from __future__ import annotations

import math

REPORT: dict[str, object] = {}


def build(v1, pal):
    """Build original cooling, engine, intake, exhaust and service-component geometry."""
    parts = []
    cast = v1.mat("engine_cast_aluminium", (0.40, 0.43, 0.46), metallic=1.0, rough=0.62)
    polymer = v1.mat("engine_black_polymer", (0.018, 0.020, 0.023), metallic=0.0, rough=0.58)
    shield = pal["carbon"]
    steel = pal["metal"]
    rubber = pal["tyre"]
    fastener = pal["nut"]

    def box(name, centre, size, material, bevel=0.0):
        obj = v1.box(name, centre, size, material, bevel=bevel)
        parts.append(obj)
        return obj

    def tube(name, points, radius, material, segs=12, closed=False):
        obj = v1.tube(name, points, radius, material, segs=segs, closed=closed)
        parts.append(obj)
        return obj

    # Keep the cooling pack behind the outer bumper/fascia (front skin near Y=-2.15 m) and
    # inside the grille cavity. The previous Y=-2.205 m placed the radiator in front of the nose.
    RAD_SHIFT = 0.28
    radiator_y = -2.205 + RAD_SHIFT
    fan_y = -2.125 + RAD_SHIFT
    box("engine_radiator_core", (0.0, radiator_y, 0.435), (1.02, 0.060, 0.325), polymer, 0.008)
    box("engine_radiator_left_tank", (-0.545, radiator_y, 0.435), (0.075, 0.078, 0.36), cast, 0.012)
    box("engine_radiator_right_tank", (0.545, radiator_y, 0.435), (0.075, 0.078, 0.36), cast, 0.012)
    box("engine_radiator_top_rail", (0.0, -2.195 + RAD_SHIFT, 0.608), (1.10, 0.082, 0.022), steel, 0.004)
    box("engine_radiator_bottom_rail", (0.0, -2.195 + RAD_SHIFT, 0.262), (1.10, 0.082, 0.022), steel, 0.004)
    for i in range(44):
        x = -0.485 + i * (0.970 / 43)
        box(f"engine_radiator_fin_{i:02d}", (x, -2.171 + RAD_SHIFT, 0.435), (0.0032, 0.018, 0.298), cast)
    for fan_index, fx in enumerate((-0.255, 0.255)):
        fz = 0.435
        tube(f"engine_fan_shroud_{fan_index}", [
            (fx + 0.112 * math.cos(2 * math.pi * i / 48), fan_y,
             fz + 0.112 * math.sin(2 * math.pi * i / 48))
            for i in range(48)
        ], 0.006, polymer, segs=8, closed=True)
        box(f"engine_fan_hub_{fan_index}", (fx, fan_y, fz), (0.046, 0.022, 0.046), fastener, 0.006)
        for blade_index in range(7):
            angle = 2 * math.pi * blade_index / 7
            blade = box(
                f"engine_fan_{fan_index}_blade_{blade_index}",
                (fx + 0.052 * math.cos(angle), fan_y + 0.001, fz + 0.052 * math.sin(angle)),
                (0.100, 0.012, 0.019), polymer, 0.005,
            )
            blade.rotation_euler[1] = -angle

    # Front-mid engine block: its rear edge remains ahead of the firewall at Y=-0.935 m.
    engine_y = -1.185
    box("engine_crankcase", (0.0, engine_y, 0.445), (0.57, 0.40, 0.29), cast, 0.035)
    box("engine_sump", (0.0, engine_y, 0.275), (0.43, 0.34, 0.075), steel, 0.018)
    for side_index, side in enumerate((-1, 1)):
        box(f"engine_cylinder_head_{side_index}", (side * 0.205, engine_y, 0.625), (0.205, 0.38, 0.115), cast, 0.018)
        box(f"engine_cam_cover_{side_index}", (side * 0.205, engine_y, 0.701), (0.158, 0.325, 0.038), polymer, 0.012)
        box(f"engine_cam_cover_badge_{side_index}", (side * 0.205, engine_y, 0.723), (0.100, 0.160, 0.006), shield, 0.002)
        for rib in range(6):
            y = engine_y - 0.135 + rib * 0.054
            box(f"engine_cam_rib_{side_index}_{rib}", (side * 0.205, y, 0.726), (0.142, 0.006, 0.008), cast)
        for bolt in range(4):
            y = engine_y - 0.135 + bolt * 0.090
            box(f"engine_cam_bolt_{side_index}_{bolt}", (side * 0.205, y, 0.731), (0.014, 0.014, 0.008), fastener, 0.002)

    # Central intake plenum and eight individual runners.
    box("engine_intake_plenum", (0.0, engine_y, 0.765), (0.36, 0.30, 0.070), polymer, 0.018)
    box("engine_throttle_body", (0.0, engine_y - 0.175, 0.765), (0.19, 0.085, 0.085), cast, 0.012)
    for side_index, side in enumerate((-1, 1)):
        for runner in range(4):
            y = engine_y - 0.135 + runner * 0.090
            tube(
                f"engine_intake_runner_{side_index}_{runner}",
                [
                    (side * 0.19, y, 0.685),
                    (side * 0.145, y + 0.020, 0.725),
                    (side * 0.090, engine_y, 0.765),
                ],
                0.013, cast, segs=10,
            )

    # Exhaust headers: four curved primaries per bank feeding two collectors.
    for side_index, side in enumerate((-1, 1)):
        for primary in range(4):
            y = engine_y - 0.145 + primary * 0.090
            tube(
                f"engine_exhaust_primary_{side_index}_{primary}",
                [
                    (side * 0.255, y, 0.500),
                    (side * 0.325, y + 0.010, 0.465),
                    (side * 0.370, engine_y + 0.050, 0.415),
                    (side * 0.345, engine_y + 0.145, 0.405),
                ],
                0.0105, steel, segs=10,
            )
        tube(
            f"engine_exhaust_collector_{side_index}",
            [
                (side * 0.345, engine_y + 0.145, 0.405),
                (side * 0.385, engine_y + 0.245, 0.385),
                (side * 0.400, engine_y + 0.355, 0.390),
            ],
            0.022, steel, segs=12,
        )
        box(f"engine_header_heatshield_{side_index}", (side * 0.39, engine_y - 0.040, 0.475),
            (0.040, 0.30, 0.120), shield, 0.008)

    # Cooling and lubrication hoses from front radiator to engine.
    tube("engine_coolant_upper_left", [
        (-0.50, radiator_y, 0.595), (-0.45, -1.78, 0.645), (-0.36, -1.55, 0.680),
        (-0.28, -1.40, 0.650),
    ], 0.018, rubber)
    tube("engine_coolant_upper_right", [
        (0.50, radiator_y, 0.595), (0.45, -1.78, 0.645), (0.36, -1.55, 0.680),
        (0.28, -1.40, 0.650),
    ], 0.018, rubber)
    tube("engine_coolant_return", [
        (0.49, radiator_y, 0.285), (0.46, -1.78, 0.305), (0.34, -1.55, 0.335),
        (0.22, -1.40, 0.345),
    ], 0.014, rubber)
    tube("engine_oil_breather", [
        (-0.27, engine_y - 0.08, 0.69), (-0.43, engine_y + 0.04, 0.70),
        (-0.50, engine_y + 0.15, 0.60),
    ], 0.008, rubber)

    # Reservoirs, oil filter, battery, relay box and electrical loom.
    box("engine_coolant_reservoir", (0.565, engine_y - 0.04, 0.565), (0.105, 0.115, 0.205), polymer, 0.014)
    box("engine_coolant_reservoir_window", (0.565, engine_y + 0.019, 0.565), (0.064, 0.004, 0.125), pal["mirror"], 0.003)
    box("engine_coolant_cap", (0.565, engine_y - 0.04, 0.675), (0.055, 0.045, 0.018), fastener, 0.004)
    box("engine_oil_filter", (-0.55, engine_y + 0.04, 0.445), (0.105, 0.105, 0.16), cast, 0.014)
    box("engine_battery_case", (-0.565, engine_y - 0.10, 0.355), (0.145, 0.145, 0.155), polymer, 0.010)
    box("engine_fuse_box", (-0.555, engine_y + 0.13, 0.565), (0.135, 0.115, 0.08), polymer, 0.008)
    for side in (-1, 1):
        tube(f"engine_battery_cable_{side}", [
            (-0.50, engine_y - 0.10, 0.435), (side * 0.18, engine_y + 0.05, 0.54),
            (side * 0.31, engine_y + 0.25, 0.52),
        ], 0.0065, rubber, segs=8)

    REPORT.clear()
    REPORT.update({
        "components": len(parts),
        "triangle_count": sum(sum(len(poly.vertices) - 2 for poly in p.data.polygons) if p.type == "MESH" else 0 for p in parts),
        "visible_front_cooling": 2,
        "radiator_front_y": round(radiator_y - 0.030, 3),
        "radiator_behind_fascia": (radiator_y - 0.030) > -2.15,
        "engine_detail": "static_under_bonnet",
        "engine_layout": "front_mid_behind_front_axle",
    })
    return parts
