#!/usr/bin/env python3
"""
Stage 10: 12 New World, Bazaar, Fortress & Dungeon 3D Models (.glb)
with embedded PBR textures and glTF animations.
"""

import math
from glb_builder import (
    GLBModel,
    euler_to_quat,
    make_box,
    make_cylinder,
    make_ellipsoid_loft,
    make_lathe,
    make_rect_loft,
    make_sphere,
    make_torus,
)
from texture_generator import get_texture


def build_fortress_gate():
    """Qalmoq Qal'asi Darvozasi — Stone gatehouse with portcullis & crimson banners."""
    m = GLBModel("KalmykFortressGate")
    m.add_material("stone", (0.85, 0.85, 0.85), metallic=0.05, roughness=0.90, texture_png=get_texture("weathered_stone"))
    m.add_material("iron", (0.18, 0.19, 0.22), metallic=0.90, roughness=0.35)
    m.add_material("banner", (1.0, 1.0, 1.0), metallic=0.05, roughness=0.72, texture_png=get_texture("uzbek_atlas"))
    m.add_material("fire", (1.0, 0.55, 0.12), metallic=0.0, roughness=0.25, emissive=(1.0, 0.45, 0.08))

    # Twin gatehouse towers
    for side in (-1, 1):
        m.add("Towers", "stone", make_box(3.2, 8.0, 3.2, bevel=0.12), pos=(side * 4.4, 4.0, 0), flat=True, uv_scale=0.25)
        # Crenellations on top
        for cx in (-1.2, 0.0, 1.2):
            for cz in (-1.2, 1.2):
                m.add("Towers", "stone", make_box(0.65, 0.8, 0.65, bevel=0.04),
                      pos=(side * 4.4 + cx, 8.4, cz), flat=True, uv_scale=0.4)
        # Brazier flame atop each tower
        m.add("Braziers", "iron", make_cylinder(0.35, 0.55, 0.5, 10), pos=(side * 4.4, 8.25, 0))
        m.add("Braziers", "fire", make_sphere(0.45, 10, 8), pos=(side * 4.4, 8.70, 0))
        # Crimson war banners
        m.add("Banners", "banner", make_box(1.1, 3.2, 0.06), pos=(side * 4.4, 5.2, -1.68), uv_scale=0.45)

    # Gate lintel bridge
    m.add("Arch", "stone", make_box(6.0, 2.2, 2.6, bevel=0.10), pos=(0, 6.2, 0), flat=True, uv_scale=0.25)
    # Iron portcullis bars
    for x in (-2.2, -1.4, -0.6, 0.2, 1.0, 1.8):
        m.add("Portcullis", "iron", make_cylinder(0.07, 0.07, 5.0, 8), pos=(x, 2.6, 0))
    for y in (1.2, 2.6, 4.0):
        m.add("Portcullis", "iron", make_box(5.4, 0.14, 0.14), pos=(0, y, 0))
    return m


def build_watchtower():
    """Dasht Qo'riqchi Minorasi — Stone & timber steppe watchtower."""
    m = GLBModel("SteppeWatchtower")
    m.add_material("stone", (0.9, 0.9, 0.9), metallic=0.05, roughness=0.92, texture_png=get_texture("weathered_stone"))
    m.add_material("wood", (1.0, 1.0, 1.0), metallic=0.0, roughness=0.82, texture_png=get_texture("carved_wood"))
    m.add_material("fire", (1.0, 0.58, 0.14), metallic=0.0, roughness=0.25, emissive=(1.0, 0.45, 0.08))

    m.add("Base", "stone", make_rect_loft([
        (0.0, 1.65, 1.65), (5.5, 1.30, 1.30), (6.0, 1.55, 1.55),
    ]), flat=True, uv_scale=0.3)
    # Timber parapet & canopy roof
    for (px, pz) in [(-1.3, -1.3), (1.3, -1.3), (-1.3, 1.3), (1.3, 1.3)]:
        m.add("Roof", "wood", make_box(0.22, 2.4, 0.22), pos=(px, 7.2, pz))
    m.add("Roof", "wood", make_lathe([
        (2.15, 8.3), (1.3, 9.1), (0.15, 9.8),
    ], segments=4), rot=(0, math.pi * 0.25, 0), flat=True, uv_scale=0.4)
    m.add("Beacon", "fire", make_sphere(0.38, 10, 8), pos=(0, 6.65, 0))
    return m


