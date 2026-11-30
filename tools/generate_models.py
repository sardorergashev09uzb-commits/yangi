#!/usr/bin/env python3
"""
Alpamish 3D Action-RPG — Procedural 3D Model Generator.
Generates 20 stylized, multi-part glTF 2.0 (.glb) 3D models into assets/models/.
Coordinate convention: Godot 4 (+Y up, -Z forward, ground at Y = 0).
"""

import math
import os
import sys

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(SCRIPT_DIR)
OUT_DIR = os.path.join(PROJECT_ROOT, "assets", "models")

sys.path.insert(0, SCRIPT_DIR)
from glb_builder import (
    GLBModel,
    euler_to_quat,
    make_blade_curve,
    make_box,
    make_cylinder,
    make_ellipsoid_loft,
    make_lathe,
    make_rect_loft,
    make_sphere,
    make_torus,
)
from texture_generator import get_texture
from world_models import WORLD_MODELS
from hero_gear_models import HERO_GEAR_MODELS


# ---------------------------------------------------------------------------
# Shared Humanoid Helpers
# ---------------------------------------------------------------------------

def add_humanoid_limbs(m, node_prefix, leg_mat, boot_mat, arm_mat, hand_mat, scale=1.0):
    s = scale
    # Boots & legs (left/right)
    for side in (-1, 1):
        x = side * 0.14 * s
        # Boot
        m.add(f"{node_prefix}_Legs", boot_mat,
              make_ellipsoid_loft([
                  (x, 0.0, 0.0, 0.085 * s, 0.10 * s),
                  (x, 0.14 * s, 0.0, 0.08 * s, 0.09 * s),
                  (x, 0.40 * s, 0.0, 0.095 * s, 0.095 * s),
              ], segments=10))
        # Boot toe
        m.add(f"{node_prefix}_Legs", boot_mat,
              make_sphere(0.08 * s, 10, 8, sx=1.0, sy=0.65, sz=1.5),
              pos=(x, 0.055 * s, -0.07 * s))
        # Upper thigh
        m.add(f"{node_prefix}_Legs", leg_mat,
              make_ellipsoid_loft([
                  (x, 0.38 * s, 0.0, 0.095 * s, 0.095 * s),
                  (x, 0.78 * s, 0.0, 0.115 * s, 0.115 * s),
              ], segments=10))

        # Arms
        ax = side * 0.33 * s
        m.add(f"{node_prefix}_Arms", arm_mat,
              make_ellipsoid_loft([
                  (ax, 1.38 * s, 0.0, 0.09 * s, 0.09 * s),
                  (ax + side * 0.04 * s, 1.10 * s, -0.02 * s, 0.075 * s, 0.075 * s),
                  (ax + side * 0.05 * s, 0.86 * s, -0.05 * s, 0.065 * s, 0.065 * s),
              ], segments=10))
        # Hand/gauntlet
        m.add(f"{node_prefix}_Arms", hand_mat,
              make_sphere(0.068 * s, 10, 8, sx=0.95, sy=1.1, sz=0.95),
              pos=(ax + side * 0.05 * s, 0.81 * s, -0.06 * s))


# ===========================================================================
# 1. HERO & EQUIPMENT
# ===========================================================================

def build_alpomish_hero():
    m = GLBModel("AlpomishHero")
    m.add_material("tunic_azure", (0.90, 0.94, 1.0), metallic=0.05, roughness=0.72, texture_png=get_texture("uzbek_atlas_blue"))
    m.add_material("armor_steel", (0.95, 0.96, 1.0), metallic=0.88, roughness=0.28, texture_png=get_texture("lamellar_steel"))
    m.add_material("gold", (0.88, 0.72, 0.22), metallic=0.92, roughness=0.24)
    m.add_material("leather", (0.85, 0.72, 0.62), metallic=0.05, roughness=0.78, texture_png=get_texture("carved_wood"))
    m.add_material("crimson", (1.0, 1.0, 1.0), metallic=0.05, roughness=0.72, texture_png=get_texture("uzbek_atlas"))
    m.add_material("skin", (0.82, 0.64, 0.50), metallic=0.0, roughness=0.75)
    m.add_material("beard", (0.14, 0.10, 0.08), metallic=0.0, roughness=0.88)

    add_humanoid_limbs(m, "Hero", "tunic_azure", "leather", "tunic_azure", "armor_steel", scale=1.0)

    # Caftan / lamellar armored skirt
    m.add("Torso", "tunic_azure",
          make_lathe([
              (0.32, 0.42), (0.30, 0.62), (0.25, 0.82),
          ], segments=16))
    # Gold hem trim on caftan
    m.add("Torso", "gold",
          make_torus(0.315, 0.018, 20, 8), pos=(0, 0.44, 0))

    # Sculpted muscular armored torso (lamellar cuirass)
    m.add("Torso", "armor_steel",
          make_ellipsoid_loft([
              (0, 0.80, 0, 0.23, 0.17),
              (0, 1.05, 0, 0.27, 0.20),
              (0, 1.32, 0, 0.31, 0.21),
              (0, 1.46, 0, 0.24, 0.17),
          ], segments=14), flat=True)

    # Chest lamellar ribs & golden sun medallion
    for y in (0.94, 1.08, 1.22):
        m.add("Torso", "gold",
              make_torus(0.26, 0.014, 18, 8), pos=(0, y, 0), scale=(1.05, 1.0, 0.78))
    m.add("Torso", "gold",
          make_cylinder(0.085, 0.075, 0.04, 12),
          pos=(0, 1.24, -0.19), rot=(math.pi * 0.5, 0, 0))
    m.add("Torso", "crimson",
          make_sphere(0.045, 10, 8), pos=(0, 1.24, -0.215))

    # Ornate warrior belt & buckle
    m.add("Torso", "leather",
          make_cylinder(0.255, 0.255, 0.11, 16), pos=(0, 0.83, 0), scale=(1.05, 1.0, 0.82))
    m.add("Torso", "gold",
          make_box(0.14, 0.11, 0.06, bevel=0.015), pos=(0, 0.83, -0.21), flat=True)

    # Neck & sculpted bearded head
    m.add("Head", "skin", make_cylinder(0.09, 0.095, 0.14, 12), pos=(0, 1.50, 0))
    m.add("Head", "skin", make_sphere(0.165, 14, 12, sx=0.92, sy=1.08, sz=0.98), pos=(0, 1.66, 0))
    # Nose
    m.add("Head", "skin", make_box(0.036, 0.06, 0.055, bevel=0.01), pos=(0, 1.65, -0.165))
    # Noble Turkic mustache & beard
    m.add("Head", "beard",
          make_sphere(0.13, 12, 10, sx=0.98, sy=0.72, sz=0.78), pos=(0, 1.56, -0.075))
    for side in (-1, 1):
        m.add("Head", "beard",
              make_cylinder(0.025, 0.01, 0.12, 8),
              pos=(side * 0.07, 1.60, -0.155), rot=(0, 0, side * 1.15))

    # Layered armored pauldrons
    for side in (-1, 1):
        m.add("Pauldrons", "armor_steel",
              make_sphere(0.155, 12, 10, sx=1.1, sy=0.75, sz=1.05),
              pos=(side * 0.36, 1.40, 0), rot=(0, 0, -side * 0.35), flat=True)
        m.add("Pauldrons", "gold",
              make_torus(0.14, 0.018, 14, 8),
              pos=(side * 0.36, 1.36, 0), rot=(0, 0, -side * 0.35))

    # Conical Turkic steel helmet (dubulg'a) with brow band, nose guard & plume
    m.add("Helmet", "armor_steel",
          make_lathe([
              (0.195, 1.70), (0.20, 1.77), (0.175, 1.88),
              (0.11, 2.00), (0.03, 2.12), (0.008, 2.24),
          ], segments=16))
    m.add("Helmet", "gold",
          make_torus(0.198, 0.02, 20, 8), pos=(0, 1.73, 0))
    # Nose guard
    m.add("Helmet", "gold",
          make_box(0.024, 0.13, 0.024, bevel=0.004), pos=(0, 1.69, -0.195))
    # Cheek guards
    for side in (-1, 1):
        m.add("Helmet", "armor_steel",
              make_box(0.03, 0.15, 0.11, bevel=0.008),
              pos=(side * 0.175, 1.64, -0.02), rot=(0, 0, side * 0.15))
    # Crimson flowing plume (tug')
    m.add("Helmet", "crimson",
          make_ellipsoid_loft([
              (0, 2.22, 0.0, 0.025, 0.025),
              (0, 2.30, 0.07, 0.065, 0.065),
              (0, 2.16, 0.19, 0.055, 0.055),
              (0, 1.96, 0.25, 0.02, 0.02),
          ], segments=10))

    # Draped crimson hero cape
    m.add("Cape", "crimson",
          make_rect_loft([
              (1.42, 0.26, 0.022, 0.0, 0.19),
              (1.10, 0.34, 0.020, 0.0, 0.25),
              (0.68, 0.42, 0.018, 0.0, 0.30),
              (0.32, 0.46, 0.015, 0.0, 0.34),
          ]))

    # Built-in glTF 2.0 Idle & Run animations
    m.add_animation("Idle", [
        ("Torso", "translation", [0.0, 0.9, 1.8], [(0, 0, 0), (0, 0.025, 0), (0, 0, 0)]),
        ("Helmet", "translation", [0.0, 0.9, 1.8], [(0, 0, 0), (0, 0.025, 0), (0, 0, 0)]),
        ("Pauldrons", "translation", [0.0, 0.9, 1.8], [(0, 0, 0), (0, 0.025, 0), (0, 0, 0)]),
    ])
    m.add_animation("Run", [
        ("Torso", "translation", [0.0, 0.2, 0.4, 0.6], [(0, 0, 0), (0, 0.06, 0), (0, 0, 0), (0, 0.06, 0)]),
        ("Hero_Arms", "rotation", [0.0, 0.3, 0.6], [euler_to_quat(0.18, 0, 0), euler_to_quat(-0.18, 0, 0), euler_to_quat(0.18, 0, 0)]),
    ])
    return m


