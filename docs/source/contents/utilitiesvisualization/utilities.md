```{index} Utilities
```

(sec:utilities)=
# Utility Programs

:::{tabularcolumns} \Y{0.20}\Y{0.80}
:::

:::{list-table}
* - orca_2aim
  - Produces WFN and WFX files suitable for AIM analysis
* - orca_2json
  - Converts information from the gbw-file into JSON files
* - orca_2mkl
  - Produces an ASCII file to be read by molekel, molden or other visualization programs
* - orca_asa
  - Calculates band shapes of absorption, fluorescence and resonance Raman spectra
* - orca_chelpg
  - Calculates electrostatic potential derived charges
* - orca_euler
  - Calculates Euler angles from `.property.txt` file
* - orca_exportbasis
  - Prints out any basis set in ORCA or GAMESS-US format
* - orca_fitpes
  - Fits potential energy curves of diatomics
* - orca_mapspc
  - Produces files for transfer into plotting programs
* - orca_mergefrag
  - Merges MO coefficients from two independent .gbw files
* - orca_pltvib
  - Produces files for the animation of vibrations
* - orca_pnmr
  - Calculates paramagnetic NMR shielding tensors
* - orca_vib
  - Calculates vibrational frequencies from a completed frequency run
    (also used for isotope shift calculations)
* - otool_gcp
  - Calculates Geometrical Counterpoise Correction (GCP)
