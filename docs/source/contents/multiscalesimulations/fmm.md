(sec:multiscalesimulations.fmm)=
# Fast Multipole Method
```{index} Fast Multipole Method, FMM
```

The Fast Multipole Method (FMM) algorithm was proposed in the 1980s {cite}`Greengard1987` to reduce the computation time for two-centre interactions in large systems by moving from a quadratic relationship, O($N^2$), to a quasi-linear relationship, O($N\log(N)$), between computation time and the number $N$ of particles (atoms, point charges, etc.). This algorithm is particularly useful for long-range interactions that are difficult to ignore, such as the Coulomb interaction ($1/r$), which is fundamental to any system but otherwise grows quadratically with the number of centers.

The FMM is used in ORCA to accelerate QMMM calculations in the scope of electrostatic embedding: FMM-QMMM (cf. {ref}`sec:multiscalesimulations.qmmm-embedding`).

(sec:multiscalesimulations.fmm.octree)=
## Octree Hierarchy

There exists a lot of detailed and pedagogical literature on the subject (we recommend, for instance, {cite}`Anisimov2019` and {cite}`Helgaker2013`). In the following, we will only describe the main parameters.

The idea of the algorithm is to divide space to handle short- and long-range interactions differently. The latter will be approximated (cf. {ref}`sec:multiscalesimulations.fmm`). To do so, the whole system is placed in a cubic box which is iteratively divided into 8 child boxes (forming levels $\text{L}=0 \rightarrow \text{L}=\text{L}_{\text{max}}$), thereby forming a structure called an Octree (see Fig. {numref}`fig:multiscalesimulations.fmm.octree.division`).

(fig:multiscalesimulations.fmm.octree.division)=
```{figure} ../../images/FMM_treeBoxes.*
Division of the system into boxes, schematic representation in 2D.
```

At the deepest level, $\text{L}=\text{L}_{\text{max}}$, for every box we can define a layer of nearest-neighbour boxes (NN), which will be responsible for the Near-Field (NF, *i.e.* short-range). The electrostatic potential due to the rest of the boxes is defined as the Far-Field (FF, *i.e.* long-range).

$$\begin{aligned}
\forall B \;\; ,\;\; \textbf{V}_B = \textbf{V}_B^{\textbf{NF}} + \textbf{V}_B^{\textbf{FF}}
\end{aligned}$$ (eqn:multiscalesimulations.fmm.octree.boxpotential)

As visible in Fig. {numref}`fig:multiscalesimulations.fmm.octree.division`, one can divide the FF area between a Local Far Field (LFF, green) area and a Remote Far Field area (RFF, grey), so that a recursive scheme between levels appears:

$$\begin{aligned}
\forall B \;\; \textbf{V}_B^{\textbf{FF}} &= \textbf{V}_B^{{\textbf{LFF}}} + \textbf{V}_B^{\textbf{RFF}} \\
&= \textbf{V}_B^{{\textbf{LFF}}} + \textbf{W}_{\mathrm{Parent}(B)\rightarrow B}^{T} \textbf{V}_{\mathrm{Parent}(B)}^{\textbf{FF}}
\end{aligned}$$ (eqn:multiscalesimulations.fmm.octree.ffrecursion)

The LFF boxes are the boxes in the NF of the parent but not in the NF of the children, which represents a maximum of 189 boxes. The RFF potential is due to boxes which actually represent the FF area of the parent box of $B$. This means that one needs to calculate only the LFF term at every level; the rest of the potential will be inherited from the parent box.

The number of levels, $\text{L}_{\text{max}}$, can be set up directly in the input via `FMMQMMM_Levels`, or it will be deduced from the provided box dimension via `FMMQMMM_BoxDimInp`, which is the dimension of the box at $\text{L}_{\text{max}}$. The second option (default) is recommended, with a box dimension around 9.0 Bohr (`FMMQMMM_BoxDimInp 9.0`). If `FMMQMMM_DoBoxDimOpt` is set to `true` (default), the box dimension will be reduced as much as possible while keeping the same value of $\text{L}_{\text{max}}$, to ensure the algorithm works optimally with respect to both accuracy and efficiency.