def build_alpomish_sword():
    """Curved Turkic Qilich (Shamshir) pointing along -Z (matches WeaponPivot)."""
    m = GLBModel("AlpomishSword")
    m.add_material("steel", (0.76, 0.80, 0.86), metallic=0.95, roughness=0.18)
    m.add_material("gold", (0.92, 0.75, 0.22), metallic=0.94, roughness=0.22)
    m.add_material("leather", (0.28, 0.14, 0.08), metallic=0.05, roughness=0.80)
    m.add_material("ruby", (0.85, 0.10, 0.15), metallic=0.2, roughness=0.15, emissive=(0.25, 0.02, 0.04))

    # Hilt along Z (grip at z=0.0..-0.18)
    m.add("Hilt", "leather",
          make_cylinder(0.024, 0.022, 0.24, 10), pos=(0, 0, 0.02), rot=(math.pi * 0.5, 0, 0))
    # Pommel
    m.add("Hilt", "gold", make_sphere(0.036, 10, 8), pos=(0, 0, 0.15))
    m.add("Hilt", "ruby", make_sphere(0.022, 10, 8), pos=(0, 0, 0.185))
    # Crossguard (gold S-bar)
    m.add("Crossguard", "gold",
          make_box(0.24, 0.032, 0.042, bevel=0.008), pos=(0, 0, -0.11), flat=True)
    for side in (-1, 1):
        m.add("Crossguard", "gold",
              make_sphere(0.026, 8, 8), pos=(side * 0.125, side * 0.018, -0.11))

    # Curved shamshir blade extending toward -Z (from -0.12 to -1.25)
    spine = [
        (0.00, -0.12),
        (0.00, -0.35),
        (0.015, -0.60),
        (0.045, -0.85),
        (0.095, -1.08),
        (0.150, -1.26),
    ]
    widths = [0.068, 0.065, 0.062, 0.056, 0.042, 0.008]
    # Note: make_blade_curve uses (y, z) spine with thickness along X, blade width along Z;
    # Here we want blade extending along -Z with edge along -Y/+Y!
    # So we build vertical along +Y then rotate -90 deg around X.
    v_spine = [
        (0.00, 0.00),
        (0.23, 0.00),
        (0.48, 0.015),
        (0.73, 0.045),
        (0.96, 0.095),
        (1.14, 0.150),
    ]
    m.add("Blade", "steel",
          make_blade_curve(v_spine, widths, thickness=0.022),
          pos=(0, 0, -0.12), rot=(-math.pi * 0.5, 0, 0), flat=True)
    return m


def build_alpomish_shield():
    """Round domed Turkic Kalkan (Qalqon) shield facing -Z."""
    m = GLBModel("AlpomishShield")
    m.add_material("steel", (0.24, 0.28, 0.34), metallic=0.88, roughness=0.28)
    m.add_material("gold", (0.90, 0.74, 0.24), metallic=0.92, roughness=0.24)
    m.add_material("crimson", (0.72, 0.12, 0.14), metallic=0.1, roughness=0.55)

    # Domed dish rotated so dome faces -Z (lathe is around Y, rotate -90 around X)
    m.add("ShieldBody", "steel",
          make_lathe([
              (0.42, 0.0), (0.41, 0.03), (0.34, 0.08),
              (0.20, 0.125), (0.08, 0.15), (0.005, 0.16),
          ], segments=20), rot=(-math.pi * 0.5, 0, 0))
    # Crimson lacquer inner ring
    m.add("ShieldBody", "crimson",
          make_torus(0.28, 0.032, 20, 8), pos=(0, 0, -0.075), rot=(math.pi * 0.5, 0, 0))
    # Golden rim
    m.add("ShieldTrim", "gold",
          make_torus(0.415, 0.024, 24, 8), pos=(0, 0, -0.015), rot=(math.pi * 0.5, 0, 0))
    # Center boss & 4 ornamental bosses
    m.add("ShieldTrim", "gold",
          make_sphere(0.085, 12, 10, sx=1.0, sy=1.0, sz=0.6), pos=(0, 0, -0.145))
    for i in range(4):
        ang = i * math.pi * 0.5 + math.pi * 0.25
        m.add("ShieldTrim", "gold",
              make_sphere(0.032, 8, 8),
              pos=(math.cos(ang) * 0.24, math.sin(ang) * 0.24, -0.105))
    return m


