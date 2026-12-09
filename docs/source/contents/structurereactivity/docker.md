(sec:structurereactivity.docker)=
```{index} DOCKER, Automated Docking
```
# DOCKER: Automated Docking Algorithm

The most important aspects of chemistry and physics do not occur with single molecules, but when they interact with each other. Given any two molecules, how do we put them together in the best interacting "pose"? That is what we try to answer when using the ORCA DOCKER. Docking here refers to the process of taking two systems and putting them together in their best possible interaction.

:::{note}
The DOCKER in ORCA 6.1 was significantly improved, in both speed and accuracy, when compared to ORCA 6.0. These changes can also alter the results, but only because they are even more accurate.
:::

(sec:structurereactivity.docker.waterdimer)=
## Example 1: A Simple Water Dimer

Let us start with a very simple example. Given two water molecules, how do we find the optimal dimer? With the DOCKER, that is simple and can be done with:

```orcainput
!xTB

%docker Guest "water.xyz" end

*XYZ 0 1
O  -2.13487    2.63905   -0.01809
H  -1.16698    2.61938    0.02397
H  -2.41372    2.24598    0.82256
*
```

The file `water.xyz` is an `.xyz` file that contains the same water structure, optionally with charge and multiplicity (in that order) on the comment line (the second line by default):

```orca
3
0 1
O  -2.13487    2.63905   -0.01809
H  -1.16698    2.61938    0.02397
H  -2.41372    2.24598    0.82256
```

The molecule given in the regular ORCA input will be the host, and the guest structure is always provided through an external file using `Guest`.

The output will start with:

```orca
                               ***************
                               * ORCA Docker *
                               ***************

Reading guests from file             water.xyz
Number of structures read from file  1
Charge and multiplicity of guest     from file
Docking approach                     independent
Docking level                        normal
Optimizing host                      .... -5.070544 Eh
Optimizing guest                     .... -5.070544 Eh
```

Here it writes the name of the file with the guest structure, the number of structures read, some extra information, and then optimizes both host and guest, which are the same in this case, by default using GFN2-XTB.

:::{note}
If no multiplicity or charge are given, the guest is assumed to be neutral and closed-shell.
:::

:::{note}
The DOCKER currently works **only** with the GFN-XTB, GFN-FF, SURFF, and [`ExtOpt`](sec:structurereactivity.optimization.externalmethods) methods, the first three with the ALPB solvation model. It will be expanded later to others.
:::

That is followed by some extra information that is explained in more detail in {ref}`sec:structurereactivity.docker.output`:

```orca
Starting Docker
---------------
Guest structure                      .... structure number 1
Guest charge and multiplicity        .... (0 , 1)
Final charge and multiplicity        .... (0 , 1)
PES used for swarm intelligence      .... CDP
Setting random seed                  .... done
Creating spatial grid
   Grid Max Dimension                5.50 Angs
   Angular Grid Step                 32.73 degrees
   Cartesian Grid Step               0.50 Angs
   Points per Dimension              11 points
Initializing workers
   Population Density                0.50 worker/Ang^2
   Population Size                   57
Swarm intelligence search
   Minimization Algorithm            mutant particle swarm
   Min, Max Iterations               (3 , 10)
```

That is followed by the docking itself, which will stop after a few iterations:

```orca
   Iter   Emin          avDE         stdDE            Time
          (Eh)       (kcal/mol)    (kcal/mol)        (min)
   -------------------------------------------------------

       1 -10.147462     2.756033     1.821981         0.03
       2 -10.147462     2.121389     1.610208         0.03
       3 -10.148583     2.313606     1.365227         0.03
       4 -10.148583     1.846998     1.188680         0.02
       5 -10.148583     1.587332     1.168207         0.02
No new minimum found after 3 (MinIter) steps.
```

The idea here is to collect as many local minima as possible, that is, to collect a first guess for all possible modes of interaction between the different structures. We do this by allowing both structures to partially optimize, but it is important to note that we do not look for multiple conformers of the host and guest here.

With all solutions collected, we take a fraction of them and do a final full optimization:

