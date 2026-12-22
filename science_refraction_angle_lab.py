"""Refraction angle lab: Snell's law, critical angle and dispersion."""

import math
from dataclasses import dataclass

# Refractive indices near 589 nm (sodium D line), dimensionless.
MEDIA = {
    "vacuum": 1.00000,
    "air": 1.00029,
    "ice": 1.309,
    "water": 1.333,
    "ethanol": 1.361,
    "glass (crown)": 1.520,
    "glass (flint)": 1.620,
    "diamond": 2.417,
}

# Cauchy coefficients n(lambda) = A + B/lambda^2, lambda in micrometres.
CAUCHY = {
    "water": (1.324, 0.00311),
    "glass (crown)": (1.504, 0.00420),
    "glass (flint)": (1.595, 0.00900),
    "diamond": (2.378, 0.01260),
}


@dataclass
class RefractionResult:
    incident_deg: float
    refracted_deg: float | None  # None means total internal reflection
    total_internal_reflection: bool
    deviation_deg: float | None


def refractive_index(medium: str) -> float:
    try:
        return MEDIA[medium.lower()]
    except KeyError:
        raise ValueError(f"unknown medium: {medium!r}; known: {sorted(MEDIA)}") from None


def refract(angle_deg: float, n1: float, n2: float) -> RefractionResult:
    """Apply Snell's law n1*sin(theta1) = n2*sin(theta2)."""
    if not 0.0 <= angle_deg <= 90.0:
        raise ValueError("incident angle must be between 0 and 90 degrees")
    sin_theta2 = n1 * math.sin(math.radians(angle_deg)) / n2
    if sin_theta2 > 1.0:
        return RefractionResult(angle_deg, None, True, None)
    theta2 = math.degrees(math.asin(sin_theta2))
    return RefractionResult(angle_deg, theta2, False, angle_deg - theta2)


def critical_angle_deg(n_dense: float, n_rare: float) -> float | None:
    """Angle beyond which light cannot escape the denser medium."""
    if n_dense <= n_rare:
        return None  # no critical angle going into a denser medium
    return math.degrees(math.asin(n_rare / n_dense))


def speed_in_medium(n: float) -> float:
    """Speed of light in a medium, m/s."""
    return 299_792_458.0 / n


def apparent_depth(real_depth_m: float, n_object_medium: float, n_observer_medium: float = 1.0) -> float:
    """How shallow a submerged object looks when viewed from near-vertical."""
    return real_depth_m * n_observer_medium / n_object_medium


def index_at_wavelength(medium: str, wavelength_nm: float) -> float:
    """Cauchy dispersion model; shorter (bluer) light bends more."""
    if medium.lower() not in CAUCHY:
        raise ValueError(f"no dispersion data for {medium!r}")
    a, b = CAUCHY[medium.lower()]
    lam_um = wavelength_nm / 1000.0
    return a + b / (lam_um ** 2)


def prism_minimum_deviation(apex_deg: float, n: float) -> float:
    """Minimum deviation of a prism surrounded by air, in degrees."""
    half = math.radians(apex_deg / 2.0)
    return math.degrees(2.0 * math.asin(n * math.sin(half))) - apex_deg


def describe(from_medium: str, to_medium: str, angle_deg: float) -> str:
    n1, n2 = refractive_index(from_medium), refractive_index(to_medium)
    result = refract(angle_deg, n1, n2)
    if result.total_internal_reflection:
        crit = critical_angle_deg(n1, n2)
        return (f"{from_medium} -> {to_medium} at {angle_deg:.1f} deg: "
                f"TOTAL INTERNAL REFLECTION (critical angle {crit:.2f} deg)")
    bend = "towards" if n2 > n1 else "away from"
    return (f"{from_medium} -> {to_medium} at {angle_deg:.1f} deg: "
            f"refracts to {result.refracted_deg:.2f} deg "
            f"(bends {bend} the normal, deviation {result.deviation_deg:+.2f} deg)")


def main() -> None:
    print("=== Refraction Angle Lab ===")
    cases = [
        ("air", "water", 30.0),
        ("air", "water", 60.0),
        ("air", "glass (crown)", 45.0),
        ("water", "air", 30.0),
        ("water", "air", 60.0),   # past the critical angle
        ("glass (flint)", "air", 50.0),
        ("air", "diamond", 45.0),
    ]
    for src, dst, angle in cases:
        print(" ", describe(src, dst, angle))
    print()
    for medium in ("water", "glass (crown)", "diamond"):
        n = refractive_index(medium)
        crit = critical_angle_deg(n, refractive_index("air"))
        print(f"{medium:14s} n={n:.3f}  light speed={speed_in_medium(n) / 1e6:6.1f} Mm/s  "
              f"critical angle to air={crit:.2f} deg")
    print()
    print(f"A coin 1.20 m deep in water looks {apparent_depth(1.20, MEDIA['water']):.2f} m deep.")
    print("Dispersion in crown glass (why prisms split white light):")
    for label, nm in (("red", 650), ("green", 532), ("blue", 450), ("violet", 405)):
        print(f"  {label:6s} {nm} nm -> n = {index_at_wavelength('glass (crown)', nm):.5f}")
    print(f"60 deg crown-glass prism, minimum deviation: "
          f"{prism_minimum_deviation(60.0, MEDIA['glass (crown)']):.2f} deg")


if __name__ == "__main__":
    main()