def build_alpomish_bow():
    """Recurve Turkic steppe composite bow (Kamon)."""
    m = GLBModel("AlpomishBow")
    m.add_material("wood", (0.46, 0.24, 0.11), metallic=0.05, roughness=0.62)
    m.add_material("horn", (0.16, 0.14, 0.13), metallic=0.1, roughness=0.45)
    m.add_material("gold", (0.90, 0.74, 0.24), metallic=0.92, roughness=0.25)
    m.add_material("string", (0.94, 0.92, 0.86), metallic=0.0, roughness=0.85)

    # Recurve bow limbs via sculpted ellipsoid loft along Y
    m.add("BowLimbs", "wood",
          make_ellipsoid_loft([
              (0, -0.62, -0.16, 0.014, 0.018),
              (0, -0.48, -0.04, 0.018, 0.026),
              (0, -0.26, -0.09, 0.022, 0.032),
              (0,  0.00,  0.00, 0.025, 0.036),
              (0,  0.26, -0.09, 0.022, 0.032),
              (0,  0.48, -0.04, 0.018, 0.026),
              (0,  0.62, -0.16, 0.014, 0.018),
          ], segments=10))
    # Gold grip wrap
    m.add("Grip", "gold", make_cylinder(0.030, 0.030, 0.18, 12), pos=(0, 0, 0))
    # Horn tips (siyahs)
    for sign in (-1, 1):
        m.add("Tips", "horn",
              make_sphere(0.022, 8, 8), pos=(0, sign * 0.63, -0.17))
    # Taut bowstring
    m.add("String", "string",
          make_cylinder(0.005, 0.005, 1.24, 6), pos=(0, 0, -0.16))
    return m


# ===========================================================================
# 2. MOUNTS & ANIMALS
# ===========================================================================

def build_boychibor_horse():
    """Boychibor — Legendary winged-spirit Turkic stallion."""
    m = GLBModel("BoychiborHorse")
    m.add_material("coat", (0.95, 0.90, 0.85), metallic=0.05, roughness=0.65, texture_png=get_texture("horse_coat"))
    m.add_material("mane", (0.10, 0.07, 0.05), metallic=0.0, roughness=0.85)
    m.add_material("hoof", (0.14, 0.12, 0.11), metallic=0.1, roughness=0.50)
    m.add_material("saddle_red", (1.0, 1.0, 1.0), metallic=0.05, roughness=0.72, texture_png=get_texture("uzbek_atlas"))
    m.add_material("leather", (0.85, 0.72, 0.60), metallic=0.05, roughness=0.75, texture_png=get_texture("carved_wood"))
    m.add_material("gold", (0.90, 0.74, 0.24), metallic=0.92, roughness=0.25)

    # Barrel torso (horizontal along Z, -Z is forward)
    m.add("Body", "coat",
          make_ellipsoid_loft([
              (0, 1.18,  0.78, 0.30, 0.24),
              (0, 1.24,  0.42, 0.38, 0.34),
              (0, 1.20,  0.00, 0.36, 0.33),
              (0, 1.26, -0.48, 0.40, 0.36),
              (0, 1.22, -0.82, 0.30, 0.28),
          ], segments=14))

    # Arched muscular neck
    m.add("Neck", "coat",
          make_ellipsoid_loft([
              (0, 1.26, -0.68, 0.24, 0.26),
              (0, 1.54, -0.90, 0.18, 0.22),
              (0, 1.82, -1.06, 0.14, 0.18),
              (0, 1.98, -1.14, 0.12, 0.14),
          ], segments=12))

    # Sculpted horse head & muzzle
    m.add("Head", "coat",
          make_ellipsoid_loft([
              (0, 1.98, -1.14, 0.14, 0.16),
              (0, 1.92, -1.34, 0.11, 0.13),
              (0, 1.82, -1.56, 0.08, 0.095),
          ], segments=12))
    # Pointed ears
    for side in (-1, 1):
        m.add("Head", "coat",
              make_cylinder(0.035, 0.008, 0.16, 8),
              pos=(side * 0.08, 2.12, -1.12), rot=(-0.2, 0, -side * 0.18))
    # Flowing dark mane ridge
    for i in range(6):
        t = i / 5.0
        m.add("Mane", "mane",
              make_box(0.08, 0.16, 0.14, bevel=0.02),
              pos=(0, 1.46 + t * 0.62, -0.66 - t * 0.44), rot=(0.45, 0, 0))

    # Flowing tail
    m.add("Tail", "mane",
          make_ellipsoid_loft([
              (0, 1.24, 0.80, 0.06, 0.06),
              (0, 1.02, 0.96, 0.09, 0.09),
              (0, 0.68, 1.02, 0.075, 0.075),
              (0, 0.42, 0.98, 0.03, 0.03),
          ], segments=10))

    # 4 Muscular legs with hooves
    leg_coords = [(-0.24, -0.58), (0.24, -0.58), (-0.24, 0.56), (0.24, 0.56)]
    for idx, (lx, lz) in enumerate(leg_coords):
        m.add(f"Leg_{idx}", "coat",
              make_ellipsoid_loft([
                  (lx, 0.10, lz, 0.065, 0.07),
                  (lx, 0.54, lz, 0.072, 0.078),
                  (lx, 1.06, lz, 0.115, 0.125),
              ], segments=10))
        m.add(f"Leg_{idx}", "hoof",
              make_cylinder(0.075, 0.065, 0.12, 10), pos=(lx, 0.06, lz))

    # Ornate Turkic saddle blanket, leather saddle & golden bridle
    m.add("Saddle", "saddle_red",
          make_box(0.78, 0.12, 0.72, bevel=0.04), pos=(0, 1.48, 0.02))
    m.add("Saddle", "leather",
          make_box(0.56, 0.14, 0.52, bevel=0.04), pos=(0, 1.56, 0.02))
    m.add("Saddle", "gold",
          make_box(0.46, 0.14, 0.08, bevel=0.02), pos=(0, 1.65, -0.22))
    m.add("Saddle", "gold",
          make_torus(0.11, 0.015, 14, 8), pos=(0, 1.90, -1.36), rot=(math.pi * 0.5, 0, 0))
    return m