```orca
Running final optimization
   Maximum number of structures      7
   Minimum energy difference         0.10 kcal/mol
   Maximum RMSD                      0.25 Angs
   Optimization strategy             regular
   Coordinate system                 redundant 2022
   Fixed host                        false

   Struc   Eopt       Interaction Energy       Time
           (Eh)               (kcal/mol)      (min)
   ------------------------------------------------

    1      -10.149006          -4.968378       0.01
    2      -10.149005          -4.967965       0.01
    3      -10.149007          -4.968825       0.01
    4      -10.149007          -4.968641       0.01
    5      -10.149007          -4.968743       0.01
    6      -10.149006          -4.968116       0.01
    7      -10.149007          -4.968678       0.01
```

As you can see, we also automatically print the `Interaction Energy`, which is simply the energy difference between the final complex, host, and guest. The final best structure with the lowest interaction energy is then saved in the `Basename.docker.xyz` file. If needed, all other structures are saved in `Basename.docker.struc1.all.optimized.xyz`, as written in the output:

```orca
All optimized structures saved to  :      Basename.docker.struc1.all.optimized.xyz

-------------------------------------
LOWEST INTERACTION ENERGY:  -4.968825 kcal/mol (structure 3)
-------------------------------------

(...)

The lowest energy structure was 1, with energy -10.149007.
Docked structures saved to    Basename.docker.xyz
```

:::{note}
The name `Basename.docker.struc1.all.optimized.xyz` refers to `struc1` because that is the first docked guest. Later this can be done with multiple guests, and that is only a way to organize the outputs.
:::

We are all set. The output can be visualized and it is, as expected:

(fig:structurereactivity.docker.waterdimer.figure)=
:::{figure} ../../images/docker_water_dimer.*
:width: 70%
The final water dimer found using the GFN2-XTB PES.
:::

(sec:structurereactivity.docker.uracildimer)=
## Example 2: A Uracil Dimer

Now for a slightly more complex example, a uracil dimer:

```orcainput
! xTB Pal16

%docker Guest "uracil.xyz" end

*XYZ 0 1
N    -0.2707028    0.7632994    1.0276159
H    -0.5957915    1.3097757    1.8163465
C    -0.3386212    1.3810817   -0.2276640
O    -0.7270425    2.5346295   -0.3329857
N     0.3638189   -1.2896563    0.1949192
H     0.0796815    0.9143946   -2.3190044
C     0.3781329   -0.7736192   -1.0714063
H     0.6499130   -1.4675080   -1.8526542
C     0.0669084    0.5154897   -1.3194961
H     0.4818502   -2.2779688    0.3498201
C    -0.0016589   -0.5616540    1.3117092
O    -0.0864879   -1.0482643    2.4227999
*
```

The file `uracil.xyz` is a simple repetition of the structure, as with the water before.

In this case the output is more diverse, and in fact many different poses appear as candidates for the final optimization:

```orca
   Struc   Eopt       Interaction Energy       Time
           (Eh)               (kcal/mol)      (min)
   ------------------------------------------------

    1      -49.248577         -11.723457       0.08
    2      -49.250442         -12.893758       0.08
    3      -49.245624          -9.870339       0.03
    4      -49.252991         -14.493130       0.06
    5      -49.248470         -11.656256       0.05
    6      -49.259335         -18.474228       0.05
    7      -49.259269         -18.432902       0.08
    8      -49.254913         -15.699019       0.03
    9      -49.254927         -15.708244       0.03
   10      -49.241672          -7.390198       0.02
   11      -49.246534         -10.441269       0.03
```

Structure number 6 is found to be the one with the lowest interaction energy:

```orca
-------------------------------------
LOWEST INTERACTION ENERGY: -18.474228 kcal/mol (structure 6)
-------------------------------------
```

Here is a scheme with the structures found and their relative energies:

(fig:structurereactivity.docker.uracildimer.figure)=
:::{figure} ../../images/docker_uracil.*
Uracil dimer structures generated by DOCKER (duplicates removed) with relative energies in kcal/mol.
:::

:::{note}
There might be duplicated results after the final optimization. These are currently **not** removed automatically. Here they were removed manually.
:::

:::{important}
The `Pal16` flag means XTB will run in parallel, but the ORCA DOCKER could be parallelized much more efficiently by parallelizing over the workers. That will be done for future versions and will be significantly more efficient.
:::

