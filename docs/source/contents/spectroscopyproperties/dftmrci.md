```{index} DFT/MRCI, DFTMRCI
```

(sec:spectroscopyproperties.dftmrci)=
# DFT/MRCI

:::{warning}
  The DFT/MRCI interface is no longer maintained. You can use it as is, but we do not offer support for it nor guarantee the correctness of results produced with the interface.
:::


`DFT/MRCI` (density functional theory/multireference configuration interaction) is a method originally developed by Waletzke and Grimme {cite}`Grimme1999jcp`, and later extended by Marian and coworkers.{cite}`Marian2019wcms`
The DFT/MRCI program and a user manual are distributed by the Marian group on their homepage{cite}`dftmrci` and are available upon request. 
ORCA provides an interface for the DFT/MRCI program, and writes all files needed for the subsequent DFT/MRCI calculation to the working directory.   
To request this write-out, you can use the `dftmrci` keyword:

```orcainput
! RKS BHLYP def2-SVP def2-SVP/C DFTMRCI

* XYZFile 0 1 coord.xyz
```

This will produce a `*.DFTMRCI.inp` input file and the `*.bkji` file containing transformed three-index integrals expected by the DFT/MRCI program. 

:::{admonition} Further Notes 
:class: note
- It is necessary to declare a RI-C fitting basis (here: `def2-SVP/C`) for this run, when the `DFTMRCI` keyword is given.
- The DFT/MRCI interface runs in serial and does not benefit from increasing the number of MPI cores. For large molecules (and basis sets), you should expect long runtimes.  
- The DFT/MRCI Hamiltonians are parametrized for the BHLYP{cite}`becke1993chem1` functional.
- Only the intermediates generated from a restricted calculation (`RKS`) should be used.   
:::


