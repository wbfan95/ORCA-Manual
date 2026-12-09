(sec:modelchemistries.surff)=
```{index} SURFF, Universal Force Field, Force Field
```
# SURFF: Simple, Universal and Robust Force Field

SURFF{cite}`desouza2026surff` is a general-purpose, compressed-physics interatomic potential available from ORCA 7, designed for fast calculations on systems ranging from small molecules to proteins and large molecular assemblies. It covers all 118 elements and automatically constructs the force field from the input structure and total charge. No system-specific parameter files are required, including for metal-containing systems.

Typical applications include geometry optimization, conformational searches, molecular dynamics, and the description of the environment in QM/MM calculations. Its near-linear scaling and low memory requirements make calculations on systems containing millions of atoms practical.

(fig:modelchemistries.surff.surff-large)=
```{figure} ../../images/surff/surff_large.png
:width: 90%
:align: center

Examples of large systems optimized with SURFF. Blue is the crystal structure and orange is SURFF-optimized. hRMSD is the heavy-atom RMSD.
```

(sec:modelchemistries.surff.basics)=
## Basic Usage

Let us start with a geometry optimization of caffeine:

```orcainput
! SURFF L-Opt

* XYZ 0 1
C   2.91830000  -1.49450000   0.19310000
N   2.12130000  -0.28190000  -0.04630000
C   2.60350000   0.96290000  -0.23660000
N   1.54990000   1.77550000  -0.41920000
C   0.42220000   1.02740000  -0.34060000
C   0.77890000  -0.28290000  -0.10340000
C  -0.21560000  -1.22960000   0.01450000
O   0.11890000  -2.43660000   0.23320000
N  -1.47950000  -0.82850000  -0.10730000
C  -2.55180000  -1.81750000   0.01440000
C  -1.81800000   0.46470000  -0.34080000
O  -3.03130000   0.77440000  -0.44500000
N  -0.85820000   1.39950000  -0.45820000
C  -1.21740000   2.80260000  -0.71120000
H   2.76290000  -1.83400000   1.25840000
H   2.58370000  -2.31480000  -0.44580000
H   3.98180000  -1.23230000   0.13270000
H   3.66170000   1.17280000  -0.22700000
H  -2.96600000  -1.70900000   1.05380000
H  -3.36030000  -1.47750000  -0.65180000
H  -2.20170000  -2.83840000  -0.18080000
H  -1.90950000   3.14370000   0.08780000
H  -0.28110000   3.40690000  -0.61600000
H  -1.61260000   2.84690000  -1.72710000
*
```

SURFF first identifies the molecular connectivity and assigns the quantities needed to calculate the energy, such as equilibrium bond lengths, force constants, and atomic charges. The geometry is then optimized using the resulting force field. No basis set is needed.

You should see the output as:

```orca
SURFF file test.surff.tmp does not exist. Initializing a new force-field.

			          _____ __  ______  ____________
			         / ___// / / / __ |/ ____/ ____/
			         |__ |/ / / / /_/ / /_  / /
			        ___/ / /_/ / __ _/ __/ / __/
			       /____/|____/_/ |_/_/   /_/
			                                        
			 A Simple, Universal and Robust Force Field
			                version 1.0.0
			                                        
Estimated max. memory needed for the run:
	Current memory load  86 MB
	SURFF base data      0 MB
	Memory per thread    0 MB
	Total memory needed  87 MB

Number of atoms              ... 24
Total charge                 ... 0

Initializing basic topology  ... done (0.007 sec)
Finding basic atom types     ... done (0.000 sec)
Initializing bonds           ... done (0.000 sec)
Computing density            ... done (0.010 sec)

(...)

Total time for SURFF initialization: 0.041 sec

Maximum memory used 88 MB
```

The first part is a memory *estimate* based on some characteristics of the system, but the real memory can not be completely defined before the force field is built entirely. So the number at the end `Maximum memory used`, is what SURFF really needed for the build. Typically, it needs less memory to run the following steps.

The density-surrogate iteration is limited to eight cycles. Reaching this limit does not necessarily invalidate the result. However, if the final MaxPDiff remains of order unity, inspect the connectivity and assigned charges before proceeding. It means SURFF will likely not be able to build proper parameters for the system, but this should be very rare.

This build of parameters only needs to be done once, and from there on the calculation of energies and gradients is trivial. For every call of energies and gradients, the previous `surff.tmp` file generated is read and an updated memory estimate for the run is printed:

```orca

Reading SURFF file           ... done (0.000 sec)

Estimated max. memory needed for the run:
	Current memory load  86 MB
	SURFF base data      0 MB
	Memory per thread    0 MB
	Total memory needed  87 MB
```

Now it will finally compute energies and maybe gradients:

```orca
       
Calculating SURFF energy and gradient:
--------------------------------------

Merging clusters             ... done (0.001 sec)
Bond contributions           ... done (0.000 sec)
Angle contributions          ... done (0.000 sec)
Torsion contributions        ... done (0.000 sec)
Improper contributions       ... done (0.000 sec)
Electrostatic contributions  ... done (0.000 sec)
Dispersion contributions     ... done (0.001 sec)

Maximum memory used 88 MB

Total time for SURFF run: 0.003 sec
```

Memory estimates are printed before initialization and energy/gradient evaluations. Maximum memory used reports the peak recorded so far and may therefore include the earlier force-field initialization.

:::{Important}
The `!L-Opt` is the best option to be used together with SURFF. It is a linear-scaling L-BFGS optimizer, which is less efficient in terms of number of steps, but orders of magnitude faster than the regular `! Opt` algorithm for larger systems.
:::

For larger systems, coordinates can be read from an `.xyz` file in the usual way:

```orca
! SURFF L-Opt

* XYZFile 0 1 molecule.xyz
```

Here, `0` is the total charge; change it to match your system. Before starting, check the protonation state, add missing atoms, and remove unintended close contacts. An incorrect connectivity assignment will persist throughout the calculation.

(sec:modelchemistries.surff.howitworks)=
## How It Works

SURFF combines the usual bonded terms for bonds, angles, dihedrals, and impropers with electrostatics, dispersion, short-range repulsion, and directional hydrogen-bond and sigma-hole interactions.

The quantities entering these terms depend on the chemical environment. For example, the same element can have different charges, equilibrium bond lengths, and force constants in different molecules. These quantities are generated from the molecular graph, a surrogate density model, and tabulated atomic properties (electronegativity, IP, EA, etc.), using a compact set of about 250 fitted parameters.

The distinction between topology and charge is useful here: the molecular graph remains fixed, while the charges can respond to the surroundings through polarization and charge transfer. A simplified fast multipole approximation reduces the cost of long-range interactions making SURFF effectively linear scaling up to 50 million atoms (see plot a below).

(fig:modelchemistries.surff.surff-scaling)=
```{figure} ../../images/surff/surff_scaling.png
:width: 90%
:align: center

Scaling tests for SURFF using a) water boxes, b) diverse chemical systems.
```

(sec:modelchemistries.surff.whentouse)=
## When should I use SURFF?

SURFF is particularly useful when a chemically reasonable structure or an approximate energy is needed quickly, especially for systems that are large or difficult to parametrize. It can serve as a first step before a more expensive quantum-chemical calculation, or as the potential for sampling molecular configurations.

Its accuracy depends on the property and chemical system. Noncovalent interactions and conformational energies can approach semiempirical accuracy, but small energy differences and metal-complex conformer rankings may still require refinement. Broad element coverage does not imply equal accuracy for every chemical environment.

It can be used as a regular potential energy surface in ORCA for GOAT, the DOCKER, SOLVATOR, and anything else which requires energies and gradients. Vibrational frequencies are currently obtained by numerical differentiation of analytical gradients.

:::{Important} 
SURFF uses a fixed molecular topology and harmonic bonds by default. It therefore cannot describe a continuous reaction path involving bond formation, bond breaking, or proton transfer. Energy differences between separately initialized reactant and product structures can nevertheless provide rough reaction-energy estimates. For reactive simulations, place the reacting region in the QM part of a QM/SURFF calculation.
:::

(sec:modelchemistries.surff.topology)=
## System Topology and Input

SURFF has a tested and relatively elaborated algorithm to build the system topology (the graph), from Cartesian coordinates. It works most of the time, but that is impossible to be made fail-proof, because it will depend on thresholds for bond distances/bond orders, and any small change of +- 0.1 Å can always lead to important differences.

That's why, starting from version 7.0, ORCA also accepts files which contain the connectivity matrix, or topology of the molecule such as `.mol` and `.sdf`:

```orca
! SURFF L-Opt

* MolFile 0 1 molecule.mol
```

```orca
! SURFF L-Opt

* SDFFile 0 1 molecule.sdf
```

