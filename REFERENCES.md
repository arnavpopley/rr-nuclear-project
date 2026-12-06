# References

Every source cited in `params.py`, `DECISIONS.md` and the README logs.
All were opened and read on 4 Dec 2026. "Checked in text" means the
quoted value was also confirmed against the extracted text of the
downloaded PDF before it was used; the others were read by a research
subagent, which reported the page and a verbatim quote.

| Key | Citation | URL | Used for |
|---|---|---|---|
| [N] | OECD/NEA, *Benchmark of the Modular High-Temperature Gas-Cooled Reactor (MHTGR)-350 MW Core Design, Volumes I and II*, NEA/NSC/R(2017)4, 2018 | https://www.oecd-nea.org/upload/docs/application/pdf/2020-01/dir1/nsc-r2017-4.pdf | Block geometry (Table I.3, checked in text), TRISO and compact (Table I.4, checked in text), burnable poison compact (Table I.5), MHTGR control rods and reserve shutdown (pp.13-23), 1% shutdown margin (p.13), graphite conductivity (Table AIV.2), specific heat (Table AIV.3), vessel properties (Table AIV.12), RCCS boundary (Table I.10), 5.9 MW/m3 design basis (p.13); fuel temperature limit in a conduction cool-down, SiC below about 1,600 C (p.13, checked in text) |
| [S2] | G. Strydom, *IAEA CRP on HTGR Uncertainty Analysis: Prismatic HTGR Benchmark Specification, Phase II*, INL/EXT-18-44815 Rev. 0, 2018 | https://inldigitallibrary.inl.gov/sites/sti/sti/Sort_4808.pdf | TRISO radii (Table 1, checked in text), number densities incl. 1.45 g/cm3 matrix and 1.85 g/cm3 H-451 (Table 2, Tables D-1 and D-2, checked in text), burnable poison particle (Table 1, Table 2) |
| [R] | G. Strydom, J. Ortensi, S. Sen, H. Hammer, *INL Results for Phases I and III of the OECD/NEA MHTGR-350 Benchmark*, INL/EXT-13-30176, 2013 | https://www.osti.gov/servlets/purl/1129932 | Sanity values: fresh block supercell k-inf, cold to hot defect (Table 20, p.63) |
| [L] | OECD/NEA, *Coupled Neutronic/Thermal-Fluid Benchmark of the MHTGR-350: Results for the Lattice Physics Exercises*, NEA/NSC/R(2019)6, in INL/LTD-17-43900 | https://inldigitallibrary.inl.gov/sites/sti/sti/Sort_3913.pdf | Sanity value: supercell eigenvalue change 293.6 to 1200 K (p.23) |
| [H] | J.D. Bess, N. Fujimoto, B.H. Dolphin, L. Snoj, A. Zukeran, *Evaluation of the Start-Up Core Physics Tests at Japan's High Temperature Engineering Test Reactor (Fully-Loaded Core)*, INL/EXT-08-14767 Rev. 2 (IRPhEP HTTR-GCR-RESR-001), 2010 | https://inldigitallibrary.inl.gov/sites/sti/sti/4460716.pdf | Control rod guide column (pp.70, 78, 80, 146, 247), control rod absorber and sleeves (pp.73, 75, Table 3.7 p.215), Alloy 800H (Table 2.51, checked in text), shutdown criterion (p.71), measured excess reactivity and shutdown margin (pp.117-119) |
| [H3] | J.D. Bess, N. Fujimoto et al., *Evaluation of Zero-Power, Elevated-Temperature Measurements at Japan's HTTR*, INL/EXT-10-19627 (HTTR-GCR-RESR-003), 2011 | https://inldigitallibrary.inl.gov/sites/sti/sti/4731792.pdf | Measured isothermal temperature coefficients (Table 1.2, p.11) |
| [T1163] | IAEA, *Heat Transport and Afterheat Removal for Gas Cooled Reactors under Accident Conditions*, IAEA-TECDOC-1163, 2000 | https://www-pub.iaea.org/MTCD/Publications/PDF/te_1163_prn.pdf | HTTR temperature coefficient ranges and fits (Tables 2 and 3, pp.38-39), HTTR afterheat fit (p.39), HTR-10 reference values |
| [G] | W.J. Garland, *Decay Heat Estimates for MNR*, McMaster Nuclear Reactor Technical Report 1998-03, 1999 | http://www.nuceng.ca/papers/decayhe1b.pdf | Way-Wigner and ANS curve fits (Eqs 1-7), tabulated ANS curve (Appendix 2) |
| [AGC] | T. Burchell, *AGC-1 Irradiation Induced Property Changes Analysis Report: Electrical Resistivity and CTE*, ORNL/SR-2015/377, 2016 | https://info.ornl.gov/sites/publications/Files/Pub56949.pdf | Graphite thermal expansion, H-451 and IG-110 (Table 10, p.41) |
| [K89] | P.G. Kroeger, *Safety Evaluation of MHTGR Licensing Basis Accident Scenarios*, NUREG/CR-5261, BNL, 1989 | https://www.osti.gov/servlets/purl/950423 | MHTGR depressurised conduction cooldown peak fuel temperature, RCCS assumptions, 1600 C limit (pp.iii, v, 20) |
| [K88] | P.G. Kroeger, *Depressurized Core Heatup Accident Scenarios in Advanced Modular HTGRs*, BNL-NUREG-40361 | https://www.osti.gov/servlets/purl/5226342 | Sensitivity of peak temperature to decay heat and conductivity (p.2) |
| [NGNP] | J.W. Sterbentz et al., *Reactor Physics Parametric and Depletion Studies in Support of TRISO Particle Fuel Specification for the NGNP*, INEEL/EXT-04-02331, 2004 | https://inldigitallibrary.inl.gov/sites/sti/sti/2906948.pdf | 600 MWt conduction cooldown peak (p.42) |
| [AGR] | D. Petti, B. Collin, D. Marshall, *A Summary of the Results from the DOE AGR Fuel Development and Qualification Program*, INL/EXT-16-40784, 2017 | https://inldigitallibrary.inl.gov/sites/sti/sti/7323666.pdf | TRISO behaviour at 1600 C (p.29) |
| [OMC] | OpenMC data downloads, ENDF/B-VIII.0 thermal-spectrum depletion chain | https://openmc.org/data/ (file nyezmyuofd4eqt6wzd626lqth7wvpprr.xml, sha256 98bf49c9...93e87e) | `data/chain/chain_endfb80_thermal.xml` |

## Known conflicts between sources

- TRISO inner pyrolytic carbon: [S2] Table 1 and Table D-2 give 40 um
  (outer radius 0.03525 cm); [N] Table I.4 gives 35 um (0.03475 cm).
  The model uses [S2], the later specification (D001).
- Buffer density: [S2] number densities give 1.05 g/cm3; [N] Table I.4
  gives 1.0. The model uses [S2].
- Compact matrix density: [S2] gives 1.45 g/cm3 for neutronics; [N]
  Table AIV.7 gives 1.74 for thermal properties. The neutronics model
  uses 1.45.
- Kernel density: [N] gives 10.5 g/cm3; the [S2] Table 2 kernel number
  densities work out at 10.40 g/cm3 (own arithmetic). The model uses
  10.5.
- MHTGR control rod boron: [N] p.13 says natural boron, pp.22-23 say
  90% B-10. Not used: the model takes the HTTR rod from [H].
- HTTR control rod: [H] Table 1.15 notes the 3.5 mm sleeve does not
  close with the other dimensions; the model uses the radii of the [H]
  sample input (absorber 3.75-5.25 cm, rod 3.25-5.65 cm).
