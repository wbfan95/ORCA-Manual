```{index} AUTOCI
```

(sec:modelchemistries.autoci)=
# Correlated Methods using Automatic Code Generation (AUTOCI)

The AUTOCI module hosts a number of methods, where their
manual implementation would be tedious or practically
impossible. The module works with all types of reference wave function
available in ORCA, i.e., RHF, ROHF, UHF and [CASSCF](sec:modelchemistries.casscf) and offers CI and
related methods.

The methods use canonical orbitals. Disk storage remains part of the
implementation; ORCA 7 improves the parallelization and reduces part of the
I/O in the energy, gradient and response calculations.

(sec:modelchemistries.autoci.introduction)=
## Introduction

The implementations are produced with ORCA-AGE (Automated Generator
Environment for ORCA).{cite}`krupicka2017ORCA_AGE,lechner2024code` ORCA-AGE
transforms symbolic many-body equations into numerical routines that are
compiled into ORCA. A molecular calculation uses these compiled routines.
The AUTOCI module reads the reference wavefunction and solves the equations
of the selected correlation method. Its input and output share conventions
with `orca_mdci`.

ORCA-GRAF extends this approach to analytic gradients and response
properties. A method is specified by its energy and the equations defining
its parameters. Differentiation of a stationary Lagrangian gives the
amplitude, multiplier and response equations, together with the density
coefficients required for property evaluation. ORCA-AGE generates the
corresponding numerical routines, which are combined with perturbation
integrals and iterative solvers at runtime.


(sec:modelchemistries.autoci.available)=
## Basis Usage / List of Features
```{index} CCSDT-n, CC2, CC3, CCSDT, MP3, MP4, MP5
```

The following single-reference methods are currently implemented in the AUTOCI.

| Reference     | Correlation       | Energy        | Gradient      | 
| ------------- | ----------------- | ------------- | ------------- |
| RHF           | CID               | &check;       | &check;       |
| RHF           | CISD              | &check;       | &check;       |
| RHF           | CISDT             | &check;       |               |
| RHF           | CCD               | &check;       | &check;       |
| RHF           | CCSD              | &check;       | &check;       |
| RHF           | CCSD[T]           | &check;       | &check;       |
| RHF           | CCSD(T)           | &check;       | &check;       |
| RHF           | CCSDT             | &check;       | &check;       |
| RHF           | CEPA(0)           | &check;       | &check;       |
| RHF           | CC2               | &check;       | &check;       |
| RHF           | CC3               | &check;       | &check;       |
| RHF           | QCISD             | &check;       |               |
| RHF           | MP2               | &check;       | &check;       |
| RHF           | MP3               | &check;       | &check;       |
| RHF           | MP4               | &check;       | &check;       |
| RHF           | MP4(SDQ)          | &check;       | &check;       |
| UHF           | CID               | &check;       | &check;       |
| UHF           | CISD              | &check;       | &check;       |
| UHF           | CISDT             | &check;       | &check;       |
| UHF           | CCD               | &check;       | &check;       |
| UHF           | CCSD              | &check;       | &check;       |
| UHF           | CCSD[T]           | &check;       | &check;       |
| UHF           | CCSD(T)           | &check;       | &check;       |
| UHF           | CCSDT             | &check;       | &check;       |
| UHF           | CCSDTQ            | &check;       |               |
| UHF           | CCSDT-1           | &check;       |               |
| UHF           | CCSDT-2           | &check;       |               |
| UHF           | CCSDT-3           | &check;       |               |
| UHF           | CCSDT-4           | &check;       |               |
| UHF           | CEPA(0)           | &check;       | &check;       |
| UHF           | CC2               | &check;       | &check;       |
| UHF           | CC3               | &check;       | &check;       |
| UHF           | QCISD             | &check;       |               |
| UHF           | MP2               | &check;       | &check;       |
| UHF           | MP3               | &check;       | &check;       |
| UHF           | MP4               | &check;       | &check;       |
| UHF           | MP4(SDQ)          | &check;       | &check;       |
| UHF           | MP5               | &check;       | &check;       |
| ROHF          | CISD              | &check;       |               |

Any AUTOCI single-reference methods can be called from the simple keyword by prepending `AUTOCI-`
to the correlation method, for instance

```orca
! AUTOCI-CCSD
```
The prefix 'AUTOCI' is added to dinstinguish from the handwritten implementations in `orca_mdci`and `orca_mp2`.

:::{warning}
Higher order CC calculations like CCSDT and CCSDTQ have extreme memory requirements in the CC Iterations. For UHF CCSDTQ particularly (computational efford scales as $N^{10}$ !) only systems with few electrons and basis functions are feasible depending on your achitecture.
:::

:::{warning}
Some of the modules, e.g. FIC-MRCCSD, allocate larger chunks of memory on the stack, which might exceed the default stack size limit on some operating systems. See the [Stack Size Limit](sec:essentials.stacksize) section for more details.
The limits can be lifted by the user, e.g. under Linux with `ulimit -s unlimited`. The exact recipe depends on the operating system.
:::

For a CASSCF reference wavefunction, the prefix is omitted. The following multi-reference methods and their unrelaxed densities are available.

| Reference     | Correlation       | Energy        | Unrelaxed Density |
| ------------- | ----------------- | ------------- | ------------- | 
| CASSCF        | FIC-MRCI          | &check;       |  &check;          |
| CASSCF        | FIC-CEPA(0)     | &check;       |  &check;          |
| CASSCF        | FIC-ACPF        | &check;       |  &check;          |
| CASSCF        | FIC-AQCC        | &check;       |  &check;          |
| CASSCF        | FIC-MRCC          | &check;       |  Linearized       |
| CASSCF        | RIC-MRCCSD        | &check;       |                   |
| CASSCF        | FIC-DDCI3         | &check;       |  &check;          |
| CASSCF        | FIC-NEVPT2        | &check;       |  &check;          |
| CASSCF        | FIC-NEVPT3        | &check;       |  &check;          |
| CASSCF        | FIC-NEVPT4(SD)    | &check;       |  &check;          |
| CASSCF        | FIC-NEVPTX(SD)    | &check;       |  &check;          |

:::{note}
If a multi-reference method is specified as a simple keyword,
all information about reference spaces, number of roots etc. 
is taken from the CASSCF module that is assumed to be run in advance. 
More refined settings require the `%autoci` block in the input.
:::

(sec:modelchemistries.autoci.gradients)=
## Analytic Nuclear Gradients with AUTOCI

Obtaining accurate geometries is crucial to computing molecular properties
accurately. In order to perform geometry optimisations, the nuclear gradient
is necessary and while this can easily be obtained using numerical finite
difference methods, it is also quite costly. More importantly,
perhaps, is the fact that numeric derivatives tend to become unstable.
Therefore, being able to evaluate analytic gradients is of vital importance.
Using the AGE, a general framework has been built
that supports arbitrary-order CI, CC and MPn nuclear gradients
(and other derivatives).{cite}`lechner2024code`

An example is shown below how to optimise a geometry using AUTOCI's gradients
at the CCSD level of theory

```orca
! RHF cc-pVTZ AUTOCI-CCSD VerytightSCF Opt

%maxcore 10000

*xyz 0 1
...
*
```

The analytic gradients can even be used to perform semi-numerical frequency calculations

```orca
! AUTOCI-CCSD NumFreq
```

For RHF- and UHF-based CC2, CCSD, CCSD(T), CC3 and CCSDT, ORCA 7 provides
analytic nuclear gradients and electric dipole and quadrupole moments.
For UHF references, the Fermi-contact and spin-dipolar hyperfine terms are
also available from the spin density. The spin-orbit hyperfine term requires
a response calculation and has the separate method coverage listed below.
The electron spin-spin contribution to zero-field splitting uses the
quintet density, as described in
{ref}`sec:spectroscopyproperties.epr.d.autoci`.
Unrelaxed or relaxed one-particle densities can be requested with
`Density Unrelaxed` or `Density Relaxed`, respectively:

```orca
%autoci
  density relaxed
end
```

For geometry optimisations, both the unrelaxed and relaxed densities are computed automatically and do not need to be requested explicitly.

(sec:modelchemistries.autoci.autociresp)=
## AUTOCI Response Properties via Analytic Derivatives

The following coupled-cluster property combinations are available in
ORCA 7. First-order properties are included to distinguish density
calculations from second-order response calculations.

| Property | Order | Reference | CC2 | CCSD | CCSD(T) | CC3 | CCSDT |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Nuclear gradient | 1 | RHF, UHF | &check; | &check; | &check; | &check; | &check; |
| Dipole and quadrupole moments | 1 | RHF, UHF | &check; | &check; | &check; | &check; | &check; |
| Static dipole polarizability, length and velocity gauges | 2 | RHF, UHF | &check; | &check; | &check; | &check; | |
| GIAO nuclear shielding | 2 | RHF, UHF | &check; | &check; | &check; | &check; | |
| Nuclear spin-spin coupling $J$, FC only | 2 | UHF | Disabled | &check; | Not available | Disabled | |
| Electronic g-tensor | 2 | UHF | &check; | &check; | &check; | &check; | |
| Hyperfine coupling, FC and SD | 1 | UHF | &check; | &check; | &check; | &check; | &check; |
| Hyperfine coupling, SO | 2 | UHF | &check; | &check; | &check; | &check; | |
| Electron spin-spin zero-field splitting $D^{\mathrm{SS}}$ | 1 | UHF | &check; | &check; | &check; | &check; | &check; |

A check mark denotes availability in ORCA 7. Empty cells denote properties
that are not available in this release. Static dipole–quadrupole and
quadrupole–quadrupole polarizabilities are also available for RHF- and
UHF-based CC2, CCSD, CCSD(T) and CC3.
FC, SD and SO denote Fermi-contact, spin-dipolar and spin-orbit contributions,
respectively. The FC-only $J$ implementation uses a UHF reference also for
closed-shell molecules. Currently only CCSD is available for CC $J$
coupling: the CC2/CC3 unrelaxed formulation is disabled because of the
known bug described in {ref}`sec:spectroscopyproperties.nmr.j.autoci`.
The new $D^{\mathrm{SS}}$ implementation does not
provide the spin-orbit contribution to zero-field splitting.

Static electric polarizabilities support orbital-unrelaxed and
orbital-relaxed treatments, subject to the current restriction that the
CC2/CC3 unrelaxed formulation is disabled. The GIAO shielding examples use
`Density Relaxed`. For CC g-tensors, the recommended protocol is
orbital-unrelaxed CCSD with a common gauge origin at the spin-density
center and the SOMF operator (`SOCFlags 1,4,4,0`).
The explicit two-electron SOC treatment selected by `%autoci SOC2 true`
is available only with a common gauge origin. See
{ref}`sec:spectroscopyproperties.epr.g.autoci` for the input.
GIAO calculations require fully analytic one- and two-electron GIAO
integrals, which are selected by default for AUTOCI NMR/EPR.

