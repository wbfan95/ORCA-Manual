(sec:preface.highlights)=
# ORCA 7.0 Highlights

```{only} html
<span data-index="remove-from-meili" hidden></span>
```

- **[SURFF](sec:modelchemistries.surff)**
  - Simple, Universal and Robust Force Field, fully integrated with GOAT, DOCKER, SOLVATOR, MD and QM/SURFF.

- **[SCF](sec:essentials.scf)**
  - New [SCF solvers](sec:essentials.scf.smartscf): SmartSCF, SmartSCF(AH) and SmartSCF(BFGS).
  - New [RIJK](sec:essentials.ri.rijk) machinery with improved performance for energies, gradients and response properties, including generally contracted basis sets.
  - Analytical SCF Hessians using RIJK for RHF/UHF references, including support for range-separated functionals.
  - [RI-transformed MO integrals (RITrafo)](sec:essentials.ri.ritrafo): optional four-index and three-index representations for efficient CIS/TD-DFT, CP-SCF and stability calculations.
  - Extended [ROHF stability analysis](sec:essentials.stabilityanalysis), including RIJK and transformed-integral variants.
  - New [COS-BUPO/J](sec:essentials.integralhandling.bubblepole) linearly scaling, semi-numerical chain-of-spheres method for the Coulomb interaction in Hartree--Fock and DFT.

- **[GPU Acceleration](sec:essentials.gpu)**
  - NVIDIA cuEST acceleration for RIJK.

- **[DeltaSCF](sec:spectroscopyproperties.deltascf)**
  - Transition density matrices between nonorthogonal DeltaSCF states.
  - Transition dipole moments and corresponding oscillator strengths in the dipole-length representation.
  - Generalized Mulliken--Hush diabatic couplings.
  - Gradient-expansion and Davidson-update preconditioners.
  - [AutoDeltaSCF](sec:workflowsautomation.compound_examples.autodeltascf) for automated excited-state spectra with restricted open-shell and unrestricted references, including optional spin purification.

- **[CIS/TD-DFT](sec:spectroscopyproperties.tddft)**
  - [Analytical excited-state Hessians](sec:spectroscopyproperties.tddft.Hessian) in the Tamm--Dancoff approximation for HF and DFT, including CPCM.
  - [General ROHF CIS/TDA and RPA](sec:spectroscopyproperties.tddft.rohf) implementations.

- **[RI-RPA](sec:modelchemistries.rpa)**
  - RI-RPA with KS and HF reference orbitals: relaxed densities and analytical gradients.
  - RI-RPA with Görling's sigma-functionals: energies, relaxed densities and analytical gradients.
  - RI-RPA with implicit solvation (CPCM and SMD): energies, relaxed densities and analytical gradients.
  - RI-RPA with [ADFT](sec:modelchemistries.analyticdft) reference orbitals: energies, relaxed densities and analytical gradients.

- **[RIJKMP2](sec:modelchemistries.mp2.rijkmp2)**
  - Dedicated RIJK-MP2 and spin-component-scaled MP2 implementation based on RI-JK reference states, with substantial speedups 
  - Energies and analytical gradients, with or without frozen core, for RHF, UHF and high-spin ROHF references; CPCM support.
  - Orbital-optimized RIJK-MP2 with several optimization strategies, and applications in double-hybrid DFT.

- **[CSF-ROPT2](sec:modelchemistries.ropt2)**
  - Second-order restricted open-shell perturbation theory for arbitrary CSF-ROHF reference wavefunctions.

- **[AUTOCI](sec:modelchemistries.autoci)**
  - Renormalized internally contracted multireference coupled-cluster theory (RIC-MRCC).
  - Magnetic properties and quasi-degenerate perturbation theory using energies from multireference methods (g-tensors, zero-field splitting and related properties).
  - NEVPTX: arbitrary-order NEVPT(SD) correction.
  - RHF/UHF-CC2 and CC3 analytical gradients.
  - RHF/UHF-CC2 and CC3 second-order response (polarizabilities, NMR shieldings, EPR g-tensors, orbital hyperfine contributions and related properties).
  - CC EPR g-tensors based on a common gauge origin and unrelaxed densities.
  - Exact two-electron contribution to the CC EPR g-tensor PSO term, in addition to SOMF and effective-nuclear-charge approximations.
  - Nuclear-orbit contribution to the CC EPR A-tensor (hyperfine coupling).
  - Spin-spin contribution to the CC EPR D-tensor (zero-field splitting).
  - CCSD NMR J-coupling (Fermi-contact contribution).
  - EOM-CCSD:
    - RHF and UHF AUTOCI-EOMCCSD energies and gradients.
    - Absorption intensities through the OPS interface.
    - Root tracking for excited-state geometry optimization.

- **[SHARK Integral Engine](sec:essentials.shark)**
  - New [Obara--Saika/native hybrid integral engine](sec:essentials.shark.intengine) with automatic selection of the more efficient algorithm for individual four-center integral batches.
  - [COSX26](sec:essentials.ri.rijcosx.cosx26): an alternative exchange implementation integrated into SHARK, offering speedups for suitable calculations.
  - Substantially improved [analytical ECP integrals](sec:essentials.basisset.ecps.integrals), including energies, gradients, explicit Hessian contributions, geometric CP-SCF right-hand sides and magnetic-field derivatives.

