```{index} MM, Molecular Mechanics
```

(sec:modelchemistries.mm.orca)=
# Molecular Mechanics

Since version 4.2 ORCA features its own independent Molecular Mechanics (MM) implementation.

The minimum input necessary for an MM treatment looks as follows.

```orca
!MM
%mm
 ORCAFFFilename "UBQ.ORCAFF.prms"
end
```

In this section we discuss usage of MM as well as basic keywords and options, i.e.

-   with which other features MM calculations can be combined

-   the basic structure of the ORCA Force Field File,

-   which force fields are supported,

-   how to generate the ORCA Force Field File,

-   how to manipulate the ORCA Force Field File,

-   how to speed up MM calculations,

-   further MM options and keywords.

Further options important for QM/MM calculations will be discussed in
section {ref}`sec:multiscalesimulations.qmmm.orca`.

## Combining the MM module with other ORCA Features

Molecular mechanics was introduced as a prerequisite for multiscale simulations within ORCA. But MM calculations 
can also be used as a standalone, e.g. for cheap preoptomizations.

Possible ORCA features are:

-   **Single Point Calculations**: Simple MM calculations as well as [QM/MM calculations](sec:multiscalesimulations.qmmm.orca)

-   **Optimization**: Use all kinds of [geometry optimizations](sec:structurereactivity.optimization)
    with all kinds of
    constraints, TS optimization, relaxed surface scans, and the ScanTS
    feature. Use the L-Opt and L-OptH features including the combination
    of all kinds of fragment optimizations (fix fragments, relax
    fragments, relax only specific elements in fragments, treat a
    fragment as a rigid body).

-   **Transition States and Minimum Energy Paths**: Bond breaking and bond forming are not possible using MM methods, 
    but conformational changes or dispersion driven reactions can be studied on MM-level only. 
    For such tasks ORCA [Nudged-Elastic Band method](sec:structurereactivity.optimization.neb) can be used.

-   **Conformational Searches**: Conformational Searches can be run with ORCA's [GOAT](sec:structurereactivity.GOAT) module.

-   **Frequency Calculations**: Use regular [frequency calculations](sec:structurereactivity.frequencies). If required, ORCA automatically
    switches on the {ref}`sec:structurereactivity.geomopt.partialhess`
    (PHVA) {cite}`li2002theor` calculation. (not tested for `IONIC-CRYSTAL-QMMM`)

-   **Molecular Dynamics**: Use the [Molecular Dynamics](sec:moldyn) (MD) module for Born-Oppenheimer MD
    (BOMD) with MM.

:::{Important}

[Active regions](sec:multiscalesimulations.qmmm-active) can also be defined for MM calculations. They have to be [defined](sec:multiscalesimulations.qmmm-regions) via the `%qmmm` block.
:::

(sec:modelchemistries.mm-orcaforcefield)=
## Molecular Mechanics Force Field in ORCA

For the MM part of the QM/MM calculation force-field parameters are
necessary. ORCA has its own parameter file format (ORCA force field
file - ORCAFF.prms), which includes the atom specific parameters for
nonbonded interactions:

-   partial charge

-   LJ coefficients

and parameters for bonded interactions:

-   bonds

-   angles

-   Urey-Bradley terms

-   dihedrals

-   impropers

-   CMAP terms (cross-terms for backbone, currently not used)

Individual parameters, like e.g. atomic charge, equilibrium bond length
and force constant, \..., can be conveniently modified directly within
the ORCA Force Field File.

### Supported Force Field Types

For the MM part of the QM/MM calculation force field parameters are
necessary. ORCA has its own force field file format (stored in files called
`basename.ORCAFF.prms`), which is used internally. 
ORCA provides tools to convert other popular force fields into the ORCA force field file format.
Currently, the following formats are supported to be converted to the ORCA
force field file format:

-   **CHARMM psf files**:   protein structure file from the CHARMM force field. The psf files
    can be easily prepared with the popular molecular visualizer
    [VMD](https://www.ks.uiuc.edu/Research/vmd/), together with its
    extensions
    ([psfgen](https://www.ks.uiuc.edu/Research/vmd/plugins/psfgen/),
    [QwikMD](http://www.ks.uiuc.edu/Research/qwikmd/),
    [fftk](http://www.ks.uiuc.edu/Research/vmd/plugins/fftk/), which
    works together with ORCA ). The psf file
    contains information on the atom types and on the bonded interactions of
    all atoms. It does, however, not contain the parameters that belong to
    these interactions. These parameteres are stored in specific files,
    often ending with prm, but also par or str. The CHARMM parameter files
    come with VMD installation, can be directly
    [downloaded](http://mackerell.umaryland.edu/charmm_ff.shtml).

-   **AMBER prmtop files**:   topology files from the AMBER force field. Tutorials on how to
    generate AMBER prmtop files (for standard and non-standard
    molecules) can be found [here](https://ambermd.org/tutorials/).

-   **Open Force Field**:   xml files from the [openforcefield
    initiative](http://openforcefield.org/). With the openff-toolkit
    xml topology files (compatible with the AMBER force field) can
    be easily generated for small and medium-sized non-standard
    molecules. For a tutorial see
    [here](https://github.com/openforcefield/openff-toolkit/blob/master/examples/using_smirnoff_with_amber_protein_forcefield/BRD4_inhibitor_benchmark.ipynb).

-   **Simple force field** for small to medium-sized molecules:   Alternatively, the orca_mm module can generate a simple
    approximate ORCAFF.prms file. For more options,
    see {ref}`sec:modelchemistries.mm-orcaforcefield-makeff`.

This concept has the following advantages:

-   Modification of force field parameters:   Atom and bond specific parameters can be easily modified within
    the ORCA force field file, allowing the user maximum flexibility
    in modifying the force field, which might be particularly useful
    for chemical systems like transition metal complexes.

-   Standard and Non-Standard Ligands:   Ligands can be easily and flexibly exchanged or added to the
    system, see {ref}`sec:modelchemistries.mm-orcaforcefield.prms`.

(sec:modelchemistries.mm-orcaforcefield.prms)=
### How to generate and manipulate the ORCA Force Field File

Once a ORCAFF.prms file is available, it can be manipulated, i.e. split
up into several parts for individual molecules, new ORCAFF.prms files
can be generated for non-standard molecules, and individual ORCAFF.prms
files can be merged, as described in the following:

(sec:modelchemistries.mm-orcaforcefield.prms-convff)=
#### Conversion from other formats to ORCAFF.prms: convff

The orca_mm module can convert psf and prm files (CHARMM), prmtop files
(AMBER) or xml files (open force field from the openff toolkit,
compatible to AMBER) to the ORCAFF file with the -convff flag. Input
options are:

```orca
orca_mm -convff <optional:-verbose> <FFInput> <PSFFILE> <PRMFILE(S)>

Keywords:
          <FFInput> = -CHARMM
          <FFInput> = -AMBER
          <FFInput> = -OPENMM
```

For CHARMM topologies, when a psf file is available for a system with
standard residues, prepared by e.g. QwikMD, psfgen or other vmd tools,
the conversion needs the psf plus the prm files as input:

```orca
CHARMM example:
orca_mm -convff -CHARMM 1C1E.psf par_all36_prot.prm toppar_water_ions_namd.str
```

ORCA can also convert Amber topologies to the ORCAFF file. Here, only
the prmtop file is required:

```orca
AMBER example:
orca_mm -convff -AMBER complex.prmtop
```

ORCA can also convert xml files from the openff toolkit (AMBER
compatible) to the ORCAFF file. Here, only the xml file is required:

```orca
OPENFF example:
orca_mm -convff -OPENMM complex.xml
```

#### Divide a force field file: splitff

If a ORCAFF.prms file should be subdivided into several files, e.g. if
the psf file stems from QWikMD with non-standard molecules included,
e.g. a ligand. In that case first the parameters of the ligand are split
from the remaining system, next the ligand needs to be protonated, then
a simple ORCAFF.prms file is generated via orca_mm's makeff option, and
finally the ligand's new ORCAFF.prms file is added to the main systems
file via the above described mergeff option. Note that the file can only
be split into files for nonbonded fragments.

Input options:

```orca
orca_mm -splitff <optional:-verbose> <ORCAFFFILE> <A1> <optional:A2> ... 

Keywords:

          <ORCAFFFILE>  = ORCA forcefield file.
          <A1>          = Atom number of first atom of fragment that should belong 
                           to a new ORCA forcefield file
          <A2>          = Atom number of first atom of fragment that should belong 
                           to a new ORCA forcefield file
          ...           = More split atoms possible
          Note that atoms start counting at 1.
          
Example:
orca_mm -splitff 1C1E_substrate_noH.ORCAFF.prms 7208
```

:::{Important}
The atom indices passed to `orca_mm` will start from 1!
:::

#### Merge force field files: mergeff

If several ORCAFF.prms files are available and should be merged for an
ORCA calculation, e.g. for a standard plus a non-standard molecule.

Input options:

```orca
orca_mm -mergeff <optional:-verbose> <ORCAFFFILE1> <ORCAFFFILE2> ... 

Keywords:

          <ORCAFFFILE1>   = First ORCA forcefield file
          <ORCAFFFILE2>   = Second ORCA forcefield file
          ...             = More ORCA forcefield files possible
          
Example:
orca_mm -mergeff 1C1E.ORCAFF.prms substrate_withH.ORCAFF.prms
```

#### Repeat force field files: repeatff

In case the same ORCAFF.prms file needs to be repeated multiple times,
the repeatff functionality is available.

Input options:

```orca
orca_mm -repeatff <optional:-verbose> <ORCAFFFILE> <A>
          <ORCAFFFILE>      = ORCA forcefield file.
          <A>               = Factor (integer) defining how often this forcefield file should be repeated.
          
Example:
orca_mm -mergeff methanol.ORCAFF.prms 580
```

This feature can be useful e.g. in the case of solvating a molecule,
i.e. adding multiple copies of a solvent to a solute. First the solvent
can be repeated N times, and subsequently the solute's prms file can be
merged together with the solvent prms file.

#### Divide a PDB file: splitpdb

When splitting a ORCAFF.prms file, also splitting of the pdb file is
required. The file can be split into an arbitrary number of individual
files.

This can be useful together with the splitff command.

Input options:

```orca
orca_mm -splitpdb <optional:-verbose> <PDBFILE> <A1> <optional:A2> ... 

Keywords:

          <PDBFILE> = PDB file.
          <A1>      = Atom number of first atom of fragment that should belong 
                       to a new ORCA forcefield file
          <A2>      = Atom number of first atom of fragment that should belong 
                       to a new ORCA forcefield file
          ...       = More split atoms possible
          Note that atoms start counting at 1.
          
Example:
orca_mm -splitpdb 1C1E_substrate_noH.pdb 7208
```

#### Merge PDB files: mergepdb

If several PDB files are available and need to be merged for an ORCA
calculation, e.g. a protein and a ligand or multiple ligands, or a
ligand that was first removed from a complex, then modified, and finally
should get back into the complex PDB file.

This can be useful together with the mergeff command.

Input options:

```orca
orca_mm -mergepdb <optional:-verbose> <1PDBFILE> <2PDBFILE> ... 

Keywords:

          <1PDBFILE>   = First PDB file
          <2PDBFILE>   = Second PDB file
          ...          = More PDB files possible
          
Example:
orca_mm -mergepdb 1C1E.pdb substrate_withH.pdb
```

(sec:modelchemistries.mm-orcaforcefield-makeff)=
#### Create simple force field: makeff

The orca_mm tool can generate an approximate force field for a molecule,
storing it in ORCAFF.prms format. Here, the LJ coefficients are based on
UFF parameters and the partial charges are based on a simple PBE or XTB
calculation. The resulting topology is certainly not as accurate as an
original CHARMM topology, but can still be used for an approximate
handling of the molecule. Herewith, the molecule can be part of the QM
region (having at least the necessary LJ coefficients), or part of the
MM region as a non-active spectator - being not too close to the region
of interest. In the latter case it is important that the molecule is not
active, since bonded parameters are not available. However, it can still
be optimized as a rigid body, see
sections {ref}`sec:structurereactivity.optimization.lbfgs` and the usage in
QM/MM calculations in
section {ref}`sec:multiscalesimulations.qmmm-lopt`, on MM level, optimizing its position and
orientation with respect to the specific environment.

Input options:

```orca
orca_mm -makeff <optional:-verbose> <XYZ/PDBFILE> <optional:-C CHARGE> 
                <optional:-M MULT> <optional:-nproc N> <optional:-CHARGE_OPTIONS>

Keywords:

          <CHARGE>              = charge of system
          <MULT>                = multiplicity of system
          <-nproc N>            = number of processors (Default 1) 
          <-CHARGE_OPTIONS>     =   Structure            Charge calculation
               <-PBE>                input                     PBE
               <-PBEOpt>             PBE opt.                  PBE
               <-PBEOptH>            PBE H-opt.                PBE
               <-XTB>                input                     XTB
               <-XTBOpt>             XTB opt.                  XTB
               <-XTBOptH>            XTB H-opt.                XTB
               <-XTBOptPBE>          XTB opt.                  PBE
               <-noChargeCalc>       distribute net charge evenly

               PBE Opt and SP level: RI-PBE/def2-SVP CPCM(Water), CHELPG charges
               XTB Opt and SP level: GFN2-XTB GBSA(Water), Mulliken partial charges
          
Example:
orca_mm -makeff substrate_withH.xyz -M 2 -XTBOptPBE
```

Note that ORCA generates bonds based on simple distance rules, which
enables ORCA to detect where to add link atoms between QM and MM atoms,
see also section {ref}`sec:multiscalesimulations.qmmm-boundary`. But the user is advised to treat a
molecule, for which the ORCAFF.prms file was generated with the makeff
option, either fully in the QM, or fully in the MM region, unless the
charge distribution has been properly taken care of (due to the need of
integer charges in QM and MM system).

(sec:modelchemistries.mm-orcaforcefield-getHDist)=
#### Get standard hydrogen bond lengths: getHDist

For the definition of the link atoms standard bond lengths between C, N
and O and hydrogen are directly set by ORCA  but can be modified by the
user, see section {ref}`sec:multiscalesimulations.qmmm-boundary`. If other atom types are on the QM side
of the QM-MM boundary, their distance to the link atom has to be
defined. In this case a file can be provided to ORCA  which defines the
standard bond length to hydrogen for all possible atoms. Such a file can
be generated via the following command:

Input options:

```orca
orca_mm -getHDist <optional:-verbose> <XYZ/PDBFILE>
          
Example:
orca_mm -getHDist 1C1E.xyz
```

This file can then be modified, the required values can be added, and
the resulting file can be defined as input for the QMMM calculation.

(sec:modelchemistries.mm-orcaforcefield-ioniccrystal)=
#### Create ORCAFF.prms file for IONIC-CRYSTAL-QMMM

For IONIC-CRYSTAL-QMMM calculations,
section {ref}`sec:multiscalesimulations.ionic-cryst-qmmm`, an ORCAFF.prms file with initial
charges and connectivities is required. If you are not using the
`orca_crystalprep` tool for setting up such calculations, see section
{ref}`sec:utilities.crystalprep`, you can directly
prepare the ORCAFF.prms file with the command:

```orca
orca_mm -makeff <XYZ/PDBFILE> -CEL <ELEMENT1> <OXIDATION_STATE1> 
                              -CEL <ELEMENT2> <OXIDATION_STATE2>

Keywords:

          <ELEMENT1>             = element name
          <OXIDATION_STATE1>     = formal oxidation state of element 1
          ...                    = More elements possible
          
Example:
orca_mm -makeff na4cl4.xyz -CEL Na 1.0 -CEL Cl -1.0
```

Here, na4cl4.xyz is the supercell structure file (it can contain tens of
thousands of atoms).

:::{Note}

For supercells with more complex oxidation states', e.g.
Co$_3$O$_4$, the ORCAFF.prms file can be generated conveniently via
the {ref}`sec:utilities.crystalprep` tool.
:::

(sec:modelchemistries.nonbondint)=
## Nonbonded Interaction Calculation

(sec:modelchemistries.nonbondint.fs)=
### Finite Systems

For MM calculations of very large systems with hundreds of thousands of
atoms, and for QMMM calculations with fast QM methods (e.g. XTB, AM1)
and / or very small QM systems, the computation of the nonbonded
interactions can become a bottleneck. Different schemes for speeding up
the calculation of nonbonded interactions are available within the ORCA
MM implementation. Two schemes truncate long-range interaction, another
scheme can be used for calculations with active regions, i.e.
calculations where only a part of the system is active or optimized. For
more information on active regions see
section {ref}`sec:multiscalesimulations.qmmm-active`.

(sec:modelchemistries.nonbondint.fs.force-switch)=
#### Force Switching for LJ Interaction

With force switching for the LJ interaction (described in
reference {cite}`steinbach1996`) a smooth switching function is used to
truncate the LJ potential energy smoothly at the outer cutoff distance
`LJCutOffOuter`. If switching is set to false, the LJ interaction is not
truncated at `LJCutOffOuter`. The parameter `LJCutOffInner` specifies the
distance at which the switching function starts taking an effect to
bring the van der Waals potential to 0 smoothly at the `LJCutOffOuter`
distance, ensuring that the force goes down to zero at `LJCutOffOuter`,
without introducing discontinuities. Note that `LJCutOffInner` must always
be smaller than `LJCutOffOuter`.

```orca
%mm
 SwitchForceLJ true       # Use the switch force scheme for the LJ interaction.
                          # Default: true. 
 LJCutOffInner 10.        # Distance (in Ang). Default: 10 Ang.
 LJCutOffOuter 12.        # Distance (in Ang). Default: 12 Ang.
end
```

(sec:modelchemistries.nonbondint.fs.force-shifting)=
#### Force Shifting for Electrostatic Interaction

With force shifting for the electrostatic interaction (described in
reference {cite}`steinbach1996`) the electrostatic potential is shifted to
zero at the cutoff distance `CoulombCutOff`. If shifting is set to false,
the electrostatic interaction is not truncated at `CoulombCutOff`.

```orca
%mm
 ShiftForceCoulomb true   # Use the shift force scheme for the Coulomb interaction.
                          # Default: true. 
 CoulombCutOff 12.        # Distance (in Ang). Default: 12 Ang.
end
```

(sec:modelchemistries.nonbondint.fs.neglet-nonint-nonactive-region)=
#### Neglecting Nonbonded Interactions Within Non-Active Region

When using active regions (see
section {ref}`sec:multiscalesimulations.qmmm-active`) for optimizations and MD runs, the
nonbonded interactions at the MM level can be neglected for those atom
pairs, which are both non-active, without loss of accuracy for the
results. Even relative energies between two structures are correct, if
the atom positions of the non-active atoms are identical. For all other
cases, i.e. if the positions of atoms in the non-active region differ,
the full nonbonded interaction should be computed in the final
single-point energy calculation. By default this option is switched off.

```orca
%mm
 Do_NB_For_Fixed_Fixed true # Compute MM-MM nonbonded interaction also for 
                            # non-active atom pairs. Default true.
end
```


```{index} Periodic Boundary Conditions
```
(sec:modelchemistries.nonbondint.pbc)=
### Periodic Boundary Conditions

Starting with version 7.0, ORCA features periodic boundary conditions (PBC) in combination with the minimum image convention, which means that for short-range non-bonded terms, the distance between atoms $i$ and $j$ is evaluated with the image of $j$ closest to $i$:

(fig:modelchemistries.nonbondint.pbc.figure-mic)=
```{figure} ../../images/pbc/pbc-mic.*
:width: 90%
:align: center

Minimum image convention in periodic system.
```

(sec:modelchemistries.nonbondint.pbc.box)=
#### Defining the Box

ORCA supports triclinic boxes. The simulation box is defined by the lengths $a$, $b$, $c$ of the box vectors and by the angles $\alpha$ (between $\mathbf{b}$ and $\mathbf{c}$), $\beta$ (between $\mathbf{a}$ and $\mathbf{c}$) and $\gamma$ (between $\mathbf{a}$ and $\mathbf{b}$). From these values ORCA builds the box placing vector $\mathbf{a}$ along the $x$ axis and vector $\mathbf{b}$ in the $xy$ plane:

$$
\mathbf{a}=(a,0,0), \qquad \mathbf{b}=(b\cos\gamma,\; b\sin\gamma,\; 0), \qquad \mathbf{c}=(c_x,\,c_y,\,c_z),
$$ (eqn:modelchemistries.pbc.box.eq1)

with 

$$
\begin{aligned}
c_x &= c\cos\beta, 
\\
c_y &= c\,(\cos\alpha-\cos\beta\cos\gamma)/\sin\gamma
\\
c_z &= \sqrt{c^2-c_x^2-c_y^2}.
\end{aligned}
$$ (eqn:modelchemistries.pbc.box.eq2)

In addition, the box must not be excessively skewed:

$$
|b\cos\gamma| \leq \frac{a}{2}, \quad |c\cos\beta| \leq \frac{a}{2}, \quad |c_y| \leq \frac{b\sin\gamma}{2}.
$$ (eqn:modelchemistries.pbc.box.eq3)

(sec:modelchemistries.nonbondint.pbc.cutoff)=
#### Choosing the Cutoff

The minimum image convention implies that the cutoff radius $R_c$ used to truncate non-bonded interactions may not exceed half the shortest box vector, because otherwise more than one image would be seen:

$$
R_c < \frac{1}{2}\operatorname{min}(|a|, |b|, |c|)
$$ (eqn:modelchemistries.pbc.cutoff.eq1)

An additional restriction ensures that only the 26 boxes surrounding the central one need to be considered:

$$
R_c < \frac{1}{2}\operatorname{min}(a_x, b_y, c_z)
$$ (eqn:modelchemistries.pbc.cutoff.eq2)

and when the grid-based pair search is used, an additional restriction applies:

$$
R_c < \frac{d_{\alpha}}{2.5} 
$$ (eqn:modelchemistries.pbc.cutoff.eq3)

where $d_{\alpha}$ is the distance between opposite faces of the cell. The grid search divides the simulation box into subcells of width at least $R_c/2$:

$$
n_{\alpha} = \lfloor \frac{d_{\alpha}}{(R_{c}/2)} \rfloor = \lfloor \frac{2d_{\alpha}}{R_{c}} \rfloor
$$ (eqn:modelchemistries.pbc.cutoff.eq10)

and each atom is compared only with atoms in the neighbouring subcells, up to two subcells away. This requires at least five subcells along each direction, which is guaranteed by Eq. {eq}`eqn:modelchemistries.pbc.cutoff.eq3`. In this way, atoms that are far beyond the cutoff distance are never considered and the cost of building the pair list scales as $O(N)$, rather than $O(N^2)$ when a simple pair search is performed. For this reason grid pair search is set by default.

(fig:modelchemistries.pbc.cutoff.figure-gridsearch)=
```{figure} ../../images/pbc/pbc-gridsearch.*
:width: 100%
:align: center

Grid-based pair search.
```

:::{tip}
If the same cutoff is used for the Coulomb and the Lennard-Jones interactions (`PBCCutoffCoul` = `PBCCutoffLJ`), the pair list is built once and used for both; with different cutoffs, a separate list is built for each interaction, which increases the computational cost.
:::

(sec:modelchemistries.nonbondint.pbc.spme)=
#### Long-range Interactions: Smooth Particle Mesh Ewald

Smooth Particle Mesh Ewald (SPME) {cite}`essmann1995spme` is used to treat long-range interactions, such as electrostatics and dispersion, in the periodic system. The main idea behind the method is to convert a slowly and conditionally convergent sum into two rapidly and absolutely convergent series, a direct sum in real space and a reciprocal sum in Fourier space, plus a correction term. The sum is defined only for a cell with zero total charge, so the system must be neutral.
For the electrostatic interactions the total energy is $E_\text{Coul}=E_\text{Coul,dir}+E_\text{Coul,rec}+E_\text{Coul,corr}$, with:

$$
E_{\text{Coul,dir}} = \frac{1}{2} \sum_{n}^{*} \sum_{i,j=1}^{N} \frac{q_i q_j \operatorname{erfc}(\beta |\mathbf{r}_j-\mathbf{r}_i+\mathbf{n}|)}{|\mathbf{r}_j-\mathbf{r}_i+\mathbf{n}|},
$$ (eqn:modelchemistries.pbc.spme.eq1)

$$
E_{\text{Coul,rec}} = \frac{1}{2 \pi V} \sum_{\mathbf{m}\neq 0} \frac{\operatorname{exp}(-\pi^2\mathbf{m}^2/\beta^2)}{\mathbf{m}^2}S_q(\mathbf{m})S_q(-\mathbf{m}),
$$ (eqn:modelchemistries.pbc.spme.eq2)

$$ 
E_{\text{Coul,corr}} = - \frac{1}{2} \sum_{(i,j) \in M} \frac{q_iq_j \operatorname{erf}(\beta|\mathbf{r}_i-\mathbf{r}_j|)}{|\mathbf{r}_i-\mathbf{r}_j|} - \frac{\beta}{\sqrt{\pi}}\sum_{i=1}^{N}q_i^2
$$ (eqn:modelchemistries.pbc.spme.eq3) 

where $N$ is the number of atoms, $V$ the volume of the box, $\mathbf{n}$ is the lattice vector, $q_i$ the atomic charge, $\mathbf{r}_i$ the position of atom $i$, $\mathbf{m}$ the reciprocal lattice vector, $S_q(\mathbf{m}) = \sum_j q_j\, e^{2\pi i \mathbf{m}\cdot\mathbf{r}_j}$ the structure factor. The asterisk in Eq. {eq}`eqn:modelchemistries.pbc.spme.eq1` denotes that terms with $\mathbf{n}=0$ and $i=j$ or $(i,j) \in M$ are omitted, where $M$ is the so-called *masked pair list*, which contains the atom pairs that do not interact through non-bonded terms. Specifically, atoms separated by one or two covalent bonds (1-2 and 1-3 pairs, respectively) belong to $M$, whereas atoms separated by three covalent bonds (1-4 pairs) interact with scaled or specifically assigned parameters. In cases where two atoms are connected by multiple paths of different lengths, as occurs in small rings, the shortest path determines the pair classification. Since the reciprocal sum includes all pairs, the first term of $E_\text{Coul,corr}$ removes the reciprocal-space contribution of the masked pairs, while the second term, usually referred to as the *self energy*, removes the interaction of each charge with itself. The 1-4 pairs are included in the direct sum with their interaction scaled by the factor $s_{14}$; since the reciprocal sum contains their full interaction, the excess fraction $1-s_{14}$ of their reciprocal contribution is also removed in the correction term. The parameter $\beta$ controls how the computational work is divided between the direct and the reciprocal sum (without changing the total energy). It is determined from the cutoff $R_c$ and the tolerance $\varepsilon_\text{C}$ (`PBCEpsilonCoul`):

$$
\operatorname{erfc}(\beta R_c) = \varepsilon_\text{C} .
$$ (eqn:modelchemistries.pbc.spme.eq4)

A smaller tolerance (larger $\beta$) gives a more accurate direct sum, but requires a finer grid for the reciprocal sum.

The reciprocal sum is computed on a grid, where the atomic charges are distributed using B-spline interpolation and the sum is evaluated with a three-dimensional fast Fourier transform (FFT), with a cost of $O(N\log N)$. The accuracy of the reciprocal sum is controlled by the grid spacing and by the order of the B-splines.
The FFT implemented in ORCA requires the number of grid points along each direction to be a power of 2. This means that ORCA uses the smallest power of 2 for which the grid spacing does not exceed the value requested with `MaxSpacingFFT`. The actual spacing, printed in the output, can therefore be smaller than requested.
Because of the interpolation on the grid, the SPME forces in reciprocal-space do not sum exactly to zero over all atoms, which would cause a slow Brownian motion of the center of mass. For this reason, as suggested in {cite}`essmann1995spme`, the average net force is subtracted from each atom.

Analogous equations can be derived for dispersion.

The Lennard-Jones (LJ) interaction between atoms $i$ and $j$ is $C_{12,ij}/r^{12} - C_{6,ij}/r^6$. Only the dispersion term is treated with SPME, while the repulsion decays fast enough to be computed entirely within the cutoff.

As for the electrostatics, where the interaction of each pair is the product of two atomic charges, $q_iq_j$, the SPME formulation of the dispersion requires the coefficient of each pair to be the product of two atomic quantities:

$$
C_{6,ij} = \lambda_i \lambda_j, \qquad \lambda_i = C_{6,ii}^{1/2},
$$ (eqn:modelchemistries.pbc.spme.eq5)

where $\lambda_i$ plays the role of the charge of atom $i$. This condition is exactly satisfied by the geometric combination rule. In this case the dispersion energy is split, as for the electrostatics, into three contributions:

$$
E_{\text{LJ,dir}} = \frac{1}{2} \sum_{\mathbf{n}}^{*} \sum_{i,j=1}^{N} [ \frac{C_{12,ij}}{r^{12}} - C_{6,ij}\,\frac{g_6(\beta r)}{r^6}], \qquad r = |\mathbf{r}_j-\mathbf{r}_i+\mathbf{n}|,
$$ (eqn:modelchemistries.pbc.spme.eq6)

$$
E_{\text{LJ,rec}} = -\frac{\pi^{3/2}}{3V} \sum_{\mathbf{m}} S_\lambda(\mathbf{m})S_\lambda(-\mathbf{m}) [ (\frac{\beta^3}{2} - \beta\pi^2\mathbf{m}^2) \operatorname{exp}(-\pi^2\mathbf{m}^2/\beta^2) + \pi^{7/2}|\mathbf{m}|^3 \operatorname{erfc}(\frac{\pi|\mathbf{m}|}{\beta})],
$$ (eqn:modelchemistries.pbc.spme.eq7)

$$
E_{\text{LJ,corr}} = \frac{1}{2} \sum_{(i,j)\in M} \lambda_i\lambda_j\,\frac{1-g_6(\beta r_{ij})}{r_{ij}^6} + \frac{\beta^6}{12}\sum_{i=1}^{N}\lambda_i^2 ,
$$ (eqn:modelchemistries.pbc.spme.eq8)

where

$$
g_6(x) = e^{-x^2}\left(1 + x^2 + \frac{x^4}{2}\right),
$$ (eqn:modelchemistries.pbc.spme.eq9)

$S_\lambda(\mathbf{m}) = \sum_j \lambda_j\, e^{2\pi i\,\mathbf{m}\cdot\mathbf{r}_j}$, the reciprocal sum includes $\mathbf{m}=0$, and $M$ contains the masked pairs. The asterisk in Eq. {eq}`eqn:modelchemistries.pbc.spme.eq6` denotes that the terms with $\mathbf{n}=0$ and $i=j$ or $(i,j)\in M$ are omitted. As for the Coulomb interaction, the direct sum contains the fraction $g_6$ of each interaction and the reciprocal sum the remaining fraction $1-g_6$, while the correction term removes the reciprocal contribution of the masked pairs and the self-interaction. The splitting parameter of the dispersion is determined in the same way as for the electrostatics, from the cutoff and the tolerance $\varepsilon_\text{LJ}$ (`PBCEpsilonLJ`): $g_6(\beta R_c) = \varepsilon_\text{LJ}$.

For other combination rules, such as Lorentz-Berthelot, the coefficients do not factorize and the Lorentz-Berthelot coefficients must be expanded into a sum of seven factorizable terms, each of which requires its own structure factor and its own reciprocal sum, i.e., seven FFT calculations {cite}`essmann1995spme`. ORCA instead evaluates a single reciprocal sum (Eq. {eq}`eqn:modelchemistries.pbc.spme.eq7`) with the geometric coefficients $\lambda_i\lambda_j$ and corrects the difference

$$
\Delta C_{6,ij} = C_{6,ij} - \lambda_i \lambda_j
$$ (eqn:modelchemistries.pbc.spme.eq10)

in the direct sum, as described by Wennberg et al. {cite}`wennberg2013geomcomb`{cite}`wennberg2015deltac6`, which becomes

$$
E_{\text{LJ,dir}} = \frac{1}{2} \sum_{\mathbf{n}}^{*} \sum_{i,j=1}^{N} \left[ \frac{C_{12,ij}}{r^{12}} - C_{6,ij}\,\frac{g_6(\beta r)}{r^6} - \Delta C_{6,ij}\,\frac{1-g_6(\beta r)}{r^6} \right].
$$ (eqn:modelchemistries.pbc.spme.eq11)

The last term removes the reciprocal contribution computed with $\lambda_i\lambda_j$ and replaces it with the one computed with the actual coefficient $C_{6,ij}$, so that direct and reciprocal sum together give exactly $-C_{6,ij}/r^6$ for every pair within the cutoff. Beyond the cutoff, the dispersion is described with the geometric coefficients, which is an approximation, but since the interaction is located in the long-range part the error is small compared to the total energy while the performance improves significantly. With the geometric rule, $\Delta C_{6,ij}=0$ and Eq. {eq}`eqn:modelchemistries.pbc.spme.eq11` reduces to Eq. {eq}`eqn:modelchemistries.pbc.spme.eq6`.

The 1-4 pairs are treated differently in the Coulomb and Lennard-Jones implementation in terms of where their reciprocal-space contributions are corrected. In both cases, the reciprocal-space sum initially includes their unscaled contributions. However, for the Coulomb interaction, the excess reciprocal-space contribution is removed through the correction term in Eq. {eq}`eqn:modelchemistries.pbc.spme.eq3`, whereas for the Lennard-Jones interaction, the corresponding correction is applied directly in the direct-space sum through the $\Delta C_6$ term. Consequently, Eq. {eq}`eqn:modelchemistries.pbc.spme.eq8` corrects only the contributions from 1-2 and 1-3 pairs.

At higher print levels, ORCA also prints the stress tensor $V\boldsymbol\Pi$ of the non-bonded interactions for flexible molecules (atomic virial) {cite}`essmann1995spme`. It is currently provided for diagnostic purposes only and is not yet used in any calculation.

(sec:modelchemistries.nonbondint.pbc.basicusage)=
#### Basic Usage

```orcainput
! MM

%mm
ORCAFFFilename  "system.ORCAFF.prms"
DoPBC           true
CellLengthA     20.0
CellLengthB     20.0
CellLengthC     20.0
CellAngleAlpha  90.0
CellAngleBeta   90.0
CellAngleGamma  90.0
end

*xyzfile 0 1 system.xyz
```

The PBC module can be used for geometry optimizations and simple molecular dynamics simulations (e.g., NPT ensemble is not yet supported for periodic systems). QM/MM calculations are not yet supported. With the keyword `! ENGRAD`, gradients are also computed (use a `PrintLevel` greater than `2` to have them printed in the output file).

(sec:modelchemistries.mm-rigid-TIP3P)=
## Rigid Waters

As TIP3P water might have to be treated as rigid bodies due to its
parametrization - please check out the specifics of the applied force
field parametrization - we offer a keyword for the automated rigid
treatment of all active MM waters. The following keyword applies bond
and angle constraints to active MM waters in optimization as well as MD
runs:

```orca
%mm
 Rigid_MM_Water false       # Default: false. 
end
```

(sec:modelchemistries.mm-keywords)=
## Available Keywords for the MM Module

Here we list all keywords that are accessible from within the mm block
and that are relevant to MM calculations. 

:::{tabularcolumns} \Y{0.3}\Y{0.2}\Y{0.5}
:::
(tab:modelchemistries.mm-keywords-table)=
:::{flat-table} `%mm` block input keywords
:class: footnotesize
:class: longtable
:header-rows: 1
* - Keyword
  - Options
  - Description
* - `ShiftForceCoulomb`
  - `true`/`false`
  - Long range electrostatics: Use the Shift Force scheme. Default true. The Shift Force scheme for the Coulomb interaction shifts the Coulomb potential such that it becomes zero at the cutoff distance.
* - `CoulombCutOff`
  - `<real>`
  - Distance (in Ang). Default: 12 Ang.
* - `SwitchForceLJ`
  - `true`/`false`
  - Use the Switch Force scheme. Default true. With the Switch Force scheme for the LJ interaction is unchanged up to `LJCutOffInner`. Between `LJCutOffInner` and `LJCutOffOuter` a smooth switching function is applied onto the LJ potential so that the force goes down to zero at `LJCutOffOuter`, without introducing discontinuities.
* - `LJCutOffInner`
  - `<real>`
  - Distance (in Ang). Default: 10 Ang.
* - `LJCutOffOuter`
  - `<real>`
  - Distance (in Ang). Default: 12 Ang.
* - `DielecConst`
  - `<real>`
  - Dielectric constant used in calc. of electrostatic interaction. Default: 1.
* - `Coulomb14Scaling`
  - `<real>`
  - Scaling factor for electrostatic interaction between 1,4-bonded atoms. Default: 1.
* - `PrintLevel`
  - `<int>`
  - Printing options: can be 0 to 4, 0=nothing, 1=normal, ...
:::


Some of the MM
keywords can also be accessed via the qmmm block, see
section {ref}`sec:multiscalesimulations.qmmm-keywords`.

:::{tabularcolumns} \Y{0.3}\Y{0.2}\Y{0.5}
:::
(tab:modelchemistries.mm-keywords-and-qmmm-keywords-table)=
:::{flat-table} `%mm` block input keywords which can also be accessed from the `%qmmm` block.
:class: footnotesize
:class: longtable
:header-rows: 1
* - Keyword
  - Options
  - Description
* - `ORCAFFFilename`
  - `"<filename>"`
  - Filename of the ORCA Force Field prms file.
* - `Do_NB_For_Fixed_Fixed`
  - `true`/`false`
  - Compute MM-MM nonbonded interaction also within non-active region, i.e. for non-active atom pairs. Default `true`. For `GOAT` and `Crystal-QMMM` default is `false`.
* - `RIGID_MM_WATER`
  - `true`/`false`
  - Optimization and MD of active MM waters. Default `false`.
* - `ExtendActiveRegion`
  - `distance`
  - Scheme to extend the active region to activeRegionExt. See also [here](sec:multiscalesimulations.qmmm-active). `distance`: Use a distance criterion (VDW distance plus `Dist_AtomsAroundOpt`).
* - 
  - `cov_bonds`
  - Add only atoms bonded covalently to active atoms.
* - 
  - `no`
  - Do not add any atoms to activeRegionExt.
* - `Dist_AtomsAroundOpt`
  - `<real>`
  - Distance to be added to VDW distance for `ExtendActiveRegion`. In Angstrom. Default `0.`
* - `OptRegion_FixedAtoms`
  - `{ints}`
  - List of atoms to define the extended active region. Default: empty list.
* - `PrintOptRegion`
  - `true`/`false`
  - Additionally print xyz and trj for opt region. Default `true`.
* - `PrintOptRegionExt`
  - `true`/`false`
  - Additionally print xyz and trj for extended opt region. Default `false`.
* - `PrintPDB`
  - `true`/`false`
  - Additionally print pdb file for entire system, is updated every iteration for optimization. Default `false`.
:::

:::{tabularcolumns} \Y{0.3}\Y{0.2}\Y{0.5}
:::
(tab:modelchemistries.pbc-keywords-table)=
:::{flat-table} `%mm` block input keywords relative to periodic boundary conditions.
:class: footnotesize
:class: longtable
:header-rows: 1
* - Keyword
  - Options
  - Description
* - `DoPBC`
  - `true`/`false`
  - Treat the system as periodic (default: false).
* - `CellLengthA`
  - `<real>`
  - Length of cell vector $\mathbf{a}$ (in angstroem).
* - `CellLengthB`
  - `<real>`
  - Length of cell vector $\mathbf{b}$ (in angstroem).
* - `CellLengthC`
  - `<real>`
  - Length of cell vector $\mathbf{c}$ (in angtsroem).
* - `CellAngleAlpha`
  - `<real>`
  - Angle $\alpha$ between cell vectors $\mathbf{b}$ and $\mathbf{c}$ (in degrees).
* - `CellAngleBeta`
  - `<real>`
  - Angle $\beta$ between cell vectors $\mathbf{a}$ and $\mathbf{c}$ (in degrees).
* - `CellAngleGamma`
  - `<real>`
  - Angle $\gamma$ between cell vectors $\mathbf{a}$ and $\mathbf{b}$ (in degrees).
* - `PBCCutoffCoul`
  - `<real>`
  - Real-space cutoff for Coulomb (in angstroem; default: 9.0).
* - `PBCCutoffLJ`
  - `<real>`
  - Real-space cutoff for Lennard-Jones (in angstroem; default: 9.0).
* - `PBCEpsilonCoul`
  - `<real>`
  - Relative tolerance of the Coulomb direct sum at the cutoff. It determines the Ewald splitting parameter $\beta$ for Coulomb terms (default: 1e-5).
* - `PBCEpsilonLJ`
  - `<real>`
  - Relative tolerance of the LJ direct sum at the cutoff. It determines the Ewald splitting parameter $\beta$ for LJ terms (default: 1e-5).
* - `MaxSpacingFFT`
  - `<real>`
  - Maximum grid spacing, i.e. the minimum number of grid points (in angstroem; default: 1.2). Same grid is used for LJ and Coulomb.
* - `BsOrder`
  - `<int>`
  - B-spline order (default: 4).
* - `PotShift`
  - `true`/`false`
  - Shift the potential so that the energy is zero at the cutoff (default: false).
* - `PBCPairSearch`
  - `0`/`1`
  - Algorithm used to build the pair list; 0=simple search, 1=grid search (default: 1).
* - `PrintLevel`
  - `<int>`
  - Printing options: Can be 0 to 4, 0=nothing, 1=minimal, 2=normal, 3=verbose, 4=debug.
:::