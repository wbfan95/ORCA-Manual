(sec:spectroscopyproperties.soc)=
```{index} Spin-Orbit Coupling, SOMF, AMFI
```
# The Spin-Orbit Coupling Operator

Several variants of spin-orbit coupling operators can be used for
property calculations {cite}`neese2005jchemphys`. They are based on effective
potential and mean-field approaches, and have various parameters that
can be selected via the `%rel` block. Note that the SOMF operator
depends on the density matrix, so the operator itself can differ for
example between a CASSCF and an MRCI calculation.

By default, the SOMF integral approximation follows the approximation
used to construct the SCF Fock matrix, unless a different SOC operator is
selected explicitly. For example, an RIJK SCF calculation uses RIJK-SOMF,
RIJCOSX uses RIJCOSX-SOMF, and RIJONX uses RIJONX-SOMF. These choices may
be overridden by an explicit SOC simple-input keyword or by setting
`SOCFlags` in the `%rel` block. There is no single `SOCFlags` tuple representing this automatic selection.

For example, the fully analytical SOMF operator can be selected explicitly
using the following input:

```orca
%rel
  SOCType 3
  SOCFlags 1,4,4,0
end
```

This is equivalent to the simple input keyword `SOMF`.
The available simple input keywords and their equivalent `%rel` settings
are listed in {numref}`tab:spectroscopyproperties.soc.keywords.simple`,
and the individual `%rel` block options are documented in
{numref}`tab:spectroscopyproperties.soc.keywords.block`.
The SOC operators are described in more detail in {cite}`neese2005jchemphys`.

More details on the (deprecated) AMFI-A approach which uses pre-calculated atomic densities can be found in {cite}`ganyushin2013jcp`.

The Breit-Pauli spin-orbit coupling operator is given by:

$$\hat{{H} }_{\text{SOC} } =\hat{{H} }_{\text{SOC} }^{\left( 1 \right)}
+\hat{{H} }_{\text{SOC} }^{\left( 2 \right)}$$ (eqn:spectroscopyproperties.soc.bpco)

with the one- and two-electron contributions

$$\hat{{H} }_{\text{SOC} }^{\left( 1 \right)} =\frac{\alpha^{2} }{2}\sum\limits_i
{\sum\limits_A { Z_{A} \frac{\left({ \mathrm{\mathbf{r} }_{i} -\mathrm{\mathbf{R} }_{A} } \right)\times \mathrm{\mathbf{p} }_{i} }{\left|{ \mathrm{\mathbf{r} }_{i} -\mathrm{\mathbf{R} }_{A} } \right|^{3} }\hat{{s} }_{i} } } \equiv \frac{\alpha
^{2} }{2}\sum\limits_i { \sum\limits_A { Z_{A} r_{iA}^{-3} { \mathrm{\mathbf{ \hat{l} }} }_{iA} \mathrm{\mathbf{\hat{{s} }} }_{i} } }
$$ (eqn:spectroscopyproperties.soc.bpco.1el)

$$\hat{{H} }_{\text{SOC} }^{\left( 2 \right)} =-\frac{\alpha^{2} }{2}\sum\limits_i
{\sum\limits_{j\ne i} { \frac{\left({ \mathrm{\mathbf{r} }_{i} -\mathrm{\mathbf{r} }_{j} } \right)\times \mathrm{\mathbf{p} }_{i} }{\left|{ \mathrm{\mathbf{r} }_{i} -\mathrm{\mathbf{r} }_{j} } \right|^{3} }\left({ \mathrm{\mathbf{\hat{{s} }} }_{i}
+2{\mathrm{\mathbf{\hat{s} }} }_{j} } \right)} }
$$ (eqn:spectroscopyproperties.soc.bpco.2el)

$$\hspace{2cm}
\equiv -\frac{\alpha^{2} }{2}\sum\limits_i
{\sum\limits_{j\ne i} { \mathrm{\mathbf{\hat{{l} }} }_{ij} r_{ij}^{-3} \left({\mathrm{\mathbf{\hat{{s} }} }_{i} +2\mathrm{\mathbf{\hat{{s} }} }_{j} } \right)} }
$$ (eqn:spectroscopyproperties.soc.bpco.2el.angular)

:::{note}
One attractive possibility is to represent the SOC by the spin-orbit
mean-field (SOMF) method developed by Hess et al.,{cite}`hess1996cpl` widely
used in the AMFI program by Schimmelpfennig {cite}`schimmelpfennigAMFIprog`
and discussed in detail by Berning et al.{cite}`berning2000molphys` as well
as in ref. {cite}`neese2005jchemphys`. In terms of an (orthonormal)
one-electron basis, the matrix elements of the SOMF operator are:

$$\begin{array}{c}
 h_{pq}^{K;\text{SOC} } =\left({ p\left|{ \hat{{h} }_{K}^{1el-\text{SOC} } } \right|q}
\right) \\
 +\sum\limits_{rs} { P_{rs} } \left[{ \left({ pq\left|{ \hat{{g} }_{K}^{\text{SOC} } }
\right|rs} \right)-\frac{3}{2}\left({ pr\left|{ \hat{{g} }_{K}^{\text{SOC} } }
\right|sq} \right)-\frac{3}{2}\left({ sq\left|{ \hat{{g} }_{K}^{\text{SOC} } }
\right|pr} \right)} \right] \\
 \end{array}
$$ (eqn:spectroscopyproperties.soc.somf)

and:

$$\hat{{h} }_{k}^{1el-\text{SOC} } \left({ \mathrm{\mathbf{r} }_{i} } \right)=\frac{\alpha
^{2} }{2}\sum\limits_i { \sum\limits_A { Z_{A} r_{iA}^{-3} { \mathrm{\mathbf{\hat{l} }} }_{iA;k} } }
$$ (eqn:spectroscopyproperties.soc.somf.1el)

$$\hat{{g} }_{k}^{\text{SOC} } \left({ \mathrm{\mathbf{r} }_{i,} \mathrm{\mathbf{r} }_{j} }
\right)=-\frac{\alpha^{2} }{2}\mathrm{\mathbf{\hat{{l} }} }_{ij;k} r_{ij}^{-3}
$$ (eqn:spectroscopyproperties.soc.somf.2el)

$\mathrm{\mathbf{\hat{l} }}_{iA} =(\mathrm{\mathbf{\hat{r} }}_{i} -\mathrm{\mathbf{R} }_{A}
)\times \mathrm{\mathbf{\hat{p} }}_{i}$ is the angular momentum of the
$i$'th electron relative to nucleus $A$. The vector
$\mathrm{\mathbf{\hat{r} }}_{iA} ={\mathrm{\mathbf{\hat{r} }} }_{i} -\mathrm{\mathbf{R} }_{A}$
of magnitude $r_{iA}$ is the position of the $i$'th electron relative to
atom $A$. Likewise, the vector
${\mathrm{\mathbf{\hat{r} }} }_{ij} =\mathrm{\mathbf{\hat{r} }}_{i} -\mathrm{\mathbf{\hat{r} }}_{j}$
of magnitude $r_{ij}$ is the position of the $i$th electron relative to
electron $j$ and
$\mathrm{\mathbf{\hat{l} }}_{ij} =(\mathrm{\mathbf{\hat{r} }}_{i}
-\mathrm{\mathbf{\hat{r} }}_{j} )\times \mathrm{\mathbf{\hat{p} }}_{i}$
is its angular momentum relative to this electron. **P** is the charge
density matrix of the electron ground state
($P_{pq} =\left\langle { 0SS\left|{E_{q}^{p} } \right|0SS} \right\rangle$with
$E_{q}^{p} =a_{p\beta }^{+}
a_{q\beta } +a_{p\alpha }^{+} a_{q\alpha }$ where $a_{p\sigma }^{+}$ and
$a_{q\sigma }$ are the usual Fermion creation and annihilation
operators).
:::

This operator would be hard to handle exactly; therefore it is common to
introduce mean field and/or effective potential approaches in which the
operator is written as an effective one-electron operator:

$$\hat{{H} }_{\text{SOC} } \cong \sum\limits_i { \mathrm{\mathbf{\hat{{h} }} }_{i}^{\left({\text{eff} } \right)} \mathrm{\mathbf{\hat{{s} }} }_{i} }
$$ (eqn:spectroscopyproperties.soc.effective)

The simplest approximation is to simply use the one-electron part and
regard the nuclear charges as adjustable parameters. Reducing their
values from the exact nuclear charge is supposed to account in an
average way for the screening of the nuclear charge by the electrons. In
our code we use the effective nuclear charges of Koseki et al. ({cite}`schmidt1992phys,koseki1995phys,koseki1998phys`) This
approximation introduces errors which are usually smaller than 10% but
sometimes are larger and may approach 20% in some cases. The
approximation is best for first row main group elements and the first
transition row (2p and 3d elements). For heavier elements it becomes
unreliable.

