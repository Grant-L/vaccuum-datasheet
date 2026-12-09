"""Layer 3: response laws.

Each law says which measurements it claims to respond to. Nothing here is a
measurement. A critic can accept data/measurements.csv and reject any law.

A law is described by the sectors it is keyed on. A measurement bounds a law
only if the measurement's bias_kind is in the law's sectors.

Common number: the equivalent yield field E_y, defined by the leading
birefringence a probe sees,

    delta_n = (1/2) * (E / E_y)**2

For a magnetic bias, E is c*B.
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class ResponseLaw:
    key: str
    name: str
    sectors: tuple          # bias kinds the law responds to
    birefringent: bool      # does a polarization measurement see it at all
    hard_yield: bool        # does the response end at a finite field magnitude, whatever its source
    description: str


LAWS = (
    ResponseLaw(
        key="radiation_keyed",
        name="Saturating permittivity, radiation only",
        sectors=("radiation",),
        birefringent=True,
        hard_yield=False,
        description=(
            "Elliptic saturation of the permittivity that responds to a "
            "propagating pump and not to held static fields. AVE-Core's "
            "birefringence Letter is one member, with E_y = 1.13e17 V/m."
        ),
    ),
    ResponseLaw(
        key="magnitude_keyed",
        name="Saturating response, any field magnitude",
        sectors=("radiation", "static_E", "static_B"),
        birefringent=True,
        hard_yield=True,
        description=(
            "The same saturation responds to field magnitude whatever its "
            "source: radiation, static electric or static magnetic."
        ),
    ),
    ResponseLaw(
        key="invariant_keyed",
        name="Invariant-keyed, zero birefringence (Born-Infeld class)",
        sectors=("radiation", "static_E", "static_B"),
        birefringent=False,
        hard_yield=False,
        description=(
            "Responds only through the Lorentz invariants and gives a common "
            "index shift with no birefringence, so polarization measurements "
            "do not bound it. A pure magnetic field of any strength is allowed, "
            "so the existence of magnetars does not bound it either."
        ),
    ),
)
