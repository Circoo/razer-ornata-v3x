import math
import os
import tkinter as tk
from tkinter import messagebox


BASE = os.path.dirname(os.path.abspath(__file__))
COLOR_DB = os.path.join(BASE, "ornata-colors.tsv")


def load_colors():
    colors = {}
    color_names_by_hex = {}

    try:
        with open(COLOR_DB, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()

                if not line:
                    continue

                hex_value, name = line.split("\t", 1)
                hex_value = "#" + hex_value.strip().lower()
                name = name.strip()
                if not name.isascii():
                    continue

                colors[name.casefold()] = hex_value
                color_names_by_hex.setdefault(hex_value, name)

    except Exception as e:
        messagebox.showerror(
            "Razer Ornata V3 X",
            f"Could not load color database:\n{e}"
        )

    return colors, color_names_by_hex


def pivot_rgb(value):
    value /= 255.0

    if value <= 0.04045:
        return value / 12.92

    return ((value + 0.055) / 1.055) ** 2.4


def rgb_to_lab(r, g, b):
    red = pivot_rgb(r)
    green = pivot_rgb(g)
    blue = pivot_rgb(b)

    x = (
        red * 0.4124564
        + green * 0.3575761
        + blue * 0.1804375
    )

    y = (
        red * 0.2126729
        + green * 0.7151522
        + blue * 0.0721750
    )

    z = (
        red * 0.0193339
        + green * 0.1191920
        + blue * 0.9503041
    )

    x /= 0.95047
    y /= 1.00000
    z /= 1.08883

    def pivot_xyz(value):
        if value > 0.008856:
            return value ** (1.0 / 3.0)

        return (7.787 * value) + (16.0 / 116.0)

    x = pivot_xyz(x)
    y = pivot_xyz(y)
    z = pivot_xyz(z)

    return (
        (116.0 * y) - 16.0,
        500.0 * (x - y),
        200.0 * (y - z)
    )


def ciede2000(first, second):
    L1, a1, b1 = first
    L2, a2, b2 = second

    pi = math.pi

    C1 = math.sqrt(a1 * a1 + b1 * b1)
    C2 = math.sqrt(a2 * a2 + b2 * b2)

    C_bar = (C1 + C2) / 2.0

    G = 0.5 * (
        1.0
        - math.sqrt(
            C_bar ** 7
            / (C_bar ** 7 + 25.0 ** 7)
        )
    )

    a1_prime = (1.0 + G) * a1
    a2_prime = (1.0 + G) * a2

    C1_prime = math.sqrt(
        a1_prime ** 2 + b1 ** 2
    )

    C2_prime = math.sqrt(
        a2_prime ** 2 + b2 ** 2
    )

    h1_prime = math.atan2(b1, a1_prime)

    if h1_prime < 0:
        h1_prime += 2.0 * pi

    h2_prime = math.atan2(b2, a2_prime)

    if h2_prime < 0:
        h2_prime += 2.0 * pi

    delta_L_prime = L2 - L1
    delta_C_prime = C2_prime - C1_prime

    delta_h_prime = h2_prime - h1_prime

    if C1_prime * C2_prime == 0:
        delta_h_prime = 0.0
    elif delta_h_prime > pi:
        delta_h_prime -= 2.0 * pi
    elif delta_h_prime < -pi:
        delta_h_prime += 2.0 * pi

    delta_H_prime = (
        2.0
        * math.sqrt(C1_prime * C2_prime)
        * math.sin(delta_h_prime / 2.0)
    )

    L_bar_prime = (L1 + L2) / 2.0
    C_bar_prime = (C1_prime + C2_prime) / 2.0

    if C1_prime * C2_prime == 0:
        h_bar_prime = h1_prime + h2_prime
    elif abs(h1_prime - h2_prime) <= pi:
        h_bar_prime = (h1_prime + h2_prime) / 2.0
    elif h1_prime + h2_prime < 2.0 * pi:
        h_bar_prime = (
            (h1_prime + h2_prime + 2.0 * pi)
            / 2.0
        )
    else:
        h_bar_prime = (
            (h1_prime + h2_prime - 2.0 * pi)
            / 2.0
        )

    T = (
        1.0
        - 0.17 * math.cos(h_bar_prime - pi / 6.0)
        + 0.24 * math.cos(2.0 * h_bar_prime)
        + 0.32 * math.cos(3.0 * h_bar_prime + pi / 30.0)
        - 0.20 * math.cos(4.0 * h_bar_prime - 21.0 * pi / 60.0)
    )

    delta_theta = (
        30.0 * pi / 180.0
        * math.exp(
            -(
                (
                    h_bar_prime * 180.0 / pi
                    - 275.0
                ) / 25.0
            ) ** 2
        )
    )

    R_C = 2.0 * math.sqrt(
        C_bar_prime ** 7
        / (C_bar_prime ** 7 + 25.0 ** 7)
    )

    S_L = (
        1.0
        + (
            0.015
            * (L_bar_prime - 50.0) ** 2
        )
        / math.sqrt(
            20.0
            + (L_bar_prime - 50.0) ** 2
        )
    )

    S_C = 1.0 + 0.045 * C_bar_prime
    S_H = 1.0 + 0.015 * C_bar_prime * T

    R_T = (
        -math.sin(2.0 * delta_theta)
        * R_C
    )

    term_L = delta_L_prime / S_L
    term_C = delta_C_prime / S_C
    term_H = delta_H_prime / S_H

    return math.sqrt(
        term_L ** 2
        + term_C ** 2
        + term_H ** 2
        + R_T * term_C * term_H
    )


def find_closest_color(r, g, b, colors_db):
    target = rgb_to_lab(r, g, b)

    best_name = "Unknown"
    best_hex = "#%02x%02x%02x" % (r, g, b)
    best_distance = float("inf")

    for name, hex_value in colors_db.items():
        value = hex_value.lstrip("#")

        if len(value) != 6:
            continue

        cr = int(value[0:2], 16)
        cg = int(value[2:4], 16)
        cb = int(value[4:6], 16)

        distance = ciede2000(
            target,
            rgb_to_lab(cr, cg, cb)
        )

        if distance < best_distance:
            best_distance = distance
            best_name = name
            best_hex = hex_value

    return best_name, best_hex, best_distance