(sec:structurereactivity.docker.repeatguest)=
## Example 3: Adding Multiple Copies of a Guest

Suppose you want to add multiple copies of the same guest, for example three water molecules on top of the uracil one after the other. That can be done with:

```orcainput
! xTB Pal16

%docker
    Guest        "water.xyz"
    NRepeatGuest 3
end

*XYZ 0 1
N    -0.2707028    0.7632994    1.0276159
H    -0.5957915    1.3097757    1.8163465
C    -0.3386212    1.3810817   -0.2276640
O    -0.7270425    2.5346295   -0.3329857
N     0.3638189   -1.2896563    0.1949192
H     0.0796815    0.9143946   -2.3190044
C     0.3781329   -0.7736192   -1.0714063
H     0.6499130   -1.4675080   -1.8526542
C     0.0669084    0.5154897   -1.3194961
H     0.4818502   -2.2779688    0.3498201
C    -0.0016589   -0.5616540    1.3117092
O    -0.0864879   -1.0482643    2.4227999
*
```

The guests in `water.xyz` will be added on top of the previous best complex three times. There will now be files named `Basename.docker.struc1.all.optimized.xyz`, `Basename.docker.struc2.all.optimized.xyz`, and `Basename.docker.struc3.all.optimized.xyz`, one for each step. Still, the same final `Basename.docker.xyz` file is written, and now a `Basename.docker.build.xyz` file is also printed, with the best result after each iteration.

That is how the results look, from `Basename.docker.xyz`:

(fig:structurereactivity.docker.repeatguest.figure)=
:::{figure} ../../images/docker_water_cumulative.*
:width: 70%
Cumulative docking of three guests.
:::

:::{note}
By default the host is always optimized. This can be changed with `%docker FixHost true end`.
:::

(sec:structurereactivity.docker.bestguest)=
## Example 4: Find the Best Guest

Another common case is the following: given a list of guests, or conformers of the same guest (see {ref}`sec:structurereactivity.GOAT`), one might want to know what the "best guest" is, that is, the one with the lowest interaction energy.

In order to do that, simply pass a multixyz file and the DOCKER will try to dock all structures from that file, one by one:

```orcainput
!xTB

%docker Guest "uracil_water.xyz" end

*xyz 0 1
N    -0.2707028    0.7632994    1.0276159
H    -0.5957915    1.3097757    1.8163465
C    -0.3386212    1.3810817   -0.2276640
O    -0.7270425    2.5346295   -0.3329857
N     0.3638189   -1.2896563    0.1949192
H     0.0796815    0.9143946   -2.3190044
C     0.3781329   -0.7736192   -1.0714063
H     0.6499130   -1.4675080   -1.8526542
C     0.0669084    0.5154897   -1.3194961
H     0.4818502   -2.2779688    0.3498201
C    -0.0016589   -0.5616540    1.3117092
O    -0.0864879   -1.0482643    2.4227999
*
```

Here the file `uracil_water.xyz` looks like:

```orca
3
0 1
O  -2.13487    2.63905   -0.01809
H  -1.16698    2.61938    0.02397
H  -2.41372    2.24598    0.82256
12
0 1
N    -0.2707028    0.7632994    1.0276159
H    -0.5957915    1.3097757    1.8163465
C    -0.3386212    1.3810817   -0.2276640
O    -0.7270425    2.5346295   -0.3329857
N     0.3638189   -1.2896563    0.1949192
H     0.0796815    0.9143946   -2.3190044
C     0.3781329   -0.7736192   -1.0714063
H     0.6499130   -1.4675080   -1.8526542
C     0.0669084    0.5154897   -1.3194961
H     0.4818502   -2.2779688    0.3498201
C    -0.0016589   -0.5616540    1.3117092
O    -0.0864879   -1.0482643    2.4227999
```

with a water followed by a uracil molecule. First, the water will be added, then the uracil, but both separately. The initial output is a bit different:

```orca
                               ***************
                               * ORCA Docker *
                               ***************

Reading guests from file             uracil_water.xyz
Number of structures read from file  2
Charge and multiplicity of guests    from file
Docking approach                     independent
Docking level                        normal
```

