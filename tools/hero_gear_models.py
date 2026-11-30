#!/usr/bin/env python3
"""
Stage 12: Legendary 3D Weapon, Shield & Golden Armor Evolution Models (.glb)
for Alpomish's blacksmith & skill-tree visual upgrades.
"""

import math
from glb_builder import (
    GLBModel,
    make_blade_curve,
    make_box,
    make_cylinder,
    make_ellipsoid_loft,
    make_lathe,
    make_sphere,
    make_torus,
)
from texture_generator import get_texture


def build_alpomish_sword_gold():
    """Oltin Alp Qilichi — Legendary radiant Damascus/Gold shamshir with rune glow."""
    m = GLBModel("AlpomishSwordGold")
    m.add_material("damascus", (0.95, 0.96, 1.0), metallic=0.96, roughness=0.14, texture_png=get_texture("lamellar_steel"))
    m.add_material("gold", (0.98, 0.80, 0.22), metallic=0.96, roughness=0.18)
    m.add_material("rune_glow", (0.30, 0.90, 1.0), metallic=0.2, roughness=0.15, emissive=(0.25, 0.80, 1.0))
    m.add_material("crimson", (1.0, 1.0, 1.0), metallic=0.1, roughness=0.55, texture_png=get_texture("uzbek_atlas"))

    # Wrapped crimson/gold hilt
    m.add("Hilt", "crimson", make_cylinder(0.026, 0.024, 0.26, 10), pos=(0, 0, 0.02), rot=(math.pi * 0.5, 0, 0))
    m.add("Hilt", "gold", make_sphere(0.044, 10, 8), pos=(0, 0, 0.16))
    m.add("Hilt", "rune_glow", make_sphere(0.028, 10, 8), pos=(0, 0, 0.20))

    # Winged golden crossguard
    m.add("Crossguard", "gold", make_box(0.32, 0.04, 0.05, bevel=0.01), pos=(0, 0, -0.11), flat=True)
    for side in (-1, 1):
        m.add("Crossguard", "gold", make_box(0.10, 0.06, 0.04, bevel=0.008),
              pos=(side * 0.18, side * 0.025, -0.13), rot=(0, 0, side * 0.35), flat=True)

    # Longer, wider radiant curved blade (-Z)
    v_spine = [(0.0, 0.0), (0.26, 0.0), (0.55, 0.02), (0.86, 0.06), (1.14, 0.12), (1.36, 0.19)]
    widths = [0.082, 0.078, 0.074, 0.066, 0.048, 0.010]
    m.add("Blade", "damascus", make_blade_curve(v_spine, widths, thickness=0.026),
          pos=(0, 0, -0.12), rot=(-math.pi * 0.5, 0, 0), flat=True)
    # Glowing rune spine along blade
    m.add("BladeGlow", "rune_glow", make_cylinder(0.010, 0.006, 0.85, 8),
          pos=(0, 0.02, -0.58), rot=(math.pi * 0.5, 0, 0))
    return m


def build_alpomish_shield_legend():
    """Afsonaviy Quyosh Qalqoni — Radiant golden Turkic war shield with sapphire boss."""
    m = GLBModel("AlpomishShieldLegend")
    m.add_material("gold", (0.96, 0.78, 0.22), metallic=0.95, roughness=0.20)
    m.add_material("azure", (1.0, 1.0, 1.0), metallic=0.2, roughness=0.55, texture_png=get_texture("uzbek_atlas_blue"))
    m.add_material("sapphire", (0.20, 0.75, 1.0), metallic=0.3, roughness=0.12, emissive=(0.18, 0.65, 1.0))

    m.add("ShieldBody", "azure",
          make_lathe([
              (0.46, 0.0), (0.45, 0.035), (0.37, 0.09),
              (0.22, 0.14), (0.09, 0.165), (0.005, 0.175),
          ], segments=24), rot=(-math.pi * 0.5, 0, 0))
    m.add("ShieldTrim", "gold", make_torus(0.455, 0.032, 24, 8), pos=(0, 0, -0.015), rot=(math.pi * 0.5, 0, 0))
    m.add("ShieldTrim", "gold", make_torus(0.28, 0.020, 20, 8), pos=(0, 0, -0.09), rot=(math.pi * 0.5, 0, 0))
    m.add("ShieldCore", "sapphire", make_sphere(0.10, 12, 10, sx=1.0, sy=1.0, sz=0.65), pos=(0, 0, -0.155))
    for i in range(8):
        ang = i * (math.pi * 0.25)
        m.add("ShieldTrim", "gold", make_box(0.035, 0.16, 0.025),
              pos=(math.cos(ang) * 0.22, math.sin(ang) * 0.22, -0.12), rot=(0, 0, ang + math.pi * 0.5))
    return m