The required equations and densities depend on the property and its
formulation. First-order properties use unperturbed amplitudes, multipliers
and effective densities. The asymmetric second-derivative formulation also
uses amplitude and multiplier responses to one perturbation. Orbital-relaxed
calculations include the relevant orbital-response and Z-vector
contributions. Explicit two-electron property operators require two-particle
densities or their responses even in an orbital-unrelaxed calculation.

ORCA-GRAF uses the conjugate-complete Lagrangian to treat the complex
parameter dependence of magnetic response, including perturbative
corrections such as CCSD(T). Conjugated amplitudes that enter such
corrections are adjoined as independent parameters with their defining
constraints before differentiation.

(sec:modelchemistries.autoci.autociresp.unperturbed)=
### Unperturbed Parameters

The following equations illustrate conventional projected CCSD response
theory, with $\bar{H}=e^{-T}H e^{T}$ and $T=T_1+T_2$.
CC2, CC3 and perturbatively corrected models require their own energy and
constraint expressions; the displayed CCSD expressions are not definitions
of those models. With the orbital constraints included, the conventional
CCSD Lagrangian is written as in the
[`MDCI` section](sec:modelchemistries.mdci.densities):

$$
L _{\text{CC}} = \langle \Phi_{0}|\bar{H}|\Phi_{0}\rangle
                 + \sum_{\eta}\lambda_{\eta}\langle \Phi_{\eta}|\bar{H}|\Phi_{0}\rangle 
                 + \sum_{ai}f _{ai}z _{ai}
$$

Equivalently, we could also express this Lagrangian in terms of density matrices:

$$
L _{\text{CC}} = \sum_{pq}h _{pq} \frac{\partial L_{\text{CC}}}{\partial h_{pq}} \\
                 + \sum_{pqrs}(pq|rs)\frac{\partial L_{\text{CC}}}{\partial (pq|rs)} \\ 
               = \sum_{pq}h _{pq}D_{pq} + \sum_{pqrs}(pq|rs)d_{pqrs}
$$

in which the one- and two-body reduced density matrices (RDMs) could be decomposed into the amplitude and orbital contributions:

$$
D_{pq} = \gamma_{pq} + z _{pq}\delta_{pa}\delta_{qi} \\
d_{pqrs} = \Gamma^{pr}_{qs} + z_{pq}\sum_{k}\left(\delta_{pa}\delta_{qi}\delta_{rk}\delta_{sk}
                                                  -\delta_{pa}\delta_{qk}\delta_{rk}\delta_{si}\right)
$$

The above are known as the relaxed 1- and 2-RDMs, since the terms involving the $z_{pq}$ arise due to [orbital relaxation](sec:modelchemistries.autoci.autociresp.relaxation).
The CC amplitude contributions (a.k.a. the unrelaxed 1- and 2-RDMs) are defined as:

$$
\gamma_{pq} = \langle \Phi_{0}|(1+\Lambda)e^{-T}E^{p}_{q}e^{T}|\Phi_{0} \rangle \\
\Gamma^{pr}_{qs} = \langle \Phi_{0}|(1+\Lambda)e^{-T}\left(E^{p}_{q}E^{r}_{s}-E^{p}_{s}\delta_{rq}\right)e^{T}|\Phi_{0} \rangle
$$

These quantities depend on the CC amplitudes $t_{\eta}$ and Lagrange multipliers $\lambda_{\eta}$, for which we need to solve the amplitude- and $\Lambda$-equations:

$$
\langle \Phi_{\eta}|\bar{H}| \Phi_{0}\rangle = 0 \\
\langle \Phi_{0}|(1+\Lambda)(\bar{H}-E_{\text{CC}})|\Phi_{\eta}\rangle = 0
$$

(sec:modelchemistries.autoci.autociresp.perturbed)=
### Perturbed Parameters

For stationary Lagrangian derivatives, Wigner's $2n+1$ rule specifies
that wavefunction parameters through order $n$ suffice for energy
derivatives through order $2n+1$. The corresponding $2n+2$ rule applies
to the Lagrange multipliers. The CC Lagrangian is stationary at the
solution of the amplitude and multiplier equations; this stationarity
does not provide a Rayleigh–Ritz upper bound.

ORCA-GRAF implements symmetric and asymmetric second-derivative
formulations. Their computational cost depends on the number of components
of each perturbation. For the CCSD illustration, the symmetric expression
for two perturbations $x$ and $y$ is given below. The displayed expressions
describe the correlation contribution at fixed orbitals; orbital-response
contributions are discussed in
{ref}`sec:modelchemistries.autoci.autociresp.relaxation`.

$$
\frac{\mathrm{d} ^{2}E}{\mathrm{d} x \mathrm{d} y}
= \langle \Phi_{0}|(1+\Lambda)e^{-T}\frac{\partial ^{2}H}{\partial x \partial y}e^{T}|\Phi_{0}\rangle \\
+ \langle \Phi_{0}|(1+\Lambda)\left[e^{-T}\frac{\partial H}{\partial x}e^{T},\frac{\mathrm{d} T}{\mathrm{d} y}\right]|\Phi_{0}\rangle \\
+ \langle \Phi_{0}|(1+\Lambda)\left[e^{-T}\frac{\partial H}{\partial y}e^{T},\frac{\mathrm{d} T}{\mathrm{d} x}\right]|\Phi_{0}\rangle \\
+ \langle \Phi_{0}|(1+\Lambda)\left[\left[e^{-T}H e^{T}, \frac{\mathrm{d} T}{\mathrm{d} x}\right],\frac{\mathrm{d} T}{\mathrm{d} y}\right]|\Phi_{0}\rangle
$$

which is known as the "symmetric" expression, satisfying both the $2n+1$ and $2n+2$ rules.
However, the following "asymmetric" expression might be preferred for mixed derivatives:

$$
\frac{\mathrm{d} ^{2}E}{\mathrm{d} x \mathrm{d} y} \\
= \langle \Phi_{0}|(1+\Lambda)e^{-T}\frac{\partial ^{2}H}{\partial x \partial y}e^{T}|\Phi_{0}\rangle \\
+ \langle \Phi_{0}|(1+\Lambda)\left[e^{-T}\frac{\partial H}{\partial x}e^{T},\frac{\mathrm{d} T}{\mathrm{d} y}\right]|\Phi_{0}\rangle \\
+ \langle \Phi_{0}|\frac{\mathrm{d} \Lambda}{\mathrm{d}y}e ^{-T}\frac{\partial H}{\partial x}e ^{T}|\Phi_{0}\rangle
$$

In this way, we solve the perturbed $T$ and $\Lambda$ equations subject to only a single perturbation. 
For NMR shielding this means we can solve these equations only for the magnetic-field perturbation and
there are $3$ equations for $\mathrm{d} T/\mathrm{d} B_{i}$ and $3$ for $\mathrm{d} \Lambda/\mathrm{d} B_{i}$. If we were to use the first "symmetric" expression, 
although we could save some effort by not having to solve for any perturbed $\Lambda$,
we still need to solve for perturbed $T$, subject to both the magnetic-field perturbation
($3$ equations) and the nuclear magnetic moment perturbation ($3N_{\text{atoms}}$ equations).

To obtain the equations for perturbed $T$ and $\Lambda$, we differentiate the unperturbed
equations, w.r.t. external perturbation $\chi$

$$
  \frac{\partial}{\partial\chi} \langle \Phi_{\eta}|\bar{H}|\Phi_{0}\rangle = 0 \\ 
  \frac{\partial}{\partial\chi} \langle
\Phi_{0}|(1+\Lambda)(\bar{H}-E_{\text{CC}})|\Phi_{\eta}\rangle = 0
$$

Then we build the perturbed 1- and 2-RDMs, by taking derivative of the unperturbed expressions:

$$
 \frac{\partial\gamma_{pq}}{\partial\chi}      = \frac{\partial}{\partial\chi}\langle \Phi_{0}|(1+\Lambda)e^{-T}E^{p}_{q}e^{T}|\Phi_{0} \rangle \\
 \frac{\partial\Gamma^{pr}_{qs}}{\partial\chi} = \frac{\partial}{\partial\chi}\langle \Phi_{0}|(1+\Lambda)e^{-T}\left(E^{p}_{q}E^{r}_{s}-E^{p}_{s}\delta_{rq}\right)e^{T}|\Phi_{0} \rangle
$$

The expressions and numerical routines are produced by the code generator.
For a fixed correlation method and reference, the amplitude-response
Jacobian is shared by the electric and magnetic perturbations. The
perturbation integrals and the treatment of orbital relaxation determine
the right-hand side. Sharing this Jacobian does not imply that different
properties have the same right-hand side or response solution.

Two-particle densities enter orbital relaxation and contractions with
explicit two-electron derivative integrals. In particular, the explicit
two-electron SOC contribution to a g-tensor requires the corresponding
two-particle density response. Its use is not restricted to
orbital-relaxed calculations.

(sec:modelchemistries.autoci.autociresp.relaxation)=
### Orbital Relaxation
By including the orbital relaxation effect into property calculations, we essentially allow the MO
to respond to external perturbations. This leads to the following parameterization of MO
coeffcients:

$$
\mathbf{C}(\chi) = \mathbf{C}(0) \mathbf{U}(\chi)
$$

then MO derivatives could be written as:

$$
\mathbf{C}^{\chi}\equiv \frac{\partial \mathbf{C}(\chi)}{\partial \chi}
= \mathbf{C}(0) \frac{\partial \mathbf{U}(\chi)}{\partial \chi} \equiv \mathbf{C}
\mathbf{U}^{\chi}
$$

where $\mathbf{U}^{\chi}$ are solutions to the [CPSCF](sec:essentials.cpscf) equations.
For unrelaxed calculations the MO coefficients are always $\mathbf{C}(0)$. In relaxed
calculations, the MO response enters relevant CC equations in two ways.

First, as described [above](sec:modelchemistries.autoci.autociresp.perturbed),
for second-order response properties (like polarizabilities, NMR shielding, etc.)
we need to solve the first-order $T$ and $\Lambda$ equations. Within a relaxed scheme,
any derivative integrals (Fock, ERI, etc.) entering the CC equations contain CPSCF contributions.
For example:

$$
\frac{\partial (pq|rs)}{\partial \chi} = \\
\sum_{\mu\nu\kappa\tau}C_{\mu p}C_{\nu q} \frac{\partial (\mu\nu|\kappa\tau)}{\partial \chi}C_{\kappa r}C_{\tau s} \\
+ \sum_{\mu\nu\kappa\tau}C_{\mu p}^{\chi}C_{\nu q}(\mu\nu|\kappa\tau)C_{\kappa r}C_{\tau s} \\
+ \sum_{\mu\nu\kappa\tau}C_{\mu p}C_{\nu q}^{\chi}(\mu\nu|\kappa\tau)C_{\kappa r}C_{\tau s} \\
+ \sum_{\mu\nu\kappa\tau}C_{\mu p}C_{\nu q}(\mu\nu|\kappa\tau)C_{\kappa r}^{\chi}C_{\tau s} \\
+ \sum_{\mu\nu\kappa\tau}C_{\mu p}C_{\nu q}(\mu\nu|\kappa\tau)C_{\kappa r}C_{\tau s}^{\chi}
$$

