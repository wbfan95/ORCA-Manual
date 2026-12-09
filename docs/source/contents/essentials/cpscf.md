(sec:essentials.cpscf)=
# CP-SCF Options
```{index} CP-SCF
```

The coupled perturbed self-consistent field (CP-SCF) equations have to be solved in many cases, such as when second derivative properties (e.g. vibrational frequencies, polarizability, NMR shielding, indirect spin-spin coupling, hyperfine coupling, g-tensor) or the MP2 relaxed density (in this case they are referred to as Z-vector equations) are calculated. They are a set of linear equations generally expressed as

$$
\mathbf A \mathbf U^x = \mathbf B^x
$$ (eqn:essentials.cpcsf.lineq)

where $\mathbf U^x$ is the vector of solutions for perturbation $x$, the right-hand side (RHS) matrix $\mathbf B^x$ is perturbation-specific and the left-hand side (LHS) matrix $\mathbf A$ is perturbation-independent and contains, among other terms, the two-electron repulsion integrals $\left(ij\vert ab\right)$ and $\left(ia\vert jb\right)$. The equations are solved iteratively by repeatedly applying the LHS response operator to trial vectors, while the RHS is fixed. The evaluation and reuse of the two-electron integral contributions to these products can therefore constitute a large fraction of the computational effort.

Integrals on the RHS are evaluated differently for different perturbations; see {ref}`sec:essentials.ri.rijcosx`, {ref}`sec:spectroscopyproperties.properties.eprnmr`, {ref}`sec:modelchemistries.mp2.rijcosxrigrad`, and {ref}`sec:modelchemistries.mp2.rimp2.response` for SCF integral approximations, GIAO magnetic response, MP2 gradients, and MP2 response properties, respectively. For MP2 Z-vector equations, the RIJCOSX Fock-response terms in the RHS are evaluated with the COSX grid specified by `Z_GridX_RHS`. Note that it is used differently to `Z_GridX`: instead, it selects one of the three grids used in the SCF (see Sections {ref}`sec:essentials.ri.rijcosx`, {ref}`sec:essentials.ri.rijcosx.grids`, {ref}`sec:essentials.numericalintegration` for details) and it is not recommended
to change the default value of 2.

If RIJONX or RIJK is used in the SCF, the corresponding treatment is normally retained in CP-SCF. The RI-JK response implementation supports direct, conventional, and transformed-MO integral routes. Their relative efficiency depends on system size and the number of response right-hand sides.

The keywords `Z_GridX` and `Z_IntAccX` are applicable if the RIJCOSX approximation is chosen for the treatment of two-electron integrals. They determine the angular and radial COSX integration grids, as discussed in section {ref}`sec:essentials.numericalintegration.gridothers`. Analogously, the keywords `Z_Grid` and `Z_IntAcc` determine the integration grid for DFT XC functionals.

For properties based on correlated methods like CCSD, CCSD(T), the solution of the CP-SCF equations are needed during the construction of the response integrals as part of the RHS of the linear response equations, therefore a consistent `Z_Tol` is needed. For more details, see {ref}`sec:modelchemistries.autoci.autociresp`.

:::{note}
The automatic COSX response algorithm is selected by the default
`Z_COSX_Alg 0` setting. For most calculations there is no need to
change this selection manually.
:::


```{index} RITrafo CP-SCF, RI4IndexMO CP-SCF, RI3IndexMO CP-SCF
```

(sec:essentials.cpscf.ritrafo)=
## RI-Transformed MO Integrals in CP-SCF

In addition to forming the two-electron contributions to the CP-SCF
matrix-vector products with the normal integral algorithms, ORCA can
transform RI integrals into the molecular-orbital (MO) basis once and
reuse them for successive iterations and right-hand sides. This is often
an efficient option for medium-sized systems, particularly when several
perturbations have to be solved. The transformation has an initial cost
and requires additional storage, so its advantage depends on the size
of the active orbital and auxiliary spaces and the number of response
vectors.

There are two representations:

- **Four-index MO:** `RITrafo(CPSCF)` is synonymous with
  `RI4IndexMO(CPSCF)`. It selects the RI-approximated four-index MO
  integral blocks relevant to the response matrix. Once formed, these
  can be reused efficiently in the response iterations.
- **Three-index MO:** `RI3IndexMO` requests transformed three-index RI
  intermediates, retaining the RI factorization rather than explicitly
  storing the corresponding four-index blocks. This reduces four-index
  storage but involves additional contractions during the iterations.
  The task-specific `RI3IndexMO(CPSCF)` spelling currently has the
  parser limitation noted below; use the unqualified keyword instead if
  its effect on the other response tasks is acceptable.

The `(CPSCF)` suffix selects the corresponding representation for the
CP-SCF response consumers used for electric properties and magnetic
properties (including the `%elprop` and `%eprnmr` machinery). The
unqualified keywords `RITrafo`/`RI4IndexMO` and `RI3IndexMO` act on
all supported tasks, including CIS/TDA, RPA/TD-DFT, and stability
analysis. Each switch can be disabled with a `NO` prefix, for example
`NoRITrafo(CPSCF)`, `NoRI4IndexMO(CPSCF)`, or
`NoRI3IndexMO(CPSCF)`. The four- and three-index selections are separate
switches, and normally only one representation should be selected for
a given task.

