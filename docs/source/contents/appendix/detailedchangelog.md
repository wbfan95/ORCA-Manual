```{only} html
<span data-index="remove-from-meili" hidden></span>
```

(sec:appendix.changelog)=
# Detailed Change Log

(sec:appendix.changelog.newfeatures)=
## New Features

- **ADFT**
  - Implementation of RI-RPA@ADFT for energies, relaxed densities and analytical gradient.

- **AUTOCI**
  - Renormalized Internally-Contracted Multireference Coupled Cluster Theory.
  - Magnetic properties and quasi-degenerate perturbation theory using energies from all MR theories (g-tensor, ZFS, ...).
  - NEVPTX: arbitrary-order NEVPT(SD) correction.
  - RI for energy calculations with all of the methods: TrafoStep RITrafo, RIJK/RIJCOSX.
  - Restricted virtual/occupied window. Allows "Frozen Natural Orbital" type calculation.
  - Average natural orbitals for SORCI protocol (compound script).
  - RHF/UHF-CC2 and CC3 analytic gradients.
  - RHF/UHF-CC2 and CC3 2nd-order response (polarizabilities, NMR shielding, EPR g-tensor, orbital hyperfine ...).
  - CC EPR g-tensor based on CGO and unrelaxed densities.
  - CC EPR g-tensor exact 2el contribution to PSO term (in addition to SOMF and Zeff).
  - CC EPR A-tensor (HFCC) NucOrb contribution.
  - CC EPR D-tensor (ZFS) spin-spin contribution.
  - CCSD NMR J-Coupling (Fermi Contact).\
    *Note: CC refers to CC2, CCSD, CCSD(T) and CC3. ZFS spin-spin coupling is also available with CCSD[T] and CCSDT. J-Coupling is available only with CCSD.*
  - EOM-CCSD:
    - Implemented RHF and UHF AUTOCI-EOMCCSD energy and gradients.
    - Absorption intensities through connection to OPS tool.
    - Root tracking for excited state geometry optimization.

- **Basis Sets**
  - Property-energy consistent basis sets pecS-n (n = 1-2), aug-pecS-n (n = 1-2), and pecJ-n (n = 1-2).
  - MP-SVP basis set.
  - DH-SVPD basis set.
  - (augmented-)SIGMA basis sets ((aug-)SIGMAXZ2, X = D, T, Q).
  - Reduced (augmented-)SIGMA basis sets ((aug-)SIGMAXZ0, X = D, T, Q).
  - STO-3G for Xe.
  - Grimme's minimal basis set qavg-vSZPs (non-adaptive variant) (`!qavg-vSZPs`).
  - Weigend's large-core lcecp-k-XVP (k = 1, 2, 3) basis sets for the lanthanides.
  - Added cc-pVXZ (X = D, T, Q) for K (Z = 19).
  - Extended cc-pVDZ-DK3 to cover Cs-Lu and Fr-Lr.
  - Extended cc-pVXZ-DK3 (X = T, Q) to cover In-Xe, Cs-Lu, Tl-Rn, and Fr-Lr.
  - Added cc-pVXZ-X2C (X = D, T, Q) for K, Ca, Rb, Sr, Cs, Ba, Fr, Ra, La-Lu, and Ac-Lr.
  - Basis set families for four Hamiltonians (`<ham>` = NR, DKH, X2C, ZORA), with at least DZ, TZ and QZ:
    - `GARC-ANO(n)-<ham>`: large ANO basis sets, n = 1-5.
    - `GARC-nz-<ham>`: smaller def2-based ANOs (n = SZ, DZ, TZ, QZ).
    - `PARC-nZVP-<ham>` (n = D, T, Q): ANO essential part with uncontracted, extended primitive polarization sets.
    - `adef2-<cp>nZVP<D>-<ham>`: recontracted def2 bases with provision for diffuse and core polarization functions (n = D, T, Q).
    - `<c>ep-VnZ<D>-<ham>`: extended polarization basis sets with adef2 core and PARC polarization (RECOMMENDED), n = D, T, Q.
  - `ccano-nZ`: ANO basis sets based on cc primitives.
  - `acc-pVnZ`: ANO essential basis sets with cc-pVnZ polarization functions. aug- and pw extensions also present.