* - otool_xtb
  - Allows using standalone xTB code from the [Grimme lab](https://github.com/grimme-lab/xtb/releases/tag/v6.7.1) with ORCA
:::

Friends of ORCA:

:::{tabularcolumns} \Y{0.20}\Y{0.80}
:::

:::{list-table}
* - gennbo
  - The NBO analysis package of Weinhold. It must be purchased separately
    from the University of Wisconsin. Older versions available for free
    on the internet may also work.
* - Molekel
  - Molecular visualization program (see {ref}`sec:utilities.plots.surface.molekel`)
* - gOpenMol
  - Molecular visualization program (see {ref}`sec:utilities.plots.surface.gopenmol`)
* - Avogadro
  - Molecular builder and visualization program with ORCA support 
    (login into [ORCA Forum](https://orcaforum.kofo.mpg.de/) and then navigate to Downloads. See also [original repository](http://avogadro.cc))
* - Chemcraft
  - Molecular builder and visualization program with ORCA support (see [download page](https://www.chemcraftprog.com/))
* - SEQCROW
  - Molecular builder and visualization program with ORCA support (see [repository](https://github.com/QChASM/SEQCROW))
:::

Each module is capable of standalone execution; however, it is typically more convenient to perform all operations through the main ORCA driver,
which handles the workflow automatically.

ORCA is distributed as a set of precompiled executables, so no formal installation is required. 
You can simply place the files in a directory of your choice. To ensure that the components can
interact correctly, the directory should be added to your system’s PATH environment variable.
Alternatively, the locations of individual components can be specified manually in the input file.

The xtb tool (recommended version 6.7.1 or higher) must be downloaded separately from the 
[Grimme lab's repository](https://github.com/grimme-lab/xtb/releases/tag/v6.7.1).
Once downloaded, the xtb executable should be placed in the same directory as the ORCA binaries.

We make extensive use of [Chemcraft](http://www.chemcraftprog.com) for visualization and analysis. 
Although it is a Windows-based program, it runs well on macOS and Linux systems using
Wine a virtual machine, or remote desktop.

Another popular visualization program is
[ChimeraX](https://www.cgl.ucsf.edu/chimerax/) together with 
the [SEQCROW plugin](https://github.com/QChASM/SEQCROW).

[OpenBabel](http://openbabel.org/) is a versatile and widely used tool for converting 
between various chemical file formats.

Finally, [Avogadro](http://avogadro.cc) is an excellent tool to edit
molecular geometries. It is also able to generate ORCA input files. The
Avogadro version with the latest ORCA modifications is available on the
[ORCA Forum Download Section](https://orcaforum.kofo.mpg.de/filebase/).

Finally, [Avogadro](http://avogadro.cc) is an excellent tool for editing
molecular geometries. It can also generate ORCA input files directly.
A version of Avogadro that includes the latest ORCA-specific modifications
is available on the ORCA Downloads page, which can be accessed after logging
into the[ORCA Forum](https://orcaforum.kofo.mpg.de/).

For more information and suggestions, please visit the
[ORCA Forum](https://orcaforum.kofo.mpg.de/).


```{index} orca_mapspc
```

(sec:utilities.mapspc)=
## orca_mapspc

The utility program `orca_mapspc` prepares input files for standard graphics software to plot
both the calculated line spectrum and the corresponding convoluted continuous band shape.
For examples of plotted spectra generated using the files provided by `orca_mapspc`,
see the following sections:
{ref}`sec:spectroscopyproperties.tddft.semiemp`,
{ref}`sec:spectroscopyproperties.vib.ir`,
{ref}`sec:spectroscopyproperties.vib.raman` and
{ref}`sec:spectroscopyproperties.rocis.rixs`):

The symbolic command structure of `orca_mapspc` is as follows:

```orca
orca_mapspc  Output-file Spectrum Options
```
where
```orca
  Outfile-file    = name of an ORCA output file
                  name of an ORCA Hessian file (for IR and Raman)

  Spectrum        = abs    - Absorption spectra
                    cd     - CD spectra
                    ir     - IR spectra
                    raman  - Raman spectra

  Options         -x0value: Start of the x-axis for the plot
                  -x1value: End of the x-axis for the plot
                  -wvalue : Full-width at half-maximum height in
                            cm**-1 for each transition
                  -nvalue : Number of points to be used
```

For a complete list of supported spectrum types and advanced options, run `orca_mapspc`
without arguments in a terminal. 

```orca
orca_mapspc
```

This will display all supported spectrum types and options:

```orca
------------------------------------------------------------------------------
usage: orca_mapspc Output-file {ABS, ABSV, ABSQ, ABSFFMIO, CD, IR, VCD, RAMAN,
                                NRVS, VDOS, MCD, CDV, CDFFMIO, SOCCD, SOCCDV,
				SOCCDFFMIO, SOCABS, SOCABSV, SOCABSQ, 
                                SOCABSFFMIO, XES, XESV, XESQ, XESFFMIO, XAS,
				XASV, XASQ, XASFFMIO, XESSOC, XESSOCV, XESSOCQ,
				XESSOCFFMIO, XASSOC, XASSOCV, XASSOCQ,
				XASSOCFFMIO, RIXS, RIXSSOC, TRANSABS, TRANSCD,
				TRANSSOCABS} -options
------------------------------------------------------------------------------
----General options ----
  -o  output file 
  -cm use cm**-1 (default) 
  -eV use eV (default cm**-1) 
  -g0  use Gaussian lineshape default 
  -l0  use Lorentz  lineshape (only for ABS, ABSV, ABSQ, ABSFFMIO, SOCABS,
                               SOCABSV, SOCABSQ, SOCABSFFMIO,  XES, XESV,
			       XESQ,XESFFMIO, XAS, XASV, XASQ, XASFFMIO,
			       XESSOC, XASSOC, RIXS, RIXSSOC
			       or Transient spectra)
  -v0  use Voigt lineshape (only for ABS, ABSV, ABSQ, ABSFFMIO, SOCABS,
                            SOCABSV, SOCABSQ, SOCABSFFMIO, XES, XESV, XESQ,
			    XESFFMIO, XAS, XASV, XASQ, XASFFMIO, XESSOC,
			    XASSOC, RIXS, RIXSSOC, or Transient spectra)
  -x0 initial point of spectrum 
  -x1 final   point of spectrum 
  -w  line width for Gaussian/Lorenzian linewidth 
  -q  line width for the Gaussian part of Voigt linewidth 
  -kw coeffitient for the line width calculated as kw*sqrt(energy) 
  -n  number of points 
----The following additional options are for IR/VCD/RAMAN spectra types----
  -fac   number for shifting the frequencies 
----The following additional options are for RIXS and RIXSSOC spectra types----
  -x2 initial point of the spectrum along y axis
  -x3 final   point of the spectrum along yaxis 
  -g1, -l1, -v1  line width for Gaussian/Lorenzian linewidth along y axis 
  -m  number of points for the emission spectrum 
  -eaxis plot option for the emission axis: (1) for Energy transfer
                                            (2) for emission spectrum 
  -uex  number of user defined cuts at constant Excitation Energy axis 
  -udw  number of user defined cuts at constant Emission/ Energy Transfer axis 
  -dx   number for shifting the spectra along the Excitation /Emission Energy axis 
  -kg coeffitient for the line width calculated as kg*sqrt(energy) 
  -umem control the memory demand 
----Using external files----
  paras.inp: a list of energy ranges with desired broadening parameters
             for x axis: E_start E_stop Width
             for y axis: 0 0 0 E_start E_stop Width
             for xy axis: E_start1 E_stop1 Width1 E_start2 E_stop2 Width2
  udex.inp: a list of energies for taking cuts at constant Excitation Energy axis
            (Only for RIXS/RIXSOC)
  udem.inp: a list of energies for taking cuts at constant Emission/ Energy
            Transfer axis (Only for RIXS/RIXSOC)
  gfsp.inp: a list of ground-final state pairs to generate individual state pair
            RIXS planes and respective analysis planes (Only for ROCIS RIXS/RIXSOC)
------------------------------------------------------------------------------------------------------------------------------------------------------------------
```
This document provides a detailed explanation of the spectroscopic keywords supported by ``orca_mapspc``, grouped by category.

### Optical/X-ray Absorption Spectra

These keywords compute absorption spectra for optical or X-ray regions, describing how a molecule absorbs light at specific energies.

#### Dipole Approximation

The dipole approximation assumes that the interaction is dominated by the electric dipole term.

- **ABS** (Absorption Optical/X-ray Spectra in Dipole Length Representation)

  - *Description*: Plots absorption spectra using the electric dipole operator in length representation $(\mu = -er)$.
  - *Purpose*: Suitable for UV-Vis or X-ray absorption spectroscopy (XAS) where dipole transitions dominate.
  - *Use Case*: Common for any chemical system in the UV-visible range or XAS.
  - *Output*: Intensity (oscillator strength, or Absorbance $\epsilon$ for UV/Vis spectra) vs. energy (e.g. wavelength)
  - *Notes*: More accurate for low-energy transitions; less reliable for high-energy X-ray transitions.
  - *Conventions*: Oscillator strength $f_{osc}~= 4.31*10^{-9} * \epsilon$

- **ABSV** (Absorption Optical Spectra in Dipole Velocity Representation)

  - *Description*: Uses the dipole operator in velocity representation $(\mu \propto p)$.
  - *Purpose*: Alternative to ``ABS`` for numerical stability or cross-checking.
  - *Use Case*: Validation of ``ABS`` results.
  - *Output*: Similar to ``ABS``.
  - *Notes*: Equivalent to ``ABS`` for exact wavefunctions but may differ with approximate methods.

#### Beyond Dipole Approximation

These methods include higher-order interactions (e.g., quadrupole, magnetic dipole) for improved accuracy.

- **ABSFFMIO** (Absorption Spectra with Semiclassical Full Matter Interaction Operator)

  - *Description*: Plots spectra on the basis of the semiclassical full matter interaction operator including terms beyond dipole approximation.
  - *Purpose*: Accurate for systems with significant quadrupole or magnetic dipole contributions
  - *Use Case*: Recommended for routine X-ray absorption spectra (e.g., K-edge XAS ...) or optical spectra bearing electric dipole forbidden transitions
  - *Output*: Conventional spectrum table with dipole and beyond contributions. Intensity (oscillator strength, or Absorbance $\epsilon$ for UV/Vis spectra) vs. energy (e.g. wavelength)
  - *Notes*: Recommended and robust for most applications.

- **ABSQ** (Absorption Spectra with Dipole, Quadrupole, and Magnetic Dipole)

  - *Description*: Includes electric dipole (length), electric quadrupole, and magnetic dipole contributions multipolar formulations beyond dipole.
  - *Purpose*: Detailed spectra for expert users, especially for forbidden transitions.
  - *Use Case*:X-ray absorption (e.g., transition metal K-edges) where one needs to do complex/advanced analysis.
  - *Output*: Process all available tables including: 
  1. **Origin-dependent tables** 
  2. **Origin-adjusted tables** {cite}`debeer2008tddft`.
  3. **Origin-independent tables** using corrected higher moments from second-order terms in the multipole expansion {cite}`jacob2012`.           
  - *Notes*: Produces comprehensive data for advanced/expert analysis provided that the **DecomposeFosc** has been requested in the input run.

### Optical/X-ray Circularly Polarized Spectra

These keywords process spectra for circularly polarized light, relevant for circular dichroism (CD) and magnetic circular dichroism ((X)MCD).

- **CD** (Circular Dichroism)

  - *Description*: Plots differential absorption of left- and right-circularly polarized light.
  - *Purpose*: Probes chiral molecules or asymmetric transitions.
  - *Use Case*: UV-Vis spectroscopy for enantiomers or chiral complexes.
  - *Output*: $(\Delta\epsilon)$ vs. energy (e.g. wavelength)
  - *Notes*: Requires a chiral system.
  - *Conventions*: Rotatory strength: $R ~= 22.94 * \Delta\epsilon$

- **MCD** (Magnetic Circular Dichroism)

  - *Description*: Plots the computed differential of left- and right-circularly polarized light in the presence of magnetic field.
  - *Purpose*: Probes spin-orbit coupling or Zeeman effects in the MCD process
  - *Use Case*: Optical (MCD) or X-ray spectroscopic (XMCD) properties of transition metal complexes or magnetic materials.
  - *Output*: Left-Right (X)MCD intensity vs. energy  (e.g. wavelength) and Left+Right ABS/XAS intensity vs. energy  (e.g. wavelength)
  - *Notes*: Requires magnetic field simulation runs through DoMCD keyword across the eligible modules (TD-DFT, CASSCF, MRCI, RASCI, ROCIS, LFT...)

- **CDV** (Circular Dichroism in Velocity Representation)

  - *Description*: ``CD`` in velocity representation.
  - *Purpose*: Alternative formulation for numerical stability.
  - *Use Case*: Validation of ``CD`` results.
  - *Output*: Similar to ``CD``.

- **CDFFMIO** (Circular Dichroism with Full Matter Interaction Operator)

  - *Description*: Plots ``CD`` spectra generated employing  the semiclassical full matter interaction operator including terms beyond dipole approximation..
  - *Purpose*: Improved accuracy beyond dipole approximation, for CD spectra of nominally dipole forbidden transitions 
  - *Use Case*: Suitable for CD spectroscopy dominated by electric dipole forbidden transitions.
  - *Output*: CD spectrum beyond dipole approximation, $(\Delta\epsilon)$ vs. energy (e.g. wavelength)

### Spin-Orbit Coupling (SOC) Variants

These keywords include spin-orbit coupling 
1. for chemical systems with significant multiplet structure, (L-edge XAS)
2. for chemical systems bearing heavy elements (Lanthanides, Actinides)
3. in order to probe spin-forbidden transitions.

- **SOCABS** (SOC Absorption Spectra)

  - *Description*: Absorption spectra with SOC in dipole length representation.
  - *Purpose*: Accounts for SOC effects in optical/X-ray absorption.
  - *Use Case*: ABS/XAS spectra where SOC effects dominate.
  - *Output*: Absorption spectrum with SOC effects. Intensity (oscillator strength, or Absorbance $\epsilon$ for UV/Vis spectra) vs. energy (e.g. wavelength)

- **SOCABSV** (SOC Absorption Spectra in Velocity Representation)

  - *Description*: ``SOCABS`` in velocity representation.
  - *Purpose*: Alternative formulation for ``SOCABS`` for numerical stability or cross-checking
  - *Use Case*: Validation of ``SOCABS`` results.
  - *Output*: Similar to ``SOCABS``.

- **SOCABSFFMIO** (SOC Absorption Spectra with Full Matter Interaction Operator)

  - *Description*: ``SOCABS`` employing beyond dipole approximation intensity contributions.
  - *Purpose*: Recommended for routine SOC-ABS/XAS beyond dipole approximation.
  - *Use Case*: e.g. XAS for high symmetry TM or heavy element elements chemical systems
  - *Output*: Conventional ABS spectrum beyond dipole approximation of FFMIO operator including SOC corrections. Intensity (oscillator strength, or Absorbance $\epsilon$ for UV/Vis spectra) vs. energy (e.g. wavelength)

- **SOCABSQ** (SOC Absorption Spectra with Dipole, Quadrupole, and Magnetic Dipole contributions)

  - *Description*: ``SOCABS`` beyond dipole approximation intensity contributions.
  - *Purpose*: Detailed tables of SOC absorption spectra in multipolar formulation.
  - *Use Case*: X-ray absorption with SOC (e.g., L-edges) where one needs to do complex/advanced analysis .
  - *Output*: Process all available tables including: 
  1. **Origin-dependent tables** 
  2. **Origin-adjusted tables** {cite}`debeer2008tddft`.
  3. **Origin-independent tables** using corrected higher moments from second-order terms in the multipole expansion {cite}`jacob2012`.           
  - *Notes*: Produces comprehensive data for advanced/expert analysis provided that the **DecomposeFosc** has been requested in the input run.


- **SOCCD** (SOC Circular Dichroism)

  - *Description*: ``CD`` with spin-orbit coupling.
  - *Purpose*: Captures SOC in chiral systems.
  - *Use Case*: Optical CD for chemical systems with complex multiple structure, e.g. bering Lanthanide, Actinide metal centers.
  - *Output*: CD spectrum with SOC effects. $(\Delta\epsilon)$ vs. energy (e.g. wavelength)

- **SOCCDV** (SOC Circular Dichroism in Velocity Representation)

  - *Description*: ``SOCCD`` in velocity representation.
  - *Purpose*: Alternative formulation for ``SOCCD``.
  - *Use Case*: Validation or numerical stability.
  - *Output*: Similar to ``SOCCD``.

- **SOCCDFFMIO** (SOC Circular Dichroism with Full Matter Interaction Operator)

  - *Description*: ``SOCCD`` employing beyond dipole approximation intensity contributions.
  - *Purpose*: Recommended for processing routine SOC-CD spectra beyond dipole approximation.
  - *Use Case*: CD studies of high symmetry TM or heavy element elements chemical systems, with complex multiple structure
  - *Output*: CD spectrum beyond dipole approximation of FFMIO operator including SOC corrections. $(\Delta\epsilon)$ vs. energy (e.g. wavelength)

### X-ray Emission Spectroscopy (XES)

These keywords plot X-ray emission spectra, generated within the %xes module
or correlated methods that can generate XES spectra within the OPE framework.

- **XES** (X-ray Emission Spectra)

  - *Description*: Processing XES in dipole length representation.
  - *Purpose*: Processing spectra generated on the basis X-ray electron decay upon core electron ionization.
  - *Use Case*: X-ray spectroscopy of materials.
  - *Output*: Emission spectrum, Intensity (oscillator strength) vs. energy (e.g. electron volt)

- **XESV** (X-ray Emission Spectra in Velocity Representation)

  - *Description*: ``XES`` in velocity representation.
  - *Purpose*: Alternative formulation for ``XES``.
  - *Output*: Similar to ``XES``.

- **XESFFMIO** (X-ray Emission Spectra with Full Matter Interaction Operator)

  - *Description*: ``XES`` employing beyond dipole approximation intensity contributions.
  - *Purpose*: Recommended for processing routine XES spectra beyond dipole approximation.
  - *Output*: XES spectrum beyond dipole approximation of FFMIO operator. Intensity (oscillator strength) vs. energy (e.g. electron volt)

- **XESQ** (X-ray Emission Spectra with Dipole, Quadrupole, and Magnetic Dipole)

  - *Description*: ``XES`` Including electric dipole (length), electric quadrupole, and magnetic dipole contributions multipolar formulations beyond dipole.
  - *Purpose*: Detailed XES spectra for expert users, where one needs to do complex/advanced analysis.
  - *Output*: As in ``ABSQ`` process all available tables including: 
  1. **Origin-dependent tables** 
  2. **Origin-adjusted tables** {cite}`debeer2008tddft`.
  3. **Origin-independent tables** using corrected higher moments from second-order terms in the multipole expansion {cite}`jacob2012`.           
  - *Notes*: Produces comprehensive data for advanced/expert analysis provided that the **DecomposeFosc** has been requested in the input run.

- **XESSOC** (SOC X-ray Emission Spectra)

  - *Description*: ``XES`` with spin-orbit coupling.
  - *Purpose*: Processing spectra generated on the basis of X-ray electron decay upon core electron ionization including SOC effects.
  - *Use Case*: Recommended for processing routine SOC-XES spectra.
  - *Output*: Emission spectrum with SOC effects. Intensity (oscillator strength) vs. energy (e.g. electron volt)

- **XESSOCV** (SOC X-ray Emission Spectra in Velocity Representation)

  - *Description*: ``XESSOC`` in velocity representation.
  - *Purpose*: Alternative formulation for ``XESSOC``.
  - *Output*: Similar to ``XESSOC``.

- **XESSOCFFMIO** (SOC X-ray Emission Spectra with Full Matter Interaction Operator)

  - *Description*: ``XESSOC`` employing beyond dipole approximation intensity contributions.
  - *Purpose*: Recommended for processing routine SOC-XESbeyond dipole approximation.
  - *Output*: X-ray emission spectrum beyond dipole approximation of FFMIO operator including SOC corrections plotted in terms of Intensity (oscillator strength) vs. energy (e.g. electron volt)

- **XESSOCQ** (SOC X-ray Emission Spectra with Dipole, Quadrupole, and Magnetic Dipole)

  - *Description*: ``XESSOC`` with non-dipole contributions.
  - *Purpose*: Detailed SOC-XES spectra where one needs to do complex/advanced analysis.
  - *Output*: As in ``SOCABSQ`` process all available tables including: 
  1. **Origin-dependent tables** 
  2. **Origin-adjusted tables** {cite}`debeer2008tddft`.
  3. **Origin-independent tables** using corrected higher moments from second-order terms in the multipole expansion {cite}`jacob2012`.           
  - *Notes*: Produces comprehensive data for advanced/expert analysis provided that the **DecomposeFosc** has been requested in the input run.

### X-ray Absorption Spectroscopy (XAS)

These keywords plot X-ray absorption spectra, generated within the %xes module.

- **XAS** (X-ray Absorption Spectra)

  - *Description*: Plots XAS in dipole length representation.
  - *Purpose*: Processing spectra probing core electron excitations (e.g., K-edge).
  - *Use Case*: 1 electron DFT X-ray absorption spectra.
  - *Output*: Absorption spectrum for X-ray energies. (Intensity (oscillator strength) vs. energy (e.g. electron volt))

- **XASV** (X-ray Absorption Spectra in Velocity Representation)

  - *Description*: ``XAS`` in velocity representation.
  - *Purpose*: Alternative formulation for ``XAS``.
  - *Output*: Similar to ``XAS``.


- **XASFFMIO** (X-ray Absorption Spectra with Full Matter Interaction Operator)

  - *Description*: ``XAS`` employing beyond dipole approximation intensity contributions.
  - *Purpose*: Recommended for processing routine XAS spectra beyond dipole approximation.
  - *Output*: XAS spectrum beyond dipole approximation of FFMIO operator (Intensity (oscillator strength) vs. energy (e.g. electron volt)).

- **XASQ** (X-ray Absorption Spectra with Dipole, Quadrupole, and Magnetic Dipole)
  - *Description*: ``XASS`` Including electric dipole (length), electric quadrupole, and magnetic dipole contributions multipolar formulations beyond dipole.
  - *Purpose*: Detailed XAS spectra for expert users, where one needs to do complex/advanced analysis.
  - *Output*: As in ``ABSQ`` process all available tables including: 
  1. **Origin-dependent tables** 
  2. **Origin-adjusted tables** {cite}`debeer2008tddft`.
  3. **Origin-independent tables** using corrected higher moments from second-order terms in the multipole expansion {cite}`jacob2012`.           
  - *Notes*: Produces comprehensive data for advanced/expert analysis provided that the **DecomposeFosc** has been requested in the input run.

- **XASSOC** (SOC X-ray Absorption Spectra)

  - *Description*: ``XAS`` with spin-orbit coupling.
  - *Purpose*: Processing spectra generated on the basis of X-ray ABSORPTION upon core electron ionization including SOC effects.
  - *Use Case*: Recommended for processing routine SOC-XAS spectra.
  - *Output*: Absorption spectrum with SOC effects (Intensity (oscillator strength) vs. energy (e.g. electron volt))

- **XASSOCV** (SOC X-ray Absorption Spectra in Velocity Representation)

  - *Description*: ``XASSOC`` in velocity representation.
  - *Purpose*: Alternative formulation for ``XASSOC``.
  - *Output*: Similar to ``XASSOC``.

- **XASSOCFFMIO** (SOC X-ray Absorption Spectra with Full Matter Interaction Operator)

  - *Description*: ``XASSOC`` employing beyond dipole approximation intensity contributions.
  - *Purpose*: Recommended for processing routine SOC-XAS spectra beyond dipole approximation.
  - *Output*: X-ray absorption beyond dipole approximation of FFMIO operator including SOC corrections (Intensity (oscillator strength) vs. energy (e.g. electron volt)) 

- **XASSOCQ** (SOC X-ray Absorption Spectra with Dipole, Quadrupole, and Magnetic Dipole)

  - *Description*: ``XASSOC`` Including electric dipole (length), electric quadrupole, and magnetic dipole contributions multipolar formulations beyond dipole.
  - *Purpose*: Detailed XASSOC spectra for expert users, where one needs to do complex/advanced analysis.
  - *Output*: As in ``SOCABSQ`` process all available tables including: 
  1. **Origin-dependent tables** 
  2. **Origin-adjusted tables** {cite}`debeer2008tddft`.
  3. **Origin-independent tables** using corrected higher moments from second-order terms in the multipole expansion {cite}`jacob2012`.           
  - *Notes*: Produces comprehensive data for advanced/expert analysis provided that the **DecomposeFosc** has been requested in the input run.

### Resonant Inelastic X-ray Scattering (RIXS)

These keywords process RIXS spectra generated by a variety of methods

- **RIXS** (Resonant Inelastic X-ray Scattering)

  - *Description*: Processes RIXS spectra (energy loss of scattered X-rays, along incident and Emission/Energy Loss Axis).
  - *Purpose*: Probes electronic and vibrational structure.
  - *Use Case*: Transition metals, catalysts.
  - *Output*: 2D spectrum as well as 1D profile spectra along constant Emission/Incident Axis. 
  - *Notes*: See section {ref}`sec:spectroscopyproperties.rocis.rixs`

- **RIXSSOC** (SOC Resonant Inelastic X-ray Scattering)

  - *Description*: ``RIXS`` with spin-orbit coupling.
  - *Purpose*: Accounts for SOC in RIXS spectra.
  - *Use Case*: RIXS for chemical systems with significant multiple structure (2p3d RIXS).
  - *Output*: 2D spectrum as well as 1D profile spectra along constant Emission/Incident Axis with SOC effects. 
  - *Notes*: See section {ref}`sec:spectroscopyproperties.rocis.rixs`

### Transient Spectroscopy

These keywords compute time-resolved spectra for pump-probe experiments.

- **TRANSABS** (Transient Absorption Spectra)

  - *Description*: Processing transient absorption spectra.
  - *Purpose*: Models time-dependent absorption changes.
  - *Use Case*: Photochemistry or Time-resolved or Pump-probe UV absorption studies.
  - *Output*: Transient absorption spectrum, (Intensity vs. energy).

- **TRANSCD** (Transient Circular Dichroism)

  - *Description*: Processing transient CD spectra.
  - *Purpose*: Models time-dependent CD changes.
  - *Use Case*: Time-resolved or Pump-probe CD spectra in chiral systems.
  - *Output*: $(\Delta\epsilon)$ vs. energy.

- **TRANSSOCABS** (SOC Transient Absorption Spectra)

  - *Description*: ``TRANSABS`` with spin-orbit coupling.
  - *Purpose*: Accounts for SOC in transient absorption.
  - *Use Case*: Time-resolved or Pump-probe ABS/XAS/XUV for chemical systems with complex multiple structure
  - *Output*: Transient absorption spectrum with SOC (Intensity vs. energy)

### Vibrational Spectroscopy

These keywords compute spectra related to vibrational transitions.

- **IR** (Infrared Spectroscopy)

  - *Description*: Processing infrared absorption spectra.
  - *Purpose*: Models vibrational transitions.
  - *Use Case*: Molecular vibrational analysis/Structural analysis.
  - *Output*: Intensity vs. wavenumbers.

- **VCD** (Vibrational Circular Dichroism)

  - *Description*: Processing vibrational CD spectra.
  - *Purpose*: Probes chiral vibrational transitions.
  - *Use Case*: Chiral molecules (e.g., biomolecules).
  - *Output*: $(\Delta\epsilon)$ vs. wavenumbers.

- **RAMAN** (Raman Spectroscopy)

  - *Description*: Processing Raman scattering spectra.
  - *Purpose*: Models vibrational transitions via Raman scattering.
  - *Use Case*: Molecular vibrational analysis/Structural analysis.
  - *Output*: Intensity vs. wavenumbers.

- **NRVS** (Nuclear Resonant Vibrational Spectroscopy)

  - *Description*: Processing nuclear resonant vibrational spectra.
  - *Purpose*: Probes vibrational modes coupled to nuclear transitions (e.g., Fe-57).
  - *Use Case*: Useful in bioinorganic chemistry analysis.
  - *Output*: Intensity vs. energy.

- **VDOS** (Vibrational Density of States)

  - *Description*: Processing vibrational density of states.
  - *Purpose*: Provides distribution of vibrational modes.
  - *Use Case*: Useful in solids or large systems analysis.
  - *Output*: Density vs. energy.

### General Notes

- *Dipole vs. Velocity*: Length (``ABS``) and velocity (``ABSV``) representations are equivalent for exact wavefunctions but may differ in approximate calculations.
- *Beyond Dipole*: ``FFMIO`` and ``Q`` keywords include quadrupole and magnetic dipole terms, critical for X-ray spectroscopy.
- *Spin-Orbit Coupling*: ``SOC`` keywords are essential for heavy elements or spin-forbidden transitions.
- *Expert vs. Conventional*: ``Q`` variants produce detailed output for experts; ``FFMIO`` variants should be used for routine analysis.
- *ORCA Requirements*: Some keywords require specific settings (e.g., relativistic methods for ``SOC``, request ``DOTRANS true/all`` for transient Absorption methods).

### Example Usage

NOTE:

-   The input to the `orca_mapspc` program can be either a standard ORCA output file
	or .hess file for vibrational spectra such as IR and Raman.

-   Unless specified otherwise, the line shape is assumed to be Gaussian.
    

-   The `orca_mapspc` program generates two output files:

    -   `Input-file.spc.dat` (spc $=$ abs, cd, ir, or raman): This file
        contains the data required to plot the continuous band-shape spectrum.

    -   `Input-file.spc.stk`: This file contains the individual
        transitions (wavenumbers and intensity) to plot the line spectrum.

-   In the case of absorption spectra, the .dat file contains five columns:
	wavenumbers in reciprocal centimeters, total intensity, polarization components
	along the -x, y-, and z-axes of the electric field vector of the incoming beam.
	The polarization components are especially useful for interpreting polarized
	single crystal spectra.

-   When more than one spectra of the same kind is present in the ORCA output file,
	`orca_mapspc` will automatically process all these spectral datasets. For example,
	if the ORCA output includes both CASSCF and NEVPT2 excitations, spectral data 
	corresponding to both methods will be processed. To illustrate this, assume the
	CASSCF and NEVPT2 absorption data are both present in an ORCA output file named
	My-NEVPT2.out. Let us pass this file to `orca_mapspc`: 
	
```orca
orca_mapspc My-NEVPT2.out SOCABS -x07000 -x18000 -eV -n10000 -w2.0 -l
```

`orca_mapspc` will then print out:

```orca
Mode is SOCABS
Entering SOC-ABS reading
Using eV units
Using Lorentzian shape
Multiple SOCABS (2) spectra detected ...
----------------------------------
Plotting SOCABS Spectrum 0
----------------------------------
Cannot read the paras.inp file ... 
taking the line width parameter from the command line 
Number of peaks            ...   4455
Start energy [eV]          ...  7000.00
Stop energy [eV]           ...  8000.00
Peak FWHM [eV]             ...     2.00
Number of points           ...   10000
----------------------------------
Plotting SOCABS Spectrum 1
----------------------------------
Cannot read the paras.inp file ... 
taking the line width parameter from the command line 
Number of peaks            ...   4455
Start energy [eV]          ...  7000.00
Stop energy [eV]           ...  8000.00
Peak FWHM [eV]             ...     2.00
Number of points           ...   10000
```

Finally, it will produce data files for both CASSCF and NEVPT2 flags:

```orca
CASSCF:
       My-NEVPT2.out.0.socabs.dat
       My-NEVPT2.out.0.socabs.stk
NEVPT2:
       My-NEVPT2.out.1.socabs.dat
       My-NEVPT2.out.1.socabs.stk
```

Other available spectral data in the My-NEVPT2.out file, such as CD spectra, 
can also be processed in the same way.

(sec:utilities.chelpg)=
## orca_chelpg

The `orca_chelpg` program calculates CHELPG atomic charges according to Breneman
and Wiberg{cite}`breneman1990`. The atomic charges are fitted to reproduce the
electrostatic potential (ESP) on a regular grid surrounding the molecule, while
constraining the sum of all atomic charges to the molecule's total charge. More
information on the defaults is available in {ref}`sec:spectroscopyproperties.pop.chelpg`.

In order to run the program from the terminal, only one argument needs to be provided; the gbw filename:

```orca
orca_chelpg  MyJob.gbw
```

as an optional argument one can provide the total solute density matrix via a file name.

(sec:utilities.pltvib)=
## orca_pltvib

The `orca_pltvib` program is used in conjunction with gOpenMol (or xmol) to
generate animations or plots of vibrational modes following a frequency
calculation. Its usage is straightforward and is described in the section
{ref}`sec:spectroscopyproperties.vib.animation`, along with a brief guide
on how to produce these plots in gOpenMol.

The program generates 20 animation frames per vibrational mode. The first
and last frames correspond to the TS, while the intermediate frames are computed as
$sin(2\pi frame/20-1) * displacement$.
This produces a smooth oscillation pattern centered on the equilibrium geometry.

(sec:utilities.vib)=
## orca_vib

`orca_vib` is a small "standalone" program for performing vibrational analyses.
It gives users control over parameters such as atomic masses, which influence
the predicted vibrational frequencies but are independent of the electronic
structure calculation itself.

The program takes a "`.hess`" file as input and generates output that 
is essentially equivalent to that produced by a standard ORCA frequency
calculation. The key advantage is that the `.hess` file is a user-editable
plain text file, which allows manual modifications, e.g., for isotope shift
predictions or custom mass adjustments. 

Usage of `orca_vib`, along with an example, is provided in the section
{ref}`sec:spectroscopyproperties.vib.isotopeshifts`. By piping the screen
output to a text file, you can further process the vibrational data using 
`orca_mapspc` to generate data files for plotting IR, Raman, or NRVS spectra
from the modified Hessian.

(sec:utilities.loc)=
## orca_loc

Localization is a widely used technique in quantum chemistry. By defining different
functionals, various localization methods have been developed. Among the most widely
used are the Foster-Boys (FB) and Pipek-Mezey (PM) methods. In ORCA, six localization
methods are available: 
Pipek-Mezey method (PM), 
Foster-Boys method (FB), 
intrinsic atomic orbitals (IAO)-based PM method,
IAO-based FB method, 
PM localization of valence virtual orbitals (PMVVO), 
and Localized intrinsic valence virtual orbitals (LIVVO).

Three algorithms are available for FB localization: the conventional algorithm (`FB`),
a faster alternative `NEWBOYS`, recommended for localizing virtual MOs in large systems,
and augmented Hessian FB (`AHFB`) algorithm, ideal for obtaining tightly converged
orbitals (e.g., for local correlation methods with an appropriate tolerance).

The `AHFB` algorithm, which systematically converges towards a local minimum, rather than
a different type of stationary point, proceeds in three stages: 
(i) An initial set of `NEWBOYS` localized orbitals is obtained.
(ii) This is followed by an augmented Hessian maximization (rational function optimization)
using direct or Davidson diagonalization, depending on the number of orbitals to make it 
efficient for both small and large systems. 
(iii) If the optimization fails but the augmented Hessian has the correct eigenvalue structure,
a Newton-Raphson maximization is triggered.

The only user-adjustable parameter in `AHFB` is the tolerance Tol. Convergence is signalled
when the eigenvalue structure is correct, and the largest element of the orbital gradient,
$4 \left<i|\mathbf{r}|j\right> \left(  \left<j|\mathbf{r}|j\right> - \left<i|\mathbf{r}|i\right> \right)$,
is below Tol. This differs from other localization methods, which use the sum of changes
in the localization functional between two successive iterations as the convergence criterion.

The intrinsic atomic orbitals and intrinsic bond orbitals (`IAOIBO`) localization method, developed
by Gerald Knizia {cite}`knizia2013`, proceeds as follows:
(i) The occupied MOs are projected onto a minimal basis set to get the IAOs. 
In ORCA, IAOs are generated from the converged SCF MO of atoms by default, 
instead of the MINI or STO-3G basis sets as in the original method. 
However, the IAO charges computed by ORCA default are very similar to the original IAO charges. 
The default behavior can be changed using the `IAOBasis` keyword.
(ii) The PM functional is used to localize these IAOs into IBOs. 
(iii) The IBOs are back-transformed to their original basis set. 

NOTE: IAO partial charges for canonical MOs are printed before the IAOIBO localization. 
Be sure to include all occupied MOs, as missing any will render the IAO charges meaningless.

An improved version of this approach in ORCA replaces PM with FB as the localization functional,
resulting in the IAOBOYS method. For large systems, IAOBOYS is computationally more efficient 
than the standard FB method. However, it is worth noting that IAO-based localization is currently
only available for occupied MOs.

Valence virtual orbitals (VVOs) can be localized following a method described in ref.
{cite}`Derricotte2017LIVVO`. Thus method can be briefly described as follows: The VVOs are obtained
via singular value decomposition of the overlap between IAOs and virtual MOs. The difference between
the number of IAOs and occupied MOs is the number of VVOs. However, the full virtual orbital window
must be provided as input to `orca_loc`! The final window of VVOs is printed in the output. The
remaining virtual MOs are not modified and thus not orthogonal to the VVOs. The VVOs can then be
localized using the PM or IBO criterion using the `PMVVO` and `LIVVO` keyword, respectively.
The latter option corresponds to the localized intrinsic VVOs of ref. {cite}`Derricotte2017LIVVO`.

There are two ways to request MO localization in ORCA: (i) Inline in the input file using the `%loc` block
and (ii) using the `orca_loc` utility on precomputed MOs. 

When requested in the `%loc` block of the input file, the following options can be set: 

```orca
%loc   
LocMet      PM            # Localization method e.g. PIPEK-MEZEY 
            FB            # FOSTER-BOYS
            IAOIBO        # IAOIBO 
            IAOBOYS       # IAOBOYS
            NEWBOYS       # FOSTER-BOYS
            AHFB          # Augmented Hessian Foster-Boys
            PMVVO         # PM-localized valence virtual orbitals
            LIVVO         # localized intrinsic valence virtual orbitals
LocMetVirt  0             # If given, used for the virtual space instead of LocMet;
                          # the same options are available
Tol         1e-6          # absolute convergence tolerance for the localization sum
                          # default value is 1e-6
                          # In the case of AHFB, however, this is the gradient
			  # threshold !
Random      0             # Always take the same seed for start for localization
                          # (For testing/debug purpose,optional)
            1             # Take a random seed for start of localization (default)
PopMethod   MULLIKEN      # Population method for the final analysis
            LOEWDIN       # of the localized orbitals (default: Mulliken) 
PrintLevel  2             # Amount of printing 
OrbSpread   false         # Whether to compute and print the localized orbital
                          # spread: sqrt(<i|(r-<i|r|i>)^2|i>)
MaxIter     64            # Max number of iterations 
T_Bond      0.85          # Thresh that classifies orbitals in bond-like at
                          # the printing 
T_Strong    0.95          # Thresh that classifies orbitals into strongly-localized
                          # at the printing 
OCC         true          # Localize the occupied space 
T_CORE      -99.9         # The Energy window for the first OCC MO to be localized
                          # (in a.u.)
                          # Here, we localize all occupied MOs including
			  # core orbitals.
VIRT        true          # Localize the virtual space 
IAOBasis    SCF_SV        # (default) Basis of MOs obtained from HF/SV calculations 
            STO_3G        # STO-3G
            MINI          # MINI
            ANO_SZ        # ANO-SZ
            ANO_RCC_MB    # ANO-RCC-MB
            MINAO_AUTO_PP # MINAO-AUTO-PP basis (presumes ECPs beyond Kr)
end
```

MOs are localized in ORCA iteratively. Convergence is achieved when the localization functional value 
becomes self-consistent, as controlled by the Tol parameter. If the flag `OCC` or `VIRT` is set
to true in the %loc block, the localization is performed for the corresponding occupied or virtual
orbital subspace. If both `OCC` and `VIRT` flags are set to true, two consecutive localizations are
carried out-one for each subspace. The localization method used for virtual orbitals is specified 
via the `LocMetVirt` keyword (if provided); otherwise, it defaults to `LocMet`. The localized orbitals
are stored in a standard `.gbw` file format, but with the extension `.loc.gbw`. 

NOTE: The use of localized occupied orbitals may alter the total energy. For RHF and UHF, this typically
does not cause issues. However, for CASSCF, the OCC flag alone is not sufficient, because CASSCF is not
invariant under rotations of all occupied orbitals.

When `orca_loc` program is called from the command line, it requires a separate text-based input file
containing all necessary parameters. If no input is specified, `orca_loc` returns a help message listing
all available options. Typically one needs to specify in the `orca_loc` input the input and output gbw
files, along with orbital ranges and the localization method to be used. A source of confusion is the operator
line op (alpha $=$ 0 or beta $=$ 1). For RHF, ROHF, and CASSCF, this should be set to zero.
The input file of `orca_loc` looks as follows:

```orca
Myjob.gbw     # input orbitals 
Myjob.loc.gbw # output orbitals 
10            # orbital window: first orbital to be localized e.g. first active 
15            # orbital window: last orbital to be localized e.g. last active 
0             # localization method:
              # 1=PIPEK-MEZEY,2=FOSTER-BOYS,3=IAO-IBO,4=IAO-BOYS,5=NEW-BOYS,
	      # 6=AHFB,7=PMVVO,8=LIVVO
# The following parameters are optional
# However, if you want to change one of them, all preceding ones have to be
# set, too.
0             # operator: 0 for alpha, 1 for beta
128           # maximum number of iterations 
1e-6          # convergence tolerance of the localization functional value 
0.0           # relative convergence tolerance of the localization functional value              
0.95          # printing thresh to call an orbital strongly localized 
0.85          # printing thresh to call an orbital bond-like
2             # printlevel
1             # use Cholesky Decomposition (0=false, 1=true)
1             # randomize seed for localization (0=false, 1=true)
0             # IAO basis (0-5 in the order given above)
0             # Population analysis method (0=Mulliken, 1=Loewdin)
0             # Print orbital spread (0=false, 1=true)
```

If this input file is named as myloc.inp, running \"orca_loc myloc.inp\"
will produce the Myjob.loc.gbw file containing the localized orbitals.
Please make sure the Myjob.gbw is in the same directory as myloc.inp.

(sec:utilities.blockf)=
## orca_blockf

The `orca_blockf` utility program canonicalizes orbitals within a `.gbw` file for arbitrary subspaces.
In this context, canonicalization refers to the block-diagonalization of the Fock matrix within 
the specified orbital subspace.

To run `orca_blockf` on the command line:

```orca
orca_blockf Fock.gbw Orbitals.gbw Output.gbw firstOrb lastOrb 
```

Usage requires two `.gbw` files. One from which the Fock matrix will be reconstructed (Fock.gbw in the above) and 
another with the orbitals to be recanonicalized (Orbitals.gbw in the above). If the user doesn't provide an
output `gbw` name, the program will overwrite the second argument `gbw` file.

This program is further described in section {ref}`sec:modelchemistries.mrci.soc.lzfs`.

(sec:utilities.plot)=
## orca_plot

`orca_plot` produces plot-ready files (such as `.plt` and `.cube`) for a range of orbital and density 
types computed with ORCA, enabling visualization with external 2D and 3D graphics software.
It can be called in two ways:

1) within an ORCA input file via the `%plots` block. This approach allows you to generate graphical data
(e.g., .plt or .cube files) automatically during the run. Details are provided in section {ref}`sec:utilities.plots`.

2) interactively after a calculation, using the already generated `.gbw` file with following available parameters:

```orca
gbwfile     # name of gbw-file
-i          # interactive use of orca_plot
-m 256      # max. memory in MB (if needed)
```

If needed, the -m-option can be used to control the memory usage of the plotting job.
`orca_plot` can be called in the terminal, for example, for the gbw file named my.gbw, as:

```orca
orca_plot my.gbw -i
```

This will list the available options: 

```orca
1 - Enter type of plot                          
2 - Enter no of orbital to plot
3 - Enter operator of orbital (0=alpha,1=beta)
4 - Enter number of grid intervals
5 - Select output file format
6 - Plot CIS/TD-DFT difference densities
7 - Plot CIS/TD-DFT transition densities
8 - Set AO(=1) vs MO(=0) to plot
9 - List all available densities
10 - Perform Density Algebraic Operations

11 - Generate the plot
12 - exit this program

```

In the following, let us demonstrate the use of `orca_plot` for different plot types using the above option list.

(sec:utilities.plot.orbital_plots)=
### Perform Orbital Plots 

Let us consider an ORCA input file for a single-point energy calculation on the pyridine molecule: 

(sec:utilities.plot.inpscfplot)=
```orca
! RHF def2-SVP 

*xyz 0 1
C        0.690940233      0.417992301     -1.170801378
C        0.690940233      1.616339301     -0.458357378
C        0.690940233      1.560238301      0.936438622
N        0.690940233      0.417992301      1.635468622
C        0.690940233     -0.724253699      0.936438622
C        0.690940233     -0.780354699     -0.458357378
H        0.690940233      0.417992301     -2.257043378
H        0.690940233      2.574997301     -0.967574378
H        0.690940233      2.478336301      1.521602622
H        0.690940233     -1.642351699      1.521602622
H        0.690940233     -1.739012699     -0.967574378
*       

```

We want to plot the HOMO orbital. First, we need to determine its orbital number (20) 
from the `ORBITAL ENERGIES` section of the ORCA output file:

 ```orca
----------------
ORBITAL ENERGIES
----------------

  NO   OCC          E(Eh)            E(eV) 
   0   2.0000     -15.563726      -423.5105 
 ...
 Occupied Orbitals Manifold
 ...
  20   2.0000      -0.349834        -9.5195 
 ...
 Unoccupied Orbitals Manifold
 ...
  21   0.0000       0.111722         3.0401 
 ...

```

Then let us specify appropriate choices for options `2`, `3`, `4`, `5` and `8`:

```orca

Enter a number: 2       
Enter MO: 20

Enter a number: 3
Enter OP: 0

Enter a number: 4
Enter NGRID: 80

Enter a number: 5
File-Format is presently: 7 
(7 -  3D   Gaussian cube)

Enter a number: 8
Enter 0(MO) or 1(AO): 0

```

To generate the plot, choose `11`. Then, exit `orca_plot` with choose `12` if no additional plots are needed.
Otherwise, multiple plots can be requested sequentially in a single run.

```orca
11 - Generate the plot
Enter a number: 11 =>

PlotType       ... MO-PLOT
MO/Operator    ... 20 0
Output file    ... pyridine_scf.mo20a.cube
Format         ... Grid3d/Cube
Resolution     ... 80 80 80

Calling PlotGrid3d with ATOM-A,B=0,0
Entering PlotGrid3d with Plottype =1
                 *** PLOTTING FINISHED ***
Output file: pyridine_scf.mo20a.cube

```

This generates a `.cube` file that can be used to visualize the HOMO orbital with a visualization program.
The picture of the HOMO orbital obtained using this cube file as input in [ChimeraX](https://www.cgl.ucsf.edu/chimerax/)  is shown in 
{numref}`fig:Pyridine_HOMO`.

(fig:Pyridine_HOMO)=
```{figure} ../../images/orca_plot_pyridine_HOMO.*

Pyridine HOMO
```

(sec:utilities.plot.list_densities)=
### List  of Density Plots
If a density instead of an orbital plot is required options `1` and `9` can be used to list the available densities.

For example option `1` will provide the following computed available densities for the above pyridine example. 
                
    
```orca
Enter a number: 1
-----------------------------------------------------------------------
Reading Over   2 Saved Densities                                    ...
-----------------------------------------------------------------------
-----------------------------------------------------------------------
Plot-Type is presently: 1
-----------------------------------------------------------------------
Searching for Ground State Electron or Spin Densities:              ...
-----------------------------------------------------------------------
     1 -   molecular orbitals                  
     2 -   (scf) electron density               ......  (scfp    )  => AVAILABLE
     3 -   (scf) spin density                   ......  (scfr    )  - NOT AVAILABLE
     4 -   natural orbitals                    
     5 -   corresponding orbitals              
     6 -   atomic orbitals                     
     7 -   mdci electron density                ......  (mdcip   )  - NOT AVAILABLE
     8 -   mdci spin density                    ......  (mdcir   )  - NOT AVAILABLE
     9 -   OO-RI-MP2 density                    ......  (pmp2re  )  - NOT AVAILABLE
    10 -   OO-RI-MP2 spin density               ......  (pmp2ur  )  - NOT AVAILABLE
    11 -   MP2 relaxed density                  ......  (pmp2re  )  - NOT AVAILABLE
    12 -   MP2 unrelaxed density                ......  (pmp2ur  )  - NOT AVAILABLE
    13 -   MP2 relaxed spin density             ......  (rmp2re  )  - NOT AVAILABLE
    14 -   MP2 unrelaxed spin density           ......  (rmp2ur  )  - NOT AVAILABLE
    15 -   LED dispersion interaction density   ......  (ded21   )  - NOT AVAILABLE
    16 -   Atom pair density                   
    17 -   Shielding Tensors                   
    18 -   Polarisability Tensor               
    19 -   AutoCI relaxed density               ......  (autocipr)  - NOT AVAILABLE
    20 -   AutoCI unrelaxed density             ......  (autocipu)  - NOT AVAILABLE
    21 -   AutoCI relaxed spin density          ......  (autocirr)  - NOT AVAILABLE
    22 -   AutoCI unrelaxed spin density        ......  (autociru)  - NOT AVAILABLE

```

In this case, only the SCF electron density (option `2`) is available, and can thus be processed using `orca_plot` to prepare an input
file for visualization software. Choose this option to generate the necessary `scfp` file:      

```orca
Enter Type: 2
The default name of the density would be: pyridine_scf.scfp
Is this the one you want (y/n)?
```

The generated file will then appear under option `9` in the list of available density files.

```orca
---------------------
List of density names
---------------------

Index:                                                   Name of Density
------------------------------------------------------------------------
    0:                                                 pyridine_scf.scfp
```

Following the steps described for generating the cube file of the HOMO orbital, a file (cube, plt, etc.) necessary for 
visualizing the SCF electron density of pyridine can also be generated. When option `11` is selected, the following will be
printed out in the terminal.

```orca
PlotType       ... DENSITY-PLOT
ElDens File    ... pyridine_scf.scfp
Output file    ... MyElDens
Format         ... Grid3d/Cube
Resolution     ... 80 80 80

Calling PlotGrid3d with ATOM-A,B=0,0
Entering PlotGrid3d with Plottype =2
                 *** PLOTTING FINISHED ***
 Output file: pyridine_scf.eldens.cube
```

The plot of this SCF electron density using the generated cube file as input to [ChimeraX](https://www.cgl.ucsf.edu/chimerax/)  is as in {numref}`fig:Pyridine_ElDens`.

(fig:Pyridine_ElDens)=
```{figure} ../../images/orca_plot_pyridine_ElDens.*

Pyridine SCF Electron Density 
```

(sec:utilities.plot.algebraic_operations)=
### Perform Algebraic Operations

Starting from ORCA 6, one can perform simple algebraic operations with the
computed densities. The presently available operations are listed in menu option `10`:

```orca
Enter a number: 10
-----------------------------------------------------------------------
Available Algebraic Operations:
-----------------------------------------------------------------------
       1 - Pair Densities Addition
       2 - Pair Densities Subtraction
       3 - Pair Densities Multiplication
       4 - Pair Densities Division
       5 - Density Normalization
       6 - Make Natural Orbitals
       7 - Make Natural Transition Orbitals
       8 - Make Natural Difference Orbitals
       9 - Leave Section - Return to Main Menu
```

To perform such operations, the desired state or transition-state densities must be available in the `.densities` file.
This can be achieved by requesting the relevant densities to be written to disk using the `!KeepDens` or `!KeepTransDensity`
keywords in the input.

NOTE: Storing hundreds or thousands of such densities requires care, as they may occupy hundreds of gigabytes of disk space.

In addition to the SCF calculation on pyridine, let us now perform a canonical CCSD calculation with the following input:

```orca
! CCSD def2-SVP KeepDens

*xyz 0 1
C        0.690940233      0.417992301     -1.170801378
C        0.690940233      1.616339301     -0.458357378
C        0.690940233      1.560238301      0.936438622
N        0.690940233      0.417992301      1.635468622
C        0.690940233     -0.724253699      0.936438622
C        0.690940233     -0.780354699     -0.458357378
H        0.690940233      0.417992301     -2.257043378
H        0.690940233      2.574997301     -0.967574378
H        0.690940233      2.478336301      1.521602622
H        0.690940233     -1.642351699      1.521602622
H        0.690940233     -1.739012699     -0.967574378
*       

```

Option `1` in the `orca_plot` menu will now provide both the scf and mdci electron densities.

```orca
-----------------------------------------------------------------------
Plot-Type is presently: 1
-----------------------------------------------------------------------
Searching for Ground State Electron or Spin Densities:              ...
-----------------------------------------------------------------------
     1 -   molecular orbitals                          
     2 -   (scf) electron density        ......  (scfp    )  => AVAILABLE
     3 -   (scf) spin density            ......  (scfr    )  - NOT AVAILABLE
     4 -   natural orbitals             
     5 -   corresponding orbitals       
     6 -   atomic orbitals              
     7 -   mdci electron density         ......  (mdcip   )  => AVAILABLE

```

Let us compute correlation electron density by taking the difference of CCSD and HF electron densities.
Then, we need to choose option `2` (Pair Densities Subtraction) of the `Available Algebraic Operations` menu:

```orca
---------------------
List of density names
---------------------

Index:                                                   Name of Density
------------------------------------------------------------------------
    0:                                                pyridine_ccsd.scfp
    1:                                              pyridine_ccsd.P0.tmp
    2:                                               pyridine_ccsd.mdcip


-----------------------------------------------------------------------
Performing Algebraic Operations Over Densities: => SUBTRACTION
-----------------------------------------------------------------------
Number of Densities to be Processed from the List =>   2:
-----------------------------------------------------------------------
Enter FileName for Density[  0]: pyridine_ccsd.scfp
Provide a Scale Factor for Density[  0] (Default => 1.00): 1
Enter FileName for Density[  1]: pyridine_ccsd.mdcip
Provide a Scale Factor for Density[  1] (Default => 1.00): 1
-----------------------------------------------------------------------
INTERPRETTING EQUATION:
-----------------------------------------------------------------------
1/sqrt(N) * [(1.00) * {pyridine_ccsd.scfp} - (1.00) * {pyridine_ccsd.mdcip}]
-----------------------------------------------------------------------

PlotType       ... DENSITY-PLOT
ElDens File    ... pyridine_ccsd.scfp_minus_pyridine_ccsd.mdcip
Output file    ... pyridine_ccsd.scfp_minus_pyridine_ccsd.mdcip.cube
Format         ... Grid3d/Cube
Resolution     ... 80 80 80

```

The generated `pyridine_ccsd.scfp_minus_pyridine_ccsd.mdcip.cube` file can be directly
visualized with a software like [ChimeraX](https://www.cgl.ucsf.edu/chimerax/)  (see {numref}`fig:Pyridine_ElDens_CCSD_minus_HF`).

(fig:Pyridine_ElDens_CCSD_minus_HF)=
```{figure} ../../images/orca_plot_pyridine_ElDens_CCSD_minus_HF.*

Pyridine CCSD-HF Electron Density 
```

NOTE: The generated density is stored in the Density Container so that it 
can be further processed or properly stored for future use. 
Now when option `9` is selected, the difference density will be seen among the
available densities.

```orca
---------------------
List of density names
---------------------

Index:                                                   Name of Density
------------------------------------------------------------------------
    0:                                                pyridine_ccsd.scfp
    1:                                              pyridine_ccsd.P0.tmp
    2:                                               pyridine_ccsd.mdcip
    3:                      pyridine_ccsd.scfp_minus_pyridine_ccsd.mdcip

```

(sec:utilities.plot.natural_transition_difference_orbitals)=
### Plot Natural Transition Orbitals (NTOs) and Natural Difference Orbitals (NDOs)

`orca_plot` can also be used to generate Natural Transition Orbitals (NTOs) and
Natural Difference Orbitals (NDOs) from any available state or transition density,
regardless of the level of theory used. 
This functionality is available through the `Available Algebraic Operations`
menu:

- Option `6`: Generation of Natural Orbitals (NOs) from state densities.
- Option `7`: Generation of Natural Transition Orbitals (NTOs) from
  transition densities.
- Option `8`: Generation of Natural Difference Orbitals (NDOs) from
  pairs of state densities.

These operations can be applied to both non-relativistic and relativistic
state and transition densities.

Let us now demonstrate this on the pyridine
molecule for a state-averaged CASSCF(7,8) calculation. For this analysis, the relevant densities 
need to be stored to disk by including the `!KeepTransDensity` keyword in the input line.
A corresponding ORCA input is as follows:

```orca
! def2-SVP KeepTransDensity 
  
%casscf
 nel 8
 norb 7
 mult 1
 nroots 10
end


*xyz 0 1
C        0.690940233      0.417992301     -1.170801378
C        0.690940233      1.616339301     -0.458357378
C        0.690940233      1.560238301      0.936438622
N        0.690940233      0.417992301      1.635468622
C        0.690940233     -0.724253699      0.936438622
C        0.690940233     -0.780354699     -0.458357378
H        0.690940233      0.417992301     -2.257043378
H        0.690940233      2.574997301     -0.967574378
H        0.690940233      2.478336301      1.521602622
H        0.690940233     -1.642351699      1.521602622
H        0.690940233     -1.739012699     -0.967574378
*

```

When this calculation is run, in addition to the CASSCF electron density,
all relevant CASSCF state and transition densities become available,
as can be seen by choosing option `1` in the main `orca_plot` menu:

```orca
-----------------------------------------------------------------------
Plot-Type is presently: 1
-----------------------------------------------------------------------
Searching for Ground State Electron or Spin Densities:              ...
-----------------------------------------------------------------------
   1 -   molecular orbitals                     
   2 -   (scf) electron density                  ......  (scfp          )  => AVAILABLE
   3 -   (scf) spin density                      ......  (scfr          )  - NOT AVAILABLE
   ...
-----------------------------------------------------------------------
Searching for State or Transition State AO Electron Densities:      ...
-----------------------------------------------------------------------
  23 -   CIS unrelaxed transition AO density     ......  (Tdens-CIS     )  - NOT AVAILABLE
  24 -   ROCIS unrelaxed transition AO density   ......  (Tdens-ROCIS   )  - NOT AVAILABLE
  25 -   CAS unrelaxed transition AO density     ......  (Tdens-CAS     )  => AVAILABLE
  ...
-----------------------------------------------------------------------
Searching for State or Transition State MO Electron Densities:      ...
-----------------------------------------------------------------------
  29 -   CIS unrelaxed transition MO density     ......  (Tdens-CISMO   )  - NOT AVAILABLE
  30 -   ROCIS unrelaxed transition MO density   ......  (Tdens-ROCISMO )  - NOT AVAILABLE
  31 -   CAS unrelaxed transition MO density     ......  (Tdens-CASMO   )  => AVAILABLE
  ...

```

We can now proceed to generate the NTOs and NDOs that dominate the computed State 1.

```orca
ROOT   1:  E=    -246.3609192216 Eh  5.176 eV  41749.8 cm**-1
      0.82391 [   346]: 2212100
      0.06447 [   295]: 2112200

```

With options `7 =>NTOs` of the `Available Algebraic Operations` 
menu, one finds AO transition density ${D}_{01}$ file for NTOs as:

```orca
-----------------------------------------------------------------------
Performing Algebraic Operations Over Densities: => MAKE_NTOS
-----------------------------------------------------------------------
Enter FileName for Density[  0]: Tdens-CAS-0-0-0-1
Provide a Scale Factor for Density[  0] (Default => 1.00): 1
-----------------------------------------------------------------------
NATURAL TRANSITION ORBITALS GENERATION:
-----------------------------------------------------------------------
Warning: The one-electron matrix doesn't exist - is recalculated (SHARK)
Calculating the overlap matrix            ... done!

------------------------------------------------
NATURAL TRANSITION ORBITALS FOR STATE     1 1A  
------------------------------------------------

STATE    1 1A  :  E=   0.190226 au      5.176 eV    41749.8 cm**-1

Threshold for printing occupation numbers 1.0000e-04

     0  : n=  1.28519446
     1  : n=  0.03997952
     2  : n=  0.01505089
     3  : n=  0.00336119

=> Natural Transition Orbitals (donor   ) were saved in Tdens-CAS-0-0-0-1.1-1A_nto-donor.gbw
=> Natural Transition Orbitals (acceptor) were saved in Tdens-CAS-0-0-0-1.1-1A_nto-acceptor.gbw
-----------------------------------------------------------------------
Provide a Number of NTOs to plot (Default => 1): 1
-----------------------------------------------------------------------
-----------------------------------------------------------------------
Reading Donor NTO-file   : Tdens-CAS-0-0-0-1.1-1A_nto-donor.gbw
-----------------------------------------------------------------------
Generating cube file for Donor NTO[0]:=> Tdens-CAS-0-0-0-1.1-1A_nto-donor.gbw.0.cube
-----------------------------------------------------------------------
Reading Acceptor NTO-file   : Tdens-CAS-0-0-0-1.1-1A_nto-acceptor.gbw
-----------------------------------------------------------------------
Generating cube file for Acceptor NTO[0]:=> Tdens-CAS-0-0-0-1.1-1A_nto-acceptor.gbw.0.cube
Current-settings:

PlotType       ... MO-PLOT
MO/Operator    ... 0 0
Output file    ... Tdens-CAS-0-0-0-1.1-1A_nto-acceptor.gbw.0.cube
Format         ... Grid3d/Cube
Resolution     ... 80 80 80

```

With options `8 =>NDOs` of the `Available Algebraic Operations` 
menu, one finds AO state density $D_{00}-D_{11}$ file for NDOs as:

```orca
-----------------------------------------------------------------------
Performing Algebraic Operations Over Densities: => MAKE_NDOS
-----------------------------------------------------------------------
Enter FileName for Density[  0]: Tdens-CAS-0-0-0-0
Provide a Scale Factor for Density[  0] (Default => 1.00): 1
Enter FileName for Density[  1]: Tdens-CAS-0-0-1-1
Provide a Scale Factor for Density[  1] (Default => 1.00): 1
-----------------------------------------------------------------------
NATURAL DIFFERENCE ORBITALS GENERATION:
-----------------------------------------------------------------------
Warning: The one-electron matrix doesn't exist - is recalculated (SHARK)
Calculating the overlap matrix            ... done!

------------------------------------------------
NATURAL DIFFERENCE ORBITALS FOR STATE     1 1A  
------------------------------------------------

STATE    1 1A  :  E=   0.190226 au      5.176 eV    41749.8 cm**-1

Threshold for printing occupation numbers 1.0000e-04

     0  : n=  0.49881235
     1  : n=  0.08492368
     2  : n=  0.06708141
     3  : n=  0.01254920
     4  : n=  0.00667407
     5  : n=  0.00006162

=> Natural Difference Orbitals (donor   ) were saved in Tdens-CAS-0-0-0-0-Tdens-CAS-0-0-1-1.1-1A_ndo-donor.gbw
=> Natural Difference Orbitals (acceptor) were saved in Tdens-CAS-0-0-0-0-Tdens-CAS-0-0-1-1.1-1A_ndo-acceptor.gbw
-----------------------------------------------------------------------
Provide a Number of NDOs to plot (Default => 1): 1
-----------------------------------------------------------------------
-----------------------------------------------------------------------
Reading Donor NDO-file   : Tdens-CAS-0-0-0-0-Tdens-CAS-0-0-1-1.1-1A_ndo-donor.gbw
-----------------------------------------------------------------------
Generating cube file for Donor NDO[0]:=> Tdens-CAS-0-0-0-0-Tdens-CAS-0-0-1-1.1-1A_ndo-donor.gbw.0.cube
-----------------------------------------------------------------------
Reading Acceptor NDO-file   : Tdens-CAS-0-0-0-0-Tdens-CAS-0-0-1-1.1-1A_ndo-acceptor.gbw
-----------------------------------------------------------------------
Generating cube file for Acceptor NDO[0]:=> Tdens-CAS-0-0-0-0-Tdens-CAS-0-0-1-1.1-1A_ndo-acceptor.gbw.0.cube
Current-settings:

PlotType       ... MO-PLOT
MO/Operator    ... 0 0
Output file    ... Tdens-CAS-0-0-0-0-Tdens-CAS-0-0-1-1.1-1A_ndo-acceptor.gbw.0.cube
Format         ... Grid3d/Cube
Resolution     ... 80 80 80

```

Using the resulting cube file, one can readily visualize the corresponding Donor and Acceptor NTOs and NDOs orbital
pairs as in which can be readily visualized in {numref}`fig:Pyridine_s1_casscf_nto_ndo`.

(fig:Pyridine_s1_casscf_nto_ndo)=
```{figure} ../../images/orca_plot_pyridine_pyridine_s1_casscf_nto_ndo.*

Pyridine SA-CASSCF(8,7) NTO/NDO donor/acceptor orbital pairs for State 1 
```

NOTE: It is both beneficial and more accurate to always process AO-basis densities.
In particular, it is neither possible nor correct to process reduced MO-basis densities.

(sec:utilities.plot.relativistic_nto_ndo)=
#### NTOs and NDOs from relativistic state and transition densities

The NTO/NDO analysis can also be applied to spin-orbit-coupled electronic states
obtained within the QDPT framework. These states are expressed as linear
combinations of the non-relativistic or scalar-relativistic reference states:

$$
|\widetilde{\Psi}_P\rangle = \sum_I c_I^P |\Psi_I\rangle,
$$

where the indices $I$ include the spin components of the reference states. The
spin-free relativistic one-particle transition density between two SOC states
$P$ and $Q$ is then given by

$$
d_{pq}^{PQ} =
\langle \widetilde{\Psi}_P | \hat{E}_{qp} | \widetilde{\Psi}_Q \rangle
= \sum_{I,J} (c_I^P)^* c_J^Q D_{pq}^{IJ},
$$

with

$$
\hat{E}_{qp} = a_{q\alpha}^{\dagger}a_{p\alpha}
             + a_{q\beta}^{\dagger}a_{p\beta},
$$

and

$$
D_{pq}^{IJ} = \langle \Psi_I | \hat{E}_{qp} | \Psi_J \rangle.
$$

In particular, $d^{PP}$ and $d^{QQ}$ represent the corresponding state densities.
Since the QDPT eigenvectors are generally complex, the resulting state and
transition densities can also be complex.

Real-component maximization facilitates the visualization and chemical
interpretation of complex relativistic NTOs and NDOs, while exact complex
density-matrix decomposition preserves the full spin-orbit-coupled electronic
information.

The matrix decompositions described below are performed in an orthonormal
orbital representation, accounting for the overlap metric when processing
AO-basis densities.

**Relativistic Natural Transition Orbitals (NTOs)**

For a complex transition density $d = R + iI$, the relative phase of the two
SOC states can be chosen to maximize the real component of the transition
density. A phase rotation gives

$$
d_\varphi = e^{-i\varphi}d,
$$

with

$$
\operatorname{Re}(d_\varphi) = R\cos\varphi + I\sin\varphi.
$$

The optimal phase $\varphi_{\mathrm{opt}}$ is obtained analytically by
maximizing the Frobenius norm of the real component:

$$
\varphi_{\mathrm{opt}} = \frac{1}{2}\operatorname{atan2}
\left(
2\langle R,I\rangle_F,\;
\|R\|_F^2-\|I\|_F^2
\right),
$$

where

$$
\langle R,I\rangle_F = \operatorname{Tr}(R^{\mathrm T}I).
$$

The real component of the phase-optimized transition density is subsequently
subjected to a real singular value decomposition (SVD):

$$
\operatorname{Re}(d_{\varphi_{\mathrm{opt}}}^{PQ})
= U\Sigma V^{\mathrm T}.
$$

The columns of $U$ and $V$ define the donor and acceptor NTOs, respectively,
with the corresponding NTO pair weights given by the squared singular values
$\sigma_k^2$.

This procedure provides real-valued NTOs that retain information about the
SOC-induced mixing of the reference states and can be stored in `.gbw` files
for visualization.

The real projection constitutes a visualization approximation. Although the
singular values of the full complex transition density are invariant under
phase rotation, those obtained from its real projection are not necessarily
identical. In general, residual imaginary components remain after phase
optimization.

**Relativistic Natural Difference Orbitals (NDOs)**

For the NDO analysis, the difference between the two relativistic state
densities is constructed:

$$
\Delta P = d^{PP} - d^{QQ},
$$

where $P$ and $Q$ denote the final and initial SOC states, respectively.

Unlike transition densities, state and difference densities are Hermitian
and invariant under global phase rotations of the underlying SOC states.
Consequently, no global phase optimization of the difference density is
required.

In a real spatial orbital basis, the real symmetric component of the
difference density describes the scalar charge-density redistribution.
Real-valued NDOs are therefore obtained by diagonalizing this component:

$$
\operatorname{Re}(\Delta P) = W\Lambda W^{\mathrm T}.
$$

The columns of $W$ represent the NDOs, while the corresponding eigenvalues
$\lambda_i$ characterize the redistribution of electron density:

- $\lambda_i > 0$: attachment (acceptor NDOs).
- $\lambda_i < 0$: detachment (donor NDOs).
- $\lambda_i \approx 0$: negligible change in orbital occupation.

Reversing the subtraction order interchanges the donor and acceptor
assignments.

As in the case of relativistic NTOs, the real-projected procedure provides
real-valued orbitals that can be stored in `.gbw` files and readily visualized.
The eigenvalues of the real-projected difference density are not necessarily
identical to those obtained by diagonalizing the full complex Hermitian
difference density.

**Generation and visualization of relativistic NTOs and NDOs**

Once the corresponding QDPT state and transition AO densities are available
in the density container, the same algebraic operations in `orca_plot` can
be used as for the non-relativistic case.

```orca
orca_plot jobname.gbw -i
```

Choose option `9` in the main menu to list the available densities. Depending
on the electronic structure method and the QDPT treatment, the density labels
can contain, for example:

- `Tdens-CASQDSOC`
- `Tdens-CASPTQDSOC`
- `Tdens-ROCISQDSOC`
- `Tdens-LFTQDSOC`

The actual density names should be selected from the density container of
the corresponding calculation. In particular, the indices of the desired
SOC states should be used rather than those of the original spin-free roots.

From the main `orca_plot` menu, choose option `10` to access the available
algebraic operations:

```orca
-----------------------------------------------------------------------
Available Algebraic Operations:
-----------------------------------------------------------------------
       1 - Pair Densities Addition
       2 - Pair Densities Subtraction
       3 - Pair Densities Multiplication
       4 - Pair Densities Division
       5 - Density Normalization
       6 - Make Natural Orbitals - Not Available
       7 - Make Natural Transition Orbitals
       8 - Make Natural Difference Orbitals
       9 - Leave Section - Return to Main Menu
```

For the generation of relativistic NTOs, select option `7` and provide the
AO transition density corresponding to the desired pair of SOC states.
The complex transition density is phase-optimized, projected onto its real
component and subjected to a real SVD.

For the generation of relativistic NDOs, select option `8` and provide the
two corresponding AO state densities obtained from the same QDPT treatment.
The difference density is constructed, and its real symmetric component
is diagonalized.

As in the non-relativistic case, the resulting donor and acceptor NTOs
and NDOs are stored in `.gbw` files and can be subsequently plotted as cube
files using `orca_plot`.

The generation of NTOs and NDOs from relativistic densities thus follows
the same workflow as in the non-relativistic case, allowing the chemical
interpretation of electronic transitions and electron-density redistribution
between spin-orbit-coupled states.

NOTE: It is both beneficial and more accurate to always process complete
AO-basis state and transition densities. In particular, it is neither
possible nor correct to process reduced MO-basis densities for this
analysis. This applies to both non-relativistic and relativistic cases.


(sec:utilities.plot.ESP)=
### Perform Electrostatic Potential Plots

Starting with ORCA 6.1, the electrostatic potential (ESP) can be generated in `orca_plot` for any state density available in the density container.

After performing an electronic structure calculation (e.g., using [input](sec:utilities.plot.inpscfplot), proceed as follows in `orca_plot`:

First, choose `1 - Enter type of plot`, then select `43 - Electrostatic potential`.

```orca
    41 -   ROCIS QDPT unrelaxed transition AO density ......  (Tdens-ROCISQDSOC )  - NOT AVAILABLE
    42 -   LFT QDPT unrelaxed transition AO density   ......  (Tdens-LFTQDSOC   )  - NOT AVAILABLE
-----------------------------------------------------------------------
    43 -   Electrostatic Potential   
```

You will be prompted to specify the name of the state density for which the electrostatic potential is to be computed.

```orca
Enter Type: 43

---------------------
List of density names
---------------------

Index:                                                   Name of Density
------------------------------------------------------------------------
    0:                                                 pyridine_scf.scfp


Enter Name for an STATE Density: pyridine_scf.scfp
```

Finally, select option `11 - Generate the plot` to compute the electrostatic potential and generate the file `pyridine_scf.scfp.esp.cube`.

The resulting `.cube` file contains the electrostatic potential data and may be visualized directly or used to color a density plot within any compatible graphical user interface tool.


(fig:Pyridine_ElDensESP)=
```{figure} ../../images/orca_plot_pyridine_ElDens_ESPcolour.*

Pyridine SCF Electron Density using ESP coloring
```

(sec:utilities.plot.tips)=
### Additional TIPS regarding Density Plots

1) As an alternative to menu option `9`, one can directly check which densities are
available  in the calculation directory by reading out the list of all densities 
contained in the `.densities` file:

```orca
orca_plot mymol.densities
```

2) `orca_plot` can also be run in parallel mode for computationally expensive plots:

```orca
mpirun -np 4 /orca_path/orca_plot_mpi MyGBWFile.gbw -i MyGBWFile
```

3) It is possible to use `orca_plot` to create difference densities between
the ground and excited states from CIS or TD-DFT calculations directly 
from the .cis calculation information. This is implemented as an extra
interactive menu point that is (hopefully) self-explanatory.
Starting from ORCA 6 one can use the `Algebraic Operations`
utility menu to carry out these operations directly from the generated State 
and Transition Densities.

3) It is also possible to use `orca_plot` to create difference densities between
the ground and excited states from CIS or TD-DFT calculations using the `.cis` file. 
This functionality is implemented as an additional interactive menu option, which is
(hopefully) self-explanatory. Starting from ORCA 6, these densities can also be obtained through
the `Algebraic Operations` menu, processing directly the generated state and transition densities.

(sec:utilities.plot.inputfile)=
### Running orca_plot via input file

As an alternative to the interactive menu, it is possible to run `orca_plot` by
providing it with an input file specifying the desired plot. The program should then
be called as

```orca
orca_plot my_gbw_name.gbw my_inputfile_name.inp
```

The input file of `orca_plot` has a fixed syntax structure. An example of a valid input file,
which requests plotting the first alpha molecular orbital, is given below:

```orca
1                 # plot type (1=MO)
7                 # plot format (7=Gaussian cube)
0 0               # orbital (n. 0) operator (n. 0=alpha)
0                 # to which state does density belong
-                 # input file
testorcaplot.cube # output file
10                # number of contours
0                 # contour mode linear or not
0                 # draw a molecular skeleton?
0                 # draw atoms as spheres?
0                 # use color?
100 100 100       # dim1, dim2, dim3: resolution in each dimension
-10.0 10.0        # minX, maxX: grid extents in Bohr
-10.0 10.0        # minY, maxY: grid extents in Bohr
-10.0 10.0        # minZ, maxZ: grid extents in Bohr
0 1 2             # at1, at2, at3: orientation defining atoms
1.0 0.0 0.0       # v1: orientation defining vectors
0.0 1.0 0.0       # v2: orientation defining vectors
0.0 0.0 1.0       # v3: orientation defining vectors
```

An advantage of this approach may be that it is possible to freely change the extents of the
cube for volumetric data (`minX`, `maxX`... parameters). The available plot types and formats
match those which can be specified in interactive mode. More information on options for the 
contour and volumetric plots can be found in the documentation of the `%plots` block in Section
{ref}`sec:utilities.plots`.

(sec:utilities.2mkl)=
## orca_2mkl: Old Molekel as well as Molden inputs

The `orca_2mkl` utility converts `.gbw` files into `.mkl` ASCII files.
The `.mkl` file contains essentially the same information as the `.gbw` file,
excluding ORCA-specific internal flags. The ASCII format makes it suitable 
for external use-for example, it can be read by Molekel for visualization 
or accessed by custom post-processing scripts. As such, `.mkl` files 
provide a convenient starting point for developing interfaces with third-party tools.
`orca_2mkl` can be simply invoked as:

```orca
orca_2mkl BaseName 
      (will produce BaseName.mkl from BaseName.gbw)
orca_2mkl BaseName -molden
      (writes a file in molden format)
orca_2mkl BaseName -mkl
      (writes a file in MKL format)
```

Any gbw-like file, containing such as QRO, UNO, UCO, etc. orbitals, can be converted to
the mkl and Molden formats using `orca_2mkl`:

```orca
orca_2mkl gbw_type_file.extension mkl_file.extension -mkl -anyorbs 
# or
orca_2mkl gbw_type_file.extension molden_file.extension -molden -anyorbs
```

`orca_2mkl` can also be run in reverse to generate `.gbw` type files from 
`.mkl` files: 

```orca
orca_2mkl BaseName -gbw
      (will produce BaseName.gbw out of BaseName.mkl)
```

This functionality allows users to import molecular orbitals from external
sources into ORCA. Although this feature is rarely used and offers limited
capabilities, it is included here for users who wish to experiment. An
example of this usage is demonstrated in the CASSCF tutorial accompanying
the ORCA manual.

Finally, some third-party tools are available for converting the
wavefunction files of other quantum chemistry programs from and to the
MKL format, e.g. MOKIT (https://gitlab.com/jxzou/mokit). Combined with
`orca_2mkl`, this provides a convenient way to use ORCA-generated molecular
orbitals in other programs, or the other way around. One example application
would be to use ORCA's TRAH method to converge a difficult SCF problem, and
pass the converged orbitals to another program that does not have the TRAH
converger. Another example is to read in the orbitals of a difficult system
from another program, and compute its high-level single point energy using
ORCA using a functional or method that is not supported by the other program,
without having to converge the wavefunction from the PModel guess. Finally,
MOKIT can convert the MKL format to the PySCF format, which allows one to
manipulate ORCA molecular orbitals in a Python environment.

(sec:utilities.2aim)=
## orca_2aim

This utility program reads a `.gbw` file and creates a `.wfn` and `.wfx`
file that can be used for topological analysis of the electron density
by other programs. This works for open-shell and closed-shell wave
functions. It can be invoked by including `! AIM` in the simple
input line of the ORCA input file, or typing in the terminal as follows:

```orca
orca_2aim BaseName 
      (will produce BaseName.wfn and BaseName.wfx from BaseName.gbw)
```

(sec:utilities.vpot)=
## orca_vpot

This `orca_vpot` program calculates the electrostatic potential at a given set of
user defined points. It can be used with either an input file or in
interactive mode. It needs four arguments:

```orca
orca_vpot  MyJob.gbw  MyJob.scfp  MyJob.vpot.xyz  MyJob.vpot.out
```

*First*: The `gbw` file containing the correct geometry and basis set

*Second*: The desired density matrix in this basis (perhaps use the
`KeepDens` keyword)

*Third*: an ASCII file with the target positions in AU, e.g.

```
6                 (number_of_points)
  5.0 0.0  0.0    (XYZ coordinates)
 -5.0 0.0  0.0
  0.0 5.0  0.0
  0.0-5.0  0.0
  0.0 0.0  5.0
  0.0 0.0 -5.0
```

*Fourth*: The target file which will then contain the electrostatic
potential, e.g.

```
6                 (number of points)
 VX1  VY1  VZ1    (potential for first point)
 VX2  VY2  VZ2    (potential for second point)
  etc.
```

It is straightforward to read this file and use the potential for intended purpose.

`orca_vpot` can be called in parallel mode as follows:

```
mpirun -np 4 /full_path/orca_vpot_mpi MyJob.gbw MyJob.scfp MyJob.pot.xyz MyJob.pot.out
```

It can be used to check available densities in MyJob.densities as:

```
orca_vpot  MyJob.densities
```

If the base names of the `.gbw` and `.densities` files do not match, 
the base name of the `.densities` file must be passed as the fifth argument:

```
orca_vpot  MyJob.gbw  OtherJob.scfp  MyJob.pot.xyz  MyJob.pot.out  OtherJob
```

A call to `orca_vpot` without any arguments will display a help message.

(sec:utilities.euler)=
## orca_euler

The `orca_euler` utility program calculates the relative orientation
between calculated hyperfine coupling (HFC) or nuclear quadrupole coupling
(NQC) tensors and a reference tensor,, typically the g-tensor or the D-tensor.
The `orca_euler` program is invoked automatically at the end of an ORCA job
if both the HFC/NQC and g-/D-tensor are calculated within the same run.
Alternatively, it can be executed as a standalone program, provided that 
the .property.txt file from a previous NQC/HFC- and D- or g-tensor calculation
is available.

The orientation between tensors is expressed as a 3x3 rotation matrix R,
parameterized by the three Euler angles:$\alpha$, $\beta$ and $\gamma$. 
These angles define the relative orientation of tensor A with respect to tensor B 
through three successive rotations around different axes to align A with B, 
i.e., in the commonly used z-y-z convention:

-   **Rotate A$_{xyz}$ counterclockwise around its $z$ axis by $\alpha$
    to obtain A$_{x'y'z'}$.**

-   **Rotate A$_{x'y'z'}$ counterclockwise around its $y'$ axis by
    $\beta$ to obtain A$_{x''y''z''}$.**

-   **Rotate A$_{x''y''z''}$ counterclockwise around its $z''$ axis by
    $\gamma$ to align it with B.**

The options of the `orca_euler` program are as follows:

```orca
orca_euler prop-file options

  file    = basename of an ORCA .property.txt file

  options  
   -refg/-refD:         Reference tensor (g-tensor or D-tensor, default is -refg)
   -conv zyz/-conv zxz: Euler rotation convention (default is zyz)
   -order:              Ordering of the reference tensor (x, y, z) with respect to 
                        ORCA output (min, mid, max)
   -plotA:              plot the HFC-tensors
   -plotQ:              plot the NQC-tensors
   -detail:             print detailed information
```

NOTE:

-   By default the D-tensor is used as reference tensor only if $S$
    \>$\frac{1}{2}$ and if D\>0.3 cm$^{-1}$. In all other cases, the
    g-tensor is used as reference tensor. The user can manually select
    the reference tensor (if available in the `.property.txt` file) by 
	using --`refg` or --`refD`.

-   By default, the Euler rotation is performed using the z-y-z convention.
    The z-x-z convention can be selected manually by using the option --`conv zxz`.

-   By default, the axes of the g- or D-tensor are assigned based on
    the magnitude of their components: g$_{\text{min} }\to  g_{x}$,
    g$_{\text{mid} }\to g_{y}$, g$_{\text{max} }\to  g_{z}$ (similarly
    for D). This ordering can be modified manually when running the
    standalone program, using the --`order` option as shown below:

|                |                                          |
|---------------:|:-----------------------------------------|
|  -order 3 2 1: | min $\to$ z                              |
|                | mid $\to$ y                              |
|                | max $\to$ x                              |
| -order 1 -2 3: | min $\to$ x                              |
|                | mid $\to$ y (flipped in the orientation) |
|                | max $\to$ z                              |

-   Files in `.xyz` format can be generated to plot nuclear hyperfine
	and quadrupole coupling tensors using the `orca_euler` program 
	with the option --`plotA` or --`plotQ`. For example, the HFC tensor
	of atom 3 (counting starts at zero) is saved as `prop-file.3.A.xyz`, 
	and the corresponding NQC tensor as `prop-file.3.Q.xyz`. These xyz files 
	include four fictitious atoms (He, Ne, Ar, Kr), where the directions of 
	the tensor axes are defined as vectors: x-axis from He to Ne; 
	y-axis from He to Ar; and z-axis from He to Kr.

-   To print the actual definition of the rotation matrix and further
    information on the relative orientation, use the --`detail` option.

(sec:utilities.exportbasis)=
## orca_exportbasis

The `orca_exportbasis` utility program prints out the basis sets used
by ORCA. It requires the name of the basis set as specified in the ORCA
input line. Optional arguments include an ECP basis set, a list of specific
atoms, and the name of an output file. The output is written in ASCII format,
which can be viewed and manually edited. Users can choose to export the basis
sets in either `ORCA` format, which can be copied directly into the input file,
or in `GAMESS-US` format, which can be used via the %basis block as externally
specified basis.

**NOTE:** Basis set names containing special characters may require a pair
of quotation marks (" or ') to be correctly recognized.

The usage and options of `orca_exportbasis` are as follows:

```
USAGE: orca_exportbasis keywords options

       -b, --basis  : name of basis set                                                        
                      def2-svp                                                                 
                      'def2-tzvp(-f)' - string to be passed with literals                       

EXAMPLE: orca_exportbasis -b svp
```

```
Additional Options:

       -e, --ecp    : ecp basis                                                                
                      sdd                                                                      
                      default        - ECP-part of basis (if present)                          

       -f, --format : output format                                                            
                      ORCA           - to be read via %basis NewGTO                           
                      GAMESS-US      - to be read as %basis GTOName 'mybasis.bas'             
                      default        - ORCA                                       
       -a, --atoms  : list of elements                                                         
                      Cu             - single element                                          
                      Ga Ge As Se    - list of elements separated by blanks                    
                      default        - whole periodic table is printed                         

       -o, --outfile: name of outputfile                                                       
                      mybasis.bas                                                              
                      default        - derived name                                            

EXAMPLE: orca_exportbasis -b svp -e sdd -a Ag -f GAMESS-US -o mybasis.bas
```

The output file stored in `GAMESS-US` format can be called in the %basis block
of the next ORCA calculation - see {ref}`sec:essentials.basisset.file`.

```orca
%basis
GTOName      "mybasis.bas"
GTOAuxJName  "myauxjbasis.bas"
GTOAuxJKName "myauxjkbasis.bas"
GTOAuxCName  "myauxjcbasis.bas"
end
```

(sec:utilities.eca)=
## orca_eca

The `orca_eca` utility program uses the calculated exchange coupling
constants to compute relative energies of all possible spin states
by diagonalizing the spin Hamiltonian. The absolute and relative
energies of the resulting spin states are printed in the `*.en` and
`*.en0` files, respectively. In addition, the on-site spin expectation
values are written to a `*.sp` file. The following example calculates
the spin ladder for a system with exchange coupling constant of 
-152.48 cm\*\*-1 between Mn(III) and Mn(IV).

```orca
%sim
ms_bs 0.5 # Arbitrary spin state 
end

# specification of spin centers
$spins 2 
1 2.0  # Spin on first manganese
2 1.5  # Spin on second manganese

# Exchange coupling constant (H = -2J S1 S2)
$ecc 1
1 -152.48
    
$aiso_bs 2 # A false segment just to print the *.sp file
1 0.00
2 0.00
```

(sec:utilities.pnmr)=
## orca_pnmr

The `orca_pnmr` program calculates the paramagnetic contribution to the NMR
shielding tensor using the EPR $g$, $A$, and $D$ tensors (see Section
{ref}`sec:spectroscopyproperties.pnmr` for theoretical background). It is a
standalone program that can be executed from the command line after the main
ORCA calculation has finished. Alternatively, it can read user-provided
$g$/$A$/$D$ tensors from an input file using the option `-i`. Note that 
`orca_pnmr` expects $g$ and $A$ tensors to follow the conventions described
in Section {ref}`sec:spectroscopyproperties.properties.eprnmrconv`.

The usage and options of `orca_pnmr` are as follows:

```orca
USAGE:    orca_pnmr BaseName [-i] [-v]

OPTIONS:  -i  : read from the input file "BaseName.pnmr.inp"
          -v  : print more output (Z matrices)
```

When run without any options, `orca_pnmr` attempts to extract the $g$,
$D$, and $A$ tensors from the file `BaseName.property.txt` and compute
the paramagnetic shieldings at 298 K. This functionality only works
if the tensors were computed using the EPRNMR module. A more flexible
and controlled approach is to manually edit the `BaseName.pnmr.inp`
(see below for its content) and then run `orca_pnmr` with the option --`i`.

```orca
3    # Spin multiplicity (2S+1)
298  # Temperature range minimum [K]
300  # Temperature range maximum [K]
1    # Temperature step [K]
1    # Have g-tensor? 0 or 1
  2.004689   0.000000  -0.000000 # Cartesian g-tensor
  0.000000   2.004689   0.000000 # (if available)
  0.000000   0.000000   2.002123
1    # Have D-tensor? 0 or 1
 -0.514341  -0.000000  -0.000000 # Cartesian D-tensor [cm-1]
 -0.000000  -0.514341  -0.000000 # (if available)
 -0.000000  -0.000000   1.028682
2    # Number of A-tensors
0O   # First nucleus (index,element)
-72.358765                       # Prefactor [MHz]
-78.989514   0.000000  -0.000000 # Cartesian A-tensor [MHz]
  0.000000 -78.989514  -0.000000
 -0.000000  -0.000000  53.478581
1O   # Next nucleus (index,element)
-72.358765                       # Prefactor [MHz]
-78.989516   0.000000  -0.000000 # Cartesian A-tensor [MHz]
  0.000000 -78.989516  -0.000000
 -0.000000  -0.000000  53.478580
# ... Further nuclei
```

-   The $D$ and $g$ tensors are optional. If they are not provided, `orca_pnmr` 
    assumes an isotropic free-electron $g$ value and sets $D = 0$.

-   The $A$ tensors are required. If no $A$ tensor is provided for a given nucleus,
	the paramagnetic NMR shielding cannot be computed for that nucleus.

(sec:utilities.lft)=
## orca_lft

Starting from ORCA 5.0, ORCA features a standalone multiplet program
called `orca_lft`.

-   `orca_lft` is dedicated to experimental spectroscopists.

-   It is able to run an arbitrary number of spectra simulations with
    emphasis on X-ray spectroscopies.

In this section we briefly review the main functionalities of `orca_lft`.
For a more detail description and examples discussion, please refer to
the `orca_lft` tutorial.

1.  The goal is to be able to compute various spectroscopic properties
    of a given LFT center (ion) if one can manually pass the information
    of 1 and 2 electron integrals in the form of e.g the diagonal
    elements of the LFT matrix (LFT orbital energies) and the
    Slater-Condon parameters of a given LFT problem.

2.  This will allow the experimental spectroscopist to perform a massive
    amount of spectra simulations during the actual running experiments

Any LFT problem can be parametrized in terms 1-electron $H_{LF}$ matrix
elements and the Slater-Condon 2-electron integrals F0, F2, F4, (or the
Racah parameters A, B, C, of the d-shell). (Figure:
{numref}`fig:LFT_Integrals`)

(fig:LFT_Integrals)=
```{figure} ../../images/LFT_Integrals.*

Definition of an LFT problem in terms of 1-electron energies and
Slater Condon parameters (SCPs)

```

In practice we need to know:

1.  the Slater Condon parameters of a given LFT problem

2.  the $H_{LF}$ matrix elements or the relation of them (ligand field
    splitting, 10Dq, AOM model)

The design workflow of orca_lft is the following:

-   Solve the General CI problem on a User-specified LFT problem: Type
    of Ion, Number of Electrons, Involved Shells, Involved
    Multiplicities

-   Compute All possible Non Relativistic States/Multiplicity

-   Compute the Transition Densities on the CSFs basis

-   Compute the Needed transition Moments in the given LFT basis (i.e.
    2p3d)

-   Compute various properties with emphasis to X-ray spectroscopy (ABS,
    XAS, XES, RIXS) at the Non Relativistic Limit

-   Compute the respective Relativistically corrected States on the
    Quasi Degenerate Perturbation Theory basis

-   Provide access to various relativistically corrected properties (ABS,
    XAS, XES, RIXS, MCD, XMCD, GTensors, Dtensors, Hyperfine Couplings,
    Electric Field Gradients)

`orca_lft` requires its own input. By simply executing it from the
terminal

```orca
orca_lft
```

one gets printings for the usage:

```
********************************************************************
Simulate or Fit Spectra
********************************************************************

====================================================================
Usage: orca_lft BaseName.lft.inp [options]
====================================================================

--------------------------------------------------------------------
[Options]:
--------------------------------------------------------------------
-sim                       Simulate Spectra
-fit                       Fit Spectra (This is not yet availiable!)
--------------------------------------------------------------------

********************************************************************
Generate Initial Input
********************************************************************

====================================================================
Usage: orca_lft BaseName [options]
====================================================================
```

various Run Options:

```
------------------------------------------------------------------------------------------------------------
[Options]:
------------------------------------------------------------------------------------------------------------
-p_case                       Requests  p-shell case
-d_case                       Requests  d-shell case
-f_case                       Requests  f-shell case
-sp_case                      Requests sp-shell case
-ps_case                      Requests sp-shell case
-sd_case                      Requests sd-shell case
-ds_case                      Requests ds-shell case
-sf_case                      Requests sf-shell case
-fs_case                      Requests fs-shell case
-pd_case                      Requests pd-shell case
-dp_case                      Requests dp-shell case
-pf_case                      Requests pf-shell case
-fp_case                      Requests fp-shell case
-df_case                      Requests pf-shell case
-fd_case                      Requests fp-shell case
-spd_case                     Requests spd-shell case
-spf_case                     Requests spf-shell case
-sdf_case                     Requests sdf-shell case
-pdf_case                     Requests pdf-shell case
-soc                          Requests Input with SOC Constants
-atnoN                        Sets Atomic Number N
------------------------------------------------------------------------------------------------------------
-Special Cases for known Elements. LFT Parameters are filled from an internal AILFT NEVPT2 database

--------------------------------------Supported Oxidation States--------------------------------------------
Presently Default Oxidation States are supported except for Fe:
Main Elements                 -> O
TM Elements (Fe(26))          -> I,II,III
TM Elements (All other)       -> II
Lanthanide/Actinide Elements  -> III
--------------------------------------------Valence Cases---------------------------------------------------
-atnoN  -2s2p_case            Requests 2s2p-shell case for element with atomic number N (4-9)  
-atnoN  -3s3p_case            Requests 3s3p-shell case for element with atomic number N (12-18)
-atnoN  -4s4p_case            Requests 4s4p-shell case for element with atomic number N (20,31-36)
-atnoN  -4s4p_case            Requests 5s5p-shell case for element with atomic number N (38,49-54)
-atnoN  -3d4s_case            Requests 3d4s-shell case for element with atomic number N (22-29)
-atnoN  -4d5s_case            Requests 4d5s-shell case for element with atomic number N (40-47)
-atnoN  -5d6s_case            Requests 4d6s-shell case for element with atomic number N (72-79)
-atnoN  -4f5d_case            Requests 4d5d-shell case for element with atomic number N (59-70)
-atnoN  -5f6d_case            Requests 5d6d-shell case for element with atomic number N (91-102)
-----------------------------------------Core-Valence Cases------------------------------------------------
-atnoN  -1s3d_case            Requests 1s3d-shell case for element with atomic number N (22-29)
-atnoN  -2p3d_case            Requests 2p3d-shell case for element with atomic number N (22-29)
-atnoN  -3p3d_case            Requests 3p3d-shell case for element with atomic number N (22-29)
--------------------------------------Core-Valence XES Cases------------------------------------------------
-atnoN  -1s2p3d_case          Requests 1s2p3d-shell case for element with atomic number N (22-29)
-atnoN  -1s3p3d_case          Requests 1s3p3d-shell case for element with atomic number N (22-29)
------------------------------------------------------------------------------------------------------------
```

and various Spectra Simulation Options:

```
************************************************************************************************************
Spectra Simulation Options for the BaseName.lft.inp:
************************************************************************************************************

------------------------------------------------------------------------------------------------------------
TIP: Switch ON a Property calculation as DoProperty true:
------------------------------------------------------------------------------------------------------------

------------------------------------------------------------------------------------------------------------
General Input Parameters:
------------------------------------------------------------------------------------------------------------
NEl                           Sets the number of electrons
Shell_PQN                     Sets the principle quantum number per type of shells (s,p,d,f)
LFTCase                       !!!ALTERNATIVE TO Shell_PQN!!! Sets the given LFT problem (2p3d, 1s3p3d, ...)
----------------------------------------------------------------------------------------------------------- 
LFTCase WILL replace Shell_PQN                                                
----------------------------------------------------------------------------------------------------------- 
(e.g. Shell_PQN = 0,2,3,0 for a 2p3d calculation)
Mult                          Sets the Multiplicity/Multiplicities
NRoots                        Sets the number of Roots/Multiplicity
TMultiplets (0.01)            Threshold for the Multiplets grouping in eV
DoeV                          All values in eV. This is default. If set false the cm-1 unit is used throughout
DoRAS                         Requests a RASCI calculation
RAS(nel: m1 h/ m2 / m3 p)     Computes the X-Ray Emission Spectra

RAS-reference with nel electrons
m1= number orbitals in RAS-1
h = max. number of holes in RAS-1
m2= number of orbitals in RAS-2 (any number of electrons or holes)
m3= number of orbitals in RAS-3
p = max. number of particles in RAS-3

DoElastic                     Computes in addition the Elastic Scattering terms in RIXS/RIXSSOC calculations
------------------------------------------------------------------------------------------------------------
Non Relativistic Spectroscopic Properties:
------------------------------------------------------------------------------------------------------------
DoABS/DoXAS                   Computes the Absorption like Spectra
DoCD                          Computes the CD Spectra
DoXES                         Computes the X-Ray Emission Spectra
DoRIXS                        Computes the RIXS Spectra
DoQuadrupole                  Computes the ABS,XAS,RIXS Spectra beyond dipole approximation
------------------------------------------------------------------------------------------------------------
Relativistically Corrected Spectroscopic Properties:
------------------------------------------------------------------------------------------------------------
DoSOC                         Requests the Spin Orbit Coupling Calculations
Note that this turned on automatically if zeta SOC
constant are provided
------------------------------------------------------------------------------------------------------------
DoABS/DoXAS                   Computes the SOC Corrected Absorption like Spectra
DoCD                          Computes the SOC Corrected CD Spectra
DoMCD/DoXMCD                  Computes the SOC Corrected MCD/XMCD Spectra
DoXESSOC:                     Computes the SOC Corrected XES Spectra
DoRIXSSOC:                    Computes the SOC Corrected RIXS Spectra
DoQuadrupole                  Computes the SOC Corrected ABS,XAS, XES RIXS Spectra beyond dipole approximation
------------------------------------------------------------------------------------------------------------
Magnetic Properties:
------------------------------------------------------------------------------------------------------------
DoMagnetization               Computes the Magnetization
DoSusceptibility              Computes the Susceptibilities
DoGTensor                     Computes the g-Tensors/Matrices
DoDTensor                     Computes the Zero-Field Splittings
DoATensor                     Computes the Hyperfine Tensors
DoEFGTensor                   Computes the Electric Field Gradient Tensors
(also Moesbauer Parameters in the presence of Fe centers)
------------------------------------------------------------------------------------------------------------
Variable Parameters (if they are not given, default values are used)
------------------------------------------------------------------------------------------------------------
Temperature(300)              Temperature to be used in the SOC calculations
MagneticField(0)              Magnetic Field (in Gauss)
NPointsPsi(10)                Solid Angle Integration points Psi for MCD and XMCD
NPointsPhi(10)                Solid Angle Integration points Phi for MCD and XMCD
NPointsTheta(10)              Solid Angle Integration points Theta for MCD and XMCD
------------------------------------------------------------------------------------------------------------
Variable Parameters needed for Magnetization and Susceptibility calculations
------------------------------------------------------------------------------------------------------------
LebedevIntegrationPoints(26)  Number for Integration points for Lebedev)
LebedevPrec(5)                Precision of the grid for different field directions
(meaningful values range from 1 (smallest) to 10 (largest)
nPointsFStep (5)              Number of steps for numerical differentiation
(def: 5, meaningful values are 3, 5 7 and 9)
MAGTemperatureMIN(4.0)        Minimum Temperature (K) for Magnetization
MAGTemperatureMAX(4.0)        Maximum Temperature (K) for Magnetization
MAGTemperatureNPoints(1)      Number of Temperature points for Magnetization
MAGFieldStep(100.0)           Size of Field step for numerical differentiation (def: 100 Gauss)
MAGFieldMin(0.0)              Minimum Field (Gauss) for Magnetization
MAGFieldMax(70000.0)          Minimum Field (Gauss) for Magnetization
MAGNPoints(15)                Number of Field points for Magnetization
SUSTempMin(1)                 Minimum Temperature (K) for Susceptibility
SUSTempMxn(300.0)             Maximum Temperature (K) for Susceptibility
SUSNPoints(300)               Number of Temperature points for Susceptibility
SUSStatFieldMIN(0.0)          Minimum Static Field (Gauss) for Susceptibility
SUSStatFieldMAX(1)            Maximum Static field (Gauss) for Susceptibility
SUSStatFieldNPoints(1)        Number of Static Fields for Susceptibility
------------------------------------------------------------------------------------------------------------
```

`orca_lft` can run standalone by processing an input file (`Basename.lft.inp`) with orca_lft

```orca
orca_lft BaseName.lft.inp -sim
```

Alternatively, one can call the main orca program like

```orca
orca BaseName.lft.inp
```

The different benefits of the two runs are provided in the `orca_lft` tutorial

`orca_lft` can also be used to automatically generate initial proper input
files. For example, an initial bare input file `basename.lft_pd.inp` can be
generated by running

```orca
orca_lft BaseName -pd_case
```

```
-----------------------------------------------------------------
Initial Input: BaseName.lft_pd.inp for Orca_LFT has been generated: 
-----------------------------------------------------------------
```

The generated example input must be filled in with the required LFT
parameters and the desired spectroscopic properties, after which
the simulation can be started-just like in any standard multiplet
program.

```orca
%lft


#-----Parameters------
NEl= 0
Shell_PQN= 0, 2, 3, 0
Mult= 0
NRoots= -1
#--------------------


#---Slater-Condon Parameters---
#---All Values in eV---
PARAMETERS
F0pp =  0.00
F2pp =  0.00
F0dd =  0.00
F2dd =  0.00
F4dd =  0.00
F0pd =  0.00
F2pd =  0.00
G1pd =  0.00
G3pd =  0.00
end
#--------------------


#---Diagonal LFT-Matrix Elelemnts---
#---All Values in eV---
FUNCTIONS
0   0 " 0.00"
1   1 " 0.00"
2   2 " 0.00"
3   3 " 0.00"
4   4 " 0.00"
5   5 " 0.00"
6   6 " 0.00"
7   7 " 0.00"
end
#--------------------


#---SPECTRA/PROPERTIES---
DoABS true
#---------
end


*xyz 0 0
Atom 0.00 0.00 0.00
*
```

Special initial inputs based on an internal NEVPT2 database can also be
generated. For the 2p3d LFT case of Ni(II), this can be done as follows:

```orca
orca_lft BaseName -atno28 -2p3d_case
```

```
------------------------------------------------------------------------------
Creating input for Atom Ni(II) ...
------------------------------------------------------------------------------

-----------------------------------------------------------------
Initial Input: BaseName.lft_pd.inp for Orca_LFT has been generated: 
-----------------------------------------------------------------
```

The generated `BaseName.lft_pd.inp` file includes pre-filled LFT parameters from an internal NEVPT2 database,
based on precomputed CASCI/NEVPT2 AILFT values. The resulting input-ready to run for $Ni^{II}$-is as follows:

```orca
%lft


#-----Parameters------
NEl= 14
LFTCase 2p3d
Mult= 3, 1
NRoots= 25, 30
#--------------------


#---Slater-Condon Parameters---
#---All Values in eV---
PARAMETERS
F0pp =  85.88
F2pp =  54.77
F0dd =  23.31
F2dd =  13.89
F4dd =  9.14
F0pd =  33.03
F2pd =  7.76
G1pd =  6.42
G3pd =  2.11
end
#--------------------


#---Diagonal LFT-Matrix Elelemnts---
#---All Values in eV---
FUNCTIONS
0   0 " 0.00"
1   1 " 0.00"
2   2 " 0.00"
3   3 "1138.35"
4   4 "1138.35"
5   5 "1138.35"
6   6 "1138.35"
7   7 "1138.35"
end
#--------------------


#---SPECTRA/PROPERTIES---
DoABS true
#---------
end


*xyz 2 3
Ni 0.00 0.00 0.00
*
```

Alternatively, as discussed in the Ab initio Ligand Field Theory section
({ref}`sec:modelchemistries.casscf.AbInitioLFT`), one may actually run a
2-shell AILFT calculation and produce the respective `.nevpt2.lft.inp`
file

```orca
!NoIter NEVPT2 def2-SVP def2-SVP/C


%method
frozencore fc_none
end

#--------------------
#Rotate Orbitals
#--------------------
%scf
rotate
{2,6,90}
{3,7,90}
{4,8,90}
end
end

#--------------------
#General Options
#--------------------
%casscf
nel 14
norb 8
mult 3,1
nroots 100,100

LFTCase 2p3d
rel
dosoc true
end
end


*xyz 2 3
Ni      0.0000000000      0.0000000000      0.0000000000
*
```

The structure of an `orca_lft` input is the following:

It contains:

-   The General Parameters Block where the LFT problem is defined
    
    ```orca
    -----Parameters------ 
    NEl= 14 
    LFTCase 2p3d 
    #Shells_PQN 0,2,3,0, Alternative definition using s,p,d,f main quantum numbers Mult= 3, 1
    NRoots= 25, 30 
    --------------------
    ```

-   The PARAMETERS Block where the SCPs and SOC constant parameters are
    defined
    
    ```orca
    ---Slater-Condon Parameters---
    ---All Values in eV--- 
    PARAMETERS
    F0pp = 85.88 
    F2pp = 54.77 
    F0dd = 23.31 
    F2dd = 13.89 
    F4dd = 9.14 
    F0pd = 33.03 
    F2pd = 7.76 
    G1pd = 6.42 
    G3pd = 2.11 
    end 
    --------------------
    ```

    ```orca
    ---SOC-CONSTANTS---
    ---All Values in eV--- 
    PARAMETERS 
    ZETA_P = 10.68
    ZETA_D = 0.08 
    end 
    --------------------
    ```

-   The FUNCTIONS Block where the LFT matrix is defined

    ```orca
    ---Diagonal LFT-Matrix Elelemnts---
    ---All Values in eV--- 
    FUNCTIONS
    0   0 " 0.00"
    1   1 " 0.00"
    2   2 " 0.00"
    3   3 "1138.35"
    4   4 "1138.35"
    5   5 "1138.35"
    6   6 "1138.35"
    7   7 "1138.35"
    end
    --------------------
    ```

-   The Properties Block where the desire simulation properties are
    specified

    ```orca
    ---SPECTRA/PROPERTIES--- 
    DoABS true 
    --------------------
    ```

-   The xyz Block where the ion, charge, multiplicity and coordinates
    (0. 0. 0.) are defined

    ```orca
    *xyz 2 3 Ni 0.0000000000 0.0000000000 0.0000000000
    ```


:::{note}
It should be emphasized the `orca_lft` through the FUNCTIONS and PARAMETERS
subblocks provides

-   Arbitrary parameterization of both the one-electron LFT matrix and the Slater-Condon parameters
-   Powerful parameter scan capabilities

which helps to performs any kind of simulation without any symmetry
restrictions. An example regarding the use of the FUNCTIONS and PARAMETERS
subblocks is provided below, while a detailed `orca_lft` tutorial with worked out examples
will be soon become available.
:::

Let us perform the $Ni^{2+}$ L-edge XAS spectrum simulation using the
following input:

```
%lft


  #-----Parameters------
  NEl= 14
  LFTCase 2p3d
  Mult= 3, 1
  NRoots= 25, 30
  #--------------------
  
  
  #---Slater-Condon Parameters---
  #---All Values in eV---
  PARAMETERS
    F0pp =  85.88
    F2pp =  54.77
    F0dd =  23.31
    F2dd =  13.89
    F4dd =  9.14
    F0pd =  33.03
    F2pd =  7.76
    G1pd =  6.42
    G3pd =  2.11
  end
  #--------------------
  
  
  #---Diagonal LFT-Matrix Elelemnts---
  #---All Values in eV---
  FUNCTIONS
    0   0 " 0.00"
    1   1 " 0.00"
    2   2 " 0.00"
    3   3 "1138.35"
    4   4 "1138.35"
    5   5 "1138.35"
    6   6 "1138.35"
    7   7 "1138.35"
  end
  #--------------------
  
  #---SOC-CONSTANTS---
  #---All Values in eV---
  PARAMETERS
    ZETA_P = 11.341 
    ZETA_D = 0.085 
  end   
  #--------------------
  
  #---SPECTRA/PROPERTIES---
  DoABS true
  Rel
    DoSOC true
  End
  #---------
end


*xyz 2 3
Ni 0.00 0.00 0.00
*
```

:::{note}
- From ORCA 6.1 orca_lft is properly connected with the QDPT driver 
- This implies that all QDPT properties {ref}`sec:spectroscopyproperties.qdpt_magnetic_properties` can be requested within the Rel block 
:::

In the first step, the LFT problem at hand is defined:

```
------------------------------------------------------------------------------
                      L I G A N D    F I E L D    T H E O R Y
------------------------------------------------------------------------------


==============================================================================
                      LFT PARAMETERS DEFINITION BLOCK
==============================================================================


Number of electrons        = 14
Multiplicities             = 3 1 
Roots                      = 25 30 
Shells included            = 0 2 3 0 


----------------------------------------------------------
Definition of the ligand field basis set:
----------------------------------------------------------
   0  = pz     
   1  = px     
   2  = py     
   3  = dz2    
   4  = dxz    
   5  = dyz    
   6  = dx2y2  
   7  = dxy    


----------------------------------------------------------
Definition of the static ligand field by the user:
There are 11 ligand field parameters

----------------------------------------------------------
  Nr.               Name       Initial Value
  -----------------------------------------
    1               F0PP          85.880000
    2               F2PP          54.770000
    3               F0DD          23.310000
    4               F2DD          13.890000
    5               F4DD           9.140000
    6               F0PD          33.030000
    7               F2PD           7.760000
    8               G1PD           6.420000
    9               G3PD           2.110000
   10             ZETA_P          11.341000
   11             ZETA_D           0.085000


----------------------------------------------------------
Definition of the ligand field functions by the user:
There are 8 ligand field functions

----------------------------------------------------------
  Nr.      H-element         value   function
  ----------------------------------------------
 1   H(0,0)      0.000000000   0.00
 2   H(1,1)      0.000000000   0.00
 3   H(2,2)      0.000000000   0.00
 4   H(3,3)   1138.350000000  1138.35
 5   H(4,4)   1138.350000000  1138.35
 6   H(5,5)   1138.350000000  1138.35
 7   H(6,6)   1138.350000000  1138.35
 8   H(7,7)   1138.350000000  1138.35
```

After that, the CI problem is defined:

```
=> Defining the CI spaces and setting up the CI             ... 
==============================================================================
                             CI SETUP AND SOLUTION BLOCK
==============================================================================


Making Checks...
  Multiplicty =   3, #(configurations) =     28 #(CSF's) =     28 #(Roots) = 25 
  NRoots<NCSFs Adjussting  ==> (CSF's) =     25
Setting up CI...
  Multiplicty =   3, #(configurations) =     28 #(CSF's) =     25 #(Roots) = 25 
=============================================================================
                             CI SETUP AND SOLUTION BLOCK
=============================================================================


Making Checks...
  Multiplicty =   1, #(configurations) =     36 #(CSF's) =     36 #(Roots) = 30 
  NRoots<NCSFs Adjussting  ==> (CSF's) =     30
Setting up CI...
  Multiplicty =   1, #(configurations) =     36 #(CSF's) =     30 #(Roots) = 30 
CI setup done

```

Then, the CI problem is solved:

```
-----------------------------
 LFT-CI TRANSITION ENERGIES
------------------------------

LOWEST ROOT (ROOT 0, MULT 3) =    460.113216547 Eh 12520.317 eV

STATE ROOT MULT  DE/a.u.     DE/eV    DE/cm**-1
   1:   1    3   0.000000     0.000      0.0
   2:   2    3   0.000000     0.000      0.0
   3:   3    3   0.000000     0.000      0.0
   4:   5    3   0.000000     0.000      0.0
   5:   4    3   0.000000     0.000      0.0
   6:   6    3   0.000000     0.000      0.0
   7:   0    1   0.086266     2.347  18933.2
   8:   1    1   0.086266     2.347  18933.2
   9:   2    1   0.086266     2.347  18933.2
  10:   3    1   0.086266     2.347  18933.2
  11:   4    1   0.086266     2.347  18933.2
  12:   7    3   0.099001     2.694  21728.2
  13:   8    3   0.099001     2.694  21728.2
  14:   9    3   0.099001     2.694  21728.2
  15:   5    1   0.132624     3.609  29107.7
  16:   6    1   0.132624     3.609  29107.7
  17:   7    1   0.132624     3.609  29107.7
  18:   8    1   0.132624     3.609  29107.7
  19:   9    1   0.132624     3.609  29107.7
  20:  10    1   0.132624     3.609  29107.7
  21:  12    1   0.132624     3.609  29107.7
  22:  11    1   0.132624     3.609  29107.7
  23:  13    1   0.132624     3.609  29107.7
  24:  14    1   0.331652     9.025  72789.3
  25:  15    1  29.897078   813.541 6561650.2
  26:  16    1  29.897078   813.541 6561650.2
  27:  17    1  29.897078   813.541 6561650.2
  28:  18    1  29.897078   813.541 6561650.2
  29:  19    1  29.897078   813.541 6561650.2
  30:  10    3  29.915627   814.046 6565721.2
  31:  11    3  29.915627   814.046 6565721.2
  32:  13    3  29.915627   814.046 6565721.2
  33:  12    3  29.915627   814.046 6565721.2
  34:  14    3  29.915627   814.046 6565721.2
  35:  15    3  29.915627   814.046 6565721.2
  36:  16    3  29.915627   814.046 6565721.2
  37:  17    3  29.978158   815.747 6579445.1
  38:  18    3  29.978158   815.747 6579445.1
  39:  19    3  29.978158   815.747 6579445.1
  40:  20    3  29.978158   815.747 6579445.1
  41:  21    3  29.978158   815.747 6579445.1
  42:  22    3  30.016020   816.777 6587754.9
  43:  23    3  30.016020   816.777 6587754.9
  44:  24    3  30.016020   816.777 6587754.9
  45:  20    1  30.087356   818.719 6603411.3
  46:  21    1  30.087356   818.719 6603411.3
  47:  22    1  30.087356   818.719 6603411.3
  48:  23    1  30.106270   819.233 6607562.6
  49:  24    1  30.106270   819.233 6607562.6
  50:  25    1  30.106270   819.233 6607562.6
  51:  26    1  30.106270   819.233 6607562.6
  52:  27    1  30.106270   819.233 6607562.6
  53:  29    1  30.106270   819.233 6607562.6
  54:  28    1  30.106270   819.233 6607562.6
```

accompanied by a multiplet analysis:

```
---------------------------------------------------
Atomic calculation : Multiplet analysis (LFT)
---------------------------------------------------
11 multiplets found (Threshold = 0.01 eV)
  0 3F | E =     0.000 eV | 2p(6)3d(8) 
  1 3P | E =     2.694 eV | 2p(6)3d(8) 
  2 3F | E =   814.046 eV | 2p(5)3d(9) 
  3 3D | E =   815.747 eV | 2p(5)3d(9) 
  4 3P | E =   816.777 eV | 2p(5)3d(9) 
  5 1D | E =     2.347 eV | 2p(6)3d(8) 
  6 1G | E =     3.609 eV | 2p(6)3d(8) 
  7 1S | E =     9.025 eV | 2p(6)3d(8) 
  8 1D | E =   813.541 eV | 2p(5)3d(9) 
  9 1P | E =   818.719 eV | 2p(5)3d(9) 
 10 1F | E =   819.233 eV | 2p(5)3d(9) 
---------------------------------------------------
```

This is followed by SOC computation in the QDPT framework:

```
*************************************
Doing QDPT with ONLY SOC!
*************************************

------------------------------------
NONZERO SOC MATRIX ELEMENTS (cm**-1)
------------------------------------

Bra                        Ket       
<Block Root S Ms  | HSOC | Block Root S  Ms>  =  Real-part     Imaginary part
-----------------------------------------------------------------------------
0    1  1.0  1.0           0     0  1.0  1.0       0.000           -685.571
0    3  1.0  1.0           0     2  1.0  1.0       0.000            342.781
0    4  1.0  1.0           0     2  1.0  1.0       0.000              0.134
0    4  1.0  1.0           0     3  1.0  1.0       0.000             -2.946
0    5  1.0  1.0           0     2  1.0  1.0       0.000              0.987
0    5  1.0  1.0           0     3  1.0  1.0       0.000              7.920
0    5  1.0  1.0           0     4  1.0  1.0       0.000          -1022.995
0    6  1.0  1.0           0     2  1.0  1.0       0.000             -3.379

...

1   29  0.0  0.0           0    17  1.0 -1.0   -2850.628           3039.103
1   29  0.0  0.0           0    18  1.0 -1.0   -16745.172           2885.219
1   29  0.0  0.0           0    19  1.0 -1.0   -1533.311           4672.283
1   29  0.0  0.0           0    20  1.0 -1.0     105.943            -43.140
1   29  0.0  0.0           0    21  1.0 -1.0      14.076             39.149

Note: In the following the full <I|HBO+SOC|J> are printed in the CI Basis.     
I,J are compound indices for |Block/Mult, Ms, Root>, where the states    
are ordered first by MultBlock, then Ms and finally Root.  

...
```

The corrected SOC states are then printed out:

```
The threshold for printing is 0.0010
Eigenvectors:
                         Weight      Real          Image    : Block Root    Spin   Ms
 STATE   0:       0.0000
                         0.014868    -0.121920     0.001813 :     0    0    1    1
                         0.158642     0.118778     0.380175 :     0    1    1    1
                         0.022316     0.003329     0.149347 :     0    2    1    1
                         0.073524    -0.037132     0.268598 :     0    3    1    1
                         0.071062    -0.251422     0.088592 :     0    4    1    1
                         0.068532    -0.250758     0.075180 :     0    5    1    1
                         0.010310     0.057750     0.083513 :     0    6    1    1
                         0.003333    -0.030103    -0.049264 :     0    0    1    0
                         0.007037     0.072029    -0.042999 :     0    1    1    0
                         0.245464     0.484256     0.104691 :     0    2    1    0
                         0.052920    -0.229815    -0.010229 :     0    3    1    0
                         0.017953     0.132002     0.022989 :     0    4    1    0
                         0.005423    -0.072174     0.014613 :     0    5    1    0
                         0.003723     0.024970     0.055669 :     0    6    1    0
                         0.018821     0.098122     0.095882 :     0    0    1   -1
                         0.081892    -0.206481     0.198135 :     0    1    1   -1
                         0.002458    -0.042784     0.025041 :     0    2    1   -1
                         0.057211    -0.099749     0.217397 :     0    3    1   -1
                         0.039565     0.098450     0.172838 :     0    4    1   -1
                         0.043388     0.182357     0.100666 :     0    5    1   -1
                         0.001044     0.019418     0.025827 :     0    6    1   -1
 STATE   1:       0.0000
                         0.042839    -0.206750    -0.009682 :     0    0    1    1
                         0.030129    -0.131357    -0.113467 :     0    1    1    1
                         0.004821    -0.067710    -0.015378 :     0    2    1    1
                         0.096567     0.259529     0.170915 :     0    3    1    1
                         0.019022    -0.134583    -0.030166 :     0    4    1    1
                         0.029125    -0.070877     0.155246 :     0    5    1    1
                         0.024443     0.150354     0.042856 :     0    6    1    1
                         0.126000    -0.140903    -0.325802 :     0    0    1    0
                         0.066620    -0.112104    -0.232493 :     0    1    1    0
                         0.034344    -0.075363    -0.169305 :     0    2    1    0
                         0.043496    -0.012839    -0.208161 :     0    3    1    0
                         0.035068    -0.017670     0.186428 :     0    4    1    0
                         0.088777    -0.019366    -0.297325 :     0    5    1    0
                         0.032394    -0.009435    -0.179735 :     0    6    1    0
                         0.033273    -0.179716    -0.031232 :     0    0    1   -1
                         0.038086    -0.175066     0.086245 :     0    1    1   -1
                         0.058972    -0.201976     0.134823 :     0    2    1   -1
                         0.091992     0.163866    -0.255226 :     0    3    1   -1
                         0.051908    -0.117870     0.194975 :     0    4    1   -1
                         0.015287    -0.106696    -0.062470 :     0    5    1   -1
                         0.036319     0.039383    -0.186462 :     0    6    1   -1
...
STATE 104: 6683223.2237
                         0.048335    -0.215907     0.041467 :     0   17    1    1
                         0.001350    -0.015566    -0.033287 :     0   18    1    1
                         0.058642    -0.018471    -0.241456 :     0   19    1    1
                         0.014743    -0.111453    -0.048181 :     0   20    1    1
                         0.019424    -0.128940     0.052904 :     0   21    1    1
                         0.013441    -0.042408    -0.107900 :     0   22    1    1
                         0.013136     0.106586    -0.042134 :     0   23    1    1
                         0.027360    -0.066625    -0.151399 :     0   24    1    1
                         0.030687     0.028711     0.172808 :     0   17    1    0
                         0.005134    -0.016659    -0.069691 :     0   18    1    0
                         0.006811    -0.016403    -0.080880 :     0   20    1    0
                         0.100510    -0.057415    -0.311791 :     0   21    1    0
                         0.054414    -0.044209    -0.229041 :     0   23    1    0
                         0.048345    -0.215766     0.042306 :     0   17    1   -1
                         0.001057    -0.001549     0.032472 :     0   18    1   -1
                         0.060316     0.071066     0.235085 :     0   19    1   -1
                         0.015880    -0.093356     0.084643 :     0   20    1   -1
                         0.019274    -0.138702    -0.005996 :     0   21    1   -1
                         0.013436    -0.004756     0.115817 :     0   22    1   -1
                         0.013139     0.114517     0.004987 :     0   23    1   -1
                         0.026471    -0.005403     0.162611 :     0   24    1   -1
                         0.050526     0.219718    -0.047434 :     1   20    0    0
                         0.293497    -0.532819     0.097985 :     1   21    0    0
                         0.064015     0.249661    -0.041039 :     1   22    0    0
```

Then, the SOC-corrected absorption (here XAS) spectrum is provided:

```
--------------------------------------------------------------------------------------------------------
      SOC CORRECTED ABSORPTION SPECTRUM VIA TRANSITION ELECTRIC DIPOLE MOMENTS    
--------------------------------------------------------------------------------------------------------
      Transition         Energy     Energy  Wavelength fosc(D2)      D2       |DX|      |DY|      |DZ|  
                          (eV)      (cm-1)    (nm)  (*population)  (au**2)    (au)      (au)      (au)  
--------------------------------------------------------------------------------------------------------
  1-3.0A  ->  2-3.0A    0.000000       0.0     0.0   0.000000000   0.00000   0.00000   0.00000   0.00000
  0-3.0A  ->  1-3.0A    0.000000       0.0     0.0   0.000000000   0.00000   0.00000   0.00000   0.00000
  0-3.0A  ->  2-3.0A    0.000000       0.0     0.0   0.000000000   0.00000   0.00000   0.00000   0.00000
  1-3.0A  ->  3-3.0A    0.000000       0.0     0.0   0.000000000   0.00000   0.00000   0.00000   0.00000
  2-3.0A  ->  3-3.0A    0.000000       0.0     0.0   0.000000000   0.00000   0.00000   0.00000   0.00000
  0-3.0A  ->  3-3.0A    0.000000       0.0     0.0   0.000000000   0.00000   0.00000   0.00000   0.00000
  1-3.0A  ->  4-3.0A    0.000000       0.0     0.0   0.000000000   0.00000   0.00000   0.00000   0.00000
  2-3.0A  ->  4-3.0A    0.000000       0.0     0.0   0.000000000   0.00000   0.00000   0.00000   0.00000
  2-3.0A  ->  5-3.0A    0.000000       0.0     0.0   0.000000000   0.00000   0.00000   0.00000   0.00000
  2-3.0A  ->  6-3.0A    0.000000       0.0     0.0   0.000000000   0.00000   0.00000   0.00000   0.00000
  0-3.0A  ->  4-3.0A    0.000000       0.0     0.0   0.000000000   0.00000   0.00000   0.00000   0.00000
  1-3.0A  ->  7-3.0A    0.000000       0.0     0.0   0.000000000   0.00000   0.00000   0.00000   0.00000
  1-3.0A  ->  6-3.0A    0.000000       0.0     0.0   0.000000000   0.00000   0.00000   0.00000   0.00000
  2-3.0A  ->  7-3.0A    0.000000       0.0     0.0   0.000000000   0.00000   0.00000   0.00000   0.00000
  1-3.0A  ->  5-3.0A    0.000000       0.0     0.0   0.000000000   0.00000   0.00000   0.00000   0.00000
  0-3.0A  ->  6-3.0A    0.000000       0.0     0.0   0.000000000   0.00000   0.00000   0.00000   0.00000
  0-3.0A  ->  7-3.0A    0.000000       0.0     0.0   0.000000000   0.00000   0.00000   0.00000   0.00000
  0-3.0A  ->  5-3.0A    0.000000       0.0     0.0   0.000000000   0.00000   0.00000   0.00000   0.00000
  1-3.0A  ->  8-3.0A    0.000000       0.0     0.0   0.000000000   0.00000   0.00000   0.00000   0.00000
  2-3.0A  ->  8-3.0A    0.000000       0.0     0.0   0.000000000   0.00000   0.00000   0.00000   0.00000
  0-3.0A  ->  8-3.0A    0.000000       0.0     0.0   0.000000000   0.00000   0.00000   0.00000   0.00000
  2-3.0A  ->  9-3.0A    0.171933    1386.7  7211.2   0.000000000   0.00000   0.00000   0.00000   0.00000
  1-3.0A  ->  9-3.0A    0.171933    1386.7  7211.2   0.000000000   0.00000   0.00000   0.00000   0.00000
  0-3.0A  ->  9-3.0A    0.171933    1386.7  7211.2   0.000000000   0.00000   0.00000   0.00000   0.00000
  1-3.0A  -> 10-3.0A    0.171933    1386.7  7211.2   0.000000000   0.00000   0.00000   0.00000   0.00000
  2-3.0A  -> 10-3.0A    0.171933    1386.7  7211.2   0.000000000   0.00000   0.00000   0.00000   0.00000
  0-3.0A  -> 10-3.0A    0.171933    1386.7  7211.2   0.000000000   0.00000   0.00000   0.00000   0.0

...

2-3.0A  -> 45-3.0A   808.419525 6520343.9     1.5   0.001132627   0.00052   0.01199   0.00520   0.01856
1-3.0A  -> 45-3.0A   808.419525 6520343.9     1.5   0.000466250   0.00021   0.00950   0.00818   0.00742
0-3.0A  -> 45-3.0A   808.419525 6520343.9     1.5   0.001659029   0.00075   0.01729   0.00696   0.02018
2-3.0A  -> 46-3.0A   808.419525 6520343.9     1.5   0.001163057   0.00053   0.01282   0.00222   0.01896
1-3.0A  -> 46-3.0A   808.419525 6520343.9     1.5   0.000718139   0.00033   0.00902   0.01359   0.00780
0-3.0A  -> 46-3.0A   808.419525 6520343.9     1.5   0.000710800   0.00032   0.01397   0.01112   0.00211
2-3.0A  -> 47-3.0A   808.419525 6520343.9     1.5   0.002893681   0.00132   0.02588   0.01640   0.01943
1-3.0A  -> 47-3.0A   808.419525 6520343.9     1.5   0.001285542   0.00058   0.02045   0.00869   0.00955
2-3.0A  -> 48-3.0A   808.419525 6520343.9     1.5   0.000921831   0.00042   0.00885   0.01380   0.01228
```

By processing the `*.out` file as usual with orca_mapspc
{ref}`sec:utilities.mapspc`, the \*.dat and \*.stk files
are generated. The XAS spectrum plotted using these files
is given in {numref}`fig:LFT_XAS`.

(fig:LFT_XAS)=
```{figure} ../../images/Ni_L_edge_LFT_XAS.*

orca_lft simulated $Ni^{2+}$ L-edge XAS spectrum for the Nickel atom (red) and
for the Nickel atom in the presence of an Oh field
```

The power of orca_lft stems from the fact that is entirely parametrizable.
This flexibility is enabled through the intrinsic capabilities of the PARAMETERS and FUNCTIONS subblocks 
- **Parameters Scanability**
Any given parameter-for example, the `ZETA_D` spin-orbit coupling (SOC) constant in the D-shell can be:
- *Switched on/off*: `ZETA_D= 0.0`
- *Scanned over a range of parameters*: `ZETA_D= 0.0, 0.1, 11`,  which spans the range 0.0-0.1 eV for 11 steps.
- **Definition of New Parameters** 
- *Users may define any number or type of custom parameters within the PARAMETERS subblock*: e.g. `10Dq= 1.2`
- **Algebraic Relations in the PARAMETERS and FUNCTIONS Subblocks**
- *Algebraic relations in the PARAMETERS subblock*:
```orca
`DOh = 1.2`
`D1 = {-0.4*DOh}`
`D2 = {0.6*DOh}`
```
- *Algebraic relations in the FUNCTIONS subblock*:
```orca
`3   3 "1138.35 + D2" # => dz2`
`4   4 "1138.35 + D1" # => dxz`
```

This provides the necessary flexibility to set up arbitrarily parameterized ligand field theory (LFT) models tailored to specific experimental chemical problems.

As an example, let us revisit the nickel complex discussed above and introduce a barycentric octahedral ligand field splitting of the d-orbital shell with  10Dq=1.2 eV.

The input now reads:

```orca
%lft


  #-----Parameters------
  NEl= 14
  LFTCase 2p3d
  Mult= 3, 1
  NRoots= 25, 30
  #--------------------


  #---Slater-Condon Parameters---
  #---All Values in eV---
  PARAMETERS
    F0pp =  85.88
    F2pp =  54.77
    F0dd =  23.31
    F2dd =  13.89
    F4dd =  9.14
    F0pd =  33.03
    F2pd =  7.76
    G1pd =  6.42
    G3pd =  2.11
    DOh = 1.2
    D1 = {-0.4*DOh}
    D2 = {0.6*DOh}
  end
  #--------------------


  #---Diagonal LFT-Matrix Elelemnts---
  #---All Values in eV---
  FUNCTIONS
    0   0 " 0.00"
    1   1 " 0.00"
    2   2 " 0.00"
    3   3 "1138.35 + D2" # => dz2
    4   4 "1138.35 + D1" # => dxz
    5   5 "1138.35 + D1" # => dyz
    6   6 "1138.35 + D2" # => dx2-y2
    7   7 "1138.35 + D1" # => dxy
  end
  #--------------------

  #---SOC-CONSTANTS---
  #---All Values in eV---
  PARAMETERS
    ZETA_P = 11.341
    ZETA_D = 0.085
  end
  #--------------------

  #---SPECTRA/PROPERTIES---
  DoABS true
  Rel
    DoSOC true
  End
  #---------
End

*xyz 2 3
Ni 0.00 0.00 0.00
*
```

By running the above input, one sees that the new parameters `DOH`, `D1` and `D2` are successfully defined:

```orca
----------------------------------------------------------
Definition of the ligand field basis set:
----------------------------------------------------------
   0  = pz     
   1  = px     
   2  = py     
   3  = dz2    
   4  = dxz    
   5  = dyz    
   6  = dx2y2  
   7  = dxy    


----------------------------------------------------------
Definition of the static ligand field by the user:
There are 14 ligand field parameters

----------------------------------------------------------
  Nr.               Name       Initial Value
  -----------------------------------------
    1               F0PP          85.880000
    2               F2PP          54.770000
    3               F0DD          23.310000
    4               F2DD          13.890000
    5               F4DD           9.140000
    6               F0PD          33.030000
    7               F2PD           7.760000
    8               G1PD           6.420000
    9               G3PD           2.110000
   10                DOH           1.200000
   11                 D1          -0.480000
   12                 D2           0.720000
   13             ZETA_P          11.341000
   14             ZETA_D           0.085000
```
And the Oh LFT splitting is take into account in the 1-electron LFT matrix as:

```orca
----------------------------------------------------------
Definition of the ligand field functions by the user:
There are 8 ligand field functions

----------------------------------------------------------
  Nr.      H-element         value   function
  ----------------------------------------------
 1   H(0,0)      0.000000000   0.00
 2   H(1,1)      0.000000000   0.00
 3   H(2,2)      0.000000000   0.00
 4   H(3,3)   1139.070000000  1138.35 + D2
 5   H(4,4)   1137.870000000  1138.35 + D1
 6   H(5,5)   1137.870000000  1138.35 + D1
 7   H(6,6)   1139.070000000  1138.35 + D2
 8   H(7,7)   1137.870000000  1138.35 + D1


=> Defining the one-electron LFT matrix                     ... done
----------------------------------------------------------
The ligand field one electron eigenfunctions:
----------------------------------------------------------
Orbital    Energy (eV) Energy(cm-1)          pz         px         py         dz2        dxz        dyz       dx2-y2       dxz
    1          0.000        0.0           1.000000   0.000000   0.000000   0.000000   0.000000   0.000000   0.000000   0.000000
    2          0.000        0.0           0.000000   1.000000   0.000000   0.000000   0.000000   0.000000   0.000000   0.000000
    3          0.000        0.0           0.000000   0.000000   1.000000   0.000000   0.000000   0.000000   0.000000   0.000000
    4       1137.870  9177541.4           0.000000   0.000000   0.000000   0.000000   1.000000   0.000000   0.000000   0.000000
    5       1137.870  9177541.4           0.000000   0.000000   0.000000   0.000000   0.000000   1.000000   0.000000   0.000000
    6       1137.870  9177541.4           0.000000   0.000000   0.000000   0.000000   0.000000   0.000000   0.000000   1.000000
    7       1139.070  9187220.1           0.000000   0.000000   0.000000   0.000000   0.000000   0.000000   1.000000   0.000000
    8       1139.070  9187220.1           0.000000   0.000000   0.000000   1.000000   0.000000   0.000000   0.000000   0.000000
```

Upon successful termination, one can process the Ni L-edge XAS spectrum and plot the resulting data, as shown in {numref}`fig:LFT_XAS` (blue line), 
which indeed reproduces characteristic features of the Ni L-edge XAS spectrum of, for example, $Ni(H_{2}O)_6$.

:::{note}
- A detailed tutorial will soon become available that further explores the capabilities of orca_lft
:::

(sec:utilities.crystalprep)=
## orca_crystalprep

ORCA provides the utility program `orca_crystalprep` to prepare embedded cluster calculations from crystallographic `.cif` files or `.xyz` supercell structures. The program is capable of automatically generating the supercell geometry, assigning atoms to regions with different levels of theory, readjusting the charge distribution, and creating the input files required for ORCA embedded cluster calculations.

Regardless of whether the calculation is performed using a `Simple` embedded cluster approach or within the [MOL-CRYSTAL-QMMM](sec:multiscalesimulations.mol-cryst-qmmm) or [IONIC-CRYSTAL-QMMM](sec:multiscalesimulations.ionic-cryst-qmmm) schemes, the first step is to construct a sufficiently large representation of the crystal lattice. This model must include all atoms required to describe the property of interest while providing an adequate embedding environment.

The lattice is then partitioned into several regions (see the [CRYSTAL-QMMM](sec:multiscalesimulations.cryst-qmmm) section), among which the following may be defined:

1. **Quantum Cluster (QC) region:** the atoms treated quantum mechanically using the target electronic structure method.
2. **Hartree-Fock (HF) region:** an optional intermediate region surrounding the QC, treated using a Hartree-Fock method.
3. **Point Charge (PC) region:** a collection of point charges representing the electrostatic potential of the surrounding crystal.
4. **Boundary (ECP) region:** a shell of effective core potentials placed between the quantum region (QC or HF region if defined) and the PC region to prevent unphysical electron leakage into the point-charge environment.

Once these regions have been defined, the charge distribution may be adjusted as needed to ensure the overall charge neutrality of the embedded system. Finally, the geometry, region definitions, and charge information are assembled into the input files required to run the embedded cluster calculation in ORCA.

The purpose of `orca_crystalprep` is to automate this entire workflow, allowing embedded cluster calculations to be prepared efficiently and consistently while reducing the need for manual setup.

:::{WARNING}
`orca_crystalprep` in ORCA 7.0 introduces several breaking changes compared to previous versions:
- The charge `Neutralization` scheme now uses an analytical formula instead of an iterative procedure.
- The unit-cell and supercell generation algorithms have been redesigned, so atom indices may differ from those produced by earlier versions.
- The symmetry operations for several space groups have been corrected.
:::

### Basic usage

Running `~/orca_crystalprep` without arguments displays the usage information and available command-line options:

```orca
================================================================================
                                ORCA CRYSTALPREP
================================================================================

Usage

  orca_crystalprep <Input>
    Run CrystalPrep using an existing input file.

  orca_crystalprep [options]
    Run CrystalPrep using command-line options.

  orca_crystalprep <name> -geninput
    Generate an initial CrystalPrep input file.

Options

  Input formats
  -------------
  -cif            Read CIF input
  -xyz            Read XYZ input

  Supercell generation
  --------------------
  -scnxmxl        Build an n x m x l supercell
  -natsc N        Build a supercell with at least N atoms

  Embedding cluster
  -----------------
  -embedding      Generate an embedding cluster
  -qc_layers      Number of QC layers
  -hf_layers      Number of HF layers
  -ecp_layers     Number of ECP layers
  -pc_layers      Number of point-charge layers

  Utilities
  ---------
  -geninput       Generate an initial input file
  
```

The `-geninput` option generates a template input file containing all available `orca_crystalprep` keywords:

```orca
~/orca_crystalprep <name> -geninput
```

The generated file includes descriptions and examples for each option. Only the keywords required for a specific calculation should be uncommented and modified. Default settings are provided for a basic embedding calculation, but all values should be adapted to the target crystal system.

```orca
# This file contains all available CrystalPrep options.
# Uncomment only the options required for your calculation.
# For a complete description of each option, please refer to the manual.
# Default settings are provided for a basic embedding calculation.
# Example values should be adapted to the specific crystal system.

%crystalprep

#===========================================================
# Input structure
#===========================================================

# Select input format
DoCIF true
#DoXYZ true

# Input file
#InputCIF "structure.cif"
#InputXYZ "structure.xyz"


#===========================================================
# Crystal information and Unit Cell
#===========================================================

# Define space group information if not available in CIF
#SpaceGroupNumber 1
#HMSymbol "P 1"
#HallSymbol "P 1"

# Retrieve symmetry operations from the internal database
#DoSymmetryOperations true

# Maximize connectivity in unit cell
#DoMolecularFragments true


#===========================================================
# Atom types, oxidation states and spin
#===========================================================

# Define atom types when multiple oxidation states exist
# Element "Label" Charge Spin

#Types
#  Na "Na+"  1.0  0.0
#  Cl "Cl+7" +7.0  0.0
#  O  "O1"  -2.00 0.0
#  O  "O2"   -1.00 0.5
#end


#===========================================================
# SuperCell generation
#===========================================================

# Generate a SuperCell
DoSuperCell true

# Generate by dimensions
SCDimension "10x10x10"

# Alternative: generate by target number of atoms
#SuperCellAtoms 200

# Keep lattice symmetric
DoSymmetricSC true

# Cut SuperCell to a hemisphere
#DoHemisphereSC true


#===========================================================
# Automatic QC and ECP region generation
#===========================================================

# Automatic QC center detection and coordination definition

#NewQCCenter Cl 17
#  Coordination O 4 1.5
#end

#NewQCCenter Cl 20
#  Coordination O 4
#end

#NewQCCenter Cr 5
#  Coordination Cl 4 2.5
#  Coordination F 2 1.9
#end

#NewQCCenter Na 10
#  Coordination O 2 5.5
#end

#NewQCCenter K 10 end

# Automatically generate ECP layers around QC region
#AutoECPLayer 4

# Extend automatic ECP layer generation beyond the QC region
#ExtendAutoECPLayer true


#===========================================================
# QC charge and multiplicity
#===========================================================

#QCCharge 0
#QCMult 1


#===========================================================
# Embedding cluster
#===========================================================

# Enable Embedding Cluster generation
DoEmbedding true

# Load QC cluster to assign QC atoms
#LoadQCCluster true
#InputQCXYZ "QCstructure.xyz"

# Manual assignment of atoms to regions
#NQCAtoms 4
#QCAtoms 0,1,2,3

#NECPAtoms 5
#ECPAtoms 4,5,6,7,8

#NHFAtoms 6
#HFAtoms 9,10,11,12,13,14

#NPCAtoms 8
#PCAtoms 15,16,17,18,19,20,21,22

# Automatic layer generation
DoLayers true

# Layer origin control
#ShiftOrigin true
#ChosenAtom atom_index

# Layer generation options
#QCLayers 1
#HFLayers 0
#ECPLayers 3
#PCLayers 0

# Layer radius increment
#RadIncCutLayers 5.0
#CellVolumeFraction 0.1

# Reorder atom indexes based on final layers
Reorder true


#===========================================================
# Neutralization
#===========================================================

# Neutralize QC charge with a selected region
#Neutralize true

# Region to modify charges for neutralization
#NeutralizingRegion AllAtoms
# Alternative:
#NeutralizingRegion PC2Atoms

# Method to modify charges for neutralization
#NeutralizingScheme SCALEQ
# Alternative:
#NeutralizingScheme SHIFTQ

# Neutralization threshold
#NeutralizingThresh 1e-8


#===========================================================
# Generate embedding inputs
#===========================================================

# Generate Simple embedding input files
#DoSimpleInput true

# Generate QMMM input files
#DoICQMMMInput true
#DoMCQMMMInput true

# Region selection for generated QMMM inputs
#SetHFAtoms true
#HFLayerGTO "GTOName"
#HFLayerECP "ECPName"

#SetECPAtoms true
#ECPLayerECP "ECPName"

#SetPCAtoms true
#SetPC2Atoms true


#===========================================================
# End of CrystalPrep input
#===========================================================

end
```

### CIF processing

The minimal `orca_crystalprep` input required to read and process a CIF file consists of `DoCIF true` and the CIF file name specified through `InputCIF`.

```orca
%crystalprep
  DoCIF true
  InputCIF "NaClO4.cif"
end
```

`orca_crystalprep` can extract the crystallographic information required to generate the files for an embedded cluster calculation, including:

**Space group information**

| Description | CIF tags | 
| --- | --- |
| Setting | `_symmetry_cell_setting` or `_space_group_crystal_system` |
| Hall symbol | `_symmetry_space_group_name_Hall` or `_space_group_name_Hall` |
| Hermann-Mauguin symbol | `_symmetry_space_group_name_H-M` or `_space_group_name_H-M_alt` |
| International Tables number | `_symmetry_Int_Tables_number` or `_space_group_IT_number` |
| Unit cell parameters | `_cell_angle_alpha`, `_cell_angle_beta`, `_cell_angle_gamma`, `_cell_length_a`, `_cell_length_b`, `_cell_length_c`, `_cell_volume` |

**Atom sites**

| Description | CIF tags |
| --- | --- |
| Element | `_atom_site_type_symbol` |
| Type label  | `_atom_site_label` |
| Coordinates | `_atom_site_fract_x`, `_atom_site_fract_y`, `_atom_site_fract_z`, `_atom_site_Cartn_x`, `_atom_site_Cartn_y`, `_atom_site_Cartn_z` |

**Atom types**

| Description | CIF tags |
| --- | --- |
| Element | `_atom_type_symbol` |
| Type label | `_atom_type_description` |
| Charge | `_atom_type_oxidation_number` |
| Spin | `_atom_type_spin` |

:::{Note}
   `_atom_type_spin` is not part of the standard CIF specification, but is specific to ORCA.
:::   

**Symmetry operations**

| Description | CIF tags |
| --- | --- |
| Unit cell equivalent positions | `_symmetry_equiv_pos_as_xyz`, `_space_group_symop_operation_xyz` |


For example, using the following CIF file (a simplified version of {cite}`Zhang2006NaClO4` for didactic purposes):

```
_space_group_IT_number           62
_symmetry_cell_setting           orthorhombic
_symmetry_space_group_name_Hall  '-P 2ac 2n'
_symmetry_space_group_name_H-M   'P n m a'
_cell_angle_alpha                90.00
_cell_angle_beta                 90.00
_cell_angle_gamma                90.00
_cell_length_a                   9.300
_cell_length_b                   5.800
_cell_length_c                   7.400
_cell_volume                     399.16
loop_
_symmetry_equiv_pos_as_xyz
'x, y, z'
'-x+1/2, -y, z+1/2'
'-x, y+1/2, -z'
'x+1/2, -y+1/2, -z+1/2'
'-x, -y, -z'
'x-1/2, y, -z-1/2'
'x, -y-1/2, z'
'-x-1/2, y-1/2, z-1/2'
loop_
_atom_site_type_symbol
_atom_site_label
_atom_site_fract_x
_atom_site_fract_y
_atom_site_fract_z
Na Na1 0.319 0.750 0.332
Cl Cl1 0.568 0.250 0.192
O  O1 0.580 0.451 0.304
O  O1 0.431 0.250 0.103
O  O1 0.685 0.250 0.066
loop_
_atom_type_symbol
_atom_type_description
_atom_type_oxidation_number
Na Na1 +1.0
Cl Cl1 +7.0
O  O1  -2.0
```

Running `orca_crystalprep CP.inp` produces:

```orca
================================================================================
                                ORCA CRYSTALPREP
================================================================================

--------------------------------------------------------------------------------
Processing CIF
--------------------------------------------------------------------------------

Input file : NaClO4.cif

Unit Cell
-----------
  Crystal system  : orthorhombic
  Space Group ID  : 62
  Hermann-Mauguin : P n m a
  Hall            : -P 2ac 2n

  Cell parameters
    a             : 9.300  Ang
    b             : 5.800  Ang
    c             : 7.400  Ang
    Alpha         : 90.00
    Beta          : 90.00
    Gamma         : 90.00
    Cell Volume   : 399.16 Ang^3

  Asymmetric Unit
    Atom     Type         Z    x     y     z    ox   spin
    -----------------------------------------------------
     Na     0(Na1)       11 0.319 0.750 0.332  1.00  0.00
     Cl     1(Cl1)       17 0.568 0.250 0.192  7.00  0.00
     O      2(O1)         8 0.580 0.451 0.304 -2.00  0.00
     O      2(O1)         8 0.431 0.250 0.103 -2.00  0.00
     O      2(O1)         8 0.685 0.250 0.066 -2.00  0.00

================================================================================
                    ORCA CRYSTALPREP COMPLETED SUCCESSFULLY
================================================================================
```

:::{Note}
The Hall symbol, Hermann-Mauguin symbol, space-group number, and symmetry operations provided by the CIF file can be overridden in `orca_crystalprep` using the following keywords:

```orca
%crystalprep
  DoCIF true
  InputCIF "NaClO4.cif"
  SpaceGroupNumber 25       #Set group number to 25
  HallSymbol  "Pmm2"        #Set "Pmm2" as Hall symbol
  HMSymbol    "P 2 -2"      #Set "P 2 -2" as Hermann-Mauguin label
  DoSymmetryOperations true #Force ORCA to use its internal database to generate symmetry operations
end
```

The complete list of `HallSymbol` and `HMSymbol` values recognized by `orca_crystalprep` is provided in {numref}`tab:utilitiesvisualization.utilities.crystalprep.spacegroupsymbols`.
:::

### Supercell generation

The supercell is generated by replicating the unit cell along the lattice vectors. `orca_crystalprep` provides two methods for supercell generation: `SCDimension` and `SuperCellAtoms`.

#### SCDimension

By adding `DoSuperCell true` and `SCDimension "4x5x6"` to the input file:

```orca
%crystalprep
  DoCIF true
  InputCIF "NaClO4.cif"
  DoSuperCell true
  SCDimension "4x5x6"
end
```

The program first generates the complete unit cell by applying the symmetry operations provided in the CIF file (or retrieved from the internal database using the Hall symbol, Hermann-Mauguin label, or space group number). The resulting structure is stored in the `.cif_unitcell.xyz` file.


```
--------------------------------------------------------------------------------
Building Unit Cell
--------------------------------------------------------------------------------


Unit cell vectors
-----------------
 a : (9.300000,0.000000,0.000000)
 b : (0.000000,5.800000,0.000000)
 c : (0.000000,0.000000,7.400000)

Applying symmetry operations                     ... done

Atomic Positions (Fractional Coordinates)
-----------------------------------------

    Atom         x            y            z
  --------------------------------------------------
     Na       0.3190       0.7500       0.3320
     Na       0.1810       0.2500       0.8320
     Na       0.6810       0.2500       0.6680
     Na       0.8190       0.7500       0.1680
     Cl       0.5680       0.2500       0.1920
     Cl       0.9320       0.7500       0.6920
     Cl       0.4320       0.7500       0.8080
     Cl       0.0680       0.2500       0.3080
     O        0.5800       0.4510       0.3040
     O        0.9200       0.5490       0.8040
     O        0.4200       0.9510       0.6960
     O        0.0800       0.0490       0.1960
     O        0.4200       0.5490       0.6960
     O        0.0800       0.4510       0.1960
     O        0.5800       0.0490       0.3040
     O        0.9200       0.9510       0.8040
     O        0.4310       0.2500       0.1030
     O        0.0690       0.7500       0.6030
     O        0.5690       0.7500       0.8970
     O        0.9310       0.2500       0.3970
     O        0.6850       0.2500       0.0660
     O        0.8150       0.7500       0.5660
     O        0.3150       0.7500       0.9340
     O        0.1850       0.2500       0.4340

Writing XYZ file: NaClO4.cif_unitcell.xyz

```

The supercell is then generated by replicating the unit cell according to the values specified in `SCDimension`. For `SCDimension "4x5x6"`, the unit cell is replicated along the lattice vectors using the ranges `a[0,4]`, `b[0,5]`, and `c[0,6]`. This corresponds to 5, 6, and 7 unit cells along the `a`, `b`, and `c` directions, respectively, for a total of 210 unit cells. The resulting geometry is stored in the `.cif_4x5x6.xyz` file.

```
--------------------------------------------------------------------------------
Building SuperCell
--------------------------------------------------------------------------------

SuperCell dimensions    : 4 x 5 x 6

Generating range-based lattice
------------------------------
  Lattice range         : a[0,4], b[0,5], c[0,6]
  Unit cells            : 210
  Total atoms           : 5040

Central lattice cell    : (  2,   2,   3)
  Total atoms           : 5040

Writing XYZ file: NaClO4.cif_4x5x6.xyz
```

The supercell generation can be modified using `DoSymmetricSC true`, which shifts the lattice ranges to center the supercell around the origin.

:::{Note}
`DoSymmetricSC true` adjusts the lattice ranges to generate a supercell symmetric with respect to the origin.
In this case, the ranges are modified to `a[-2,2]`, `b[-2,2]`, and `c[-3,3]`.
:::

```orca
--------------------------------------------------------------------------------
Building SuperCell
--------------------------------------------------------------------------------

SuperCell dimensions    : 4 x 5 x 6
DoSymmetricSC requested.
Adjusting lattice range to maintain symmetry about the origin.

Generating range-based lattice
------------------------------
  Lattice range         : a[-2,2], b[-2,2], c[-3,3]
  Unit cells            : 175
  Total atoms           : 4200

Central lattice cell    : (  0,   0,   0)
  Total atoms           : 4200

Writing XYZ file: NaClO4.cif_4x5x6.xyz
```

Finally, `DoHemisphereSC true` can be used to trim the generated supercell to a hemisphere.

```
--------------------------------------------------------------------------------
Building SuperCell
--------------------------------------------------------------------------------

SuperCell dimensions    : 4 x 5 x 6
DoSymmetricSC requested.
Adjusting lattice range to maintain symmetry about the origin.

Generating range-based lattice
------------------------------
  Lattice range         : a[-2,2], b[-2,2], c[-3,3]
  Unit cells            : 175
  Total atoms           : 4200

Central lattice cell    : (  0,   0,   0)

Hemispherical SuperCell
-----------------------
  Trimming geometry to requested hemisphere.
  XYZ center            :  4.650, 2.900, 3.700
             Radius     :  8.775
  Total atoms           : 750

Writing XYZ file: NaClO4.cif_4x5x6.xyz
```

#### SuperCellAtoms

Alternatively, `SuperCellAtoms` can be used to generate a supercell by expanding the unit cell around the central cell until the requested number of atoms is reached or exceeded.

```orca
%crystalprep
  DoCIF true
  InputCIF "NaClO4.cif"
  DoSuperCell true
  SuperCellAtoms 5000
end
```

In this case, the program automatically determines the required number of unit cells by generating a spherical lattice around the central unit cell. Unit cells are added symmetrically around the origin until the requested number of atoms is reached or exceeded.

```orca
--------------------------------------------------------------------------------
Building SuperCell
--------------------------------------------------------------------------------

SuperCell target        : >= 5000 atoms

Generating spherical lattice
----------------------------
  Target atoms          : 5000
  Unit cell atoms       : 24
  Minimum unit cells    : 208
  Spherical unit cells  : 231
  Total atoms           : 5544

Central lattice cell    : (  0,   0,   0)
  Total atoms           : 5544

Writing XYZ file: NaClO4.cif_5000.xyz
```

#### Molecular crystals

For molecular crystals, it may be desirable to avoid breaking molecular bonds at the borders of the generated supercell. The keyword `DoMolecularFragments true` enables a preprocessing step that reassigns atomic positions to maximize molecular connectivity. This improves the generation of supercells by keeping complete molecules within the generated cells and avoiding molecular fragments split across supercell boundaries.

As an example, consider the following minimal CIF file for benzene (a simplified version of {cite}`Katrusiak2010Benzene` for didactic purposes):

```
_symmetry_space_group_name_Hall  '-P 2ybc'
_cell_angle_alpha                90.00
_cell_angle_beta                 110.55
_cell_angle_gamma                90.00
_cell_length_a                   5.522
_cell_length_b                   5.439
_cell_length_c                   7.672
loop_
_atom_site_label
_atom_site_type_symbol
_atom_site_fract_x
_atom_site_fract_y
_atom_site_fract_z
C1 C -0.2568 -0.0180 -0.1130
H1 H -0.4295 -0.0291 -0.1896
C2 C -0.0797 -0.2000 -0.1205
H2 H -0.1333 -0.3340 -0.2001
C3 C -0.1738  0.1750  0.0073
H3 H -0.2930  0.2929  0.0125
```

A minimal `2x2x2` supercell can then be generated using:

```orca
%crystalprep
  DoCIF true
  InputCIF "benzene.cif"
  DoSuperCell True
  SCDimension "2x2x2"
  DoMolecularFragments true
end
```

{numref}`fig:ncrystalprep-ucmolfrag` compares the unit cell generated without `DoMolecularFragments` (left) and with `DoMolecularFragments true`. When enabled, the program relocates atoms across unit cell boundaries to maximize molecular connectivity.

(fig:ncrystalprep-ucmolfrag)=
:::{figure} ../../images/ncrystalprep-ucmolfrag.*
UnitCell created for benzene, left by direct processing of CIF, right using `DoMolecularFragments true`.
:::

{numref}`fig:ncrystalprep-scmolfrag` shows the resulting 2x2x2 supercells generated without `DoMolecularFragments` (left) and with `DoMolecularFragments true` (right). Broken benzene molecules at the supercell boundaries are highlighted in blue in the left panel.

(fig:ncrystalprep-scmolfrag)=
:::{figure} ../../images/ncrystalprep-scmolfrag.*
Super Cell 2x2x2 created for benzene, left by direct processing of CIF, right using `DoMolecularFragments true`.
:::


### Embedding Cluster

Once the supercell has been generated, `orca_crystalprep` can assign atoms to the different regions required for the multiscale calculation. `orca_crystalprep` distinguishes five possible regions: `QCAtoms`, `HFAtoms`, `ECPAtoms`, `PCAtoms`, and `PC2Atoms`.

1. `QCAtoms` region: atoms treated with the selected electronic structure method.
2. `HFAtoms` region: atoms described at the Hartree-Fock level, providing an intermediate region between the quantum cluster and the embedding environment.
3. `ECPAtoms` region: atoms represented using effective core potentials (ECPs) to prevent electron density leakage into the surrounding point-charge region.
4. `PCAtoms` region: atoms represented as point charges to reproduce the long-range electrostatic contribution of the crystal environment.
5. `PC2Atoms` region: residual atoms not assigned to the previous regions, also represented as point charges.

:::{Note}
If no `PCAtoms` region is requested, all remaining atoms are automatically assigned to `PCAtoms`, and the `PC2Atoms` region is omitted.
:::

#### Manual assignment

The first method to assign atoms to the different embedding regions is by explicitly defining their indices in the supercell. For example:

```orca
%crystalprep
  DoCIF true
  InputCIF "NaClO4.cif"
  DoSuperCell true
  SuperCellAtoms 5000
  DoEmbedding true
  NQCAtoms 4
  QCAtoms 0,1,2,3
  NHFAtoms 5
  HFAtoms 4,5,6,7,8
  NECPAtoms 7
  ECPAtoms 9,10,11,12,13,14,15
  NPCAtoms 13
  PCAtoms 16,17,18,19,20,21,22,23,24,25,26,27,28
end
```

This assigns atoms with indices 0 to 3 to the `QC` region and writes their coordinates to `.cif_5000_QC.xyz`. Similarly, atoms 4 to 8, 9 to 15, and 16 to 28 are assigned to the HF, ECP, and PC regions, respectively, and written to the corresponding files `.cif_5000_HF.xyz`, `.cif_5000_ECP.xyz`, and `.cif_5000_PC.xyz`.

All remaining atoms (indices 29 to 5543 in this example) are automatically assigned to the `PC2` region and written to `.cif_5000_PC2.xyz`.

```orca
--------------------------------------------------------------------------------
Generating Embedding Cluster Input
--------------------------------------------------------------------------------

Assigning QC Cluster List              ... done.

Embedding layers
----------------
  QC atoms  : 4
  HF atoms  : 5
  ECP atoms : 7
  PC atoms  : 13

...

Writing Cluster XYZ Files
-------------------------
  Writing QC XYZ file  : NaClO4.cif_5000_QC.xyz
  Writing HF XYZ file  : NaClO4.cif_5000_HF.xyz
  Writing ECP XYZ file : NaClO4.cif_5000_ECP.xyz
  Writing PC XYZ file  : NaClO4.cif_5000_PC.xyz
  Writing PC2 XYZ file : NaClO4.cif_5000_PC2.xyz

```

#### Cutting by layers

A second method to define the embedding regions is by partitioning the supercell into layers. When `DoEmbedding true` is enabled, `DoLayers true` requests the automatic division of the supercell into radial layers until all atoms are assigned to a layer.

The atoms in each layer are then assigned to the different embedding regions according to the number of layers specified by the keywords `QCLayers`, `HFLayers`, `ECPLayers`, and `PCLayers`, respectively. Any remaining atoms not included in these regions are assigned to the `PC2` region.

To generate the layers, an atom must first be selected as the center of the cluster. By default, the atom closest to the geometrical center of the supercell is selected. Alternatively, a specific atom can be chosen by including `ShiftOrigin true` and `ChosenAtom atom_index` in the input file.

Each layer contains all atoms not previously assigned to an inner layer that are within a given radius of the selected center.

The first layer is generated with a radius of 0.1 Å, ensuring that only the selected center atom is included. Subsequent layers increase their radius according to one of the following criteria:

1. A constant radial increment, defined by `RadIncCutLayers` in the input file.
2. An incremental volume criterion, where the radius is determined from a target volume defined from the supercell geometry. The volume fraction is specified by `CellVolumeFraction` and multiplied by the layer number.

:::{Note}
Empty layers generated during the layer construction process are discarded.
:::

For example, this input file produces 8 layers which are stored in `.cif_5000_*.xyz` files:

```orca
%crystalprep
  DoCIF true
  InputCIF "NaClO4.cif"
  DoSuperCell true
  SuperCellAtoms 5000
  DoEmbedding true
  DoLayers true
  QCLayers 2
  HFLayers 1
  ECPLayers 3
  PCLayers 1
end
```

The first 2 layers are assigned to the `QC` region, the next layer to the `HF` region, the following 3 layers to the `ECP` region, and the next layer to the `PC` region. All remaining atoms in the last layer are assigned to the `PC2` region.

```orca
--------------------------------------------------------------------------------
Generating Embedding Cluster Input
--------------------------------------------------------------------------------


Embedding layers
----------------
  QC layers  : 2
  HF layers  : 1
  ECP layers : 3
  PC layers  : 1

Cluster origin
--------------
  XYZ center             : 4.650, 2.900, 3.700
  Closest atom to center : O (1848) 5.394, 2.616, 2.250
  Shifted origin         : 5.394, 2.616, 2.250

Creating Layers
---------------
Layer generation method: SuperCell volume fraction
  SuperCell volume  : 92205.960000
  Volume fraction   : 1.000000

Automatic layer generation
--------------------------
  Number of layers  : 8

  Writing layer XYZ files
  -----------------------
    Writing Layer 0 : NaClO4.cif_5000_0.xyz
    Writing Layer 1 : NaClO4.cif_5000_1.xyz
    Writing Layer 2 : NaClO4.cif_5000_2.xyz
    Writing Layer 3 : NaClO4.cif_5000_3.xyz
    Writing Layer 4 : NaClO4.cif_5000_4.xyz
    Writing Layer 5 : NaClO4.cif_5000_5.xyz
    Writing Layer 6 : NaClO4.cif_5000_6.xyz
    Writing Layer 7 : NaClO4.cif_5000_7.xyz

...

Writing Cluster XYZ Files
-------------------------
  Writing QC XYZ file  : NaClO4.cif_5000_QC.xyz
  Writing HF XYZ file  : NaClO4.cif_5000_HF.xyz
  Writing ECP XYZ file : NaClO4.cif_5000_ECP.xyz
  Writing PC XYZ file  : NaClO4.cif_5000_PC.xyz
  Writing PC2 XYZ file : NaClO4.cif_5000_PC2.xyz
```

#### Cutting by layers with predefined QC atoms

Alternatively, the layer-based partitioning can be combined with a predefined set of `QC` atoms. Instead of measuring the distance from a single center atom, the distance of each atom is computed with respect to the closest `QC` atom. Consequently, all predefined `QC` atoms are assigned to the first layer, since their distance to the nearest `QC` atom is zero.

As in the standard layer-based procedure, the layer boundaries can be generated either using a constant radial increment (`RadIncCutLayers`) or an incremental volume criterion. In the latter case, the reference volume is determined from the spatial distribution of the predefined `QC` atoms.

For example, the following input uses a predefined `QC` cluster and generates the remaining embedding regions by layer expansion:

```orca
%crystalprep
  DoCIF true
  InputCIF "NaClO4.cif"
  DoSuperCell true
  SuperCellAtoms 5000
  DoEmbedding true
  DoLayers true
  NQCAtoms 5
  QCAtoms 924, 1848, 3696, 3234, 4620
  QCLayers 2
  HFLayers  1
  ECPLayers 3
  PCLayers 1
  RadIncCutLayers 3.0
end
```

In this case, the first layer contains the five predefined `QC` atoms (924, 1848, 3696, 3234, and 4620). The second layer contains all atoms whose minimum distance to the predefined `QC` cluster is less than 3.1 Å. Together, these two layers form the `QC` region (`QCLayers 2`). The remaining embedding regions are then assigned by successively adding layers using a radial increment of 3.0 Å (`RadIncCutLayers 3.0`).

An alternative way to define the `QC` atoms without explicitly listing their indices is to load an aligned XYZ geometry file using `LoadQCCluster true` and specifying the file name with `InputQCXYZ`. The following `Ref.xyz` file can be used to obtain the same `QC` region as in the previous example:


```
  5

 O        5.3940       0.2842       2.2496
 Cl       5.2824       1.4500       1.4208
 O        4.0083       1.4500       0.7622
 O        6.3705       1.4500       0.4884
 O        5.3940       2.6158       2.2496
```

The following input file produces an equivalent `QC` region to the manual definition `QCAtoms 924, 1848, 3696, 3234, 4620`.

```orca
%crystalprep
  DoCIF true
  InputCIF "NaClO4.cif"
  DoSuperCell true
  SuperCellAtoms 5000
  DoEmbedding true
  DoLayers true
  LoadQCCluster true
  InputQCXYZ "Ref.xyz"
  QCLayers 2
  HFLayers  1
  ECPLayers 3
  PCLayers 1
  RadIncCutLayers 3.0
end
```

#### AutoQC

For crystals containing centers coordinated by simple ligands, `orca_crystalprep` provides an automatic procedure (available since ORCA 7.0) to generate the `QC` and `ECP` regions during CIF processing and supercell generation.

To activate this procedure, `QC` centers must be defined using one or more `NewQCCenter` blocks. Each block specifies the element and number of central atoms to be selected, together with the ligand atoms and coordination requirements that define the desired local environment.

The general format is:

```orca
NewQCCenter atom_symbol number_of_centers
  Coordination atom_symbol number_of_ligands optional_distance_threshold
end
```

Multiple `NewQCCenter` blocks can be included, and each block may contain any number of `Coordination` entries.

For example:

1. Search for 170 $\mathrm{ClO_4}$ units, requiring four oxygen ligands around each chlorine atom with a Cl-O distance ≤ 1.5 Å:

```orca
NewQCCenter Cl 170
  Coordination O 4 1.5
end
```

2. The same $\mathrm{ClO_4}$ environment can alternatively be defined by explicitly listing four individual coordination atoms:

```orca
NewQCCenter Cl 170
  Coordination O 1 1.5
  Coordination O 1 1.5
  Coordination O 1 1.5
  Coordination O 1 1.5
end
```

3. Search for 20 $\mathrm{ClO_4}$ units, using covalent radii to determine the Cl-O bonding distance:

```orca
NewQCCenter Cl 20
  Coordination O 4
end
```

4. Search simultaneously for 73 $\mathrm{ClO_4}$ units using covalent radii and 10 $\mathrm{NaO_2}$ units with a Na-O distance ≤ 5.5 Å:

```orca
NewQCCenter Cl 73
  Coordination O 4 
end

NewQCCenter Na 10
  Coordination O 2 5.5
end
```

:::{Note}
- When multiple `QC` center definitions are requested, the selected centers may share atoms. Therefore, the resulting atom lists are not mutually exclusive.
- Ligands are assigned in the order specified by the `Coordination` entries. Therefore, if the same ligand element is requested with different distance thresholds, the shortest distances should be listed first.
:::

5. To assign only 10 sodium atoms without requiring any ligand coordination:

```orca
NewQCCenter Na 10 end
```

##### AutoECP

Once at least one `NewQCCenter` block has been defined, the keyword `AutoECPLayer N` generates an ECP region containing all atoms within the volume obtained by translating the `QC` atoms by up to `N` unit cells along each lattice direction.

Additionally, the `ExtendAutoECPLayer` keyword can be used to include atoms covalently bonded to atoms already assigned to the ECP region (e.g., a missing O atom bonded to a Cl center in the $\mathrm{NaClO_4}$ example).

:::{Note}
`ExtendAutoECPLayer` is intended to recover missing atoms from small ligands and should not be used for large covalent systems, as it may include a significant fraction of the supercell.
:::

{numref}`fig:ncrystalprep-autoecp` illustrates the generation of the regions for the following input:

```orca
%crystalprep
  DoCIF true
  InputCIF "NaClO4.cif"
  DoSuperCell true
  SuperCellAtoms 5000
  DoEmbedding true
  NewQCCenter Cl 2
    Coordination O 4 1.5
  end
  AutoECPLayer 1
  ExtendAutoECPLayer true
end
```

First, the unit cell is generated. The yellow atoms in {numref}`fig:ncrystalprep-autoecp` a) show the resulting unit cell, where some $\mathrm{ClO_4}$ units are split across the unit cell boundaries. Then, `NewQCCenter` searches for two $\mathrm{ClO_4}$ units according to the specified coordination criteria. The selected Cl centers, which belong to the unit cell, are highlighted in green in {numref}`fig:ncrystalprep-autoecp` b). Note that one oxygen atom bonded to Cl lies outside the unit cell.

Next, `AutoECPLayer 1` generates the `ECP` region by including all atoms contained in the volume obtained by translating the two `QC` $\mathrm{ClO_4}$ units by ±1 unit cell along each lattice direction, as shown in {numref}`fig:ncrystalprep-autoecp` c). Finally, `ExtendAutoECPLayer true` includes the missing atoms bonded to the ECP region, highlighted in purple in {numref}`fig:ncrystalprep-autoecp` d). The resulting `PC` region, which contains all remaining atoms not assigned to the `QC` or `ECP` regions, is shown in {numref}`fig:ncrystalprep-autoecp` e) using a transparent representation.

(fig:ncrystalprep-autoecp)=
:::{figure} ../../images/ncrystalprep-autoecp.*
2x2x2 supercell created for $\mathrm{NaClO_4}$: left, generated directly from the CIF file; right, using `DoMolecularFragments true`.
:::

:::{Note}
After atoms have been assigned to the different regions, the keyword `Reorder` (enabled by default) reassigns atom indices so that `QC` atoms appear first, followed by `HF`, `ECP`, `PC`, and finally `PC2` atoms.
:::


### Preparing input files

`orca_crystalprep` can generate input files and auxiliary files for three types of calculations:

1. [`MOL-CRYSTAL-QMMM`](sec:multiscalesimulations.mol-cryst-qmmm), where a central group of atoms is treated at the quantum-mechanical level, while the remaining atoms are represented as replicas of the quantum region.

2. [`IONIC-CRYSTAL-QMMM`](sec:multiscalesimulations.ionic-cryst-qmmm), where the system is partitioned into the embedding regions described above, and the `PC` and `PC2` atoms are treated at the molecular-mechanics level.

3. A `simple input` preparation mode, which generates point-charge files and assigns `ECP` and `HF` regions.

#### QC charge and multiplicity

Once the system has been partitioned into regions, the total charge and multiplicity of the `QC` region must be determined before generating the input files.

`orca_crystalprep` can automatically assign atomic charges and spins from the oxidation-state and spin information provided in the CIF file. For this purpose, the `_atom_site` loop must contain an `_atom_site_label` entry for each atom:

```orca
loop_
_atom_site_type_symbol
_atom_site_label
_atom_site_fract_x
_atom_site_fract_y
_atom_site_fract_z
Na Na1 0.319 0.750 0.332
Cl Cl1 0.568 0.250 0.192
O  O1 0.580 0.451 0.304
O  O1 0.431 0.250 0.103
O  O1 0.685 0.250 0.066
```

The atom types can then be defined in an `_atom_type_` loop. `orca_crystalprep` uses `_atom_type_oxidation_number` to assign atomic charges and the ORCA-specific `_atom_type_spin` entry to assign atomic spin values.

```orca
loop_
_atom_type_symbol
_atom_type_description
_atom_type_oxidation_number
_atom_type_spin
Na Na1 +1.0 0.0
Cl Cl1 7.0 0.0
O  O1 -2.00 0.0
```

If the CIF file does not contain an `_atom_type` section, atom types can alternatively be defined directly in the `orca_crystalprep` input file using the `Types` block:

```orca
Types
  _atom_type_symbol "_atom_type_description" _atom_type_charge _atom_type_spin
end
```

For example:

```orca
Types
  Na  "Na1"     1.0   0.0
  Cl  "Cl1"    -1.0   0.0
  O   "O0"      0.0   1.0
  O   "O-1"    -1.0   0.5
  O   "O-2"    -2.0   0.0
  Cu  "Cu+2"    2.0   0.5
  Ni  "Ni+3"    3.0   1.5
  Fe  "Fe+3"    3.0   2.5
  Fe  "Fe2a"    2.0   2.0
  Fe  "Fe2b"    2.0  -2.0
end
```

Using the oxidation states and spin information, `orca_crystalprep` automatically estimates the total charge and multiplicity of the `QC` region.

Alternatively, the `QC` charge and multiplicity can be explicitly specified using the keywords `QCCharge` and `QCMult`.

#### Molecular crystal

The molecular crystal approach is the simplest one in terms of `orca_crystalprep` input requirements, since no embedding layers need to be generated.

In this scheme, the entire unit cell is assigned to the `QC` region, while the remaining molecules in the supercell are treated as periodic replicas of this `QC` region. The keyword `DoMolecularFragments true` can be particularly useful in this approach to maximize bond connectivity within the `QC` unit cell and avoid splitting molecules.

Using this approach for the benzene example, `orca_crystalprep` generates a `.MCQMMM.inp` file that can be used together with the generated supercell `.xyz` geometry file.

```orca
%crystalprep
  DoCIF true
  InputCIF "benzene.cif"
  DoSuperCell true
  SuperCellAtoms 5000
  DoMolecularFragments true
  DoMCQMMMInput true
end
```

The generated input contains the atoms of the central unit cell as the QM region:

```orca
!Mol-Crystal-QMMM
#Include Method


%qmmm
#--------Define the Cluster---------
NUnitCellAtoms  24
QMAtoms {0:23} end
#--------Charge Convergence---------
CONV_Charges false
ENFORCETOTALCHARGE true
CHARGE_TOTAL    0
PrintLevel 4
end
#-----------------------------------

*xyzfile  0  1 benzene.cif_5000.xyz
```

#### Ionic Crystal QMMM

For the [IONIC-CRYSTAL-QMMM](sec:multiscalesimulations.ionic-cryst-qmmm) approach, the embedding regions are generated as described above. Therefore, `DoEmbedding true` and the `QC` layer assignment is required.

The user can then specify how the generated layers are assigned to the `QC`, `HF`, `ECP`, `PC`, and `PC2` regions, as well as the electronic representation used for the `HF` and `ECP` regions.

Ionic-Crystal QM/MM calculations require a force field, stored in a `*.prms` file together with a corresponding `.metainfo` file, as described in section {ref}`sec:multiscalesimulations.qmmm.orca`. `orca_crystalprep` generates these files automatically by running `orca_mm -makeff`, which also assigns the point charges for the `PC` and `PC2` regions.

```orca
%crystalprep
  DoCIF true
  InputCIF "NaClO4.cif"
  DoSuperCell true
  SuperCellAtoms 5000

  NewQCCenter Cl 2
    Coordination O 4 1.5
  end

  AutoECPLayer 3
  ExtendAutoECPLayer true

  DoEmbedding true
  DoICQMMMInput true
end
```

In this case, `orca_crystalprep` generates an `.ORCAFF.prms` topology file and a `.pdb` file containing the atom assignments for the different regions.

```orca
!Ionic-Crystal-QMMM
#Include Method


%qmmm
#--------Define the Cluster---------
ORCAFFFilename= "NaClO4.cif_5000.ORCAFF.prms"
Use_QM_InfoFromPDB true
Use_QM3_InfoFromPDB true
ECPLayerECP= "SDD"
#--------Charge Convergence---------
CONV_Charges false
ENFORCETOTALCHARGE true
CHARGE_TOTAL    0
PrintLevel 4
end
#-----------------------------------

*pdbfile -2  1 NaClO4.cif_5000.pdb
```

The regions included in the PDB file are controlled by `orca_crystalprep` input file keywords:

```orca
SetHFAtoms true
SetECPAtoms true
SetPCAtoms true
SetPC2Atoms true
```

The basis set and `ECP` assigned to the `HF` and `ECP` regions can be selected using:

```orca
HFLayerGTO "GTOName"
HFLayerECP "ECPName"
ECPLayerECP "ECPName"
```

Charge neutrality can be handled internally by the Ionic Crystal QMMM approach by enabling the `EnforceTotalCharge true`  option.

#### Simple Input

Finally, when using `DoSimpleInput`, `orca_crystalprep` generates a point-charge representation by assigning charges to the `PC` and `PC2` regions based on the atom types defined either in the CIF file or in the `orca_crystalprep` input. The `QC`, `HF`, and `ECP` regions are included directly in the generated input file.

After the initial charge assignment, the charges can be modified to compensate for the total charge of the `QC` region. This charge correction is enabled by requesting charge neutralization.

##### Charge neutralization

When `Neutralize true` is specified, the keyword `NeutralizingRegion` defines which atoms are modified to compensate for the `QC` charge.

If `NeutralizingRegion AllAtoms` is selected, all atoms except those in the `QC` and `HF` regions are modified to compensate the `QC` charge. Alternatively, `NeutralizingRegion PC2Atoms` modifies only the atoms belonging to the `PC2` region. If no `PC2` region is defined, the `AllAtoms` option is used automatically.

The keyword `NeutralizingScheme` determines how the charge correction is distributed among the selected atoms.

`NeutralizingScheme SCALEQ` (default) scales positive and negative charges differently: positive charges are multiplied by `(1.0 + α)` and negative charges by `(1.0 - α)`, where α is determined to ensure charge neutrality.

`NeutralizingScheme SHIFTQ` adds a constant charge correction `ΔQ` to every atom in the selected neutralization region to ensure charge neutrality.

For example:

```orca
%crystalprep
  DoCIF true
  InputCIF "NaClO4.cif"
  DoSuperCell true
  SuperCellAtoms 5000

  NewQCCenter Cl 2
    Coordination O 4 1.5
  end

  AutoECPLayer 3
  ExtendAutoECPLayer true

  DoEmbedding true
  QCCharge -2
  QCMult 1.0

  DoSimpleInput true
  NeutralizingRegion AllAtoms
end
```

After charge neutralization, `orca_crystalprep` generates the point-charge file and the corresponding ORCA input file containing the `QC` and `ECP` regions.

For the previous example, a `.xyz.pc` file containing 3872 point charges is generated:

```orca
3872
1.000000 -6.333300 10.150000 -4.943200
1.000000 -15.633300 4.350000 -4.943200
1.000000 -15.633300 4.350000 9.856800
1.000000 -15.633300 10.150000 2.456800
1.000000 -6.333300 4.350000 -12.343200
1.000000 -6.333300 4.350000 17.256800
1.000000 -6.333300 15.950000 2.456800
1.000000 2.966700 10.150000 -12.343200
1.000000 2.966700 15.950000 -4.943200
1.000000 -15.633300 -1.450000 -4.943200
1.000000 -15.633300 -1.450000 9.856800
1.000000 -15.633300 10.150000 -4.943200
1.000000 -15.633300 10.150000 9.856800
1.000000 -6.333300 -7.250000 -4.943200
1.000000 -6.333300 -7.250000 9.856800
1.000000 -6.333300 -1.450000 -12.343200
...
```

Additionally, a `.Simple.inp` file is generated, containing the `QC` region and the atoms assigned to the `ECP` region, while referencing the `PC` charges file.

```orca
#!Include Method


%pointcharges "NaClO4.cif_5000_PC.xyz.pc"


*xyz -2  1
Cl 5.282400 1.450000 1.420800
Cl 8.667600 4.350000 5.120800
O  5.394000 2.615800 2.249600
O  8.556000 3.184200 5.949600
O  5.394000 0.284200 2.249600
O  8.556000 5.515800 5.949600
O  4.008300 1.450000 0.762200
O  9.941700 4.350000 4.462200
O  6.370500 1.450000 0.488400
O  7.579500 4.350000 4.188400
Na> 1.0 2.966700 4.350000 2.456800 NewECP "SDD" end
Na> 1.0 -6.333300 4.350000 2.456800 NewECP "SDD" end
Na> 1.0 2.966700 -1.450000 2.456800 NewECP "SDD" end
Na> 1.0 2.966700 4.350000 -4.943200 NewECP "SDD" end
Na> 1.0 2.966700 4.350000 9.856800 NewECP "SDD" end 
Na> 1.0 2.966700 10.150000 2.456800 NewECP "SDD" end
Na> 1.0 12.266700 4.350000 2.456800 NewECP "SDD" end
Na> 1.0 -6.333300 -1.450000 2.456800 NewECP "SDD" end
Na> 1.0 -6.333300 4.350000 -4.943200 NewECP "SDD" end
...
```

### Processing a XYZ supercell

Alternatively to generating input files from a CIF structure, an XYZ file containing a pre-generated supercell can be processed using `DoXYZ true` and specifying the file name with `InputXYZ`.

```orca
%crystalprep
  DoXYZ true
  InputXYZ "4501704.xyz"
end
```

When processing an XYZ supercell, functionalities requiring unit cell parameters are not available. However, the supercell can still be partitioned into embedding layers and regions.

For charge assignment and neutralization procedures, atom types are assigned based on atomic numbers, since atomic labels and crystallographic site information are not available in an XYZ file. Therefore, oxidation states and spin values can only be defined on a per-element basis.


(sec:utilities.crystalprep.keywords)=
### Input keywords

:::{tabularcolumns} \Y{0.20}\Y{0.10}\Y{0.15}\Y{0.55}
:::
(tab:utilitiesvisualization.utilities.crystalprep.spacegroupsymbols)=
:::{flat-table} Hall symbols and Hermann-Mauguin symbols recognized by `orca_crystalprep` for crystallographic space group identification.
:header-rows: 1
:class: longtable
:class: footnotesize

* - Space Group ID
  - Hall symbol
  - Hermann-Mauguin label
* - 1
  - `A 1`, `B 1`, `C 1`, `I 1`, `F 1`, `P 1`
  - `A1`, `B1`, `C1`, `I1`, `F1`, `P1`
* - 2
  - `-A 1`, `-B 1`, `-C 1`, `-I 1`, `-F 1`, `-P 1`
  - `A-1`, `B-1`, `C-1`, `I-1`, `F-1`, `P-1`
* - 3
  - `P 2y`, `P 2`, `P 2x`
  - `P121`, `P112`, `P211`
* - 4
  - `P 2yb`, `P 2c`, `P 2xa`
  - `P1211`, `P1121`, `P2111`
* - 5
  - `C 2y`, `A 2y`, `I 2y`, `A 2`, `B 2`, `I 2`, `B 2x`, `C 2x`, `I 2x`, `F 2`, `F 2x`, `F 2y`
  - `C121`, `A121`, `I121`, `A112`, `B112`, `I112`, `B211`, `C211`, `I211`, `F112`, `F211`, `F121`
* - 6
  - `P -2y`, `P -2`, `P -2x`
  - `P1m1`, `P11m`, `Pm11`
* - 7
  - `P -2yc`, `P -2yac`, `P -2ya`, `P -2a`, `P -2ab`, `P -2b`, `P -2xb`, `P -2xbc`, `P -2xc`
  - `P1c1`, `P1n1`, `P1a1`, `P11a`, `P11n`, `P11b`, `Pb11`, `Pn11`, `Pc11`
* - 8
  - `C -2y`, `A -2y`, `I -2y`, `A -2`, `B -2`, `I -2`, `B -2x`, `C -2x`, `I -2x`, `F -2`, `F -2x`, `F -2y`
  - `Cm`, `Cm:b1`, `Cmb1`, `C1m1`, `Cm:b2`, `Cmb2`, `A1m1`, `Cm:b3`, `Cmb3`, `I1m1`, `Im`, `Cm:c1`, `Cmc1`, `A11m`, `Cm:c2`, `Cmc2`, `B11m`, `Bm`, `Cm:c3`, `Cmc3`, `I11m`, `Cm:a1`, `Cma1`, `Bm11`, `Cm:a2`, `Cma2`, `Cm11`, `Cm:a3`, `Cma3`, `Im11`, `F11m`, `Fm11`, `F1m1`
* - 9
  - `C -2yc`, `A -2yac`, `A -2yab`, `I -2ya`, `A -2ya`, `C -2ybc`, `C -2yac`, `I -2yc`, `A -2a`, `B -2bc`, `B -2ab`, `I -2b`, `B -2b`, `A -2ac`, `A -2ab`, `I -2a`, `B -2xb`, `C -2xbc`, `C -2xac`, `I -2xc`, `C -2xc`, `B -2xbc`, `B -2xab`, `I -2xb`, `F -2d`, `F -2yd`, `F -2xd`
  - `Cc`, `Cc:b1`, `Ccb1`, `C1c1`, `Cc:b2`, `Ccb2`, `A1n1`, `Cc:b3`, `Ccb3`, `I1a1`, `Ia`, `Cc:-b1`, `Cc-b1`, `A1a1`, `Aa`, `Cc:-b2`, `Cc-b2`, `C1n1`, `Cc:-b3`, `Cc-b3`, `I1c1`, `Cc:c1`, `Ccc1`, `A11a`, `Cc:c2`, `B11n`, `Cc:c3`, `Ccc3`, `I11b`, `Ib`, `Cc:-c1`, `Cc-c1`, `B11b`, `Bb`, `Cc:-c2`, `Cc-c2`, `A11n`, `Cc:-c3`, `Cc-c3`, `I11a`, `Cc:a1`, `Cca1`, `Bb11`, `Cc:a2`, `Cca2`, `Cn11`, `Cc:a3`, `Cca3`, `Ic11`, `Cc:-a1`, `Cc-a1`, `Cc11`, `Cc:-a2`, `Cc-a2`, `Bn11`, `Cc:-a3`, `Cc-a3`, `Ib11`, `F11d`, `F1d1`, `Fd11`
* - 10
  - `-P 2y`, `-P 2`, `-P 2x`
  - `P2/m`, `P2/m:b`, `P2/mb`, `P12/m1`, `P2/m:c`, `P2/mc`, `P112/m`, `P2/m:a`, `P2/ma`, `P2/m11`
* - 11
  - `-P 2yb`, `-P 2c`, `-P 2xa`
  - `P21/m`, `P21/m:b`, `P21/mb`, `P121/m1`, `P21/m:c`, `P21/mc`, `P1121/m`, `P21/m:a`, `P21/ma`, `P21/m11`
* - 12
  - `-C 2y`, `-A 2y`, `-I 2y`, `-A 2`, `-B 2`, `-I 2`, `-B 2x`, `-C 2x`, `-I 2x`, `-F 2`, `-F 2x`, `-F 2y`
  - `C2/m`, `C2/m:b1`, `C2/mb1`, `C12/m1`, `C2/m:b2`, `C2/mb2`, `A12/m1`, `A2/m`, `C2/m:b3`, `C2/mb3`, `I12/m1`, `I2/m`, `C2/m:c1`, `C2/mc1`, `A112/m`, `C2/m:c2`, `C2/mc2`, `B112/m`, `B2/m`, `C2/m:c3`, `C2/mc3`, `I112/m`, `C2/m:a1`, `C2/ma1`, `B2/m11`, `C2/m:a2`, `C2/ma2`, `C2/m11`, `C2/m:a3`, `C2/ma3`, `I2/m11`, `F112/m`, `F2/m11`, `F12/m1`
* - 13
  - `-P 2yc`, `-P 2yac`, `-P 2ya`, `-P 2a`, `-P 2ab`, `-P 2b`, `-P 2xb`, `-P 2xbc`, `-P 2xc`
  - `P2/c`, `P2/c:b1`, `P2/cb1`, `P12/c1`, `P2/c:b2`, `P2/cb2`, `P12/n1`, `P2/n`, `P2/c:b3`, `P2/cb3`, `P12/a1`, `P2/a`, `P2/c:c1`, `P2/cc1`, `P112/a`, `P2/c:c2`, `P2/cc2`, `P112/n`, `P2/c:c3`, `P2/cc3`, `P112/b`, `P2/b`, `P2/c:a1`, `P2/ca1`, `P2/b11`, `P2/c:a2`, `P2/ca2`, `P2/n11`, `P2/c:a3`, `P2/ca3`, `P2/c11`
* - 14
  - `-P 2ybc`, `-P 2yn`, `-P 2yab`, `-P 2ac`, `-P 2n`, `-P 2bc`, `-P 2xab`, `-P 2xn`, `-P 2xac`, `-B 2ybc`
  - `P21/c`, `P21/c:b1`, `P21/cb1`, `P121/c1`, `P21/c:b2`, `P21/cb2`, `P121/n1`, `P21/n`, `P21/c:b3`, `P21/cb3`, `P121/a1`, `P21/a`, `P21/c:c1`, `P21/cc1`, `P1121/a`, `P21/c:c2`, `P21/cc2`, `P1121/n`, `P21/c:c3`, `P21/cc3`, `P1121/b`, `P21/b`, `P21/c:a1`, `P21/ca1`, `P21/b11`, `P21/c:a2`, `P21/ca2`, `P21/n11`, `P21/c:a3`, `P21/ca3`, `P21/c11`, `B121/c1`
* - 15
  - `-C 2yc`, `-A 2yac`, `-A 2yab`, `-I 2ya`, `-A 2ya`, `-C 2ybc`, `-C 2yac`, `-I 2yc`, `-A 2a`, `-B 2bc`, `-B 2ab`, `-I 2b`, `-B 2b`, `-A 2ac`, `-A 2ab`, `-I 2a`, `-B 2xb`, `-C 2xbc`, `-C 2xac`, `-I 2xc`, `-C 2xc`, `-B 2xbc`, `-B 2xab`, `-I 2xb`, `F 2ycuw -1c`
  - `C2/c`, `C2/c:b1`, `C2/cb1`, `C12/c1`, `C2/c:b2`, `C2/cb2`, `A12/n1`, `A2/n`, `C2/c:b3`, `C2/cb3`, `I12/a1`, `I2/a`, `C2/c:-b1`, `C2/c-b1`, `A12/a1`, `A2/a`, `C2/c:-b2`, `C2/c-b2`, `C12/n1`, `C2/c:-b3`, `C2/c-b3`, `I12/c1`, `I2/c`, `C2/c:c1`, `C2/cc1`, `A112/a`, `C2/c:c2`, `C2/cc2`, `B112/n`, `B2/n`, `C2/c:c3`, `C2/cc3`, `I112/b`, `I2/b`, `C2/c:-c1`, `C2/c-c1`, `B112/b`, `B2/b`, `C2/c:-c2`, `C2/c-c2`, `A112/n`, `C2/c:-c3`, `C2/c-c3`, `I112/a`, `C2/c:a1`, `C2/ca1`, `B2/b11`, `C2/c:a2`, `C2/ca2`, `C2/n11`, `C2/c:a3`, `C2/ca3`, `I2/c11`, `C2/c:-a1`, `C2/c-a1`, `C2/c11`, `C2/c:-a2`, `C2/c-a2`, `B2/n11`, `C2/c:-a3`, `C2/c-a3`, `I2/b11`, `F12/d1`
* - 16
  - `P 2 2`
  - `P222`
* - 17
  - `P 2c 2`, `P 2a 2a`, `P 2 2b`
  - `P2221`, `P2122`, `P2212`
* - 18
  - `P 2 2ab`, `P 2bc 2`, `P 2ac 2ac`
  - `P21212`, `P22121`, `P21221`
* - 19
  - `P 2ac 2ab`
  - `P212121`
* - 20
  - `C 2c 2`, `A 2a 2a`, `B 2 2b`
  - `C2221`, `C2221S`, `A2122`, `B2212`
* - 21
  - `C 2 2`, `A 2 2`, `B 2 2`
  - `C222`, `A222`, `B222`
* - 22
  - `F 2 2`
  - `F222`
* - 23
  - `I 2 2`
  - `I222`
* - 24
  - `I 2b 2c`
  - `I212121`
* - 25
  - `P 2 -2`, `P -2 2`, `P -2 -2`
  - `Pmm2`, `P2mm`, `Pm2m`
* - 26
  - `P 2c -2`, `P 2c -2c`, `P -2a 2a`, `P -2 2a`, `P -2 -2b`, `P -2b -2`
  - `Pmc21`, `Pcm21`, `P21ma`, `P21am`, `Pb21m`, `Pm21b`
* - 27
  - `P 2 -2c`, `P -2a 2`, `P -2b -2b`
  - `Pcc2`, `P2aa`, `Pb2b`
* - 28
  - `P 2 -2a`, `P 2 -2b`, `P -2b 2`, `P -2c 2`, `P -2c -2c`, `P -2a -2a`
  - `Pma2`, `Pbm2`, `P2mb`, `P2cm`, `Pc2m`, `Pm2a`
* - 29
  - `P 2c -2ac`, `P 2c -2b`, `P -2b 2a`, `P -2ac 2a`, `P -2bc -2c`, `P -2a -2ab`
  - `Pca21`, `Pbc21`, `P21ab`, `P21ca`, `Pc21b`, `Pb21a`
* - 30
  - `P 2 -2bc`, `P 2 -2ac`, `P -2ac 2`, `P -2ab 2`, `P -2ab -2ab`, `P -2bc -2bc`
  - `Pnc2`, `Pcn2`, `P2na`, `P2an`, `Pb2n`, `Pn2b`
* - 31
  - `P 2ac -2`, `P 2bc -2bc`, `P -2ab 2ab`, `P -2 2ac`, `P -2 -2bc`, `P -2ab -2`
  - `Pmn21`, `Pnm21`, `P21mn`, `P21nm`, `Pn21m`, `Pm21n`
* - 32
  - `P 2 -2ab`, `P -2bc 2`, `P -2ac -2ac`
  - `Pba2`, `P2cb`, `Pc2a`
* - 33
  - `P 2c -2n`, `P 2c -2ab`, `P -2bc 2a`, `P -2n 2a`, `P -2n -2ac`, `P -2ac -2n`
  - `Pna21`, `Pbn21`, `P21nb`, `P21cn`, `Pc21n`, `Pn21a`
* - 34
  - `P 2 -2n`, `P -2n 2`, `P -2n -2n`
  - `Pnn2`, `P2nn`, `Pn2n`
* - 35
  - `C 2 -2`, `A -2 2`, `B -2 -2`
  - `Cmm2`, `A2mm`, `Bm2m`
* - 36
  - `C 2c -2`, `C 2c -2c`, `A -2a 2a`, `A -2 2a`, `B -2 -2b`, `B -2b -2`
  - `Cmc21`, `Ccm21`, `A21ma`, `A21am`, `Bb21m`, `Bm21b`
* - 37
  - `C 2 -2c`, `A -2a 2`, `B -2b -2b`
  - `Ccc2`, `A2aa`, `Bb2b`
* - 38
  - `A 2 -2`, `B 2 -2`, `B -2 2`, `C -2 2`, `C -2 -2`, `A -2 -2`
  - `Amm2`, `Bmm2`, `B2mm`, `C2mm`, `Cm2m`, `Am2m`
* - 39
  - `A 2 -2c`, `A 2 -2b`, `B 2 -2c`, `B 2 -2a`, `B -2c 2`, `B -2a 2`, `C -2b 2`, `C -2a 2`, `C -2b -2b`, `C -2a -2a`, `A -2c -2c`, `A -2b -2b`
  - `Abm2`, `Bma2`, `B2cm`, `C2mb`, `Cm2a`, `Ac2m`
* - 40
  - `A 2 -2a`, `B 2 -2b`, `B -2b 2`, `C -2c 2`, `C -2c -2c`, `A -2a -2a`
  - `Ama2`, `Bbm2`, `B2mb`, `C2cm`, `Cc2m`, `Am2a`
* - 41
  - `A 2 -2ac`, `A 2 -2ab`, `B 2 -2bc`, `B 2 -2ab`, `B -2bc 2`, `B -2ab 2`, `C -2bc 2`, `C -2ac 2`, `C -2bc -2bc`, `C -2ac -2ac`, `A -2ac -2ac`, `A -2ab -2ab`
  - `Aba2`, `Bba2`, `B2cb`, `C2cb`, `C2cb`, `Cc2a`, `Ac2a`
* - 42
  - `F 2 -2`, `F -2 2`, `F -2 -2`
  - `Fmm2`, `F2mm`, `Fm2m`
* - 43
  - `F 2 -2d`, `F -2d 2`, `F -2d -2d`
  - `Fdd2`, `F2dd`, `Fd2d`
* - 44
  - `I 2 -2`, `I -2 2`, `I -2 -2`
  - `Imm2`, `I2mm`, `Im2m`
* - 45
  - `I 2 -2c`, `I -2a 2`, `I -2b -2b`
  - `Iba2`, `I2cb`, `Ic2a`
* - 46
  - `I 2 -2a`, `I 2 -2b`, `I -2b 2`, `I -2c 2`, `I -2c -2c`, `I -2a -2a`
  - `Ima2`, `Ibm2`, `I2mb`, `I2cm`, `Ic2m`, `Im2a`
* - 47
  - `-P 2 2`
  - `Pmmm`, `P2/m2/m2/m`
* - 48
  - `P 2 2 -1n`, `-P 2ab 2bc`
  - `Pnnn`, `Pnnn:1`, `Pnnn1`, `PnnnS`, `Pnnn:2`, `Pnnn2`, `PnnnZ`
* - 49
  - `-P 2 2c`, `-P 2a 2`, `-P 2b 2b`
  - `Pccm`, `Pmaa`, `Pbmb`
* - 50
  - `P 2 2 -1ab`, `-P 2ab 2b`, `P 2 2 -1bc`, `-P 2b 2bc`, `P 2 2 -1ac`, `-P 2a 2c`
  - `Pban`, `Pban:1`, `Pban1`, `PbanS`, `Pban:2`, `Pban2`, `PbanZ`, `Pncb`, `Pncb:1`, `Pncb1`, `PncbS`, `Pncb:2`, `Pncb2`, `PncbZ`, `Pcna`, `Pcna:1`, `Pcna1`, `PcnaS`, `Pcna:2`, `Pcna2`, `PcnaZ`
* - 51
  - `-P 2a 2a`, `-P 2b 2`, `-P 2 2b`, `-P 2c 2c`, `-P 2c 2`, `-P 2 2a`
  - `Pmma`, `Pmmb`, `Pbmm`, `Pcmm`, `Pmcm`, `Pmam`
* - 52
  - `-P 2a 2bc`, `-P 2b 2n`, `-P 2n 2b`, `-P 2ab 2c`, `-P 2ab 2n`, `-P 2n 2bc`
  - `Pnna`, `Pnnb`, `Pbnn`, `Pcnn`, `Pncn`, `Pnan`
* - 53
  - `-P 2ac 2`, `-P 2bc 2bc`, `-P 2ab 2ab`, `-P 2 2ac`, `-P 2 2bc`, `-P 2ab 2`
  - `Pmna`, `Pnmb`, `Pbmn`, `Pcnm`, `Pncm`, `Pman`
* - 54
  - `-P 2a 2ac`, `-P 2b 2c`, `-P 2a 2b`, `-P 2ac 2c`, `-P 2bc 2b`, `-P 2b 2ab`
  - `Pcca`, `Pccb`, `Pbaa`, `Pcaa`, `Pbcb`, `Pbab`
* - 55
  - `-P 2 2ab`, `-P 2bc 2`, `-P 2ac 2ac`
  - `Pbam`, `Pmcb`, `Pcma`
* - 56
  - `-P 2ab 2ac`, `-P 2ac 2bc`, `-P 2bc 2ab`
  - `Pccn`, `Pnaa`, `Pbnb`
* - 57
  - `-P 2c 2b`, `-P 2c 2ac`, `-P 2ac 2a`, `-P 2b 2a`, `-P 2a 2ab`, `-P 2bc 2c`
  - `Pbcm`, `Pcam`, `Pmca`, `Pmab`, `Pbma`, `Pcmb`
* - 58
  - `-P 2 2n`, `-P 2n 2`, `-P 2n 2n`
  - `Pnnm`, `Pmnn`, `Pnmn`
* - 59
  - `P 2 2ab -1ab`, `-P 2ab 2a`, `P 2bc 2 -1bc`, `-P 2c 2bc`, `P 2ac 2ac -1ac`, `-P 2c 2a`
  - `Pmmn`, `Pmmn:1`, `Pmmn1`, `PmmnS`, `Pmmn:2`, `Pmmn2`, `PmmnZ`, `Pnmm`, `Pnmm:1`, `Pnmm1`, `PnmmS`, `Pnmm:2`, `Pnmm2`, `PnmmZ`, `Pmnm`, `Pmnm:1`, `Pmnm1`, `PmnmS`, `Pmnm:2`, `Pmnm2`, `PmnmZ`
* - 60
  - `-P 2n 2ab`, `-P 2n 2c`, `-P 2a 2n`, `-P 2bc 2n`, `-P 2ac 2b`, `-P 2b 2ac`
  - `Pbcn`, `Pcan`, `Pnca`, `Pnab`, `Pbna`, `Pcnb`
* - 61
  - `-P 2ac 2ab`, `-P 2bc 2ac`
  - `Pbca`, `P21/b21/c21/a`, `Pcab`
* - 62
  - `-P 2ac 2n`, `-P 2bc 2a`, `-P 2c 2ab`, `-P 2n 2ac`, `-P 2n 2a`, `-P 2c 2n`
  - `Pnma`, `Pmnb`, `Pbnm`, `Pcmn`, `Pmcn`, `Pnam`
* - 63
  - `-C 2c 2`, `-C 2c 2c`, `-A 2a 2a`, `-A 2 2a`, `-B 2 2b`, `-B 2b 2`
  - `Cmcm`, `Ccmm`, `Amma`, `Amam`, `Bbmm`, `Bmmb`
* - 64
  - `-C 2bc 2`, `-C 2ac 2`, `-C 2bc 2bc`, `-C 2ac 2ac`, `-A 2ac 2ac`, `-A 2ab 2ab`, `-A 2 2ac`, `-A 2 2ab`, `-B 2 2bc`, `-B 2 2ab`, `-B 2bc 2`, `-B 2ab 2`
  - `Cmca`, `Cmce`, `Ccmb`, `Abma`, `Acam`, `Bbcm`, `Bmab`
* - 65
  - `-C 2 2`, `-A 2 2`, `-B 2 2`
  - `Cmmm`, `C2/m2/m2/m`, `Ammm`, `A2/m2/m2/m`, `Bmmm`, `B2/m2/m2/m`
* - 66
  - `-C 2 2c`, `-A 2a 2`, `-B 2b 2b`
  - `Cccm`, `Amaa`, `Bbmb`
* - 67
  - `-C 2b 2`, `-C 2a 2`, `-C 2b 2b`, `-C 2a 2a`, `-A 2c 2c`, `-A 2b 2b`, `-A 2 2c`, `-A 2 2b`, `-B 2 2a`, `-B 2 2c`, `-B 2c 2`, `-B 2a 2`
  - `Cmma`, `Cmmb`, `Abmm`, `Acmm`, `Bmcm`, `Bmam`
* - 68
  - `C 2 2 -1bc`, `C 2 2 -1ac`, `-C 2b 2bc`, `-C 2a 2ac`, `-C 2b 2c`, `-C 2a 2c`, `A 2 2 -1ac`, `A 2 2 -1ab`, `-A 2a 2c`, `-A 2a 2b`, `-A 2ac 2c`, `-A 2ab 2b`, `B 2 2 -1bc`, `B 2 2 -1ab`, `-B 2bc 2b`, `-B 2ab 2b`, `-B 2b 2bc`, `-B 2b 2ab`
  - `Ccca`, `Ccca:1`, `Ccca1`, `CccaS`, `Cccb`, `Cccb:1`, `Cccb1`, `CccbS`, `Ccca:2`, `Ccca2`, `CccaZ`, `Cccb:2`, `Cccb2`, `CccbZ`, `Abaa`, `Abaa:1`, `Abaa1`, `AbaaS`, `Acaa`, `Acaa:1`, `Acaa1`, `AcaaS`, `Abaa:2`, `Abaa2`, `AbaaZ`, `Acaa:2`, `Acaa2`, `AcaaZ`, `Bbcb`, `Bbcb:1`, `Bbcb1`, `BbcbS`, `Bbab`, `Bbab:1`, `Bbab1`, `BbabS`, `Bbcb:2`, `Bbcb2`, `BbcbZ`, `Bbab:2`, `Bbab2`, `BbabZ`
* - 69
  - `-F 2 2`
  - `Fmmm`, `F2/m2/m2/m`
* - 70
  - `F 2 2 -1d`, `-F 2uv 2vw`
  - `Fddd`, `Fddd:1`, `Fddd1`, `FdddS`, `Fddd:2`, `Fddd2`, `FdddZ`
* - 71
  - `-I 2 2`
  - `Immm`, `I2/m2/m2/m`
* - 72
  - `-I 2 2c`, `-I 2a 2`, `-I 2b 2b`
  - `Ibam`, `Imcb`, `Icma`
* - 73
  - `-I 2b 2c`, `-I 2a 2b`
  - `Ibca`, `Icab`
* - 74
  - `-I 2b 2`, `-I 2a 2a`, `-I 2c 2c`, `-I 2 2b`, `-I 2 2a`, `-I 2c 2`
  - `Imma`, `Immb`, `Ibmm`, `Icmm`, `Imcm`, `Imam`
* - 75
  - `P 4`
  - `P4`
* - 76
  - `P 4w`
  - `P41`
* - 77
  - `P 4c`
  - `P42`
* - 78
  - `P 4cw`
  - `P43`
* - 79
  - `I 4`
  - `I4`
* - 80
  - `I 4bw`
  - `I41`
* - 81
  - `P -4`
  - `P-4`
* - 82
  - `I -4`
  - `I-4`
* - 83
  - `-P 4`
  - `P4/m`
* - 84
  - `-P 4c`
  - `P42/m`
* - 85
  - `P 4ab -1ab`, `-P 4a`
  - `P4/n`, `P4/n:1`, `P4/n1`, `P4/nS`, `P4/n:2`, `P4/n2`, `P4/nZ`
* - 86
  - `P 4n -1n`, `-P 4bc`
  - `P42/n`, `P42/n:1`, `P42/n1`, `P42/nS`, `P42/n:2`, `P42/n2`, `P42/nZ`
* - 87
  - `-I 4`
  - `I4/m`
* - 88
  - `I 4bw -1bw`, `-I 4ad`
  - `I41/a`, `I41/a:1`, `I41/a1`, `I41/aS`, `I41/a:2`, `I41/a2`, `I41/aZ`
* - 89
  - `P 4 2`
  - `P422`
* - 90
  - `P 4ab 2ab`
  - `P4212`
* - 91
  - `P 4w 2c`
  - `P4122`
* - 92
  - `P 4abw 2nw`
  - `P41212`
* - 93
  - `P 4c 2`
  - `P4222`
* - 94
  - `P 4n 2n`
  - `P42212`
* - 95
  - `P 4cw 2c`
  - `P4322`
* - 96
  - `P 4nw 2abw`
  - `P43212`
* - 97
  - `I 4 2`
  - `I422`
* - 98
  - `I 4bw 2bw`
  - `I4122`
* - 99
  - `P 4 -2`
  - `P4mm`
* - 100
  - `P 4 -2ab`
  - `P4bm`
* - 101
  - `P 4c -2c`
  - `P42cm`
* - 102
  - `P 4n -2n`
  - `P42nm`
* - 103
  - `P 4 -2c`
  - `P4cc`
* - 104
  - `P 4 -2n`
  - `P4nc`
* - 105
  - `P 4c -2`
  - `P42mc`
* - 106
  - `P 4c -2ab`
  - `P42bc`
* - 107
  - `I 4 -2`
  - `I4mm`
* - 108
  - `I 4 -2c`
  - `I4cm`
* - 109
  - `I 4bw -2`
  - `I41md`
* - 110
  - `I 4bw -2c`
  - `I41cd`
* - 111
  - `P -4 2`
  - `P-42m`
* - 112
  - `P -4 2c`
  - `P-42c`
* - 113
  - `P -4 2ab`
  - `P-421m`
* - 114
  - `P -4 2n`
  - `P-421c`
* - 115
  - `P -4 -2`
  - `P-4m2`
* - 116
  - `P -4 -2c`
  - `P-4c2`
* - 117
  - `P -4 -2ab`
  - `P-4b2`
* - 118
  - `P -4 -2n`
  - `P-4n2`
* - 119
  - `I -4 -2`
  - `I-4m2`
* - 120
  - `I -4 -2c`
  - `I-4c2`
* - 121
  - `I -4 2`
  - `I-42m`
* - 122
  - `I -4 2bw`
  - `I-42d`
* - 123
  - `-P 4 2`
  - `P4/mmm`, `P4/m2/m2/m`
* - 124
  - `-P 4 2c`
  - `P4/mcc`
* - 125
  - `P 4 2 -1ab`, `-P 4a 2b`
  - `P4/nbm`, `P4/nbm:1`, `P4/nbm1`, `P4/nbmS`, `P4/nbm:2`, `P4/nbm2`, `P4/nbmZ`
* - 126
  - `P 4 2 -1n`, `-P 4a 2bc`
  - `P4/nnc`, `P4/nnc:1`, `P4/nnc1`, `P4/nncS`, `P4/nnc:2`, `P4/nnc2`, `P4/nncZ`
* - 127
  - `-P 4 2ab`
  - `P4/mbm`
* - 128
  - `-P 4 2n`
  - `P4/mnc`
* - 129
  - `P 4ab 2ab -1ab`, `-P 4a 2a`
  - `P4/nmm`, `P4/nmm:1`, `P4/nmm1`, `P4/nmmS`, `P4/n21/m2/m`, `P4/nmm:2`, `P4/nmm2`, `P4/nmmZ`
* - 130
  - `P 4ab 2n -1ab`, `-P 4a 2ac`
  - `P4/ncc`, `P4/ncc:1`, `P4/ncc1`, `P4/nccS`, `P4/ncc:2`, `P4/ncc2`, `P4/nccZ`
* - 131
  - `-P 4c 2`
  - `P42/mmc`
* - 132
  - `-P 4c 2c`
  - `P42/mcm`
* - 133
  - `P 4n 2c -1n`, `-P 4ac 2b`
  - `P42/nbc`, `P42/nbc:1`, `P42/nbc1`, `P42/nbcS`, `P42/nbc:2`, `P42/nbc2`, `P42/nbcZ`
* - 134
  - `P 4n 2 -1n`, `-P 4ac 2bc`
  - `P42/nnm`, `P42/nnm:1`, `P42/nnm1`, `P42/nnmS`, `P42/nnm:2`, `P42/nnm2`, `P42/nnmZ`
* - 135
  - `-P 4c 2ab`
  - `P42/mbc`
* - 136
  - `-P 4n 2n`
  - `P42/mnm`
* - 137
  - `P 4n 2n -1n`, `-P 4ac 2a`
  - `P42/nmc`, `P42/nmc:1`, `P42/nmc1`, `P42/nmcS`, `P42/nmc:2`, `P42/nmc2`, `P42/nmcZ`
* - 138
  - `P 4n 2ab -1n`, `-P 4ac 2ac`
  - `P42/ncm`, `P42/ncm:1`, `P42/ncm1`, `P42/ncmS`, `P42/ncm:2`, `P42/ncm2`, `P42/ncmZ`
* - 139
  - `-I 4 2`, `-F 4 2`
  - `I4/mmm`, `I4/m2/m2/m`, `F4/m2/m2/m`, `F4/mmm`
* - 140
  - `-I 4 2c`
  - `I4/mcm`
* - 141
  - `I 4bw 2bw -1bw`, `-I 4bd 2`
  - `I41/amd`, `I41/amd:1`, `I41/amd1`, `I41/amdS`, `I41/amd:2`, `I41/amd2`, `I41/amdZ`
* - 142
  - `I 4bw 2aw -1bw`, `-I 4bd 2c`
  - `I41/acd`, `I41/acd:1`, `I41/acd1`, `I41/acdS`, `I41/acd:2`, `I41/acd2`, `I41/acdZ`
* - 143
  - `P 3`
  - `P3`
* - 144
  - `P 31`
  - `P31`
* - 145
  - `P 32`
  - `P32`
* - 146
  - `R 3`, `P 3*`
  - `R3`, `R3:H`, `R3H`, `R3:R`, `R3R`
* - 147
  - `-P 3`
  - `P-3`
* - 148
  - `-R 3`, `-P 3*`
  - `R-3`, `R-3:H`, `R-3H`, `R-3:R`, `R-3R`
* - 149
  - `P 3 2`
  - `P312`
* - 150
  - `P 3 2"`
  - `P321`
* - 151
  - `P 31 2c (0 0 1)`, `P 31 2 (0 0 4)`
  - `P3112`
* - 152
  - `P 31 2"`
  - `P3121`
* - 153
  - `P 32 2c (0 0 -1)`, `P 32 2 (0 0 2)`
  - `P3212`
* - 154
  - `P 32 2"`
  - `P3221`
* - 155
  - `R 3 2"`, `P 3* 2`
  - `R32`, `R32:H`, `R32H`, `R32:R`, `R32R`
* - 156
  - `P 3 -2"`
  - `P3m1`
* - 157
  - `P 3 -2`
  - `P31m`
* - 158
  - `P 3 -2"c`
  - `P3c1`
* - 159
  - `P 3 -2c`
  - `P31c`
* - 160
  - `R 3 -2"`, `P 3* -2`, `T 3 -2"`
  - `R3m`, `R3m:H`, `R3mH`, `R3m:R`, `R3mR`, `R3mHR`
* - 161
  - `R 3 -2"c`, `P 3* -2n`
  - `R3c`, `R3c:H`, `R3cH`, `R3c:R`, `R3cR`
* - 162
  - `-P 3 2`
  - `P-31m`
* - 163
  - `-P 3 2c`
  - `P-31c`
* - 164
  - `-P 3 2"`
  - `P-3m1`, `P-32/m1`
* - 165
  - `-P 3 2"c`
  - `P-3c1`
* - 166
  - `-R 3 2"`, `-P 3* 2`
  - `R-3m`, `R-32/m`, `R-3m:H`, `R-3mH`, `R-32/m:H`, `R-32/mH`, `R-3m:R`, `R-3mR`, `R-32/m:R`, `R-32/mR`
* - 167
  - `-R 3 2"c`, `-P 3* 2n`
  - `R-3c`, `R-3c:H`, `R-3cH`, `R-3c:R`, `R-3cR`
* - 168
  - `P 6`
  - `P6`
* - 169
  - `P 61`
  - `P61`
* - 170
  - `P 65`
  - `P65`
* - 171
  - `P 62`
  - `P62`
* - 172
  - `P 64`
  - `P64`
* - 173
  - `P 6c`
  - `P63`
* - 174
  - `P -6`
  - `P-6`
* - 175
  - `-P 6`
  - `P6/m`
* - 176
  - `-P 6c`
  - `P63/m`
* - 177
  - `P 6 2`
  - `P622`
* - 178
  - `P 61 2 (0 0 -1)`, `P 61 2 (0 0 5)`
  - `P6122`
* - 179
  - `P 65 2 (0 0 1)`
  - `P6522`
* - 180
  - `P 62 2c (0 0 1)`, `P 62 2 (0 0 4)`
  - `P6222`
* - 181
  - `P 64 2c (0 0 -1)`, `P 64 2 (0 0 2)`
  - `P6422`
* - 182
  - `P 6c 2c`
  - `P6322`
* - 183
  - `P 6 -2`
  - `P6mm`
* - 184
  - `P 6 -2c`
  - `P6cc`
* - 185
  - `P 6c -2`
  - `P63cm`
* - 186
  - `P 6c -2c`
  - `P63mc`
* - 187
  - `P -6 2`
  - `P-6m2`
* - 188
  - `P -6c 2`
  - `P-6c2`
* - 189
  - `P -6 -2`
  - `P-62m`
* - 190
  - `P -6c -2c`
  - `P-62c`
* - 191
  - `-P 6 2`
  - `P6/mmm`, `P6/m2/m2/m`
* - 192
  - `-P 6 2c`
  - `P6/mcc`
* - 193
  - `-P 6c 2`
  - `P63/mcm`
* - 194
  - `-P 6c 2c`
  - `P63/mmc`, `P63/m2/m2/c`
* - 195
  - `P 2 2 3`
  - `P23`
* - 196
  - `F 2 2 3`
  - `F23`
* - 197
  - `I 2 2 3`
  - `I23`
* - 198
  - `P 2ac 2ab 3`
  - `P213`
* - 199
  - `I 2b 2c 3`
  - `I213`
* - 200
  - `-P 2 2 3`
  - `Pm-3`, `P2/m-3`, `Pm3`
* - 201
  - `P 2 2 3 -1n`, `-P 2ab 2bc 3`
  - `Pn-3`, `Pn-3:1`, `Pn-31`, `Pn-3S`, `Pn3`, `Pn-3:2`, `Pn-32`, `Pn-3Z`
* - 202
  - `-F 2 2 3`
  - `Fm-3`, `F2/m-3`, `Fm3`
* - 203
  - `F 2 2 3 -1d`, `-F 2uv 2vw 3`
  - `Fd-3`, `Fd-3:1`, `Fd-31`, `Fd-3S`, `Fd3`, `Fd-3:2`, `Fd-32`, `Fd-3Z`
* - 204
  - `-I 2 2 3`
  - `Im-3`, `I2/m-3`, `Im3`
* - 205
  - `-P 2ac 2ab 3`
  - `Pa-3`, `Pa3`
* - 206
  - `-I 2b 2c 3`
  - `Ia-3`, `Ia3`
* - 207
  - `P 4 2 3`
  - `P432`
* - 208
  - `P 4n 2 3`
  - `P4232`
* - 209
  - `F 4 2 3`
  - `F432`
* - 210
  - `F 4d 2 3`
  - `F4132`
* - 211
  - `I 4 2 3`
  - `I432`
* - 212
  - `P 4acd 2ab 3`
  - `P4332`
* - 213
  - `P 4bd 2ab 3`
  - `P4132`
* - 214
  - `I 4bd 2c 3`
  - `I4132`
* - 215
  - `P -4 2 3`
  - `P-43m`
* - 216
  - `F -4 2 3`
  - `F-43m`
* - 217
  - `I -4 2 3`
  - `I-43m`
* - 218
  - `P -4n 2 3`
  - `P-43n`
* - 219
  - `F -4c 2 3`, `F -4a 2 3`
  - `F-43c`
* - 220
  - `I -4bd 2c 3`
  - `I-43d`
* - 221
  - `-P 4 2 3`
  - `Pm-3m`, `P4/m-32/m`, `Pm3m`
* - 222
  - `P 4 2 3 -1n`, `-P 4a 2bc 3`
  - `Pn-3n`, `Pn-3n:1`, `Pn-3n1`, `Pn-3nS`, `Pn-3n:2`, `Pn-3n2`, `Pn-3nZ`
* - 223
  - `-P 4n 2 3`
  - `Pm-3n`, `P2/m-3n`, `Pm3n`
* - 224
  - `P 4n 2 3 -1n`, `-P 4bc 2bc 3`
  - `Pn-3m`, `Pn-3m:1`, `Pn-3m1`, `Pn-3mS`, `Pn3m`, `Pn-3m:2`, `Pn-3m2`, `Pn-3mZ`
* - 225
  - `-F 4 2 3`
  - `Fm-3m`, `F4/m-32/m`, `Fm3m`
* - 226
  - `-F 4c 2 3`, `-F 4a 2 3`
  - `Fm-3c`, `F2/m-3c`, `Fm3c`
* - 227
  - `F 4d 2 3 -1d`, `-F 4vw 2vw 3`
  - `Fd-3m`, `Fd-3m:1`, `Fd-3m1`, `Fd-3mS`, `Fd3m`, `Fd-3m:2`, `Fd-3m2`, `Fd-3mZ`
* - 228
  - `F 4d 2 3 -1cd`, `F 4d 2 3 -1ad`, `-F 4cvw 2vw 3`, `-F 4ud 2vw 3`
  - `Fd-3c`, `Fd-3c:1`, `Fd-3c1`, `Fd-3cS`, `Fd3c`, `Fd-3c:2`, `Fd-3c2`, `Fd-3cZ`
* - 229
  - `-I 4 2 3`
  - `Im-3m`, `I4/m-32/m`, `Im3m`
* - 230
  - `-I 4bd 2c 3`
  - `Ia-3d`, `Ia3d`
:::

:::{tabularcolumns} \Y{0.20}\Y{0.10}\Y{0.15}\Y{0.55}
:::
(tab:utilitiesvisualization.utilities.crystalprep.keywords)=
:::{flat-table} List of options in the `%crystalprep` input block.
:header-rows: 1
:class: longtable
:class: footnotesize

* - Option
  - Type
  - Default
  - Description
* - `PrintLevel`
  - Integer
  - `1`
  - Verbose output control for automated fragmentation.
* - `DoCIF`
  - Boolean
  - `false`
  - Select CIF input file.
* - `DoXYZ`
  - Boolean
  - `false`
  - Select XYZ input file.
* - `InputCIF`
  - String
  - `None`
  - CIF filename.
* - `InputXYZ`
  - String
  - `None`
  - XYZ filename.
* - `SpaceGroupNumber`
  - Integer
  - 
  - (Re) Define space group.
* - `HMSymbol`
  - String
  - 
  - (Re) Define Hermann-Mauguin symbol.
* - `HallSymbol`
  - String
  - 
  - (Re) Define Hall symbol.
* - `DoSymmetryOperations`
  - Boolean
  - 
  - (Re) assign unit cell symmetry operations from internal data base.
* - `Types  End`
  - ORCA Block
  - 
  - Define atom types, oxidation states and spin. See example.
* - `DoMolecularFragments`
  - Boolean
  - false
  - Maximize connectivity in unit cell.
* - `DoSuperCell`
  - Boolean
  - false
  - Generate a SuperCell.
* - `SCDimension`
  - String
  - ""
  - Requested amount of unit cell replications in a,b, and c directions. Format should be "axbxc".
* - `SuperCellAtoms`
  - Integer
  - 0
  - Alternative way to request superCell size based on minimum amount of atoms.
* - `DoSymmetricSC`
  - Boolean
  - false
  - Symmetrize the SuperCell amount of unit cell replications in a,b, and c around 0.
* - `DoHemisphereSC`
  - Boolean
  - false
  - Cut SuperCell to a hemisphere.  
* - `NewQCCenter Coordination End`
  - ORCA Block
  - 
  - Define automatic `QC` center and ligands. See example.
* - `AutoECPLayer`
  - Integer
  - 0
  - Automatically generate `ECP` layers around `QC` region created by `NewQCCenter` block.
* - `ExtendAutoECPLayer`
  - Boolean
  - false
  - Extend `AutoECPLayer` to include bonded atoms.
* - `QCCharge`
  - float
  - 0.0
  - Define charge of `QC` region.
* - `QCMult`
  - float
  - 0.0
  - Define multiplicity of `QC` region.
* - `DoEmbedding`
  - Boolean
  - false
  - Enable Embedding Cluster generation.
* - `LoadQCCluster`
  - Boolean
  - false
  - Load `QC` cluster from an XYZ file.
* - `InputQCXYZ`
  - String
  - ""
  - `InputQCXYZ` filename.
* - `NQCAtoms`
  - Integer
  - 0
  - Amount of manual assignment of atoms to `QC` regions.
* - `QCAtoms`
  - Integer List
  - 
  - Atomic indexes of manual assignment of `QC` region.
* - `NHFAtoms`
  - Integer
  - 0
  - Amount of manual assignment of atoms to `HF` regions.
* - `HFAtoms`
  - Integer List
  - 
  - Atomic indexes of manual assignment of `HF` region.  
* - `NECPAtoms`
  - Integer
  - 0
  - Amount of manual assignment of atoms to `ECP` regions.
* - `ECPAtoms`
  - Integer List
  - 
  - Atomic indexes of manual assignment of `ECP` region.
* - `NPCAtoms`
  - Integer
  - 0
  - Amount of manual assignment of atoms to `PC` regions.
* - `PCAtoms`
  - Integer List
  - 
  - Atomic indexes of manual assignment of `PC` region.    
* - `DoLayers`
  - Boolean
  - false
  - Enable automatic layer generation.
* - `ShiftOrigin`
  - Boolean
  - false
  - Enable manual selection of layer origin.
* - `ChosenAtom`
  - integer
  - 
  - Atom index for `ShiftOrigin`.
* - `QCLayers`
  - integer
  - 1
  - Amount of layer to be assigned to `QC` region.
* - `HFLayers`
  - integer
  - 0
  - Amount of layer to be assigned to `HF` region.
* - `ECPLayers`
  - integer
  - 1
  - Amount of layer to be assigned to `ECP` region.
* - `PCLayers`
  - integer
  - 0
  - Amount of layer to be assigned to `PC` region.    
* - `RadIncCutLayers`
  - double
  - 
  - Constant Radii increment to cut crystal in layers.
* - `CellVolumeFraction`
  - double
  - 
  - Volume fraction increment to cut crystal in layers.
* - `Reorder`
  - Boolean
  - true
  - Reorder atom indexes based on final region assignation QC<HF<ECP<PC<PC2
* - `Neutralize`
  - Boolean
  - false
  - Neutralize `QC` charge with a selected region for `DoSimpleInput`
* - `NeutralizingRegion`
  - ALLATOMS/PC2Atoms
  - ALLATOMS
  - Region to modify charges for neutralization.
* - `NeutralizingScheme`
  - SCALEQ/SHIFTQ
  - SCALEQ
  - Method to modify charges for neutralization.
* - `NeutralizingThresh`
  - float
  - 1e-8
  - Neutralization threshold.    
* - `DoSimpleInput`
  - Boolean
  - false
  - Generate Simple embedding input files
* - `DoICQMMMInput`
  - Boolean
  - false
  - Generate [IONIC-CRYSTAL-QMMM](sec:multiscalesimulations.ionic-cryst-qmmm) input files.
* - `DoMCQMMMInput`
  - Boolean
  - false
  - Generate [MOL-CRYSTAL-QMMM](sec:multiscalesimulations.mol-cryst-qmmm) input files.
* - `SetHFAtoms`
  - Boolean
  - false
  - Set `HF` region selection for generated [IONIC-CRYSTAL-QMMM](sec:multiscalesimulations.ionic-cryst-qmmm) input files.
* - `SetECPAtoms`
  - Boolean
  - false
  - Set `ECP` region selection for generated [IONIC-CRYSTAL-QMMM](sec:multiscalesimulations.ionic-cryst-qmmm) input files.
* - `SetPCAtoms`
  - Boolean
  - false
  - Set `PC` region selection for generated [IONIC-CRYSTAL-QMMM](sec:multiscalesimulations.ionic-cryst-qmmm) input files.
* - `SetPC2Atoms`
  - Boolean
  - false
  - Set `PC2` region selection for generated [IONIC-CRYSTAL-QMMM](sec:multiscalesimulations.ionic-cryst-qmmm) input files.
* - `HFLayerGTO`
  - String
  - "LANL2DZ"
  - Requested HF GTO type.
* - `HFLayerECP`
  - String
  - "HayWadt"
  - Requested HF ECP type.
* - `ECPLayerECP`
  - String
  - "SDD"
  - Requested ECP region ECP type.
:::