def build_camel():
    """Silk Road Caravan Camel with saddlebags and brass bell."""
    m = GLBModel("SilkRoadCamel")
    m.add_material("fur", (1.0, 1.0, 1.0), metallic=0.0, roughness=0.88, texture_png=get_texture("camel_fur"))
    m.add_material("fur_dark", (0.72, 0.65, 0.56), metallic=0.0, roughness=0.92, texture_png=get_texture("camel_fur"))
    m.add_material("carpet", (1.0, 1.0, 1.0), metallic=0.0, roughness=0.85, texture_png=get_texture("uzbek_atlas"))
    m.add_material("pack", (1.0, 1.0, 1.0), metallic=0.0, roughness=0.80, texture_png=get_texture("uzbek_atlas_blue"))
    m.add_material("brass", (0.86, 0.68, 0.20), metallic=0.88, roughness=0.30)

    # Torso + Bactrian twin humps
    m.add("Body", "fur",
          make_ellipsoid_loft([
              (0, 1.32,  0.75, 0.32, 0.28),
              (0, 1.38,  0.00, 0.44, 0.42),
              (0, 1.34, -0.78, 0.34, 0.32),
          ], segments=14))
    m.add("Body", "fur_dark", make_sphere(0.32, 12, 10, sx=0.85, sy=1.1, sz=0.9), pos=(0, 1.76, -0.22))
    m.add("Body", "fur_dark", make_sphere(0.30, 12, 10, sx=0.85, sy=1.05, sz=0.9), pos=(0, 1.74,  0.28))

    # Sweeping S-curved camel neck & head
    m.add("Neck", "fur",
          make_ellipsoid_loft([
              (0, 1.32, -0.74, 0.20, 0.22),
              (0, 1.18, -1.04, 0.16, 0.18),
              (0, 1.56, -1.24, 0.14, 0.16),
              (0, 1.96, -1.32, 0.12, 0.14),
          ], segments=12))
    m.add("Head", "fur",
          make_ellipsoid_loft([
              (0, 1.98, -1.30, 0.13, 0.14),
              (0, 1.95, -1.54, 0.10, 0.11),
              (0, 1.90, -1.70, 0.08, 0.085),
          ], segments=10))
    # Brass caravan bell under neck
    m.add("Bell", "brass", make_cylinder(0.075, 0.04, 0.12, 10), pos=(0, 1.06, -1.06))

    # Legs
    for idx, (lx, lz) in enumerate([(-0.26, -0.58), (0.26, -0.58), (-0.26, 0.56), (0.26, 0.56)]):
        m.add(f"Leg_{idx}", "fur",
              make_ellipsoid_loft([
                  (lx, 0.06, lz, 0.075, 0.085),
                  (lx, 0.62, lz, 0.065, 0.065),
                  (lx, 1.18, lz, 0.105, 0.11),
              ], segments=10))

    # Silk Road carpet & cargo saddlebags
    m.add("Cargo", "carpet", make_box(0.92, 0.18, 0.90, bevel=0.04), pos=(0, 1.58, 0.04))
    for side in (-1, 1):
        m.add("Cargo", "pack",
              make_box(0.28, 0.42, 0.58, bevel=0.05), pos=(side * 0.52, 1.44, 0.04))
        m.add("Cargo", "brass",
              make_box(0.30, 0.06, 0.60, bevel=0.01), pos=(side * 0.52, 1.50, 0.04))
    return m


def build_sheep():
    """Fluffy steppe Qo'y (Uzbek fat-tailed sheep)."""
    m = GLBModel("SteppeSheep")
    m.add_material("wool", (0.94, 0.92, 0.87), metallic=0.0, roughness=0.95)
    m.add_material("face", (0.18, 0.16, 0.15), metallic=0.0, roughness=0.82)
    m.add_material("horn", (0.62, 0.52, 0.36), metallic=0.0, roughness=0.65)

    # Fluffy clustered wool body
    m.add("Wool", "wool", make_sphere(0.38, 14, 12, sx=0.95, sy=0.90, sz=1.35), pos=(0, 0.58, 0))
    for (ox, oy, oz, r) in [
        (0.18, 0.64, -0.18, 0.22), (-0.18, 0.64, -0.18, 0.22),
        (0.18, 0.62,  0.20, 0.22), (-0.18, 0.62,  0.20, 0.22),
        (0.00, 0.78,  0.00, 0.24), (0.00, 0.56,  0.46, 0.20),
    ]:
        m.add("Wool", "wool", make_sphere(r, 10, 8), pos=(ox, oy, oz))

    # Dark head, ears & curved horns
    m.add("Head", "face", make_sphere(0.17, 12, 10, sx=0.85, sy=0.90, sz=1.25), pos=(0, 0.66, -0.54))
    m.add("Head", "wool", make_sphere(0.13, 10, 8), pos=(0, 0.78, -0.46))
    for side in (-1, 1):
        m.add("Head", "face",
              make_box(0.12, 0.04, 0.06, bevel=0.01),
              pos=(side * 0.16, 0.68, -0.48), rot=(0, 0, -side * 0.45))
        m.add("Head", "horn",
              make_torus(0.075, 0.022, 12, 6),
              pos=(side * 0.14, 0.74, -0.46), rot=(0, math.pi * 0.5, 0))

    # 4 slender legs
    for (lx, lz) in [(-0.16, -0.26), (0.16, -0.26), (-0.16, 0.26), (0.16, 0.26)]:
        m.add("Legs", "face", make_cylinder(0.045, 0.055, 0.44, 8), pos=(lx, 0.22, lz))
    return m


# ===========================================================================
# 3. ENEMIES & MYTHIC BOSSES
# ===========================================================================

def build_kalmyk_warrior():
    """Kalmyk Steppe Raider with spiked lamellar armor & scimitar."""
    m = GLBModel("KalmykWarrior")
    m.add_material("armor", (0.28, 0.16, 0.15), metallic=0.65, roughness=0.45)
    m.add_material("iron", (0.22, 0.23, 0.26), metallic=0.85, roughness=0.35)
    m.add_material("fur", (0.36, 0.28, 0.20), metallic=0.0, roughness=0.90)
    m.add_material("crimson", (0.68, 0.10, 0.10), metallic=0.05, roughness=0.75)
    m.add_material("skin", (0.74, 0.58, 0.46), metallic=0.0, roughness=0.78)

    add_humanoid_limbs(m, "Raider", "armor", "iron", "armor", "iron", scale=1.0)
    m.add("Torso", "armor",
          make_ellipsoid_loft([
              (0, 0.72, 0, 0.27, 0.20),
              (0, 1.08, 0, 0.29, 0.21),
              (0, 1.38, 0, 0.32, 0.22),
          ], segments=12), flat=True)
    m.add("Torso", "fur", make_torus(0.28, 0.055, 16, 8), pos=(0, 1.40, 0))
    m.add("Head", "skin", make_sphere(0.16, 12, 10), pos=(0, 1.62, 0))
    # Pointed spiked iron helmet
    m.add("Helmet", "iron",
          make_lathe([
              (0.19, 1.66), (0.17, 1.82), (0.09, 1.98), (0.01, 2.16),
          ], segments=12), flat=True)
    m.add("Helmet", "crimson", make_sphere(0.05, 8, 8), pos=(0, 2.12, 0.04))
    return m


