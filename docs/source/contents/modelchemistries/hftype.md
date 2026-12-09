(sec:modelchemistries.hftype)=
```{index} HFTyp
```
# Wavefunction Types: RHF/RKS, UHF/UKS, ROHF/ROKS, and More

The basic variable that controls the type of wavefunction to be computed is the variable `HFTyp` in the `%scf` block. If nothing is specified for `HFTyp`, the program will check the multiplicity given in the input: for closed-shell molecules with multiplicity 1, RHF/RKS is assumed; for open-shell molecules with multiplicity larger than 1, UHF/UKS is invoked. `RHF` will lead to a spin-restricted closed-shell type computation {cite}`szabo1989modern`, whereas `UHF` does a spin-unrestricted calculation.

For DFT calculations, `RKS`, `UKS`, and `ROKS` can be used as synonyms for `RHF`, `UHF`, and `ROHF`. The restricted open-shell DFT method (`ROKS`) is only operative for high-spin states that have $n$ unpaired electrons and $S=n/2$. `UKS` wavefunctions will not be spin-purified.

```orca
%scf
  HFTyp RHF     # closed-shell (RKS for DFT)
        UHF     # unrestricted open-shell (UKS for DFT)
        ROHF    # restricted open-shell (ROKS for DFT)
        CASSCF  # complete active space SCF
end
```

In certain cases you may want to run open-shell systems with RHF/RKS to get a "half-electron" type wavefunction {cite}`dewar1968am`. The total energy is not corrected. Sometimes these half-electron computations lead to acceptable convergence, and the resulting orbitals may be used as input for ROHF, UHF, or MRCI calculations. Special attention should be taken for transition-metal complexes where the RHF/RKS orbitals are quite different from ROHF or UHF orbitals, so that it is not recommended to over-interpret the wavefunctions from such calculations. The calculation is set up in the following way:

```orca
%method
  AllowRHF  true
end
# or simply: ! AllowRHF
```

(sec:modelchemistries.hftype.rohf)=
## ROHF Options

For ROHF calculations {cite}`mcweeny1974mol,brobowicz1977methods,carbo1978general,binkley1974mol,edwards1987theor,muller1994chem,kollmar1996chem,kollmar1997int,bofill1998comp` the program will try to figure out what type of open-shell situation is present on the basis of the initial-guess orbitals and their energies. Most "simple" cases are well recognized, but sometimes a little help from the user is needed.

The simplest ROHF case is the `HighSpin` case, where all unpaired electrons in the open shell are ferromagnetically coupled (parallel to each other), resulting in the highest multiplicity possible. The user can request this case as follows:

```orca
%scf
  HFTyp       ROHF
  ROHF_Case   HighSpin
  ROHF_NEl[1] 4         # number of electrons in the open shell
end
```

The ROHF code also has a very powerful feature that goes back to insights of Mike Zerner {cite}`stavrev1997int,zerner1989int`. It can average over either *all* states of a given configuration (`CAHF`) or *all states of a given spin* for a given configuration (`SAHF`). Especially, the `SAHF` feature gives you easy access to most degenerate high-symmetry situations, and the orbitals resulting from such calculations will be very convenient as input for CI calculations.

```orca
%scf
  HFTyp         ROHF
  ROHF_Case     CAHF  # configuration-averaged HF
                SAHF  # spin-averaged HF
  ROHF_NumOp    3     # number of operators (3, 2, or 1)
  ROHF_NOrb[1]  2,1   # number of orbitals in each open shell
  ROHF_NEl[1]   1,1   # number of electrons in each open shell
end
```

The hypothetical example below could represent an excited state of an octahedral d$^{3}$ transition-metal complex. In this case there are five open-shell orbitals. The first three open-shell orbitals contain two electrons and the last two one electron. The input for a SAHF calculation is identical; just replace `CAHF` with `SAHF`.

