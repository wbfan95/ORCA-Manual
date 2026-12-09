(sec:spectroscopyproperties.nocv)=
```{index} NOCV, EDA
```
# Extended Transition State with Natural Orbitals for Chemical Valence (ETS-NOCV/EDA-NOCV)

:::{Note}
The EDA-NOCV implementation introduced in ORCA 5.0 {cite}`cardenas2025` performs the required fragment calculations automatically. The earlier workflow requiring separate fragment single-point calculations is deprecated.
:::

In ORCA chemical bonds can be analyzed using the EDA-NOCV framework {cite}`cardenas2025`. This framework combines the Extended Transition State (ETS) energy decomposition method with the Natural Orbitals for Chemical Valence (NOCV) to analyze the electron density
rearrangement taking place upon bond formation {cite}`nocv2009`. 
The ETS method decomposes the energy associated with bond formation into four components:

$$
\Delta E_\text{int}=\Delta E_\text{elstat}+ \Delta E_\text{Pauli} +\Delta E_\text{orb} + \Delta E_\text{disp}
$$ (eqn:spectroscopyproperties.nocv.ets)

The interaction energy is defined relative to separately calculated molecular fragments at the geometries they adopt in the adduct. In the EDA construction, their frozen densities are brought together to form a promolecule, before electronic relaxation to the final adduct density. The electrostatic term describes the classical interaction between the frozen fragment charge distributions. The Pauli contribution accounts for the energy change associated with enforcing antisymmetry and the accompanying exchange-correlation contribution.

$$
\Delta E_{Pauli}=\Delta \tilde{E}_{Pauli}+\Delta E^{0}_{XC}
$$ (eqn:spectroscopyproperties.nocv.pauli)

It is important to highlight that the value reported in the EDA/ETS decomposition as `Pauli Energy` corresponds to $\tilde{E}_{Pauli}$.

The third term of the ETS decomposition corresponds to the energy associated with the interaction between the occupied and unoccupied orbitals of one molecular fragment and the other. Thus, it is associated with the change in electron density during bond formation. More specific correspond to the relaxation of the promolecule electron density into the final molecule electron density.  