For unrelaxed calculations the last 4 terms are zero.

Second, the relaxed densities include the $z$-vector contribution associated
with the HF orbital constraints. The correlated energy is not stationary
with respect to occupied–virtual rotations of the HF orbitals. A
$z$-vector equation accounts for this dependence in a first derivative
without solving a separate orbital-response equation for each nuclear
displacement. It is an adjoint
[CPSCF](sec:essentials.cpscf) equation:

$$
\left(\mathbf{A}^{\mathrm{SCF}}\right)^T\mathbf{z} = \mathbf{X}
$$

where $\mathbf{A}^{\mathrm{SCF}}$ is the CPSCF matrix and $\mathbf{X}$
is the negative occupied–virtual orbital gradient of the amplitude and
multiplier part of $L_{\mathrm{CC}}$. In the asymmetric orbital-relaxed second-derivative
formulation, the response of this equation is also required.

The choice between orbital-unrelaxed and orbital-relaxed properties is
property dependent. The NMR shielding examples use the relaxed treatment.
The recommended CC g-tensor protocol uses unrelaxed CCSD, a common gauge
origin at the spin-density center and SOMF, as specified in
{ref}`sec:spectroscopyproperties.epr.g.autoci`.

Orbital relaxation here refers to the response of the HF reference
orbitals to the perturbation. The orbitals are not optimized with respect
to the correlated energy, as they would be in orbital-optimized
coupled-cluster methods (see
{ref}`sec:modelchemistries.mdci.densities`).

(sec:modelchemistries.autoci.autociresp.inputs)=
### Input Options
The input parameters for the wavefunctions are controlled by the [`%autoci`](sec:modelchemistries.autoci.keywords)
block, while the property-related parameters are controlled by respective property blocks, 
like [`elprop`](sec:spectroscopyproperties.elprop.keywords) and 
[`eprnmr`](sec:spectroscopyproperties.properties.eprnmr).
Some useful options are gathered below.

```orca
%autoci
    citype
        CC2
        CC3
        CCSD(T)
        CCSD
    STol      1e-06 # residue convergence tolerance
    MaxIter   50    # maximum number of iterations
    MaxDIIS   5     # depth of the DIIS memory
    density         # need at least unrelaxed density (see details below)
        unrelaxed
        relaxed
end

%method 
  Z_Tol       1e-8  # Convergence tolerance for the CP-SCF equations
                    # default if 3e-6 for ExtremeSCF
                    # however, we recommend at least one level tighter than %autoci STol
end

%elprop
    polar         true    # dipole-dipole polarizability
    polarvelocity true    # static dipole polarizability, velocity gauge
    polardipquad  true    # dipole-quadrupole polarizability
    polarquadquad true    # quadrupole-quadrupole polarizability
    Tol           1e-8    # Alia, see: %method Z_Tol
end

%eprnmr
    gtensor       true    # calculate the g-tensor
    NMRShielding  1       # for chosen nuclei - specified with the Nuclei keyword
                  2       # for all nuclei, equivalent to the 'NMR' simple input
    Tol           1e-8    # Alia, see: %method Z_Tol
end
```

The CC multiplier and response equations have separate solver selectors:

| Keyword in `%autoci` | Available solvers | Equation |
| --- | --- | --- |
| `LambdaSolver` | `DIIS`, `POPLE`, `BHP22` | Unperturbed CC multipliers |
| `RespSolver` | `DIIS`, `POPLE`, `BHP22`, `GMRES` | CC response |

`BHP22` selects the Davidson-type linear solver. Pople is the default
response solver. ORCA 7 improves the control of
numerical noise associated with permutational symmetry in the iterative
transformations. This also improves convergence with the existing Pople
solver, particularly for difficult UHF magnetic-response calculations.
GMRES is an alternative for non-Hermitian response equations when
convergence is difficult:

```orca
%autoci
  RespSolver GMRES
end
```

These selectors control the CC equations. The `Solver` keywords in
`%elprop` and `%eprnmr` control the CPSCF equations.
The quintet-density and explicit two-electron SOC options are described in
{ref}`sec:spectroscopyproperties.epr.d.autoci` and
{ref}`sec:spectroscopyproperties.epr.g.autoci`, respectively.

(sec:modelchemistries.autoci.autociresp.examples)=
### Input Examples

Highly accurate NMR shielding for HF:
```
! AUTOCI-CCSD(T) NMR pcsseg-4 cc-pwcv5z/c ExtremeSCF

%autoci
  STol 1e-10
  density relaxed
end

%eprnmr
  Tol 1e-12
end

%coords
  CTyp xyz
  Charge 0
  Mult 1
  Units bohrs
  coords
    H  0.00000000  0.00000000  1.64411926
    F  0.00000000  0.00000000 -0.08721704
  end
end
```

The recommended unrelaxed CCSD/common-gauge/SOMF input is given in
{ref}`sec:spectroscopyproperties.epr.g.autoci`. The following example
instead illustrates an orbital-relaxed GIAO-CCSD(T) g-tensor for NH with
the effective nuclear-charge SOC operator (see
{ref}`sec:spectroscopyproperties.soc`):
```
! UHF cc-pVTZ G-Tensor ExtremeSCF AUTOCI-CCSD(T)
! NoFrozenCore Bohrs

%rel 
  SOCType 1
  Zeff[1] = 1.0   # H
  Zeff[7] = 4.55  # N
end

%eprnmr
  Ori GIAO
  Tol 1e-10
end

%autoci
  STol 1e-9
  Density relaxed
end

# NH radical
* xyz 0 3
N 0.0  0.0  0.0
H 0.0  0.0  1.957794
*  
```

For the SOMF operator, replace the `%rel` block with:
```
%rel 
  SOCType 3
  SOCFlags 1,4,4,0
end
```

(sec:modelchemistries.autoci.eomcc)=

## Excited States with EOM-CCSD

The EOM-CCSD method is implemented within ORCA-AGE. In this framework, excited state energy, absorption intensity, analytic nuclear gradient, excited-state geometry optimization and numerical frequencies from the analytic gradient can be obtained. Both RHF and UHF references are available for the mentioned features. The implementation follows the theory described in Refs. {cite}`stantonbartlett1993eomcc,stanton1993grad,kallaygauss2004eomprop`.

The method can be requested on the simple input line or through `CIType`:

```orca
! RHF cc-pVDZ AUTOCI-EOM-CCSD
```

```orca
%autoci
  CIType EOM-CCSD
end
```

This module is independent of the EOM-CCSD implementation in `%mdci` (see [Excited States via EOM-CCSD](sec:spectroscopyproperties.eom)). The two use different keywords and blocks.

(sec:modelchemistries.autoci.eomcc.energies)=
### Excited State Wavefunction and Energy

The number of excited states to be solved can be set using `NRoots`. AUTOCI-EOM-CCSD is triggered after an AUTOCI CCSD ground state calculation. The CCSD step is controlled by keywords `STol`, `ETol`, `MaxIter`, `MaxDIIS`, and `DIISStartIter` while the EOMCCSD step uses keywords `EOMCC_RTol`, `MaxIter` and `EOMCC_MaxDim`. These are explained below in the keyword section.

For a closed-shell molecule, an RHF reference gives only singlet excited states, while a UHF reference gives both singlets and triplets. A simple example using the water molecule is shown below. With an RHF reference, five singlet excited states are requested, and if triplet states are desired, then a UHF reference could be used. For open-shell molecules, a UHF reference is the only available option (see the NH₂ example with doublet ground state in {ref}`sec:modelchemistries.autoci.eomcc.absorption`). AUTOCI EOM-CCSD based features do not support Frozen core approximation and correlates all electrons, thus input should be limited with the usage of keyword `NoFrozenCore`.

```orcainput
#
# Computes five singlet excited states of H2O molecule
#
!RHF cc-pVDZ AUTOCI-EOM-CCSD VeryTightSCF NoFrozenCore

%autoci
  NRoots = 5
end

! Bohrs
* xyz 0 1
O         0.00000009     0.14322584     0.00000000
H        -1.63803779    -1.13654842     0.00000000
H         1.63803634    -1.13654955     0.00000000
*
```

:::{raw} html
<div style="max-height: 33rem; overflow: auto;">
:::