```orca
%scf
  HFTyp         ROHF
  ROHF_Case     CAHF  # configuration-averaged HF
  ROHF_NumOp    3     # 3 operators in this case: closed, open1, open2
  ROHF_NOrb[1]  3,2   # 3 orbitals in first open shell, 2 in the second
  ROHF_NEl[1]   2,1   # 2 electrons in first open shell, 1 in the second
end
```

Another feature of the ROHF code is the ability to converge the SCF to a given Configuration State Function (`CSF-ROHF`) {cite}`gouveia2024JPCA`. In this way one can approach results from MCSCF calculations. This can be requested in two ways.

The user can give a specific coupling situation.

```orca
%scf
  HFTyp     ROHF
  ROHF_Case User_CSF        # user-defined CSF
  ROHF_Ref  {1 1 -1 -1} end # CSF to be converged to a 2-open-shell antiferromagnetically coupled state
end
```

Or the user can give how many orbitals there are per shell, where each open shell will couple with antiparallel spin with the previous one.

```orca
%scf
  HFTyp       ROHF
  ROHF_Case   AF_CSF  # user-defined CSF
  ROHF_AFOrbs 2,2   # coupling situation
end
```

As an example, one can think of an Fe(III) dimer, where each center is locally high spin, but they couple antiferromagnetically to each other. In order to get the ROHF solution for this system, first one needs a set of initial-guess orbitals. The guess orbitals can be obtained either from the QROs of a UHF calculation, a high-spin ROHF calculation, or even a SAHF or CAHF calculation. Independently of the method used, the orbitals need to be localized and ordered in a way that the set of 3d orbitals of each iron are grouped together in sequence. From this, one can run a CSF-ROHF calculation for the antiferromagnetic CSF as shown below:

```orca
%scf
  HFTyp     ROHF
  ROHF_Case User_CSF                        # user-defined CSF
  ROHF_Ref  {1 1 1 1 1 -1 -1 -1 -1 -1} end  # 2 open shells coupling antiparallel
end

or

%scf
  HFTyp       ROHF
  ROHF_Case   AF_CSF  # user-defined CSF
  ROHF_AFOrbs 5,5     # 2 open shells coupling antiparallel
end
```

The CSF-ROHF procedure can recognize doubly occupied and virtual orbitals in the definition of the CSF when the `User_CSF` case is invoked. When detected, these orbitals will be rotated out of the open shell defined in the ROHF method, and the calculation will run normally:

```orca
%scf
  HFTyp     ROHF
  ROHF_Case User_CSF                  # user-defined CSF
  ROHF_Ref  {1 1 2 1 -1 -1 0 -1} end  # the DOMO will be rotated to
                                      # the closed shell and the VMO
                                      # will be rotated to the virtual space
end
```

The user can also directly input the ROHF variables by means of the `ROHFOp Case User` keyword. For example, for the high-spin case with three electrons in three orbitals, it gives two operators with vector-coupling coefficients $a=1$ and $b=2$ (Zerner convention).

```orca
%scf
  HFTyp     ROHF
  ROHFOp    
    Case    User      # manual input of ROHF variables
    Nop     2         # number of operators
    Norb[1] 3         # number of open-shell orbitals
    Nel[1]  3         # number of open-shell electrons
    A[1,1]  1         # Coulomb vector in the open shell
    B[1,1]  2         # exchange vector in the open shell
  end
end
```

One awkward feature of the ROHF theory is that the Fock operator is somewhat arbitrarily defined. Different choices lead to the same wavefunction, but have different convergence properties that may vary from system to system. ORCA thus lets the user choose the desired variant. Playing around with these choices may turn a divergent or slowly converging ROHF calculation into a successful calculation.

The `ROHF_Restrict` feature is another option that may be useful. If you suspect that the ROHF calculation does not converge because an open-shell and a closed-shell orbital are flipping back and forth, you can try to avoid this behavior by choosing `ROHF_Restrict true`. Of course there is no guarantee that it will work, and no guarantee that the system stays in the desired state. However, it decreases the chances of large, uncontrolled steps.

