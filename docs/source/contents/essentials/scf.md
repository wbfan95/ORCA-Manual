(sec:essentials.scf)=
```{index} Self-Consistent-Field (SCF)
```
# Self-Consistent-Field (SCF)

The self-consistent field approximation describes each electron in the average field of all other electrons. It is the starting point for many quantum-chemical calculations. The self-consistent field equations are solved in an iterative manner and this chapter focuses mainly on how to achieve convergence. For the different ways to describe the SCF state, see Section {ref}`sec:modelchemistries.hftype`.

SCF convergence is a central practical issue in electronic-structure calculations. The cost of a Hartree--Fock or Kohn--Sham calculation is usually dominated by repeated density, Fock-matrix and orbital-update steps.

The SCF equations are highly non-linear and solving them is a complex undertaking. Most reasonable chemical structures and basis sets will converge nicely using out-of-the-box algorithms. However, convergence problems can be encountered in unusual bonding situations or complex open-shell systems. In this case, the experience of the user can greatly help the program to reach a satisfactory convergence.

While ORCA has a sophisticated machinery to guide the calculations as quickly and safely as possible to convergence, overly aggressive convergence accelerators may converge to the wrong state, oscillate, or produce a formally small energy change while the orbitals are not stationary. Hence, we recommend devoting some attention to the progress of the convergence - increasing the number of SCF iterations to hundreds or thousands of iterations is commonly not the answer and rarely leads to a happy place.

ORCA provides two powerful and complementary SCF solver families:

- **LeanSCF**, the robust production SCF driver that has served well as a default solver ever since the big ORCA rewrite in ORCA 6.0. It contains the traditional globalizers and local accelerators: damping, level shifting, AO-DIIS, SOSCF and TRAH. TRAH is the most globally convergent algorithm that leads to a highly converged wave function (however, usually at the expense of some extra CPU time). LeanSCF is optimized for low memory usage and robust convergence
- **SmartSCF** is a sophisticated SCF solver that in most instances is superior to LeanSCF. SmartSCF introduces a hierarchy of different, interconnected algorithms for convergence acceleration together with a sophisticated monitoring machinery that launches fallback strategies to help problematic SCF cases to converge. Its core, the adaptive DIIS solver, will converge very quickly and smoothly by itself in the majority of cases. Its endgame can be accelerated with quasi-Newton or augmented Hessian/Newton-Raphson related steps that lead to highly converged wavefunctions. SmartSCF has a similar but slightly higher memory footprint than LeanSCF

Both solvers attempt to reduce the SCF residual, but they emphasize different diagnostics. LeanSCF historically monitors density changes, energy changes and DIIS error. SmartSCF is deliberately more orbital-gradient centered and by default regards a calculation as converged only when the maximum orbital-gradient component is below the requested threshold.

The two solvers also differ in the amount of "liberty" they allow the SCF process. LeanSCF is fairly liberal in that it does not reject steps that lead locally uphill or oscillate. LeanSCF is fairly strict though in preventing crazy and exploding steps. SmartSCF, on the other hand, tightly monitors the SCF convergence trajectory and takes measures to reduce the energy or the gradient further if it runs into trouble. This means that for calculations that start from a bad initial guess, SmartSCF is more likely to stay on the electronic configuration of the initial guess while LeanSCF may well find a lower energy solution. While TRAH is not guaranteed to find the global minimum (see below), it is designed to be globally convergent and guide the calculation to a local minimum.

For an orthonormal molecular-orbital coefficient matrix $C$, the occupied (index $i$) --virtual (index $a$) rotation parameters $x_{ai}$ describe the relevant variations of the determinant. For example, for a closed-shell wave function, the orbital gradient is:

$$
  g_{ai} =  4 F_{ai}
$$ (eqn:essentials.scf.orbitalgradient)

in the current MO basis, where $F_{ai}$ is the Hartree-Fock or Kohn-Sham operator. At a stationary SCF solution the occupied--virtual block of the appropriate Fock operator vanishes and this is a necessary and sufficient condition for a SCF solution.

The AO-DIIS error in 'commutator DIIS' is the commutator residual

$$
  R = F P S - S P F,
$$ (eqn:essentials.scf.commutator)

where $F$ is the AO Fock matrix, $P$ is the AO density matrix and $S$ is the AO overlap matrix. This commutator must vanish for a valid SCF solution.

:::{tip}
For open-shell calculations, especially transition-metal complexes, check not only the final SCF convergence message but also the electronic structure. Do not automatically discard a high deviation of $\langle S^2\rangle$ from $S(S+1)$ as a bad wavefunction or "high spin contamination". It is highly rewarding to look at unrestricted corresponding orbital overlaps and spin populations because they reveal situations in which the variational principle attempted to describe a spin coupling situation that is outside the scope of a UHF wavefunction. You may consider using ORCA's sophisticated generalized ROHF machinery in such cases.
:::

(sec:essentials.scf.leanscf)=
## LeanSCF 

(sec:essentials.scf.leanscf.dampshift)=
### Damping and Level Shifting

Damping and level shifting are opening-game stabilizers. They are not intended to be fast near convergence, but they can prevent wild oscillations while the density is still far away from self-consistency. They are part of the traditional LeanSCF opening game and are mostly useful before DIIS, MO-DIIS or SOSCF enter their effective convergence region.

(sec:essentials.scf.leanscf.dampshift.damp)=
#### Damping

Damping mixes the newly generated density with the previous density:

$$
P_{\mathrm{new}}^{\mathrm{damped}}
= (1-\alpha)P_{\mathrm{new}} + \alpha P_{\mathrm{old}},
$$ (eqn:essentials.scf.leanscf.dampshift.damp.density)

where $0 \le \alpha < 1$ is the damping factor. Large $\alpha$ values make the SCF more conservative. Damping is turned off once the DIIS error is below `DampErr`.

Simple keywords:

```orca
! Damp      # enable damping
! NoDamp    # disable damping
```

The older convenience keywords `SlowConv`, `VerySlowConv`, `NormalConv`, and `EasyConv` still exist for compatibility, but they should be regarded as **legacy presets**. They change several damping, level-shift, DIIS and sometimes response-solver defaults at once. For new input files it is usually clearer to choose the desired solver explicitly, for example with `SmartSCF`, `SmartSCF(AH)`, `TRAH`, or a specific `%scf` block.

Input block variables and defaults:

:::{tabularcolumns} \Y{0.22}\Y{0.18}\Y{0.60}
:::
(tab:essentials.scf.leanscf.dampshift.damp.options)=
:::{flat-table} LeanSCF damping options.
:header-rows: 1
:class: footnotesize

* - Option
  - Default
  - Meaning
* - `CNVDamp`
  - `true`
  - Enables static damping.
* - `DampFac`
  - `0.7`
  - Fraction of the old density mixed into the new density.
* - `DampErr`
  - `0.1`
  - DIIS-error threshold below which damping is turned off.
* - `DampMin`
  - `0.0`
  - Minimum allowed damping factor for algorithms that adjust the damping factor.
* - `DampMax`
  - `0.98`
  - Maximum allowed damping factor for algorithms that adjust the damping factor.
:::

Example:

```orca
%scf
  Damp
    Fac     0.90
    ErrOff  0.03
    Min     0.0
    Max     0.98
  end
end
```

(sec:essentials.scf.leanscf.dampshift.shift)=
#### Level Shifting

Level shifting raises the virtual orbital energies during the diagonalization step. This suppresses excessive occupied--virtual mixing and can prevent state flipping in early iterations. In simple perturbative language the first-order mixing is controlled by denominators of the form

$$
  x_{ai}^{(1)} \approx -\frac{F_{ai}}{\epsilon_a-\epsilon_i+\Delta},
$$ (eqn:essentials.scf.leanscf.dampshift.shift.mixing)

where $\Delta$ is the level shift. Analogously, the program may transform the Fock matrix into the MO basis and shifts the virtual diagonal block by the level shift prior to diagonalization.

Simple keywords:

```orca
! LShift
! NoLShift
```

Input block variables and defaults:

:::{tabularcolumns} \Y{0.22}\Y{0.18}\Y{0.60}
:::
(tab:essentials.scf.leanscf.dampshift.shift.options)=
:::{flat-table} LeanSCF level-shift options.
:header-rows: 1
:class: footnotesize

* - Option
  - Default
  - Meaning
* - `CNVShift`
  - `true`
  - Enables level shifting.
* - `LevelShift` / `LShift`
  - `0.25` Eh
  - Shift applied to the virtual orbital block during stabilization.
* - `ShiftErr`
  - `0.001`
  - DIIS-error threshold below which level shifting is turned off.
* - `SCFMinAllowedGap`
  - `0.1` Eh
  - Minimum allowed HOMO--LUMO gap before conservative fallback behavior is triggered.
:::

Example:

```orca
%scf
  Shift
    Shift   0.5
    ErrOff  0.01
  end
end
```

(sec:essentials.scf.leanscf.diis)=
### DIIS and SOSCF

LeanSCF contains two closely related DIIS families. In ORCA terminology it is useful to distinguish them by the space in which extrapolation is performed:

- **AO-DIIS** is the standard Pulay commutator-DIIS algorithm and the current default. It extrapolates AO Fock matrices and minimizes an AO commutator residual.
- **MO-DIIS** (historically called **KDIIS** in ORCA) extrapolates orbital rotations or rotation angles. It is therefore a DIIS algorithm in the orbital-optimization variables themselves.

Both are serious and useful SCF convergence algorithms. AO-DIIS is the default primarily because its opening game is often a little more forgiving when the initial density is still far from self-consistency. MO-DIIS/KDIIS is a powerful and clean alternative and performs best once the orbital-rotation picture is well behaved.

(sec:essentials.scf.leanscf.diis.aodiis)=
#### AO-DIIS: Commutator DIIS

Direct inversion in the iterative subspace (DIIS) constructs a linear combination of previous Fock matrices such that the residual norm is minimized:

$$
  F_{\mathrm{DIIS}} = \sum_i c_i F_i, \qquad \sum_i c_i = 1.
$$ (eqn:essentials.scf.leanscf.diis.aodiis.extrapolation)

The residual used by AO-DIIS is the AO commutator

$$
  R = F P S - S P F.
$$ (eqn:essentials.scf.leanscf.diis.aodiis.commutator)

DIIS is efficient and robust once the SCF is close enough that the residuals behave approximately linearly. The coefficient-bias parameter `DIISBfac` favors the lowest-energy vector and helps when the DIIS equations become nearly linearly dependent. The default value is 1.05.

The value of `DIISMaxEq` is the maximum number of old Fock matrices to remember. Values of 5--7 are often good. Should standard DIIS not achieve convergence, some experimentation with this parameter can be worthwhile. The start of DIIS is controlled by `DIISStart`, whose default value is 0.2. A different way of controlling the DIIS start is `DIISMaxIt`, which sets the maximum number of cycles after which DIIS starts irrespective of the error value.

Simple keywords:

```orca
! DIIS      # enable AO-DIIS
! NoDIIS    # disable AO-DIIS
! ADIIS     # enable the adaptive/new DIIS policy
! NoADIIS   # keep ordinary DIIS settings
```

Input block variables and defaults:

:::{tabularcolumns} \Y{0.22}\Y{0.18}\Y{0.60}
:::
(tab:essentials.scf.leanscf.diis.aodiis.options)=
:::{flat-table} LeanSCF AO-DIIS options.
:header-rows: 1
:class: footnotesize

* - Option
  - Default
  - Meaning
* - `CNVDIIS`
  - `true`
  - Enables AO-DIIS.