def build_alpomish_crown_armor():
    """Afsonaviy Oltin Sovut — Ornate golden cuirass & winged pauldrons overlay for Alpomish."""
    m = GLBModel("AlpomishCrownArmor")
    m.add_material("gold", (0.96, 0.78, 0.22), metallic=0.94, roughness=0.22)
    m.add_material("steel", (0.95, 0.96, 1.0), metallic=0.92, roughness=0.22, texture_png=get_texture("lamellar_steel"))
    m.add_material("gem", (0.25, 0.85, 1.0), metallic=0.2, roughness=0.15, emissive=(0.20, 0.70, 0.95))

    # Reinforced gilded cuirass shell over torso
    m.add("Cuirass", "steel",
          make_ellipsoid_loft([
              (0, 0.84, 0, 0.27, 0.20),
              (0, 1.12, 0, 0.31, 0.23),
              (0, 1.38, 0, 0.34, 0.24),
          ], segments=14), flat=True)
    for y in (0.92, 1.12, 1.32):
        m.add("Cuirass", "gold", make_torus(0.30, 0.022, 18, 8), pos=(0, y, 0), scale=(1.05, 1.0, 0.78))
    m.add("Cuirass", "gem", make_sphere(0.065, 10, 8), pos=(0, 1.24, -0.24))

    # Winged golden pauldrons
    for side in (-1, 1):
        m.add("Pauldrons", "gold",
              make_sphere(0.195, 12, 10, sx=1.15, sy=0.78, sz=1.1),
              pos=(side * 0.40, 1.44, 0), rot=(0, 0, -side * 0.32), flat=True)
        m.add("Pauldrons", "gold",
              make_box(0.05, 0.24, 0.14, bevel=0.01),
              pos=(side * 0.54, 1.56, 0.04), rot=(0.2, 0, -side * 0.55), flat=True)
    return m


def build_boss_ultontoz():
    """Ultontoz — Usurper Warlord Boss in stolen dark-crimson royal armor & jagged crown."""
    m = GLBModel("BossUltontoz")
    m.add_material("royal_dark", (0.85, 0.72, 0.72), metallic=0.15, roughness=0.65, texture_png=get_texture("uzbek_atlas"))
    m.add_material("obsidian", (0.16, 0.14, 0.18), metallic=0.88, roughness=0.28, texture_png=get_texture("lamellar_steel"))
    m.add_material("gold", (0.94, 0.76, 0.20), metallic=0.95, roughness=0.22)
    m.add_material("venom", (0.20, 0.92, 0.35), metallic=0.2, roughness=0.20, emissive=(0.12, 0.78, 0.25))
    m.add_material("skin", (0.72, 0.56, 0.44), metallic=0.0, roughness=0.78)

    # Tall regal armored robe & boots
    for side in (-1, 1):
        m.add("Legs", "obsidian", make_cylinder(0.11, 0.12, 0.85, 10), pos=(side * 0.18, 0.42, 0))
    m.add("Torso", "royal_dark",
          make_lathe([(0.52, 0.18), (0.44, 0.85), (0.36, 1.30), (0.42, 1.78), (0.26, 1.92)], segments=16))
    m.add("Torso", "obsidian",
          make_ellipsoid_loft([(0, 1.15, 0, 0.36, 0.26), (0, 1.65, 0, 0.42, 0.28)], segments=14), flat=True)
    m.add("Torso", "gold", make_torus(0.38, 0.032, 18, 8), pos=(0, 1.12, 0))
    # Spiked dark pauldrons
    for side in (-1, 1):
        m.add("Pauldrons", "obsidian", make_sphere(0.22, 10, 8), pos=(side * 0.48, 1.74, 0), flat=True)
        m.add("Pauldrons", "gold", make_cylinder(0.045, 0.008, 0.30, 8),
              pos=(side * 0.58, 1.94, 0), rot=(0, 0, -side * 0.5))
    # Head & jagged usurper crown
    m.add("Head", "skin", make_sphere(0.19, 12, 10), pos=(0, 2.08, 0))
    m.add("Crown", "gold", make_torus(0.20, 0.03, 18, 8), pos=(0, 2.22, 0))
    for i in range(6):
        ang = i * (math.pi / 3.0)
        m.add("Crown", "gold", make_cylinder(0.035, 0.006, 0.22, 6),
              pos=(math.cos(ang) * 0.19, 2.34, math.sin(ang) * 0.19))
    # Venomous gilded spear
    m.add("Spear", "obsidian", make_cylinder(0.03, 0.03, 2.6, 8), pos=(0.56, 1.35, -0.25))
    m.add("Spear", "venom", make_cylinder(0.08, 0.006, 0.55, 6), pos=(0.56, 2.75, -0.25), flat=True)
    return m


HERO_GEAR_MODELS = [
    ("hero/alpomish_sword_gold.glb",    build_alpomish_sword_gold),
    ("hero/alpomish_shield_legend.glb", build_alpomish_shield_legend),
    ("hero/alpomish_crown_armor.glb",   build_alpomish_crown_armor),
    ("enemies/boss_ultontoz.glb",       build_boss_ultontoz),
]