def build_market_stall():
    """Chorsu Bozori Rastasi — Timber bazaar stall with Uzbek atlas canopy & goods."""
    m = GLBModel("ChorsuMarketStall")
    m.add_material("wood", (1.0, 1.0, 1.0), metallic=0.0, roughness=0.80, texture_png=get_texture("carved_wood"))
    m.add_material("canopy", (1.0, 1.0, 1.0), metallic=0.0, roughness=0.75, texture_png=get_texture("uzbek_atlas"))
    m.add_material("cloth_blue", (1.0, 1.0, 1.0), metallic=0.0, roughness=0.75, texture_png=get_texture("uzbek_atlas_blue"))
    m.add_material("brass", (0.90, 0.72, 0.22), metallic=0.90, roughness=0.26)

    # Counter table & corner posts
    m.add("Counter", "wood", make_box(2.8, 0.95, 1.3, bevel=0.04), pos=(0, 0.48, 0), flat=True)
    for (px, pz) in [(-1.32, -0.58), (1.32, -0.58), (-1.32, 0.58), (1.32, 0.58)]:
        m.add("Posts", "wood", make_box(0.14, 2.55, 0.14), pos=(px, 1.28, pz))
    # Sloped Uzbek atlas awning canopy
    m.add("Canopy", "canopy", make_box(3.15, 0.12, 1.85, bevel=0.03),
          pos=(0, 2.58, 0), rot=(0.18, 0, 0), flat=True, uv_scale=0.55)
    # Rolled carpets & brass pitchers on counter
    m.add("Goods", "cloth_blue", make_cylinder(0.14, 0.14, 0.95, 10),
          pos=(-0.75, 1.10, 0.0), rot=(0, 0, math.pi * 0.5))
    m.add("Goods", "brass", make_lathe([(0.12, 0.96), (0.16, 1.12), (0.06, 1.28), (0.10, 1.36)], segments=12),
          pos=(0.65, 0.0, -0.15))
    m.add("Goods", "brass", make_lathe([(0.10, 0.96), (0.13, 1.08), (0.05, 1.20), (0.08, 1.26)], segments=12),
          pos=(0.95, 0.0, 0.12))
    return m


def build_blacksmith_forge():
    """Usta Temirchi O'chog'i — Stone hearth, glowing coals & iron anvil."""
    m = GLBModel("BlacksmithForge")
    m.add_material("stone", (0.85, 0.85, 0.85), metallic=0.05, roughness=0.92, texture_png=get_texture("weathered_stone"))
    m.add_material("coals", (1.0, 0.32, 0.06), metallic=0.0, roughness=0.40, emissive=(1.0, 0.28, 0.04))
    m.add_material("iron", (0.20, 0.22, 0.25), metallic=0.92, roughness=0.30)
    m.add_material("wood", (1.0, 1.0, 1.0), metallic=0.0, roughness=0.82, texture_png=get_texture("carved_wood"))

    # Stone hearth & chimney
    m.add("Hearth", "stone", make_box(2.0, 1.05, 1.4, bevel=0.06), pos=(0, 0.52, 0), flat=True)
    m.add("Hearth", "stone", make_rect_loft([
        (1.05, 0.85, 0.55, 0, 0.2), (2.4, 0.55, 0.40, 0, 0.25), (3.4, 0.42, 0.35, 0, 0.25),
    ]), flat=True)
    m.add("Coals", "coals", make_sphere(0.45, 10, 8, sx=1.2, sy=0.4, sz=0.9), pos=(0, 1.08, -0.15))
    # Iron anvil on wooden stump beside forge
    m.add("Anvil", "wood", make_cylinder(0.32, 0.30, 0.65, 10), pos=(1.55, 0.32, -0.35))
    m.add("Anvil", "iron", make_box(0.68, 0.26, 0.32, bevel=0.04), pos=(1.55, 0.78, -0.35), flat=True)
    m.add("Anvil", "iron", make_cylinder(0.14, 0.02, 0.38, 8),
          pos=(1.98, 0.82, -0.35), rot=(0, 0, -math.pi * 0.5))
    return m