```orca
%scf
  ROHF_Mode 0 # construct F according to Pulay (default)
            1 # construct F as in the GAMESS program
            2 # construct F according to Kollmar

  ROHF_Restrict false # restrict orbital interchanges and off-diagonal elements
                      # (default = false)

  # a complete list of ROHF variables
  ROHFOp
    Case      User  # manual input of ROHF variables
    NOp       2     # number of operators
    NOrb[1]   3     # number of open-shell orbitals
    NEl[1]    3     # number of open-shell electrons
    A[1,1]    1     # Coulomb vector in the open shell
    B[1,1]    2     # exchange vector in the open shell
    Mode      2     # use the Kollmar operator
    Restrict  false # do not restrict
  end
end
```

(sec:modelchemistries.hftype.uhfno)=
```{index} UHF Natural Orbitals
```
## UHF Natural Orbitals

The program can produce the UHF natural orbitals (UNOs). With these, the open-shell wavefunction can be pictured conveniently. The syntax is simple:

```orca
%scf
  UHFNO true
end
# or simply: ! UNO
```

There are various printing options for UNOs described in the output section {ref}`sec:spectroscopyproperties.pop`. The UNOs can also be plotted as described in the plots section {ref}`sec:utilities.plots`. In general the program stores a file `BaseName.uno`, where `BaseName` is by default the name of your input file with `.inp` stripped off. Accordingly, the GBW file is named `BaseName.gbw`. The `.uno` file is a normal GBW file that contains the geometry, basis set, and the UNO orbitals. It could be used, for example, to start a ROHF calculation.

(sec:modelchemistries.hftype.unoucoqro)=
```{index} UNO, UCO, QRO
```
## UNO, UCO, and QRO Input

For calculations on open-shell systems we recommend using the keywords `! UNO` and `! UCO` in the input line. This will generate quasi-restricted molecular orbitals (`QRO`), unrestricted natural spin orbitals (`UNSO`), unrestricted natural orbitals (`UNO`), and unrestricted corresponding orbitals (`UCO`). Moreover, it will print the UCO overlaps in the output, which can provide very clear information about the spin coupling in the system. Below, an example of the input and a section of the output is provided.

```orca
! B3LYP def2-SVP UNO UCO TightSCF
```

The UCO-overlap section in the output will look like:

```orca
***UHF Corresponding Orbitals were saved in MyJob.uco***

----------------------
Orbital    Overlap(*)
----------------------
.
.
.
96:       0.99968
97:       0.99955
98:       0.99947
99:       0.99910
100:      0.99873
101:      0.99563
102:      0.74329
103:      0.00000
```

The overlap that corresponds to a value usually less than 0.85 denotes a spin-coupled pair, whereas values close to 1.00 and 0.00 refer to the doubly occupied and singly occupied orbitals, respectively.

(sec:modelchemistries.hftype.keywords)=
## Keywords

:::{tabularcolumns} \Y{0.28}\Y{0.72}
:::
(tab:modelchemistries.hftype.keywords.simple)=
:::{flat-table} Simple input keywords relevant to wavefunction-type control.
:header-rows: 1
:class: footnotesize

* - Keyword
  - Description

* - `AllowRHF`
  - Allow RHF/RKS calculations for open-shell systems

* - `UNO`
  - Generate UHF natural orbitals

* - `UCO`
  - Generate unrestricted corresponding orbitals and related open-shell analysis files

:::

:::{tabularcolumns} \Y{0.18}\Y{0.20}\Y{0.18}\Y{0.44}
:::
(tab:modelchemistries.hftype.keywords.block)=
:::{flat-table} `%scf` block keywords relevant to wavefunction-type selection and analysis.
:header-rows: 1
:class: footnotesize

* - Keyword
  - Option
  - Suboption
  - Description