```orca
%method
  DoFMMQMMM            true  # turn on the use of the FMM
  FMMQMMM_BoxDimInp     9.0  # upper boundary to set up the dimension (in Bohr)
  FMMQMMM_DoBoxDimOpt  true  # optimize the box dimension
end
```

The higher $\text{L}_{\text{max}}$, the larger the number of boxes: at $\text{L}=2$ one has only 64 boxes, but for $\text{L}=6$ the code generates more than 200,000 boxes ($8^6$). For $\text{L}_{\text{max}} \geq 7$, more than 2 million boxes are generated. This can start leading to memory issues, so the user should ensure that enough memory is available (cf. {ref}`sec:essentials.memory`).

<!---
If a system is particularly dense, the dimension of the box at $\text{L}_{\text{max}}$ can be divided by 2 in order to make the method more efficient. Similarly, for a system with a sparse distribution of particles, the input dimension of the box at $\text{L}_{\text{max}}$ can be set to 18.0 Bohr.
-->

(sec:multiscalesimulations.fmm.ff)=
(sec:multiscalesimulations.fmm.farfield)=
## Approximation of the Far Field Interactions

In a space of origin O(0,0,0), let P ($\textbf{r}_P$) be the center of a charge distribution (e.g. a Gaussian overlap or a distribution of point charges). Let us consider a point A in the vicinity of P, such that A = (q$_A$; $\textbf{r}_A$), with q$_A$ the charge of a point charge, or q$_A = -1$ if we consider a Gaussian overlap. In that case, the charge would indeed be that of the electron situated at a position $\textbf{r}_{AP} = \textbf{r}_A - \textbf{r}_P$ from the center of the Gaussian overlap. Similarly, let Q ($\textbf{r}_Q$) be the center of a charge distribution and B a point in the vicinity of Q, such that B = (q$_B$; $\textbf{r}_B$). We note $\textbf{r}_{QP} = \textbf{r}_Q - \textbf{r}_P$.

The Coulomb interaction between A and B can be expressed as:

$$\begin{aligned}
U_{AB} = f\Big( \frac{1}{|\textbf{r}_A-\textbf{r}_B|} \Big)
\end{aligned}$$ (eqn:multiscalesimulations.fmm.farfield.coulombinteraction)

The name of the algorithm comes from the way the FF interactions are evaluated. It is done through a multipole expansion of the $\frac{1}{|\textbf{r}_A-\textbf{r}_B|}$ term, leading to the following expression:

$$\begin{aligned}
\frac{1}{|\textbf{r}_A-\textbf{r}_B|} = \sum_{l=0}^{\infty} \sum^{l}_{m=-l} \sum_{j=0}^{\infty} \sum^{j}_{k=-j} (-1)^j R_{l,m}(\textbf{r}_{AP}) I_{l+j,m+k}(\textbf{r}_{QP}) R_{j,k}(\textbf{r}_{BQ})
\end{aligned}$$ (eqn:multiscalesimulations.fmm.farfield.multipoleexpansion)

This series converges only for well-separated centers; that is why an NF layer is required. $R_{l,m}$ and $I_{l,m}$ are regular and irregular solid scaled harmonics {cite}`Perez1996`:

$$\begin{aligned}
R_{l,m}(\textbf{r}) &= \frac{1}{\sqrt{(l-m)!(l+m)!}} \textbf{r}^{l} \sqrt{\frac{4\pi}{2l+1}} Y_{l,m}(\textbf{r}) \\
I_{l,m}(\textbf{r}) &= \sqrt{(l-m)!(l+m)!} \frac{1}{\textbf{r}^{l+1}} \sqrt{\frac{4\pi}{2l+1}} Y_{l,m}(\textbf{r})
\end{aligned}$$ (eqn:multiscalesimulations.fmm.farfield.scaledharmonics)