def build_steppe_tree():
    """Boysun Chinori — Stylized gnarled steppe tree with layered leafy canopy."""
    m = GLBModel("SteppeTree")
    m.add_material("bark", (0.85, 0.75, 0.65), metallic=0.0, roughness=0.90, texture_png=get_texture("carved_wood"))
    m.add_material("leaves", (1.0, 1.0, 1.0), metallic=0.0, roughness=0.82, texture_png=get_texture("foliage_canopy"))

    m.add("Trunk", "bark", make_ellipsoid_loft([
        (0.0, 0.0, 0.0, 0.42, 0.42),
        (0.06, 1.4, -0.04, 0.28, 0.28),
        (-0.04, 2.8, 0.05, 0.20, 0.20),
    ], segments=10), flat=True)
    for (cx, cy, cz, r) in [
        (0.0, 3.6, 0.0, 1.45),
        (-0.95, 3.1, 0.45, 1.05),
        (0.95, 3.2, -0.35, 1.10),
        (0.15, 4.45, -0.15, 0.95),
    ]:
        m.add("Canopy", "leaves", make_sphere(r, 10, 8, sx=1.1, sy=0.82, sz=1.05), pos=(cx, cy, cz), flat=True)
    return m


def build_desert_rock():
    """Qizilqum Qoyasi — Eroded desert sandstone formation."""
    m = GLBModel("DesertRock")
    m.add_material("sandstone", (1.0, 1.0, 1.0), metallic=0.0, roughness=0.94, texture_png=get_texture("desert_sandstone"))

    m.add("Rock", "sandstone", make_rect_loft([
        (0.0, 1.5, 1.2), (1.1, 1.35, 1.05), (2.2, 0.95, 0.80), (2.9, 0.45, 0.40),
    ]), flat=True, uv_scale=0.35)
    m.add("Rock", "sandstone", make_sphere(0.95, 8, 6, sx=1.2, sy=0.75, sz=1.0),
          pos=(1.25, 0.55, 0.45), flat=True, uv_scale=0.4)
    return m


def build_blade_trap():
    """Zindon Aylanuvchi Po'lat Tig'i — Spinning serrated saw blade with glTF Spin animation."""
    m = GLBModel("DungeonBladeTrap")
    m.add_material("stone", (0.85, 0.85, 0.85), metallic=0.05, roughness=0.92, texture_png=get_texture("weathered_stone"))
    m.add_material("steel", (0.95, 0.95, 1.0), metallic=0.92, roughness=0.22, texture_png=get_texture("lamellar_steel"))
    m.add_material("crimson", (0.72, 0.10, 0.10), metallic=0.2, roughness=0.50)

    m.add("Pedestal", "stone", make_cylinder(0.65, 0.55, 0.45, 12), pos=(0, 0.22, 0), flat=True)
    m.add("Shaft", "steel", make_cylinder(0.14, 0.14, 1.15, 10), pos=(0, 0.85, 0))
    # Spinning serrated blade disc
    m.add("BladeDisc", "steel", make_cylinder(1.45, 1.45, 0.08, 18), pos=(0, 1.05, 0))
    m.add("BladeDisc", "crimson", make_torus(0.42, 0.06, 16, 6), pos=(0, 1.08, 0))
    for i in range(8):
        ang = i * (2.0 * math.pi / 8.0)
        m.add("BladeDisc", "steel", make_box(0.55, 0.06, 0.22),
              pos=(math.cos(ang) * 1.55, 1.05, math.sin(ang) * 1.55), rot=(0, -ang + 0.35, 0), flat=True)

    # Built-in glTF 360-degree continuous spin animation
    m.add_animation("Spin", [
        ("BladeDisc", "rotation",
         [0.0, 0.25, 0.5, 0.75, 1.0],
         [
             euler_to_quat(0, 0.0, 0),
             euler_to_quat(0, math.pi * 0.5, 0),
             euler_to_quat(0, math.pi, 0),
             euler_to_quat(0, math.pi * 1.5, 0),
             euler_to_quat(0, math.pi * 2.0, 0),
         ]),
    ])
    return m