* - `DIISStart`
  - `0.2`
  - DIIS-error threshold for starting DIIS.
* - `DIISMaxIt`
  - `12`
  - Latest iteration at which DIIS is started even if `DIISStart` was not reached.
* - `DIISMaxEq`
  - `5`
  - Maximum number of stored DIIS equations/Fock matrices used by ordinary DIIS.
* - `DIISBfac`
  - `1.05`
  - Bias factor in favor of the lowest-energy DIIS vector.
* - `DIISMaxC`
  - `10.0`
  - Maximum allowed DIIS coefficient magnitude.
* - `DIISAdaptive`
  - `false`
  - Enables adaptive DIIS selection when requested.
:::

`! ADIIS` sets `DIISAdaptive=true` and increases `DIISMaxEq` to 15. This is a more flexible AO-DIIS policy and can be useful when ordinary fixed-history DIIS is too rigid. AO-DIIS usually leads to more regular, smoother, and tighter convergence than the default DIIS. It may, however, get 'trapped' in unproductive plateaus when the starting orbitals are bad.

Example:

```orca
%scf
  DIIS
    Start  0.1
    MaxIt  5
    MaxEq  7
    BFac   1.2
    MaxC   15.0
  end
end
```

(sec:essentials.scf.leanscf.diis.modiis)=
#### MO-DIIS / KDIIS

MO-DIIS, historically called KDIIS in ORCA, applies the DIIS idea directly to orbital rotations rather than to AO Fock matrices. The SCF wave function is updated through an orbital rotation,

$$
  C_{\mathrm{new}} = C\,U(x),
$$ (eqn:essentials.scf.leanscf.diis.modiis.orbitalupdate)

where $x$ denotes the nonredundant rotation-angle parameters. The goal is to drive the orbital gradient

$$
  g_p = \frac{\partial E}{\partial x_p}
$$ (eqn:essentials.scf.leanscf.diis.modiis.gradient)

to zero by extrapolating in the space of these rotation variables. This makes MO-DIIS closely related to the orbital-optimization viewpoint of SCF convergence and to SOSCF-type methods.

In many cases MO-DIIS is superior to AO-DIIS, especially after a reasonable orbital frame has been established. It is not the default mainly because AO-DIIS tends to have a more robust early phase when the initial density and orbital ordering are still poor.

Simple keywords:

```orca
! KDIIS      # enable MO-DIIS / rotation-angle DIIS
! MODIIS     # synonym
! NoKDIIS
! NoMODIIS
```

Important defaults set by the `! KDIIS` simple keyword include:

:::{tabularcolumns} \Y{0.24}\Y{0.20}\Y{0.56}
:::
(tab:essentials.scf.leanscf.diis.modiis.options)=
:::{flat-table} Main MO-DIIS/KDIIS settings selected by the simple keyword.
:header-rows: 1
:class: footnotesize

* - Option
  - Value set by `! KDIIS`
  - Meaning
* - `CNVKDIIS`
  - `true`
  - Enables MO-DIIS/KDIIS.
* - `CNVDIIS`
  - `false`
  - Disables AO-DIIS in favor of MO-DIIS.
* - `CNVSOSCF`
  - `false`
  - Keeps the calculation in the MO-DIIS algorithm rather than switching to SOSCF.
* - `CNVShift`, `CNVDamp`
  - `false`, `false`
  - Turns off the ordinary AO-DIIS opening-game stabilizers.
* - `LevelShift`
  - `0.1`
  - Conservative orbital-energy shift for the MO-DIIS route.
* - `DIISMaxEq`
  - `5`
  - Number of DIIS equations.
* - `DIISStart`
  - `1.0`
  - Startup threshold.
* - `KDIISTransformation`
  - `Cayley`
  - Orbital-update transformation.
* - `KDIISInitialDamping`
  - `1`
  - Initial damping for the MO-DIIS route.
:::

`! NoKDIIS` or `! NoMODIIS` restores the ordinary LeanSCF AO-DIIS/SOSCF defaults. MO-DIIS is available for RHF, UHF and CASSCF wave functions.

(sec:essentials.scf.leanscf.diis.soscf)=
#### SOSCF

SOSCF is an approximately quadratically convergent (quasi-Newton) variant of the SCF procedure. It computes an initial guess to the inverse orbital Hessian and then uses a quasi-Newton update, usually L-BFGS in current ORCA defaults, to improve this inverse Hessian as iterations accumulate.

The basic local step taken by SOSCF is:

$$
  x_{k+1}=x_k-H_k^{-1}g_k.
$$ (eqn:essentials.scf.leanscf.diis.soscf.step)

As the inverse Hessian improves, the calculation enters a superlinear or nearly quadratic regime. The drawback is that SOSCF is a local method. If it is invoked while the orbital gradient is still large, the quadratic model may be poor and the procedure can diverge. Therefore SOSCF is most useful for removing slow DIIS tails, for example when DIIS stalls at an error around $10^{-3}$ or $10^{-4}$. However, SOSCF in ORCA is a robust convergence algorithm. It may oscillate occasionally but almost always will find a stationary point. By default it is engaged after the AO-DIIS procedure has established some initial convergence.

Simple keywords:

```orca
! SOSCF
! NoSOSCF
! SCFLBFGS
! SCFLSR1
! SCFLPowell
! SCFLBofill
```

Input block variables and defaults:

:::{tabularcolumns} \Y{0.22}\Y{0.18}\Y{0.60}
:::
(tab:essentials.scf.leanscf.diis.soscf.options)=
:::{flat-table} LeanSCF SOSCF options.
:header-rows: 1
:class: footnotesize

* - Option
  - Default
  - Meaning
* - `CNVSOSCF`
  - `true`
  - Enables SOSCF availability.
* - `AutoSOSCF`
  - `true`
  - Allows LeanSCF to start SOSCF automatically when appropriate.
* - `SOSCFStart`
  - `0.0033`
  - Gradient/DIIS-error threshold for starting SOSCF.
* - `SOSCFMaxIt`
  - `150`
  - Latest iteration at which SOSCF may start.
* - `SOSCFMaxStep`
  - `0.2`
  - Maximum SOSCF orbital step.
* - `SOSCFHessUp`
  - `LBFGS`
  - Hessian-update formula.  Simple keywords can select `LBFGS`, `LSR1`, `LPowell` or `LBofill`.
* - `RobustSOSCF`
  - `true`
  - Enables robust positive-definite safeguards.
* - `SOSCFBlockDiag`
  - `true`
  - Uses block-diagonal preconditioning/startup where applicable.
:::

For difficult transition-metal calculations, a conservative `SOSCFStart` such as `1e-3` or smaller is often safer than starting SOSCF too early.

(sec:essentials.scf.leanscf.trah)=
```{index} TRAH
```
### TRAH

The **trust-region augmented-Hessian (TRAH)** SCF method is the most robust LeanSCF convergence machinery. It is designed for difficult cases where DIIS, MO-DIIS or SOSCF cannot provide reliable progress. It uses information from the electronic Hessian and controls the orbital step by a trust radius. TRAH is particularly useful for open-shell systems, transition-metal complexes and cases with complex electronic structures. The price to pay for the robustness is that in most of the reasonably well behaved SCF cases, TRAH will take a little more wall-clock time to solution (usually less than a factor of two) but will also usually converge more tightly than first-order methods. Hence, TRAH is the method of choice if robust, tight convergence is desired and is more important than the time taken to solution.

The TRAH-SCF procedure can be activated manually:

```orca
! TRAH
```

or it can be triggered automatically by `AutoTRAH true` in the `%scf` block, which is enabled by default. The simple input keyword `! TRAH` starts TRAH from the beginning and disables the ordinary DIIS/SOSCF convergers. The automatic mode monitors the convergence behavior of the electronic gradient norm. After a minimum number of SCF iterations, `AutoTRAHIter`, the algorithm analyzes the last `AutoTRAHNInter` values of the gradient norm on a logarithmic scale. If the fitted convergence rate is too slow according to `AutoTRAHTol`, the ordinary SCF is stopped and TRAH is initiated from the current orbitals.

This mechanism allows ORCA to switch to the more robust TRAH machinery only when necessary, while avoiding unnecessary overhead for easy calculations. The keyword `! NoTRAH` disables the automatic TRAH fallback.

To disable automatic activation:

```orca
! NoTRAH
```

or

```orca
%scf
  AutoTRAH  false
end
```

As an example, a high-spin $\mathrm{Rh}_{12}^+$ cluster, for which DIIS fails to converge can be treated with TRAH, steadily reducing the gradient norm below $10^{-6}$:

```{figure} ../../images/trah_scf_typical.*
TRAH-SCF gradient norm of a PBE/def2-TZVP calculation for a
$\mathrm{Rh}_{12}^+$ cluster in high-spin configuration
($\mathrm{M_s} = 36$). Structure from Ref. {cite}`Harding2010`.
```

:::{admonition} Practical Notes on TRAH
:class: tip
- Near the solution, TRAH can achieve quadratic convergence.
- In exact arithmetic and absent numerical noise, the trust-region formulation is designed to make reliable progress. If convergence still fails, increase `MaxIter` or tighten numerical thresholds such as grid and integral accuracy.
- Some functionals lack ORCA-native kernels. For such cases, LibXC versions of the functional may be needed for TRAH support.
- TRAH is a robust convergence algorithm, not a substitute for a chemically meaningful starting occupation. For difficult open-shell cases, the electronic state and orbital occupations should still be inspected.
:::

(sec:essentials.scf.leanscf.trah.theory)=
#### Theory

TRAH builds a quadratic model of the SCF energy as a function of orbital rotations $x$:

$$
E(x) = E_0 + g^T x + \frac{1}{2}x^T H x, \qquad \|x\| \le h.
$$ (eqn:essentials.scf.leanscf.trah.theory.model)

Minimizing this model under the trust-region constraint leads to level-shifted Newton equations,

$$
  (H-\mu I)x = -g.
$$ (eqn:essentials.scf.leanscf.trah.theory.shiftednewton)

Instead of solving these equations directly, TRAH solves the scaled augmented-Hessian eigenvalue problem

$$
\begin{pmatrix}
  0 & \alpha g^T \\
  \alpha g & H
\end{pmatrix}
\begin{pmatrix}
  1 \\
  \tilde{x}
\end{pmatrix}
= \mu
\begin{pmatrix}
  1 \\
  \tilde{x}
\end{pmatrix}.
$$ (eqn:essentials.scf.leanscf.trah.theory.augmentedhessian)

The Davidson algorithm is used for iterative diagonalization until the residual norm of the trial step is below `TolFacMicro * ||g||`, but not below `MinTolMicro`. The scaling factor $\alpha$ is adjusted to satisfy the trust-region constraint. In the near-quadratic region TRAH may switch to a Newton-like mode,

$$
  Hx = -g.
$$ (eqn:essentials.scf.leanscf.trah.theory.newton)

(sec:essentials.scf.leanscf.trah.implementation)=
#### Performance and Implementation Details

- TRAH is MPI-parallel and supports large molecules using AO-based Fock and sigma-vector operations.
- It supports `RIJ`, `RIJONX`, `RIJK`, and `RIJCOSX` and is compatible with solvation models such as C-PCM and SMD.
- It is implemented for RHF/RKS and UHF/UKS. ROHF/ROKS are not generally supported by the LeanSCF TRAH implementation.
- Similar to CP-SCF and TD-DFT, gradient and Hessian operations use AO-basis sigma vectors for efficiency.

Grid parameters that can speed up TRAH response-like steps are controlled through the response-grid variables, for example:

```orca
%method
  Z_GridXC    1  # Lebedev grid
  Z_IntAccXC  3.467  # radial grid epsilon parameter
  Z_GridX     1  # Lebedev grid
  Z_IntAccX   3.067  # radial grid epsilon parameter
end
```

These grids are significantly smaller than the SCF COSX and XC grids which leads to the fortunate situation that the micro-iterations are a fair bit faster than the macro-iterations for these contributions.

(sec:essentials.scf.leanscf.trah.orbitalwindow)=
#### Active Orbital Window

TRAH also allows you to optimize only those orbitals that lie inside an active MO window by specifying the first internal and last virtual MO:
```orca
%scf
  FirstInternal 3
  LastVirtual 8
end
```
All other orbitals are then set by orbitals given by the [initial guess](sec:essentials.initialguess).

Note that [unrestricted SCF](sec:modelchemistries.hftype) calculations take the same window for both alpha and beta MOs.

(sec:essentials.scf.leanscf.trah.keywords)=
#### Keywords

Input block variables and defaults:


Simple keywords:

```orca
! TRAH       # run TRAH from the beginning
! NoTRAH     # disable automatic TRAH fallback
! DIISTRAH   # AO-DIIS opening followed by automatic TRAH
! AODIISTRAH # synonym for DIISTRAH
! KDIISTRAH  # MO-DIIS opening followed by automatic TRAH
! MODIISTRAH # synonym for KDIISTRAH
! NoTRAHRANDOMIZE
```

:::{tabularcolumns} \Y{0.22}\Y{0.18}\Y{0.60}
:::
(tab:essentials.scf.leanscf.trah.keywords.auto)=
:::{flat-table} AutoTRAH options.
:header-rows: 1
:class: footnotesize

* - Option
  - Default
  - Meaning
* - `AutoTRAH`
  - `true`
  - Enables automatic TRAH fallback.
* - `AutoTRAHTol`
  - `1.125`
  - Log-slope criterion for insufficient gradient decrease.
* - `AutoTRAHIter`
  - `50`
  - First iteration at which AutoTRAH monitoring may trigger.
* - `AutoTRAHNInter`
  - `10`
  - Number of iterations used for the convergence-rate fit.
* - `AutoTRAHForceStartIter`
  - `10000`
  - Iteration at which TRAH is force-started.
* - `TRAHStart` / `StartGrad`
  - `1e-16`
  - Gradient threshold for AutoTRAH start.
:::

:::{tabularcolumns} \Y{0.22}\Y{0.20}\Y{0.58}
:::
(tab:essentials.scf.leanscf.trah.keywords.options)=
:::{flat-table} Main `%scf trah ... end` options.
:header-rows: 1
:class: footnotesize

* - Option
  - Default
  - Meaning
* - `MaxRed`
  - `24`
  - Maximum number of Davidson microiterations / maximum reduced-space dimension.
* - `MaxRej` / `MaxReject`
  - implementation default
  - Maximum number of rejected macro steps.
* - `NStart`
  - `2`
  - Number of Davidson start vectors.  At least two are recommended.
* - `TolFacMicro`
  - `0.1`
  - Microiteration convergence factor; target is approximately `TolFacMicro * ||G||`.
* - `MinTolMicro`
  - `1e-2`
  - Minimum accuracy of the microiterations.
* - `QuadRegionStart`
  - `1e-4`
  - Start Newton--Raphson behavior when `||G||` is below this value.
* - `TRadius`
  - `0.4`
  - Initial trust radius.
* - `HessRoot`
  - implementation default
  - Augmented-Hessian root to follow.
* - `AlphaMin`, `AlphaMax`
  - `0.1`, `1000.0`
  - Lower and upper bounds of the gradient-scaling parameter.
* - `QCAlg`
  - `AH`
  - Quadratic-convergence algorithm, `AH` or `NR`.
* - `StepLenAlg`
  - implementation default
  - Trust-step length algorithm, `Bisection` or `Brent`.
* - `Randomize`
  - `true`
  - Adds white noise to Davidson start vectors.
* - `PseudoRand`
  - `false`
  - Uses pseudo-random numbers for reproducibility.
* - `MaxNoise`
  - `1e-2`
  - Maximum random-number magnitude.
* - `TRAHX`
  - implementation default
  - Uses COSX-like machinery in the TRAH microiterations when applicable.
* - `OrbUpdate`
  - `Taylor`
  - Orbital update algorithm, `Taylor` or `Cayley`.
* - `InactiveMOs`
  - `Canonical`
  - Treatment of inactive MOs, `Canonical` or `NotSet`.
* - `Precond`
  - `Diag`
  - Preconditioner type, `Diag`, `Full` or `None`.
* - `PreconMaxRed`
  - `250`
  - Maximum dimension of the full Hessian used for preconditioning.
* - `StartIter`
  - `AutoTRAHForceStartIter`
  - Force-start iteration as accepted inside the `%scf trah` block.
* - `StartGrad`
  - `AutoTRAHStart`
  - Force-start gradient threshold as accepted inside the `%scf trah` block.
:::

A compact example is:

```orca
%scf
  AutoTRAH  true

  trah
    MaxRed           24
    NStart           2
    TolFacMicro      0.1
    MinTolMicro      1.e-2
    QuadRegionStart  1.e-4
    TRadius          0.4
    AlphaMin         0.1
    AlphaMax         1000.0
    Randomize        true
    PseudoRand       false
    MaxNoise         1.e-2
    OrbUpdate        Taylor
    InactiveMOs      Canonical
    Precond          Diag
    PreconMaxRed     250
  end

  TolG      1.e-6
end
```

`Precond = Full` uses the exact Hessian for a subset of important MO pairs, improving convergence for small RHF/UHF systems. It is not necessarily advantageous for large molecules or DFT calculations. For the full preconditioner, RI and an auxiliary `/C` basis must be available.


(sec:essentials.scf.leanscf.specialfeatures)=
### Special Features

The following features are tied to the LeanSCF infrastructure. They are listed here because they influence SCF convergence and orbital occupations, even though they are not themselves general-purpose convergence algorithms.

(sec:essentials.scf.leanscf.specialfeatures.finitetemp)=
```{index} FT-DFT, Fermi Smearing
```
#### Finite Temperature SCF Calculations

:::{warning}
This feature only works with LeanSCF.
:::

A finite electronic temperature can be used to apply Fermi-like occupation-number smearing over the orbitals of the system. This may help convergence in very small-gap or nearly metallic situations. Through the smearing, electrons are distributed according to Fermi statistics among the available orbitals. The chemical potential is determined by the condition that the total number of electrons remains correct.

The occupations are

$$
  n_p = \frac{1}{1+\exp[(\epsilon_p-\mu)/(k_B T)]},
$$ (eqn:essentials.scf.leanscf.specialfeatures.finitetemp.occupations)

where $\mu$ is the chemical potential. Gradients can be computed in the presence of occupation-number smearing.

Example:

```orca
%scf
  SmearTemp  5000  # electronic ``temperature'' in Kelvin
end
```

Input block variables and defaults:

:::{tabularcolumns} \Y{0.23}\Y{0.17}\Y{0.60}
:::
(tab:essentials.scf.leanscf.specialfeatures.finitetemp.options)=
:::{flat-table} Finite-temperature SCF options.
:header-rows: 1
:class: footnotesize

* - Option
  - Default
  - Meaning
* - `SmearTemp`
  - `0.0`
  - Electronic smearing temperature in Kelvin.  Zero disables smearing.
* - `SmearTempMin`
  - `0.0`
  - Minimum smearing temperature used when annealing is active.
* - `DoAnnealing`
  - `false`
  - Enables cooling of the electronic temperature during the SCF.
* - `AnnealThresh`
  - `1.0`
  - Energy threshold for beginning the cooling process.
* - `ReduceEThresh`
  - `false`
  - Reduces the cooling threshold during the SCF.
:::

:::{note}
Finite-temperature SCF, fractional occupation numbers and FOD analysis cannot be used together with SOSCF methods.
:::

(sec:essentials.scf.leanscf.specialfeatures.fracocc)=
```{index} Fractional Occupation
```
#### Fractional Occupation Numbers

:::{warning}
This feature only works with LeanSCF.
:::

Only a basic implementation of fractional occupation numbers is presently provided. It is meant to deal with orbitally degenerate states in UHF/UKS calculations. Mainly it was implemented to avoid symmetry breaking in DFT calculations on orbitally degenerate molecules and atoms. The program checks the orbital energies of the initial guess orbitals, finds degenerate sets and averages the occupation numbers among them. Currently the criterion for degenerate orbitals is $10^{-3}$ Eh.

The fractional occupation option is invoked by:

```orca
%scf
  FracOcc  true
end
```

Input block variables and defaults:

:::{tabularcolumns} \Y{0.23}\Y{0.17}\Y{0.60}
:::
(tab:essentials.scf.leanscf.specialfeatures.fracocc.options)=
:::{flat-table} Fractional-occupation options.
:header-rows: 1
:class: footnotesize

* - Option
  - Default
  - Meaning
* - `FracOcc`
  - `false`
  - Enables automatic fractional occupations for degenerate UHF/UKS orbitals.
:::

The power of fractional occupation numbers goes far beyond what is presently implemented in the program, and future releases may make more use of them. The program prints a warning whenever it uses fractional occupation numbers. The fractionally occupied orbitals should be checked to ensure they are actually the intended ones.

:::{note}
Using `GuessMode = CMatrix` will cause problems because there are no orbital energies for the initial guess orbitals. The program will then average over all orbitals, which is usually meaningless.
:::

(sec:essentials.scf.leanscf.specialfeatures.localscf)=
```{index} Local SCF, LSCF
```
#### Local SCF Method

:::{warning}
This feature only works with LeanSCF.
:::

The Local SCF (LSCF) method developed by X. Assfeld and J.-L. Rivail {cite}`LSCF` allows single-determinant wavefunctions to be optimized while keeping selected orbitals frozen, i.e. unchanged, while all orbitals still fulfill the orthogonality requirements. The LSCF method may be applied to unrestricted Hartree--Fock or DFT calculations.

The use of the LSCF method consists of selecting the set of orbitals to freeze during the SCF process according to the guess orbitals of the calculation. The selection is done with the `LSCFalpha` and/or `LSCFbeta` keywords in the `%scf` block for alpha and beta orbitals, respectively. Intervals are used to define the selection, and one may use up to five intervals.

In the example below, `LSCFalpha 0,1,4,4,10,12` freezes alpha orbitals 0--1, orbital 4, and orbitals 10--12. Similarly, `LSCFbeta 0,3,5,5` freezes beta orbitals 0--3 and orbital 5.

```orca
%scf
  LSCFalpha  0,1,4,4,10,12
  LSCFbeta   0,3,5,5
end
```

Input block variables and defaults:

:::{tabularcolumns} \Y{0.24}\Y{0.22}\Y{0.54}
:::
(tab:essentials.scf.leanscf.specialfeatures.localscf.options)=
:::{flat-table} Local-SCF options.
:header-rows: 1
:class: footnotesize

* - Option
  - Default
  - Meaning
* - `LSCFalpha`
  - `0` followed by `-1`
  - Alpha-orbital intervals to freeze.
* - `LSCFbeta`
  - `0` followed by `-1`
  - Beta-orbital intervals to freeze.
:::

The energy of frozen orbitals is meaningless because they are not eigenfunctions of the Fockian. During the LSCF process, the energy of occupied frozen orbitals is artificially defined as the lowest occupied orbital energy of the guess orbitals minus 1000 Eh. For virtual frozen orbitals, the energy is defined as the highest virtual orbital energy plus 1000 Eh. Thus occupied frozen orbitals are sorted at the beginning of the orbital distribution and virtual frozen orbitals at the end.