A much better approximation is to take the two-electron terms into
account precisely. Without going into details here -- the situation is
as in Hartree-Fock (or density functional) theory and one gets Coulomb,
exchange and correlation terms. The correlation terms (evaluated in a
local DFT fashion) are negligible and can be safely neglected. They are
optionally included and are not expensive computationally. The Coulomb
terms is (after the one-electron term) the second largest contribution
and is expensive to evaluate exactly. The situation is such that in the
Coulomb-part the spin-other orbit interaction (the second term in the
two-electron part) does not contribute and one only has to deal with the
spin-own-orbit contribution. The exact evaluation is usually too
expensive to evaluate. The RI and seminumeric approximation are much
more efficient and introduce only minimal errors (on the order of
usually not more than 1 ppm in g-tensor calculations for example) and
are therefore recommended. The RI approximation is computationally more
efficient. Please note that you have to specify an auxiliary basis set
to take advantage of the RI approximation, even if the preceding SCF
calculation does not make use of any form of RI. The one-center
approximation to the Coulomb term introduces much larger errors. The
fully numeric method is both slower and less accurate and is not
recommended.

The exchange term has contributions from both the spin-own-orbit and
spin-other-orbit interaction. These are taken both into account in the
mean-field approximation which is accessed by `Flag 3 = 3`. Here a
one-center approximation is much better than for the Coulomb term since
both the integrals and the density matrix elements are short ranged.
Together with the Coulomb term this gives a very accurate and inexpensive
SOC operator. More complete exchange treatments are described below.
The DFT-Veff operator suffers from not treating the spin-other-orbit part
in the exchange, which gives significant errors
(also, local DFT underestimates the exchange contributions from the
spin-same-orbit interaction by some 10% relative to HF but this is not a
major source of error). However, it is interesting to observe that in
the precise analytical evaluation of the SOMF operator, the
spin-other-orbit interaction is exactly -2 times the spin-own-orbit
interaction. Thus, in the DFT framework one gets a *much* better SOC
operator if the sign of the DFT exchange term is simply reversed! This is accessed by `Flag 3 = 2`.

(sec:spectroscopyproperties.soc.intapproxsomf)=
## Integral Approximations for SOMF

The SOMF approximation reduces the two-electron spin-orbit interaction to
an effective one-electron operator that depends on the density matrix.
The remaining Coulomb-like and exchange-like contributions can be evaluated
with different integral approximations. The following implementations
use the same integral strategies as the SCF calculation:

- **`RIJK-SOMF`** uses resolution of the identity for both the Coulomb-like
  contribution (RI-J) and the exchange-like contribution (RI-K).
- **`RIJCOSX-SOMF`** combines RI-J for the Coulomb-like contribution with
  the chain-of-spheres (COSX) seminumerical approximation for the
  exchange-like contribution.
- **`RIJONX-SOMF`** uses RI-J for the Coulomb-like contribution and evaluates
  the exchange-like contribution analytically, without the RI-K or COSX
  approximation.

These methods retain the full exchange contribution within their respective
integral approximations, rather than restricting it to one-center integrals
as in `RI-SOMF(1X)`. For comparison, `SOMF` evaluates both Coulomb and
exchange analytically, whereas `RI-SOMF(1X)` uses RI-J together with the
one-center exchange approximation.

**Automatic selection.** Unless the user requests a particular SOC operator,
ORCA selects the SOMF integral approximation corresponding to the SCF
integral treatment. An SCF calculation using `RIJK`, `RIJCOSX`, or
`RIJONX` therefore selects `RIJK-SOMF`, `RIJCOSX-SOMF`, or
`RIJONX-SOMF`, respectively. Fully analytic exchange and Coulomb
correspond to `SOMF`. The selection can be overridden with the
corresponding simple-input keyword (for example, `RIJK-SOMF`) or by
setting the four `SOCFlags` explicitly in `%rel`.

All RI-based variants require an appropriate auxiliary basis for the
Coulomb contribution, and `RIJK-SOMF` also needs an auxiliary basis suitable
for RI-K. If the SCF calculation does not already provide the required
auxiliary basis, one must be supplied separately. The available keywords and
their equivalent `%rel` settings are collected in
{numref}`tab:spectroscopyproperties.soc.keywords.simple`.

(sec:spectroscopyproperties.soc.exclatomiccenters)=
## Exclusion of Atomic Centers

