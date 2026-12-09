```{index} Resolution-of-the-Identity (RI)
```

(sec:essentials.ri)=
# Resolution-of-the-Identity (RI)

Resolution-of-the-identity (RI), also known as density fitting, provides an efficient and well-established way to accelerate Coulomb and exchange calculations.{cite}`whitten1973chem,baerends1973chem,dunlap1979chem,vanalsenoy1988comp,kendall1997theor,eichkorn1995chem,eichkorn1997theor` Different approximations are available for the Coulomb and Hartree-Fock exchange contributions (cf. [Hartree-Fock](sec:essentials.hartreefock) and [Hybrid DFT](sec:modelchemistries.dft.hybriddft)). The available choices include [RI-J](sec:essentials.ri.rij), [Split-RI-J](sec:essentials.ri.splitrij), [RIJONX](sec:essentials.ri.rijonx), [RI-JK](sec:essentials.ri.rijk), and [RIJCOSX](sec:essentials.ri.rijcosx).

:::{admonition} Some Notes on RI in ORCA
:class: note
* Any RI approximation requires the choice of a sufficiently large [auxiliary basis set](sec:essentials.basisset.aux).
* [Split-RI-J](sec:essentials.ri.splitrij) using the `def2/J` auxiliary basis is the default for [non-hybrid DFT](sec:modelchemistries.dft.gga).
* [RIJCOSX](sec:essentials.ri.rijcosx) using the `def2/J` auxiliary basis is the default for [hybrid DFT](sec:modelchemistries.dft.hybriddft).
* When [scalar relativistic Hamiltonians](../essentials/relativistic.md) are used with all-electron basis sets, then `SARC/J` can be chosen as a general-purpose [auxiliary basis set](../essentials/basisset.md). Other choices are documented in the [basis sets section](sec:essentials.basisset).
* The usage of RI is generally recommended as the introduced error is very small. The speedup further enables the usage of larger [basis sets](../essentials/basisset.md) for large systems which will improve the results significantly.
* The default usage of RI approximations can be disabled by the `!NoRI` keyword (not recommended!).
* If you do not want to depend on the RI approximation, a reasonable yet inconvenient approach is to converge a RI-J calculation and then take the resulting orbitals as initial guess for a calculation with exact Coulomb term. This should converge within a few cycles and the total execution time should still be lower than just converging the calculation directly with exact Coulomb treatment.
:::

```{index} RI-J
```
(sec:essentials.ri.rij)=
## RI-J

:::{Note}
This is the default for non-hybrid DFT! Can be turned off by using `!NoRI`.
:::

A very useful approximation that greatly speeds up DFT calculations unless the molecule gets very large is the so called "RI-approximation"

RI stands for "Resolution of the identity". In short, charge distributions arising from *products of basis functions* are approximated by a linear combination of *auxiliary basis functions*.

$$
\phi_{i} \left({ \vec{{r} }} \right)\phi_{j} \left({ \vec{{r} }}
\right)\approx \sum\limits_k { c_{k}^{ij} \eta_{k} (\mathrm{\mathbf{r} }) }
$$ (eqn:essentials.ri.rij.basisfunction)

There are a variety of different possibilities to determine the expansion coefficients $c_{k}^{ij}$. A while ago, Almlöf and coworkers {cite}`vahtras1993chem` have shown that for the approximation of electron repulsion integrals, the best choice is to minimize the *residual repulsion*.

:::{note}
The basic theory behind the RI method has been known for a long time and since at least the late sixties, methods similar to the RI approximation have been used --- mainly in the context of “approximate ab initio methods” such as LEDO, PDDO, and MADO, but also in density functional theory in the mid and late seventies by Baerends, Dunlap, and others {cite}`baerends1973chem, dunlap1979chem, vanalsenoy1988comp, whitten1973chem`
:::

Define:

$$
R_{ij} \equiv \phi_{i} \left({ \vec{{r} }} \right)\phi_{j} \left({\vec{{r} }} \right)-\sum\limits_k { c_{k}^{ij} \eta_{k} \left({ \vec{{r} }}
\right)}
$$ (eqn:essentials.ri.rij.rij)

and

