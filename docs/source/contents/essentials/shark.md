(sec:essentials.shark)=
# The SHARK Integral Package and Task Driver
```{index} SHARK
```

Starting with ORCA 5.0 very large changes have taken place in the way that the program handles integrals and integral related tasks like building Fock matrices. SHARK is a powerful and efficient infrastructure that greatly facilitates the handling of these tasks. This allows developers to write highly streamlined code with optimal performance and a high degree of reliability. Compared to the way ORCA handled integrals before ORCA 5.0, tens of thousands of lines of codes, often duplicated or nearly duplicated from closely related parts of the program could be eliminated. From the perspective of the user, the visible changes to the input and output of the program compared to ORCA 4.2.1 and earlier are relatively limited. However, under the hood, the changes are vast and massive and will ensure that ORCA's infrastructure is modern and very well suited for the future of scientific computing.

The benefits of SHARK for the users of ORCA are:

1.  Improved code efficiency that is consistent through all program tasks. In particular, complicated two-electron integrals, for example in the context of GIAOs, two-electron spin-orbit coupling and two-electron spin-spin coupling integrals are handled with vastly improved efficiency. Also, integral digestion has been vastly improved with very large benefits for calculations that build many Fock matrices at a time, for example in CIS/TD-DFT, analytic Hessians or response property calculations.

2.  Improved code reliability, since all integrals now run through a well debugged, common interface

3.  Shorter development times. The new infrastructure is so user friendly to programmers that writing new code that makes use of SHARK is much faster than in the past.

4.  SHARK handles basis sets much better than the old infrastructure. Whether the basis sets used follow a segmented contraction, general contraction or partial general contraction is immaterial since the algorithms have been optimized carefully for each kind of basis throughout.

(sec:essentials.shark.integralalgorithm)=
## Integral Algorithm

One cornerstone of SHARK is a new integral algorithm that allows for highly efficient evaluation of molecular integrals. The algorithm is based on the beautiful McMurchie-Davidson algorithm which leads to the following equation for a given two-electron integral:

$$
({\mu _A}{\nu _B}|{\kappa _C}{\tau _D}) = C\sum\limits_{tuv} { E_t^{\mu \nu ;x}E_u^{\mu \nu ;y}E_v^{\mu \nu ;z} } \sum\limits_{t'u'v'} { E_{t'}^{\kappa \tau ;x}E_{u'}^{\kappa \tau ;y}E_{v'}^{\kappa \tau ;z}{{( - 1) }^{t' + u' + v'} }{R_{t + t',u + u',v + v'} }}
$$ (eqn:essentials.shark.integralalgorithm.mcmurchiedavidson)

Here

$$
C = 8{\pi ^{{\raise0.5ex\hbox{$\scriptstyle 5$}
\kern-0.1em/\kern-0.15em
\lower0.25ex\hbox{$\scriptstyle 2$} }} } = { 139.947346620998902770103}
$$ (eqn:essentials.shark.integralalgorithm.c)

and the primitive Cartesian Gaussian basis functions $\{\mu_A\}$ where $A$ is the atomic center, where basis function $\mu$ is centered at position ${{{\mathbf{R} }_A} }$. In order to catch a glimpse of what the McMurchie-Davidson algorithm is about, consider two unnormalized, primitive Gaussians centered at atoms $A$ and $B$, respectively:

$$
\begin{aligned}
{ G_A} &= x_A^iy_A^jz_A^k\exp ( - \alpha R_A^2) \\
  { G_B} &= x_B^{i'}y_B^{j'}z_B^{k'}\exp ( - \beta R_B^2)\end{aligned}
$$ (eqn:essentials.shark.integralalgorithm.ga)

By means of the Gaussian product theorem, the two exponentials are straightforwardly rewritten as:

$$
\exp ( - \alpha R_A^2)\exp ( - \beta R_B^2) = { K_{AB} }\exp\Bigl( - (\alpha  + \beta)r_P^2\Bigr)
$$ (eqn:essentials.shark.integralalgorithm.gb)

With

$$
{K_{AB} } = \exp\left( - { \textstyle{{\alpha \beta } \over{ \alpha  + \beta } }}{\left|{ {{\mathbf{R} }_A} - { {\mathbf{R} }_B} } \right|^2}\right)
$$ (eqn:essentials.shark.integralalgorithm.kab)

$r_P^2 = { \left|{ {\mathbf{r} } - { {\mathbf{R} }_P} } \right|^2}$ is the electronic position relative to the point

$$
{{\mathbf{R} }_P} = { \textstyle{\alpha  \over{ \alpha  + \beta } }}{{\mathbf{R} }_A} + { \textstyle{\beta  \over{ \alpha  + \beta } }}{{\mathbf{R} }_B}
$$ (eqn:essentials.shark.integralalgorithm.rp)

at which the new Gaussian is centered. The ingenious invention of McMurchie and Davidson was to realize that the complicated polynomial that arises from multiplying the two primitive Cartesian Gaussians can be nicely written in terms of Hermite polynomials $\left\{\Lambda  \right\}$. In one dimension:

$$
x_A^ix_B^{i'} = \sum\limits_{t = 0}^{i + i'} { {E_t} }
$$ (eqn:essentials.shark.integralalgorithm.xaxb)

And hence:

$$
{G_A}{G_B} = { K_{AB} }\sum\limits_{t = 0}^{i + i'} { E_t^{AB} } \sum\limits_{u = 0}^{j + j'} { E_u^{AB} } \sum\limits_{v = 0}^{k + k'} { E_v^{AB}\Lambda _{tuv}^{AB} }
$$ (eqn:essentials.shark.integralalgorithm.gagb)

With

$$
\Lambda _{tuv}^{AB} = { \left({ {\partial  \over{ \partial{ X_P} }} } \right)^{\!\!t} }{\left({ {\partial  \over{ \partial{ Y_P} }} } \right)^{\!\!u} }{\left({ {\partial  \over{ \partial{ Z_P} }} } \right)^{\!\!v} }\exp\Bigl( - (\alpha  + \beta )R_P^2\Bigr)
$$ (eqn:essentials.shark.integralalgorithm.lambda)

This means that the original four center integral is reduced to a sum of two-center integrals over Hermite Gaussian functions. These integrals are denoted as

$$
{R_{t + t',u + u',v + v'} } = \int{ \int{ \Lambda _{tuv}^{AB}({{\mathbf{r} }_1};{{\mathbf{R} }_P})\Lambda _{t'u'v'}^{CD}({{\mathbf{r} }_2};{{\mathbf{R} }_Q})r_{12}^{ - 1}d{{\mathbf{r} }_1}d{{\mathbf{r} }_2} } }
$$ (eqn:essentials.shark.integralalgorithm.r)

With these definitions one understands the McMurchie Davidson algorithm as consisting of three steps:

1.  Transformation of the Bra function product into the Hermite Gaussian Basis

2.  Transformation of the Ket function product into the Hermite Gaussian Basis

3.  Calculation of the Hermite Gaussian electron repulsion integral

SHARK is the realization that these three steps can be efficiently executed by a triple matrix product:

$$
({\mu _A}{\nu _B}|{\kappa _C}{\tau _D}) = { \left({ {{\mathbf{E} }^\text{bra} }{\mathbf{R} }{{\mathbf{E} }^\text{ket} }} \right)_{\mu \nu ,\kappa \tau } }
$$ (eqn:essentials.shark.integralalgorithm.triplematprod)

Here ${{{\mathbf{E} }^\text{bra} }}$ and ${{{\mathbf{E} }^\text{ket} }}$ collect the $E$ coefficients for all members of the shell product on the bra and ket side ($E_{\mu \nu ,tuv}^\text{bra}$ and $E_{\kappa\tau,tuv}^\text{ket}$), respectively, and ${\mathbf{R} }$ collects the integrals over Hermite Gaussian functions (${R_{tuv,t'u'v'} }$).

There are many benefits to this formulation:

1.  The integral is factorized allowing steps to be performed independent of each other. For example, the E matrices can be calculated at the beginning of the calculation and reused whenever needed. Their storage is unproblematic.

2.  Matrix multiplications lead to extremely efficient formation of the target integrals and drive the hardware at peak performance.

3.  Steps like contraction of primitive integrals and transformation from the Cartesian to the spherical Harmonics basis can be folded into the definition of the E matrices thus leading to extremely efficient code with next to no overhead creates by short loops.

4.  Programming integrals becomes very easy and efficient. Other types of integrals as well as derivative integrals are readily approached in the same way. Also, two- and three-index repulsion integrals, as needed for the RI approximation are also readily formulated in this way.

5.  One-electron integrals are equally readily done with this approach.

There is a very large number of technicalities that we will not describe in this manual which is only intended to provide the gist of the algorithm.

(sec:essentials.shark.libint)=
## Libint

SHARK and the libint2 integral library are integrated into a common integral-evaluation environment. Integral types that are available only in one implementation are evaluated there (for example, F12 integrals in libint, and specialized GIAO, spin-orbit and spin-spin integrals in SHARK). SHARK also provides native electron-repulsion integral derivatives, including second geometric derivatives. For integral types available in more than one implementation, the program can select an efficient route. The reason for this hybrid approach is the following:

The SHARK integral algorithm is at its best for higher angular momentum functions ($l>2$, notably $f$- and $g$-functions) which is where the efficiency of the matrix multiplications leads to very large computational benefits. Integrals over, say, four $f$- or $g$-functions perform much faster (up to a factor of five) than with traditional integral algorithms. However, for low angular momenta, there is overhead created by the matrix multiplications and also by the fact that the McMurchie Davidson algorithm is known to not be the most FLOP count efficient algorithm. To some extent, this is take care of by using highly streamlined routines for low angular momenta that perform extremely well. However, there are penalties for intermediate angular momenta, where the efficiency of the matrix multiplications has not set in and the integrals are too complicated for hand coding. These integrals perform best with libint and consequently, the program will, by default, select libint to perform such integral batches.

(sec:essentials.shark.intengine)=
## Native and Obara--Saika Integral Engines

For the evaluation of electron-repulsion integrals, SHARK offers its native
McMurchie--Davidson-based implementation and an implementation based on the
Obara--Saika recurrence relations. These algorithms have complementary
performance characteristics. In general, Obara--Saika is attractive for shell
quartets involving low angular momenta, whereas the native SHARK
implementation benefits from its matrix-based formulation for higher angular
momenta. Neither algorithm is uniformly faster for every shell quartet.

The integral engine is selected in the `%shark` block:

```orca
%shark
  IntEngine ObaraSaika   # Automatic Native/Obara--Saika hybrid selection
end
```

With `IntEngine Native` (the default), SHARK uses its established native integral kernels for the supported batches.
**`IntEngine ObaraSaika` does not force the Obara--Saika algorithm for every
integral batch.** Instead, it activates an automatic hybrid mode. For each
supported shell-quartet type, SHARK selects either the native or the
Obara--Saika implementation using an internally defined decision table based
on the angular momenta of the shells. This selection is performed within the
integral loop and does not require the user to select algorithms for
individual integrals.

The Obara--Saika hybrid mode can improve the efficiency of calculations in
which the explicit generation of electron-repulsion integrals is an important
part of the computational cost. The performance advantage depends on the basis
set, the angular-momentum distribution of its shells and the task being
performed. In particular, a faster SCF integral evaluation does not imply
faster analytical gradients in every case. The default `Native` setting
remains a sound choice, while `ObaraSaika` is an alternative worth testing for
computationally demanding calculations with explicit integrals.

This **Native/Obara--Saika** choice concerns integral evaluation *within*
SHARK. It is distinct from the `FockFlag` setting, which controls the
selection between SHARK and libint implementations where both are available.

(sec:essentials.shark.basissets)=
## Basis Set Types

One significant aspect of molecular integral evaluation is the type of contraction that is present in a Gaussian basis set. The most general type of basis set is met in the "general contraction" scheme. Here all primitive Gaussian basis functions of a given angular momentum are collected in a vector $\left\{\phi  \right\}$. In general, all primitives will contribute to all basis functions $\left\{\varphi  \right\}$ of this same angular momentum. Hence, we can write:

$$
\left(\begin{array}{l}
          \varphi_1 \\
          \varphi_2 \\
          ~\vdots \\
          \varphi_{{N_l} }
        \end{array}\right) =
  \left(\begin{array}{llll}{ {d_{11} }} & { {d_{11} }} &  \cdots  & { {d_{1{M_l} }} }  \\
   { {d_{21} }} & { {d_{21} }} &  \cdots  & { {d_{2{M_l} }} }  \\
    ~\vdots  &  ~\vdots  &  \ddots  &  ~\vdots   \\
   { {d_{{N_l}1} }} & { {d_{{N_l}2} }} &  \cdots  & { {d_{{N_l}{M_l} }} }
        \end{array}\right)        \left(\begin{array}{l}
          \phi_1 \\
          \phi_2 \\
          ~\vdots \\
          \phi_{{M_l} }
        \end{array}\right)
$$ (eqn:essentials.shark.integralalgorithm.contraction)

Where ${N_l}$ and ${M_l}$ are the number of actual basis functions and primitives respectively. Typically, the number of primitives is much larger than the number of basis functions. The matrix ${\mathbf{d} }$ collects the contraction coefficients for each angular momentum. Typical basis sets that follow this contraction pattern are atomic natural orbital (ANO) basis sets. They are typically based on large primitive sets of Gaussians. Such basis sets put very demands on the integral package since there are many integrals over primitive Gaussian basis functions that need to be generated. If the integral package does not take advantage of the general contraction, then this integral evaluation will be highly redundant since identical integrals will be calculated ${N_l}$ times (and hence, integrals over four generally contracted shells will be redundantly generated ${N_l^4}$ times). SHARK takes full advantage of general contraction for all one- and two-electron integrals that it can generate. Here, the unique advantages of the integral factorization come to full benefit since all integral quadruples of a given atom quadruple/angular momentum quadruple can be efficiently generated by just two large matrix multiplications.

The opposite of general contraction is met with segmented contraction. Here each basis function involves a number of primitives:

$$
{\varphi _\mu } = \sum\limits_k { {d_{k\mu } }{\phi _k} }
$$ (eqn:essentials.shark.integralalgorithm.basisfunction)

Quite typically, none of the ${{\phi _k} }$ that occur in the contraction of one basis functions occurs in any other basis function. Typical basis sets of this form are the "def2" basis sets of the Karlsruhe group. They are readily handled by most integral packages and both SHARK and libint are efficient in this case. The third class of basis sets is met, when general contraction is combined with segmented contraction. Basis sets of this type are, for example, the correlation consistent (cc) basis sets. We call such basis sets "partially generally contracted". In such basis sets, part of the basis functions are generally contracted (for example, the s- and p-functions in main group elements), while other basis functions (e. g. polarization functions, diffuse functions, core correlation functions) are not generally contracted. It is difficult to take full advantage of such basis sets given their complicated structure. In ORCA 5, special code has been provided that transforms the basis set into an intermediate basis set that does not contain any redundancies and hence drives SHARK or libint at peak performance.

In assessing the efficiency vs the accuracy of different integral algorithms, it is clear that segmented basis sets lead to the highest possible efficiency if they are well constructed. For such basis set the pre-screening that is an essential step of any integral direct algorithm performs best. The highest possible accuracy (per basis functions) is met with generally contracted basis sets. However, here the pre-screening becomes rather inefficient since it can only be performed at the level of atom/angular momentum combinations rather than individual shell quadruples. Thus, as soon as a given atom/angular momentum combination leads to any non-negligible integral, all integrals for this combination need to be calculated. This can create a sizeable overhead in conventional integral-direct algorithms. However, algorithms designed to exploit general contraction, including conventional RI-JK exchange, can substantially reduce this penalty, so generally contracted basis sets can also be practical for SCF calculations and geometry optimizations. The relative efficiency remains dependent on the basis set, system size and integral algorithm. General contraction is particularly attractive when subsequent correlated calculations dominate the total time. For partial general contraction, our algorithm performs very nearly as efficiently as for segmented contraction in SCF calculations. However, since the intermediate basis set is larger than the original orbital basis, certain limited performance penalties can arise in some job types.

(sec:essentials.shark.taskdrivers)=
## Task Drivers

In traditional algorithms, quantum chemical programs frequently contain many instances of nested loops over basis function shells, the integral package is called and the integrals are "digested" for a given task. While these steps are inevitable, programming them repeatedly is laborious and error prone. In addition, improvements, say in the handling of contractions or symmetry, need to implemented in many different places. In the SHARK infrastructure all of this is unnecessary since it is programmed in an object-oriented fashion, where the programmer does not need to take care of any detail. Hence, developers only need to write short code sections that distribute the generated integrals into whatever data structure they need, while the SHARK interface takes care of all technical aspects and triggers the sophisticated and efficient machinery that underlies it.

Given this situation, the future of ORCA will involve SHARK taking care of nearly of the compute intensive, laborious tasks, while ORCA will organize and trigger all of these tasks. ORCA and SHARK communicate via a lean and well-defined interface to exchange the necessary data. In this way, a modern, efficient, easy to use and readily maintainable development environment is created.

(sec:essentials.shark.keywords)=
## Keywords

:::{tabularcolumns} \Y{0.25}\Y{0.75}
:::
(tab:essentials.shark.keywords.simple)=
:::{flat-table} Simple input keywords for SHARK.
:header-rows: 1
:class: footnotesize

* - Keyword
  - Description

* - `UseShark`
  - Activates SHARK (default)

* - `NoUseShark`
  - Obsolete legacy switch. SHARK cannot be disabled for calculations that require molecular integrals.
:::

SHARK is the integral infrastructure used by ORCA. The former non-SHARK
integral code is no longer available for molecular integral calculations,
so `NoUseShark` must not be used to attempt to select a legacy integral
implementation.

:::{tabularcolumns} \Y{0.30}\Y{0.20}\Y{0.50}
:::
(tab:essentials.shark.keywords.block)=
:::{flat-table} `%shark` block input keywords and options.
:header-rows: 1
:class: footnotesize

* - Keyword
  - Option
  - Description

* - `IntEngine`
  - `Native`
  - Native SHARK integral engine (default).

* -
  - `ObaraSaika`
  - Automatic hybrid selection between native SHARK and Obara--Saika integral kernels for supported integral batches; see {ref}`sec:essentials.shark.intengine`.

* - `UseGeneralContraction`
  - `true`/`false`
  - Turns the general contraction algorithm on or off. Normally this should not be set manually since the program determines the contraction case automatically.

* - `Printlevel`
  - `0`
  - Suppress SHARK output

* -
  - `1`
  - Default amount of output

* -
  - `2`
  - Increased output level

* -
  - `>2`
  - Debug-level printing (not recommended; produces very large amounts of output)

* - `PartialGCFlag`
  - `-1`
  - Let the program decide whether to use partial general contraction (PGC)

* -
  - `0`
  - Do not use PGC

* -
  - `1`
  - Enforce PGC (even for ANO basis sets)

* - `FockFlag`
  - `SHARK_libint_hybrid`
  - Default: hybrid mode using both SHARK and libint

* -
  - `force_shark`
  - Force SHARK implementation where possible

* -
  - `force_libint`
  - Force libint implementation where possible

* - `RIJFlag`
  - `RIJ_Auto`
  - Default: program automatically chooses the best algorithm

* -
  - `Split_rij`
  - SHARK Split-RI-J algorithm

* -
  - `Split_rij_2003`
  - Highly efficient re-implementation of the original 2003 algorithm (most commonly used)

* -
  - `rij_regular`
  - Traditional three-center integral evaluation (not recommended)

:::