def build_bandit_chief():
    """Heavy Bandit Chief with horned pauldrons & armored chest."""
    m = GLBModel("BanditChief")
    m.add_material("dark_iron", (0.18, 0.16, 0.18), metallic=0.82, roughness=0.35)
    m.add_material("crimson", (0.58, 0.08, 0.08), metallic=0.1, roughness=0.65)
    m.add_material("bronze", (0.68, 0.48, 0.22), metallic=0.85, roughness=0.32)
    m.add_material("bone", (0.86, 0.80, 0.68), metallic=0.0, roughness=0.72)
    m.add_material("skin", (0.66, 0.48, 0.36), metallic=0.0, roughness=0.78)

    add_humanoid_limbs(m, "Chief", "crimson", "dark_iron", "dark_iron", "bronze", scale=1.22)
    m.add("Torso", "dark_iron",
          make_ellipsoid_loft([
              (0, 0.90, 0, 0.34, 0.26),
              (0, 1.32, 0, 0.42, 0.30),
              (0, 1.68, 0, 0.46, 0.32),
          ], segments=12), flat=True)
    m.add("Torso", "bronze", make_box(0.24, 0.16, 0.08, bevel=0.02), pos=(0, 1.02, -0.28), flat=True)
    # Huge spiked pauldrons
    for side in (-1, 1):
        m.add("Pauldrons", "dark_iron",
              make_sphere(0.26, 10, 8, sx=1.1, sy=0.85, sz=1.0),
              pos=(side * 0.52, 1.66, 0), flat=True)
        m.add("Pauldrons", "bone",
              make_cylinder(0.05, 0.01, 0.30, 8),
              pos=(side * 0.64, 1.84, 0), rot=(0, 0, -side * 0.55))
    # Head & horned helm
    m.add("Head", "skin", make_sphere(0.19, 12, 10), pos=(0, 1.96, 0))
    m.add("Helmet", "dark_iron",
          make_lathe([(0.23, 2.00), (0.22, 2.18), (0.14, 2.34), (0.04, 2.42)], segments=12), flat=True)
    for side in (-1, 1):
        m.add("Helmet", "bone",
              make_cylinder(0.045, 0.01, 0.28, 8),
              pos=(side * 0.24, 2.22, -0.02), rot=(0.2, 0, -side * 0.75))
    return m


def build_steppe_giant():
    """Dasht Devi (Steppe Giant) — craggy hulking brute."""
    m = GLBModel("SteppeGiant")
    m.add_material("skin", (0.44, 0.34, 0.28), metallic=0.0, roughness=0.85)
    m.add_material("hide", (0.28, 0.18, 0.12), metallic=0.0, roughness=0.90)
    m.add_material("stone", (0.38, 0.36, 0.34), metallic=0.05, roughness=0.88)
    m.add_material("eye", (1.0, 0.45, 0.10), metallic=0.0, roughness=0.2, emissive=(1.0, 0.35, 0.05))

    add_humanoid_limbs(m, "Giant", "hide", "stone", "skin", "skin", scale=1.55)
    m.add("Torso", "skin",
          make_ellipsoid_loft([
              (0, 1.15, 0, 0.46, 0.36),
              (0, 1.75, 0, 0.62, 0.46),
              (0, 2.25, 0, 0.66, 0.48),
          ], segments=10), flat=True)
    m.add("Torso", "hide", make_cylinder(0.48, 0.50, 0.42, 10), pos=(0, 1.18, 0), flat=True)
    m.add("Head", "skin", make_sphere(0.28, 10, 8, sx=1.05, sy=0.95, sz=1.0), pos=(0, 2.62, -0.08), flat=True)
    for side in (-1, 1):
        m.add("Head", "eye", make_sphere(0.045, 8, 6), pos=(side * 0.10, 2.66, -0.32))
    return m


def build_allied_warrior():
    """Boysun Allied Botir Warrior (Azure & Gold)."""
    m = GLBModel("AlliedWarrior")
    m.add_material("azure", (0.14, 0.40, 0.68), metallic=0.08, roughness=0.68)
    m.add_material("steel", (0.42, 0.46, 0.52), metallic=0.86, roughness=0.28)
    m.add_material("gold", (0.90, 0.74, 0.24), metallic=0.92, roughness=0.25)
    m.add_material("leather", (0.32, 0.19, 0.11), metallic=0.05, roughness=0.78)
    m.add_material("skin", (0.82, 0.64, 0.50), metallic=0.0, roughness=0.75)

    add_humanoid_limbs(m, "Ally", "azure", "leather", "azure", "steel", scale=1.0)
    m.add("Torso", "azure",
          make_ellipsoid_loft([
              (0, 0.52, 0, 0.28, 0.22),
              (0, 0.90, 0, 0.26, 0.19),
              (0, 1.38, 0, 0.30, 0.21),
          ], segments=12))
    m.add("Torso", "gold", make_torus(0.26, 0.022, 16, 8), pos=(0, 0.86, 0))
    m.add("Head", "skin", make_sphere(0.155, 12, 10), pos=(0, 1.62, 0))
    m.add("Helmet", "steel",
          make_lathe([(0.185, 1.66), (0.175, 1.82), (0.08, 1.96), (0.01, 2.08)], segments=14))
    m.add("Helmet", "gold", make_torus(0.185, 0.016, 16, 8), pos=(0, 1.68, 0))
    return m


def build_boss_surxayil():
    """Surxayil — Giant Kalmyk Warlord Boss."""
    m = GLBModel("BossSurxayil")
    m.add_material("obsidian", (0.14, 0.12, 0.16), metallic=0.85, roughness=0.28)
    m.add_material("crimson", (0.64, 0.08, 0.10), metallic=0.1, roughness=0.65)
    m.add_material("gold", (0.88, 0.68, 0.18), metallic=0.92, roughness=0.26)
    m.add_material("glow", (1.0, 0.28, 0.08), metallic=0.0, roughness=0.2, emissive=(1.0, 0.22, 0.05))

    add_humanoid_limbs(m, "Surxayil", "obsidian", "obsidian", "obsidian", "gold", scale=1.45)
    m.add("Torso", "obsidian",
          make_ellipsoid_loft([
              (0, 1.10, 0, 0.42, 0.32),
              (0, 1.65, 0, 0.54, 0.40),
              (0, 2.10, 0, 0.58, 0.42),
          ], segments=14), flat=True)
    m.add("Torso", "crimson",
          make_rect_loft([
              (2.05, 0.44, 0.03, 0.0, 0.36),
              (1.20, 0.58, 0.03, 0.0, 0.44),
              (0.42, 0.68, 0.03, 0.0, 0.50),
          ]))
    for side in (-1, 1):
        m.add("Pauldrons", "obsidian",
              make_sphere(0.32, 10, 8), pos=(side * 0.66, 2.08, 0), flat=True)
        m.add("Pauldrons", "gold",
              make_cylinder(0.06, 0.01, 0.38, 8),
              pos=(side * 0.78, 2.34, 0), rot=(0, 0, -side * 0.45))
    # Warlord horned crown
    m.add("Head", "obsidian", make_sphere(0.24, 12, 10), pos=(0, 2.46, 0), flat=True)
    for side in (-1, 1):
        m.add("Head", "glow", make_sphere(0.045, 8, 6), pos=(side * 0.09, 2.50, -0.22))
        m.add("Crown", "gold",
              make_cylinder(0.055, 0.012, 0.42, 8),
              pos=(side * 0.26, 2.74, -0.02), rot=(0.15, 0, -side * 0.55))
    return m