def build_iron_cage():
    """Muallaq Temir Qafas — Forged iron dungeon prison cage."""
    m = GLBModel("SuspendedIronCage")
    m.add_material("iron", (0.20, 0.22, 0.25), metallic=0.88, roughness=0.38)
    m.add_material("rust", (0.42, 0.24, 0.15), metallic=0.60, roughness=0.65)

    # Bottom & top iron rings
    m.add("Cage", "iron", make_cylinder(0.95, 0.95, 0.12, 14), pos=(0, 0.06, 0))
    m.add("Cage", "iron", make_torus(0.92, 0.06, 16, 8), pos=(0, 2.25, 0))
    m.add("Cage", "rust", make_torus(0.94, 0.04, 16, 8), pos=(0, 1.15, 0))
    # 10 vertical prison bars
    for i in range(10):
        ang = i * (2.0 * math.pi / 10.0)
        m.add("Cage", "iron", make_cylinder(0.035, 0.035, 2.2, 6),
              pos=(math.cos(ang) * 0.90, 1.15, math.sin(ang) * 0.90))
    # Hanging chain ring on top
    m.add("Chain", "rust", make_cylinder(0.05, 0.05, 1.4, 8), pos=(0, 2.95, 0))
    return m


def build_mirror_pedestal():
    """Tosh Ko'zgu Ustuni — Ancient dungeon light-mirror puzzle pedestal."""
    m = GLBModel("MirrorPedestal")
    m.add_material("stone", (0.88, 0.88, 0.88), metallic=0.05, roughness=0.90, texture_png=get_texture("weathered_stone"))
    m.add_material("gold", (0.94, 0.78, 0.24), metallic=0.94, roughness=0.20)
    m.add_material("mirror", (0.80, 0.94, 1.0), metallic=0.98, roughness=0.05, emissive=(0.15, 0.35, 0.45))

    m.add("Pedestal", "stone", make_rect_loft([
        (0.0, 0.58, 0.58), (0.3, 0.46, 0.46), (1.35, 0.36, 0.36), (1.55, 0.48, 0.48),
    ]), flat=True)
    m.add("MirrorFrame", "gold", make_torus(0.52, 0.07, 20, 8), pos=(0, 2.18, 0), rot=(math.pi * 0.5, 0, 0))
    m.add("MirrorDisc", "mirror", make_cylinder(0.48, 0.48, 0.06, 20), pos=(0, 2.18, 0), rot=(math.pi * 0.5, 0, 0))
    return m


