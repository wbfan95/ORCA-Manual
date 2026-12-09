(sec:essentials.stabilityanalysis)=
# SCF Stability Analysis
```{index} Stability Analysis
```

The SCF stability will give an indication whether the SCF solution is at a local minimum or a saddle point.{cite}`SeegerPopleXVIIIStability,AhlrichsDFTStability` It is available for RHF/RKS and UHF/UKS, as well as for general ROHF references in the Hartree--Fock treatment. The corresponding general ROKS stability and response formulation is not included in this implementation. In the latter case, the SCF is restarted by default using new unrestricted start orbitals if an instability was detected. For a demonstration, consider the following input:

```orca
! BHLYP def2-SVP NORI

%scf
 guess hcore
 HFTyp UHF
 STABPerform true
end

* xyz 0 1 
h 0.0 0.0 0.0
h 0.0 0.0 1.4
*
```

The `HCORE` guess leads to a symmetric/restricted guess, which does not yield the unrestricted solution. The same is often true for other guess options. For more details on the stability analysis, see Section {ref}`sec:essentials.stabilityanalysis`.

The SCF stability analysis evaluates the electronic Hessian (with respect to orbital rotations) at the point indicated by the SCF solution to determine the lowest eigenvalues of the Hessian. If one or more negative eigenvalues are found, the SCF solution corresponds to a saddle point and not a true local minimum in the space considered in the analysis. A typical case are stretched bonds of diatomics, where the symmetry of the initial guess leads to a restricted solution instead of the often preferred unrestricted one. Several spaces are theoretically possible{cite}`SeegerPopleXVIIIStability`. The stability matrix is constructed for the orbital-rotation space appropriate to the chosen reference. Restricted and unrestricted HF/KS and general ROHF references are supported; a general ROKS counterpart is not implemented. The details of the rotation space and of any subsequent restart depend on the reference type.{cite}`AhlrichsDFTStability` In the following, HF is used to indicate both HF and KS. Consider the following input (unless indicated otherwise, default values are shown):

```orca
! BHLYP def2-SVP NORI

%scf 
 guess hcore # for illustrative purposes only 
 HFTyp UHF # default based on spin multiplicity
 StabPerform true # default false
 StabRestartUHFifUnstable true # restart the UHF-SCF if unstable 
 StabNRoots 3                  # number of eigenpairs sought
 StabMaxDim 3                  # Davidson expansion space = MaxDim * NRoots
 StabMaxIter 100               # maximum number of Davidson iterations
 StabNGuess 4096               # size of initial guess matrix: 4096 x 4096
 StabDTol 0.0001               # convergence criterion from iteration to iteration
 StabRTol 0.0001               # convergence criterion max residual norm
 Stablambda +0.5               # mixing parameter 
 StabOrbWin -1, -1, -1, -1,  -1, -1, -1, -1 # defines the donor / acceptor spaces
                               # 4 parameters for RHF
                               # 8 paramters for UHF (4 alpha, 4 beta) orbital
			       # window, -1 refers to automatic determination
 StabEWin -5.0, 5.0            # lower and upper cutoff in Eh for automatic
                               # freezing 
 #---------------------------------------------------------------------------------
 # alternative specification using a sub-block: 
 stab
  NRoots 3
  MaxDim 3 # etc.
 end
end

* xyz 0 1 
H 0.0 0.0 0.0
H 0.0 0.0 1.4
*
```

The determination of the electronic Hessian is structurally comparable to the TDHF/CIS/TDDFT procedure. Thus, many options are very similar and the user is encouraged to read the section on TDDFT (Section {ref}`sec:spectroscopyproperties.tddft`) to clarify some of the options given here. Since one is usually only interested in the qualitative determination "stable or not?", three roots should be sufficient to find the lowest eigenvalue. By the same philosophy, `StabMaxDim`, `StabMaxIter`, `StabNGuess` and the convergence criteria were chosen. The parameter `StabLambda` refers to the $\lambda$ of equation 37 of reference {cite}`SeegerPopleXVIIIStability`, which determines the mixing of the original SCF solution and the new orbitals to yield a new guess. Choosing this value is not trivial, since positive and negative values can lead to different new solutions (at least in principle). The convergence of the ensuing SCF depends on it, as well, since all SCF procedures require a sufficiently good guess to converge in a decent number of iterations (or even at all).

The orbital window and the energy window can be specified. Note that the `StabEWin` will be overridden by the appropriate `StabOrbWin` values. The automatic determination is also influenced by the `%method FrozenCore` settings. Tests have shown that significant curtailing of the actual orbital window can drastically influence the results to the point of qualitative failure.

Current limitations on the method are:

-   Only single-point-like calculations are supported. For geometry optimizations etc., one must use the guess MORead feature {ref}`sec:essentials.initialguess` to employ the guess obtained here. Likewise, one must extract a geometry and run a separate calculation if one is interested in the SCF stability.