Now two structures are read from file, and the `Docking approach` is labeled as `independent`, meaning each structure will be docked independently of the other.

After everything, the output is:

```orca
-------------------------------------
LOWEST INTERACTION ENERGY: -18.482854 kcal/mol (structure 6)
-------------------------------------

Total time for docking:       4.84 minutes

The lowest energy structure was 2, with energy -49.259349.
Docked structures saved to    Basename.docker.xyz
```

One can see that the lowest interaction energy was that of structure 2 (the uracil), meaning it interacts more strongly with the host than the water molecule does. The file `Basename.docker.xyz` will contain all final structures, ordered by interaction energy.

(fig:structurereactivity.docker.bestguest.figure)=
:::{figure} ../../images/docker_independent.*
:width: 70%
Independent docking of water and uracil on top of an uracil molecule.
:::

:::{note}
By default, the docking approach uses a fixed random seed and should always give the same result on the same machine. To make it completely random, add `%docker RandomSeed true end`.
:::

:::{note}
In order to use the faster GFN-FF instead of GFN2-XTB, use `!Dock(GFN-FF)`. For a quicker (and less accurate) docking, use `!QuickDock`.
:::

:::{note}
To try multiple conformers of the guest, the ensemble file printed by GOAT, `Basename.finalensemble.xyz`, can be given directly here and the whole ensemble will be tested against a given host.
:::

A detailed summary of the other options can be found in {ref}`sec:structurereactivity.docker.keywords`.

(sec:structurereactivity.docker.theory)=
## Underlying Theory

The basic idea behind the DOCKER is to use a type of swarm intelligence {cite}`shami_particle_2022` to find local minima where host and guest are best positioned with respect to each other, based on the energies and gradients of a given potential energy surface (PES).

Swarm-intelligence algorithms were invented to mimic the behavior of animals such as bees and ants, and they fit the problem here quite well, as shown below. The basic steps needed for the algorithm are:

1. Optimize host and guest.
2. Create a spatial grid around the host.
3. Initialize a possible set of random solutions.
4. Let the swarm intelligence find local minima.
5. Preoptimize with SURFF a large number of these minima.
6. Collect a fraction of the best solutions found in step 4 and fully optimize them.
7. The structure with the lowest energy is considered the best solution.

To quickly demonstrate how the initial set of solutions "evolves" to find different local minima, take the substituted biphenyl below as an example host. The figure below demonstrates how a water molecule, used as the guest, is docked onto the initial host.

Each gray ball represents one possible placement of the water molecule, ignoring here its rotation angle. At the start, they are all distributed over the host without any bias. As the iterations go by, the algorithm starts to detect that both sides of the molecule have lower-energy solutions than the aromatic rings, as expected, and the possible solutions start to converge to those points.

In the end, solutions containing water molecules binding to both sides are taken, the system is then fully optimized, and one finds that the best binding occurs with the hydroxy group to the right.

(fig:structurereactivity.docker.theory.pso)=
:::{figure} ../../images/docker_PSO.*
The docking process of a water molecule on the substituted biphenyl.
:::

:::{important}
Right now the DOCKER can only be used together with the fast GFN-XTB methods; it will be generalized later. It is also not fully exploiting the available parallelization potential yet, and can be much faster in future versions.
:::

(sec:structurereactivity.docker.output)=
## Looking Deeper into the Output

The details related to the grid and the swarm optimization can be found in the output. Here is one example taken from the water-dimer example in the earlier section:

```orca
Creating spatial grid
   Grid Max Dimension                5.50 Angs
   Angular Grid Step                 32.73 degrees
   Cartesian Grid Step               0.50 Angs
   Points per Dimension              11 points
Initializing workers
   Population Density                0.50 worker/Ang^2
   Population Size                   57
Swarm intelligence search
   Minimization Algorithm            mutant particle swarm
   Min, Max Iterations               (3 , 10)
```

The `Population Density` here defines how many solutions will be placed on the initial grid around the host and can be controlled by `%docker SwarmPopDensity 0.50 end`, while the population size is a direct consequence of that, unless specified by `SwarmPopSize` under `%docker`.