Finally, the last term represents a "dispersion" contribution to the interaction and it is present when semiclassical correction schemes (e.g., Grimme's D4 correction) or when Non-Local (e.g., NL and SCNL) correction are used. These corrections are available for local, hybrid and double-hybrid functionals, for further details refer to Sec. {ref}`sec:modelchemistries.dispersioncorrections`.

A complementary framework to study in more detail the dispersion contribution is the Atomic Decomposition of London Dispersion Energy {cite}`regni2025ADLD`([ADLD](sec:spectroscopyproperties.led.ad.ld)). The user can set this dispersion decomposition for [DFT-D](sec:modelchemistries.dispersioncorrections) corrections for both the fragments and the adducts. Then it can examine the atom-resolved changes in the dispersion contribution. 

The EDA-NOCV method decomposes this term into contributions associated with pairs of orbitals. These orbitals are obtained by diagonalizing the difference density matrix between the molecule and the "supermolecule" resulting from the non-interacting molecular fragments. 

$$
\Delta E_{orb}=\sum_{k=1}^{N/2} \Delta E_{k}^{orb}
$$ (eqn:spectroscopyproperties.nocv.orbital)

(sec:spectroscopyproperties.nocv.running)=
## Running an EDA-NOCV Analysis

:::{Note}
The current implementation of the EDA-NOCV method supports mean-field methods for both open-shell and closed-shell calculations.
:::

To perform an EDA-NOCV analysis, three key components must be specified:

1. **The type of calculation**: this defines the overall computational framework and determines whether the analysis will be conducted using restricted or unrestricted mean-field methods.
2. **The method used for each fragment**: this includes the choice of basis sets and exchange-correlation functionals or other theoretical methods applied to each fragment individually. Typically, each fragment should be treated at the same level of theory as the adduct. 
3. **The atoms that correspond to each fragment**: this requires defining which atoms belong to each fragment in the molecular system, allowing ORCA to partition the molecule accordingly.

The EDA-NOCV analysis is performed using the `!EDA` simple input keyword. In the following example, we have the input file for an EDA-NOCV analysis of the bond between the two carbon atoms in an ethane molecule. The new implementation allows the study of this system by considering two methyl groups as molecular fragments, with opposite spins for the unpaired electrons.

```orcainput
#
# Example of an EDA-NOCV calculation for the CH3-CH3 system with triplet fragments
#

!BP86 TZVP EDA        # EDA keyword

%eda                  # EDA block                       
  Frag1 "BP86 TZVP"   # Method for fragment 1 
  Frag2 "BP86 TZVP"   # Method for fragment 2
  Frag1_C 0           # Charge of fragment 1
  Frag1_M 2           # Multiplicity of fragment 1
  Frag1_FS True       # Flip spin option for fragment 1
  Frag2_C 0           # Charge of fragment 2
  Frag2_M 2           # Multiplicity of fragment 2
  Orbital_Approx 1    # Method used for calculating the Orbital Energy
end

*xyz 0 1                                            
 C  0.019664  -0.034069   0.009101
 H  0.039672  -0.069395   1.109620
 H  1.063205  -0.065727  -0.341092
 H -0.474230  -0.953693  -0.341621
 C -0.703210   1.217999  -0.497874
 H -0.723753   1.252869  -1.598316
 H -1.746567   1.250049  -0.147169
 H -0.208833   2.137544  -0.147653
*

%Frag              # Fragment assignment using %frag block
  Definition
    1 {0:3} end
    2 {4:7} end
  end
end
```


All the parameters associated with the EDA-NOCV calculation can be specified within the `%eda` block. The method used for each fragment can be specified in two ways: by using keywords or by passing a file. The first method is done by using the `Frag1` and `Frag2` keywords for fragments 1 and 2, respectively. In quotes, you must specify the level of theory and basis set used for each fragment, as well as any other keyword options. It is standard to use the same level of theory for each fragment and for the molecule, but it is also possible to specify different ones.

:::{Caution}
The basis set used for each molecular fragment and the complete molecule must be consistent. Each molecular fragment may use a different basis set, but this must also be specified for the corresponding atoms/fragments in the molecule calculation using the `%basis` block. For example:

```orca
!B3LYP EDA

%basis
  FragBasis 1 "TZVP"
  FragBasis 2 "def2-SVP"
end

%eda
  Frag1 "B3LYP TZVP"
  Frag2 "B3LYP def2-SVP"
end
.
.
.

```

:::


If additional parameters are required for the calculations of the fragments it is possible to 
pass them in a separate file by using the keywords `Frag1_MethodFile` and `Frag2_MethodFile`.

```orca
%eda
  Frag1_MethodFile "Method.txt"
  Frag2_MethodFile "Method.txt"
end
```

This option should be used especially when a method cannot be specified by using only keywords, but a method block must be used. For example, to specify unsupported solvents in implicit solvation methods, such as C-PCM. In this case, the method file would look like: 

```orca
BP86 TZVP

%cpcm                 # CPCM block
  Epsilon 80          # Dielectric constant
  refrac  1.0         # Refractive index
end
```

:::{Note}
The "!" symbol is not required when specifying methods for each fragment. Neither when using the `Frag1` and `Frag2` keywords in the `%eda` block nor in the method file when using `Frag1_MethodFile` and `Frag2_MethodFile`. 
:::


:::{Caution}
The fragment calculations do not automatically inherit most of the settings specified for the adduct. When using `Frag1_MethodFile` and `Frag2_MethodFile`, the electronic-structure method, basis set, numerical grid, SCF convergence settings, dispersion correction, implicit-solvation model, and any other method-specific options required for the fragments must be specified explicitly in the corresponding method files.

Only the parallelization and memory settings (`%pal` and `%maxcore`) are automatically propagated to the fragment calculations and should not be included in the fragment method files.

For a physically meaningful EDA-NOCV decomposition, the settings used for the fragments should be consistent with those used for the adduct, unless a different fragment reference is intentionally required.
:::

The current implementation allows for charged and open-shell fragments. To specify the charge of each fragment, the keywords `Frag1_C` and `Frag2_C` must be used. Similarly, the keywords `Frag1_M` and `Frag2_M` can be used to specify the multiplicity of each fragment. By default, each fragment is considered to be neutral and closed-shell unless specified otherwise. The total charge of the fragments must add up to the charge of the molecule.


The new implementation also allows for specifying the spin of the unpaired electrons in one of the fragments. For example, in studying the CH$_3$-CH$_3$ system, the previous ORCA implementation only allowed the use of charged closed-shell fragments,  CH$_3^{+1}$ and CH$_3^{-1}$. Now, it is possible to consider neutral open-shell methyl groups as molecular fragments. By default, the unpaired electrons in an open-shell system are considered spin-up electrons in ORCA, but this can be changed by using the keywords `Frag1_FS` and `Frag2_FS`. This adjustment allows for a reduction in Pauli repulsion between the two methyl fragments.

The molecular fragments can be specified using the `%Frag` block or by indicating, next to each atom, to which molecular fragment they belong. This is done by placing the number 1 for the first fragment and the number 2 for the second fragment in parentheses next to each atom.

```orcainput
#
# Example of an EDA-NOCV calculation for Li-NH3 bonding
#

!BP86 TZVP EDA  

%eda
  Frag1 "BP86 TZVP"
  Frag2 "BP86 TZVP"
  Frag1_M 1
  Frag1_C 1
end

*xyz 1 1
Li(1)     -0.212072      1.951867      0.003088
N (2)     -0.424027     -0.022414     -0.010889
H (2)     -0.914047     -0.381589     -0.841562
H (2)     -0.958117     -0.388240      0.789150
H (2)      0.468043     -0.535155      0.011083
* 
```

It is important to note that when using the `%Frag` block, the indices of the atoms start from 0. For example, in the previous input for Li$^+$-NH$_3$ the fragments can alternatively be specified as:

```orca
%frag            # Fragment assignment using frag block
  Definition
    1 {0} end
    2 {1:4} end
  end
end
```
:::{Note}
An additional keyword, `Orbital_Approx`, controls how the Orbital term is calculated in the EDA-NOCV analysis.  

- **Original work:**  
  In the original EDA-NOCV paper {cite}`nocv2009`, the Orbital term was computed using the **mid-point rule**, to calculate the difference between adduct and promolecule energies.  

- **Current ORCA implementation:**  
  ORCA extends this by providing higher-order numerical approximations, including **Simpson's rule** and **Boole's rule**.  

- **Default behavior:**  
  By default, **Simpson's rule** is used, as it offers an excellent balance between precision and computational efficiency for most cases.  

- **Special cases:**  
  In situations where the electron densities of the promolecule and the molecule diverge strongly, **Boole's rule** may be preferable. However, this requires the calculation of additional Fock operators, making it more computationally demanding (each extra Fock operator costs roughly as much as one SCF iteration).  

- **Available options for `Orbital_Approx`:**  
  - `0`: Mid-point rule (rarely used)  
  - `1`: Simpson's rule (**default**, recommended for most applications)  
  - `2`: Boole's rule (more accurate for problematic cases, but more expensive)  
:::

(sec:spectroscopyproperties.nocv.output)=
## EDA-NOCV Output File

The EDA-NOCV output is divided into two sections. The first section corresponds to the ETS Energy Decomposition Analysis. In this section, each energy term of the ETS decomposition method is printed in Hartree and kcal/mol units. Additionally, if dispersion corrections are used in the calculation, the difference between the dispersion correction for the molecule and that for the molecular fragments is printed. Here is the EDA-NOCV results for the Li$^+$-NH$_3$ input shown in the previous section:

```orca
--------------------------------------------------------------------------------
                         Energy Decomposition Analysis
--------------------------------------------------------------------------------
     Energy Term                      Hartree         Kcal/mol
--------------------------------------------------------------------------------
     Bond Energy                   -0.0606951779       -38.09
     Orbital Energy                -0.0181138301       -11.37
     Electrostatic Energy          -0.0698943902       -43.86
     Pauli Energy                   0.0311314946        19.54
     Delta E^0(XC)                 -0.0038170134        -2.40
     Delta Dispersion               0.0000000000         0.00 

```

The second part corresponds to the orbital energy decomposition in terms of the NOCVs. In this section, the positive and negative eigenvalues associated with each NOCV pair are printed. The orbital energy contribution for each NOCV pair is given in kcal/mol. Additionally, each contribution is further divided into kinetic and potential energy components. The sum of all orbital contributions must match the total shown in the Energy Decomposition section. 

```orca
--------------------------------------------------------------------------------
                                NOCV analysis                                   
--------------------------------------------------------------------------------
  negative eigen.    positive eigen.    DE_k          DT_k        DV_k
         (e)                (e)      (Kcal/mol)   (Kcal/mol)   (Kcal/mol)
--------------------------------------------------------------------------------
    -0.1972432025      0.1972432025     -7.50      -104.45        96.96 
    -0.0804518243      0.0804518243     -1.84        37.57       -39.41 
    -0.0804301830      0.0804301830     -1.84        37.56       -39.40 
    -0.0193872139      0.0193872139     -0.16         7.73        -7.89 
    -0.0062264967      0.0062264967     -0.03       -14.21        14.19 
    -0.0006108673      0.0006108673     -0.00         1.68        -1.68 

                             Sum_k:    -11.37       -34.13        22.76 


```

In the case that an open-shell system, or molecular fragment is used, the NOCV section is divided into two parts. One for the spin-up (Alpha) and other for the spin down (Beta) NOCV pairs. The Energy Decomposition section remains the same. Here is the EDA-NOCV results for the  CH$_3\cdot$ and CH$_3\cdot$ input shown in the previous section:

```orca
--------------------------------------------------------------------------------
                         Energy Decomposition Analysis
--------------------------------------------------------------------------------
     Energy Term                      Hartree         Kcal/mol
--------------------------------------------------------------------------------
     Bond Energy                   -0.1776418532      -111.47
     Orbital Energy                -0.2616245160      -164.17
     Electrostatic Energy          -0.2105241711      -132.11
     Pauli Energy                   0.4120105303       258.54
     Delta E^0(XC)                 -0.1174259863       -73.69
     Delta Dispersion               0.0000000000         0.00 


--------------------------------------------------------------------------------
                             NOCV analysis  Alpha                                  
--------------------------------------------------------------------------------
  negative eigen.    positive eigen.    DE_k          DT_k        DV_k
         (e)                (e)      (Kcal/mol)   (Kcal/mol)   (Kcal/mol)
--------------------------------------------------------------------------------
    -0.4750327845      0.4750327845    -75.83      -124.63        48.80 
    -0.0599933854      0.0599933854     -1.69         8.51       -10.19 
    -0.0599917403      0.0599917403     -1.69         8.51       -10.20 
    -0.0510118074      0.0510118074     -0.85       -32.69        31.84 
    -0.0510053349      0.0510053349     -0.85       -32.68        31.83 
    -0.0412188369      0.0412188369     -0.92         9.08       -10.00 
    -0.0252608236      0.0252608236     -0.28       -19.31        19.04 
    -0.0006887548      0.0006887548     -0.00        -6.18         6.18 
    -0.0003325354      0.0003325354      0.00         4.22        -4.21 

                       Sum_k Alpha:    -82.09      -185.17       103.09 

--------------------------------------------------------------------------------
                             NOCV analysis  Beta                                  
--------------------------------------------------------------------------------
  negative eigen.    positive eigen.    DE_k          DT_k        DV_k
         (e)                (e)      (Kcal/mol)   (Kcal/mol)   (Kcal/mol)
--------------------------------------------------------------------------------
    -0.4750299362      0.4750299362    -75.83      -124.66        48.84 
    -0.0599969082      0.0599969082     -1.69         8.47       -10.16 
    -0.0599919936      0.0599919936     -1.69         8.50       -10.18 
    -0.0510107218      0.0510107218     -0.85       -32.65        31.80 
    -0.0510066746      0.0510066746     -0.85       -32.66        31.82 
    -0.0412230078      0.0412230078     -0.92         9.10       -10.01 
    -0.0252605237      0.0252605237     -0.28       -19.31        19.04 
    -0.0006887767      0.0006887767     -0.00        -6.19         6.18 
    -0.0003325489      0.0003325489      0.00         4.21        -4.21 

                       Sum_k  Beta:    -82.09      -185.20       103.11 
```

Additionally, the NOCV orbitals are saved in a file named `BaseName.NOCV.gbw`. These orbitals can be visualized with standard visualization programs such as Molden or Avogadro. 

(sec:spectroscopyproperties.nocv.visualization)=
## Visualization of Deformation Density Contributions Using `orca_plot`

The deformation density can be expressed as a set of contributions associated with the paired NOCVs:

$$
\Delta \rho(r)=\sum_{k=1}^{n/2} v_k \left[ -\psi_{-k}^2 +\psi_{k}^2 \right]= \sum_{k=1}^{n/2} \Delta \rho_k(r)
$$ (eqn:spectroscopyproperties.nocv.deformationdensity)

The new ORCA implementation allows for the visualization of these deformation density contributions. These densities are saved in the density container generated during the EDA-NOCV analysis. It is possible to visualize these densities by converting them into a readable format for standard visualization programs using `orca_plot`. To do this, the following command needs to be used:


```orca
orca_plot GbwFilename -i
```

This will show a set of different options to generate the corresponding files.

```orca
       1 - Enter type of plot
       2 - Enter no of orbital to plot
       3 - Enter operator of orbital (0=alpha,1=beta)
       4 - Enter number of grid intervals
       5 - Enter grid boundaries
       6 - Select output file format
       7 - Plot CIS/TD-DFT difference densities
       8 - Plot CIS/TD-DFT transition densities
       9 - Set AO(=1) vs MO(=0) to plot
      10 - List all available densities
      11 - Perform Density Algebraic Operations

      12 - Generate the plot
      13 - exit this program
```

Option 10 lists all the densities saved during the EDA-NOCV calculation. The densities corresponding to the NOCV pairs are denoted by `BaseName.NOCV0_0.tmp`, where "BaseName" is the name of the input file, and the number before the `.tmp` extension corresponds to the contribution to the deformation density. The first five density contributions are saved, so this number ranges from 0 to 4.  In the case of an open-shell calculation, the first five spin-up and spin-down contributions are saved. They are labeled `.NOCV0` for spin-up and `.NOCV1` for spin-down contributions. It is possible to specify additional density contributions to be saved with the `NOCVPrint` keyword, by default it is set to `5`.

```orca
Index:                                                   Name of Density
------------------------------------------------------------------------
    0:                                                        BaseName.scfp
    1:                                                        BaseName.scfr
    2:                                                      BaseName.P0.tmp
    3:                                                      BaseName.P1.tmp
    4:                                                 BaseName.NOCV0_0.tmp
    5:                                                 BaseName.NOCV0_1.tmp
    6:                                                 BaseName.NOCV0_2.tmp
    7:                                                 BaseName.NOCV0_3.tmp
    8:                                                 BaseName.NOCV0_4.tmp
    9:                                                 BaseName.NOCV1_0.tmp
   10:                                                 BaseName.NOCV1_1.tmp
   11:                                                 BaseName.NOCV1_2.tmp
   12:                                                 BaseName.NOCV1_3.tmp
   13:                                                 BaseName.NOCV1_4.tmp
```

To generate the plot, first select option `1 - Enter type of plot` from the main menu. Then a secondary menu will be open:

```orca
     1 -   molecular orbitals
     2 -   (scf) electron density          ......  (scfp   )  => AVAILABLE
     3 -   (scf) spin density              ......  (scfr   )  => AVAILABLE
     4 -   natural orbitals
     .
     .
     .
```

Here, we select the second option ` 2 -   (scf) electron density`. Then it will ask if `BaseName.scfp` is the density we want to use or not. This corresponds to the total density so we must say no. Then, it will require the name of the density we decided to use. Here, we put the name of the NOCV contribution that we are interested that was listed when we select option `10 - List all available densities` in the main menu.

It is also possible to select the format of the file we are going to generate by using  `6 - Select output file format` in the main menu as well as the grid used in option `4 - Enter number of grid intervals`. Finally, the plot file is generated by using option `12 - Generate the plot`. {numref}`fig:spectroscopyproperties.nocv.visualization.nocvsdens` shows the deformation density contributions of the first four NOCVs.

:::{Caution}
Do not confuse `BaseName.gbw` with `BaseName.NOCV.gbw` when wanting to plot the deformation densities. The former contains the deformation density associated to the NOCVs while the later contains the NOCVs orbitals.  
:::


(fig:spectroscopyproperties.nocv.visualization.nocvsdens)=
```{figure} ../../images/NOCVs_densities_Li_NH3.png
Deformation density associated to the first four NOCVs for the Li$^+$-NH$_3$
```

(sec:spectroscopyproperties.nocv.degeneracy)=
## Dealing With Fragments With Ground-State Degeneracy

In systems where the electronic configuration for the fragments ground state is degenerate one might be required to take additional precautions to  obtain accurate results for the EDA-NOCV decomposition. When dealing with degenerate fragments, the partially occupied molecular orbitals of the promolecule and molecule might not have the same orientation. This is reflected by obtaining integer values for the eigenvalues of the NOCV decomposition and having a higher orbital energy. This is caused by having an inappropiate orbital occupation when creating the promolecule molecular orbitals from the fragments molecular orbitals due to the degeneracy of the ground state electron configuration of the fragments. 

One example of this is the C-O system when considering the C and O fragments in their triplet ground state. In this case, the C atom has an electron configuration $2s^22p^2$ while the O atom has a configuration $2s^22p^4$. The 2p orbitals in both fragments are degenerate. When they come together to make a bond, the molecular fragments are combined as shown in {numref}`fig:spectroscopyproperties.nocv.degeneracy.coorbitals`. Thus, the orbitals containing unpaired electrons in one fragment should be consistent with the ones of the other fragment. This is done by ensuring that the partially occupied orbitals in both fragments are in the same orientation. 

(fig:spectroscopyproperties.nocv.degeneracy.coorbitals)=
```{figure} ../../images/C-O_molecular_orbitals.png
Molecular orbitals of CO molecule
```

So in case of C-O system, we must ensure that the two unpaired electrons of C atom are in the corresponding $2p^1_y$ and $2p^1_z$ orbitals such as they can combine with the two corresponding unpaired electrons of the $2p^1_y$ and $2p^1_z$ orbitals of the O atom. In this case, it would correspond to exchange the first partially occupied $2p^1_x$ with the unoccupied orbital $2p^0_z$ of the C atoms. In order to do this we need to first run a single-point calculation for the fragment that needs to be modified. Then, we can use the orbitals of that calculation as input for the C fragment calculation within the EDA-NOCV analysis by specifying the `Moread` keyword in the method file for the corresponding fragment and then passing the `.gbw` file by using the `%moinp` word. Then we need to specify the molecular orbitals of the fragment we want to exchange. This can be done by using the `Rotate` feature in the `%scf` block. 

```orca
%scf
  Rotate
   { MO1, MO2, Angle }
   { MO1, MO2, Angle, Operator1, Operator2 }
   { MO1, MO2} # Shortcut to swap MO1 and MO2. Angle=90 degrees.
  end
end
```

Where `MO1` and `MO2` refer to the indices of the molecular orbitals we want to exchange. For more detail see Section [Changing the Order of Initial Guess MOs and Breaking the Initial Guess Symmetry](#sec:essentials.initialguess.changes).

:::{Note}
The indices for molecular orbitals starts at zero.
:::

The next input corresponds to the calculation of the C-O system from fragment in their triplet ground state. The keyword `Frag1_FS` is used to flip the spin of the unpaired electrons of the C atom.

```orca
!BP86 TZVPP EDA

%eda
  Frag1_MethodFile "Frag1.method"
  Frag2 "BP86 TZVPP"
  Frag1_M 3
  Frag1_FS True
  Frag2_M 3
end

*xyz 0 1
  C(1)           0.00000000000000      0.00000000000000      0.0
  O(2)           0.00000000000000      0.00000000000000      1.136
*
```

In order to have the right occupancies, it is needed to exchange the molecular orbitals of the C fragment. The next input corresponds to the method file for the C fragment. By using the keywords `MoRead` in the simple input line and `%moinp` the `.gbw` file is passed that contains the molecular orbitals of a previous single point calculation for the C atom. In the `Rotate` subsection, the $2p_x^1$ and $2p_z^0$ orbitals are exchanged, which corresponds to the indices 2 and 4 (indices are example-specific). So that the $p$ orbital of carbon goes from $2p^1_x2p^1_y2p^0_z$ to $2p^0_x2p^1_y2p^1_z$ that is aligned with the one of oxygen $2p^2x2p^1_y2p^1_z$.

```orca
BP86 TZVPP MoRead

%moinp "Carbon.gbw"

%scf
  Rotate
  {2,4}
  end
end
```

This ensures consistency between the promolecule and molecule orbitals and minimizes the orbital energy.


(sec:spectroscopyproperties.nocv.doublehybrid)=
## EDA-NOCV and Double-Hybrid Functionals

Double-hybrid functionals can be used in EDA-NOCV calculations. They add an MP2 correlation contribution to the DFT energy. The EDA output therefore includes an `MP2 correlation` term corresponding to the difference between the MP2 correlation energies of the adduct and its fragment references. For example, the energy decomposition may contain:

```text
     MP2 correlation               ...              ...
```

For the adduct and both fragments, specify whether the MP2 density is `Relaxed` or `Unrelaxed` using the `%mp2` block. For example, the adduct input may contain:

```orcainput
! B2PLYP def2-TZVP def2-TZVP/C EDA

%mp2
  Density Relaxed
end
```

The fragment method specifications must independently include the corresponding MP2-density settings; these are not automatically inherited from the adduct.

The NOCV decomposition itself is constructed from the DFT-level density. In addition, the MP2-related contribution to the deformation density can be obtained as $DP_{mp2\_contribution}=\Delta P_{mp2\_level}-\Delta P_{DFT\_level}$. For restricted calculations this is saved as `BaseName.DP0.mp2`. For unrestricted calculations, `BaseName.DP0.mp2` and `BaseName.DP1.mp2` contain the alpha and beta contributions, respectively.

For double-hybrid calculations with `BSSE False`, the fragment atoms must be ordered consecutively to ensure correct mapping of MP2-related densities. See {ref}`sec:spectroscopyproperties.nocv.bsse` for details.

(sec:spectroscopyproperties.nocv.solvation)=
## EDA-NOCV with Implicit Solvation

The EDA-NOCV implementation can be combined with implicit solvation models such as C-PCM and SMD ({ref}`sec:essentials.solvationmodels.cpcm.detailed`). When implicit solvation is used, the corresponding solvent model should normally be specified consistently for the adduct and for both molecular fragments.

For example, an EDA-NOCV calculation of the water dimer in water can be performed as:

```orca
! B3LYP def2-TZVP CPCM(Water) EDA

%eda
  Frag1 "B3LYP def2-TZVP CPCM(Water)"
  Frag2 "B3LYP def2-TZVP CPCM(Water)"
end

* xyz 0 1
...
*
```

If additional solvent parameters must be specified through an input block, the corresponding fragment calculations can instead be defined using `Frag1_MethodFile` and `Frag2_MethodFile`.

For example:

```orca
! B3LYP def2-TZVP CPCM(Water) EDA

%eda
  Frag1_MethodFile "Frag1.method"
  Frag2_MethodFile "Frag2.method"
end

* xyz 0 1
...
*
```

with a corresponding fragment method file such as:

```orca
B3LYP def2-TZVP

%CPCM
  ...
end
```

:::{Caution}
The fragment calculations do not automatically inherit solvation settings from the adduct. Specify a consistent solvent model and compatible parameters for both fragments and the adduct. If custom CPCM or SMD settings are used, check the generated fragment outputs (`BaseName_frag1.out` and `BaseName_frag2.out`). Different solvent settings define different fragment reference environments and require careful interpretation.
:::

(sec:spectroscopyproperties.nocv.solvation.contributions)=
### Solvation Contributions to the Interaction Energy

When C-PCM is active, the EDA output contains an additional contribution labeled:

```orca
Delta CPCM Dielectric
```

This term corresponds to the change in the dielectric contribution associated with formation of the adduct from the molecular fragments.

When SMD is used, an additional contribution can also be reported as:

```orca
Delta SMD CDS correction
```

The corresponding terms are included in the interaction energy together with the standard EDA contributions.

A representative output has the form:

```orca
--------------------------------------------------------------------------------
                         Energy Decomposition Analysis
--------------------------------------------------------------------------------
     Energy Term                      Hartree         Kcal/mol
--------------------------------------------------------------------------------
     Bond Energy                   ...
     Orbital Energy                ...
     Electrostatic Energy          ...
     Pauli Energy                  ...
     Delta E^0(XC)                 ...
     Delta Dispersion              ...
     Delta CPCM Dielectric         ...
     Delta SMD CDS correction      ...
```

Only the solvent-dependent terms that are active for the selected model are printed.

The total interaction energy is calculated relative to the chosen fragment reference states, with the fragments evaluated at the geometries they adopt in the adduct:

$$
\Delta E_\mathrm{int}
=
E_\mathrm{adduct}
-
E_\mathrm{frag1}
-
E_\mathrm{frag2}.
$$ (eqn:spectroscopyproperties.nocv.solvation.interaction)

Thus, the solvent contributions reported by the EDA correspond to contributions to the interaction energy for the selected solvent model. They should not be interpreted as the difference between a gas-phase and a solvated EDA calculation.

:::{Note}
If the effect of the solvent relative to the gas phase is of interest, separate gas-phase and solvated EDA-NOCV calculations should be performed using the same molecular geometry. Changes in the individual EDA components can then be compared independently.
:::

The solvent reaction field can also change the electronic densities entering the electrostatic, Pauli, and orbital terms. Therefore, the explicitly reported solvent contribution is not the only difference relative to a gas-phase decomposition.

(sec:spectroscopyproperties.nocv.solvation.promolecule)=
### Solvent Treatment of the Promolecule

The solvent reaction field is included when the Fock operators required by the EDA-NOCV procedure are evaluated. Consequently, the promolecule and the intermediate densities involved in the ETS calculation are treated within the selected solvent model.

The `Orbital_Approx` option controls only the numerical approximation used for evaluating the orbital interaction contribution and does not alter the definition of the separately reported solvent contribution.

(sec:spectroscopyproperties.nocv.adld)=
## Atomic Decomposition of London Dispersion in EDA-NOCV

When a dispersion correction is used together with EDA-NOCV, ORCA performs an Atomic Decomposition of London Dispersion ({ref}`sec:spectroscopyproperties.adlddnl`) analysis for the adduct and molecular fragments.

This analysis is available for the dispersion models supported by the EDA-NOCV implementation, including:

- D2
- D3
- D4
- NL
- SCNL

The corresponding dispersion model must be specified consistently for the adduct and fragments.

No additional EDA keyword is required to activate the atomic decomposition. When EDA is requested together with a supported dispersion model, the atom-wise dispersion contributions are evaluated automatically.

For example:

```orca
! B3LYP D4 def2-TZVP EDA

%eda
  Frag1 "B3LYP D4 def2-TZVP"
  Frag2 "B3LYP D4 def2-TZVP"
end

* xyz 0 1
...
*
```

The usual EDA dispersion contribution is defined as

$$
\Delta E_\mathrm{disp}
=
E_\mathrm{disp}^\mathrm{adduct}
-
E_\mathrm{disp}^\mathrm{frag1}
-
E_\mathrm{disp}^\mathrm{frag2}.
$$ (eqn:spectroscopyproperties.nocv.adld.dispersion)

In addition to this total contribution, ORCA evaluates the corresponding change for each atom. Thus, for atom $A$,

$$
\Delta E_{\mathrm{disp},A}
=
E_{\mathrm{disp},A}^{\mathrm{adduct}}
-
E_{\mathrm{disp},A}^{\mathrm{fragment}},
$$ (eqn:spectroscopyproperties.nocv.adld.atomic)

where the fragment reference is taken from the fragment to which atom $A$ belongs.

The atom-wise differences are printed in an additional section following the standard EDA energy decomposition:

```text
------------------------------------------------------------
        ADLD Interaction Dispersion Decomposition
------------------------------------------------------------
Atom  Type Frag  Delta_Disp (Hartree)  Delta_Disp (Kcal/mol)
------------------------------------------------------------
...
...
...

Total interaction dispersion: ...
```

The columns have the following meaning:

- `Atom`: atom index in the complete molecular system.
- `Type`: chemical element.
- `Frag`: molecular fragment to which the atom belongs.
- `Delta_Disp`: change in the atomic dispersion contribution between the adduct and the corresponding isolated fragment.

The sum of all atom-wise contributions gives the total dispersion contribution to the interaction:

$$
\sum_A \Delta E_{\mathrm{disp},A}
=
\Delta E_\mathrm{disp}.
$$ (eqn:spectroscopyproperties.nocv.adld.sum)

:::{Note}
The detailed definition of the atomic dispersion energy associated with each dispersion model is discussed in the corresponding  {ref}`sec:spectroscopyproperties.adlddnl` and  {ref}`sec:modelchemistries.dispersioncorrections`  sections of the manual . The EDA-NOCV implementation uses these atomic contributions to construct the difference between the adduct and fragment dispersion energies.
:::

For non-local dispersion corrections, the same interpretation applies: EDA-NOCV reports the atom-wise change in the NL or SCNL dispersion contribution between the adduct and fragments.

An important distinction is that NL is evaluated as an energy correction after the SCF procedure, whereas SCNL is included self-consistently and therefore also affects the converged electron density. Consequently, an SCNL calculation may indirectly modify the electrostatic, Pauli and orbital contributions in addition to its explicitly reported dispersion contribution.

:::{Caution}
ADLD contributions are a decomposition of the selected dispersion model. They should not be interpreted as uniquely defined observable atomic energies.

Comparisons are most meaningful when the same dispersion model, electronic-structure method and molecular geometry are used.
:::

(sec:spectroscopyproperties.nocv.adld.atomordering)=
### Atom Ordering

The atomic contributions from the fragment calculations are mapped back to the corresponding atoms of the complete molecular system. Non-contiguous fragment definitions are therefore supported.

Nevertheless, preserving the atom order between related calculations and placing the atoms belonging to each fragment consecutively is recommended, particularly when EDA-NOCV is combined with other features requiring basis-set or orbital matching.

When BSSE correction is active, ghost atoms are present in the fragment calculations. Since the dispersion calculation is performed for each generated fragment input, small contributions associated with ghost centers may appear depending on the selected dispersion model.


(sec:spectroscopyproperties.nocv.bsse)=
## Basis-Set Superposition Error Correction

By default, EDA-NOCV includes the basis-set superposition error (BSSE) correction (`BSSE True`). Each fragment is calculated in the basis set of the complete adduct: the atoms of the other fragment are retained as ghost centers, providing basis functions without nuclear charge or electrons. This is the recommended setting for standard EDA-NOCV calculations and requires no additional keyword.

For comparisons with EDA implementations that do not apply BSSE correction, this treatment can be disabled using `BSSE False` in the `%eda` block:

```orca
%eda
  BSSE False
end
```

With `BSSE False`, each fragment is calculated using only its own atoms and basis functions. The corrected and uncorrected interaction energies therefore use different fragment references:

$$
\begin{aligned}
\Delta E_\mathrm{int}^{\mathrm{BSSE}} &= E_{AB}^{AB}-E_A^{AB}-E_B^{AB},\\
\Delta E_\mathrm{int}^{\mathrm{no\,BSSE}} &= E_{AB}^{AB}-E_A^{A}-E_B^{B},
\end{aligned}
$$ (eqn:spectroscopyproperties.nocv.bsse.interaction)

Here, the superscript denotes the basis used for each calculation. No separate BSSE energy term is printed: changing this option changes the fragment reference states and can affect the interaction energy as well as the electrostatic, Pauli, and orbital contributions. Separate EDA-NOCV calculations are needed to compare both treatments.

:::{Caution}
When using `BSSE False`, consider the following:

- **Atom ordering:** Place all atoms of fragment 1 first, followed by all atoms of fragment 2. Non-contiguous fragment definitions can require additional basis/orbital matching; check any warnings. **For double-hybrid functionals, contiguous fragment ordering is required to ensure correct MP2-related densities.** With `BSSE True`, the full atomic ordering is preserved through ghost centers, so this restriction does not apply.
- **Basis-set consistency:** Ensure that the basis sets assigned to the fragments match those used for the corresponding atoms in the adduct. This is especially important when using custom or fragment-dependent basis sets.
:::

**CPCM cavity treatment.** When CPCM is combined with EDA-NOCV, the `BSSE` setting also determines how the fragment solvent cavities are constructed. With the default `BSSE True`, the complementary fragment is retained as ghost centers, which participate in cavity construction. The adduct and both fragment calculations therefore use the same CPCM cavity geometry. This provides a consistent cavity reference for the interaction-energy decomposition, avoiding changes in cavity geometry between the adduct and its fragments. The electronic densities and their response to the solvent reaction field can nevertheless differ, so the corresponding solvation energies need not be equal.

With `BSSE False`, the complementary fragment is omitted and each fragment is evaluated with its own atoms, basis functions, and CPCM cavity.

:::{Important}
For CPCM calculations, changing `BSSE True` to `BSSE False` changes both the fragment basis sets and the solvent-cavity geometries. Differences in the interaction energy and individual EDA contributions may therefore reflect both effects; they should not be attributed solely to basis-set superposition error.
:::

The usual precautions for open-shell and degenerate fragments still apply; see {ref}`sec:spectroscopyproperties.nocv.degeneracy`. For meaningful comparisons between codes, use consistent methods, basis sets, geometries, fragment definitions, and solvation settings.

(sec:spectroscopyproperties.nocv.keywords)=
## Keywords

(tab:spectroscopyproperties.nocv.keywords.block)=
:::{flat-table} `%eda` Block Keywords for the EDA/ETS-NOCV Decomposition Analysis
:header-rows: 1
:class: footnotesize

* - Keyword
  - Default / Options
  - Description
* - `Frag1`
  - `"<keywords>"`
  - Method for fragment 1, specified using simple-input keywords.
* - `Frag2`
  - `"<keywords>"`
  - Method for fragment 2, specified using simple-input keywords.
* - `Frag1_MethodFile`
  - `"<filename>"`
  - File containing the method specification for fragment 1, including simple-input keywords and/or input blocks.
* - `Frag2_MethodFile`
  - `"<filename>"`
  - File containing the method specification for fragment 2, including simple-input keywords and/or input blocks.
* - `Frag1_C`
  - `0`
  - Charge of molecular fragment 1.
* - `Frag2_C`
  - `0`
  - Charge of molecular fragment 2.
* - `Frag1_M`
  - `1`
  - Multiplicity of molecular fragment 1.
* - `Frag2_M`
  - `1`
  - Multiplicity of molecular fragment 2.
* - `Frag1_FS`
  - `False`
  - If `True`, flips the spin of the unpaired electrons in fragment 1.
* - `Frag2_FS`
  - `False`
  - If `True`, flips the spin of the unpaired electrons in fragment 2.
* - `Orbital_Approx`
  - `1`
  - Numerical approximation used to calculate the orbital interaction contribution: `0` for the mid-point rule, `1` for Simpson's rule, and `2` for Boole's rule.
* - `BSSE`
  - `True`
  - Enables BSSE correction by evaluating the fragments in the complete adduct basis using ghost atoms.
* - `NOCVPrint`
  - `5`
  - Number of NOCV deformation-density contributions to be saved.
:::