(sec:essentials.scf.leanscf.specialfeatures.deltascf)=
#### Delta-SCF and MOM-Related Calculations

Delta-SCF is an occupation-controlled SCF procedure rather than a general convergence accelerator. It is mentioned here because it changes the recommended convergence strategy. The simple keyword `! DeltaSCF` activates the Delta-SCF machinery, disables automatic TRAH, removes level shifting by default and allows negative or very small gaps by setting a very permissive minimum allowed gap. It also selects an SOSCF Hessian update suitable for the constrained/excited-state optimization.

The relevant `%scf` variables include `DeltaSCF`, `DoMOM`, `PMOM`, `AverageOcc`, `KeepInitialRef`, `SetAlpha`, `SetBeta`, `RemoveAlpha`, `RemoveBeta`, `IonizeAlpha`, `IonizeBeta`, and the corresponding occupation constraints. The detailed Delta-SCF input conventions are documented with the excited-state/Delta-SCF material elsewhere in {numref}`sec:spectroscopyproperties.deltascf`.

Here the main practical point is that Delta-SCF changes the state-following problem: convergence of the SCF equations and preservation of the intended occupation pattern must both be checked.

(sec:essentials.scf.smartscf)=
```{index} SmartSCF
```
## SmartSCF

SmartSCF is an adaptive SCF driver with several layers of solvers that each are monitored and have their own troubleshooting machinery. SmartSCF uses the same energy, density and Fock-matrix machinery as LeanSCF, but it owns separate AO-DIIS, MO-DIIS/KDIIS, BFGS/BDIIS and AH/NR optimizers. Its various layers can therefore be combined without mixing their histories with the corresponding LeanSCF machinery.

The SmartSCF solver-selection policy is taken exclusively from the `Smart*` fields described below. In particular, SmartSCF does **not** inherit the LeanSCF solver-selection flags `CNVDIIS`, `CNVSOSCF`, `CNVTRAH`, `CNVNRSCF`, `AutoTRAH`, `SOSCFStart` or `NRSCFStart`. The ordinary damping and level-shift controls are different: `CNVDamp`, `DampFac`, `CNVShift` and `LevelShift` may still supply numerical stabilization parameters for SmartSCF opening steps, but they do not select a LeanSCF converger inside SmartSCF.

(sec:essentials.scf.smartscf.input)=
### Simple Input Presets

The simple keywords are presets: each one writes a complete or partial set of `Smart*` fields before the `%scf` block is processed. They are therefore not all equivalent to setting only `CNVSmartSCF=true`. For custom combinations it is clearer to select one simple preset and then override individual controls in `%scf`.

:::{tabularcolumns} \Y{0.25}\Y{0.30}\Y{0.45}
:::
(tab:essentials.scf.smartscf.input.presets)=
:::{flat-table} SmartSCF simple-input presets.
:header-rows: 1
:class: footnotesize

* - Simple keyword
  - Effective SmartSCF route
  - Important preset values
* - `SmartSCF`, `SmartSCF(DIIS)`, `SmartSCF(AODIIS)`
  - Full-diagonalization opening followed by adaptive AO-DIIS.
  - Enables `SmartDIIS` and `SmartAODIIS`; disables MO-DIIS, BFGS,
    BDIIS and AH/NR.
* - `SmartSCF(MODIIS)`, `SmartSCF(KDIIS)`, `SmartSCF(MO-DIIS)`
  - Mixed AO-DIIS and MO-DIIS/KDIIS.
  - Enables both AO-DIIS and MO-DIIS; MO-DIIS takes over from AO-DIIS. Disables BFGS, BDIIS and AH/NR.
    AO-DIIS remains available as the opening solver and fallback.
* - `SmartSCF(BFGS)`
  - AO-DIIS followed by BFGS with BDIIS acceleration.
  - Disables MO-DIIS and AH/NR; sets `SmartBFGSStart=1e-4`.
* - `SmartSCF(AODIIS-BFGS)`, `SmartSCF(AODIIS/BFGS)`,
    `SmartSCF(AO-DIIS-BFGS)`, `SmartSCF(AO-DIIS/BFGS)`
  - AO-DIIS followed by BFGS with BDIIS acceleration.
  - Equivalent to `SmartSCF(BFGS)` in the current implementation.
* - `SmartSCF(MODIIS-BFGS)`, `SmartSCF(MODIIS/BFGS)`,
    `SmartSCF(KDIIS-BFGS)`, `SmartSCF(KDIIS/BFGS)`,
    `SmartSCF(MO-DIIS-BFGS)`, `SmartSCF(MO-DIIS/BFGS)`
  - Initial opening step, then explicit MO-DIIS/KDIIS,
    followed by BFGS with BDIIS acceleration.
  - Disables AO-DIIS and AH/NR; sets `SmartBFGSStart=1e-4`.
* - `SmartSCF(AUTO)`
  - AO-DIIS, MO-DIIS/KDIIS and BFGS/BDIIS, with automatic AH fallback.
  - Sets `SmartSecondOrderMode=1`; this mode is experimental.
* - `SmartSCF(AH)`
  - AO-DIIS followed by an explicit augmented-Hessian finalizer.
  - Disables MO-DIIS, BFGS and BDIIS; sets
    `SmartSecondOrderMode=2` and `SmartSOStart=3.33e-4`.
* - `SmartSCF(NR)`
  - AO-DIIS and MO-DIIS/KDIIS followed by an explicit
    Newton--Raphson finalizer.
  - Disables BFGS and BDIIS; sets `SmartSecondOrderMode=3` and
    `SmartSOStart=3.33e-4`.
* - `LeanSCFStart`
  - Start in LeanSCF and hand the current orbitals to SmartSCF.
  - Sets `SmartHandover=true`, `SmartHandoverThresh=3.33e-2` and
    enables AO-DIIS and MO-DIIS.  It does not reset the current BFGS,
    BDIIS or second-order fields; with otherwise untouched block
    defaults, BFGS/BDIIS remain enabled and the second-order mode is off.
* - `Lean2AH`
  - Start in LeanSCF and hand over directly to the pure SmartSCF AH
    finalizer.
  - Uses `SmartHandoverThresh=1e-4`, `SmartSOStart=5e-4` and
    `SmartSecondOrderMode=2`; disables all SmartSCF DIIS, MO-DIIS,
    BFGS and BDIIS stages.
* - `NoSmartSCF`
  - Disable SmartSCF.
  - Return solver selection to the ordinary LeanSCF machinery.
:::

:::{important}
The raw block

```orca
%scf
  CNVSmartSCF  true
end
```

does not apply the `! SmartSCF` preset. All unspecified SmartSCF fields retain their user-facing defaults. Consequently, the raw block above enables AO-DIIS, MO-DIIS, BFGS and BDIIS, with no AH/NR mode. Use the stage-selection flags explicitly when constructing a solver in `%scf`.
:::

(sec:essentials.scf.smartscf.stageselection)=
### SmartSCF Stage Selection

:::{tabularcolumns} \Y{0.24}\Y{0.18}\Y{0.58}
:::
(tab:essentials.scf.smartscf.stageselection.stages)=
:::{flat-table} Canonical SmartSCF stage-selection options.
:header-rows: 1
:class: footnotesize

* - Option
  - User-facing default
  - Meaning
* - `CNVSmartSCF`
  - `false`
  - Enables the SmartSCF driver.
* - `SmartDIIS`
  - `true`
  - Global permission flag for the SmartSCF first-order DIIS family.
    If it is false, both `SmartAODIIS` and `SmartMODIIS` are disabled
    irrespective of their individual values.
* - `SmartAODIIS`
  - `true`
  - Enables AO-Fock/commutator DIIS when `SmartDIIS=true`.
* - `SmartMODIIS`
  - `true`
  - Enables orbital-rotation MO-DIIS/KDIIS when `SmartDIIS=true`.
* - `SmartBFGS`
  - `true`
  - Enables the SmartSCF BFGS/SOSCF layer.  Explicit AH or NR mode
    disables BFGS during the option transfer even if this flag is true.
* - `SmartBDIIS`
  - `true`
  - Enables DIIS acceleration of BFGS/SOSCF steps.  It is effective
    only when BFGS itself is active.
* - `SmartSecondOrderMode` / `SmartSOMode`
  - `0`
  - Selects no second-order solver (`0`), automatic AH (`1`), explicit
    AH (`2`) or explicit NR (`3`).
:::

The canonical names above are recommended in new input files. The accepted compatibility aliases are:

:::{tabularcolumns} \Y{0.38}\Y{0.62}
:::
(tab:essentials.scf.smartscf.stageselection.aliases)=
:::{flat-table} SmartSCF solver-selection aliases.
:header-rows: 1
:class: footnotesize

* - Canonical option
  - Accepted aliases
* - `SmartAODIIS`
  - `SmartAODIISSCF`
* - `SmartMODIIS`
  - `SmartKDIIS`, `SmartMODIISSCF`, `SmartKDIISSCF`
* - `SmartBDIIS`
  - `SmartBFGSDIIS`
* - `SmartSecondOrderMode`
  - `SmartSOMode`
:::

(sec:essentials.scf.smartscf.opening)=
### SmartSCF Opening Game and AO-DIIS

SmartSCF AO-DIIS uses the AO commutator residual

$$
  R=FPS-SPF,
$$ (eqn:essentials.scf.smartscf.opening.commutator)

but surrounds ordinary Pulay extrapolation with an explicit opening and monitoring policy. The rough opening game can use damped or undamped full-diagonalization steps (`FDMP` and `FDII`). The orbital mixing in these steps is protected by the first-order coefficient condition

$$
  \left|\frac{F_{ai}}{\epsilon_a-\epsilon_i+\Delta}\right|
  \le c_{\max},
$$ (eqn:essentials.scf.smartscf.opening.firstordercoefficient)

where `SmartMax1stOrderCoeff` supplies $c_{\max}$. SmartSCF adjusts the level shift $\Delta$ when necessary so that excessive occupied--virtual mixing and orbital flipping are avoided.

:::{tabularcolumns} \Y{0.24}\Y{0.18}\Y{0.58}
:::
(tab:essentials.scf.smartscf.opening.controls)=
:::{flat-table} SmartSCF AO-DIIS, monitoring and opening controls.
:header-rows: 1
:class: footnotesize

* - Option
  - Default
  - Meaning
* - `SmartDIISMaxEq` / `SmartDIISMaxDim`
  - `15`
  - Maximum number of AO-DIIS equations used in one extrapolation.
    The internal stored history is allocated as twice this value.
* - `SmartDIISBFac`
  - `1.05`
  - Bias factor in favor of the lowest-energy Pulay vector.  This is an
    alias for the common low-level `DIISBfac` field; it is not stored
    separately for SmartSCF.
* - `SmartDIISMaxC`
  - `10.0`
  - Maximum allowed Pulay coefficient magnitude.  This is an alias for
    the common low-level `DIISMaxC` field and is also used as the
    MO-DIIS maximum coefficient.
* - `SmartMax1stOrderCoeff`
  - `0.1`
  - Maximum first-order occupied--virtual coefficient used by the
    automatic level-shift safeguards in opening and MO-DIIS steps.
* - `SmartMonitor`
  - `true`
  - Enables SmartSCF convergence monitoring, policy changes and status
    diagnostics.
* - `SmartResetFreq` / `SmartDirectResetFreq`
  - `25`
  - Frequency of full Fock rebuilds in an incremental/direct sequence.
    A value of `1` disables incremental updating and requests a full
    build every cycle.  Values below `1` are reset to `1`.