-   As for TD-DFT, NORI, RIJONX, RIJCOSX, and RI-JK are supported for the applicable reference types. The RI-JK calculation can use direct or conventional integral handling as well as transformed MO intermediates.

-   Other, more advanced features like finite-temperature calculations and relativistic calculations (beside ECPs) are not possible at this time.

Overall, the user is cautioned against using the stability analysis blindly without critically evaluating the result in terms of energy difference and by investigating the orbitals (by the printout or by plotting). Its usefulness cannot be denied, but it is certainly not black-box.

An SCF stability analysis with default settings can be requested via `Stability`, `SCFStability`, `SCFStab` or `Stab` on the simple input line.

```{index} Stability analysis RI transformed integrals, RITrafo(STAB)
```
(sec:essentials.stabilityanalysis.ritrafo)=
## RI-Transformed MO Integrals for Stability Analysis

The iterative stability eigenvalue calculation can reuse RI-transformed
molecular-orbital integrals instead of forming its two-electron contribution
in every matrix-vector product. Use `RITrafo(STAB)` (synonym
`RI4IndexMO(STAB)`) for RI-approximated four-index MO integral blocks or
`RI3IndexMO(STAB)` to retain metric-orthogonalized three-index MO
intermediates. The corresponding `No...` options disable each selection.
These switches affect only the stability analysis; `RITrafo`,
`RI4IndexMO`, and `RI3IndexMO` without a suffix enable their route
across the supported CIS, CP-SCF, and stability tasks. A suitable RI
auxiliary basis, such as a `/JK` fitting basis for RI-JK, is required.

For example:

```orcainput
! RHF RIJK def2-SVP def2/JK TightSCF RITrafo(STAB)
%scf
  StabPerform true
end
* xyz 0 1
H 0 0 0
H 0 0 1.4
*
```

The transformed-integral route incurs a transformation and storage cost,
which is often repaid for medium-sized systems and many stability
iterations. The direct calculation may be better for large active MO
spaces or restricted memory. See {ref}`sec:essentials.ri.ritrafo`
for the complete list of keywords and the differences between the
three- and four-index representations.

(sec:essentials.stabilityanalysis.keywords)=
## Keywords

:::{tabularcolumns} \Y{0.25}\Y{0.75}
:::
(tab:essentials.stabilityanalysis.keywords.simple)=
:::{flat-table} Simple input keywords for the SCF stability analysis.
:header-rows: 1
:class: footnotesize

* - Keyword
  - Description

* - `SCFStability`
  - Activates the stability analysis with default settings
* - `Stability`
  - Activates the stability analysis with default settings. Analogous to `SCFStability`.
* - `SCFStab`
  - Activates the stability analysis with default settings. Analogous to `SCFStability`.
* - `Stab`
  - Activates the stability analysis with default settings. Analogous to `SCFStability`.
* - `RITrafo(STAB)`, `RI4IndexMO(STAB)`
  - Use RI-approximated four-index MO integrals for stability analysis
* - `RI3IndexMO(STAB)`
  - Use transformed three-index RI MO intermediates for stability analysis
* - `NoRITrafo(STAB)`, `NoRI4IndexMO(STAB)`, `NoRI3IndexMO(STAB)`
  - Disable the corresponding transformed-integral route
:::

:::{tabularcolumns} \Y{0.30}\Y{0.15}\Y{0.55}
:::
(tab:essentials.stabilityanalysis.keywords.block)=
:::{flat-table} `%scf` block input keywords and options for the SCF stability analysis.
:header-rows: 1
:class: footnotesize

* - Keyword
  - Option
  - Description

* - `StabPerform`
  - `true`/`false`
  - Activate/deactivate the SCF stability analysis

* - `StabRestartUHFifUnstable`
  - `true`/`false`
  - Restart the UHF-SCF if unstable

* - `StabNRoots`
  - `<int>`
  - Number of eigenpairs sought (default = `3`)

* - `StabMaxDim`
  - `<int>`
  - Davidson expansion space = MaxDim * NRoots (default = `3`)

* - `StabMaxIter`
  - `<int>`
  - Maximum number of Davidson iterations (default = `100`)

* - `StabNGuess`
  - `<int>`
  - Size of initial guess matrix: 4096 x 4096 (default = `4096`)

* - `StabDTol`
  - `0.0001`
  - Convergence criterion from iteration to iteration

* - `StabRTol`
  - `0.0001`
  - Convergence criterion max residual norm

* - `StabLambda`
  - `+0.5`
  - Mixing parameter 

* - `StabOrbWin`
  - `-1, -1, -1, -1, -1, -1, -1, -1 `
  - Defines the donor/acceptor spaces, 4 parameters for RHF, 8 paramters for UHF (4 alpha, 4 beta) orbital window, -1 refers to automatic determination

* - `StabEWin`
  - `-5.0, 5.0`
  - Lower and upper cutoff in Eh for automatic freezing 

:::