:::{Note}
Besides the coordinates, **the only thing ORCA reads from these files is the connectivity between atoms**. SURFF completely ignores any bond orders or atom types assigned. There are no such types in SURFF, and the bond orders are assigned internally during initialization.
:::

:::{Note}
Other connectivity formats, such as `.mol2`, should be converted to `.mol` or `.sdf` before use. Check that the conversion preserves connectivity and atom ordering.
:::

Also SURFF always prints a `basename.mol` file, which contains the exact topology of the molecule as SURFF "sees" it. You can open that file, and check the connectivity. If something is not as you wanted, you can delete or create some bonds and reuse that as an input to build the force field you need.

If you want to change the Cartesian coordinates via `* XYZFile` or `* XYZ`, but keep the same topology (graph), irrespective of these coordinates, use: 

```orca
%SURFF 
   TopoFile "molecule.mol" 
End
```

Here you can use `.mol`, `.sdf` or the `surff.tmp` file generated after the initial build. The atom ordering should be strictly the same as that given on the input. If a `.mol` or `.sdf` is given on the coordinate blocks, this keyword will do nothing, and a message explaining it will be printed in the output. The topology given on the input block - if given - always has higher priority and won't be overwritten.

:::{Important}
In the context of SURFF, **the topology, together with the total charge, determines the base parameters**. Which means, even if you need to start from scratch, the topology either given via the input file, or automatically created, define all basic properties of the system like bond lengths, reference angles, charges and etc. There is no need for a separate parameter file as for most force fields. The topology will not change during the calculation anymore after the parameters are defined.
:::

:::{Note}
And yes, this implies that different conformers of the same molecule, as long as perceived as having the same topology, will have the exact same base parameters, but effectively different charges due to polarization, energies, gradients and etc., which is a function of the actual coordinates.
:::

(sec:modelchemistries.surff.proteins)=
## Proteins and Other Complex Structures

It is important to reinforce a point here: SURFF does not require any external parameter file because **the topology, together with the total charge, determines the base parameters**. Which means that the topology, or how the atoms are connected, defines all parameters for a given system. A difference of one bond, especially on the smaller systems, may cause a significant change of charges, force constants, bond lengths and etc. Checking the topology is therefore an important part of preparing the calculation.