In ORCA it is possible to change the spin-orbit coupling operator in
order to exclude contributions from user-defined atoms. This approach
can be useful, for example, in quantifying the contribution of the
ligands to the zero-field splitting (ZFS); for an application of this
method see Ref. {cite}`suturina2015inorgchem`.

This is illustrated for the calculation of the SOC contribution to the
ZFS of the triplet oxygen molecule. Using the input below we start by a
normal calculation of the ZFS, including both oxygen atoms. Note that we
use here the effective nuclear charge operator. This is required as not
all implemented SOC operators are compatible with the decomposition in
terms of individual centers contributions.

```orcainput
! def2-TZVP def2-TZVP/C

%casscf 
  Nel 8
  NOrb 6
  Mult 3,1
  NRoots 1,3
  rel 
    DoSOC true
  end
end

%rel
  SOCType 1
end

*XYZ 0 3
O 0 0 0
O 0 0 1.207
*
```

The calculated value of the D parameter is approximately 2.573
cm$^{-1}$. In a second calculation we exclude the contribution from the
first oxygen atom. For this we change the `%rel` block to the one below.

```orca
%rel
  SOCType 1
  SOCOff 0
end
```

Now the D parameter is calculated to be approximately 0.643 cm$^{-1}$, a
result that deviates quite significantly from half of the value
calculated previously, implying that non-additive effects are important.
In addition to the effective nuclear charge operator, the AMFI-A
operator described previously can be used. Given that this is based on
precalculated atomic densities, it might be preferred for heavier
elements where the effective nuclear charge operator becomes unreliable.
The method is not limited to CASSCF calculations as described above, and
can be used in DFT, MRCI and ROCIS calculations.

(sec:spectroscopyproperties.soc.keywords)=
## Keywords

:::{tabularcolumns} \Y{0.20}\Y{0.10}\Y{0.15}\Y{0.15}\Y{0.40}
:::
(tab:spectroscopyproperties.soc.keywords.simple)=
:::{flat-table} Simple input keywords for selecting the SOC operator and their equivalent `%rel` block settings.
:header-rows: 1
:class: footnotesize

* - Keyword
  - `SOCType`
  - `SOCFlags`
  - `SOCMaxCenter`
  - Description

* - `ZEFF-SOC`
  - `1`
  -
  -
  - Effective nuclear charge approximation

* - `SOMF`
  - `3`
  - `1,4,4,0`
  - `4`
  - Fully analytical Coulomb and exchange contributions

* - `RIJONX-SOMF`
  - `3`
  - `1,3,4,0`
  - `4`
  - RI-J Coulomb and fully analytical exchange contributions

* - `RIJK-SOMF`
  - `3`
  - `1,3,5,0`
  - `4`
  - RI-J Coulomb and RI-K exchange contributions

* - `RIJCOSX-SOMF`
  - `3`
  - `1,3,6,0`
  - `4`
  - RI-J Coulomb and COSX exchange contributions

* - `SOMF(1X)`
  - `3`
  - `1,2,3,0`
  - `4`
  - Seminumerical Coulomb and one-center exchange contributions

* - `RI-SOMF`
  - `3`
  - `1,3,3,0`
  - `4`
  - Alias for `RI-SOMF(1X)`

* - `RI-SOMF(1X)`
  - `3`
  - `1,3,3,0`
  - `4`
  - RI-J Coulomb and one-center exchange contributions

* - `SOMF(4X)`
  - `3`
  - `1,2,4,0`
  - `4`
  - Seminumerical Coulomb and fully analytical exchange contributions

* - `RI-SOMF(4X)`
  - `3`
  - `1,3,4,0`
  - `4`
  - RI-J Coulomb and fully analytical exchange contributions;
    equivalent to `RIJONX-SOMF`

* - `VEFF-SOC`
  - `3`
  - `1,3,1,1`
  - `4`
  - Effective potential with RI-J Coulomb, local X-alpha
    exchange and local DFT correlation contributions

* - `VEFF(-2X)-SOC`
  - `3`
  - `1,3,2,1`
  - `4`
  - Effective potential as in `VEFF-SOC`, but with the sign
    of the local exchange contribution reversed

* - `AMFI`
  - `3`
  - `1,4,3,0`
  - `1`
  - Atomic mean-field approximation with one-center integrals

:::

If no SOC operator is explicitly selected, the SOMF integral
approximation is chosen automatically according to the integral
treatment used in the SCF calculation. See
{ref}`sec:spectroscopyproperties.soc.intapproxsomf` for details.