- **Properties**
  - [Electronic magnetizabilities](sec:spectroscopyproperties.nmr.magnetizability) for HF and DFT, including GGA, hybrid and gauge-invariant meta-GGA functionals, CPCM, ECPs and point charges.
  - Unified [SOMF spin-orbit operator](sec:spectroscopyproperties.soc.intapproxsomf), including RIJK and RIJCOSX implementations, with the integral approximation selected consistently with the SCF treatment by default.
  - The default common gauge origin for EPR g-tensors is now the center of spin density.
  - [Polar surface area (PSA)](sec:spectroscopyproperties.psa).
  - SCF linear response: SOC0 treatment of the second-order hyperfine A-tensor contribution (default), with the conventional treatment also available.
  - Analytical gradients of isotropic Fermi-contact and spin-dipole hyperfine couplings for HF and DFT.
  - QDPT and magnetic properties:
    - Support for FIC-NEVPT2, FIC-NEVPT3, FIC-NEVPT4(SD), FIC-MRCI and related multireference correlation methods.
    - [g-tensors, zero-field splitting, magnetization, magnetic susceptibility and magnetic circular dichroism](sec:spectroscopyproperties.qdpt_magnetic_properties) within the unified QDPT framework.
  - [Dynamic polarizabilities](sec:spectroscopyproperties.elprop.dynamic) with dipole--quadrupole and quadrupole--quadrupole electric perturbations.
  - Improved Raman polarizability gradients, including XC-grid point and grid-weight derivatives.

- **[Basis Sets](sec:essentials.basisset)**
  - SIGMA basis sets.
  - Grimme's non-adaptive qavg-vSZPs minimal basis set.
  - New [basis-set families developed for ORCA](sec:essentials.basisset.builtin.garc), available for nonrelativistic and scalar-relativistic Hamiltonians:
    - `GARC-ANO(n)`: large ANO basis sets, `n = 1–5`.
    - `GARC-nZ`: smaller def2-based ANOs (`n = SZ, DZ, TZ, QZ`).
    - `PARC-nZVP` (`n = D, T, Q`): ANO essential part with uncontracted, extended primitive polarization sets.
    - `adef2-nZVP` (`n = D, T, Q`): recontracted def2 bases, with diffuse and core-polarization extensions where available.
    - `EP-VnZ` (`n = D, T, Q`): extended polarization with an adef2 essential space and PARC polarization; a recommended balanced choice.
    - `ccano-nZ`: ANO basis sets based on correlation-consistent primitives.
    - `acc-pVnZ`: ANO essential space with cc-pVnZ polarization functions; augmented and core-valence extensions where available.

- **[DFT](sec:modelchemistries.dft)**
  - Microsoft's [Skala](sec:modelchemistries.dft.skala) functional.
  - [LibXC](sec:modelchemistries.dft.libxc) 7.1.2 with COACH, LAK, SSB, CF22D, FX175-WPBE and many more functionals.

- **[Solvation](sec:essentials.solvationmodels)**
  - openCOSMO-RS [sigma profiles](sec:essentials.solvationmodels.opencosmors.sigmaprofiles).
  - [MOIST](sec:essentials.solvationmodels.moist): Modular and Open-source Implicit Solvation Toolkit.

- **[CASSCF](sec:modelchemistries.casscf)**
  - MRPT2: linearized adiabatic connection (AC0) and NEVPTS, including ICE-SCF references; FCIDUMP export.
  - Expanded [CASSCF and ICE-SCF linear response](sec:spectroscopyproperties.casscfresp), including additional CI solvers and Pople, DIIS, conjugate-gradient and Davidson response solvers.

- **[CrystalPrep](sec:utilities.crystalprep)**
  - Complete rewrite with improved robustness, performance, automatic region assignment and other new features.

- **[DHS](sec:structurereactivity.dhs)**
  - New method to locate first-order saddle points based on Dewar--Healy--Stewart ideas.

- **[DLPNO-CCSD(T)](sec:modelchemistries.mdci.localcorrelation.selectpnos)**
  - New higher-accuracy presets: `NormalPNO/2026` and `TightPNO/2026`.

- **Energy Decomposition**
  - `BSSE` correction for [EDA-NOCV](sec:spectroscopyproperties.nocv.bsse).
  - Atomic Decomposition of London Dispersion (EDA-ADLD).
  - ADLD for nonlocal functionals ([ADLD(NL)](sec:spectroscopyproperties.adldnl.dftnl)).
  - [Open-shell CovaLED](sec:spectroscopyproperties.led.covaled.os).

- **[External Methods](sec:structurereactivity.optimization.externalmethods)**
  - `ExtOpt` interface to analytical Hessians.
  - External/QM2 and External/MM gradients with electrostatic embedding.

- **Geometry Input**
  - Support for [MOL/SDF](sec:essentials.coordinates.readfromexternal) file formats and improved PDB file storage performance.

- **Geometry Optimizations and Scans**
  - [Generalized internal/redundant coordinates](sec:structurereactivity.geomopt.incgic).

- **[IRC](sec:structurereactivity.irc)**
  - Improved IRC with mass-weighted coordinates, LQA and Bulirsch--Stoer corrector steps, and new Hessian update methods.

- **[MDCI](sec:modelchemistries.mdci)**
  - UHF IP-EOM-DLPNO.

- **Periodic Boundary Conditions for MM**
  - Smooth particle-mesh Ewald algorithm for [periodic boundary conditions](sec:modelchemistries.nonbondint.pbc).

For a detailed change log of ORCA 7.0, please see the [detailed change log](sec:appendix.changelog).