$Y_{l,m}$ are spherical harmonics of degree $l$ and order $m$. For details on the derivation of this equation, see {cite}`Anisimov2019`.

We can now introduce the multipole expansion, centered in P ($\textbf{r}_P$), of a charge distribution $\textbf{Q}(\textbf{r},P)$ as:

$$\begin{aligned}
\textbf{Q}(\textbf{r},P) = f\Big(\sum_{l=0}^{\infty} \sum^{l}_{m=-l} R_{l,m}(\textbf{r}-\textbf{r}_P) \Big)
\end{aligned}$$ (eqn:multiscalesimulations.fmm.farfield.multipoledefinition)

In practice:

$$\begin{aligned}
\textbf{Q}(\textbf{r},P) \approx f\Big(\sum_{l=0}^{{MAM}} \sum^{l}_{m=-l} R_{l,m}(\textbf{r}-\textbf{r}_P) \Big)
\end{aligned}$$ (eqn:multiscalesimulations.fmm.farfield.truncatedmultipole)

$\textbf{Q}$ is a vector, with elements $Q_{l,m}$ defined by the pair of values ($l$,$m$). In the case of a point charge A (q$_A$,$\textbf{r}$) we have:

$$\begin{aligned}
Q_{l,m}^{A}(\textbf{r},P) = q_A \times R_{l,m}(\textbf{r}-\textbf{r}_P)
\end{aligned}$$ (eqn:multiscalesimulations.fmm.farfield.pointcharge)

while for a Gaussian overlap distribution $\braket{\mu|\nu}$ it becomes:

$$\begin{aligned}
Q_{l,m}^{\mu\nu}(\textbf{r},P) &= \bra{\mu}R_{l,m}(\textbf{r}-\textbf{r}_P)\ket{\nu} \\
&= \int \mu(\textbf{r}') R_{l,m}(\textbf{r}-\textbf{r}_P) \nu(\textbf{r}') \, d\textbf{r}'
\end{aligned}$$ (eqn:multiscalesimulations.fmm.farfield.gaussianoverlap)

We can therefore approximate the electrostatic interaction between a Gaussian overlap $\braket{\mu|\nu}$ with center in $\textbf{r}_B$ and a point charge A (q$_A$,$\textbf{r}_A$) in the FF through the following expansion:

$$\begin{aligned}
\frac{\int q_A \, \mu(\textbf{r}) \nu(\textbf{r}) \, d\textbf{r}}{|\textbf{r}_A-\textbf{r}_B|} \approx \textbf{Q}^{\mu\nu}(\textbf{r}_B,P') \, \textbf{I}(\textbf{r}_{PP'}) \, \textbf{Q}^{A}(\textbf{r}_A,P)
\end{aligned}$$ (eqn:multiscalesimulations.fmm.farfield.interactionapprox)

with $P$ and $P'$ the respective centers of the multipole expansions, and $\textbf{I}$ the interaction matrix.

The truncation parameter of the expansion, MAM, is the maximum angular momentum of the underlying solid scaled harmonics. In our setup, it is the same value for the expansion of the point charges in the embedding and for the Gaussian overlaps in the QM part. It can be set through the keyword `FMMQMMM_MAM`. We recommend `FMMQMMM_MAM = 20` to ensure good accuracy, on the order of 0.0001 Ha. With a lower value of `MAM = 15`, one can usually expect mHa precision (0.63 kcal mol$^{-1}$). However, it is system dependent, so we recommend starting with `MAM = 20` and then checking how the results behave if it is decreased to 15. The available values for MAM are in the range 1-25.

```orca
%method
  DoFMMQMMM             true  # turn on the use of the FMM
  FMMQMMM_MAM             20  # default maximum angular momentum
end
```

(sec:multiscalesimulations.fmm.vfmm)=
## "Very" Fast Multipole Method (VFMM)
```{index} Very Fast Multipole Method, VFMM
```

