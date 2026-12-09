```{index} Restricted Open-Shell Perturbation Theory (ROPT2)
```

(sec:modelchemistries.ropt2)=
# Restricted Open-Shell Perturbation Theory - CSF-ROPT2
In this section, we discuss the second order Restricted Open-Shell Perturbation Theory (CSF-ROPT2) and its implementation 
in the `orca_mp2` module. 

(sec:modelchemistries.ropt2.theory)=
## Theory
The second order Restricted Open-Shell Perturbation Theory (ROPT2) method is a perturbation theory scheme that can be applied to arbitrary CSF wave functions obtained
with the [CSF-ROHF method](sec:modelchemistries.hftype.rohf). It consists of a computationally cheap alternative to recover the dynamic correlation missing in the ROHF wave function.


The method uses the Dyall Hamiltonian, which is divided into an active and an inactive part:


$$ 
\hat{H}_{Dyall} = \hat{H}_{inact} + \hat{H}_{act}
$$ (eqn:modelchemistries.ropt2.dyall)

$$
\hat{H}_{inact} = \sum_{i}^{DOMOs} F^{C}_{ii}\hat{E}^{i}_{i} + \sum_{a}^{VMOs}F^{C}_{aa}\hat{E}^{a}_{a} + C
$$ (eqn:modelchemistries.ropt2.inact)

$$
C = 2 \sum_{i}^{DOMOs}h_{ii} + \sum_{i,j}^{DOMOs} [2(ii|jj) - (ij|ij)] - 2\sum_{i}^{DOMOs}F^{C}_{ii}
$$ (eqn:modelchemistries.ropt2.const)

$$
\hat{H}_{act} = \sum_{t,u}^{SOMOs} h^{eff}_{tu} \hat{E}^{t}_{u} + \frac{1}{2} \sum_{t,u,v,w}^{SOMOs} (tu|vw) (\hat{E}^{t}_{u}\hat{E}^{v}_{w} - \delta_{vu}\hat{E}^{t}_{w})
$$ (eqn:modelchemistries.ropt2.act)

In the above, $h_pq$ is the one-electron integral, $(pq|rs)$ are two-electron integrals, $\delta_{pq}$ is a Kronecker delta and $\hat{E}^{p}_{q}$ is the singlet excitation operator.
The $F^{C}_{pq}$ operator is given as:

$$
F_{pq}^{C} = h_{pq} + \sum_{i}^{DOMOs}[2(pq|ii) - (pi|qi)] + \sum_{I}^{N_{open}} \sum_{t \in I}\left[(pq|tt) - \frac{1}{2}(pt|qt)\right]
$$ (eqn:modelchemistries.ropt2.fock)

And $h_{eff}$ is defined as:

$$
h_{eff} = h_{tu} + \sum_{i}^{DOMOs} [2(tu|ii) - (ti|ui)]
$$ (eqn:modelchemistries.ropt2.heff)

The zeroth-order Hamiltonian is then defined as a partition of the Dyall Hamiltonian:

$$
\hat{H}_{0} = \hat{P}_{ROHF} \hat{H}_{Dyall} \hat{P}_{ROHF} + \hat{P}_{CAS - 1} \hat{H}_{Dyall} \hat{P}_{CAS-1} + \sum_{k,l}\hat{P}_{S_{l}^{(k)}} \hat{H}_{Dyall} \hat{P}_{S_{l}^{(k)}}
$$ (eqn:modelchemistries.ropt2.zeroth)

where $\hat{P}_{ROHF}$ is the projector operator onto the CSF-ROHF space, $\hat{P}_{CAS-1}$ is the projector onto the complementary CAS space spanned by the SOMOs of the reference CSF-ROHF and
$\hat{P}_{S_{l}^{(k)}}$ is the projector onto the perturber space $S_{l}^{(k)}$

The first-order corrected wavefunction is expanded in terms of the perturber functions of the diferent $S_{l}^{(k)}$ spaces. The second-order energy correction is given by:

$$
E_{ext}^{(2)} = - \sum_{\mu} \frac{\left\langle {\Psi^{(0)} \left|{ \hat{H} } \right|\Psi_{\mu}^{(k)}} \right\rangle \left\langle {\Psi_{\mu}^{(k)} \left|{ \hat{H} } \right|\Psi^{(0)}} \right\rangle}{E_{\mu}^{(0)}-E^{(0)}}
$$ (eqn:modelchemistries.ropt2.energy)