def build_boss_dragon():
    """Yetti Boshli Qora Ajdaho — Sculpted Draconic Torso, Tail, Claws & Dorsal Spines."""
    m = GLBModel("BossDragon")
    m.add_material("scales", (1.0, 1.0, 1.0), metallic=0.35, roughness=0.42, texture_png=get_texture("dragon_scales"))
    m.add_material("belly", (0.36, 0.14, 0.10), metallic=0.15, roughness=0.60)
    m.add_material("spine", (0.68, 0.18, 0.08), metallic=0.25, roughness=0.45, emissive=(0.35, 0.06, 0.01))
    m.add_material("claw", (0.82, 0.76, 0.62), metallic=0.1, roughness=0.55)

    # Armored draconic torso
    m.add("Body", "scales",
          make_ellipsoid_loft([
              (0, 1.50,  2.80, 0.75, 0.68),
              (0, 1.85,  1.40, 1.25, 1.15),
              (0, 2.05,  0.00, 1.48, 1.32),
              (0, 2.20, -1.50, 1.35, 1.20),
              (0, 2.10, -2.60, 0.95, 0.85),
          ], segments=14), flat=True)
    # Armored chest belly plates
    for z in (-1.6, -0.8, 0.0, 0.8, 1.6):
        m.add("Body", "belly",
              make_box(1.5, 0.28, 0.65, bevel=0.06), pos=(0, 1.05, z), flat=True)
    # Dorsal glowing ridge spines
    for i in range(8):
        z = -2.1 + i * 0.72
        m.add("Spines", "spine",
              make_cylinder(0.16, 0.02, 0.75, 6), pos=(0, 3.30, z), rot=(-0.35, 0, 0), flat=True)
    # Massive clawed legs
    for (lx, lz) in [(-1.25, -1.45), (1.25, -1.45), (-1.20, 1.40), (1.20, 1.40)]:
        m.add("Legs", "scales",
              make_ellipsoid_loft([
                  (lx, 0.15, lz, 0.34, 0.38),
                  (lx, 0.95, lz, 0.38, 0.42),
                  (lx, 1.75, lz, 0.48, 0.50),
              ], segments=10), flat=True)
        for c in (-0.18, 0.0, 0.18):
            m.add("Claws", "claw",
                  make_cylinder(0.06, 0.01, 0.38, 6),
                  pos=(lx + c, 0.14, lz - 0.36), rot=(math.pi * 0.45, 0, 0))
    # Sweeping spiked tail
    m.add("Tail", "scales",
          make_ellipsoid_loft([
              (0, 1.55, 2.60, 0.72, 0.66),
              (0, 1.15, 4.20, 0.46, 0.42),
              (0, 0.75, 5.80, 0.24, 0.22),
              (0, 0.55, 7.10, 0.08, 0.08),
          ], segments=10), flat=True)
    return m


def build_boss_shaman():
    """Qalmoq Bosh Shomoni — Grand Shaman with antlered skull headdress & rune staff."""
    m = GLBModel("BossShaman")
    m.add_material("robe", (0.14, 0.09, 0.22), metallic=0.05, roughness=0.80)
    m.add_material("trim", (0.12, 0.75, 0.48), metallic=0.2, roughness=0.45, emissive=(0.06, 0.45, 0.28))
    m.add_material("bone", (0.88, 0.84, 0.74), metallic=0.0, roughness=0.70)
    m.add_material("wood", (0.28, 0.18, 0.10), metallic=0.0, roughness=0.82)

    # Flowing ritual robe
    m.add("Robe", "robe",
          make_lathe([
              (0.62, 0.0), (0.50, 0.55), (0.36, 1.15), (0.38, 1.58), (0.22, 1.72),
          ], segments=16))
    m.add("Robe", "trim", make_torus(0.58, 0.03, 18, 8), pos=(0, 0.10, 0))
    m.add("Robe", "trim", make_sphere(0.11, 10, 8), pos=(0, 1.38, -0.34))
    # Draped shoulders
    for side in (-1, 1):
        m.add("Robe", "robe",
              make_ellipsoid_loft([
                  (side * 0.42, 1.52, 0, 0.12, 0.12),
                  (side * 0.52, 1.05, -0.08, 0.10, 0.10),
              ], segments=10))
    # Skull mask & grand antlers
    m.add("Headdress", "bone", make_sphere(0.20, 12, 10, sx=0.9, sy=1.15, sz=1.0), pos=(0, 1.92, 0), flat=True)
    for side in (-1, 1):
        m.add("Headdress", "trim", make_sphere(0.038, 8, 6), pos=(side * 0.075, 1.94, -0.18))
        m.add("Headdress", "bone",
              make_cylinder(0.045, 0.015, 0.62, 8),
              pos=(side * 0.28, 2.34, 0), rot=(0, 0, -side * 0.52))
        m.add("Headdress", "bone",
              make_cylinder(0.025, 0.008, 0.30, 6),
              pos=(side * 0.44, 2.48, 0), rot=(0, 0, -side * 0.10))
    # Twisted rune staff
    m.add("Staff", "wood", make_cylinder(0.035, 0.045, 2.35, 8), pos=(0.56, 1.18, -0.14))
    m.add("Staff", "trim", make_sphere(0.13, 10, 8), pos=(0.56, 2.42, -0.14))
    return m


def build_boss_colossus():
    """Qoya Yurar Tosh Koloss — Monolithic Basalt Golem with glowing gold crystal core."""
    m = GLBModel("BossColossus")
    m.add_material("basalt", (0.26, 0.25, 0.28), metallic=0.1, roughness=0.90)
    m.add_material("moss_stone", (0.34, 0.36, 0.30), metallic=0.05, roughness=0.92)
    m.add_material("core_gold", (1.0, 0.78, 0.18), metallic=0.4, roughness=0.20, emissive=(0.95, 0.68, 0.12))

    # Massive pillar legs
    for side in (-1, 1):
        m.add("Legs", "basalt",
              make_box(0.68, 1.50, 0.74, bevel=0.10), pos=(side * 0.65, 0.75, 0), flat=True)
    # Jagged monolithic torso
    m.add("Torso", "basalt",
          make_rect_loft([
              (1.45, 0.78, 0.55),
              (2.25, 1.15, 0.75),
              (3.10, 1.32, 0.82),
              (3.45, 0.95, 0.62),
          ]), flat=True)
    # Glowing crystal core in chest
    m.add("Core", "core_gold",
          make_sphere(0.42, 8, 6), pos=(0, 2.42, -0.68), flat=True)
    # Boulder shoulders & arms
    for side in (-1, 1):
        m.add("Arms", "moss_stone",
              make_sphere(0.62, 8, 6), pos=(side * 1.55, 2.95, 0), flat=True)
        m.add("Arms", "basalt",
              make_box(0.56, 1.55, 0.58, bevel=0.09), pos=(side * 1.65, 1.85, -0.12), flat=True)
        m.add("Arms", "core_gold",
              make_box(0.62, 0.14, 0.64, bevel=0.02), pos=(side * 1.65, 1.28, -0.12), flat=True)
    # Monolithic carved stone head
    m.add("Head", "basalt",
          make_box(0.76, 0.72, 0.72, bevel=0.10), pos=(0, 3.78, -0.05), flat=True)
    m.add("Head", "core_gold",
          make_box(0.54, 0.12, 0.10, bevel=0.02), pos=(0, 3.82, -0.39), flat=True)
    return m


# ===========================================================================
# 4. NPCs
# ===========================================================================