* - `HFTyp`
  - `RHF`
  -
  - Select restricted wavefunction type

* -
  - `UHF`
  -
  - Select unrestricted wavefunction type

* -
  - `ROHF`
  -
  - Select restricted open-shell wavefunction type

* -
  - `CASSCF`
  -
  - Select CASSCF wavefunction type

* - `UHFNO`
  - `true`
  -
  - Generate UHF natural orbitals

* - `ROHF_Case`
  - `HighSpin`
  -
  - Select the high-spin ROHF treatment

* -
  - `CAHF`
  -
  - Select the configuration-averaged HF treatment

* -
  - `SAHF`
  -
  - Select the spin-averaged HF treatment

* -
  - `User_CSF`
  -
  - Select the user-defined CSF-ROHF treatment

* -
  - `AF_CSF`
  -
  - Select the antiferromagnetically coupled CSF-ROHF treatment

* - `ROHF_NEl[1]`
  - `4`
  -
  - Number of electrons in the open shell in the `HighSpin` example

* -
  - `1,1`
  -
  - Number of electrons in each open shell in the CAHF/SAHF example

* -
  - `2,1`
  -
  - Number of electrons in each open shell in the octahedral d$^{3}$ example

* - `ROHF_NumOp`
  - `3`
  -
  - Number of ROHF operators in the CAHF/SAHF examples

* - `ROHF_NOrb[1]`
  - `2,1`
  -
  - Number of orbitals in each open shell in the CAHF/SAHF example

* -
  - `3,2`
  -
  - Number of orbitals in each open shell in the octahedral d$^{3}$ example

* - `ROHF_Ref`
  - `{1 1 -1 -1} end`
  -
  - User-specified CSF reference for a 2-open-shell antiferromagnetically coupled state

* -
  - `{1 1 1 1 1 -1 -1 -1 -1 -1} end`
  -
  - User-specified CSF reference for two 5-orbital open shells coupled antiparallel

* -
  - `{1 1 2 1 -1 -1 0 -1} end`
  -
  - User-specified CSF reference with DOMO and VMO recognition

* - `ROHF_AFOrbs`
  - `2,2`
  -
  - Antiparallel-coupled shell partitioning example

* -
  - `5,5`
  -
  - Antiparallel-coupled shell partitioning for two 5-orbital open shells

* - `ROHF_Mode`
  - `0`
  -
  - Construct the Fock operator according to Pulay (default)

* -
  - `1`
  -
  - Construct the Fock operator as in the GAMESS program

* -
  - `2`
  -
  - Construct the Fock operator according to Kollmar

* - `ROHF_Restrict`
  - `false`
  -
  - Restrict orbital interchanges and off-diagonal elements; default is `false`

* -
  - `true`
  -
  - Enable restriction of orbital interchanges and off-diagonal elements

* - {cspan}`3` **ROHF Operator Settings - ROHFOp Subblock**

* - `ROHFOp` ... `end`
  -
  -
  - Open and close the ROHF operators subblock

* -
  - `Case`
  - `User`
  - Manually define ROHF operators and coupling parameters

* -
  - `NOp`
  - `2`
  - Number of operators in the manual `ROHFOp` example

* -
  - `NOrb[1]`
  - `3`
  - Number of open-shell orbitals in the manual `ROHFOp` example

* -
  - `NEl[1]`
  - `3`
  - Number of open-shell electrons in the manual `ROHFOp` example

* -
  - `A[1,1]`
  - `1`
  - Coulomb vector in the open shell in the manual `ROHFOp` example

* -
  - `B[1,1]`
  - `2`
  - Exchange vector in the open shell in the manual `ROHFOp` example

* -
  - `Mode`
  - `2`
  - Use the Kollmar operator in the manual `ROHFOp` example

* -
  - `Restrict`
  - `false`
  - Do not restrict in the manual `ROHFOp` example



:::