def build_camp_banner():
    """Qo'ng'irot Tug'i — Boysun azure & gold war standard banner with gentle wind animation."""
    m = GLBModel("BoysunCampBanner")
    m.add_material("wood", (1.0, 1.0, 1.0), metallic=0.0, roughness=0.78, texture_png=get_texture("carved_wood"))
    m.add_material("gold", (0.92, 0.76, 0.24), metallic=0.92, roughness=0.22)
    m.add_material("cloth", (1.0, 1.0, 1.0), metallic=0.05, roughness=0.72, texture_png=get_texture("uzbek_atlas_blue"))

    m.add("Pole", "wood", make_cylinder(0.055, 0.045, 4.2, 10), pos=(0, 2.1, 0))
    m.add("Pole", "gold", make_sphere(0.14, 10, 8), pos=(0, 4.28, 0))
    m.add("Pole", "gold", make_box(1.35, 0.08, 0.08), pos=(0, 3.85, 0))
    m.add("Flag", "cloth", make_box(1.18, 1.85, 0.04), pos=(0, 2.88, 0.05), uv_scale=0.6)

    m.add_animation("Idle", [
        ("Flag", "rotation",
         [0.0, 0.75, 1.5],
         [euler_to_quat(0.04, 0, 0), euler_to_quat(-0.08, 0, 0), euler_to_quat(0.04, 0, 0)]),
    ])
    return m


def build_well_shrine():
    """Dasht Qudug'i — Stone oasis well with timber roof."""
    m = GLBModel("SteppeWell")
    m.add_material("stone", (0.90, 0.90, 0.90), metallic=0.05, roughness=0.92, texture_png=get_texture("weathered_stone"))
    m.add_material("wood", (1.0, 1.0, 1.0), metallic=0.0, roughness=0.82, texture_png=get_texture("carved_wood"))
    m.add_material("water", (0.14, 0.45, 0.65), metallic=0.1, roughness=0.12)

    m.add("WellBase", "stone", make_torus(0.95, 0.22, 18, 8), pos=(0, 0.85, 0))
    m.add("WellBase", "stone", make_cylinder(1.08, 1.02, 0.85, 18), pos=(0, 0.42, 0))
    m.add("Water", "water", make_cylinder(0.84, 0.84, 0.05, 16), pos=(0, 0.78, 0))
    for side in (-1, 1):
        m.add("Roof", "wood", make_box(0.14, 1.8, 0.14), pos=(side * 0.96, 1.65, 0))
    m.add("Roof", "wood", make_box(2.3, 0.14, 1.4, bevel=0.03), pos=(0, 2.65, 0), flat=True)
    return m


def build_wooden_crate():
    """Ipak Yo'li Yuk Sandig'i — Supply crate with iron straps & clay amphora."""
    m = GLBModel("SupplyCrate")
    m.add_material("wood", (1.0, 1.0, 1.0), metallic=0.0, roughness=0.80, texture_png=get_texture("carved_wood"))
    m.add_material("iron", (0.22, 0.23, 0.26), metallic=0.85, roughness=0.38)
    m.add_material("clay", (0.68, 0.36, 0.22), metallic=0.0, roughness=0.78)

    m.add("Crate", "wood", make_box(0.95, 0.95, 0.95, bevel=0.03), pos=(0, 0.48, 0), flat=True)
    m.add("Crate", "iron", make_box(0.99, 0.10, 0.99), pos=(0, 0.14, 0))
    m.add("Crate", "iron", make_box(0.99, 0.10, 0.99), pos=(0, 0.82, 0))
    m.add("Amphora", "clay", make_lathe([
        (0.14, 0.0), (0.24, 0.25), (0.22, 0.48), (0.09, 0.64), (0.14, 0.72),
    ], segments=12), pos=(0.75, 0.0, 0.15))
    return m


WORLD_MODELS = [
    ("world/fortress_gate.glb",    build_fortress_gate),
    ("world/watchtower.glb",       build_watchtower),
    ("world/market_stall.glb",     build_market_stall),
    ("world/blacksmith_forge.glb", build_blacksmith_forge),
    ("world/steppe_tree.glb",      build_steppe_tree),
    ("world/desert_rock.glb",      build_desert_rock),
    ("world/blade_trap.glb",       build_blade_trap),
    ("world/iron_cage.glb",        build_iron_cage),
    ("world/mirror_pedestal.glb",  build_mirror_pedestal),
    ("world/camp_banner.glb",      build_camp_banner),
    ("world/well_shrine.glb",      build_well_shrine),
    ("world/wooden_crate.glb",     build_wooden_crate),
]