def build_npc_villager():
    """Traditional Uzbek/Turkic NPC (Chapan to'n, belbog' sash, do'ppi)."""
    m = GLBModel("NPCVillager")
    m.add_material("robe", (1.0, 1.0, 1.0), metallic=0.0, roughness=0.80, texture_png=get_texture("chapan_striped"))
    m.add_material("sash", (1.0, 1.0, 1.0), metallic=0.0, roughness=0.75, texture_png=get_texture("uzbek_atlas"))
    m.add_material("skin", (0.84, 0.66, 0.52), metallic=0.0, roughness=0.75)
    m.add_material("doppi", (0.12, 0.12, 0.16), metallic=0.05, roughness=0.70)
    m.add_material("gold", (0.90, 0.76, 0.28), metallic=0.85, roughness=0.30)
    m.add_material("boots", (0.28, 0.16, 0.09), metallic=0.0, roughness=0.82)

    # Boots
    for side in (-1, 1):
        m.add("Boots", "boots", make_cylinder(0.08, 0.08, 0.24, 10), pos=(side * 0.13, 0.12, 0))
    # Traditional Chapan robe
    m.add("Robe", "robe",
          make_lathe([
              (0.42, 0.12), (0.36, 0.68), (0.28, 1.02), (0.32, 1.42), (0.20, 1.52),
          ], segments=16))
    # Belbog' sash
    m.add("Sash", "sash", make_torus(0.295, 0.048, 18, 8), pos=(0, 0.96, 0))
    # Sleeves & hands
    for side in (-1, 1):
        m.add("Arms", "robe",
              make_ellipsoid_loft([
                  (side * 0.34, 1.38, 0, 0.095, 0.095),
                  (side * 0.38, 0.96, -0.06, 0.08, 0.08),
              ], segments=10))
        m.add("Arms", "skin", make_sphere(0.062, 8, 8), pos=(side * 0.38, 0.90, -0.07))
    # Head & traditional embroidered do'ppi
    m.add("Head", "skin", make_sphere(0.165, 14, 12), pos=(0, 1.68, 0))
    m.add("Doppi", "doppi",
          make_rect_loft([
              (1.78, 0.16, 0.16),
              (1.90, 0.145, 0.145),
              (1.94, 0.06, 0.06),
          ]), flat=True)
    m.add("Doppi", "gold", make_torus(0.155, 0.014, 16, 6), pos=(0, 1.80, 0))
    return m


# ===========================================================================
# 5. WORLD ARCHITECTURE & PROPS
# ===========================================================================

def build_yurt():
    """Traditional Boysun O'tov (Yurt) with ornate felt dome, shanyrak & carved door."""
    m = GLBModel("BoysunYurt")
    m.add_material("felt", (1.0, 1.0, 1.0), metallic=0.0, roughness=0.95, texture_png=get_texture("uzbek_felt"))
    m.add_material("felt_band", (1.0, 1.0, 1.0), metallic=0.0, roughness=0.88, texture_png=get_texture("uzbek_atlas"))
    m.add_material("gold_trim", (0.86, 0.68, 0.22), metallic=0.35, roughness=0.55)
    m.add_material("wood", (1.0, 1.0, 1.0), metallic=0.0, roughness=0.80, texture_png=get_texture("carved_wood"))
    m.add_material("stone", (0.90, 0.90, 0.90), metallic=0.0, roughness=0.92, texture_png=get_texture("weathered_stone"))

    # Outer white felt wall & sculpted dome (Qubba)
    m.add("YurtBody", "felt",
          make_lathe([
              (3.85, 0.00), (3.70, 1.92), (3.45, 2.40),
              (2.75, 3.05), (1.75, 3.55), (0.85, 3.82),
          ], segments=24), uv_scale=0.22)
    # Crimson decorative belbog' band & golden zigzag trim
    m.add("Ornament", "felt_band",
          make_cylinder(3.78, 3.74, 0.36, 24), pos=(0, 1.72, 0), uv_scale=0.5)
    m.add("Ornament", "gold_trim", make_torus(3.76, 0.045, 24, 8), pos=(0, 1.90, 0))
    m.add("Ornament", "gold_trim", make_torus(3.78, 0.045, 24, 8), pos=(0, 1.54, 0))

    # Wooden crown (Tuynuk / Shanyrak)
    m.add("Shanyrak", "wood", make_torus(0.86, 0.11, 20, 8), pos=(0, 3.84, 0))
    for i in range(4):
        ang = i * math.pi * 0.25
        m.add("Shanyrak", "wood",
              make_box(1.66, 0.08, 0.08), pos=(0, 3.88, 0), rot=(0, ang, 0))

    # Carved wooden double door frame facing -Z
    m.add("Door", "wood", make_box(1.48, 1.96, 0.26, bevel=0.04), pos=(0, 0.98, -3.68), flat=True)
    m.add("Door", "felt_band", make_box(1.16, 1.72, 0.30, bevel=0.02), pos=(0, 0.92, -3.72), flat=True)
    m.add("Door", "gold_trim", make_box(0.08, 1.70, 0.33), pos=(0, 0.92, -3.72))
    for side in (-1, 1):
        m.add("Door", "gold_trim", make_sphere(0.06, 8, 8), pos=(side * 0.16, 0.92, -3.88))

    # Stone foundation ring
    for i in range(16):
        ang = 2.0 * math.pi * i / 16
        if abs(math.cos(ang)) < 0.35 and math.sin(ang) < 0:
            continue
        m.add("BaseStones", "stone",
              make_box(0.75, 0.26, 0.42, bevel=0.06),
              pos=(math.cos(ang) * 3.92, 0.12, math.sin(ang) * 3.92),
              rot=(0, -ang + math.pi * 0.5, 0), flat=True)
    return m


def build_ancient_balbal():
    """Qadimiy Tosh Balbal — Carved Turkic Ancestral Monolith."""
    m = GLBModel("AncientBalbal")
    m.add_material("stone", (1.0, 1.0, 1.0), metallic=0.05, roughness=0.92, texture_png=get_texture("weathered_stone"))
    m.add_material("stone_dark", (0.72, 0.70, 0.68), metallic=0.05, roughness=0.94, texture_png=get_texture("weathered_stone"))
    m.add_material("rune_glow", (0.28, 0.85, 0.95), metallic=0.1, roughness=0.30, emissive=(0.15, 0.65, 0.80))

    # Pedestal & weathered carved monolith
    m.add("Base", "stone_dark", make_box(1.25, 0.32, 1.10, bevel=0.06), pos=(0, 0.16, 0), flat=True)
    m.add("Monolith", "stone",
          make_rect_loft([
              (0.30, 0.44, 0.34),
              (1.45, 0.42, 0.32),
              (1.92, 0.38, 0.30),
              (2.42, 0.32, 0.26),
              (2.62, 0.20, 0.18),
          ]), flat=True)
    # Carved ancestral face features (brow, nose, mustache, ceremonial cup)
    m.add("Carving", "stone_dark", make_box(0.46, 0.08, 0.12, bevel=0.02), pos=(0, 2.20, -0.28), flat=True)
    m.add("Carving", "stone", make_box(0.10, 0.22, 0.12, bevel=0.02), pos=(0, 2.08, -0.30), flat=True)
    m.add("Carving", "stone_dark", make_box(0.36, 0.07, 0.10, bevel=0.02), pos=(0, 1.94, -0.29), flat=True)
    # Ceremonial cup held on chest
    m.add("Carving", "stone_dark", make_cylinder(0.11, 0.14, 0.18, 10), pos=(0, 1.38, -0.34))
    # Glowing Turkic runic band
    for y in (0.68, 0.95, 1.65):
        m.add("Runes", "rune_glow", make_box(0.56, 0.055, 0.05), pos=(0, y, -0.32))
    return m