Another important piece of information is `Min, Max Iterations`, which define the minimum number of iterations before checking for convergence, and the maximum possible number of iterations. These can be changed by setting `SwarmMinIter` and `SwarmMaxIter` under `%docker`.

Then, during the swarm search itself, here called the "evolution step", host and guest are partially optimized using the same criteria as for `!SloppyOpt`, and their energy at convergence is taken as a convergence criterion. The printing, again for the previous example, reads:

:::{note}
All of the optimizations respect constraints and/or wall potentials given in the `%geom` block. The host can be easily frozen with `%docker FixHost true end`.
:::

```orca
   Iter   Emin          avDE         stdDE            Time
          (Eh)       (kcal/mol)    (kcal/mol)        (min)
   -------------------------------------------------------

       1 -10.147462     2.756033     1.821981         0.03
       2 -10.147462     2.121389     1.610208         0.03
       3 -10.148583     2.313606     1.365227         0.03
       4 -10.148583     1.846998     1.188680         0.02
       5 -10.148583     1.587332     1.168207         0.02
No new minimum found after 3 (SwarmMinIter) steps.
```

Here we have the number of iterations, the energy of the best solution found during the process, the average energy difference from the lowest solutions, and its standard deviation. The first number shows whether the system is evolving toward lower-energy solutions, and the latter two give an idea of the "spread" of the energies found.

If no new minimum is found over `SwarmMinIter` iterations, the algorithm is considered converged and the best solutions are taken to the final optimization step.

(sec:structurereactivity.docker.finalsteps)=
## The Final Steps

After the evolution step, a total of $max(sqrt(SwarmPopSize),5)$ structures are taken from the set of solutions for a final full optimization. The output looks like:

```orca
Running final optimization
   Maximum number of structures      7
   Minimum energy difference         0.10 kcal/mol
   Maximum RMSD                      0.25 Angs
   Optimization strategy             regular
   Coordinate system                 redundant 2022
   Fixed host                        false
```

To avoid redundant solutions being optimized here, a check is made such that only structures with an energy difference of at least `Minimum energy difference` and `Maximum RMSD`, obtained after an optimal rotation using the quaternion approach, are taken. The coordinate system is also automatically set to Cartesian if there are more than 300 atoms in total. Set `AutoCoordSys false` to avoid that, or use `%geom CoordSys Cartesian end` to use Cartesian coordinates throughout the docking process.

If some optimizations fail during the process, they will be flagged as `optimization failed`, as in the example below:

```orca
   Struc   Eopt       Interaction Energy       Time
           (Eh)               (kcal/mol)      (min)
   ------------------------------------------------

    1      -10.149006          -4.968378       0.01
    2      -10.149005          -4.967965       0.01
    3       optimization failed                0.01
    4      -10.149007          -4.968641       0.01
   (...)
```

That only means some of the solutions failed to fully optimize at the end, and in the printed file their energy is set to 1000 Eh to show that the job was not completed. If you want to increase the number of iterations, or change the final convergence criteria, just change them using the `%geom` block as usual.

(sec:structurereactivity.docker.bondbias)=
## Adding a Bond Bias to the Docking Process

The bond biases available for geometry optimization, see {ref}`sec:structurereactivity.optimization.bondbias`, can also be applied to the DOCKER, but the input here is slightly different.

As the DOCKER does not know the total number of atoms from the start, the `%docker` block needs the first atom numbers from guest and host, in that order, and not the atom numbers in the final complex.

For example, to add a bond bias between atom 2 from the guest and atom 19 from the host during the docking process, use:

```orca
%docker
  Bias { B 2 19 } end
end
```

The same parameters and their defaults from the `%geom` block are used here.

:::{note}
This will also be applied to the SOLVATOR if `ClusterMode Docking` (default) is used. The guest atom number corresponds to that of the solvent, as printed in the output.
:::

:::{important}
If biases are added from the `%docker` block, they will override any other bias from the `%geom` block.
:::

(sec:structurereactivity.docker.grid)=
## Defining the Center and Extent of the Grid

As explained above, the placement of guest molecules is done with the help of a spatial grid. By default, the grid is built around the centroid of the host molecule. However, if a different position for the grid is wanted, it can be changed by setting an arbitrary center and extents.