A suitable RI auxiliary basis is required. With an RI-JK reference,
a corresponding `/JK` basis is a natural choice. The RI integral
representation used in CP-SCF is independent of the chosen solver
(`Z_Solver` or its property-specific counterparts) and does not change
the definition of the response equations. It affects how their
integral contributions are generated and reused. The full set of
switches, including the `(CIS)` and `(STAB)` variants, is documented
in {ref}`sec:essentials.ri.ritrafo`.

For example, an electric response calculation can request the four-index
route with

```orcainput
! RHF RIJK def2-TZVP def2/JK TightSCF RITrafo(CPSCF)

%elprop
  Polar true
end

* xyz 0 1
O  0.000000  0.000000  0.000000
H  0.000000  0.757000  0.586000
H  0.000000 -0.757000  0.586000
*
```

To request the three-index representation, use the unqualified
`RI3IndexMO` keyword. Note that this also enables three-index MO
transformations for CIS/TDA, RPA/TD-DFT, and stability analysis.
The task-specific `RI3IndexMO(CPSCF)` keyword has a known parser
inconsistency: it sets the four-index flag for one response consumer
instead of the three-index flag, and should not be relied on until the
parser is corrected. The four-index `RITrafo(CPSCF)` setting used above
is unaffected. Because transformation and storage are incurred before
the iterative response solutions, the integral-direct formulation may
remain preferable for very large calculations or only a small number
of right-hand sides.


(sec:essentials.cpscf.keywords)=
## Keywords

(tab:essentials.cpscf.keywords)=
:::{flat-table} `%method` block input keywords related to CP-SCF.
:header-rows: 1
:class: footnotesize

* - Keyword
  - Option
  - Description

* - `Z_Solver`
  - `Pople`
  - (default) Use the Pople algorithm to solve the equations

* -
  - `DIIS`
  - Use the DIIS algorithm

* -
  - `CG`
  - Use the conjugate gradient algorithm

* -
  - `BHP`
  - Use the Davidson-type algortihm

* - `Z_Tol`
  - `1e-3`
  - Convergence tolerance for the residual norm.

* -
  -
  - (default) 1e-5 (VeryTightOpt), varies from 3e-3 (LooseSCF) to 3e-6 (ExtremeSCF)

* - `Z_NormType`
  - `Euclidean`
  - Use euclidean norm for convergence check (default)

* -
  - `Maximum` or `AbsMax`
  - Use absolute maximum vector element (infinity norm) for convergence check

* -
  - `Taxicab`
  - Use taxicab (Manhattan) norm for convergence check

* - `Z_MaxIter`
  - `128`
  - Maximum number of iterations

* - `Z_NormalizeVecs`
  - `true`
  - Use normalized RHS vectors for solution of linear response equations

* - `Z_MaxDIIS`
  - `12`
  - Maximum number of DIIS vectors

* - `Z_Shift`
  - `0.3`
  - Level shift for DIIS

* - `Z_GridXC`
  - `1`
  - XC angular grid used for the LHS

* - `Z_IntAccXC`
  - `3.467`
  - XC radial grid accuracy used for the LHS

* - `Z_GridX`
  - `1`
  - COSX angular grid used for the LHS

* - `Z_IntAccX`
  - `3.067`
  - COSX radial grid accuracy used for the LHS

* - `Z_GridX_RHS`
  - `2`
  - COSX grid used for the RHS of MP2 Z-vector eqs (see below)

* - `Z_COSX_Alg`
  - `0`
  - (default) choose the best COSX algorithm automatically

* -
  - `1`
  - better prescreening, more efficient for few densities

* -
  - `2`
  - uses more memory, more efficient for many densities
:::

Since ORCA 6, the same settings are used for all electric response property calculations as well as for CIS/TD-DFT gradients and relaxed densities. For convenience, the keywords in the `%elprop` input block are still available but they modify the same internal variables as those in `%method`. For magnetic response properties, the solver and convergence tolerance are set separately in `%eprnmr`, because the convergence behavior of the magnetic response CP-SCF equations is sometimes different.

```orca
%elprop
  Solver     # Alias, see: %method Z_Solver
  Tol        # Alias, see: %method Z_Tol
  MaxIter    # Alias, see: %method Z_MaxIter
  MaxDIIS    # Alias, see: %method Z_MaxDIIS
  LevelShift # Alias, see: %method Z_Shift
end

%eprnmr
  Solver     # Solver for magnetic response, see options at: %method Z_Solver
  Tol        # Convergence tolerance for magnetic response
  MaxIter    # Alias, see: %method Z_MaxIter
  MaxDIIS    # Alias, see: %method Z_MaxDIIS
  LevelShift # Alias, see: %method Z_Shift
end
```

