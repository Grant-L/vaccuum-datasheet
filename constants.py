"""The only place physical constants are typed. CODATA 2018 values, SI units.

scripts/check_constants.py fails the build if one of these numbers appears as
a literal anywhere else in the repository's code.
"""

import math

ALPHA = 7.2973525693e-3          # fine-structure constant
M_E = 9.1093837015e-31           # electron mass, kg
C = 299792458.0                  # speed of light, m/s
E_CHARGE = 1.602176634e-19       # elementary charge, C
HBAR = 1.054571817e-34           # reduced Planck constant, J s
H = 2 * math.pi * HBAR           # Planck constant, J s
EPSILON_0 = 8.8541878128e-12     # vacuum permittivity, F/m
MU_0 = 1.25663706212e-6          # vacuum permeability, H/m
K_B = 1.380649e-23               # Boltzmann constant, J/K

# Derived scales used by the map.
E_SCHWINGER = M_E**2 * C**3 / (E_CHARGE * HBAR)   # V/m
F_COMPTON = M_E * C**2 / H                        # Hz

# One-loop (Euler-Heisenberg) birefringence written as
# delta_n = (1/2)(E/E_y)^2. The one-loop coefficient for a probe against a
# linearly polarized field is (2*alpha/(15*pi)) * (E/E_S)^2, so:
E_Y_ONE_LOOP = E_SCHWINGER * math.sqrt(15 * math.pi / (4 * ALPHA))   # V/m