Its center can be defined directly in terms of Cartesian coordinates:

```orca
%docker
  GridCenter 1.00, 0.642, -1.234 # coordinates in Angstroem
end
```

A list of atoms can also be given, and the centroid of those atoms will be taken. If a single atom is given, that will of course be the center:

```orca
%docker
  GridCenterAtoms {0:5 7} end # numbers starting from 0, as usual
end
```

:::{important}
If `GridCenterAtoms` is given and the host is optimized, which is the default case, the grid center will be defined only **after** the geometry is optimized. For the `GridCenter` option, the center will be fixed at the desired Cartesian coordinates.
:::

The extent of the grid around that center can be controlled by:

```orca
%docker
  GridExtent 15 # extent in Angstroem
end
```

Then all x, y, and z coordinates will expand that much from the center. It has to be a cube, and all dimensions will be the same. If an extent is not given, the default values will be used.

:::{note}
There is no problem setting the grid extent to regions where atoms are present. The grid will only be built around them, as in the default case.
:::

(sec:structurereactivity.docker.extopt)=
## Combining the DOCKER with Any Other Method

The DOCKER can also be combined with any other method, from ORCA or from any external AI/ML potential. This can be done through the [`ExtOpt`](sec:structurereactivity.optimization.externalmethods) functionality; see {ref}`sec:structurereactivity.optimization.externalmethods`. The external method can be used either during the swarm-intelligence step, controlled via the `SwarmPES` keyword, during the preoptimization via `PreOptPES`, or only for the final optimization if given as simple input.

The way to define the external method is exactly the same as described in the referenced section. Only one external method can be used per DOCKER run, in any or all of these steps. During the swarm step, as usual, it will **only** do single points and will not run any optimization.

(sec:structurereactivity.docker.tips)=
## General Tips

1. To quickly change the PES of the docking process, you can use `!Dock(GFN2-XTB)`, `!Dock(GFN1-XTB)`, `!Dock(GFN0-XTB)`, or `!Dock(GFN-FF)`.
2. For a quicker and less accurate docking, the input `!QuickDock` is also available.
3. There are four levels of docking procedure, from simple to more elaborate: `Screening`, `Quick`, `Normal` (default), and `Complete`, which can be given as `%docker DockLevel Complete end`.
4. To increase the final number of structures optimized in the end, just change `NOpt` under `%docker`.
5. If the guest topology is somehow changed during the docking process, that structure will be discarded. This can be turned off by setting `%docker CheckTopo false end`.

:::{important}
By the time of the ORCA 6.1 release, this algorithm had still not been published. Publications were under preparation.
:::

(sec:structurereactivity.docker.keywords)=
## Keywords

A collection of DOCKER-related simple input keywords is given in {numref}`tab:structurereactivity.docker.keywords.simple`. All `%docker`-block options are summarized in {numref}`tab:structurereactivity.docker.keywords.block`.

:::{tabularcolumns} \Y{0.30}\Y{0.70}
:::
(tab:structurereactivity.docker.keywords.simple)=
:::{flat-table} Simple input keywords for the DOCKER algorithm.
:header-rows: 1
:class: footnotesize

* - Keyword
  - Description

* - `QuickDock`
  - Set `DockLevel` to `Quick`

* - `NormalDock`
  - Set `DockLevel` to `Normal`

* - `CompleteDock`
  - Set `DockLevel` to `Complete`

* - `Dock(GFN-FF)`
  - Use `GFN-FF` as the docking PES

* - `Dock(GFN0-XTB)`
  - Use `GFN0-XTB` as the docking PES

* - `Dock(GFN1-XTB)`
  - Use `GFN1-XTB` as the docking PES

* - `Dock(GFN2-XTB)`
  - Use `GFN2-XTB` as the docking PES

:::

:::{tabularcolumns} \Y{0.25}\Y{0.22}\Y{0.53}
:::
(tab:structurereactivity.docker.keywords.block)=
:::{flat-table} `%docker` block input keywords for the DOCKER algorithm.
:class: footnotesize
:header-rows: 1

* - Keyword
  - Options
  - Description