- **CASSCF**
  - MRPT2 implementation:
    - Linearized Adiabatic Connection (AC0).
    - N-Electron Valence State Perturbation Theory within Singles (NEVPTS).
  - Manual diagonal energies may now be input in Eh, eV, or cm^-1 for QDPT.
  - Implemented AC0/NEVPTS:
    - Linearized adiabatic connection (AC0), both RI and NoRI version.
    - N-electron valence state perturbation theory within singles (NEVPTS), both RI and NoRI version.
    - Full-rank AC0 with ICE-SCF reference.
    - Full-rank NEVPTS with ICE-SCF reference.
  - FCIDUMP export without solving the CI / SCF problem (dry run).
  - Orbital entropy analysis.
  - Mutual correlation analysis.
  - Initial-final active orbital analysis.

- **CIS**
  - Implementation of the analytical excited state Hessian for the Tamm-Dancoff approximation for HF, DFT, CPCM.

- **Compound**
  - New AutoDeltaSCF class for automated calculations of DeltaSCF spectra:
    - Spin-unrestricted DeltaSCF spectra with and without spin purification including singlet and triplet transitions.
    - Spin-restricted open-shell Hartree-Fock DeltaSCF spectra including singlet and triplet transitions.
    - Generalized Mulliken-Hush diabatic couplings can be evaluated with the DeltaSCF spectra.

- **CrystalPrep**
  - Completely rewrote the codebase, improving output quality, problem and procedure reports, and overall performance.
  - Implemented a new analytical approach for charge neutralization.
  - Redesigned the unit-cell and supercell generation algorithms.
  - Corrected symmetry operations for several space groups.
  - Updated the internal symmetry database.
  - Fixed XYZ file format handling.
  - Improved CIF parser robustness and fixed related issues.
  - Reworked the layer-splitting scheme.
  - Introduced new Auto QC and Auto ECP schemes that automatically assign regions based on unit-cell shape.
  - Refactored `DoMolecularFragments` to prevent bond breaking across unit-cell boundaries.

- **CSF-ROPT2**
  - Implementation of the second order Restricted Open-Shell Perturbation Theory method that can be applied to arbitrary CSF wave functions.

- **DeltaSCF**
  - Transition density matrices of non-orthogonal DeltaSCF states.
  - Transition dipole moments and corresponding oscillator strengths in dipole length representation.
  - Generalized Mulliken-Hush diabatic couplings.
  - Gradient expansion and Davidson update preconditioners.
  - Option to set freeze-and-release constraints manually.
  - Freeze-and-release method is now the default.

- **DFT**
  - Skala functional available in ORCA for the energy and its analytical gradient w.r.t. nuclear displacements.
  - RIJK Hessians for range-separated functionals.
  - LibXC:
    - Updated LibXC to version 7.1.2.
    - New simple input keywords for LibXC functionals, including COACH, LAK, SSB, CF22D, FX175-WPBE, and many more.
    - Added simple input keywords `!LibXC(B97-3c)` and `!LibXC(wB97X-2)`.

- **DHS**
  - Developed a new method to obtain first-order saddle point geometries based on Dewar-Healy-Stewart ideas.

- **DLPNO-CCSD(T)**
  - Included new keywords for higher accuracy:
    - `NormalPNO/2026`
    - `TightPNO/2026`

- **EDA-NOCV**
  - Added optional `BSSE` correction.
  - EDA support for Atomic Decomposition of London Dispersion (EDA-ADLD): Added atom-wise decomposition of dispersion-energy changes between the adduct and its fragments, supporting `D2`, `D3`, `D4`, `NL`, and `SCNL` dispersion corrections.
  - Improved orbital interaction energy integration: Added mid-point, Simpson's and Boole's rules approximation selection through the `ORBITAL_APPROX` keyword. Simpson's rule is the default.
  - Configurable NOCV output: Added the `NOCVPrint` keyword to control the number of NOCV pairs saved to the density file.

- **Energy Decomposition**
  - ADLD support extended to non-local functionals (ADLD(NL)).
  - Implemented CovaLED for open-shell systems.

- **ESD**
  - Enabled the use of non-Hermitian `orca_mdci` methods in ESD under the right solution approximation.

- **External Methods**
  - Extended the `ExtOpt` interface to analytic Hessians.
  - Enabled External/QM2 and External/MM gradients with electrostatic embedding. A `.pcgrad` file is also expected from the external program.

- **Geometry**
  - Added support for MOL/SDF file formats.
  - Improved PDB file storage performance.
  - **Breaking:** Moved the `GhostFrags` definition to the `%frag` block.