* - `SmartConvCheckMode`
  - `Gradient`
  - Selects the SmartSCF convergence criteria.  The thresholds are the
    ordinary `%scf` values `TolE`, `TolErr` and `TolG`.
:::

The SmartSCF convergence modes have the following meanings:

:::{tabularcolumns} \Y{0.25}\Y{0.75}
:::
(tab:essentials.scf.smartscf.opening.convergencechecks)=
:::{flat-table} SmartSCF convergence-check modes.
:header-rows: 1
:class: footnotesize

* - Mode
  - Required criteria
* - `All`
  - Energy change, AO-DIIS error and orbital gradient.
* - `Energy`
  - Energy change only.
* - `Gradient`
  - Orbital gradient only; this is the production default.
* - `Sloppy`
  - Energy change and orbital gradient.
:::

The one-electron-energy convergence check used by some LeanSCF paths is not enabled by SmartSCF. The default gradient-centered mode is the recommended choice because a small energy change alone does not prove that the orbitals are stationary.

(sec:essentials.scf.smartscf.modiis)=
```{index} MO-DIIS, KDIIS
```
### MO-DIIS / KDIIS

MO-DIIS, historically called KDIIS in ORCA, extrapolates orbital rotations rather than AO Fock matrices. The wavefunction is updated as

$$
  C_{\mathrm{new}}=C\,U(x),
$$ (eqn:essentials.scf.smartscf.modiis.orbitalupdate)

and the Pulay vectors are constructed in the common-reference orbital-rotation coordinates $x$. Safety checks are applied to the incremental predictor displacement

$$
  \Delta x=x_{\mathrm{DIIS}}-x_{\mathrm{current}},
$$ (eqn:essentials.scf.smartscf.modiis.increment)

not to the absolute common-reference coordinate. In the normal mixed AO-DIIS/MO-DIIS policy, AO-DIIS remains available as an opening solver and fallback if an MO-DIIS proposal is rejected.

:::{tabularcolumns} \Y{0.28}\Y{0.16}\Y{0.56}
:::
(tab:essentials.scf.smartscf.modiis.controls)=
:::{flat-table} SmartSCF MO-DIIS/KDIIS controls.
:header-rows: 1
:class: footnotesize

* - Canonical option
  - Default
  - Meaning and accepted aliases
* - `SmartMODIISMaxEq`
  - `6`
  - Maximum MO-DIIS history length.  Aliases:
    `SmartKDIISMaxEq`, `SmartMODIISMaxDim`, `SmartKDIISMaxDim`.
* - `SmartMODIISMinEq`
  - `3`
  - Minimum number of vectors before ordinary MO-DIIS extrapolation.
    Aliases: `SmartKDIISMinEq`, `SmartMODIISMinDim`,
    `SmartKDIISMinDim`.
* - `SmartMODIISStartIter`
  - `3`
  - Earliest macroiteration at which MO-DIIS may start.  Alias:
    `SmartKDIISStartIter`.
* - `SmartMODIISCollect`
  - `3.33e-2`
  - Begin collecting MO-DIIS vectors when either the DIIS-error or
    orbital-gradient trigger enters this region.  Alias:
    `SmartKDIISCollect`.
* - `SmartMODIISStart`
  - `1.0e-2`
  - Allow MO-DIIS proposals when either the DIIS-error or
    orbital-gradient trigger enters this region.  Alias:
    `SmartKDIISStart`.
* - `SmartMODIISSemiCanon`
  - `true`
  - Establish a semicanonical startup gauge for the common-reference
    rotation coordinates.  Aliases: `SmartKDIISSemiCanon`,
    `SmartMODIISSemiCanonical`, `SmartKDIISSemiCanonical`.
* - `SmartMODIISAdaptive`
  - `true`
  - Enables adaptive removal of unproductive or nearly dependent
    Pulay vectors.  Aliases: `SmartKDIISAdaptive`,
    `SmartMODIISAdapt`, `SmartKDIISAdapt`.
:::

Collection and launch use an **either/or** policy: the corresponding DIIS-error or gradient threshold is sufficient; both do not have to be satisfied. The normal production settings use the Kollmar $\theta$-plus-update step, automatic level shifting and adaptive vector dropping. `SmartMax1stOrderCoeff` controls the primary component cap, while `SCFMinAllowedGap` supplies a denominator floor for pathological zero or very small gaps.

An explicit MO-DIIS opening is selected by `SmartMODIIS=true` together with `SmartAODIIS=false`. In that special case the transfer routine deliberately overrides the ordinary MO-DIIS startup thresholds: the first macroiteration still generates a physical FDMP/full-diagonalization point, and the one-point Kollmar update may start from the following iteration. Thus `SmartMODIISStartIter`, `SmartMODIISMinEq`, `SmartMODIISCollect` and `SmartMODIISStart` do not retain their ordinary meanings in this explicit-opening mode. The combined `SmartSCF(MODIIS-BFGS)` family of simple keywords selects this route; `SmartSCF(MODIIS)` does not, because that preset deliberately keeps AO-DIIS enabled.

(sec:essentials.scf.smartscf.bfgs)=
### BFGS/SOSCF and BDIIS

The SmartSCF BFGS layer is a local quasi-Newton accelerator not unlike SOSCF in LeanSCF. It begins collecting step/gradient pairs before it is allowed to take step control,

$$
  s_k=x_{k+1}-x_k, \qquad y_k=g_{k+1}-g_k,
$$ (eqn:essentials.scf.smartscf.bfgs.secant)

and uses these secant pairs to improve an approximate inverse orbital Hessian. This separation between **collection** and **start** gives the local Hessian model time to mature before BFGS is trusted.

BDIIS is a separate accelerator for BFGS/SOSCF steps in which DIIS is used to extrapolate BFGS proposed steps. `SmartBDIIS` does not turn on BFGS by itself; it is effective only when `SmartBFGS=true` and no explicit AH/NR mode has suppressed BFGS. It often significantly improves the stability and convergence rate of BFGS.

:::{tabularcolumns} \Y{0.25}\Y{0.17}\Y{0.58}
:::
(tab:essentials.scf.smartscf.bfgs.controls)=
:::{flat-table} SmartSCF BFGS/BDIIS controls.
:header-rows: 1
:class: footnotesize

* - Option
  - Default
  - Meaning
* - `SmartBFGSCollect`
  - `3.33e-3`
  - Orbital-gradient threshold for collecting BFGS secant information.
    The transferred DIIS-error collection threshold is three times this
    value.
* - `SmartBFGSStart` / `SmartSOSCFStart`
  - `1.0e-4`
  - Value transferred to both the BFGS gradient and DIIS-error launch
    thresholds.
* - `SmartSubMatrixBFGS`
  - `true`
  - Initializes the BFGS inverse-Hessian model from an explicit active
    occupied--virtual Hessian submatrix when the required RI
    infrastructure is available.
* - `SmartSubMatrixNocc`
  - `20`
  - Maximum number of occupied orbitals in the active-submatrix window.
* - `SmartSubMatrixNvirt`
  - `50`
  - Maximum number of virtual orbitals in the active-submatrix window.
* - `SmartMaxBFGSLineSearches`
  - `3`
  - Maximum number of BFGS escape/troubleshooting line searches.
    Aliases: `SmartMaxBFGSLineSearch`, `SmartBFGSMaxLS`,
    `SmartBFGSMaxLineSearch`.
* - `SmartCampKing`
  - `true`
  - Enables the Camp--King troubleshooting step.
:::

The transferred production settings use a BFGS history of 15 vectors, a minimum history of two, an earliest start iteration of three and a BDIIS history of 15. These low-level dimensions are currently fixed and have no separate `%scf` keyword. The active-submatrix model can require a significant temporary RI transformation. Reduce `SmartSubMatrixNocc` and `SmartSubMatrixNvirt`, or disable `SmartSubMatrixBFGS`, if this startup is too demanding.

(sec:essentials.scf.smartscf.bfgs.repair)=
#### BFGS Probation, Repair, and First-Order Relaunch

BFGS is deliberately probationary because it is significantly less robust than DIIS. During its initial steps, SmartSCF retains enough first-order state to return to the available DIIS path if the quasi-Newton model is not reliable. Only after BFGS has survived probation does the standard mixed policy retire AO-DIIS.

A BFGS or BDIIS proposal is protected by step-size controls and a local line search. If the proposal raises the gradient norm, SmartSCF restores the pre-step orbitals, scans shorter steps and accepts only a point that satisfies the local improvement policy. Repeated failures reduce the admissible BFGS step. If the line-search limit is reached, BFGS is disabled for the remainder of that SCF and control returns to an available first-order solver. In the standard AO-DIIS/BFGS presets this means an explicit AO-DIIS relaunch; in an explicit MO-DIIS opening there may be no AO-DIIS stage to relaunch.

Typical diagnostics include

```text
SmartSCF policy: BFGS line-search limit reached; killing BFGS and relaunching DIIS
SmartSCF BFGS model failure: resetting BFGS and reactivating AO-DIIS
```

This behavior is intentional: BFGS is a powerful local accelerator, but it is not allowed to trap the calculation if its local Hessian model is wrong.

(sec:essentials.scf.smartscf.bfgs.campking)=
#### Camp--King Rescue Step

The `SmartCampKing` option enables a plateau-breaking rescue step. The Camp--King construction moves along a controlled path from the current orbitals toward the orbitals obtained by diagonalizing the current Fock matrix. SmartSCF constructs a Cayley rotation path

$$
  C(\alpha)=C_0\,U(\alpha K), \qquad 0\leq\alpha\leq1,
$$ (eqn:essentials.scf.smartscf.bfgs.campking.path)

where $K$ connects the two orbital frames. The full endpoint is tested first. If it is not useful, shorter points are scanned and only an improving point is accepted. Otherwise the original orbitals are restored.

Camp--King is a rescue policy, not the normal convergence algorithm. It may be used after a relaunched DIIS sequence stalls or before a local BFGS model is rebuilt. If the rescue is not useful, SmartSCF may return control to the caller rather than apply the same unproductive repair repeatedly.

(sec:essentials.scf.smartscf.ahnr)=
### Augmented-Hessian and Newton--Raphson Finalizers

SmartSCF implements augmented-Hessian (AH) and Newton--Raphson (NR) steps as local convergence finalizers. Unlike LeanSCF TRAH, these methods are not intended as globally convergent opening solvers. They are launched in the near-quadratic tail, where one successful AH or NR macrostep can remove a long DIIS tail and produce a tightly stationary wavefunction. AH is normally preferred over pure NR.

The AH finalizer solves the local augmented eigenvalue problem

$$
\begin{pmatrix}
0 & g^T \\
g & H
\end{pmatrix}
\begin{pmatrix}
1 \\
x
\end{pmatrix}
=\lambda
\begin{pmatrix}
1 \\
x
\end{pmatrix},
$$ (eqn:essentials.scf.smartscf.ahnr.augmentedhessian)

whereas NR solves the projected response equation

$$
  Hx=-g.
$$ (eqn:essentials.scf.smartscf.ahnr.newton)

Both are implemented as Krylov micro-solvers. SmartSCF can construct an explicit Hessian submatrix in a small occupied/virtual window. Its eigenpairs supply the startup vector and block preconditioner. Output such as

```text
AH active-submatrix spectrum: min= ... max= ... nneg=... nsmall=...
```

reports whether the local model is positive and well conditioned.

(sec:essentials.scf.smartscf.ahnr.somodeselection)=
#### Second-Order Mode Selection

