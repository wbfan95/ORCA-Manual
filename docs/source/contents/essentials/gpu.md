(sec:essentials.gpu)=
```{index} GPU Acceleration
```
# GPU Acceleration 

:::{important}
GPU acceleration is currently only available on Linux systems with Nvidia GPUs.
:::

Starting with ORCA 7.0, GPU acceleration has been added to the program.
In the following subsections, some overview on the necessary setup to run these calculations and the currently supported calculations is given.

(sec:essentials.gpu.setup)=
## GPU Setup

ORCA is not distributed with the libraries to run the GPU calculations, it is only linked against them.

ORCA binaries for CUDA 12 and CUDA 13 are provided separately. 
If the Nvidia GPU drivers are already installed on your system, use `nvidia-smi` to get your hardware details and supported CUDA version.
Look for `CUDA VERSION` in the header of the output.
In general, if you can influence it prefer CUDA 13 over 12 for better performance.

Before downloading the corresponding ORCA binaries, make sure you have installed the necessary Nvidia libraries according to the chosen CUDA version.

Necessary Nvidia libraries (either choose CUDA 12 or 13):
- cuEST v 0.3.0 and upwards (compiled against your chosen CUDA version)
- CUDA Toolkit with at least the following libraries
   - CUDA Runtime
   - cuBLAS
   - cuSolver
   - cuSparse
   - nvrtc
   - nvJitLink

Instructions on the download and install of these packages can be found under the following links:
- cuEST https://developer.nvidia.com/cuda/cuda-x-libraries/cuest
- CUDA Toolkit https://developer.nvidia.com/cuda/toolkit

Please make sure to install these packages as described in their documentation.
If these libraries are not in the standard system-wide directories for shared libraries be sure to add them to `LD_LIBRARY_PATH` before an ORCA run (for example in your submission script):

`export LD_LIBRARY_PATH=/opt/cuest/lib:/usr/local/cuda/lib64:{LD_LIBRARY_PATH}`

These are example paths, please look where your libraries are installed.

(sec:essentials.gpu.methods)=
## Methods with GPU Acceleration


The use of the GPU can be enabled in general in the `%method` block:

```orca
%method 
    UseGPU 	true
end
```

ORCA 7.0.0:

- GPU acceleration is supported for SCF methods using RIJK only (not RIJ methods).
- first analytical gradients for JK in the RI-JK approximation

An example for such a calculation using the PBE0 DFT method:

```orca
! PBE0 def2-SVP RI-JK 

%basis
AUXJK "def2/JKsmall"
end
%method 
UseGPU 	true
end
%pal nprocs 8 end
```

In addition to the `!PBE0` method key and `def2-SVP` basis, we also need to enable `RI-JK`.
When using the RI-JK approximation, the auxiliary basis set needs to defined in the `%basis` block.

The use of a GPU can be combined with CPU-based MPI parallelization like in the example above or the easier `PAL8` keyword.
In fact, using multiple CPUs is recommended as only the RI-approximated J and K contributions to the Fock matrix are computed on the GPU for the ORCA 7.0.0 release.

The RI-JK method needs quite a lot of GPU memory to save the necessary intermediates, hence this method is restricted by its memory footprint. Direct methods with less memory footprint are planned for future releases.

:::{warning}
Range-separated hybrid functionals can be configured with `UseGPU   true`, however the energies are not correct.
Please use the CPU-only version for range-separated hybrid DFT calculations! 
:::