- **Geometry Optimizations and Scans**
  - Extended `modify_internal` to geometry optimizations.
  - Extended redundant internal coordinates to Generalized Redundant Coordinates.
  - Extended constrained optimizations and scans to Generalized Redundant Coordinates.
  - Added the `SCHLEGEL` initial Hessian.

- **IRC**
  - Enabled mass-weighted coordinates.
  - Added the LQA step and the Bulirsch-Stoer corrector step.
  - Added multiple Hessian update methods:
    - Analytical recomputation.
    - Numerical recomputation.
    - Ruedenberg update.
    - Murtagh-Sargent (SR1) update.
    - Powell-Symmetric-Broyden (PSB) update.
    - Bofill update.
  - Refactored the output.
  - Added a gradient-step (`gstep`) convergence criterion.
  - Added predefined convergence thresholds: `LooseIRC`, `NormalIRC`, `TightIRC` and `VeryTightIRC`.
  - Added a `ReportProfile` output file.

- **MD**
  - Support for periodic boundary conditions in the MD module for `orca_mm`.

- **MDCI**
  - UHF IP-EOM-DLPNO.
  - UHF IP-EOM: Dyson orbitals for DoAlpha/DoBeta.
  - UHF IP-EOM-DLPNO: Dyson orbitals for DoAlpha/DoBeta.

- **MM**
  - Implemented Smooth particle mesh Ewald algorithm for periodic boundary conditions.

- **MOIST**
  - Added the Modular and Open-source Implicit Solvation Toolkit (MOIST), enabled with `MOIST`, `FASTMOIST`, `VERYFASTMOIST`, `GSOLV`, `SOLVENT(name)` or a `%moist` block. `NOMOIST` switches it off for later jobs.
    - Cavities: `SVDW-DROP` (default), `ISODENSITY`, `ISWIG`, `CFC-DROP`, `SvdW-MT` and `CFC-MT`. Surface grids `MOISTGRID0` to `MOISTGRID3` and `MOISTGRIDREF`.
    - Solvation models: `IEFPCM`, `SSVPE`, `LPB`, `SLIC`, `NONLOCAL`, `DPCM` and `DPCM-ORIGINAL`, all with analytic gradients.
    - Pressure models: pressure-volume work (`PV(p)`) and `GOSTSHYP(p)`, both with analytic gradients.
    - Solvation free energies: new `!GSOLV` keyword computes Delta G_solv in a single input, split by MOIST component and solute polarization.

- **MP2**
  - RIJKMP2 efficient dedicated implementation (energies, gradients, orbital optimization, RHF, UHF and high spin ROHF).

- **Properties**
  - RIJK Hessian (RHF and UHF).
  - Calculation of the polar surface area (PSA).
  - Raman spectra:
    - XC grid point and grid weight derivatives for polarizability gradient (new default).
    - Improved printing: Provide polarizability derivatives w.r.t. normal modes in output.
    - Second-order algorithm for polarizability gradient (free of geometric response).
    - Option to provide `.hess` file on input.
  - SCF Linear Response: SOC0 approach to the second-order A-tensor contribution (on by default, option to use conventional approach).
  - CASSCF Linear Response:
    - Pople, DIIS, CG, and Davidson linear equation solvers (Davidson is default).
    - Additional support for CI solvers: CSF-ICE, ACCCI, and CFGCI.
  - Implemented analytical gradient of Aiso and Adip hyperfine coupling for HF and DFT.
  - QDPT and Magnetic Properties:
    - Unified QDPT magnetic properties driver for multireference electronic structure methods.
    - Extension of the QDPT driver to fully internally contracted multireference methods within the AUTOCI framework.
    - Support for FIC-NEVPT2, FIC-NEVPT3, FIC-NEVPT4(SD), FIC-MRCI and related multireference correlation methods.
    - Calculation of g-tensors, zero-field splitting, magnetization, magnetic susceptibility and magnetic circular dichroism (MCD) within the unified QDPT framework.
  - Dynamic polarizabilities with dipole-quadrupole and quadrupole-quadrupole electric perturbations.
  - Various norm options (`Frobenius`, `Maximum`, `Manhattan`) for checking convergence.
  - Relativistic NTOs and NDOs:
    - Natural transition orbitals (NTOs) from complex spin-orbit-coupled transition densities.
    - Natural difference orbitals (NDOs) from relativistic state and difference densities.
    - Analytical phase optimization for real-component maximization of complex transition densities.
    - Real-projected singular value decomposition for relativistic NTOs.
    - Real-symmetric diagonalization of relativistic difference densities for NDOs.
    - Export of relativistic NTOs and NDOs to .gbw files for visualization and chemical interpretation.