The perturber functions $\left|\Psi_{\mu}^{(k)} \right\rangle$ for the different perturber spaces are obtained by the diagonalization of $\hat{H_{0}}$ within a given perturber space. The different spaces are defined in {numref}`tab:modelchemistries.ropt2.perturbers`.

:::
(tab:modelchemistries.ropt2.perturbers)=
:::{list-table} Definition of the perturber functions for each of the peturbation classes.
:header-rows: 1
* - Subspaces
  - Perturber Operator
* - $S_{ijab}^{(0)}$
  - $\hat{V}_{ijab}^{(0)} = \hat{E}^{i}_{a}\hat{E}^{j}_{b}$
* - $S_{ija}^{(+1)}$
  - $\hat{V}_{ija}^{(+1)} = \hat{E}^{i}_{a}\hat{E}^{j}_{t}$
* - $S_{iab}^{(-1)}$
  - $\hat{V}_{iab}^{(-1)} = \hat{E}^{i}_{a}\hat{E}^{t}_{b}$
* - $S_{ij}^{(+2)}$
  - $\hat{V}_{ij}^{(+2)} = \hat{E}^{i}_{t}\hat{E}^{j}_{u}$
* - $S_{ab}^{(-2)}$
  - $\hat{V}_{ab}^{(-2)} = \hat{E}^{t}_{a}\hat{E}^{u}_{b}$