:::{tabularcolumns} \Y{0.24}\Y{0.28}\Y{0.48}
:::
(tab:essentials.scf.smartscf.ahnr.somodeselection.modes)=
:::{flat-table} SmartSCF second-order modes and accepted values.
:header-rows: 1
:class: footnotesize

* - Mode
  - Accepted values
  - Meaning
* - No second order
  - `0`, `Off`, `None`, `No`, `SmartSOOff`
  - Do not launch AH or NR.
* - Automatic AH
  - `1`, `Auto`, `SmartSOAuto`
  - Enable experimental automatic AH fallback.  BFGS remains available.
* - Explicit AH
  - `2`, `AH`, `SmartSOAH`, `SmartSOTRAH`
  - Enable the explicit AH finalizer and suppress BFGS.
* - Explicit NR
  - `3`, `NR`, `NRSCF`, `SmartSONR`, `SmartSONRSCF`
  - Enable the explicit NR finalizer and suppress BFGS.
:::

:::{warning}
`SmartSOTRAH` and `SmartTRAHStart` are historical SmartSCF aliases for its AH finalizer. They do **not** select LeanSCF TRAH. The bare value `TRAH` is deliberately not accepted for `SmartSecondOrderMode`, because it would interfere with the separate `%scf trah... end` input block. Use `AH` in new SmartSCF input files.
:::

Simple keywords:

```orca
! SmartSCF(AH)
! SmartSCF(NR)
! SmartSCF(AUTO)
```

:::{tabularcolumns} \Y{0.27}\Y{0.17}\Y{0.56}
:::
(tab:essentials.scf.smartscf.ahnr.somodeselection.controls)=
:::{flat-table} SmartSCF AH/NR controls.
:header-rows: 1
:class: footnotesize

* - Canonical option
  - Default
  - Meaning and accepted aliases
* - `SmartSecondOrderMode`
  - `0`
  - Selects the mode listed above.  Alias: `SmartSOMode`.
* - `SmartSOStart`
  - `5.0e-4`
  - Value transferred to both the DIIS-error and gradient launch
    thresholds for AH/NR.  Aliases: `SmartAHStart`, `SmartNRStart`,
    `SmartTRAHStart`, `SmartNRSCFStart`.
* - `SmartTrustRadius`
  - `5.0e-3`
  - Initial trust radius for AH/NR trial steps.
* - `SmartMaxSOSteps`
  - `3`
  - Maximum number of unproductive second-order macrosteps before the
    finalizer is abandoned.  Alias: `SmartMaxAHSteps`.
* - `SmartSubMatrixSO`
  - `true`
  - Enables active-submatrix startup and preconditioning for AH/NR.
* - `SmartSubMatrixNocc`
  - `20`
  - Maximum number of occupied orbitals in the shared active window.
* - `SmartSubMatrixNvirt`
  - `50`
  - Maximum number of virtual orbitals in the shared active window.
:::

The general block default is `SmartSOStart=5e-4`. The explicit simple keywords `! SmartSCF(AH)` and `! SmartSCF(NR)` overwrite it with `3.33e-4`; `! Lean2AH` uses `5e-4` so that the handed-over point enters the finalizer reliably.

(sec:essentials.scf.smartscf.ahnr.sofallback)=
#### Second-Order Fallback and Second Chances

AH and NR are local "finalizers". If they behave correctly, they will cut a potentially long DIIS or BFGS tail short to one- or two macroiterations and will deliver tight SCF convergence. However, outside the quadratic region, AH or NR steps can be disastrous. Hence, before a trial, SmartSCF saves rollback orbitals. If the trial point is rejected, the saved orbitals are restored and the rejected point never becomes the starting point of the next macroiteration.

In mixed modes with a first-order solver still available, a failed AH/NR attempt returns to that solver. The standard policy gives the finalizer one later second chance after lowering its launch threshold by one order of magnitude. If the second attempt also fails, AH/NR is disabled for the remainder of that SCF and the first-order path continues.

For pure handover-finalizer modes such as `! Lean2AH`, the SmartSCF DIIS, MO-DIIS and BFGS layers are intentionally disabled. A rejected AH step therefore returns control to the caller instead of taking a fallback full-diagonalization or damping step that would destroy the handed-over local point.

(sec:essentials.scf.lean2smart)=
## LeanSCF to SmartSCF Handover

For difficult calculations it can be useful to let LeanSCF perform the rough opening game and hand the resulting orbitals to SmartSCF only when the wavefunction is locally reasonable. The two drivers share the physical orbital state but keep separate histories and temporary optimizer data.

Simple keywords:

```orca
! LeanSCFStart
! Lean2AH
```

:::{tabularcolumns} \Y{0.27}\Y{0.17}\Y{0.56}
:::
(tab:essentials.scf.lean2smart.options)=
:::{flat-table} LeanSCF-to-SmartSCF handover options.
:header-rows: 1
:class: footnotesize

* - Canonical option
  - Default
  - Meaning and accepted aliases
* - `SmartHandover`
  - `false`
  - Start with LeanSCF and enter SmartSCF when the handover criterion is
    satisfied.  Alias: `Lean2Smart`.
* - `SmartHandoverThresh`
  - `3.33e-2`
  - Handover threshold.  The LeanSCF DIIS error or SOSCF maximum orbital
    gradient may satisfy it.  Alias: `Lean2SmartThresh`.
:::

`! LeanSCFStart` sets `CNVSmartSCF=true`, `SmartHandover=true`, `SmartHandoverThresh=3.33e-2`, and enables both SmartSCF AO-DIIS and MO-DIIS. It does not explicitly overwrite `SmartBFGS`, `SmartBDIIS` or `SmartSecondOrderMode`; their current block/default values therefore remain in force.

`! Lean2AH` is a deliberately pure finalizer preset. It sets `SmartHandoverThresh=1e-4`, `SmartSecondOrderMode=2` and `SmartSOStart=5e-4`, and disables SmartSCF AO-DIIS, MO-DIIS, BFGS and BDIIS so that AH receives the handover point directly.

When the handover is triggered, ORCA prints messages of the form

```text
LEANSCF TO SMARTSCF HANDOVER CONDITIONS SATISFIED
HANDOVER TO SMARTSCF AFTER ITER ...
```

(sec:essentials.scf.smart2lean)=
## SmartSCF to LeanSCF Troubleshooting

SmartSCF contains several internal repair mechanisms. Most do not leave SmartSCF: they reset histories, restore rollback orbitals, rebuild a local model, perform a Camp--King rescue, retire MO-DIIS or BFGS after repeated rejection, or return from AH/NR to an available first-order solver. Only when these repairs are exhausted, or when a pure finalizer rejects its trial step, does SmartSCF deliberately give control back to the caller. This is a controlled continuation, not necessarily a numerical failure.

Typical messages are

```text
SmartSCF monitor: Camp-King rescue not useful, giving control back
SmartSCF stopped close to convergence: ...
Continuing with LeanSCF/SOSCF machinery from SmartSCF orbitals
```

The restart point is the best accepted SmartSCF orbital state. LeanSCF, SOSCF or TRAH can continue from that point using their own histories.

(sec:essentials.scf.smart2lean.repair)=
### Internal SmartSCF Repair Mechanisms

:::{tabularcolumns} \Y{0.25}\Y{0.27}\Y{0.48}
:::
(tab:essentials.scf.smart2lean.repair.policies)=
:::{flat-table} SmartSCF fallback and repair policies.
:header-rows: 1
:class: footnotesize

* - Situation
  - Diagnostic symptom
  - SmartSCF action
* - Rough opening game
  - Large DIIS error or orbital gradient.
  - Use physical full-diagonalization opening steps with damping,
    level shifting and the `SmartMax1stOrderCoeff` bound before a DIIS
    proposal is trusted.
* - Incremental Fock safety
  - Long direct/incremental sequence.
  - Force a full Fock build according to `SmartResetFreq`, and after
    handover or major policy resets.
* - AO-DIIS plateau
  - AO-DIIS no longer decreases the residual usefully.
  - Reset the AO-DIIS history and relaunch it from the current accepted
    orbitals.
* - MO-DIIS rejection
  - Repeated unsafe or unproductive MO-DIIS proposals.
  - Drop adaptive history vectors; after repeated rejection, retire
    MO-DIIS and continue with another enabled first-order stage.
* - Relaunched DIIS still stalls
  - A fresh first-order history remains unproductive.
  - Try one Camp--King rescue if `SmartCampKing=true`; otherwise return
    control to the caller.
* - BFGS probation
  - BFGS has started but has not yet proved reliable.
  - Preserve first-order fallback state and retire AO-DIIS only after
    accepted local steps in the standard mixed route.
* - Bad BFGS or BDIIS step
  - The gradient increases or repeated shortening is required.
  - Restore rollback orbitals, line-search along the proposed step,
    reduce the admissible BFGS step and retire BDIIS if necessary.
* - BFGS model failure
  - The line-search limit is reached or the local model is unproductive.
  - Disable BFGS for the rest of the SCF and return to an available
    first-order solver; normally AO-DIIS in the standard BFGS preset.
* - Catastrophic local BFGS step
  - A high-gradient local step causes both a large energy rise and a
    large gradient increase.
  - Optionally try Camp--King, rebuild the BFGS/H0 model at the repaired
    point, retire BDIIS and protect subsequent pure BFGS steps.
* - Rejected AH/NR step
  - The local second-order trial is not accepted.
  - Restore rollback orbitals.  In mixed mode, return to a first-order
    solver and try AH/NR once more at a threshold lower by one order of
    magnitude.
* - Second AH/NR failure
  - The second local launch also fails.
  - Disable AH/NR for the remainder of the SCF and continue with an
    available first-order solver.
:::

Practical troubleshooting choices:

- If `SmartSCF(BFGS)` stalls, compare with `SmartSCF(DIIS)` or ordinary LeanSCF/SOSCF to determine whether the local BFGS model is the issue.
- If `SmartSCF(AH)` rejects steps, lower `SmartSOStart` so that AH starts later, or use `Lean2AH` so that LeanSCF prepares a cleaner handover point.
- If the wavefunction is far from a minimum or the active-submatrix spectrum contains important negative modes, use LeanSCF/TRAH rather than forcing a local AH/NR finalizer.
- If an active-submatrix transformation is too memory demanding, reduce `SmartSubMatrixNocc` and `SmartSubMatrixNvirt`, or disable the corresponding submatrix guess.
- A convergence accelerator locates a stationary determinant; it does not establish that the determinant represents the chemically correct or stable electronic state.

(sec:essentials.scf.comparison)=
## Comparison of Solvers

The following examples compare the solvers for calculations converged to `VeryTightSCF`. The convergence plots use the maximum orbital gradient norm as the vertical axis and count Fock or sigma builds on the horizontal axis. Counting sigma builds is important because TRAH and AH/NR may perform several inner microiterations per macroiteration.

The first test is a well-behaved closed-shell B3LYP calculation on penicillin, a fairly ordinary organic molecule. In this example, SmartSCF(DIIS) and SmartSCF(BFGS) are nearly identical and converge to the required maximum orbital-gradient threshold in 13 SCF iterations. LeanSCF(DIIS/SOSCF) takes more steps and shows the characteristic oscillatory behavior, finishing after 17 SCF cycles. TRAH is already highly converged after only a few macroiterations, but these macroiterations contain many sigma builds, so the wall time is larger. SmartSCF(AH) converges tightly in a single final augmented-Hessian step, but this step contains several AH microiterations. Consequently, SmartSCF(AH) is slightly less efficient here than SmartSCF(DIIS) or SmartSCF(BFGS). All solvers converge to the same energy to within pico-Hartree accuracy.

