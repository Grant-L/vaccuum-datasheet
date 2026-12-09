# vacuum-datasheet

A characterization sheet for the vacuum, built from published measurements.

The working hypothesis is that the vacuum can be treated as a physical material
because it has material properties. This repository does not argue for any one
model of that material. It records what has been measured, under what bias and
at what frequency, and what each measurement allows.

## Three layers, kept apart

| Layer | Where | What it holds | Who can dispute it |
| --- | --- | --- | --- |
| 1. Measurements | `data/measurements.csv` | Published results, each with a source and a source status | Only by checking the source |
| 2. Conversion | `scripts/build_map.py` | Arithmetic that turns a result into a common number | Anyone, by rerunning it |
| 3. Response laws | `laws/response_laws.py` | Candidate laws for how the vacuum responds, and which measurements each claims to answer to | Anyone; this is the hypothesis layer |

A reader can accept layer 1 and reject layers 2 and 3.

## The common number

Every response law is reduced to one equivalent yield field `E_y`, defined by
the leading birefringence a probe sees:

    delta_n = (1/2) * (E / E_y)^2

The one-loop (Euler-Heisenberg) prediction corresponds to `E_y` of about
5.3e19 V/m, or 40 Schwinger fields. A polarization signal scales as
`delta_n^2`, so an upper limit `R` on the signal relative to one loop gives

    E_y >= E_y(one loop) / R^(1/4)

## Run it

    pip install -r requirements.txt
    make verify

`make verify` is the one gate, and CI runs it on every push. It does four
things:

1. **Source gate** (`scripts/check_sources.py`). Every measurement row must
   name its source and say how well it was read. A row marked `opened_quoted`
   must carry a verbatim excerpt and the date it was read.
2. **Constants gate** (`scripts/check_constants.py`). Physical constants are
   typed once, in `constants.py`. A matching literal anywhere else fails.
3. **Rebuild.** `out/yield_floors.csv`, `out/operating_point_map.png` and
   `STATUS.md` are regenerated.
4. **Drift check.** The build fails if the regenerated table or board differs
   from what is committed. The figure is not compared, because rendering
   varies between library versions.

`STATUS.md` is the status board. It is generated from the data and is never
edited by hand.

### Source status

| Value | Meaning |
| --- | --- |
| `opened_quoted` | The source was opened and the row carries a verbatim excerpt |
| `opened_summary` | The source was opened but no verbatim excerpt was kept |
| `via_secondary` | The figure is quoted through another paper |
| `recalled` | From memory; not checked against any source |

Excerpts in this first pass were taken through a page-reading tool and should
be confirmed against the papers themselves.

## First-pass results

| Measurement | Law it bounds | Yield floor |
| --- | --- | --- |
| European XFEL pump-probe, 2026 | Any birefringent law that responds to radiation | 3.3e18 V/m (2.5 Schwinger fields) |
| PVLAS static magnet | Laws keyed on field magnitude | 2.0e19 V/m (15 Schwinger fields) |
| Magnetar surface fields | Laws keyed on field magnitude | 1.5e19 V/m, as an existence argument |

No row bounds the invariant-keyed (Born-Infeld class) law yet, because it gives
no birefringence.

## Status and limits

This is a first pass and several things are not done.

- **Source status.** Four of the eight rows carry a verbatim excerpt from an
  opened source. Two were opened without an excerpt, and two are recalled.
  The recalled rows must be checked before anything depends on them.
- **The XFEL paper** was read through extractions of its full text, not the PDF.
- **Field values** for muonic hydrogen and hydrogen-like uranium are estimates
  computed here, not published numbers.
- **No conversion exists yet** for the two atomic rows.
- **The map covers field strength against frequency only.** Gravitational
  potential and velocity are separate bias axes and are not drawn. Velocity
  matters most: relativistic mass increase is itself a saturating response,
  tested close to its limit in accelerators, and it belongs on the map.
- **The magnetar row** is an existence argument and depends on emission models.

## Layout

    data/measurements.csv      layer 1
    scripts/build_map.py       layer 2
    laws/response_laws.py      layer 3
    constants.py               the only place constants are typed
    scripts/check_*.py         the two gates
    scripts/build_board.py     generates STATUS.md
    out/                       generated files
