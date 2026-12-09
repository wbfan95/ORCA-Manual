```{index} Dewar-Healy-Stewart Method, Bracket Method; DHS
```
(sec:structurereactivity.dhs)=
# Dewar–Healy–Stewart Method
## Theory

An alternative approach to [NEB](#sec:structurereactivity.neb) method for estimating the geometry of a first-order saddle point was introduced by Dewar, Healy, and Stewart (DHS) {cite}`Stewart1983`. Like NEB, the DHS method is a double-ended approach designed to locate the transition state of a chemical reaction starting from optimized reactant and product geometries.

In the DHS method, both endpoint structures are progressively brought closer together while a constrained geometry optimization is performed, such that they “bracket” the first-order saddle point.

{numref}`fig:dhs-ex` illustrates the original formulation of the DHS procedure. The calculation begins with two initial geometries: RB (reactant branch) and PB (product branch). Each DHS iteration consists of two stages:

I. Geometry distortion:
    The structure with lower energy (RB in this example) is displaced toward the higher-energy structure (PB), generating a new geometry denoted as RB1′.

II. Constrained optimization:
    The distorted geometry (RB1′) is then optimized under the constraint of a fixed distance to PB, yielding a new pair of structures (PB–RB1), which serves as the starting point for the next DHS iteration.

(fig:dhs-ex)=
:::{figure} ../../images/dhs-ex.*

Schematic representation of the DHS procedure on a two-dimensional potential energy surface. Panels I–IV show the successive configurations generated during the iterative process, starting from the initial reactant (RB) and product (PB) geometries.

:::

This procedure is iterated by distorting and pivoted-optimizing the structure with lower energy. For example, in the second DHS step ({numref}`fig:dhs-ex`, III), RB1 generates RB2, while in the third DHS step ({numref}`fig:dhs-ex`, IV), PB (now lower in energy than RB2) generates PB1.

After several iterations, the two geometries—one from the reactant branch and one from the product branch—approach each other and eventually “bracket” the first-order saddle point.

The main advantage of the DHS formulation compared to NEB is that it requires only two geometries to estimate the transition state. In addition, each iteration requires the evaluation of the energy and gradient for only one structure. However, the original DHS formulation requires a full constrained geometry optimization at every step, which involves multiple gradient evaluations and can be computationally expensive.

In ORCA, this limitation is addressed by using a modified DHS scheme. The distance reduction step is performed using the Image-Dependent Pair Potential (IDPP) method {cite}`IDPP2014` instead of linear interpolation. Additionally, instead of a full constrained optimization, only a single relaxation step is carried out based on a local quadratic approximation (LQA) of the potential energy surface, with multiple microiterations performed within an LQA trust region.

As a result, the number of energy and gradient evaluations per DHS iteration is significantly reduced, improving the overall efficiency of the algorithm.

```{index} Dewar-Healy-Stewart Method, Bracket Method; Optimization with DHS
```
(sec:structurereactivity.optimization.dhs)=
## Optimizations using the Dewar-Healy-Stewart Method 

(sec:structurereactivity.optimization.dhsstandar)=
### Standard DHS Usage

The simplest DHS calculation, similar to NEB, requires only the geometries of the reactant and product states. One structure is provided through the standard input coordinates, while the other is specified using the `%dhs` block.

```orca
!DHS # or !DHS-TS (see below) 

%dhs
 product "p.xyz"
end

*xyzfile 0 1 r.xyz

```

At the start of a DHS calculation, a header is printed summarizing all parameters and options used in the setup.

```orca
--------------------------------------------------------------------------------
                                DHS Calculation
--------------------------------------------------------------------------------

DHS Settings:
  Max. no of cycles (MaxIter)         .... Distance based
  Disp. type                          .... IDPP
    IDPP images                       .... 100
  Geometry optimization Steps         .... 1  
  Steep Lenght                        .... 0.400 bohr
  Fine Steep Length                   .... 0.050 bohr
  Reading Products geometry from      .... p.xyz
  Optimize Initial Geometries         .... NO
  Max. no of LQA micro cycles         .... 10000
  LQA Step size scale                 ....  1.0000e-02
  LQA Step size threshould            ....  1.0000e-05
  Initial Reactant Hessian            .... Compute analytically
  Initial Product Hessian             .... Compute analytically
  Update Hessian method               .... Bofill
  Update freq.                        .... Double
  Max Trust Region                    ....  2.0000e-01

Convergence Tolerances:
  RMSD Steep                          .... -4.0000e-01 bohr
  RMSD Fine Steep                     .... -4.0000e-01 bohr
  Dist. Steep                         ....  1.4000e+00 bohr
  Dist. Fine Steep                    ....  8.0000e-01 bohr
   
Keep redirected files                 .... NO
Storing Reactant trajectory in        .... dhs_reactant_ev.xyz
Storing Product trajectory in         .... dhs_product_ev.xyz
Storing TS Guess in                   .... dhs_DHS_TS.xyz
```

Subsequently, a single-point energy calculation is performed for both the reactant and product geometries to determine which structure has the lower energy. This lower-energy structure is then selected as the one to be distorted in the first DHS step.

At each step of the DHS procedure, the energies of both the reactant branch and product branch geometries are reported, along with the distance and the RMSD between the two geometries.

```orca
---------------------------------------------------------------
                        DHS OPTIMIZATION
---------------------------------------------------------------

Moving Reactant
------------------------------------------------------------------------
DHS Step: 0 StepSize:  4.0000e-01
         Energy Rbranch     -14.459925904750 Energy Pbranch     -14.459942517040
         RMSD  1.2298e+00 Dist  3.4783e+00
------------------------------------------------------------------------

...

Moving Products
------------------------------------------------------------------------
DHS Step: 1 StepSize:  4.0000e-01
         Energy Rbranch     -14.459925904750 Energy Pbranch     -14.456909139710
         RMSD  1.0867e+00 Dist  3.0736e+00
------------------------------------------------------------------------

...

Moving Products
------------------------------------------------------------------------
DHS Step: 2 StepSize:  4.0000e-01
         Energy Rbranch     -14.457124865570 Energy Pbranch     -14.456909139710
         RMSD  9.4841e-01 Dist  2.6825e+00
------------------------------------------------------------------------

...

DHS Step: 5 StepSize:  4.0000e-01 
         Energy Rbranch     -14.429064622070 Energy Pbranch     -14.446205143190
         RMSD  5.2237e-01 Dist  1.4775e+00
------------------------------------------------------------------------

...

DHS Step: 6 StepSize:  5.0000e-02 
         Energy Rbranch     -14.429064622070 Energy Pbranch     -14.426141385750
         RMSD  3.8016e-01 Dist  1.0753e+00
------------------------------------------------------------------------

...

DHS Step: 11 StepSize:  5.0000e-02 
         Energy Rbranch     -14.421695702300 Energy Pbranch     -14.420623602820
         RMSD  2.9026e-01 Dist  8.2099e-01
------------------------------------------------------------------------

...

DHS Step: 12 StepSize:  5.0000e-02 
         Energy Rbranch     -14.418642580050 Energy Pbranch     -14.420623602820
         RMSD  2.7267e-01 Dist  7.7124e-01


```
As shown in the output above, DHS employs two step sizes and two convergence thresholds. While the separation between the reactant and product branch geometries exceeds `StepThresh` (or `RMSDStepThresh`, if requested), each DHS step reduces the distance betwen geometries a `Stepsize` value (default: 0.40 bohr). Once the distance falls below `StepThresh`, the algorithm switches to the `FineStepsize` Length (default: 0.05 bohr), which is applied until the final convergence threshold, `ConvThresh` (or `RMSDConvThresh`, if requested), is reached. At this point, the higher-energy geometry is selected as the best candidate for the first-order saddle point and stored in the `_DHS_TS.xyz` file.

```orca
                      *************************************************
                      ***               TS CANDIDATE                ***
                      *************************************************
---------------------------------
CARTESIAN COORDINATES (ANGSTROEM)
---------------------------------
  C      0.083114    0.013799   -0.496089
  C     -0.078141    0.022132    0.977579
  O      1.167648   -0.107967   -1.078581
  O     -0.887276    0.090193   -1.358321
  H     -0.002749   -0.022615   -2.067160
  H     -1.045440    0.401505    1.287349
  H      0.034938   -1.006316    1.321258
  H      0.727905    0.609270    1.413965
```

Additionally, the files `_reactant_ev_trj.xyz` and `_product_ev_trj.xyz` store the geometries of the reactant and product branches at each DHS step.

:::{Note}

-   DHS movement criteria depend on the energy of each geometry. As a result, starting a calculation from poorly converged structures may lead to the algorithm moving only one branch, effectively driving it toward the other structure.

-   DHS convergence is defined in terms of the distance between images. Consequently, the convergence criterion will always be reached if the total displacement (number of DHS steps × step size) exceeds the initial separation between the structures. However, the quality of the first-order saddle-point candidate depends on the effectiveness of the relaxation steps in bringing the geometries sufficiently close to the minimum energy path.

:::

(sec:structurereactivity.optimization.dhsts)=
### Transition-State Optimization Using DHS

As in NEB, DHS can be combined with transition-state optimization using the `!DHS-TS` keyword.
In this case, after the standard DHS calculation finishes, an initial Hessian is computed and a transition-state optimization is automatically performed starting from the DHS first-order saddle-point candidate.

```orca
                       *****************************
                       * Geometry Optimization Run *
                       *****************************

Geometry optimization settings:
Update method            Update   .... Bofill
Choice of coordinates    CoordSys .... (2022) Redundant Internals
Initial Hessian          InHess   .... Read
Max. no of cycles        MaxIter  .... 50

Convergence Tolerances:
Energy Change            TolE     ....  5.0000e-06 Eh
Max. Gradient            TolMAXG  ....  3.0000e-04 Eh/bohr
RMS Gradient             TolRMSG  ....  1.0000e-04 Eh/bohr
Max. Displacement        TolMAXD  ....  4.0000e-03 bohr
RMS Displacement         TolRMSD  ....  2.0000e-03 bohr
Strict Convergence                .... False
```

Additional modifications on the TS optimization may be requested directyl from the `%geom` block as explained in [Transition State Searches](#sec:structurereactivity.optimization.transitionstate).


```{index} Dewar-Healy-Stewart Method, Bracket Method; DHS Keywords
```
(sec:structurereactivity.dhs.keywords)=
## Summary of Keywords

```orca
! DHS                                # Perform DHS calculation
! DHS-TS                             # DHS calculation followed by TS optimization

%dhs
  # =========================
  # Basic settings
  # =========================
  Product           "product.xyz"    # Product structure (mandatory input)
  PrintLevel        1                # Output verbosity (1 = normal, up to 4 = detailed)

  # =========================
  # Initial geometries
  # =========================
  InitialDist       -1.0             # If > 0.0, generate IDPP band and select initial geometries
  OptimizeInitials  false            # Optimize reactant and product before DHS
  UseGstep          true             # Use ORCA Gstep optimizer (else LQA relaxation)
  PivotInitials     false            # Keep reactant-product distance fixed (only if UseGstep = false)

  # =========================
  # Optimization parameters
  # =========================
  MaxIter           -1               # Max DHS iterations (<0 = automatic detection)
  StepSize          0.40             # Step size for reducing image distance
  FineStepSize      0.05             # Step size below StepTHRESH/RMSDStepTHRESH
  LQAMIters         10000            # Max LQA microiterations
  LQAThresh         1.0e-5           # LQA convergence threshold
  LQATrust          0.2              # LQA trust radius
  LQASZScale        0.01             # LQA step scaling factor

  # =========================
  # Geometry distortion method
  # =========================
  DispType          IDPP             # Options: IDPP (default) | Linear
  NIDPP             100              # Number of IDPP images

  # =========================
  # LQA Hessian settings
  # =========================
  InHess            Analytical       # Initial Hessian:
                                     # HUnit | HLindh | HAlmloef | HSchlegel | HSwart

  LQAHess           LQACalc_BofillUpdate   # Hessian update method:
                                           # LQACalc_ANFreq | LQACalc_NUMFreq
                                           # LQACalc_RuedenbergUpdate
                                           # LQACalc_MSUpdate
                                           # LQACalc_PBSUpdate

  HessDUpdate       true             # Additiona Hessian update after DHS pivoted optimization

  # =========================
  # TS refinement
  # =========================
  InterpolateTS     false            # Interpolate TS between final DHS geometries
  DWINEBCIMS        100              # DWI-NEB-CI interpolation steps (0 = IDPP)
  DWINEBCI_MAXF     0.01             # Force threshold for DWI-NEB-CI

  # =========================
  # Convergence thresholds
  # =========================
  StepThresh        0.8              # Distance threshold (Bohr) to switch to FineStepSize
  RMSDStepThresh   -0.4              # RMSD threshold to switch to FineStepSize
  ConvThresh        2.0e-3           # Distance convergence tolerance (Bohr)
  RMSDConvThresh   -0.4              # RMSD convergence tolerance

  # =========================
  # Gstep convergence settings
  # =========================
  CONVERGENCE       NORMAL           # Options: NORMAL | LOOSE | TIGHT | VERYTIGHT

  TolE              5e-6             # Energy change threshold (a.u.)
  TolRMSG           1e-4             # RMS gradient threshold (a.u.)
  TolMaxG           3e-4             # Max gradient threshold (a.u.)
  TolRMSD           2e-3             # RMS displacement threshold (a.u.)
  TolMaxD           4e-3             # Max displacement threshold (a.u.)

end

```