- **Property File**
  - Stored $<S^2>$ value in `SCF_Energy`.
  - Stored number of SCF iterations in `SCF_Timings`.

- **RI-RPA**
  - Implementation of Resolution of the Identity-Random Phase Approximation Correlation:
    - RI-RPA with KS and HF reference orbitals: relaxed densities and analytical gradient.
    - RI-RPA with Goerling's sigma-functionals: energies, relaxed densities, and analytical gradients.
    - RI-RPA with implicit solvent models (CPCM and SMD): energies, relaxed densities and analytical gradient.

- **SCF**
  - Included frozen core and anti-core orbitals for SCF optimization (TRAH).
  - Implementation of the magnetizability at the SCF level including DFT, meta-GGA, CPCM, ECPs and point charges (RHF and UHF).
  - Implementation of a family of SCF solvers: SmartSCF, SmartSCF(AH), SmartSCF(BFGS).
  - Implementation of PModel+ guess.
  - Implementation of PAtom2 guess for the entire periodic system (excluding f-elements).
  - New RIJK machinery with improved performance for energies and gradients.
  - Improved ECP integrals, Analytic ECP integrals for Hessian and CP-SCF geometric perturbations.
  - New Obara-Saika integral engine with improved performance for GC and SEG basis sets, including additional kernels for GIAO, SOC, GAUGE and SS integrals and their first derivatives.
  - New COSX26 implementation for energy, gradient, and SOMF.
  - New COS-BUPO/J linearly scaling seminumerical chain-of-spheres method for the Coulomb interaction in Hartree-Fock and density functional theory by combination with hierarchical multipole approximation (BUPO) for the long-range interactions.
  - Included connection to NVIDIA cuEST for RIJK.

- **Solvation**
  - Generation of Sigma profiles in ORCA/openCOSMO-RS calculations.
  - Calculation of sigma moments (up to 6th order) and HB acceptor/donor moments (up to 4th order).
  - Maximum number of atoms per ring increased from 12 to 24 for ORCA/openCOSMO-RS calculations.

- **SURFF**
  - Implementation of Simple, Universal and Robust Force Field.
  - Fully integrated with GOAT, DOCKER, SOLVATOR, MD and QM/SURFF for energy and gradient calculations.

- **Miscellaneous**
  - RITrafo modes for CP-SCF, TD-DFT, GIAO RHS and other parts, speeding up calculations for medium size molecules.

(sec:appendix.changelog.improvements)=
## Improvements

- **AUTOCI**
  - Reduced memory footprint.
  - NEVPT4(SD): on-the-fly 4-RDM algorithm "D4Step Efficient".
  - Enabled implicit solvation (CPCM) for the CASSCF based methods.
  - FIC-CEPA-0/ACPF unrelaxed 1-RDM.
  - Improved performance of CC GIAO-NMR shielding.
  - Better parallelization in (T) energy, gradient, properties.
  - Improved solver convergence and added a new GMRES solver.

- **AVAS**
  - `NEl` and `NOrb` are now written to the GBW file, which improves restart capabilities of MR calculations.

- **Basis Sets**
  - Raised maximum angular momentum limit for AutoAux to 10.

- **CASSCF**
  - Improved performance of transition moment calculations, including those in the QDPT driver.
  - Changed default CI guess: the previous CI vector is reused as guess for the next CI cycle when the solution is good enough (keyword: `RIter/Restart_GTol`).
  - SA-CASSCF with NRoots = NCSF now runs through configuration-averaged Hartree-Fock (CAHF).
  - RIJK CONV with two different auxiliary basis sets, e.g., `!RIJK CONV def2-TZVP/C /JK`.
  - Extended orbital gradient printing for each state with `%casscf printGState`.
  - Nel and Norb always overrule what has been provided in GBW file.
  - If Nel and Norb were not specified, those parameters are read from GBW file.
  - Added conventional-integral mode `Conv` for TRAH-CASSCF (integral transformation and Fock matrices).
  - Removed storage bottlenecks in DLPNO-NEVPT2 for larger systems.

- **DFT**
  - For SCS DHDFs (e.g., SCS-wB2GP-PLYP, SOS-PBE-QIDH), the indirect SCS parameters for the CIS(D) correction are now also used for the ground state MP2 correction.
  - Allowed overriding NLb/NLC for LibXC functionals via the input.