* - $S_{ia}^{(0)}$
  - $\hat{V}_{ia}^{(0)} = \hat{E}^{i}_{a}\hat{E}^{u}_{v}$ <br>
    $\hat{V}_{ia}^{(0)'} = \hat{E}^{i}_{t}\hat{E}^{u}_{a}$
* - $S_{i}^{(+1)}$
  - $\hat{V}_{i}^{(+1)} = \hat{E}^{i}_{t}\hat{E}^{u}_{v}$
* - $S_{a}^{(-1)}$
  - $\hat{V}_{a}^{(-1)} = \hat{E}^{t}_{a}\hat{E}^{u}_{v}$
:::

The energy correction from the CSFs pertaining to the complementary CAS space is obtained via a configuration interaction approach, where the CI matrix in the space of singly a doubly excited CSFs of the CAS space is diagonalized.
The correction is then:

$$
\Delta E_{CISD} = E_{CISD} - E_{CSF-ROHF}
$$ (eqn:modelchemistries.ropt2.cisdcorr)

$E_{CISD}$ is the energy of the eigenvector with the largest percentage of $\left|\Psi^{(0)} \right\rangle$ in its composition. The program has a default threshold of 90% composition for the selection of the eigenvector, this value can be changed
via the `CISDThresh` keyword.

The user can also request the use of the CISD density in the ROPT2 procedure. This is achieved by setting the `CISDdens` keyword to `true`.

The final CSF-ROPT2 energy expressions are:

$$
E_{CSF-ROPT2} = E_{CSF-ROHF} + \Delta E_{CISD} + E_{ext}^{(2)} \left[ \Gamma_{CSF-ROHF} \right]
$$ (eqn:modelchemistries.ropt2.finalE)

and, when requesting the use of the CISD density:

$$
E_{CSF-ROPT2[CISD]} = E_{CSF-ROHF} + \Delta E_{CISD} + E_{ext}^{(2)} \left[ \Gamma_{CISD} \right]
$$ (eqn:modelchemistries.ropt2.finalECISD)



(sec:modelchemistries.ropt2.usage)=
## Basic Usage
Here we present an example calculation on the $S = 5$ and $S = 0$ states of the Fe dimer [Fe<sub>2</sub>S<sub>2</sub>(SCH<sub>3</sub>)<sub>4</sub>]<sup>2-</sup>, which can be represented by the branching diagrams shown in {numref}`ropt2fig:fedimer`.

(ropt2fig:fedimer)=
```{figure} ../../images/fedimer_ropt.*

a) Molecular structure of the [Fe<sub>2</sub>S<sub>2</sub>(SCH<sub>3</sub>)<sub>4</sub>]<sup>2-</sup> dimer. b) Branching diagram representing the CSF of the S = 5 state of the dimer. c) Branching diagram representing the CSF of the S = 0 state of the dimer.
```

The CSF-ROPT2 can be requested via the `!CSF-ROPT2` simple imput keyword:

```orca
! cc-pVTZ cc-pVTZ/C TightSCF CSF-ROPT2
# The RI approximation is on by default, hence we need a /C auxiliary basis.

# The ROHF set up is made in the SCF block.
%scf
  HFTyp ROHF
  ROHF_Case HighSpin
  ROHF_Nel[1] 10
end
```

The final total CSF-ROPT2 energy as well as the contributions of each perturber subspace are giving in the output as:

```orca
-------------------------------------------------------
SCF Energy:                 -5068.367276152941 Eh
PT Class Vijab:        dE = -1.967705451786 Eh
PT Class Viab:         dE = -0.353278397270 Eh
PT Class Vab:          dE = -0.114467966424 Eh
PT Class Vija:         dE = -0.157865250588 Eh
PT Class Vij:          dE = -0.035637104231 Eh
PT Class Via:          dE = -0.238473322705 Eh
PT Class Va:           dE = -0.000000048462 Eh
PT Class Vi:           dE = -0.000000000069 Eh
Total PT Energy Correction: -2.867427541535 Eh
-------------------------------------------------------

Total CSF-ROPT2 time: 175.593384 sec 
Integral time:        160.375889 sec 
Densities time:       0.198052 sec 

------------------------------------------------
CSF-ROPT2 TOTAL ENERGY:     -5071.234703694 Eh
------------------------------------------------
```
 
For the $S = 0$ state:

```orca
! cc-pVTZ cc-pVTZ/C TightSCF CSF-ROPT2
# The RI approximation is on by default, hence we need a /C auxiliary basis.

# The ROHF set up is made in the SCF block.
%scf
  HFTyp ROHF
  ROHF_Case AF_CSF
  ROHF_AFOrbs 5,5
end
```

The output also prints the CISD correction:

```orca
-------------------------------------------------------
SCF Energy:                 -5068.363560456137 Eh
PT Class Vijab:        dE = -1.969594440637 Eh
PT Class Viab:         dE = -0.350604926264 Eh
PT Class Vab:          dE = -0.114790648276 Eh
PT Class Vija:         dE = -0.154661902323 Eh
PT Class Vij:          dE = -0.035235153303 Eh
PT Class Via:          dE = -0.236783301591 Eh
PT Class Va:           dE = -0.000154464561 Eh
PT Class Vi:           dE = -0.000206941224 Eh
CISD correction:            -0.008897020928 Eh
Total PT Energy Correction: -2.870928799108 Eh
-------------------------------------------------------

Total CSF-ROPT2 time: 162.242251 sec 
Integral time:        145.900692 sec 
Densities time:       0.212734 sec 

------------------------------------------------
CSF-ROPT2 TOTAL ENERGY:     -5071.234489255 Eh
------------------------------------------------
```


(sec:modelchemistries.ropt2.keywords)=
## Keywords

:::
(tab:modelchemistries.ropt2.keywords.simple)=
:::{flat-table} Simple input keyword selecting the CSF-ROPT2.
:header-rows: 1
* - Keyword
  - Description
* - `CSF-ROPT2`
  - Activates the CSF-ROPT2 procedure. By default the RI approximation is set to `true`
:::

:::
(tab:modelchemistries.ropt2.keywords.block)=
:::{flat-table} `%mp2` block input keywords that affect the CSF-ROPT2 method.
:header-rows: 1
* - Keyword
  - Options
  - Description
* - `RI`
  - `true`
  - Sets the resolution of the identity approximation [RI](sec:essentials.ri) for the two-electron integrals transformation step. (default: `true`).
* - `CISDdens`
  - `true`
  - Sets the use of the CISD density for the perturbation theory procedure. Triggers the CSF-ROPT2[CISD] method. (default:`false`).
* - `CISDThresh`
  - `0.95`
  - Sets the treshold for the selection of the CISD vector used in the internal correlation step of the CSF-ROPT2 procedure. (default:`0.90`).
* - `DoCEPA`
  - `false`
  - Triggers the use of CEPA(0) for the internal correlation step of the CSF-ROPT2 procedure. Cannot be used together with `CISDdens` = `true`. (default: `false`).
:::
