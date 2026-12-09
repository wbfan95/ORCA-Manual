```{index} Atomic Decomposition Methods; ADLD(D), Atomic Decomposition Methods; ADLD(D4);
```

(sec:spectroscopyproperties.adlddnl)=
# ADLD(D/NL): Atomic Decomposition of DFT-D/NL London Dispersion Energy

Starting from version 6.1, ORCA offers a method to quantify London dispersion (LD) energy with atomic resolution in conjunction with a wide range of electronic structure techniques, as described in {cite}`baldinelli2024unraveling` and {cite}`regni2025ADLD`. Special cases of this decomposition scheme are the atomic decomposition of the [DFT-D](sec:modelchemistries.dispersioncorrections) LD (e.g. ADLD(D4) for DFT-D4), available for D2, D3, and D4 and, since version 7, the atomic decomposition of [DFT-NL](sec:modelchemistries.dispersioncorrections.nl.theory) non-local LD. The original scheme for DLPNO-based LED methods is documented in the [ADLD(LED) section](sec:spectroscopyproperties.led.ad).

(sec:spectroscopyproperties.adlddnl.dftd)=
## ADLD(D): Atomic Decomposition of DFT-D London Dispersion Energy

(sec:spectroscopyproperties.adlddnl.dftd.theory)=
### Theory

The atomic LD energy for DFT-D is assessed by assigning half of the pairwise contribution to each atom of the pair and iterating over all atoms:

$$ E_{\text{disp}}^{\text{DFT-D}} (AB) = \sum_{A>B} \epsilon_{AB}^{\text{DFT-D}} = \frac{1}{2} \sum_{A} \sum_{B \neq A} \epsilon_{AB}^{\text{DFT-D}} = \sum_{A} \epsilon_{A}^{\text{DFT-D}} (AB)
$$ (eqn:spectroscopyproperties.adlddnl.dftd.theory.ab) 

If three-body effects are included in the calculation, the decomposition includes them as well:

$$ E_{\text{disp}}^{\text{DFT-D}} (ABC) = \sum_{A>B>C} \epsilon_{ABC}^{\text{DFT-D}} = \frac{1}{6} \sum_{A} \sum_{B \neq A \neq C} \sum_{C \neq A \neq B}\epsilon_{ABC}^{\text{DFT-D}} = \sum_{A} \epsilon_{A}^{\text{DFT-D}} (ABC)
$$ (eqn:spectroscopyproperties.adlddnl.dftd.theory.abc) 

(sec:spectroscopyproperties.adlddnl.dftd.basicusage)=
### Basic Usage

The atomic decomposition of LD energy is invoked using the `!ADLD` keyword in the simple input line.

```orca
! PBE D3 def2-TZVP ADLD
```

(sec:spectroscopyproperties.adlddnl.dftd.example)=
### Example

As an example, the atomic dispersion energies at the B3LYP-D4/def2-TZVP level of a water dimer can be analyzed using the following input file:

```orcainput
! B3LYP D4 def2-TZVP ADLD

# H2O dimer geometry optimized at the B3LYP-D4/def2-TZVP level.

* xyz 0 1
  O       0.00736774224494      0.01160693915772      0.01654049355157
  H       0.96923953706804      0.01163512314627     -0.00786387302697
  H      -0.23645852051665      0.94172445362186     -0.01797690491825
  O      -0.98965374142797     -1.29474095640989      2.41552530001642
  H      -0.69837507632022     -0.90508483715064      1.57804074703869
  H      -1.52582551183659     -2.04783550111168      2.15519678840530
*
```

The corresponding output file is reported below. The LD energy in atomic units is printed for each atom, along with the total dispersion. The output format remains consistent for the other -D corrections.

```orca
------------------------------------------------------------
      ADLD - Atomic Decomposition of London Dispersion      
------------------------------------------------------------

Atom   Type     Dispersion (a.u.)
---------------------------------
 1      O            -0.000523477  
 2      H            -0.000128807  
 3      H            -0.000128264  
 4      O            -0.000477971  
 5      H            -0.000163561  
 6      H            -0.000120093  

Total dispersion     -0.001542174
```

(sec:spectroscopyproperties.adlddnl.dftd.keywords)=
### Keywords

:::{tabularcolumns} \Y{0.35}\Y{0.65}
:::
(tab:spectroscopyproperties.adlddnl.dftd.keywords.simple)=
:::{flat-table} Simple input keywords for ADLD(D).
:header-rows: 1
:class: footnotesize

* - Keyword
  - Description

* - `ADLD`
  - Activates atomic decomposition of LD 
:::


```{index} Atomic Decomposition Methods; ADLD(NL);
```