- **EDA-NOCV**
  - CPCM cavity handling: Improved consistency between `CPCM` solvation and `BSSE` settings. Ghost atoms contribute to the cavity construction with `BSSE TRUE`, while fragment-specific cavities are used with `BSSE FALSE`.
  - Fragment basis and orbital correspondence: Improved handling of differences in basis-function ordering between fragments and the adduct, particularly for calculations with `BSSE FALSE`.
  - Extended output and diagnostics: Added more detailed reporting of EDA-NOCV settings and additional consistency checks for energy decomposition, orbital contributions, dispersion, and fragment references.

- **F12**
  - Enabled maximum number of iterations in the F12 via `%method F12CABSSingles_MaxIter`.

- **Fragmentator**
  - `FragProc Aminoacids` now detects SEM.

- **Geometry**
  - Extended support for PDB file written in hybrid-36 and wrap-around formats. Multiscale calculations are able to write PDB in the same formats.

- **Geometry Optimizations and Scans**
  - Updated thresholds set from block input to mirror the simple keywords.
  - ActiveAtoms are no longer limited to MM, QM/MM.

- **Localization**
  - Consistent sorting of intrinsic atomic orbitals (IAO).
  - For IAOs switch automatically to ECP minimal basis if orbital basis has ECP.

- **MD**
  - Faster checking for overlapping atoms during MD, particularly in large systems, including periodicity.

- **MDCI**
  - UHF IP/EA EOM + DLPNO: improvement on Davidson solver in canonical and DLPNO.

- **PAL**
  - Generalized the `PALn` and `PALn(kxj)` keywords.

- **Plot**
  - Option to change box boundaries in interactive menu.

- **Properties**
  - g-ROHF improvements including excited states, response and gradients (including ROKS gradient).
  - Improved numerical stability on SCF and CASSCF Linear Response Properties.
  - CASSCF Linear Response Properties:
    - User choice to store property gradient and response solution vectors on disk or in memory (default is in memory).
    - Output response parameter and perturbation information.
    - General performance improvements.
  - Added a check that the number of Kramers pairs makes sense for the requested property.
  - Unified treatment of non-relativistic and relativistic transition and state densities across supported multireference methods.
  - Improved analysis and visualization of spin-orbit-coupled electronic states.

- **Property File**
  - Improved performance of property file I/O.

- **RI-RPA**
  - Faster RI-RPA energy calculations.

- **SCF**
  - Updated the SCF thresholds set from block input to mirror the simple keywords.

- **VPT2**
  - Introduction of user-defined thresholds for de-perturbation of Fermi resonance denominators and minimum frequency cutoff.

- **Wall Potentials**
  - Reflective wall potentials.

- **xTB**
  - New `!g-xTB` simple input keyword to access the g-xTB method through the xtb interface.

- **Miscellaneous**
  - New default configuration-based CI solver for CASSCF, RASCI and ICE.

(sec:appendix.changelog.defaultchanges)=
## Changes to Defaults

- **CASSCF**
  - The previous CI vector is now reused as guess for the next CI cycle when the solution is good enough (keyword: `RIter/Restart_GTol`).

- **DeltaSCF**
  - Freeze-and-release method is now the default.

- **IRC**
  - Modified the default convergence thresholds.
  - The initial step now defaults to the `LENGTH` option.

- **Numerical Frequencies**
  - NumHessTransInvar is now switched off for charged molecules (unless explicitly requested).

- **Properties**
  - g-tensor default changed to center of spin density.
  - Raman spectra: XC grid point and grid weight derivatives are now used by default for the polarizability gradient.
  - SCF Linear Response: SOC0 approach is now used by default for the second-order A-tensor contribution.
  - CASSCF Linear Response: Davidson is now the default linear equation solver.

- **SCF**
  - Default SOMF changed to "same approximation as in SCF" (e.g., RIJK-SOMF, RIJCOSX-SOMF).

- **Miscellaneous**
  - Configuration-based CI solver is now the default for CASSCF, RASCI and ICE.

(sec:appendix.changelog.bugfixes)=
## Bug Fixes

- **ANISO**
  - **Breaking:** Changed input keyword `Plot` to `DoPlot` in accord with other modules.

- **AUTOCI**
  - Fixed AUTOCI crash due to divide by zero occurrence during the batching.
  - Fixed AUTOCI crashes due to buffer overflow for larger active spaces.
  - Fixed renaming and JSON parsing of 2RDMs.

- **AVAS**
  - Fixed multi-system (multi-fragment) AVAS.