Due to the recursive scheme between levels, the FF felt at the center of a box is built by calculating interactions with the LFF boxes only at every level. The evaluation of $V^{\mathrm{LFF}}$ becomes the bottleneck of the algorithm. To accelerate it, an option has been implemented in which different MAM truncation parameters are used for all boxes in the LFF area. This option, `FMMQMMM_DoVFMM`, is turned on by default, but should be switched off whenever MAM is smaller than 15, because that would impact accuracy too much without improving efficiency by much.

```orca
%method
  DoFMMQMMM             true  # turn on the use of the FMM
  FMMQMMM_DoVFMM        true  # use the Very Fast Multipole Method
end
```

(sec:multiscalesimulations.fmm.reco)=
## Recommended Input

Whenever there is an electrostatic embedding, for systems containing more than 10,000 point charges (ECM) or MM atoms (QMMM), it is recommended to turn on the FMM in order to accelerate the calculation of the electrostatic potential. However, when using heavy parallelization with more than 24 processors, the impact of enabling the Fast Multipole Method may be negligible for small embedding sizes.

:::{caution}
`FMM-QMMM` does not replace the `QMMM` keyword.
:::

The two main quantities one can adjust are the truncation parameter of the expansion, MAM, and the box dimension at the deepest level ($\text{L}_{\text{max}}$). Recommended/default parameters can be called directly in the keyword line using `FMM-QMMM`, or by setting the parameters accordingly in the `%method` block:

```orca
# keyword line
! FMM-QMMM

# or through the %method block

%method
  DoFMMQMMM            true  # turn on the use of the FMM
  UseFMMQMMM           true  # turn on the use of the FMM
  # parameters:
  FMMQMMM_DoVFMM       true  # use the Very Fast Multipole Method
  FMMQMMM_MAM            20  # maximum angular momentum
  FMMQMMM_Levels          0  # number of levels set to 0; will be set automatically
                            # by box dimension
  FMMQMMM_BoxDimInp     9.0  # upper boundary to set up the dimension (in Bohr)
  FMMQMMM_DoBoxDimOpt  true  # optimize the box dimension
end
```

The parameters used by the algorithm are printed in the output by default. We recommend checking them in your first calculations:

```orca
----------------------
SHARK INTEGRAL PACKAGE
----------------------

[...]

Use FMM for one center integrals with PCs

- - - - - - - FMM PARAMETERS- - - - - - - 
num PCs              75894
VFMM                  USED
MAM                   20
Input box dim        9.000
Refined box dim      5.197
Tree depth/levels      6
- - - - - - - - - - - - - - - - - - - - - 
```

This can be turned off by modifying the corresponding printing option.

```orca
%method
  FMMQMMM_Printing 1  # remove FMM PARAMETERS printing; default value is 2
end
```

(sec:multiscalesimulations.fmm.example)=
## Examples

Call the recommended FMM parameters through the keyword line:

```orca
! QMMM wB97X-D3BJ RIJCOSX FMM-QMMM

%qmmm
  ORCAFFFilename "file.prms"
  Embedding Electrostatic
  ChargeAlteration CS
  QMAtoms {2016:2026} end
end

*pdbfile 0 1 file.pdb
```

Change MAM from 20 (the value used by the keyword line) to 15, and use 5 levels:

```orca
! QMMM wB97X-D3BJ RIJCOSX

%method
  DoFMMQMMM             true  # turn on the use of the FMM
  UseFMMQMMM            true  # turn on the use of the FMM
  # parameters:
  FMMQMMM_DoVFMM        true  # use the Very Fast Multipole Method
  FMMQMMM_MAM             15  # maximum angular momentum
  FMMQMMM_Levels           5  # number of levels
end

%qmmm
  ORCAFFFilename "file.prms"
  Embedding Electrostatic
  ChargeAlteration CS
  QMAtoms {2016:2026} end
end

*pdbfile 0 1 file.pdb
```

Specify the box dimension without optimizing it:

```orca
! QMMM wB97X-D3BJ RIJCOSX

%method
  DoFMMQMMM             true  # turn on the use of the FMM
  UseFMMQMMM            true  # turn on the use of the FMM
  # parameters:
  FMMQMMM_DoVFMM        true  # use the Very Fast Multipole Method
  FMMQMMM_MAM             15  # maximum angular momentum
  FMMQMMM_Levels           0  # number of levels
  FMMQMMM_BoxDimInp      9.0  # upper boundary to set up the dimension (in Bohr)
  FMMQMMM_DoBoxDimOpt   false # do not optimize the box dimension
end

%qmmm
  ORCAFFFilename "file.prms"
  Embedding Electrostatic
  ChargeAlteration CS
  QMAtoms {2016:2026} end
end

*pdbfile 0 1 file.pdb
```

Specify the box dimension and ask to optimize it:

```orca
! QMMM wB97X-D3BJ RIJCOSX

%method
  DoFMMQMMM             true  # turn on the use of the FMM
  UseFMMQMMM            true  # turn on the use of the FMM
  # parameters:
  FMMQMMM_DoVFMM        true  # use the Very Fast Multipole Method
  FMMQMMM_MAM             15  # maximum angular momentum
  FMMQMMM_Levels           0  # number of levels
  FMMQMMM_BoxDimInp      9.0  # upper boundary to set up the dimension (in Bohr)
  FMMQMMM_DoBoxDimOpt   true  # optimize the box dimension
end

%qmmm
  ORCAFFFilename "file.prms"
  Embedding Electrostatic
  ChargeAlteration CS
  QMAtoms {2016:2026} end
end

*pdbfile 0 1 file.pdb
```

(sec:multiscalesimulations.fmm.keywords)=
## Keywords

A collection of FMM-related simple input keywords is given in {numref}`tab:multiscalesimulations.fmm.keywords.simple`. The most important `%method` block options are summarized in {numref}`tab:multiscalesimulations.fmm.keywords.block`.

:::{tabularcolumns} \Y{0.26}\Y{0.74}
:::
(tab:multiscalesimulations.fmm.keywords.simple)=
:::{flat-table} Simple input keywords for the Fast Multipole Method.
:header-rows: 1
:class: footnotesize

* - Keyword
  - Description

* - `FMM-QMMM`
  - Activates the recommended FMM settings for electrostatic embedding calculations. This keyword does not replace `QMMM`.

:::

:::{tabularcolumns} \Y{0.30}\Y{0.20}\Y{0.50}
:::
(tab:multiscalesimulations.fmm.keywords.block)=
:::{flat-table} `%method` block input keywords for the Fast Multipole Method.
:header-rows: 1
:class: footnotesize

* - Keyword
  - Option
  - Description

* - `DoFMMQMMM`
  - `true`/`false`
  - Activates or deactivates the use of the FMM for electrostatic embedding calculations

* - `UseFMMQMMM`
  - `true`/`false`
  - Alternate switch to activate or deactivate the use of the FMM for electrostatic embedding calculations

* - `FMMQMMM_DoVFMM`
  - `true`/`false`
  - Activates the Very Fast Multipole Method (VFMM). Default is `true`; it should usually be turned off for `MAM < 15`

* - `FMMQMMM_MAM`
  - `<int>`
  - Maximum angular momentum used in the multipole expansion. Available values are 1-25; the recommended/default value is `20`

* - `FMMQMMM_Levels`
  - `<int>`
  - Number of octree levels. A value of `0` means that the number of levels will be determined automatically from the box dimension

* - `FMMQMMM_BoxDimInp`
  - `<real>`
  - Upper boundary used to determine the box dimension at the deepest level, in Bohr. A value around `9.0` is recommended

* - `FMMQMMM_DoBoxDimOpt`
  - `true`/`false`
  - Optimizes the box dimension while keeping the same value of $\text{L}_{\text{max}}$. Default is `true`

* - `FMMQMMM_Printing`
  - `1`
  - Removes the `FMM PARAMETERS` printing from the output

* -
  - `2`
  - Default printing level; prints the `FMM PARAMETERS` block in the output

:::