```text
----------------------------------- State  1 -----------------------------------
  Total energy:     -75.967304230 au
  Excitation energy: 0.246401577 au        6.705 eV

  Ground state amplitude:    0.000000000
  Largest amplitudes: 
        IA      4 ->    5      0 ->    0     0.679332769
        IA      4 ->    8      0 ->    0    -0.085968280
      IJAB      4 ->    5      2 ->    6     0.070996168
      IJAB      4 ->    5      3 ->    5     0.060127495
      IJAB      4 ->    5      4 ->   10    -0.049253271
      IJAB      4 ->   10      4 ->    5    -0.049253271
      IJAB      4 ->    5      1 ->    5    -0.044520634
      IJAB      4 ->    6      2 ->    5     0.043089162
      IJAB      4 ->    5      2 ->    7     0.038477083
      IJAB      4 ->    5      3 ->    9    -0.032677462
      IJAB      4 ->    5      3 ->    8    -0.027095492
        IA      4 ->    9      0 ->    0    -0.025346223
      IJAB      4 ->    5      2 ->   11    -0.023260640
      IJAB      4 ->    6      2 ->    8    -0.023102372
        IA      4 ->   16      0 ->    0     0.021942354

  
----------------------------------- State  2 -----------------------------------
  Total energy:     -75.900073099 au
  Excitation energy: 0.313632708 au        8.534 eV

  Ground state amplitude:   -0.000000000
  Largest amplitudes: 
        IA      4 ->    6      0 ->    0     0.672649546
        IA      4 ->    7      0 ->    0     0.126098324
      IJAB      4 ->    6      2 ->    6     0.078020691
      IJAB      4 ->    6      3 ->    5     0.055811512
        IA      4 ->   11      0 ->    0    -0.051052738
      IJAB      4 ->    6      4 ->   10    -0.044080503
      IJAB      4 ->   10      4 ->    6    -0.044080503
      IJAB      4 ->    5      3 ->    6     0.035258907
      IJAB      4 ->    6      2 ->    7     0.033533824
      IJAB      4 ->    5      2 ->    5     0.031742533
      IJAB      4 ->    6      1 ->    5    -0.031704729
      IJAB      4 ->    6      3 ->    8    -0.028258068
      IJAB      4 ->    6      3 ->    9    -0.027427147
      IJAB      4 ->    5      2 ->    8    -0.024181575
      IJAB      4 ->    5      3 ->    7     0.024126465

  
----------------------------------- State  3 -----------------------------------
  Total energy:     -75.859329436 au
  Excitation energy: 0.354376371 au        9.643 eV

  Ground state amplitude:    0.026453274
  Largest amplitudes: 
        IA      3 ->    5      0 ->    0     0.671930787
      IJAB      3 ->    5      3 ->    5     0.114274309
        IA      2 ->    6      0 ->    0    -0.094898716
        IA      3 ->    8      0 ->    0    -0.063619773
      IJAB      3 ->    5      2 ->    6     0.057955465
        IA      1 ->    5      0 ->    0     0.050231919
      IJAB      3 ->    6      3 ->    6     0.041656902
      IJAB      3 ->    5      3 ->    9    -0.038670577
      IJAB      3 ->    9      3 ->    5    -0.038670577
        IA      2 ->    7      0 ->    0    -0.038074543
      IJAB      3 ->    6      2 ->    5     0.033580512
      IJAB      3 ->    5      3 ->    8    -0.030037522
      IJAB      3 ->    8      3 ->    5    -0.030037522
      IJAB      4 ->   10      3 ->    5    -0.029163416
        IA      4 ->   10      0 ->    0     0.029142556

  
----------------------------------- State  4 -----------------------------------
  Total energy:     -75.795658223 au
  Excitation energy: 0.418047584 au       11.376 eV

  Ground state amplitude:   -0.000000009
  Largest amplitudes: 
        IA      3 ->    6      0 ->    0     0.657700659
        IA      2 ->    5      0 ->    0    -0.159012673
      IJAB      3 ->    5      3 ->    6     0.088174814
      IJAB      3 ->    6      3 ->    5     0.088174814
        IA      3 ->    7      0 ->    0     0.088002021
      IJAB      3 ->    6      2 ->    6     0.052642356
        IA      3 ->   11      0 ->    0    -0.050921645
        IA      2 ->    8      0 ->    0     0.046607332
      IJAB      3 ->    6      3 ->    8    -0.038199423
      IJAB      3 ->    8      3 ->    6    -0.038199423
      IJAB      3 ->    5      3 ->    7     0.032381408
      IJAB      3 ->    7      3 ->    5     0.032381408
      IJAB      3 ->    6      3 ->    9    -0.032362245
      IJAB      3 ->    9      3 ->    6    -0.032362245
      IJAB      3 ->    5      2 ->    5     0.030923945

  
----------------------------------- State  5 -----------------------------------
  Total energy:     -75.748056181 au
  Excitation energy: 0.465649626 au       12.671 eV

  Ground state amplitude:    0.000000013
  Largest amplitudes: 
        IA      2 ->    5      0 ->    0     0.668761622
        IA      3 ->    6      0 ->    0     0.160947619
      IJAB      2 ->    5      2 ->    6     0.084322187
      IJAB      2 ->    6      2 ->    5     0.084322187
        IA      2 ->    8      0 ->    0    -0.047486291
      IJAB      3 ->    6      2 ->    6     0.043737656
        IA      2 ->    9      0 ->    0    -0.030960295
      IJAB      3 ->    5      2 ->    5     0.027869648
      IJAB      3 ->    7      1 ->    5     0.024758714
      IJAB      3 ->    5      3 ->    6     0.024713048
      IJAB      3 ->    6      3 ->    5     0.024713048
      IJAB      4 ->   10      2 ->    5    -0.020454493
        IA      3 ->    7      0 ->    0    -0.020449387
      IJAB      2 ->    5      2 ->    7     0.020101667
      IJAB      2 ->    7      2 ->    5     0.020101667
```

:::{raw} html
</div>
:::

(sec:modelchemistries.autoci.eomcc.absorption)=
### One-photon Absorption Spectrum

AUTOCI EOMCCSD is connected to the One Photon Spectroscopy (OPS) tool (see [One Photon Spectroscopy](sec:spectroscopyproperties.ops)). 
A spectrum run solves the ground-state lambda equations and the left-hand eigenvectors corresponding to the right-hand eigenvector solution (an energy-only run solves the right-hand eigenvectors). It then builds the right and left transition densities from the ground state to each excited state root. These transition density matrices are then fed to the OPS tool to obtain the moments and the absorption intensities. Also to be mentioned, the transition moments in the one-photon spectrum are unrelaxed, the response of the cluster amplitudes are not included.

To compute the UV/Vis absorption spectrum, set `DoUV true` in the `OPS` sub-block of `%autoci`. Below is an input and output snippet for the absorption spectrum of the open-shell molecule NH₂.

```orcainput
#
# Excited states and absorption spectrum of open-shell NH2 molecule
#
!UHF cc-pVDZ AUTOCI-EOM-CCSD ExtremeSCF NoFrozenCore 

%autoci
  STol = 1.0e-09 
  NRoots = 5 
  EOMCC_RTol = 1.0e-9 
  OPS
    DoUV true
  end
end 

* xyz 0 2
N      0.000000    0.000000    0.000000
H      1.038390    0.000000    0.000000
H     -0.220766    1.014651    0.000000
*
```

```text
--------------------------------------------------------------------
                    SPECTRUM FOR LEFT-RIGHT TRANSITION MOMENTS
--------------------------------------------------------------------


----------------------------------------------------------------------------------------------------
                     ABSORPTION SPECTRUM VIA TRANSITION ELECTRIC DIPOLE MOMENTS
----------------------------------------------------------------------------------------------------
     Transition      Energy     Energy  Wavelength fosc(D2)      D2        DX        DY        DZ
                      (eV)      (cm-1)    (nm)                 (au**2)    (au)      (au)      (au)
----------------------------------------------------------------------------------------------------
  0-2A  ->  1-2A    2.321702   18725.8   534.0   0.002621419   0.04609  -0.00000  -0.00000   0.21253
  0-2A  ->  2-2A    6.806067   54894.6   182.2   0.000000000   0.00000  -0.00000   0.00000  -0.00000
  0-2A  ->  3-2A    8.204087   66170.4   151.1   0.005003484   0.02489   0.09874   0.12253   0.00000
  0-2A  ->  4-2A    8.365486   67472.2   148.2   0.016473815   0.08038   0.00000   0.00000   0.28178
  0-2A  ->  5-2A    9.210987   74291.6   134.6   0.096929393   0.42953   0.40731   0.50546   0.00000
*The positivity of oscillator strengths is not guaranteed in non-Hermitian theories.
```

(sec:modelchemistries.autoci.eomcc.optimization)=
### Excited-State Geometry Optimization

EOMCCSD analytical gradients can be computed here in the AUTOCI module. Gradients and geometry optimizations are set up the same way as for [CIS/RPA/TDDFT Excited State Geometry Optimization](sec:spectroscopyproperties.tddft.geometry). To compute the gradient for a higher excited state, `NRoots` excited states are computed, and the state of interest is selected using `IRoot`. Because the target state must be among the computed roots, `NRoots` must be at least `IRoot`. 

```orca
%autoci
  NRoots 6
  IRoot  6
end
```

For a gradient run, `NRoots` R eigenvectors are computed along with their corresponding L eigenvectors. Then, for the selected state through `IRoot`, relaxed 1- and 2-particle densities are computed. Both the ground-state CCSD T amplitudes and the molecular orbitals are relaxed. T Amplitude relaxation part is solved using DIIS solver same as CCSD, therefore uses the same keywords as CCSD (`STol`, `MaxIter`, `MaxDIIS`, and `DIISStartIter`). For the orbital relaxation part, the convergence tolerance for the CP-SCF equations can be set as 

```orca
%method
  Z_Tol = 1e-9
end
```

The energy order of the excited states can change along the geometry iterations, so the same root index may not refer to the same state throughout an optimization. The orbital order can also change, so the R coefficients and T amplitudes cannot be compared directly between geometries either. `FollowIRoot` (default `true`) therefore tracks the state based on similarity of transition densities between geometries. At the first geometry, the requested `IRoot` is used. At each later geometry, `IRoot` is set to the root whose right and left transition densities overlap most with those of the previous geometry. `FIRSThresh` (default 0.5) is the minimum accepted overlap. If no root reaches it, the previous `IRoot` and the saved densities are kept. The following is an input example for an excited state geometry optimization run.

```
#
# Geometry optimization of second singlet excited state of CH+
#
!RHF cc-pVDZ AUTOCI-EOM-CCSD TightSCF NoFrozenCore Opt

%autoci
  NRoots 4  
  IRoot 2   # setting excited state of interest
  FollowIRoot true
  FIRSThresh 0.6
end

! Bohrs
* xyz 1 1
C        -0.00000000     0.00000000     0.16558134
H         0.00000000     0.00000000    -1.97154866
*
```

(sec:modelchemistries.autoci.eomcc.keywords)=
### Keywords

:::{tabularcolumns} \Y{0.18}\Y{0.12}\Y{0.25}\Y{0.45}
:::
(tab:modelchemistries.autoci.keywords.eom)=
:::{flat-table} `%autoci` Block Input Keywords for EOM Excited States.
:header-rows: 1
:class: longtable footnotesize

* - Keyword
  - Default
  - Options
  - Description
* - `NRoots`
  - 1
  -
  - `NRoots` excited states are computed
* - `MaxIter`
  - 50
  -
  - Maximum number of iterations for the Davidson diagonalization algorithm
* - `EOMCC_Guess`
  - `CIS`
  - `CIS`, `ORBEDIFF`
  - Guess vectors
* - `EOMCC_MaxDim`
  - 10
  -
  - Sets the Davidson expansion space i.e., `EOMCC_MaxDim` * `NRoots`
* - `EOMCC_RTol`
  - 1e-5
  -
  - Residual convergence tolerance
* - `IRoot`
  - 1
  - `1` … `NRoots`
  - The state to be optimized
* - `FollowIRoot`
  - true
  - true/false
  - Update `IRoot` from the transition-density overlap
* - `FIRSThresh`
  - 0.5
  -
  - Follow IRoot overlap threshold
:::

(sec:modelchemistries.autoci.ficmrci)=
## Fully Internally Contracted MRCI (FIC-MRCI)
```{index} FIC-MRCI
```

Starting point for any multireference approach is a reference
wavefunction that consists of multiple determinants or configurations
state functions (CSFs). In many instances this is the complete active
space SCF (CASSCF) wavefunction. In the uncontracted MRCI approach, as
implemented in the `orca_mrci` module, the wavefunction is expanded in
terms of excited CSFs that are generated by considering excitations with
respect to all reference CSFs. The methodology scales with the number of
reference CSFs and hence is restricted to small reference spaces.
Moreover, the configuration driven algorithm used in `orca_mrci` keeps
all integrals in memory, which further limits the overall size of the
molecule.