- **CASSCF**
  - Fixed 1e integrals print to follow the `%output` request.

- **CIS**
  - Fixed NRoots>NGuessMat case.
  - Fixed swapped X and Y SOCME values at large print levels.

- **D4 Correction**
  - Fixed D4 with point charges.

- **DeltaSCF**
  - Fixed manually set target saddle point order for GMF.
  - Fixed core-ionized states.
  - Fixed evaluation of double excitations in an RHF/RKS framework.

- **DFT**
  - Fixed P86 correlation GGA functional to use the correct underlying LDA correlation functional (PZ81).
  - Fixed crash of B97-3c GIAO calculations with error "Exchange functional cannot be used with XCFun".
  - Fixed error in multi-batch Hessian caused by special functionals like r2SCAN and large grids producing wrong frequencies.
  - Fixed current density in GIAO response with meta-GGA functionals.
  - Fixed RIJK gradients for range-separated functionals.

- **DMRG**
  - Fixed undefined pointer logic in BLOCK code that led to erratic crashes / run-time behavior.

- **EDA-NOCV**
  - Fixed reading of fragment MP2 density files for double hybrids in open-shell EDA calculations.

- **ELPROP**
  - Fixed a crash when `BaseName` was too long.
  - Fixed crash for atomic electric properties with PGC.

- **ESD**
  - The calculation now aborts early if the B88 third functional derivative is requested without LIBXC.

- **External Methods**
  - Fixed `.engrad` file to be consistent with the final gradient printed in the output.

- **Geometry Optimizations and Scans**
  - Fixed restarts from `.carthess` files in `!OPT` and `!COPT`.
  - Added validation of atom indices in `%geom constraints`.
  - Fixed triplet-triplet CI optimization using TDDFT.

- **LeanSCF**
  - Fixed final COSX ROHF energy calculation with user-defined CSFs (`ROHF_CASE User_CSF`) and larger (final) grids.

- **MD**
  - Fixed a bug in well-tempered metadynamics which caused hill sizes to be tiny.

- **MDCI**
  - Fixed RHF STEOM (and DLPNO) singlet NTOs being overwritten by triplet NTOs (DoSTEOMNatTransOrb and DoTriplet are true).
  - Fixed amplitude ordering in UHF CVS-IP + STEOM.
  - Fixed crash for NTO in STEOM + DoSimpleDens.
  - Fixed NTO in ADC(2) by removing forced symmetrization.

- **MM**
  - Fixed the analytical gradient of `anglesUB`.

- **NEB**
  - Fixed missing `CI_converged` and `TS_converged` files for QM/Active regions when using XYZ files.
  - Fixed restarts from `.gbw` files.
  - Fixed `NEB_Restart_GBW` when the `.gbw` files were not generated by a previous NEB run.
  - Fixed quaternion rotation with S-IDPP initial path search.

- **Numerical Frequencies**
  - Fixed numerical frequencies for SC-NEVPT2.
  - Fixed numerical frequencies for Reduced TGeneralCI objects.

- **Parallelization**
  - Fixed parallel FMM analytical gradient.
  - Fixed random crashes in `orca_eda` caused by I/O race condition.
  - Fixed crash in MDCI in case of unconverged iterations.

- **PNMR**
  - Fixed segfault if one of the input tensors is missing from the property file.

- **Properties**
  - Fixed printing of density container contents when Aorb is only done with relaxed CC/MP2 density.
  - Fixed crash for `QuadrupoleAtom` and missing output for `PolarAtom` by activating the global electric property with the atomic one.
  - Fixed CASSCF Linear Response A-tensor for case where nuclei were not chosen in order.
  - Fixed calculations when QDPT + linear response to a real perturbation requested.

- **Property File**
  - Fixed storage of TD-DFT triplet states.
  - Fixed IRREP stored in `SCF_Energy`.

- **QM/MM**
  - Fixed missing energies in QM/MM XYZ output files.
  - Fixed segfault for `PCDTrim` in QM/MM calculations.
  - Calculation now aborts if parsing of charges fails.

- **Solvation**
  - Fixed analytic ROHF CPCM gradients.

- **VPT2**
  - Fixed de-perturbation scheme in case of Fermi resonances.

- **Miscellaneous**
  - Fixed erroneous partial matches of simple input keywords.
  - Fixed crash in RI integral loops for l>7 in the aux basis.
  - Fixed crash in COSX with cc-basis sets caused by error in memory estimation.
  - Fixed crash in DLPNO_Openshell caused by missing `StorageType Shared`.