```{figure} ../../images/scf_solver_comparison_penicillin.png
:name: fig:scf-solver-comparison-penicillin
:width: 100%

SCF convergence and timing comparison for a closed-shell B3LYP/RIJCOSX/def2-SVP calculation on penicillin.
```

The second example is a bis-imidazole coordinated low-spin ferric heme group. This case is more demanding because the low-spin $d^5$ configuration is nearly orbitally degenerate. Nevertheless, all ORCA convergers reach the target. The SmartSCF first-order algorithms again require the fewest Fock builds and the shortest wall time. LeanSCF converges tightly but somewhat more irregularly, while TRAH converges very tightly but with a larger number of sigma builds. Again, all convergers reach essentially the same final energy.

```{figure} ../../images/scf_solver_comparison_ferric_heme.png
:name: fig:scf-solver-comparison-ferric-heme
:width: 100%

SCF convergence and timing comparison for a low-spin ferric heme model with two imidazole ligands.
```

The last example is the ferricenium ion. Removing one electron from closed-shell ferrocene produces an orbitally degenerate $^2E$ state that is Jahn--Teller active. A more appropriate treatment would use a CAS(2,2) description or a $g$-ROHF treatment of the degenerate doublet state. Here the deliberately difficult single-determinant calculation is useful as a stress test for the recovery behavior of the SCF algorithms.

LeanSCF(DIIS/SOSCF) and TRAH both struggle but eventually converge. SmartSCF(BFGS) detects that the local BFGS model is not productive, performs its repair attempts, and ultimately returns control to AO-DIIS, which completes the convergence. The quasi-Newton methods therefore take a more dramatic path through orbital-gradient space, whereas TRAH proceeds more regularly but uses many microiterations. SmartSCF(AH) initially launches too early, rejects the AH step, returns to AO-DIIS, and succeeds after a later AH launch with a threshold lower by one order of magnitude. This illustrates the role of the second-chance AH policy.

In this pathological example the SmartSCF calculations converge to an SCF solution that is later found to be unstable, and the stability analysis reconvergence returns to the same higher-energy solution. The LeanSCF and TRAH routes find a better solution, albeit not without substantial convergence trouble. This example is therefore also a reminder that convergence acceleration and stability analysis answer different questions: a solver can efficiently locate a stationary point, but the electronic state must still be checked.

```{figure} ../../images/scf_solver_comparison_ferricenium.png
:name: fig:scf-solver-comparison-ferricenium
:width: 100%

SCF convergence and timing comparison for the ferricenium ion, a deliberately difficult orbitally degenerate test case.
```


(sec:essentials.scf.convergence)=
## Table of Convergence Tolerances

Before discussing solver choices it is important to define what is meant by converged. ORCA provides compound convergence keywords, either as simple input keywords such as `! TightSCF` or in the `%scf` block:

```orca
%scf
  Convergence  Tight
end
```

The core scalar tolerances are:

:::{tabularcolumns} \Y{0.22}\Y{0.58}\Y{0.20}
:::
(tab:essentials.scf.convergence.variables)=
:::{flat-table} Basic SCF convergence variables.
:header-rows: 1
:class: footnotesize

* - Variable
  - Meaning
  - Normal default
* - `TolE`
  - Energy change between iterations.
  - `1e-6`
* - `TolRMSP`
  - RMS density change.
  - `1e-6`
* - `TolMAXP`
  - Maximum density change.
  - `1e-5`
* - `TolErr`
  - DIIS error threshold.
  - `1e-6`
* - `TolG`
  - Orbital-gradient threshold.
  - `5e-5`
* - `TolX`
  - Maximum orbital-rotation threshold.
  - `5e-5`
* - `ConvCheckMode`
  - Which convergence criteria are required.
  - `EnergyCheck`
:::

:::{tabularcolumns} \Y{0.55}\Y{0.45}
:::
(tab:essentials.scf.convergence.thresholds)=
:::{flat-table} Threshold choices for convergence keywords.
:header-rows: 1
:class: footnotesize

* - Variable
  - Value

* - {cspan}`1` *Sloppy* (`!SloppySCF`/`Convergence Sloppy`)

* - `TolE`
  - 3e-5
* - `TolMAXP`
  - 1e-4
* - `TolRMSP`
  - 1e-5
* - `TolErr`
  - 1e-4
* - `Thresh`
  - 1e-9
* - `TCut`
  - 1e-10
* - `BFCut`
  - 1e-10
* - `TolG`
  - 3e-4
* - `TolX`
  - 3e-4
* - `Z_Tol`
  - 5e-3

* - {cspan}`1` *Loose* (`!LooseSCF`/`Convergence Loose`)

* - `TolE`
  - 1e-5
* - `TolMAXP`
  - 1e-3
* - `TolRMSP`
  - 1e-4
* - `TolErr`
  - 5e-4
* - `Thresh`
  - 1e-9
* - `TCut`
  - 1e-10
* - `BFCut`
  - 1e-10
* - `TolG`
  - 1e-4
* - `TolX`
  - 1e-4
* - `Z_Tol`
  - 3e-3

* - {cspan}`1` *Normal* (`!NormalSCF`/`Convergence Normal`/`!MediumSCF`/`Convergence Medium`)

* - `ConvCheckMode`
  - 2
* - `TolE`
  - 1e-6
* - `TolMAXP`
  - 1e-5
* - `TolRMSP`
  - 1e-6
* - `TolErr`
  - 1e-5
* - `Thresh`
  - 1e-10
* - `TCut`
  - 1e-11
* - `BFCut`
  - 1e-10
* - `TolG`
  - 5e-5
* - `TolX`
  - 5e-5
* - `Z_Tol`
  - 1e-3

* - {cspan}`1` *Strong* (`!StrongSCF`/`Convergence Strong`)

* - `ConvCheckMode`
  - 2
* - `TolE`
  - 3e-7
* - `TolMAXP`
  - 3e-6
* - `TolRMSP`
  - 1e-7
* - `TolErr`
  - 3e-6
* - `Thresh`
  - 1e-10
* - `TCut`
  - 3e-11
* - `BFCut`
  - 3e-11
* - `TolG`
  - 2e-5
* - `TolX`
  - 2e-5
* - `Z_Tol`
  - 7e-4

* - {cspan}`1` *Tight* (`!TightSCF`/`Convergence Tight`)

* - `ConvCheckMode`
  - 2
* - `TolE`
  - 1e-8
* - `TolMAXP`
  - 1e-7
* - `TolRMSP`
  - 5e-9
* - `TolErr`
  - 5e-7
* - `Thresh`
  - 2.5e-11
* - `TCut`
  - 2.5e-12
* - `BFCut`
  - 1e-11
* - `TolG`
  - 1e-5
* - `TolX`
  - 1e-5
* - `Z_Tol`
  - 1e-4

* - {cspan}`1` *VeryTight* (`!VeryTightSCF`/`Convergence VeryTight`)

* - `ConvCheckMode`
  - 2
* - `TolE`
  - 1e-9
* - `TolMAXP`
  - 1e-8
* - `TolRMSP`
  - 1e-9
* - `TolErr`
  - 1e-8
* - `Thresh`
  - 1e-12
* - `TCut`
  - 1e-14
* - `BFCut`
  - 1e-12
* - `TolG`
  - 2e-6
* - `TolX`
  - 2e-6
* - `Z_Tol`
  - 3e-5

* - {cspan}`1` *ExtraTight* (`!ExtraTightSCF`/`Convergence ExtraTight`)

* - `ConvCheckMode`
  - 2
* - `TolE`
  - 1e-10
* - `TolMAXP`
  - 1e-9
* - `TolRMSP`
  - 1e-10
* - `TolErr`
  - 1e-9
* - `Thresh`
  - 1e-13
* - `TCut`
  - 1e-15
* - `BFCut`
  - 1e-13
* - `TolG`
  - 2e-7
* - `TolX`
  - 2e-7
* - `Z_Tol`
  - 3e-6

* - {cspan}`1` *Extreme* (`!ExtremeSCF`/`Convergence Extreme`)

* - `ConvCheckMode`
  - 0
* - `TolE`
  - 1e-14
* - `TolMAXP`
  - 1e-14
* - `TolRMSP`
  - 1e-14
* - `TolErr`
  - 1e-14
* - `Thresh`
  - 3e-16
* - `TCut`
  - 3e-16
* - `TolG`
  - 1e-09
* - `TolX`
  - 1e-09
* - `Z_Tol`
  - 3e-06
* - `BFCut`
  - 3e-16
:::

:::{tabularcolumns} \Y{0.22}\Y{0.38}\Y{0.40}
:::
(tab:essentials.scf.convergence.additional)=
:::{flat-table} Additional threshold choices set by the simple input keys (`!StrongSCF`, ...etc.)
:header-rows: 1
:class: footnotesize

* - Block
  - Variable
  - Value

* - {cspan}`2` *Sloppy* (`!SloppySCF`/`Convergence Sloppy`)
* - `casscf`
  - `GTol`
  - 5.0e-3
* - 
  - `ETol`
  - 1.0e-6
* - `mdci`
  - `STol`
  - 1.0e-4
* - `mrci`
  - `ETol`
  - 1.0e-5
* - 
  - `RTol`
  - 1.0e-5
* - `cis`
  - `ETol`
  - 1.0e-5
* - 
  - `RTol`
  - 1.0e-5

* - {cspan}`2` *Loose* (`!LooseSCF`/`Convergence Loose`)
* - `casscf`
  - `GTol`
  - 5.0e-3
* - 
  - `ETol`
  - 1.0e-6
* - `mdci`
  - `STol`
  - 1.0e-4
* - `autoci`
  - `STol`
  - 1.0e-4
* - `mrci`
  - `ETol`
  - 1.0e-5
* - 
  - `RTol`
  - 1.0e-5
* - `cis`
  - `ETol`
  - 1.0e-5
* - 
  - `RTol`
  - 1.0e-5

* - {cspan}`2` *Normal* (`!NormalSCF`/`Convergence Normal`/`!MediumSCF`/`Convergence Medium`)
* - `casscf`
  - `GTol`
  - 1.0e-3
* - 
  - `ETol`
  - 1.0e-7
* - `mdci`
  - `STol`
  - 2.5e-5
* - `autoci`
  - `STol`
  - 2.5e-5
* - `mrci`
  - `ETol`
  - 1.0e-6
* - 
  - `RTol`
  - 1.0e-6
* - `cis`
  - `ETol`
  - 1.0e-6
* - 
  - `RTol`
  - 1.0e-6

* - {cspan}`2` *Strong* (`!StrongSCF`/`Convergence Strong`)
* - `casscf`
  - `GTol`
  - 5.00e-4
* - 
  - `ETol`
  - 6.66e-8
* - `mdci`
  - `STol`
  - 7.50e-6
* - `autoci`
  - `STol`
  - 7.50e-6
* - `mrci`
  - `ETol`
  - 6.66e-7
* - 
  - `RTol`
  - 6.66e-7
* - `cis`
  - `ETol`
  - 6.66e-7
* - 
  - `RTol`
  - 6.66e-7

* - {cspan}`2` *Tight* (`!TightSCF`/`Convergence Tight`)
* - `casscf`
  - `GTol`
  - 2.5e-4
* - 
  - `ETol`
  - 2.5e-8
* - `mdci`
  - `STol`
  - 1.0e-5
* - `autoci`
  - `STol`
  - 1.0e-5
* - `mrci`
  - `ETol`
  - 2.5e-7
* - 
  - `RTol`
  - 2.5e-7