def build_treasure_chest():
    """Ornate Silk Road Xazina Sandig'i (Treasure Chest)."""
    m = GLBModel("TreasureChest")
    m.add_material("walnut", (1.0, 1.0, 1.0), metallic=0.05, roughness=0.72, texture_png=get_texture("carved_wood"))
    m.add_material("iron", (0.20, 0.21, 0.24), metallic=0.88, roughness=0.35)
    m.add_material("gold", (0.94, 0.78, 0.22), metallic=0.95, roughness=0.20)

    # Chest base box
    m.add("Base", "walnut", make_box(0.96, 0.46, 0.62, bevel=0.03), pos=(0, 0.23, 0), flat=True)
    # Domed lid
    m.add("Lid", "walnut",
          make_cylinder(0.31, 0.31, 0.96, 14),
          pos=(0, 0.46, 0), rot=(0, 0, math.pi * 0.5))
    # Iron corner bands
    for x in (-0.42, 0.0, 0.42):
        m.add("Bands", "iron", make_box(0.07, 0.48, 0.66, bevel=0.01), pos=(x, 0.24, 0), flat=True)
        m.add("Bands", "iron",
              make_cylinder(0.325, 0.325, 0.07, 14),
              pos=(x, 0.46, 0), rot=(0, 0, math.pi * 0.5))
    # Ornate golden lock plate
    m.add("Lock", "gold", make_box(0.16, 0.18, 0.06, bevel=0.015), pos=(0, 0.44, -0.33), flat=True)
    return m


def build_siege_catapult():
    """Qamal Katapultasi (Heavy Siege Catapult / Onager)."""
    m = GLBModel("SiegeCatapult")
    m.add_material("timber", (1.0, 1.0, 1.0), metallic=0.0, roughness=0.84, texture_png=get_texture("carved_wood"))
    m.add_material("iron", (0.22, 0.23, 0.26), metallic=0.86, roughness=0.36)
    m.add_material("rope", (0.68, 0.58, 0.40), metallic=0.0, roughness=0.92)
    m.add_material("boulder", (0.90, 0.90, 0.90), metallic=0.0, roughness=0.95, texture_png=get_texture("weathered_stone"))

    # Heavy chassis beams
    for side in (-1, 1):
        m.add("Frame", "timber", make_box(0.24, 0.26, 3.20, bevel=0.03), pos=(side * 0.92, 0.62, 0), flat=True)
        # Upright A-frame posts
        m.add("Frame", "timber", make_box(0.22, 1.65, 0.24, bevel=0.02), pos=(side * 0.92, 1.48, -0.55), flat=True)
        m.add("Frame", "timber",
              make_box(0.20, 1.75, 0.22, bevel=0.02),
              pos=(side * 0.92, 1.38, 0.12), rot=(-0.45, 0, 0), flat=True)
    # Crossbeams
    for z in (-1.35, -0.55, 1.30):
        m.add("Frame", "timber", make_box(2.10, 0.24, 0.24, bevel=0.02), pos=(0, 0.62, z), flat=True)
    m.add("Frame", "timber", make_box(2.15, 0.26, 0.28, bevel=0.02), pos=(0, 2.24, -0.55), flat=True)

    # 4 Spoked iron-rimmed wheels
    for (wx, wz) in [(-1.18, -1.05), (1.18, -1.05), (-1.18, 1.05), (1.18, 1.05)]:
        m.add("Wheels", "iron",
              make_torus(0.52, 0.06, 18, 8), pos=(wx, 0.56, wz), rot=(0, 0, math.pi * 0.5))
        m.add("Wheels", "timber",
              make_cylinder(0.14, 0.14, 0.22, 10), pos=(wx, 0.56, wz), rot=(0, 0, math.pi * 0.5))
        for sp in range(4):
            ang = sp * math.pi * 0.25
            m.add("Wheels", "timber",
                  make_box(0.08, 0.98, 0.08), pos=(wx, 0.56, wz), rot=(ang, 0, 0))

    # Torsion rope drum & throwing arm with stone cup
    m.add("Arm", "rope",
          make_cylinder(0.22, 0.22, 1.85, 12), pos=(0, 0.72, -0.45), rot=(0, 0, math.pi * 0.5))
    m.add("Arm", "timber",
          make_box(0.18, 0.18, 2.50, bevel=0.02), pos=(0, 1.38, 0.42), rot=(0.52, 0, 0), flat=True)
    m.add("Arm", "iron",
          make_sphere(0.36, 10, 8, sx=1.0, sy=0.6, sz=1.0), pos=(0, 1.98, 1.48), flat=True)
    m.add("Boulder", "boulder",
          make_sphere(0.32, 8, 6), pos=(0, 2.20, 1.48), flat=True)
    return m


# ===========================================================================
# Main Export Pipeline
# ===========================================================================

MODELS = [
    ("hero/alpomish_hero.glb",        build_alpomish_hero),
    ("hero/alpomish_sword.glb",       build_alpomish_sword),
    ("hero/alpomish_shield.glb",      build_alpomish_shield),
    ("hero/alpomish_bow.glb",         build_alpomish_bow),
    ("creatures/boychibor_horse.glb", build_boychibor_horse),
    ("creatures/camel.glb",           build_camel),
    ("creatures/sheep.glb",           build_sheep),
    ("enemies/kalmyk_warrior.glb",    build_kalmyk_warrior),
    ("enemies/bandit_chief.glb",      build_bandit_chief),
    ("enemies/steppe_giant.glb",      build_steppe_giant),
    ("enemies/allied_warrior.glb",    build_allied_warrior),
    ("enemies/boss_surxayil.glb",     build_boss_surxayil),
    ("enemies/boss_dragon.glb",       build_boss_dragon),
    ("enemies/boss_shaman.glb",       build_boss_shaman),
    ("enemies/boss_colossus.glb",     build_boss_colossus),
    ("npcs/npc_villager.glb",         build_npc_villager),
    ("world/yurt.glb",                build_yurt),
    ("world/ancient_balbal.glb",      build_ancient_balbal),
    ("world/treasure_chest.glb",      build_treasure_chest),
    ("world/siege_catapult.glb",      build_siege_catapult),
] + WORLD_MODELS + HERO_GEAR_MODELS


def main():
    total_bytes = 0
    total_tris = 0
    print(f"Generating {len(MODELS)} glTF 2.0 (.glb) 3D models into {OUT_DIR}...")
    for rel_path, builder in MODELS:
        out_path = os.path.join(OUT_DIR, rel_path)
        model = builder()
        n_bytes, n_tris = model.export_glb(out_path)
        total_bytes += n_bytes
        total_tris += n_tris
        print(f"  [OK] {rel_path:<34} {n_tris:5d} tris | {n_bytes / 1024:6.1f} KB")
    print(f"\nDone! {len(MODELS)} models generated: {total_tris:,} triangles, {total_bytes / 1024:.1f} KB total.")


if __name__ == "__main__":
    main()