(sec:spectroscopyproperties.adldnl.dftnl)=
## ADLD(NL): Atomic Decomposition of DFT-NL London Dispersion Energy

(sec:spectroscopyproperties.adldnl.dftnl.theory)=
### Theory

VV10 correlation energy $E_c^{\mathrm{VV10}}$ consist of a non-local contribution $E_c^{\mathrm{NL}}$ plus a constant term $\beta N$:

$$
E_c^{\mathrm{VV10}} = E_c^{\mathrm{NL}} + \beta N
$$ (eqn:spectroscopyproperties.adlddnl.dftnl.theory.vv10) 

The non-local term accounts for long-range dispersion interactions, whereas the constant $\beta N$ ensures that $E_c^{\mathrm{VV10}}$ vanishes in the uniform electron gas limit. This prevents double counting of the correlation energy already described by the functional to which the correction is coupled. In ADLD(NL), only the double integral $E_c^{\mathrm{NL}}$ is decomposed. Evaluating this term on the Becke-partitioned atomic grid gives:

$$
E_c^{\mathrm{NL}} = \frac{1}{2} \sum_{A} \sum_{i \in A} \sum_{B} \sum_{j \in B} \epsilon_{ij}^{AB},
\qquad
\epsilon_{ij}^{AB} = w_{Ai}\, n(r_{Ai})\, w_{Bj}\, n(r_{Bj})\, \phi(r_{Ai}, r_{Bj})
$$ (eqn:spectroscopyproperties.adlddnl.dftnl.theory.becke) 

where $w_{Ai}$ are the quadrature weights and the grid points $r_{Ai} = R_A + r_i$ are generated from the one-center grid $r_i$ centered at nucleus $A$.

In analogy to [ADLD(D)](sec:spectroscopyproperties.adlddnl.dftd), each pairwise term $\epsilon_{ij}^{AB}$ is distributed equally between the two interacting centers, so that the contribution of atom $A$ reads:

$$
E_{c,A}^{\mathrm{NL}} = \frac{1}{2} \sum_{i \in A} \sum_{B} \sum_{j \in B} \epsilon_{ij}^{AB},
\qquad
\sum_{A} E_{c,A}^{\mathrm{NL}} = E_c^{\mathrm{NL}}
$$ (eqn:spectroscopyproperties.adlddnl.dftnl.theory.decomp) 

The decomposition is applicable to both the post-SCF (NL) and the self-consistent (SCNL) evaluation of the non-local term. 

:::{admonition} General Advice
The partitioning is very sensitive to the atomic grid, so if a higher accuracy is required, the number of radial points can be increased with the keyword `VdWIntAcc` in `%method` section. You can find more information in {numref}`sec:essentials.numericalintegration.gridothers.nonlocal`. 
:::

(sec:spectroscopyproperties.adlddnl.dftnl.basicusage)=
### Basic Usage

The atomic decomposition of non-local LD energy is invoked using the `!ADLD` keyword in the simple input line.

```orca
! B3LYP NL def2-TZVP ADLD
```

(sec:spectroscopyproperties.adlddnl.dftnl.example)=
### Example

As an example, the atomic dispersion energies at the B3LYP-NL/def2-TZVP level of a water dimer can be analyzed using the following input file:

```orcainput
! B3LYP NL def2-TZVP ADLD

# H2O dimer

* xyz 0 1
  O       0.00736774224494      0.01160693915772      0.01654049355157
  H       0.96923953706804      0.01163512314627     -0.00786387302697
  H      -0.23645852051665      0.94172445362186     -0.01797690491825
  O      -0.98965374142797     -1.29474095640989      2.41552530001642
  H      -0.69837507632022     -0.90508483715064      1.57804074703869
  H      -1.52582551183659     -2.04783550111168      2.15519678840530
*
```

The corresponding output file is reported below. The LD energy in atomic units is printed for each atom, along with the total sum.

```orca
------------------------------------------------------------
      ADLD - Atomic Decomposition of London Dispersion
------------------------------------------------------------

Atom   Type     Dispersion (a.u.)
---------------------------------
 1      O            -0.006872107
 2      H            -0.001730968
 3      H            -0.001698711
 4      O            -0.006913180
 5      H            -0.002298695
 6      H            -0.001728019

Total dispersion     -0.021241680
```

(sec:spectroscopyproperties.adlddnl.dftnl.keywords)=
### Keywords

:::{tabularcolumns} \Y{0.35}\Y{0.65}
:::
(tab:spectroscopyproperties.adlddnl.dftnl.keywords.simple)=
:::{flat-table} Simple input keywords for ADLD(NL).
:header-rows: 1
:class: footnotesize

* - Keyword
  - Description

* - `ADLD`
  - Activates atomic decomposition of LD 
:::