* - `cis`
  - `ETol`
  - 2.5e-7
* - 
  - `RTol`
  - 2.5e-7

* - {cspan}`2` *VeryTight* (`!VeryTightSCF`/`Convergence VeryTight`)
* - `casscf`
  - `GTol`
  - 1.0e-5
* - 
  - `ETol`
  - 1.0e-8
* - `mdci`
  - `STol`
  - 1.0e-6
* - `autoci`
  - `STol`
  - 1.0e-6
* - 
  - `D3Thresh`
  - 1.0e-14
* - 
  - `D4Thresh`
  - 1.0e-14
* - 
  - `D5Thresh`
  - 1.0e-14
* - `mrci`
  - `ETol`
  - 1.0e-7
* - 
  - `RTol`
  - 1.0e-7
* - `cis`
  - `ETol`
  - 1.0e-7
* - 
  - `RTol`
  - 1.0e-7

* - {cspan}`2` *ExtraTight* (`!ExtraTightSCF`/`Convergence ExtraTight`)
* - `casscf`
  - `GTol`
  - 2.5e-6
* - 
  - `ETol`
  - 2.5e-10
* - `mdci`
  - `STol`
  - 1.0e-7
* - `autoci`
  - `STol`
  - 1.0e-7
* - 
  - `D3Thresh`
  - 1.0e-14
* - 
  - `D4Thresh`
  - 1.0e-14
* - 
  - `D5Thresh`
  - 1.0e-14
* - `mrci`
  - `ETol`
  - 2.5e-9
* - 
  - `RTol`
  - 2.5e-9
* - `cis`
  - `ETol`
  - 2.5e-9
* - 
  - `RTol`
  - 2.5e-9

* - {cspan}`2` *Extreme* (`!ExtremeSCF`/`Convergence Extreme`)
* - `casscf`
  - `GTol`
  - 1.0e-9
* - 
  - `ETol`
  - 1.0e-12
* - `mdci`
  - `STol`
  - 1.0e-9
* - 
  - `TCutInt`
  - 0.0
* - `autoci`
  - `STol`
  - 1.0e-9
* - 
  - `D3Thresh`
  - 1.0e-14
* - 
  - `D4Thresh`
  - 1.0e-14
* - 
  - `D5Thresh`
  - 1.0e-14
* - `mrci`
  - `ETol`
  - 1.0e-12
* - 
  - `RTol`
  - 1.0e-12
* - `cis`
  - `ETol`
  - 1.0e-12
* - 
  - `RTol`
  - 1.0e-12
:::

There is an additional set of convergence keywords, `!SCFCONV<n>` or `%scf Convergence SCFCONV<n> end` with $n$ = 6--12 (e.g. `!SCFCONV8`), which sets `TolE` = $10^{-n}$ and *most* of the other tolerances listed above to appropriate values. However, some, like `Z_Tol`, `TolRMSP`, and `TolMAXP` are not adjusted! Hence, it is recommended to use the keywords given above instead.

If `ConvCheckMode=0`, *all* convergence criteria have to be satisfied for the program to accept the calculation as converged, which is a rigorous criterion. In this mode, the program also has mechanisms to decide that a calculation is converged even if one convergence criterion is not fulfilled but the others are overachieved. `ConvCheckMode=1` means that one criterion is enough. This is quite dangerous, so ensure that none of the criteria are too weak, otherwise the result will be unreliable. The default `ConvCheckMode=2` is a check of medium rigor --- the program checks for the change in total energy and for the change in the one-electron energy. If the ratio of total energy and one-electron energy is constant, the self-consistent field does not fluctuate anymore and the calculation can be considered converged. If you have small eigenvalues of the overlap matrix, the density may not be converged to the number of significant figures requested by `TolMAXP` and `TolRMSP`.

`ConvForced` is a flag to prevent time-consuming calculations on non-converged wave functions. It will default to `ConvForced=1` for Post-HF methods, Excited States runs and Broken Symmetry calculations. You can overwrite this default behavior by setting `ConvForced=0`.

Irrespective of the `ConvForced` value that has been chosen, properties or numerical calculations (NumGrad, NumFreq) will not be performed on non-converged wavefunctions!

There is an additional set of convergence keywords, `!SCFCONV<n>` or `%scf Convergence SCFCONV<n> end`, with $n=6\ldots12$. These set `TolE = 10^{-n}` and many related tolerances, but not all secondary thresholds are adjusted. The named compound keys above are recommended instead.

`ConvForced` prevents expensive post-SCF calculations from being performed on non-converged wavefunctions. It defaults to method-dependent behavior and is set automatically for post-HF, excited-state, broken-symmetry and property calculations where non-converged orbitals would be unsafe.

(sec:essentials.scf.tips)=
```{index} SCF Convergence Issues
```
## Tips and Tricks

1. **Start with the right solver family.** For most ordinary cases SmartSCF(DIIS) (equal to SmartSCF) is the most efficient choice and, combined with a second-order finisher (SmartSCF(AH)), leads to highly converged wave functions. However, LeanSCF DIIS/SOSCF is a strong default. For very difficult open-shell cases, TRAH is the safest globally convergent algorithm in case the other convergers are struggling.

2. **Do not just increase the number of iterations.** The default of 125 SCF iterations is very generous. Calculations that do not converge in about 50-60 iterations are extremely unlikely to converge in 100, 200, 500 or 1000 iterations. It is a much better strategy to diagnose the convergence problems and provide a better guess for the orbitals. For example, for radicals start from the related closed shell orbitals (that almost always converge smoothly), for near orbitally degenerate systems start from a nearby ion with a simple, nondegenerate ground state. For calculations on the verge of numerical stability due to diffuse functions, first converge the calculations without the diffuse functions. It is this kind of troubleshooting that experienced computational chemists have learned to deal with.

3. **Do not start local second-order solvers too early.** SOSCF, SmartSCF(BFGS), AH and NR are local methods. If they are started far from the local basin they may reject steps or hand control back to a more global solver.

4. **Use handover for mixed behavior.** If LeanSCF stabilizes the opening game but has a long tail, use `! Lean2AH` or `SmartHandover` to let LeanSCF prepare the wavefunction and SmartSCF(AH) finish it.

5. **Use TRAH for truly rough cases.** If DIIS oscillates, the gap is problematic, or the SmartSCF active-submatrix spectrum reports negative modes, use TRAH rather than forcing a local finalizer.

6. **Inspect the orbitals.** If the calculation converges to the wrong state, use `Print[P_GuessOrb]`, `Rotate`, broken-symmetry tools or stability analysis to prepare a better initial state.

7. **Do not rely on energy-only convergence.** A small energy change is not enough if the orbital gradient or DIIS error is still large. This is especially important for SmartSCF and for response/property calculations.

8. **Use finite temperature only for the cases it is meant for.** Smearing can help near-degenerate UHF/UKS cases but is a LeanSCF feature and should not be mixed with local SOSCF-style optimizers.

(sec:essentials.scf.keywords)=
## Keyword Reference

:::{tabularcolumns} \Y{0.31}\Y{0.69}
:::
(tab:essentials.scf.keywords.simple)=
:::{flat-table} Simple input keywords for SCF convergence and solver selection.
:header-rows: 1
:class: footnotesize

* - Keyword
  - Description
* - {cspan}`1` *LeanSCF globalizers and local accelerators*
* - `DIIS` / `NoDIIS`
  - Enable or disable LeanSCF AO-DIIS.
* - `ADIIS` / `NoADIIS`
  - Enable adaptive/new DIIS settings or restore ordinary DIIS settings.
* - `KDIIS` / `MODIIS` / `NoKDIIS` / `NoMODIIS`
  - Enable or disable MO-DIIS, i.e. rotation-angle DIIS.
* - `SOSCF` / `NoSOSCF`
  - Enable or disable SOSCF availability.
* - `TRAH` / `NoTRAH`
  - Run TRAH or disable automatic TRAH fallback.
* - `Damp` / `NoDamp`
  - Enable or disable damping.
* - `LShift` / `NoLShift`
  - Enable or disable level shifting.
* - {cspan}`1` *SmartSCF*
* - `SmartSCF` / `SmartSCF(DIIS)` / `SmartSCF(AODIIS)`
  - Full-diagonalization opening followed by SmartSCF AO-DIIS; MO-DIIS, BFGS and AH/NR are disabled.
* - `SmartSCF(MODIIS)` / `SmartSCF(KDIIS)` / `SmartSCF(MO-DIIS)`
  - Enable the mixed SmartSCF AO-DIIS and MO-DIIS/KDIIS first-order route.
* - `SmartSCF(BFGS)`
  - Enable SmartSCF AO-DIIS followed by BFGS with BDIIS step acceleration.
* - `SmartSCF(AODIIS-BFGS)` / `SmartSCF(AODIIS/BFGS)` / `SmartSCF(AO-DIIS-BFGS)` / `SmartSCF(AO-DIIS/BFGS)`
  - Explicit aliases for the current AO-DIIS--BFGS/BDIIS route.
* - `SmartSCF(MODIIS-BFGS)` / `SmartSCF(MODIIS/BFGS)` / `SmartSCF(KDIIS-BFGS)` / `SmartSCF(KDIIS/BFGS)` / `SmartSCF(MO-DIIS-BFGS)` / `SmartSCF(MO-DIIS/BFGS)`
  - Use an explicit MO-DIIS/KDIIS opening after the first physical point, followed by BFGS/BDIIS; AO-DIIS is disabled.
* - `SmartSCF(AUTO)`
  - Enable AO-DIIS, MO-DIIS, BFGS/BDIIS and experimental automatic AH fallback.
* - `SmartSCF(AH)`
  - Enable SmartSCF AO-DIIS followed by the explicit AH finalizer.
* - `SmartSCF(NR)`
  - Enable SmartSCF AO-DIIS and MO-DIIS followed by the explicit Newton--Raphson finalizer.
* - `LeanSCFStart`
  - Start with LeanSCF and hand over to SmartSCF; enables AO-DIIS and MO-DIIS but leaves current BFGS/BDIIS and second-order fields unchanged.
* - `Lean2AH`
  - Start with LeanSCF and hand over directly to the pure SmartSCF AH finalizer.
* - `NoSmartSCF`
  - Disable SmartSCF.
* - {cspan}`1` *Solver parameter presets*
* - `EasyConv`
  - Legacy convenience preset; assumes easy convergence and changes damping/DIIS settings.
* - `NormalConv`
  - Legacy convenience preset for ordinary convergence-control defaults.
* - `SlowConv`
  - Legacy convenience preset for more conservative damping and a longer convergence path.
* - `VerySlowConv`
  - Legacy convenience preset with stronger damping and conservative settings for difficult cases.
* - `SCFCONV<n>`
  - Sets `TolE=10^{-n}` and many related tolerances; named convergence keys are preferred.
* - {cspan}`1` *Convergence thresholds*
* - `SloppySCF`, `LooseSCF`, `NormalSCF`, `StrongSCF`, `TightSCF`, `VeryTightSCF`, `ExtraTightSCF`, `ExtremeSCF`
  - Select compound convergence thresholds.
* - {cspan}`1` *Special LeanSCF features*
* - `FracOcc`
  - Enable fractional occupations.
* - `Smear` / `NoSmear`
  - Enable or disable electronic-temperature smearing.
* - `FOD`
  - Perform [FOD analysis](sec:spectroscopyproperties.fod) with default settings.
* - `DeltaSCF`
  - Enable Delta-SCF/MOM-style occupation control.
* - `LSCFalpha`, `LSCFbeta`
  - Select alpha/beta orbital intervals for the Local-SCF method.
:::