Internal contraction as proposed by Meyer and Siegbahn avoids these
bottlenecks {cite}`siegbahn_direct_1980,meyer_configuration_1977`. Here,
excited CSFs are generated by applying the excitation operator to the
reference wavefunction as whole. The fully internally contracted MRCI
(FIC-MRCI) uses the same internal contraction scheme as
the FIC-NEVPT2 (aka PC-NEVPT2). The entire methodology as well as a
comparison with the conventional uncontracted MRCI is reported in our
article {cite}`sivalingam_comparison_2016`. The CEPA0, ACPF and AQCC variants
are straight forward adoptions {cite}`saitowfic`. The residue of the FIC-MRCI
ansatz

$$
R_K=\braket{\Phi^{pr}_{qs}| \hat H - E^\text{CAS}-\lambda E_{c}|\Psi^\text{FIC} },
$$ (residualfic)

is modified by the factor

$$\lambda = \left\{\begin{array}{cc}
1  & \text{MRCI} \\
0  & \text{CEPA0} \\
\frac{2}{N_{e} }  & \text{ACPF}\\
\frac{1-(N_e-3)(N_e-2) }{N_e\cdot(N_e-1) } & \text{AQCC}
\end{array}
\right.$$

Here, $E_{c}$ is the correlation energy and $\Phi^{pr}_{qs}$ denote the
internally contracted CSF that arise from the action of the spin-traced
excitation operators on the CAS-CI reference wave function

$$\Phi^{pr}_{qs}=E^p_qE^r_s \ket{\Psi^\text{CAS} }.$$

In case of ACPF and AQCC, the $\lambda$ factor explicitly depends on the
number of correlated electrons ($N_{e}$).

The general input structure is like that of the CASSCF module, e.g., the
following example input reads an arbitrary set of orbitals and starts
the FIC-MRCI calculation. The internal contracted formalism requires
CAS-CI reduced densities up to fourth-order, which can be expensive to
construct. By default, the density construction is sped up using the
prescreening (PS) approximation reported in Section
{ref}`sec:modelchemistries.nevpt2`.{cite}`guo_nevpt2_approx1_2021`

```orca
!def2-tzvp moread allowrhf noiter nofrozencore
%moinp "start.gbw"  # could be from CASSCF

%autoci
citype   FIC-MRCI      # Fully internally contracted MRCI (singles, doubles)
         FIC-CEPA(0)   # CEPA0 version of FIC-MRCI
         FIC-ACPF      # ACPF  version of FIC-MRCI
         FIC-AQCC      # AQCC  version of FIC-MRCI
         FIC-DDCI3     # FIC-MRCI without the IJAB excitation

# CAS-CI reference wavefunction
nel 2
norb 2
mult 1,3
nroots 3,1

nthresh 1e-6  # removal of linear dependencies in the IC-CSFs
D3TPre        1e-14 # default density truncation of the 3-RDM
D4TPre        1e-14 # default density truncation of the 4-RDM

# Davidson correction for the FIC-MRCI
DavidsonOpt 0  # none (default)
            1  # Davidson correction
end
```

Currently, the program is capable of computing total energies and
vertical excitation energies.

### Input Example

```orca
# potentially "!FIC-CEPA(0)" omitting the %autoci block.
!def2-SVP  

# get CASSCF orbitals and define states
%casscf
  nel 8
  norb 6
  mult 3
  nroots 1
end

# run FIC-CEPA(0)
%autoci
  # CAS settings are automatically copied from the %casscf block, if 
  # not defined in %autoci
 
  citype FIC-CEPA(0)
end

# O2 molecule
*xyz 0 3
O 0 0 0 
O 0 0 1.28
*
```


(sec:modelchemistries.autoci.ficmrcc2)=
## Fully Internally Contracted MRCC (FIC-MRCC)
```{index} FIC-MRCC
```

Several approaches have been taken towards extending CC theory to work with
genuinely multiconfigurational reference wave functions {cite}`Lyakh2012`,
yet none of these approaches has found widespread adoption. As of 2011,
the internally contracted MRCC theory has had a revival, with a rigorous
theoretical investigation of several approximations that also proved its
orbital invariance {cite}`Evangelista2011` and a first report of a
polynomial-scaling code obtained through automatic equation
generation {cite}`Hanauer2011`.

Our implementation in ORCA is akin to the previously published
formulations in Refs. {cite}`Evangelista2011,Hanauer2011`, although
everything is formulated rigorously in terms of the spin-free excitation
operators
$\hat E_q^p = \hat a^{p\alpha }\hat a_{q\alpha } + \hat a^{p\beta }\hat a_{q\beta }$,
using an improved version of the ORCA-AGE code generator.{cite}`lechner2024code` To begin
with, the *ansatz* for the wave function is

$$\begin{aligned}
|\Psi \rangle  = \text{e}^{\hat T}|0\rangle \;, \end{aligned}$$ (eq:MRCC-ansatz)

where $|0\rangle$ denotes a zeroth order CASSCF reference wave function
and the cluster operator can be written as (Einstein's summation
convention implied)

$$
  \hat T = \frac{1}{2}t_{ab}^{ij}\hat E_i^a\hat E_j^b + t_{ab}^{it}\hat E_i^a\hat E_t^b + \frac{1}{2}t_{ab}^{tu}\hat E_t^a\hat E_u^b + t_{at}^{ij}\hat E_i^a\hat E_j^t + t_{au}^{it}\hat E_i^a\hat E_t^u \\
    + t_{ua}^{it}\hat E_i^u\hat E_t^a + t_{av}^{tu}\hat E_t^a\hat E_u^v + \frac{1}{2} t_{tu}^{ij}\hat E_i^t\hat E_j^u + t_{uv}^{it}\hat E_i^u\hat E_t^v\;.
$$

Note that we do not use normal order in the cluster operator.

Inserting the *ansatz* from Eq. {eq}`eq:MRCC-ansatz` into the Schrödinger equation and
pre-multiplying with the inverse exponential, we obtain the similarity
transformed Hamiltonian and the energy expression,

$$\begin{aligned}
    \bar H|0\rangle  = \text{e}^{ - \hat T}\hat H\text{e}^{\hat T}|0\rangle  = E|0\rangle \;.\end{aligned}$$

In our code, the similarity-transformed Hamiltonian is truncated after
the quadratic terms since that approximation has been found to only have
minor impact on the accuracy of the method {cite}`Evangelista2011`,

$$\begin{aligned}
    \bar H \approx \hat H + [\hat H,\hat T] + \frac{1}{2}[[\hat H,\hat T],\hat T]\;.\end{aligned}$$

The residual conditions are subsequently obtained by projecting with
contravariant excited functions $\langle \tilde \Phi _P|$ onto the
Schrödinger equation,

$$\begin{aligned}
{ r_P} = \langle \tilde \Phi _P|\bar H|0\rangle \;.\end{aligned}$$

For a definition of the contravariant projection functions, we refer to
Ref. {cite}`sivalingam_comparison_2016` since this FIC-MRCC implementation
uses the same contravariant functions as the published FIC-MRCI
implementation. Despite using contravariant projection functions, this
is not sufficient to remove all linear dependencies from the set of
projection functions $\{ \tilde\Phi_P \}$, i.e. the metric matrix

$$\begin{aligned}
    S_{PQ} &= \braket{\tilde\Phi_P | \tilde\Phi_Q} \ne \delta_{PQ}\end{aligned}$$

has off-diagonal elements *within* excitation classes and between
classes with the same number of inactive and virtual indices (ITAU and
ITUA). Hence, the set of projection functions needs to be
orthonormalized, which is achieved with Löwdin's canonic
orthogonalization in the AUTOCI module.[^1]

(sec:autoci.ficmrcc.example.detailed)=
### Input Example

The FIC-MRCC module can be started by specifying the `CIType` keyword in
the `%autoci` block or by adding `FIC-MRCC` to the simple input line of
an ORCA input file. The following example computes the singlet ground
state energy of four hydrogen atoms arranged as a square with a side
length of $2 a_0$, which is commonly known as the H4
model {cite}`Jankowski1980`.

```orcainput
! cc-pVTZ Bohrs  # it is possible to add the `FIC-MRCC' keyword here
                 # and omit the %autoci block below

%maxcore 10000

# get CASSCF orbitals and define states.
%casscf
  nel 2
  norb 2
  mult 1
  nroots 1
end

# run FIC-MRCC
%autoci  
  # CAS settings are automatically copied from the %casscf block, if 
  # not defined in %autoci
  citype fic-mrcc
  
  # optional parameters
  nthresh 1e-6        # default removal of linear dependencies in the IC-CSFs
  D3TPre        1e-14 # default density truncation of the 3-RDM
  D4TPre        1e-14 # default density truncation of the 4-RDM
  D5TPre        1e-14 # default density truncation of the 5-RDM
  Density  linearized  # compute the linearized density (not default).
end

* int 0 1
  H 0 0 0 0.0  0.0 0.0
  H 1 0 0 2.0  0.0 0.0
  H 2 1 0 2.0 90.0 0.0
  H 1 2 3 2.0 90.0 0.0
*
```

In this example, ORCA will first run a state-specific CASSCF
calculation, and then immediately continue with the fic-MRCC calculation
on top of the CASSCF solution from the first step. It is, however, not
required to always run a CASSCF calculation before the `autoci` module.
Any ORCA `gbw/mp2nat/…` file is accepted through `%moinp`, although that
route requires the user to specify the active space in the `autoci`
block. `autoci` will then compute a CASCI solution with the provided
input orbitals and use that information to drive the correlated
calculations.

Please be aware that FIC-MRCC is a very extensive theory, which leads to
long run times. The computational effort depends mainly on the number of
orbitals, the number of total electrons and the size of the active
space. On modestly modern hardware, calculations of $\sim 300$ orbitals
with a CAS(2,2) should be readily achievable. For larger active spaces,
such as a CAS(6,6), calculations with a total of $\sim 200$ orbitals
will also complete within a day.

:::{warning}
The module allocates larger chunks of memory on the stack, which might exceed the default stack size limit on some operating systems. See the [Stack Size Limit](sec:essentials.stacksize) section for more details.
The limits can be lifted by the user, e.g. under Linux with `ulimit -s unlimited`. The exact recipe depends on the operating system.
:::

(sec:modelchemistries.autoci.ricmrcc)=
```{index} RIC-MRCCSD, RIC-MRCC
```
## Renormalized Internally Contracted MRCC (RIC-MRCCSD)

The renormalized internally contracted multireference coupled cluster method with single and double excitations (RIC-MRCCSD) introduced by Feldmann and Reiher{cite}`feldmann2024ricmrcc` is an efficient **size-consistent** formulation of multireference coupled cluster theory.
Unlike NEVPT2 and FIC-MRCC that require up to four- and five-body reduced density matrices (RDMs), respectively, RIC-MRCCSD only needs up to **three-body RDMs** making it particularly amenable to large active space calculations.
The spin-free implementation in ORCA, described by Szenes et al.{cite}`szenes2026ricmrcc`, retains the **same** formal computational **scaling** as **RHF-CCSD**, allowing its application to systems with large numbers of orbitals.
As a demonstration of its computational efficiency, the ground-state energy of a vitamin B12 model comprising 809 orbitals using a CAS(12, 12) was obtained in under four days using a single 32-core CPU.{cite}`szenes2026ricmrcc`

In terms of accuracy, RIC-MRCC typically performs better than conventional second-order perturbation theory such as CASPT2 and NEVPT2 as illustrated in {numref}`fig:autoci.ricmrcc.tm`.

(fig:autoci.ricmrcc.tm)=
```{figure} ../../images/ricmrcc-tm.*
:width: 100%
:alt: Excitation-energy errors for transition-metal ions.

Excitation-energy errors, alongside aggregate mean absolute differences (MAD), relative to experiment for 14 transition-metal ions, comparing multireference methods and RIC-MRCCSD with various values of the flow parameter $s$ across two active space sizes. *For the CAS(3d + 4d) active space at $s = 0.5$, RIC-MRCCSD did not converge for Co(III), Ni(III) and Cu(III). That MAD is therefore computed over the remaining 44 of the 56 states.
Adapted from Szenes et al.{cite}`szenes2026ricmrcc`
```
However, many-body formulations of MRCC, such as the RIC-MRCC, are prone to convergence problems.
In RIC-MRCC, this is mitigated by regularizing the amplitudes, which in turn introduces a free parameter $s$, set to $s=0.5$ by default.
This parameter allows a smooth transition between the initial CASSCF ($s=0$) and exact MRCC ($s\to\infty$) solutions.
Smaller values improve stability and convergence, whereas larger values increase accuracy at the cost of slower or potentially failed convergence.{cite}`szenes2026ricmrcc`
This is illustrated in {numref}`fig:autoci.ricmrcc.tm` where the larger active space, containing the double-d shell, fails to converge for certain states with $s=0.5$.
In this case, the calculation should be restarted with a smaller flow parameter.

(sec:modelchemistries.autoci.ricmrcc.theory)=
### Theory

RIC-MRCC is an extension of the Evangelista's driven similarity renormalization group (DSRG){cite}`li2019multiref` to non-unitary similarity transforms.
It relies on an internally contracted ansatz as in Eq. {eq}`eq:MRCC-ansatz` with the cluster operator restricted to singles and doubles excitation and written in generalized normal ordered form{cite}`kutzelnigg1997wick` with respect to the CAS reference wavefunction

$$
\hat{T} = \sum_{k}^{\mathbb{H}} \sum_{c}^{\mathbb{P}} t^{c}_{k}\{\hat{a}^{c}_{k}\}  + \frac{1}{4} \sum_{kl}^{\mathbb{H}}\sum_{cd}^{\mathbb{P}} t_{kl}^{cd} \{\hat{a}^{cd}_{kl}\}
$$ (eq:modelchemistries.autoci.ricmrcc.cluster-operator)

where $\mathbb{H}$ denote the hole space comprised of all partially occupied orbitals (internal and active) while $\mathbb{P}$ refers to the particle space comprised of all partially unoccupied orbitals (active and virtual).
Excitations involving only active indices are neglected in our formalism.

The Hamiltonian is similarity transformed by the cluster operator and expanded by the Baker--Campbell--Hausdorff expansion truncated at the second commutator

$$
\overline{H} = e^{-\hat{T}} \hat{H}e^{\hat{T}} \approx \hat{H} + [\hat{H}, \hat{T}] + \frac{1}{2} [[\hat{H}, \hat{T}], \hat{T}],
$$ (eq:modelchemistries.autoci.ricmrcc.bch)

which is an established approximation in MRCC.{cite}`hanauer2011icmrcc,evangelista2011icmrcc`

Conventional CC theories define the residuals by projecting the Schrödinger equation on to excited configurations which is a major source of instabilities in the multi-reference case due to the linear dependencies in the excitation manifold.
RIC-MRCC avoids this issue by expanding $\overline{H}$ in terms of many-body operators

$$
\overline{H} = H_{0} + \sum_{pq}^{\mathbb{G}} \overline{H}^{p}_{q}\{\hat{a}^{p}_{q}\} + \frac{1}{4} \sum_{pqrs}^{\mathbb{G}} \overline{H}^{pq}_{rs} \{\hat{a}^{pq}_{rs}\}
$$ (eq:modelchemistries.autoci.ricmrcc.hbar-manybody)

and setting the individual matrix elements $\overline{H}^{p}_{q}$ and $\overline{H}^{pq}_{rs}$ to vanish, thereby defining the residuals of the method.
Note that the resulting equations only differ in the multireference case as they reduce to the projected equations for single reference wavefunctions.
Additionally, to mitigate the cost of the method, select expensive equations have been judiciously discarded such that only up to three-body reduced density matrices are needed from the active space.{cite}`feldmann2024ricmrcc` This makes the method particularly suitable to large active space calculations.

:::{note}
RIC-MRCC expects orbitals in semicanonical form in the occupied, active and virtual spaces.
ORCA automatically performs this canonicalization for each reference state. 
:::

(sec:modelchemistries.autoci.ricmrcc.flow)=
### Flow Parameter and Convergence

Small energy denominators are regularized through the flow parameter $s$.
Denoting an amplitude and its many-body residual by $t_\nu$ and $r_\nu$,
respectively, the amplitude update is given by

$$
t_{\nu} \leftarrow (t_{\nu}\Delta_{\nu} + r_{\nu}) \frac{1 - e^{-s\Delta_{\nu}^{2}}}{\Delta_{\nu}}
$$ (eq:modelchemistries.autoci.ricmrcc.flow-update)

where $\Delta_\nu = \epsilon_k + \epsilon_l + \ldots - \epsilon_c - \epsilon_d$ refers the generalized Møller--Plesset denominators with $\nu$ corresponding to compound indices.
The factor multiplying the numerator tends to zero for vanishing denominators, preventing divergent updates.
This equation, however, introduces a free parameter $s$ referred to as the _flow_, inherited from DSRG theory, which serves to mitigate intruder states by damping their amplitudes.
This comes with a tradeoff: increasing $s$ recovers more correlation but also raises the chance of instabilities in the iterative scheme.
The regularization admits two important limits:
- At $s = 0$ all amplitudes vanish and the reference CAS energy is recovered
- As $s \rightarrow \infty$ regularization is entirely eliminated, the full many-body MRCC equations are recovered

The `%autoci` keyword `Flow` in ORCA specifies $s$.
Unfortunately, there is no universally optimal flow parameter.
A default value of $s=0.5$ has empirically been shown to be exhibit a good balance between accuracy and stability, however for highly degenerate active spaces, smaller values might be necessary to ensure the convergence of the scheme.{cite}`szenes2026ricmrcc`

(sec:modelchemistries.autoci.ricmrcc.example)=
### Input Example

RIC-MRCCSD is selected with `CIType RIC-MRCCSD` in the `%autoci` block or with the simple input keyword `! RIC-MRCCSD`.
As for the other multireference AUTOCI methods, the active space and roots are copied from the `%casscf` block unless explicitly specified in `%autoci`.
The following example computes the singlet ground-state energy of N$_2$ with a CAS(6,6) reference:

```orcainput
! def2-SVP

%casscf
  NEl 6
  NOrb 6
  Mult 1
  NRoots 1
end

%autoci
  CIType RIC-MRCCSD
  Flow 0.5             # default flow value
end

* xyz 0 1
N 0.0 0.0 0.0
N 0.0 0.0 1.1
*
```

(sec:modelchemistries.autoci.ficnevpt)=
## Fully Internally Contracted NEVPT (SD)
```{index} FIC-NEVPT
```

Perturbation theory is a cost-effective alternative to the previously mentioned FIC-MRCI and FIC-MRCC methods. 
Most often, a reasonable description of electron correlation is already achieved at the second order of the expansion. 
The CASSCF module features an efficient implementation of the second-order methods, that are able to tackle large molecules 
and active spaces. For more details and references on the second-order variants, we refer to the dedicated 
section {ref}`sec:modelchemistries.nevpt2`.\
In the following section, the focus is on higher orders of the n-electron valence state perturbation theory (NEVPT), 
that are available within the AUTOCI framework. Here, all integrals are computed and kept on disk, which limits the application
to approximately 700 atomic orbitals (AOs). The appearance of higher-order reduced density matrices is a common feature of 
internally contracted methods. 
Like FIC-NEVPT2, the higher order of the theory restricted to single and double excitations (SD) require at most the fourth-order reduced density matrix. Its computation 
can be accelerated with the prescreening method discussed in section
 {ref}`sec:modelchemistries.nevpt2`.{cite}`guo_nevpt2_approx1_2021,guo_nevpt2_approx2_2021`
In terms of computation time, the FIC-NEVPT4(SD) is as expensive as FIC-NEVPT3 or a single iteration of the FIC-MRCI method.

Starting from ORCA 7.0, the AUTOCI framework also supports incomplete
active-space reference wave functions, including restricted active spaces
(RAS), occupation restricted multiple active spaces (ORMAS), and arbitrary
sets of individually selected reference configurations (CFGs).

Furthermore, the AUTOCI module is connected to the common One Photon
Spectroscopy (OPS) and Quasi-Degenerate Perturbation Theory (QDPT) drivers.
This allows the computation of optical spectra, relativistically corrected
electronic states and magnetic properties within the fully internally
contracted multireference framework.

The corresponding properties are requested through the `OPS` and `REL`
subblocks of `%autoci`, respectively.

For further details on the spectroscopic properties and the relativistic
treatment, we refer to {ref}`sec:spectroscopyproperties.ops` and
{ref}`sec:spectroscopyproperties.qdpt_magnetic_properties.autoci`.


(sec:modelchemistries.autoci.ficnevpt.nevpt3)=
### FIC-NEVPT3
The FIC-NEVPT3 methodlogy is desribed in detail by Angeli et al.{cite}`angeli_nevpt3` With the first order wave function $\Psi^{(1)}$, the third order energy is given by the expression

$$E^{(3)}=\langle \Psi^{(1)}|V|\Psi^{(1)} \rangle.$$

(sec:modelchemistries.autoci.ficnevpt.nevpt4)=
### FIC-NEVPT4(SD)
The fourth-order perturbation theory requires the second order wave function, which, in principle, involves triple and quadruple
 excitation defining the second-order interacting space. The inclusion of the latter is computationally demanding. 
In the following we report an approximate solution, coined FIC-NEVPT4(SD), which is restricted to the first-order 
interacting space - the single and double excitations with respect to the reference wave function. This method is reported and analyzed in more detail by Kempfer et al.{cite}`kempfer_nevpt4sd` 
Denoting the second order wave function with $\Psi^{(2)}$, the fourth order energy is readily expressed as 

$$E^{(4)} = \langle\Psi^{(1)}|V|\Psi^{(2)}\rangle - E^{(2)}\langle\Psi^{(1)}|\Psi^{(1)}\rangle.$$

The second contribution in the expression above, $E^{(2)}\langle\Psi^{(1)}|\Psi^{(1)}\rangle$, is a renormalization term. As discussed in the paper,{cite}`kempfer_nevpt4sd` the renormalization term is dropped (default) as it destroys the size consistancy in the absence of the exact quadruple excitations.

The 4-RDM is constructed and kept in memory by default. Following the recipe of Kollmar et al.{cite}`kollmar_d4efficient_2021`, the explicit 4-RDM construction can be avoided with the keyword `D4Step efficient`. At the expense of speed, the latter allows larger active spaces to be handled with a smaller memory footprint.

(sec:modelchemistries.autoci.ficnevpt.input)=
### Input Example

```orcainput
# potentially "!FIC-NEVPT4(SD)"/"!FIC-NEVPT3" instead of the %autoci block.
!def2-tzvp 

# get CASSCF orbitals and define the states
%casscf
    nel 8
    norb 6
    mult 3
    nroots 1
end


# run NEVPT4(SD)
%autoci
# CAS settings are automatically copied from the %casscf block, if 
# not defined in %autoci

 citype fic-nevpt4(sd)

 # Optional for larger active spaces: D4Step efficient

# optional parameters
nthresh 1e-6        # default removal of linear dependencies in the IC-CSFs
D3TPre        1e-14 # default density truncation of the 3-RDM
D4TPre        1e-14 # default density truncation of the 4-RDM

Density  Unrelaxed  # compute the unrelaxed density (not default).
end

# O2 molecule
* xyz 0 3
O 0 0 0
O 0 0 1.28
*
```

(sec:modelchemistries.autoci.ficnevpt.nevptx)=
### FIC-NEVPTX(SD)
```{index} FIC-NEVPTX
```
FIC-NEVPTX(SD) extends the FIC-NEVPT4(SD) to arbitrary orders. The wave function is expanded in the internally contracted single and double excitations of the CASSCF reference - the same space as in FIC-NEVPT2. A detailed account of the 
methodology is provided by Sivalingam and Neese.{cite}`sivalingam2026nevptx`
With the wave function corrections $\Psi^{(n)}$ at hand, the Wigner $2n+1$ relation yields the even and the odd energy contributions

$$E^{(2n)} = \langle \Psi^{(n-1)}|V|\Psi^{(n)} \rangle,$$ (eqn:modelchemistries.autoci.ficnevpt.nevptx.even)

$$E^{(2n+1)} = \langle \Psi^{(n)}|V|\Psi^{(n)} \rangle.$$ (eqn:modelchemistries.autoci.ficnevpt.nevptx.odd)

The recursion starts with the first-order wave function of FIC-NEVPT2 and is continued until the target order is reached. The computationally demanding step is the sigma-vector, 
$\sigma_K = \langle K|V|\Psi^{(n)} \rangle$, which involves at most the fourth-order reduced density matrix. Because the vector is recycled from order 
to order, an energy of order $m$ costs only about $m/2$ sigma-vector evaluations in addition to the initial FIC-NEVPT2 step.

As in FIC-NEVPT4(SD), the renormalization terms are neglected, which keeps the method approximately size-consistent at every order. In the infinite-order limit the expansion 
approaches the [FIC-CEPA(0)](sec:modelchemistries.autoci.ficmrci) wave function. Orders 5 to 10 of the 
series already provide energies between the MRCCSD and FIC-CEPA(0) values, and from the 7th order onwards the FIC-CEPA(0) limit is practically reached.{cite}`sivalingam2026nevptx` 
{numref}`fig:autoci.ficnevpt.nevptx.n2` shows this convergence for the N$_2$ ground state.

(fig:autoci.ficnevpt.nevptx.n2)=
```{figure} ../../images/nevptx_n2.*
:width: 100%
:alt: Convergence of the FIC-NEVPTX(SD) series for the N2 ground state towards the FIC-CEPA(0) limit.

Convergence of the FIC-NEVPTX(SD) correlation energy of the N$_2$ ground state (CAS(6,6), cc-pVDZ, $r = R_\mathrm{e}$) with increasing perturbation order $n$. The approximate full-CI (ICE) and 
MRCCSD energies are shown for reference. The inset magnifies the convergence region.
```

In contrast to the FIC-NEVPT3 and FIC-NEVPT4(SD) variants, the order of the theory has to be specified. FIC-NEVPTX(SD) is selected with `CIType FIC-NEVPTX(SD)` in the `%autoci` block, and the 
maximum energy order is requested with the `NEVPTOrder` keyword:

```orcainput
!cc-pvdz 

# get CASSCF orbitals and define the states
%casscf
    nel 6
    norb 6
    mult 1
    nroots 1
end


# run NEVPTX(SD)
%autoci
# CAS settings are automatically copied from the %casscf block, if 
# not defined in %autoci

 citype fic-nevptx(sd)
 NEVPTOrder 50       # compute the correlation energy up to (and including) order 50

# optional parameters
 nthresh 1e-6        # default removal of linear dependencies in the IC-CSFs
 D3TPre        1e-14 # default density truncation of the 3-RDM
 D4TPre        1e-14 # default density truncation of the 4-RDM

 Density  Unrelaxed  # compute the unrelaxed density (not default).
end

# N2 molecule
* xyz 0 1
N 0 0 0
N 0 0 1.098
*
```

The output reports the energy contribution of every order together with the cumulative correlation energy (EC) and the total energy (ETOT):

```orca
 ---------------------
 NEVPT50(SD) Results:
 ---------------------
 E(  0)  =   -109.090491750 Eh
 E(  1)  =      0.000000000 Eh
 E(  2)R =     -0.157508212 Eh  ->> NEVPT  2(SD): EC=    -0.157508212 Eh   ETOT=  -109.247999963 Eh
 E(  3)R =     -0.021606542 Eh  ->> NEVPT  3(SD): EC=    -0.179114754 Eh   ETOT=  -109.269606504 Eh
 E(  4)R =     -0.007640288 Eh  ->> NEVPT  4(SD): EC=    -0.186755042 Eh   ETOT=  -109.277246792 Eh
 E(  5)R =     -0.002567894 Eh  ->> NEVPT  5(SD): EC=    -0.189322936 Eh   ETOT=  -109.279814686 Eh
 ...
 E( 50)R =     -0.000000000 Eh  ->> NEVPT 50(SD): EC=    -0.191744498 Eh   ETOT=  -109.282236248 Eh

 --------------------------------- NEVPT Energy ---------------------------------
 WRef(C0)                                   ...   0.91368976
 E(0)                                       ... -109.09049175
 E(CORR)                                    ...  -0.19174450
 ETOT                                       ... -109.28223625
```

Here, the energy of order 2 corresponds to the FIC-NEVPT2 correlation energy, the one of order 4 to FIC-NEVPT4(SD), and so on. 

## FIC Ansatz: Unrelaxed Densities and Natural Orbitals
The FIC-NEVPT4(SD), the FIC-NEVPTX(SD), the FIC-MRCC and the FIC-MRCI variants have a common set excitation parameters in their wavefunction. For these methods, 
(linearized) unrelaxed densities are available (`density unrelaxed`). With `!KeepDens` the densities are stored in the density 
container (**.densities** file on disk), which can be read with the [`orca_plot` program](sec:utilities.plot). 
The name of the densities reflect its multiplicity, root count and the actual method. Below is an example snippet of
the "orca_plot jobname.densities" call:
```
---------------------
List of density names
---------------------

Index:                                                   Name of Density
------------------------------------------------------------------------
    0:                                                      jobname.scfp
    1:                                                      jobname.scfr
    2:                                         Tdens-CAS.mult.3.root.0.p
    3:                                         Tdens-CAS.mult.3.root.1.p
    4:                                         Tdens-CAS.mult.3.root.2.p
    5:                                         Tdens-CAS.mult.3.root.0.r
    6:                                         Tdens-CAS.mult.3.root.1.r
    7:                                         Tdens-CAS.mult.3.root.2.r
    8:                     jobname.mult.3.root.0.FIC-NEVPT4(SD).autoci.p
    9:                     jobname.mult.3.root.1.FIC-NEVPT4(SD).autoci.p
   10:                     jobname.mult.3.root.2.FIC-NEVPT4(SD).autoci.p
```
Here, the densities 8-10 are unrelaxed densities of the FIC-NEVPT4(SD) method for the first three triplet roots.
With the unrelaxed densities, natural orbitals (`natorbs true`) can be generated. The resulting .gbw files ending with (.nat) 
can be used to carry out further analysis, e.g. using the [MultiWFN program](https://pubs.aip.org/aip/jcp/article/161/8/082503/3309709/A-comprehensive-electron-wavefunction-analysis).


```orca
!FIC-NEVPT4(sd)
...
%autoci
  Density  Unrelaxed  # compute the unrelaxed density
  natorbs true        # generate natural orbitals
end
```

(sec:modelchemistries.autoci.incomplete_active_spaces)=
### Incomplete Active Spaces and Spectroscopic Properties

In addition to complete active-space (CAS) reference wave functions,
the AUTOCI framework supports more general reference spaces defined
through the `refs` subblock of `%casscf`.

The following reference-space definitions are available:

- Complete active spaces (CAS).
- Restricted active spaces (RAS).
- Occupation restricted multiple active spaces (ORMAS).
- Arbitrary sets of individual reference configurations (CFGs).

The reference-space definition is inherited from the `%casscf` block
by the AUTOCI module. This allows for the application of fully internally
contracted multireference correlation methods to selected electronic
configurations and restricted excitation manifolds.

For perturbation theory calculations based on incomplete active-space
references, the full-rank formulation is requested using
`CASCI_Approx true`. This formulation accounts for the additional
higher-order reduced density matrix contributions arising from the
incomplete reference space.

#### Restricted Active Space (RAS)

For a reference space consisting of 12 electrons distributed among
8 active orbitals, one may define the following RAS partitioning:

```orcainput
%casscf
  nel    12
  norb    8
  mult    3,1
  nroots  5,5

  refs
    RAS(12: 4 1 / 4 / 0 0)
  end

  PTSettings
    CASCI_Approx true
  end
end
```

In this example, the first four orbitals constitute RAS1, allowing
at most one hole, while the remaining four orbitals constitute RAS2.
No RAS3 orbitals are defined.

#### Occupation Restricted Multiple Active Spaces (ORMAS)

Alternatively, the reference space can be defined using the more
general ORMAS partitioning:

```orcainput
%casscf
  nel    12
  norb    8
  mult    3,1
  nroots  5,5

  refs
    ORMAS(12: 4 7 8 / 4 4 5)
  end

  PTSettings
    CASCI_Approx true
  end
end
```

Here, the active space is partitioned into two groups of four orbitals.
The first group contains between 7 and 8 electrons, while the second
group contains between 4 and 5 electrons, subject to the constraint
of 12 active electrons in total.

For this particular choice of occupation restrictions, the RAS and
ORMAS definitions generate equivalent reference configuration spaces.

#### Individually Selected Reference Configurations

For applications requiring more specific restrictions on the reference
wave function, individual configurations can be explicitly defined in
the `refs` subblock.

Each configuration is specified through the occupation numbers of
the active orbitals. All spin-adapted configuration state functions
(CSFs) compatible with the specified configurations and requested
spin multiplicities are included in the reference CI expansion.

This is particularly useful for spectroscopic applications in which
specific classes of electronic excitations, such as ligand-field,
charge-transfer or core-excited configurations, are of interest.

#### Optical Spectroscopy and Magnetic Properties

The AUTOCI module is connected to both the common One Photon
Spectroscopy (OPS) and Quasi-Degenerate Perturbation Theory (QDPT)
drivers.

Optical absorption and circular dichroism spectra can be requested
through the `OPS` subblock:

```orcainput
%autoci
  CIType FIC-NEVPT2

  OPS
    DoUV true
    DoCD true
  end
end
```

Spin-orbit coupling and magnetic properties can be requested through
the `REL` subblock:

```orcainput
%autoci
  CIType FIC-NEVPT2

  REL
    DoSOC     true
    DoSSC     true
    DoGTensor true
    DoDTensor true
  end
end
```

Both subblocks can be used within the same AUTOCI calculation,
allowing for a combined investigation of optical and magnetic
properties.

For a detailed description of the available spectroscopic options,
we refer to {ref}`sec:spectroscopyproperties.ops`.

For the computation of relativistically corrected electronic states,
magnetic properties and magnetic circular dichroism, we refer to
{ref}`sec:spectroscopyproperties.qdpt_magnetic_properties.autoci`.


(sec:modelchemistries.autoci.misc)=
## Miscellaneous

(sec:modelchemistries.autoci.misc.rohf)=
```{index} AUTOCI; ROHF
```
### ROHF
For a [ROHF reference](sec:modelchemistries.hftype.rohf), only CISD calculations can be performed in the current version. However, it is possible to run UHF calculations with an ROHF reference by setting the `RunROHFasUHF` flag to true. Note that this only makes sense when the reference is indeed ROHF, e.g. (calculating the isotropic part of the HFC at CCSD level, running AutoCI UHF CCSD module, with orbitals obtained from the ROHF SCF calculation):

```orcainput
! ROHF def2-SVP TightSCF PModel AUTOCI-CCSD

%autoci
    RunROHFasUHF True
end

* xyz 0 2
Cu  0.0  0.0  0.0
*

%eprnmr nuclei = all Cu {aiso} end
```

If one wishes to experiment with the module itself and the reference wavefunction stays constant, it is possible to store the transformed MO integrals on disk (`KeepInts`) and reuse them (`UseOldInts`). The program checks only whether the dimension of the integrals on disk match the problem actually solved, i.e. the user is responsible for valid data.

(sec:modelchemistries.autoci.misc.fcidump)=
```{index} AUTOCI; FCIDump Import
```
### Import MO Integrals

For AUTOCI energy calculations, integrals in the molecular orbital basis can also be imported from files in FCIDUMP format.{cite}`Knowles1989`

```orca
%autoci
  FCIDumpFile "job.fcidump"
end
```

This bypasses the integral transformation from the AO to the MO basis and is handy when running AUTOCI calculations for a small number of active orbitals.  Such an active orbital window is specified by giving the first active internal and last active virtual orbital:
```orca
%autoci
  FC_FirstInternal 3
  FC_LastVirtual 8
end
```

AUTOCI employs the same window as the [SCF program](sec:essentials.scf) if the active orbital window has been provided already in the [`%scf` block](sec:essentials.scf.leanscf.trah.orbitalwindow).

Note that you can write FCIDUMP files using the CASSCF program together with the [dry-run option](sec:modelchemistries.casscf.basic.externalci).

Note that the integrals provided in the FCIDUMP file{cite}`Knowles1989` are computed only for [restricted wavefunctions](sec:modelchemistries.hftype).  For an **unrestricted** UHF AUTOCI energy calculation, imported integrals are transformed on-the-fly from the initial MO basis, e.g. provided by [MORead](sec:essentials.initialguess.restart), into the final UHF MO basis.

:::{warning}
To correctly import MO integrals from FCIDUMP files for UHF calculations, please ensure the your initial MO basis provided by [MORead](sec:essentials.initialguess.restart) matches the MO basis of the integrals in the FCIDUMP file!
:::

(sec:modelchemistries.autoci.keywords)=
```{index} AUTOCI; Keywords
```
## Keywords

:::{raw} latex
\begingroup
\footnotesize
:::
(tab:modelchemistries.autoci.keywords.simple)=
:::{table} Simple input keywords for AUTOCI methods.
:class: footnotesize
| Keyword             | Description                                                                                   |
|:--------------------|:----------------------------------------------------------------------------------------------|
| `AUTOCI-<method>`   | Activate single-reference correlation module from AUTOCI. Disables MDCI.                      |
| `FIC-MRCI`          | Runs the MRCI method
| `FIC-CEPA(0)`     | Runs the MRCEPA (0) method
| `FIC-ACPF`        | Runs the MRACPF method
| `FIC-AQCC`        | Runs the MRAQCC method|
| `FIC-DDCI3`         | Runs MRCI omitting the 2h2p class |
| `FIC-MRCC`          | Runs the MRCCSD |
| `RIC-MRCCSD`        | Runs the RIC-MRCCSD |
| `FIC-NEVPT2`        | Runs the NEVPT2 |
| `FIC-NEVPT3`        | Runs the NEVPT3 |
| `FIC-NEVPT4(SD)`    | Runs the NEVPT4(SD) |
:::
:::{raw} latex
\endgroup
:::

:::{raw} latex
\begingroup
\footnotesize
:::
:::{tabularcolumns} \Y{0.2}\Y{0.3}\Y{0.5}
:::
(tab:modelchemistries.autoci.keywords.block)=
:::{flat-table} `%autoci` block input keywords AUTOCI methods.
:header-rows: 1
:class: longtable
:class: footnotesize
* - Keyword
  - Options
  - Description
* - {rspan}`31` `CIType`
  - `CID`
  - {rspan}`31` Correlation method
* - `CISD`
* - `CISDT`
* - `CCD`
* - `CCSD`
* - `CCSDT`
* - `CEPA(0)`
* - `QCISD`
* - `CC2`
* - `CC3`
* - `CCSD[T]`
* - `CCSD(T)`
* - `CCSDT-1`
* - `CCSDT-2`
* - `CCSDT-3`
* - `CCSDT-4`
* - `FIC-MRCI`
* - `FIC-CEPA(0)`
* - `FIC-ACPF`
* - `FIC-AQCC`
* - `FIC-DDCI3`
* - `FIC-MRCC`
* - `RIC-MRCCSD`
* - `FIC-NEVPT2`
* - `FIC-NEVPT3`
* - `FIC-NEVPT4(SD)`
* - `FIC-NEVPTX(SD)`
* - `MP2`
* - `MP3`
* - `MP4(SDQ)`
* - `MP4`
* - `MP5`
* - `STol`
  - 1e-6
  - Residue convergence tolerance
* - `Flow`
  - 0.5
  - RIC-MRCCSD flow parameter $s$.
* - `NEVPTOrder`
  - `<integer>`
  - Maximum energy order of the FIC-NEVPTX(SD) expansion.
* - `LevelShift`
  - 0.2
  - LevelShift in the DIIS update / denominators
* - `MaxIter`
  - 50
  - Maximum number of iterations
* - `MaxDiis`
  - 5
  - Depth of the DIIS memory
* - `LambdaSolver`
  - `DIIS`, `POPLE`, `BHP22`
  - Solver for the unperturbed CC multiplier equations
* - `RespSolver`
  - `DIIS`, `POPLE`, `BHP22`, `GMRES`
  - Solver for the CC response equations; Pople is the default
* - `SOC2`
  - `true`
  - Request explicit two-electron SOC for the CC g-tensor; requires a common gauge origin
* - `DIISStartIter`
  - 2
  - Apply DIIS starting at iteration 1 (counting starts with 0).
* - `ExcludeHigherExcDIIS`
  - `false`
  - Exclude triples and higher excitations from DIIS procedure
* - `NEl`
  - 6
  - Number of active electrons (CAS only)
* - `NOrb`
  - 7
  - Number of active orbitals (CAS only)
* - `Mult`
  - 1
  - Requested multiplicity block (CAS only)
* - `NRoots`
  - 1
  - Number of roots for mult block (CAS only)
* - `Irrep`
  - 0
  - Requested irrep for mult block (CAS only)
* - `NThresh`
  - 1e-6
  - Threshold for lin. dependencies in the IC-CSFs basis (CAS only)
* - `D3TPre`
  - 1e-14
  - Density truncation in D3 (CAS only)
* - `D4TPre`
  - 1e-14
  - Density truncation in D4 (CAS only)
* - `D4Step`
  - `efficient`
  - Avoids the explicit construction of the 4-RDM, reducing the memory demand at the expense of computation time (default: 4-RDM kept in memory). Only available for FIC-NEVPT4(SD).
* - `PrintLevel`
  - 3
  - Amount of printing (1-7)
* - {rspan}`1` `TrafoType`
  - `NoRI`
  - {rspan}`1` Type of integral transformation
* - `RITrafo`
* - `KeepInts`
  - `false`
  - Keep the transformed integrals on disk
* - `UseOldInts`
  - `false`
  - Use the transformed integrals found on disk
* - `RunROHFasUHF`
  - `false`
  - Invokes AUTOCI UHF modules with orbitals from ROHF calculation
* - {rspan}`3` `Density`
  - `none`
  - {rspan}`3` Type of 1-body density requested
* - `linearized`
* - `unrelaxed`
* - `relaxed`
* - {rspan}`3` `Density2`
  - `none`
  - {rspan}`3` Type of 2-body density requested
* - `linearized`
* - `unrelaxed`
* - `relaxed`
* - `QuintetDensity`
  - `relaxed`
  - Request the orbital-relaxed quintet density for `%eprnmr DTensor ss` with `DSS quintet`
* - `KeepDens2`
  - `false`
  - Prevent 2RDM files from being removed from disk after a calculation
* - `NatOrbs`
  - `false`
  - Generate natural orbitals (not available for all methods)
* - `FC_FirstInternal`
  - `<int>`
  - First internal orbital (default: -1, deactivated). Orbital numbering starts from 0.
* - `FC_LastVirtual`
  - `<int>`
  - Last virtual orbital (default: -1, deactivated). Orbital numbering starts from 0.
* - `FCIDumpFile`
  - `<string>`
  - name of file with MO integrals in FCIDUMP format
:::
:::{raw} latex
\endgroup
:::
[^1]: This is similar to scheme A from Ref. {cite}`Hanauer2011`.