* - `Guest`
  - `"filename.xyz"`
  - An `.xyz` file, which can be multi-structure, from where the guest(s) will be read. It can contain different charges and multiplicities for each guest on the comment line. These are only read if exactly two integer numbers are given; otherwise they are ignored.

* - `DockLevel`
  - `Screening`
  - Defines a general strategy for docking.

* -
  - `Quick`
  - Will alter things like population density and the final number of optimized structures. The default is `normal`.

* -
  - `Normal`
  -

* -
  - `Complete`
  -

* - `PrintLevel`
  - `Low`
  -

* -
  - `Normal`
  - Default.

* -
  - `High`
  - Will print many extra files.

* - `NRepeatGuest`
  - `1`
  - Number of times to repeat the content of the `Guest` file.

* - `Cumulative`
  - `true`/`false`
  - Add the contents of the `Guest` file one on top of each other. The default is `false`, meaning each will be done independently.

* - `GuestCharge`
  - `0`
  - Can be used to define a charge for the guest (default: `0`).

* - `GuestMult`
  - `1`
  - Same for multiplicity (default: `1`). Both can also be given via the comment line of `"filename.xyz"`, see above.

* - `RandomSeed`
  - `true`/`false`
  - Whether to allow the process to be truly random and give different results every time (default: `false`).

* - `FixHost`
  - `true`/`false`
  - Freeze coordinates for the host during all steps (default: `false`).

* - `OptLevel`
  - `SloppyOpt`
  - Default optimization level inside the DOCKER.

* -
  - `LooseOpt`
  -

* -
  - `NormalOpt`
  -

* - `AutoCoordSys`
  - `true`/`false`
  - Automatically use Cartesian coordinates for the docking process (default: `false`).

* - `AllowMetalCoord`
  - `true`/`false`
  - Allow the DOCKER to place atoms close enough to metals to create coordination bonds. By default this is `false`, and such bonds will only occur through optimization.

* - `MBondFac`
  - `1.0`
  - A multiplying factor for the radii when defining a bond with metals. The default is `1.0`.

* - {cspan}`1` *Grid options:*

* - `GridCenter`
  - `1.00, 0.642, -1.234`
  - Cartesian coordinates for the center in Angström.

* - `GridCenterAtoms`
  - `{0:5 7} end`
  - A list of atoms from which the centroid will be taken.

* - `GridExtent`
  - `15`
  - The extent, from the center, in one dimension in Angström.

* - {cspan}`1` *Swarm-intelligence step:*

* - `PopDensity`
  - `5.0`
  - Population density per Angström squared. The default depends on the docking level.

* - `PopSize`
  - `500`
  - A fixed number for the population size.

* - `SwarmMaxIter`
  - `10`
  - Maximum number of iterations.

* - `SwarmMinIter`
  - `3`
  - Minimum number of iterations before checking for convergence, and the minimum number of unchanged steps required to signal convergence.

* - `SwarmPopDensity`
  - `0.5`
  - The population density based on the host grid.

* - `SwarmPopSize`
  - `150`
  - A fixed number for the swarm population size.

* - `SwarmPES`
  - `CDP`
  - Which PES to use **only** during the evolution step. The default, `CDP`, is **much** faster than the others.

* -
  - `GFNFF`
  - Can be different from the final optimization.

* -
  - `GFN0xTB`
  -

* -
  - `GFN1xTB`
  -

* -
  - `GFN2xTB`
  -

* -
  - `SURFF`
  -

* -
  - `ExtOpt`
  -

* - `CheckTopo`
  - `true`/`false`
  - Check the topology of both host and guest during the docking process. The default is `true`.

* - {cspan}`1` *Preoptimizations:*

* - `PreOpt`
  - `true`/`false`
  - Controls whether the preoptimization step will be done. Default: `true`.

* - `PreOptPES`
  - `SURFF`
  - Can be different from the final optimization. The default is `surff`.

* -
  - `GFNFF`
  -

* -
  - `ExtOpt`
  -

* - {cspan}`1` *Final optimizations:*

* - `NOpt`
  - `10`
  - A fixed number of structures to be optimized.

* - `NoOpt`
  - `true`/`false`
  - Do not optimize any structure at all (default: `false`).

:::