:::{tabularcolumns} \Y{0.18}\Y{0.22}\Y{0.16}\Y{0.44}
:::
(tab:spectroscopyproperties.soc.keywords.block)=
:::{flat-table} `%rel` block keywords relevant to the construction of the spin-orbit coupling operator.
:header-rows: 1
:class: footnotesize

* - Keyword
  - Option
  - Suboption
  - Description

* - {cspan}`3` **SOC Operator Selection**

* - `SOCType`
  - `0`
  -
  - No spin-orbit coupling operator

* -
  - `1`
  -
  - Effective nuclear charge approximation

* -
  - `2`
  -
  - Deprecated

* -
  - `3`
  -
  - Default: mean-field/effective potential operator

* -
  - `4`
  -
  - Deprecated

* - {cspan}`3` **Construction of the Mean-Field/Effective Potential Operator**

* - `SOCFlags`
  - `1,4,4,0`
  -
  - Example setting for the fully analytical SOMF operator.
    Specifies the treatment of the one-electron, Coulomb,
    exchange and correlation contributions, respectively.
    Only operative for `SOCType 3`. If not explicitly set,
    the integral approximation is selected automatically.

* -
  - Flag 1
  -
  - *One-electron contribution*

* -
  -
  - `0`
  - Neglect the one-electron contribution

* -
  -
  - `1`
  - Include the one-electron contribution

* -
  - Flag 2
  -
  - *Coulomb contribution*

* -
  -
  - `0`
  - Neglect the Coulomb contribution

* -
  -
  - `1`
  - Fully numerical evaluation (not recommended)

* -
  -
  - `2`
  - Seminumerical evaluation

* -
  -
  - `3`
  - Resolution-of-the-identity approximation (RI-J)

* -
  -
  - `4`
  - Fully analytical evaluation

* -
  - Flag 3
  -
  - *Exchange contribution*

* -
  -
  - `0`
  - Neglect the exchange contribution

* -
  -
  - `1`
  - Local X-alpha exchange approximation

* -
  -
  - `2`
  - Local X-alpha exchange approximation with reversed sign

* -
  -
  - `3`
  - Analytical one-center exchange integrals, including
    the spin-other-orbit interaction

* -
  -
  - `4`
  - Fully analytical exchange integrals

* -
  -
  - `5`
  - Resolution-of-the-identity approximation for exchange
    (RI-K)

* -
  -
  - `6`
  - Chain-of-spheres approximation for exchange (COSX)

* -
  - Flag 4
  -
  - *Correlation contribution*

* -
  -
  - `0`
  - Neglect local DFT correlation

* -
  -
  - `1`
  - Include local DFT correlation using VWN5

* - `Xalpha`
  - `0.7`
  -
  - Default X-alpha parameter for the local exchange
    approximation (`SOCFlags` Flag 3 = `1` or `2`)

* - `SOCMaxCenter`
  - `4`
  -
  - Default: maximum number of atomic centers included
    in the integrals. Values other than `4` are not fully consistently
    implemented; it is recommended to retain `4` for general SOMF calculations.

* -
  - `1`
  -
  - Restrict the integrals to one-center contributions,
    as in the AMFI approximation

* - {cspan}`3` **Effective Nuclear Charges**

* - `Zeff[Z]`
  - `0.0`
  -
  - Example value for the effective nuclear charge of the
    element with atomic number `Z`. Operative for `SOCType 1`.
    For example, `Zeff[26] 0.0` sets the effective nuclear
    charge of iron to zero.

* - {cspan}`3` **Exclusion of Atomic Centers**

* - `SOCOff`
  - `0,5`
  -
  - Example list of atomic indices for which SOC contributions
    are excluded. Atomic indices are zero-based. Applicable
    to SOC operators that support decomposition into
    individual atomic-center contributions.

:::

:::{tabularcolumns} \Y{0.18}\Y{0.22}\Y{0.16}\Y{0.44}
:::
(tab:spectroscopyproperties.soc.keywords.casscf)=
:::{flat-table} `%casscf` block keywords relevant to spin-orbit coupling calculations.
:header-rows: 1
:class: footnotesize

* - Keyword
  - Option
  - Suboption
  - Description

* - {cspan}`3` **Relativistic Settings - rel Subblock**

* - `rel` ... `end`
  -
  -
  - Open and close the relativistic settings subblock

* -
  - `DoSOC`
  - `true`
  - Enable spin-orbit coupling calculations

:::