$$
T_{ij} =\int{ \int{ R_{ij} \left({ \vec{{r} }} \right)\frac{1}{\left|{\vec{{r} }-{\vec{{r} }}'} \right|}R_{ij} \left({ \vec{{r} }}
\right)d^{3}rd^{3}{r}'} }
$$ (eqn:essentials.ri.rij.tij)

Determining the coefficients that minimize $T_{ij}$ leads to

$$
\mathrm{\mathbf{c} }^{ij} =\mathrm{\mathbf{V} }^{-1}\mathrm{\mathbf{t} }^{ij}
$$ (eqn:essentials.ri.rij.cij)

where:

$$
t_{k}^{ij} =\left\langle { \phi_{i} \phi_{j} \left|{ r_{12}^{-1} }
\right|\eta_{k} } \right\rangle
$$ (eqn:essentials.ri.rij.tk)

$$
V_{ij} =\left\langle { \eta_{i} \left|{ r_{12}^{-1} } \right|\eta_{j} }\right\rangle
$$ (eqn:essentials.ri.rij.vij)

Thus, an ordinary two-electron integral becomes

$$
\begin{aligned}
  \left\langle { \phi_{i} \phi_{j} \left|{ r_{12}^{-1} } \right|\phi_{k}
    \phi_{l} } \right\rangle &\approx \sum\limits_{p,q} { c_{p}^{ij} c_{q}^{kl} V_{pq} } \\
  &=\sum\limits_{p,q} {V_{pq} \sum\limits_r { \left({ \mathrm{\mathbf{V} }^{-1} } \right)_{pr} t_{r}^{ij} }
    \sum\limits_s { \left({ \mathrm{\mathbf{V} }^{-1} } \right)_{qs} t_{s}^{kl} } } \\
  &=\sum\limits_{r,s}
    {\left({ \mathrm{\mathbf{V} }^{-1} } \right)_{rs} t_{r}^{ij} t_{s}^{kl} }
\end{aligned}
$$ (eqn:essentials.ri.rij.twoelectronintegral)

and the total Coulomb energy becomes

$$
\begin{aligned}
  E_{J} &=\sum\limits_{i,j} { \sum\limits_{k,l} { P_{ij} P_{kl} \left\langle {\phi_{i} \phi_{j} \left|{ r_{12}^{-1} } \right|\phi_{k}
    \phi_{l} }\right\rangle} } \\
  &\approx \sum\limits_{i,j} { \sum\limits_{k,l} { P_{ij} P_{kl} \sum\limits_{r,s} { 
    \left({ \mathrm{\mathbf{V} }^{-1} } \right)_{rs} t_{r}^{ij} t_{s}^{kl} } } } \\
  &=\sum\limits_{r,s} { \left({ \mathrm{\mathbf{V} }^{-1} } \right)_{rs} }
    \underbrace{ \sum\limits_{i,j} { P_{ij} t_{r}^{ij} } }_{\mathrm{\mathbf{X} }_{r}}
    \underbrace{ \sum\limits_{k,l} { P_{kl} t_{s}^{kl} } }_{\mathrm{\mathbf{X} }_{s}}
\end{aligned}
$$ (eqn:essentials.ri.rij.coulombenergy) 

where $\mathrm{\mathbf{P} }$ is the total density matrix.

In a similar way, the Coulomb contribution to the Kohn-Sham matrix is calculated. There are substantial advantages from this approximation: the quantities to be stored are the matrix $\mathrm{\mathbf{V} }^{-1}$ --- which depends only on two indices --- and the three-index auxiliary integrals $t_{r}^{ij}$. This leads to a tremendous reduction of storage requirements compared to a four-index list of repulsion integrals. In addition, the two- and three-index electron repulsion integrals are easier to compute than the four-index integrals, leading to further reductions in processing time. Furthermore, the Coulomb energy and the Kohn-Sham matrix contributions can be quickly assembled by simple vector/matrix operations, leading to large time savings. This arises because each auxiliary basis function $\eta_{k} \left({ \vec{{r} }} \right)$ appears in the expansion of many charge distributions $\phi_{i} \left({\vec{{r} }} \right)\phi_{j} \left({ \vec{{r} }} \right)$. Unfortunately, a similar strategy is less easily applied (or, at least, with less benefit) to the Hartree-Fock exchange term. 

If the auxiliary basis set $\left\{\eta \right\}$ is large enough, the approximation is also highly accurate. Since any DFT procedure already has a certain, sometimes sizable, error from the noise in the numerical integration of the XC part, it might be argued that a similarly large error in the Coulomb part is perfectly acceptable without affecting the overall accuracy of the calculation much. Furthermore, the errors introduced by the RI method are usually much smaller than the errors in the calculation due to basis set incompleteness. It is therefore recommended to use the RI procedure for pure DFs. However, one should probably not directly mix absolute total energies obtained from RI and non-RI calculations as the error in the total energy accumulates and will rise with increased molecular size, while the errors in the relative energies will tend to cancel.

There are several choices for auxiliary basis sets described in the next section, which depend on the choice of the primary GTO basis set used to expand the molecular orbitals [^cholesky]. The RI procedure requires the inversion of the auxiliary basis metric $\mathbf{V}$, which is often the most expensive matrix operation in the calculation, due to the O(N$^{3}$) scaling and the large size of the auxiliary basis. However, in ORCA this is done via an efficient Cholesky decomposition, which is only performed once during the startup phase of a single point caclulation. Hence, this step is usually of no concern in practice.

In ORCA, the RI approximation is toggled by the input

```orca
%method
  RI  on   # do use the RI-J approximation
      off  # do not use the RI-J approximation
end
```

:::{Note}
If you use RI, you *must* specify an auxiliary basis set (in the `%basis` section or using the appropriate simple keyword) or use the `!AutoAux` simple keyword. 
:::

[^cholesky]: It probably should be noted that a slightly awkward step in the procedure is the inversion of the auxiliary integral matrix V, which can easily become very large. Matrix inversion is an $O(N^3)$ process such that for large molecules, this step takes some real time. However, in ORCA, this is only done once during the calculation, whereas other programs that constrain the fit to also exactly reproduce the number of electrons perform a similar process each iteration. A Cholesky decomposition is used instead of an explicit matrix inversion, avoiding an unnecessary bottleneck in the solution of the linear equation system.

```{index} Split-RI-J
```
(sec:essentials.ri.splitrij)=
## Split-RI-J

Split-RI-J is an improved implementation of the RI-J algorithm. It yields the same Coulomb energy as the standard RI-algorithm, but is significantly faster if the basis set contains many high angular momentum functions (d-, f-, g-functions). For small basis sets, there is virtually no difference between the two algorithms, except that Split-RI-J uses more memory than standard RI. However, calculations with ca. 2000 basis functions only need about an extra 13 MB for Split-RI-J, which is a trivial requirement on present-day hardware.

The Split-RI-J algorithm is invoked with the `!Split-RI-J` simple keyword.

:::{Note}
-   The Split-RI-J algorithm is the default if RI is turned on via `!RI`. If you do not want to use Split-RI-J, please also use the keyword `!NoSplit-RI-J`
:::


```{index} RIJONX
```
(sec:essentials.ri.rijonx)=
## RIJONX 

Alternatively, the RI method can be used for the Coulomb term and the standard treatment for the exchange term. This method is called RIJONX since the exchange term should tend towards
linear scaling for large molecules. RIJONX can be invoked via the `!RIJONX` keyword for Hartree-Fock and hybrid DFT calculations.

```orca
! HF RIJONX
```

The requirements for the auxiliary basis are the same as for the normal RI-J method.


```{index} RIJCOSX
```
(sec:essentials.ri.rijcosx)=
## RIJCOSX 

Frustrated by the large difference in execution times between pure and hybrid functionals, we have been motivated to study approximations to the Hartree-Fock exchange term. The method that we have finally come up with is called the "chain of spheres" COSX approximation and may be thought of as a variant of the pseudo-spectral philosophy. Essentially, in performing two electron integrals, the first integration is done numerically on a grid and the second (involving the Coulomb singularity) is done analytically. For algorithmic and theoretical details see Refs. {cite}`neese2009chemphys` and {cite}`Helmich-Paris2021a`. Upon combining this treatment with the [Split-RI-J](sec:essentials.ri.splitrij) method for the Coulomb term (thus, a Coulomb fitting basis is needed!), we have designed the RIJCOSX approximation that can be used to accelerate Hartree-Fock and hybrid DFT calculations. Note that this introduces another grid on top of the DFT integration grid which is usually significantly smaller.

:::{note}
RIJCOSX is the default for hybrid DFT (and can be turned off using `!NoCOSX`), but it is not enabled by default for Hartree-Fock calculations.
:::

In particular for large and accurate basis sets, the speedups obtained in this way are very large - we have observed up to a factor of sixty! The procedure is essentially linear scaling such that large and accurate calculations become possible with high efficiency. The RIJCOSX approximation is basically available throughout the program. The default errors are on the order of 0.05 $\pm$ 0.1 kcal mol$^{-1}$ or less in the total energies as well as in energy differences and can be made smaller with larger than the default grids or by running the final SCF cycle without this approximation. The impact on bond distances is a fraction of a pm, angles are better than a few tenth of a degree and soft dihedral angles are good to about 1 degree. To the limited extent to which it has been tested, vibrational frequencies are roughly good to 0.1 wavenumbers with the default settings.

The aim of this approximation is to efficiently compute the elements of exchange-type matrices as described in refs. {cite}`Helmich-Paris2021a, neese2009chemphys`:

$$
K_{\mu \nu } =\sum\limits_{\kappa \tau } { P_{\kappa \tau } } (\mu \kappa
\vert \nu \tau )
$$ (eqn:essentials.ri.rijcosx.kmunu)

where $\mathrm{\mathbf{P} }$ is some kind of density-type matrix (not necessarily symmetric) and the two-electron integrals are defined over the basis set $\{\varphi \}$ by:

$$
(\mu \kappa \vert \nu \tau )=\int{ \mu (\mathrm{\mathbf{r} }_{1} )\kappa (\mathrm{\mathbf{r} }_{1} )\nu (\mathrm{\mathbf{r} }_{2} )\tau (\mathrm{\mathbf{r} }_{2} )r_{12}^{-1} }
d\mathrm{\mathbf{r} }_{1} d\mathrm{\mathbf{r} }_{2}
$$ (eqn:essentials.ri.rijcosx.twoelectronintegrals)

The approximation pursued here can be written as follows:

$$K_{\mu \nu } \approx \sum\limits_g { X_{\mu g} } \sum\limits_\tau{A_{\upsilon \tau } (\mathrm{\mathbf{r} }_{g} ) } \sum\limits_\kappa{ P_{\kappa \tau
} X_{\kappa g} }
$$ (eqn:essentials.ri.rijcosx.kmunuapprox)

Here, the index $g$ refers to grid points $\mathrm{\mathbf{r} }_{g}$ and:

$$
X_{\kappa g} =w_{g}^{1/2} \kappa (\mathrm{\mathbf{r} }_{g} )
$$ (eqn:essentials.ri.rijcosx.xkappag)

$$
A_{\upsilon \tau } (\mathrm{\mathbf{r} }_{g} )=\int{ \frac{\nu (\mathrm{\mathbf{r} })\tau
(\mathrm{\mathbf{r} }) }{\vert \mathrm{\mathbf{r} }-\mathrm{\mathbf{r} }_{g} \vert }d\mathrm{\mathbf{r} }}
$$ (eqn:essentials.ri.rijcosx.aupsilontau)

where $w_{g}$ denotes the grid weights. Thus, the first integration is carried out numerically and the second one analytically. Note that this destroys the Hermitian character of the two-electron integrals.

Equation {eq}`eqn:essentials.ri.rijcosx.kmunuapprox` is perhaps best evaluated in three steps:

$$
F_{\tau g} =(\mathrm{\mathbf{PX} })_{\tau g}
$$ (eqn:essentials.ri.rijcosx.ftau)

$$
G_{\nu g} =\sum\limits_\tau{ A_{\nu \tau } (\mathrm{\mathbf{r} }_{g} )F_{\tau g} }
$$ (eqn:essentials.ri.rijcosx.gnu)

$$
K_{\mu \nu } =(\mathrm{\mathbf{XG} }^{+})_{\mu \nu }
$$ (eqn:essentials.ri.rijcosx.kmunueval)

As such, the equations are very similar to the pseudo-spectral method extensively developed and discussed by Friesner and co-workers since the mid 1980s and commercially available in the Jaguar quantum chemistry package. The main difference at this point is that instead of $X_{\kappa g}$ there appears a least-square fitting operator $Q_{\kappa g}$ in Friesner's formulation. Note that an analogue of the fitting procedure has also been implemented in ORCA and --- in contrast to Friesner's pseudo-spectral method --- does not need specially optimized grids. The basic idea is to remove the grid errors within the basis set by "fitting" the numerical overlap to the analytical one. Due to its nature, overlap fitting is supposed to work better with larger basis sets.


(sec:essentials.ri.rijcosx.basicusage)=
### Basic Usage

The RIJCOSX approximation can be invoked by the `!RIJCOSX` keyword:

```orca
! HF RIJCOSX 
```

By default, RIJCOSX will make use of the `def2/J` [auxiliary basis set](../essentials/basisset.md). Note that as the requirements for the SCF and correlation fitting bases are
quite different an [correlation auxiliary basis set](../essentials/basisset.md) has to be defined additionally. This is e.g. the case for [RI-MP2](../modelchemistries/MP2.md) or [double-hybrid DFT](sec:modelchemistries.dft.doublehybriddft).

```orca
! RI-MP2 def2-TZVPP def2/J def2-TZVPP/C RIJCOSX
```

:::{Note}
This is the default for hybrid DFT! The COSX part can be turned off by using the `!NoCOSX` keyword.
:::

```{index} COSX26
```
(sec:essentials.ri.rijcosx.cosx26)=
### COSX26: An Alternative COSX Implementation

The COSX exchange contribution can be evaluated with either the standard implementation or **COSX26**, an optimized implementation that is selected with the simple keyword `!COSX26`. Both implementations are based on the same semi-numerical exchange approximation described above: one integration is performed on the COSX grid, whereas the Coulomb-potential integrals are evaluated analytically. Combining either implementation with RI-J for the Coulomb term gives RIJCOSX. Thus, COSX26 does **not** define a different electronic-structure approximation or require a different auxiliary basis set.

COSX26 reorganizes the exchange integral generation, screening, and matrix contractions within the SHARK framework. In particular, the implementation is designed to exploit efficient, blocked matrix operations and to reduce unnecessary work in the construction of the exchange matrix. The same choice of COSX grids, numerical accuracy parameters, overlap fitting (S-fitting), and relevant integral-symmetry settings applies. A request for COSX26 does not change the availability of analytical derivatives or properties, which remains determined by the electronic-structure method and its supported features.

The implementation is **optional**, and the standard COSX implementation remains the default. It can be requested for a hybrid DFT calculation, for example, as follows:

```orcainput
! B3LYP def2-TZVPP def2/J RIJCOSX COSX26 TightSCF
* xyzfile 0 1 molecule.xyz
```

For Hartree-Fock calculations, where RIJCOSX is not selected by default, both `RIJCOSX` and `COSX26` should be specified:

```orcainput
! RHF def2-TZVPP def2/J RIJCOSX COSX26 TightSCF
* xyzfile 0 1 molecule.xyz
```

:::{note}
**Automatic use of the standard COSX implementation in selected steps.** Even when `!COSX26` is specified, the program deliberately bypasses COSX26 for the **analytical gradient**, **explicit Hessian**, and **geometric-perturbation right-hand-side (GeoPert RHS)** evaluations. Benchmarks showed the existing COSX implementation to be more efficient for these particular tasks. The program therefore uses the standard COSX code for those stages automatically, while COSX26 may still be used for other exchange evaluations in the same calculation. This is a performance choice, **not a restriction on the availability of gradients, Hessians, or response properties**.
:::

In many calculations COSX26 reduces the time required for exchange evaluation. The gain is not a fixed factor, however, and depends strongly on the size and contraction of the orbital basis, the molecular system, the machine architecture, and parallel execution. In particular, a speedup obtained on a single processor or for a moderate-size system should not be assumed to carry over unchanged to much larger systems or to many MPI processes. For demanding production calculations, it is useful to compare the two implementations for a representative input, using identical grids and convergence thresholds. Because both are numerical exchange algorithms, small differences in energies and derivatives associated with numerical details may occur; numerical accuracy should be assessed with the grid and fitting controls described in the following sections.

(sec:essentials.ri.rijcosx.gradient)=
### RIJCOSX Gradient

Given the exchange matrix, the exchange energy is given by (a sum over spin cases is left out here for simplicity):

$$
E_{\text{X} } =\frac{1}{2}\sum\limits_{\mu \nu } { P_{\mu \nu } K_{\mu \nu } (\mathrm{\mathbf{P} }) }
$$ (eqn:essentials.ri.rijcosx.gradient.ex)

An earlier approximation to the gradient of the COSX exchange energy considered only selected derivatives:

$$
\frac{\partial E_{X} }{\partial \lambda }\approx 2\sum\limits_g
{\sum\limits_{\mu \nu } { \frac{\partial F_{\mu g} }{\partial \lambda } } }
 G_{\nu g}
$$ (eqn:essentials.ri.rijcosx.gradient.exapprox)

with

$$
\frac{\partial F_{\mu g} }{\partial \lambda }=w_{g}^{1/2} \sum\limits_\kappa{P_{\kappa \mu } \frac{\partial X_{\mu g} }{\partial \lambda } }
$$ (eqn:essentials.ri.rijcosx.gradient.fmu)

as published in the original implementation paper {cite}`neese2009chemphys`.

The implemented analytical COSX gradient includes the derivatives of all contributions, including grid weights, the overlap-fitting matrices, and the $F$ and $G$ intermediates. This substantially improves the consistency and numerical smoothness of the gradients. The earlier, approximate gradient can be recovered for comparison (not recommended) using:

```orca
%method
  COSXGradType grad_n
  UseQGradFit false
end
```

(sec:essentials.ri.rijcosx.grids)=
### COSX Numerical Grids

For expert users, the grid parameters for the exchange grids can be even more finely controlled:

```orca
%method
  IntAccX  Acc1, Acc2, Acc3
  GridX    Ang1, Ang2, Ang3
end
```

There are three grids involved: the smallest grid (Acc1, Ang1) that is used for the initial SCF iterations, the medium grid (Acc2, Ang2) that is used until the end of the SCF and the largest grid (Acc3, Ang3) that is used for the final energy and the gradient evaluations. `UseFinalGridX` can be used to turn this last grid on or off, though changing this is not generally recommended. More details about the grid constructions can be found in {ref}`sec:essentials.numericalintegration`. 

(sec:essentials.ri.rijcosx.sfitting)=
### SFitting Parameters

To modify the overlap fitting parameters, the following input can be specified:

```orca
%method
  UseSFitting false   # Same as NoSFitting in the simple input
                      # (Default is true)
  UseQGradFit false   # Uses the SCF fitting matrix for gradient calculations
                      # (Default is true)
end
```

Note that overlap fitting also works for HF and MP2 gradients without specifying any additional keyword. The `UseQGradFit` parameter uses the same fitting matrix for the gradients as for the energy calculation and is the default behavior.

(sec:essentials.ri.rijcosx.partialcontraction)=
### Partial Contraction Scheme

Generally-contracted basis sets can be handled efficiently by using an intermediate partially contracted (pc) atomic-orbital basis for the exchange-matrix computation without affecting the results {cite}`Helmich-Paris2021a`. Depending on the basis set and element type, computational speedups by many orders of magnitude are possible. For testing or benchmark purposes, the K matrix computation can be done in the original basis by using the flag

```orca
%method
  COSX_PartialContraction false   # No intermediate basis for generally contracted shells
                                  # (Default is true)
end
```


(sec:essentials.ri.rijcosx.fullsymmetry)=
### Restoring Full Symmetry

The semi-numerical integration scheme in the default COSX algorithm breaks the permutational symmetry of the two-electron integrals. We have observed that this flaw is often the cause of convergence problems for iterative algorithms, in particular for multi-reference theories {cite}`Helmich-Paris2022`. An input option is available to preserve the full eight-fold permutational symmetry of the two-electron integrals:

```orca
%method
  COSX_IntSymmetry Full      # Fully symmetrized integrals
                   Standard  # Original COSX algorithm
end
```

The full-symmetrization algorithm often improves the numerical stability and is enabled by default for TRAH-CASSCF and CASSCF linear-response calculations. However, the full-symmetrization algorithm may come with additional costs that depend on the number of $\mathbf{F}$ intermediates. The number of $\mathbf{F}$ intermediates depends on the symmetry of the density matrix (symmetric (S), anti-symmetric (A), and non-symmetric (N)) and whether overlap fitting is employed, as summarized in the table below.

:::{tabularcolumns} \Y{0.32}\Y{0.33}\Y{0.35}
:::
(tab:essentials.ri.rijcosx.fullsymmetry)=
:::{flat-table} Number of COSX $\mathbf{F}$ intermediates per density matrix
:header-rows: 1
:class: footnotesize

* - S fitting
  - P symmetry (S, A, N)
  - Number of $\mathbf{F}$ intermediates

* - No
  - S / A
  - 1
* - No
  - N
  - 2
* - Yes
  - S / A
  - 2
* - Yes
  - N
  - 4
:::

Note that for symmetric (S) and anti-symmetric (A) densities, we symmetrize and anti-symmetrize, respectively, exchange matrices at the end, which reduces the number of $\mathbf{F}$ intermediates by a factor of 2. The actual computational costs usually do not increase linearly with the number of $\mathbf{F}$ intermediates since we compute the costly analytic integrals ($A_{\nu\tau}(\mathbf{r}_g)$) only once and then contract them with the additional $\mathbf{F}$ intermediates. From our experience the overhead of the full-symmetrization algorithm is roughly between 1.2 and 1.5 times that of the original algorithm.

(sec:essentials.ri.rijcosx.convergence)=
### COSX Grid and Convergence Issues

**Symptoms of convergence issues:** Erratic convergence behavior, often starting from the first SCF step or possibly setting in at a later stage, which produce crazy energy values with "megahartree" jumps. If overlap fitting is on, the following error message may also be encountered: "`Error in Cholesky inversion of numerical overlap`".

Convergence issues may arise when the chosen grid has difficulties in representing the basis set. This is the "grid equivalent" of a linear dependence problem, as discussed in {ref}`sec:essentials.lindep`. It should also be mentioned that the grid-related problem discussed here often goes hand in hand with basis set linear dependence, although not necessarily. The most straightforward way of dealing with this is to increase the size of the integration grid. This, however, is not always desirable or possible.

One way to avoid the Cholesky inversion issue is to turn overlap fitting off (`!NoSFitting`). However, this means that the numerical problems are still present, but are ignored. Due to the fact that overlap fitting operates with the numerical overlap and its inverse, it is more sensitive to linear dependence issues, so turning off the fitting procedure may lead to convergence. This may be a pragmatic --- but by no means clean --- solution, since it relies on the assumption that the numerical errors are small.

On the other hand, overlap fitting also gives a similar tool to deal with linear dependence issues as the one discussed for basis sets. The eigenvalues of the numerical overlap can be similarly inspected and small values screened out. There is unfortunately no universal way to determine this screening parameter, but see {ref}`sec:essentials.lindep` for typical values.

The parameters influencing the method used for inversion and obtaining the fitting matrix are:

```orca
%method
  SFitInvertType Cholesky    # Cholesky inversion (default)
                 Cholesky_Q  # Cholesky + full Q matrix
                 Diag        # Inversion via diagonalization
                 Diag_Q      # Diag + full Q matrix
  SInvThresh     1e-8        # Inversion threshold for Diag and Diag_Q (default 1e-8)
end
```

By default, the inversion procedure proceeds through Cholesky decomposition as it is the fastest option. Ideally, the overlap matrix is non-singular if the basis set is not linearly dependent. For singular matrices, the Cholesky procedure will fail. It should be noted at this point that the numerical overlap can become linearly dependent even if the overlap of basis functions is not, and so a separate parameter will be needed to take care of grid-related issues. To achieve this, a diagonalization procedure (`Diag`) can be used instead of Cholesky with the corresponding parameter to screen out eigenvectors belonging to eigenvalues below a threshold (`SInvThresh`). For both Cholesky and diagonalization procedures, a "full Q" approach is also available (`Cholesky_Q` and `Diag_Q`), which corresponds to the use of a more accurate (untruncated) fitting matrix.


```{index} RI-JK
```
(sec:essentials.ri.rijk)=
## RI-JK

The RI-JK approximation, originally developed by Kendall and Früchtl {cite}`kendall1997theor`, uses density fitting for both the Coulomb and Hartree-Fock exchange contributions. In contrast to RIJCOSX, the exchange matrix is evaluated entirely from analytical integrals, without a numerical exchange grid. An auxiliary basis designed for fitting both Coulomb and exchange is needed (see {ref}`sec:essentials.basisset`). For example, `def2/JK` and `def2/JKsmall` are available for the Karlsruhe basis sets. A Coulomb-fitting basis such as `def2/J` is not a suitable substitute for the exchange-fitting basis.

RI-JK is available for Hartree-Fock and hybrid DFT single-point energies, **analytical gradients and analytical SCF Hessians**, for the supported reference types and calculation settings. Thus, RI-JK can also be used for geometry optimizations and analytical vibrational-frequency calculations, as well as SCF stability analyses. The integral approximation is retained consistently in the derivatives; an RI-JK calculation does not require numerical differentiation merely because RI-JK is used.

Both direct and conventional RI-JK integral-handling modes are available. The conventional implementation can reuse integral intermediates and employs efficient blocked matrix contractions in the exchange construction. It is often attractive for compact and moderately sized systems and for generally contracted orbital bases, provided that sufficient memory is available. The direct implementation can be preferable when storage or memory constraints dominate. The most efficient choice is system- and hardware-dependent.

Compared with RIJCOSX, RI-JK avoids numerical exchange-grid error and generally gives a smooth dependence of the energy on the molecular geometry. Its accuracy still depends on the completeness of the auxiliary basis. RIJCOSX often has the advantage for large, spatially extended systems, but there is no universal crossover: basis-set contraction, the density of the molecule, the integral implementation, and parallel scaling all influence the relative performance.

:::{note}
* RI-JK requires an auxiliary basis set for **both** Coulomb and exchange fitting (`AuxJK`), for example `def2/JK`. An appropriate auxiliary basis must be used for each orbital basis and Hamiltonian.
* RI-JK can be used in both restricted and unrestricted SCF calculations. In unrestricted calculations two spin-dependent exchange matrices are required, so the exchange work may be appreciably higher than in a restricted calculation.
* The availability of analytical SCF Hessians does not imply that every post-SCF method or every combination of options has an analytical Hessian. The individual method sections describe any additional restrictions.
:::

(sec:essentials.ri.rijk.basicusage)=
### Basic Usage

RI-JK can be selected with either `!RIJK` or `!RI-JK`:

```orca
! RHF def2-TZVPP def2/JK RIJK
```

For geometry optimizations and analytical frequency calculations the same RI-JK approximation can be retained:

```orca
! RHF def2-TZVPP def2/JK RIJK Opt
```

```orca
! RHF def2-TZVPP def2/JK RIJK AnFreq
```

```{index} RI integral transformation, RITrafo, RI3IndexMO, RI4IndexMO
```
(sec:essentials.ri.ritrafo)=
## RI-Transformed MO Integrals for Response and Excited States

In CIS/TDA, RPA/TD-DFT, coupled-perturbed SCF (CP-SCF), and SCF stability
calculations, the integral contributions to the iterative matrix-vector
products can be evaluated in different ways. Besides integral-direct
construction, ORCA can transform RI integrals to the molecular-orbital (MO)
basis **once** and reuse them in successive iterations or for multiple roots
and perturbations. For medium-sized molecules, this is often the fastest
approach, provided sufficient memory is available.

Two related representations are offered. In the **four-index MO** route,
selected MO two-electron integral blocks are reconstructed from the RI
approximation and stored or reused in the ensuing response calculation. In
the **three-index MO** route, the RI three-index integrals are transformed
to the MO basis and retained in this factorized form. Schematically,

$$
(pq|rs)_\mathrm{RI}=\sum_P B^P_{pq}B^P_{rs},
$$

where $B^P_{pq}$ denotes a metric-orthogonalized three-index MO integral.
The four-index route can make repeated response matrix-vector products very
fast, at the expense of storing the relevant four-index MO blocks. Keeping
the three-index representation avoids explicitly forming these four-index
blocks but requires additional contractions during the iterations. Which
route is preferable depends on the number of roots or right-hand sides,
orbital and auxiliary basis dimensions, available memory, and hardware.

### Simple Input Keywords

The four-index implementation is selected by `RITrafo` or the synonymous
`RI4IndexMO` keyword. `RI3IndexMO` selects the three-index alternative.
These options can be requested for all supported tasks or restricted to one
task family by the suffix `(CIS)`, `(CPSCF)`, or `(STAB)`.

| Scope | Four-index MO representation | Three-index MO representation |
|---|---|---|
| All supported tasks | `RITrafo` or `RI4IndexMO` | `RI3IndexMO` |
| CIS/TDA and RPA/TD-DFT | `RITrafo(CIS)` or `RI4IndexMO(CIS)` | `RI3IndexMO(CIS)` |
| Electric and magnetic CP-SCF/response | `RITrafo(CPSCF)` or `RI4IndexMO(CPSCF)` | `RI3IndexMO` (global workaround; see below) |
| SCF stability analysis | `RITrafo(STAB)` or `RI4IndexMO(STAB)` | `RI3IndexMO(STAB)` |

Each option also has a **`NO`-prefixed form** to disable the corresponding
route, for example `NoRITrafo`, `NoRI4IndexMO(CIS)`,
`NoRI3IndexMO(CPSCF)`, or `NoRITrafo(STAB)`. The unqualified options act
on all the task families listed above, whereas the parenthesized options
act only on the indicated family. Thus, for example, `RITrafo(CIS)` need
not change the integral treatment chosen for CP-SCF or stability analysis.

:::{warning}
The task-specific `RI3IndexMO(CPSCF)` switch currently has a parser inconsistency:
for one of the response consumers it selects the four-index rather than the
three-index flag. Until this is corrected, do not rely on this task-specific
switch to select the three-index algorithm consistently throughout CP-SCF.
The unqualified `RI3IndexMO` keyword sets the three-index flag correctly for
all the relevant response consumers, but also changes CIS/TDA, RPA/TD-DFT,
and stability calculations. Use it only when this broader selection is
acceptable. The four-index `RITrafo(CPSCF)`/`RI4IndexMO(CPSCF)`
selection is not affected.
:::

The transformed-integral choices are separate from the selection of the
SCF Coulomb/exchange approximation. A suitable RI fitting basis must be
available; an appropriate `/JK` basis is a reliable choice when exchange
integrals need to be reconstructed accurately. See
{ref}`sec:essentials.basisset.aux.auxjk`.

For example, to use stored RI-approximated four-index MO integrals in a
CIS/TDA calculation:

```orcainput
! RHF RIJK def2-TZVPP def2/JK RITrafo(CIS)

%cis
  NRoots 5
end

* xyzfile 0 1 molecule.xyz
```

To request the factorized three-index MO route instead, replace
`RITrafo(CIS)` by `RI3IndexMO(CIS)`. The same options can be applied to
ROHF-based TDA and RPA calculations (see the CIS/TD-DFT chapter).

:::{note}
* These options affect the **integral representation and response algorithm**,
  not the underlying choice of electronic-structure approximation. Within
  the same RI approximation, the different routes should converge to the
  same result, apart from numerical effects.
* The transformed routes have an up-front integral-generation and
  transformation cost; for a single right-hand side or very large systems,
  integral-direct evaluation may be preferable. A particularly favorable
  case is a calculation with many excited states or CP-SCF right-hand sides.
:::

(sec:essentials.ri.speedcomparison)=
## Performance of RIJCOSX and RI-JK

The performance of [RIJCOSX](sec:essentials.ri.rijcosx) and [RI-JK](sec:essentials.ri.rijk) depends strongly on system size, orbital basis, contraction scheme, hardware, and parallel execution. The historical comparison in {numref}`tab:essentials.ri.speedcomparison` illustrates the behavior of implementations and computer architectures used in Ref. {cite}`Kossmann2009`; its absolute times and crossovers should not be interpreted as general predictions for current calculations.
:::{tabularcolumns} \Y{0.20}\Y{0.16}\Y{0.16}\Y{0.16}\Y{0.16}\Y{0.16}
:::
(tab:essentials.ri.speedcomparison)=
:::{flat-table} Historical comparison of wall-clock times in seconds for a full SCF for $\text{(gly)}_{2}$, $\text{(gly)}_{4}$, and $\text{(gly)}_{8}$. Data taken from Ref. {cite}`Kossmann2009`; timings refer to the hardware and implementations used in that study.
:header-rows: 1
:class: footnotesize

* - 
  - 
  - def2-SVP
  - def2-TZVP(-df)
  - def2-TZVPP
  - def2-QZVPP

* - $\text{(gly)}_{2}$
  - *Default*
  - 105
  - 319
  - 2574
  - 27856
* - 
  - *RI-JK*
  - 44
  - 71
  - 326
  - 3072
* - 
  - *RIJCOSX*
  - 70
  - 122
  - 527
  - 3659
* - $\text{(gly)}_{4}$
  - *Default*
  - 609
  - 1917
  - 13965
  - 161047
* - 
  - *RI-JK*
  - 333
  - 678
  - 2746
  - 30398
* - 
  - *RIJCOSX*
  - 281
  - 569
  - 2414
  - 15383
* - $\text{(gly)}_{8}$
  - *Default*
  - 3317
  - 12505
  - 82774
  - 
* - 
  - *RI-JK*
  - 3431
  - 5452
  - 16586
  - 117795
* - 
  - *RIJCOSX*
  - 1156
  - 2219
  - 8558
  - 56505
:::

The table shows why both approaches remain useful. RI-JK can be very competitive for smaller or compact systems, while RIJCOSX benefits from favorable scaling for large systems. However, the conventional RI-JK exchange algorithm can perform particularly well for some orbital bases and on processors with highly optimized dense matrix multiplication. On other machines, and especially when using several parallel processes, the performance balance can be quite different. It is therefore sensible to benchmark both methods on representative calculations rather than rely on a fixed basis-size or molecular-size cutoff. RIJCOSX also offers incremental Fock builds in the SCF procedure, whereas conventional RI-JK exchange does not use this form of incremental exchange construction.


(sec:essentials.ri.keywords)=
## Keywords

:::{tabularcolumns} \Y{0.35}\Y{0.65}
:::
(tab:essentials.ri.keywords.simple)=
:::{flat-table} Simple input keywords for the RI approximations.
:header-rows: 1
:class: footnotesize

* - Keyword
  - Description

* - `RI`
  - Activates [RI-J](sec:essentials.ri.rij) (uses [Split-RI-J](sec:essentials.ri.splitrij) by default)
* - `NoRI`
  - Deactivates RI treatments
* - `SplitRIJ`, `Split-RI-J`
  - Activates [Split-RI-J](sec:essentials.ri.splitrij)
* - `NoSplitRIJK`, `NoSplit-RI-J`
  - Disables [Split-RI-J](sec:essentials.ri.splitrij)
* - `RIJONX`, `RIJDX`
  - Activates [RIJONX](sec:essentials.ri.rijonx)
* - `RIJCOSX`
  - Activates [RIJCOSX](sec:essentials.ri.rijcosx)
* - `NoRIJCOSX`, `NoCOSX`
  - Deactivates RIJCOSX; RIJONX will be activated instead
* - `RIJK`, `RI-JK`
  - Activates [RI-JK](sec:essentials.ri.rijk) for Coulomb and exchange fitting
* - `COSX26`
  - Selects the optional [COSX26 implementation](sec:essentials.ri.rijcosx.cosx26) for semi-numerical exchange (standard COSX remains the default)
* - `RITrafo`, `RI4IndexMO`
  - Use [RI-transformed four-index MO integral blocks](sec:essentials.ri.ritrafo) for CIS/TDA, RPA/TD-DFT, CP-SCF/response, and stability analysis
* - `RI3IndexMO`
  - Use [transformed three-index MO RI integrals](sec:essentials.ri.ritrafo) for these tasks
* - `RITrafo(CIS)`, `RI4IndexMO(CIS)`, `RI3IndexMO(CIS)`
  - Restrict the corresponding integral transformation option to CIS/TDA and RPA/TD-DFT
* - `RITrafo(CPSCF)`, `RI4IndexMO(CPSCF)`
  - Select the four-index MO route for electric and magnetic CP-SCF/response tasks
* - `RI3IndexMO(CPSCF)`
  - Three-index CP-SCF selection (currently affected by a parser defect; use the global `RI3IndexMO` if acceptable)
* - `RITrafo(STAB)`, `RI4IndexMO(STAB)`, `RI3IndexMO(STAB)`
  - Restrict the corresponding option to stability analysis
* - `NoRITrafo`, `NoRI4IndexMO`, `NoRI3IndexMO` (also with task suffixes)
  - Deactivate the matching transformed-integral route, globally or for the chosen task
* - `NoSFitting`
  - Deactivates [SFitting](sec:essentials.ri.rijcosx.sfitting)
:::

:::{tabularcolumns} \Y{0.30}\Y{0.22}\Y{0.48}
:::
(tab:essentials.ri.keywords.block)=
:::{flat-table} `%method` block input keywords for the RI approximations.
:header-rows: 1
:class: footnotesize

* - Keyword
  - Options
  - Description

* - `RI`
  - `on`/`off`
  - Activates/deactivates RI (default: Split-RI-J)
* - `IntAccX`
  - `<Acc1, Acc2, Acc3>`
  - Control exchange grid accuracy parameters (cf. [Numerical Integration](sec:essentials.numericalintegration.keywords))
* - `GridX`
  - `<Ang1, Ang2, Ang3>`
  - Controls exchange grid parameters (cf. [Numerical Integration](sec:essentials.numericalintegration.keywords))
* - `UseSFitting`
  - `true`/`false`
  - Activates [SFitting](sec:essentials.ri.rijcosx.sfitting) (default: true)
* - `SFitInvertType`
  - `Cholesky`
  - Uses Cholesky inversion (default)
* - 
  - `Cholesky_Q`
  - Uses Cholesky + full Q matrix
* - 
  - `Diag`
  - Activates inversion via diagonalization
* - 
  - `Diag_Q`
  - Activates diagonalization + full Q matrix
* - `SInvThresh`
  - `<real>`
  - Inversion threshold for Diag and Diag_Q (default: 1e-8)
* - `UseQGradFit`
  - `true`/`false`
  - Activates SCF fitting matrix for gradient calculations (default: true)
* - `COSX_PartialContraction`
  - `true`/`false`
  - Activates intermediate basis for generally contracted shells (default: true)
* - `COSX_IntSymmetry`
  - `full`
  - Use fully symmetrized integrals
* - 
  - `standard`
  - Use original COSX algorithm
:::