That is particularly important when dealing with proteins and other large complex systems, because one needs to make sure that the topology created by SURFF (which can be checked via the `basename.mol` file create), OR fully controlled via the topology given [via a custom input file](#sec:modelchemistries.surff.topology), makes sense.

Most molecular builders can open `.mol` files, and will show all bonds written to it as bonds on the 3D image. Also, most builders can create `.mol` or `.sdf` files, and will write to these files the bonds shown on the image. You can easily make or break new bonds from the graphical interface. If they can not generate these exact file types, converting from `.mol2` or any other is easy.

:::{Important}
When ORCA reads PDB files, **it will not take any topology from them**. Only the Cartesian coordinates are read.
:::

If you are going to run something from snapshots after an MD, or have your structure coming from some highly distorted geometry, there is a good chance that SURFF will create a topology different from what you intended. The best way to avoid problems is to control it yourself. 

As an example, you can create a reference `.mol` file with the desired topology for a protein and use the `TopoFile` keyword to input that. The reference topology and every coordinate file must contain the same atoms in the same order. With this requirement satisfied, `TopoFile` preserves the connectivity even when the geometry is strongly distorted. Any `.xyz` or `.pdb` given as coordinate input later, even if with completely different geometries, will be assigned to the same topology, and will thus keep the same underlying force field.

(sec:modelchemistries.surff.solvation)=
## Implicit Solvation Models

The current implicit solvation model for SURFF is [ALPB](../essentials/solvationmodels.md), and right now it is using the exact same parametrization as for GFN-FF. So any run like:

```orca
! SURFF ALPB(Water)
```

will use implicit solvation of water to treat that. All solvents available for the original GFN-FF code are also here.

:::{Note}
Please notice that ALPB is a quadratic scaling model, so that for large systems will become **very** costly. We will work on a linear-scaling model more suitable for SURFF in the future, but for now this is also valid.
:::

(sec:modelchemistries.surff.qmsurff)=
## Combination with Other Methods via QM/SURFF

SURFF can be used as the MM part of a QM/MM calculation by choosing `! QM/SURFF` on the input. Right now, it by default uses the **additive** scheme and **electrostatic** embedding. For more detailed information about these, check the section about [ORCA's multiscale capabilities](#sec:multiscalesimulations.qmmm.orca).

As an example input, let's suppose you have a system with 250k atoms, but want to study only a part of that with a higher level DFT. If the total charge is zero and the QM charge is +3 with multiplicity 1, the input will look like:

```orca
! QM/SURFF
! PBE0 def2-TZVP

%QMMM 
    QmAtoms {0:250} End # atom indexes start at 0.
    Charge_Total 0 # 0 is the default total charge. change if needed. 
End

* MolFile 3 1 molecule.mol # here goes the charge of the QM part only!
```

ORCA will then automatically place all the link atoms, and run the calculations needed and print the total energy and gradient at the end. Again, this can be combined with any other ORCA functionality like the NEB-TS for reactivity, etc.

:::{Important}
Implicit solvation models will not work with the current QM/SURFF.
:::

(fig:modelchemistries.surff.surff-qmmm)=
```{figure} ../../images/surff/surff_qmmm_ribbon.png
:width: 90%
:align: center

Example of a possible split for QM/SURFF, where the ball-and-stick atoms are treated on a higher QM level, while the rest of the protein is treated with SURFF.
```

(sec:modelchemistries.surff.printlevels)=
## Print Levels

By setting a higher `PrintLevel` under the `%SURFF` block, you can obtain more detailed information on the force field parameters which were generated. At `PrintLevel High`, maybe the first most important are the fragments found by SURFF and their assigned formal charges, as shown by:

```orca
Fragment   1, Charge  0.0:

	 0,  1,  2,  3,  4,  5,  6,  7,  8,  9
	10, 11, 12, 13, 14, 15, 16, 17, 18, 19
	20, 21, 22, 23, 
```

here we have a fragment number, the total formal charge and the atomic indexes.

Then the reference angles and force constants/barriers are also printed, the total charges, and other quantities. Please note that the reported BDE at the final bonds table is not the total bond dissociation energy, but a quantity internally used by SURFF. The atom `Tag` printed is not a type in the common sense, it is also an internal flag for SURFF to discriminate between certain different chemistries.

(sec:modelchemistries.surff.parallel)=
## Parallelization using OpenMP

SURFF runs in parallel using OpenMP, unlike the rest of ORCA which runs using OpenMPI. This in general means you don't have to do anything except setting the usual `! SURFF L-Opt Pal8` flags. 

The `Pal8` will apply to both OpenMPI and OpenMP here. In case of QM/SURFF, eight cores will be used during the QM calculation via OpenMPI and eight will be used for SURFF via OpenMP during their respective stages. Some environment flags like `OMP_NUM_THREADS` or `OMP_STACKSIZE` might have an impact on the OpenMP part.

(sec:modelchemistries.surff.keywords)=
## Keywords

:::{tabularcolumns} \Y{0.26}\Y{0.28}\Y{0.46}
:::
(tab:modelchemistries.surff.keywords.methodblock)=
:::{flat-table} `%SURFF` block input keywords for SURFF.
:header-rows: 1
:class: footnotesize

* - Keyword
  - Options
  - Description

* - `TopoFile`
  - `"molecule.mol"` or `"molecule.sdf"` or `"molecule.surff.tmp"`
  - A structure file with same atom ordering as the input to fix a certain topology.
  
* - `ElecShift`
  - `[double]`
  - Multiplier of sum of vdW radii to set the cutoff for charge-transfer and polarization. Default 3.5.
  
* - `VdwShift`
  - `[double]`
  - Multiplier of sum of vdW radii to set the cutoff for van der Waals interactions. Default 6.0.
  
* - `PauliShift`
  - `[double]`
  - Multiplier of sum of vdW radii to set the cutoff for the Pauli repulsion. Default 2.0.

* - `DensityThresh`
  - `[double]`
  - Convergence criterion for density and charge models. Default 1e-3.
  
* - `BondType`
  - `Harmonic` or `Morse`
  - Type of bond function. Default is `Harmonic`.
  
* - `PrintLevel`
  - `Low`
  - Print level of the output. Default is `Low`.

* - 
  - `Normal`
  - 
  
* - 
  - `High`
  - 
  
* - `ElecEnGradMinE`
  - `[double]`
  - An internal threshold for the multipole method. Set it to zero together with `ElecEnGradMinF` to recover full pairwise Coulomb. Do not change otherwise. 
  
* - `ElecEnGradMinF`
  - `[double]`
  - An internal threshold for the multipole method. Set it to zero together with `ElecEnGradMinE` to recover full pairwise Coulomb. Do not change otherwise.
:::
