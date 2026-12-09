(sec:essentials.parallel)=
```{index} Parallel Runs, Multi-Process Runs
```
# Parallel and Multi-Process Runs

Most of the important modules in ORCA can run in parallel or in multi-process mode. There are parallel versions for Linux, MAC and Windows computers which make use of [OpenMPI (open-source MPI implementation)](https://www.open-mpi.org/) and Microsoft MPI (Windows only). Parallel execution means that the different processes perform the task in a synchronous manner, communicating results and synchronizing execution (via MPI). The multi-process mode also employs multiple processes. But these work independently, not knowing - and not needing to know what the other processes are doing. The latest ORCA version can even combine both modes. Please see the remarks in {ref}`sec:essentials.parallel.hints.multiprocess` for more details.

Parallel (or multi-process) execution is requested in the input via the `!Pal<n>` simple input keyword with $n \geq 2$

```orca
!PAL4
```

or via the `NProcs` setting within the `%pal` block.

```orca
%pal
  NProcs 4
end
```

Assuming that the MPI libraries are properly installed on your computer, it is fairly easy to run the parallel version of ORCA. You simply specify the number of parallel processes in the input and call (serial) ORCA (with full path). The parallelized modules of ORCA are started by the (serial) ORCA driver. If the driver finds `PAL4` or `%pal NProcs 4 end` (e.g.) in the input, it will start up the parallel modules instead of the serial ones.

:::{warning}
Do not start the ORCA driver with `mpirun`!
:::

Please see section {ref}`sec:essentials.parallel.hints` for what else has to be taken care of for a successful parallel run of ORCA.

(sec:essentials.parallel.calling)=
```{index} Parallel Modules, Multi-Process Modules
```
## Parallel and Multi-Process Modules

The following modules and utility programs are presently parallelized - or usable in multi-process mode.

(sec:essentials.parallel.calling.parallelmodules)=
### List of Parallelized Modules

:::{list-table}
* - AUTOCI - all methods
* - CASSCF / NEVPT2 / CASPT2 / CASSCFRESP
* - CIPSI
* - CIS/TDDFT / CISRESP
* - EDA
* - GRAD
* - GUESS
* - LEANSCF
* - MAGRELAX
* - MCRPA
* - MDCI (Canonical- and DLPNO-Methods)
* - MM
* - MP2 and RI-MP2 (including Gradients)
* - MRCI
* - PC
* - PLOT
* - PNMR
* - POP
* - PROP
* - PROPINT
* - REL
* - ROCIS
* - SCFGRAD
* - SCFRESP (with SCFHessian)
* - STARTUP
* - VPOT
:::

For a complete list of all modules and the description of their functionality, please refer to {ref}`sec:orcaarchitecture.components.components`.

The efficiency of the parallel modules is such that for RI-DFT perhaps up to 16 processors are a good idea while for hybrid DFT and Hartree-Fock a few more processors are appropriate. Above this, the overhead becomes significant and the parallelization loses efficiency. Coupled-cluster calculations usually scale well up to at least 8 processors but probably it is also worthwhile to try 16.

(sec:essentials.parallel.calling.multiprocessmodules)=
### List of Multi-Process Modules

:::{list-table}
* - Numerical Gradients, Frequencies, Overtones-and-Combination-Bands
* - VPT2
* - NEB (Nudged Elastic Band)
* - GOAT (Global Optimizer Algorithm)
:::

For numerical frequencies or gradient runs it makes sense to choose `NProcs = 4` or `8` times `6*Number of Atoms`. For VPT2 on larger systems you may well even try `16` times `6*Number of Atoms` - if you use multiple processes per displacement. Please check out section {ref}`sec:essentials.parallel.hints` for what you have to take care of for such calculations.

:::{note}
Parallelization is a difficult undertaking and there are many different protocols that work differently for different machines. Please understand that we cannot provide support for each and every platform. We are trying our best to make the parallelization transparent and provide executables for various platforms but we cannot guarantee that they always work on every system. Please see the download information for details of the version.
:::

(sec:essentials.parallel.hints)=
## Hints on the Use of Parallel ORCA

Many questions that are asked in the discussion forum deal with the parallel version of ORCA. Please understand that we cannot possibly provide one-on-one support for every parallel computer in the world. So, please make every effort to solve the technical problems locally together with your system administrator. Here are some explanations about what is special to the parallel version, which problems might arise from this and how to deal with them.

(sec:essentials.parallel.hints.singlenode)=
```{index} Single-Node Runs
```
### Single Node Runs

1. Parallel ORCA can be used with OpenMPI (on Linux and MAC) or MS-MPI (on Windows) only. Please see the download information for details of the relevant OpenMPI version for your platform.

   The OpenMPI version is configurable in a large variety of ways, which cannot be covered here. For a more detailed explanation of all available options, cf. <http://www.open-mpi.org>

2. Please note that the OpenMPI version is dynamically linked, that is, it needs at runtime the OpenMPI libraries (and several other standard libraries). If you compile MPI on your own computer, you also need to have a Fortran compiler, as `mpirun` will contain Fortran bindings.

   Remember to set `PATH` and `LD_LIBRARY_PATH` to `mpirun` and the MPI libraries.

3. Many problems arise because ORCA does not find its parallel executables. To avoid this, it is crucial to call ORCA with its complete pathname. The easiest and safest way to do so is to include the directory with the ORCA executables in your `$PATH`. Then start the calculation:

   ```sh
   # interactively:
   /mypath_orca_executables/orca MyMol.inp

   # batch:
   export PATH=/mypath_orca_executables:$PATH
   /mypath_orca_executables/orca $jobname.inp
   ```

   This seems redundant, but it really is important if you want to run a parallel calculation to call ORCA with the full path. Otherwise it will not be able to find the parallel executables.

4. It is recommended to run ORCA in local (not NFS-mounted) scratch directories (`/tmp1` or `/usr/local` e.g.) and to renew these directories for each run to avoid confusion with left-overs of a previous run.

5. It has proven convenient to use "wrapper" scripts. These scripts should

   ```text
   - set the path
   - create local scratch directories
   - copy input files to the scratch directory
   - start ORCA
   - save your results
   - remove the scratch directory
   ```

   A basic example of such a submission script for the parallel ORCA version is shown later in this section. This is for the Torque/PBS queuing system, running on Apple Mac OS X.

6. Parallel ORCA distinguishes the following cases of disk availability:

   1. each process works on its own (private) scratch directory (the data on this directory cannot be seen by any other process). This is flagged by **"working on local scratch directories"**
   2. all processes work in a common scratch directory (all processes can see all file data). ORCA will distinguish two situations:
      * all processes are on the same node - flagged by **"working on a common directory"**
      * the processes are distributed over multiple nodes but accessing a shared filesystem - flagged by **"working on a shared directory"**
   3. there are at least 2 groups of processes on different scratch directories, one of the groups consisting of more than 1 process - flagged by **"working on distributed directories"**

   Parallel ORCA will find out which of these cases exists and will handle the I/O respectively. If ORCA states disk availability differently from what you would expect, check the number of available nodes and/or the distribution pattern (`fill_up` / `round_robin`).

7. It is possible to pass additional MPI parameters to `mpirun` by adding these arguments to the ORCA call - all arguments enclosed in a single pair of quotes:

   ```sh
   /mypath_orca_executables/orca MyMol.inp "--bind-to none"
   ```

   or, for multiple arguments,

   ```sh
   /mypath_orca_executables/orca MyMol.inp "--bind-to none --verbose"
   ```

(sec:essentials.parallel.hints.multiplenodes)=
```{index} Multi-Node Runs
```
### Multi-Node Runs - Remote Execution

1. If parallel ORCA finds a file named `MyMol.nodes` in the directory where it is running, it will use the nodes listed in this file to start the processes on, provided your input file was `MyMol.inp`. You can use this file as your machinefile specifying your nodes, using the usual OpenMPI machinefile notation.

   ```text
   node1 cpu=2
   node2 cpu=2
   ```

   or

   ```text
   node1
   node1
   node2
   node2
   ```

   If you run the parallel ORCA version on only one computer, you do not need to provide a nodefile, and neither have to enable an `rsh`/`ssh` access, as in this case the processes will simply be forked. If you start ORCA within a queueing system, you also do not need to provide a nodefile. The queueing system will care for it.

2. If the ORCA environment variables are not equally defined on all participating compute nodes it might be advisable to export these variables. This can be achieved by passing the following additional parameters to `mpirun` via the ORCA call:

   ```sh
   /mypath_orca_executables/orca MyMol.inp "-x LD_LIBRARY_PATH -x PATH"
   ```

3. OpenMPI requires that the `PATH` environment variable be set to find executables on remote nodes. As it is not always possible to change the startup scripts accordingly, OpenMPI provides the additional option `--prefix`. Calling ORCA and requesting multiple processes for the parallelized modules should then look like

   ```sh
   /mypath_orca_executables/orca MyMol.inp "--prefix /my-openmpi-folder"
   /mypath_orca_executables/orca MyMol.inp "--prefix /my-openmpi-folder --machinefile MyMol.nodes"
   ```

   if not started via a queueing system.

   As ORCA is dynamically linked it also needs to know the location of the ORCA libraries. This can be communicated via

   ```sh
   /mypath_orca_executables/orca MyMol.inp "--prefix /my-openmpi-folder --machinefile MyMol.nodes -x LD_LIBRARY_PATH"
   ```

(sec:essentials.parallel.hints.multiprocess)=
```{index} Multi-Process Calculations
```
### Multi-Process Calculations

1. An additional remark on multi-process numerical calculations (frequencies, gradient, (hybrid) Hessian), VPT2, NEB, and GOAT:

   The processes that execute these calculations do not work in parallel, but independently, often in a totally asynchronous manner. The numerical calculations will start as many processes as you dedicated for the parallel parts before and they will run on the same nodes. If your calculation runs on multiple nodes, you have to set the environment variable `RSH_COMMAND` to either `rsh` or `ssh`. If `RSH_COMMAND` is not defined, ORCA will abort. This prevents that all processes of a multi-node run are started on the master node.

2. The parallelization of NumCalc has provides some additional flexibility. If before ORCA would start `NProcs` displacements with a single process each, the user can decide on how many processes should work together on a single displacement by additionally using the `NProcs_Group` keyword within the `%pal` block

   For this the `NProcs` keyword got a sibling:

   ```orca
   %pal
     NProcs       32 # or NProcs_World - total number of parallel processes
     NProcs_Group  4 #                 - number of parallel processes per sub-task
   end
   ```

   This setting will make ORCA use 32 processes, with 4 processes working on the same displacement, thus running 8 displacements simultaneously.

   The methods that can profit from this new feature are
   - all NumCalc methods: NumGrad, NumFreq, VPT2, Overtones, NEB, and GOAT
   - the analytical (parallel) Hessian, leading to a nice increase of parallel performance for really large calculations

   It is highly recommended to choose `NProcs_Group` to be an integer divisor of `NProcs`.

   For convenience a respective flexible simple input keyword `!PAL<n>(<i>x<j>)` is available with $n \geq 2$, $i,j \geq 1$, $n = i \times j$. Some examples are given below.

   ```orca
   !PAL4(2x2)   # 2 groups of 2 workers
   !PAL8(4x2)   # 4 groups of 2 workers
   !PAL8(2x4)   # ...
   !PAL16(4x4)
   !PAL32(8x4)
   !PAL32(4x8)
   !PAL64(8x8)
   ```

   :::{tip}
   `mpirun` automatically binds processes as of the start of the v1.8 series. For NumCalc this can result in all displacements being run on the same set of cores, leading to severe performance degradation. There are different workarounds for this:

   - You can switch off this behaviour by passing `--bind-to none` as an additional MPI parameter to ORCA.
   - Alternatively you can disable the binding via environment setting: `OMPI_MCA_hwloc_base_binding_policy none`
   - The most efficient solution is to use a resource manager (such as SLURM, PBS or others) and make sure Open MPI was built to support it. These resource managers will make sure that each job will run on a different set of cores. This way you will have the advantage of binding without the problem of running multiple calculations on the same cores.
   :::

   :::{note}
   If your system administration does not allow to connect via `rsh`/`ssh` to other compute nodes, you unfortunately cannot make use of parallel sub-calculations within NumCalc runs. This affects NEB as well as GOAT, VPT2, Overtone-and-Combination-Bands, and Numerical Frequencies and Gradients.
   :::

3. Wrapper script to start ORCA

   ```zsh
   #!/bin/zsh

   setopt EXTENDED_GLOB
   setopt NULL_GLOB
   #export MKL_NUM_THREADS=1

   b=${1:r}

   #get number of procs.... close your eyes... (it really works!)
   if [[ ${$(grep -e '^!' $1):u} == !*(#b)PAL(<0-9>##)* ]]; then
     nprocs=$match
     let "nodes=nprocs"
   elif [[ ${(j: :) $(grep -v '^#' $1):u} == *%(#b)PAL*NPROCS' '#(<0-9>##)* ]]; then
     nprocs=$match
     let "nodes=nprocs"
   fi

   cat > ${b}.job <<EOF
   #!/bin/zsh
   #PBS -l nodes=1:ppn=${nodes:=1}
   #PBS -S /bin/zsh
   #PBS -l walltime=8760:00:00

   setopt EXTENDED_GLOB
   setopt NULL_GLOB
   export PATH=$PBS_O_PATH

   logfile=$PBS_O_WORKDIR/${b}.log
   tdir=$(mktemp -d /Volumes/scratch/$USER/${b}__XXXXXX)

   trap '
   echo "Job terminated from outer space!" >> $logfile
   rm -rf $tdir
   exit
   ' TERM

   cp $PBS_O_WORKDIR/$1 $tdir
   foreach f ($PBS_O_WORKDIR/*.gbw $PBS_O_WORKDIR/*.pot) { cp $f $tdir }
   cd $tdir

   echo "Job started from ${PBS_O_HOST}, running on $(hostname) in $tdir using $(which orca)" > $logfile
   orca $1 1>>$logfile 2>&1

   cp ^(*.(inp|tmp*)) $PBS_O_WORKDIR/
   rm -rf $tdir

   EOF

   qsub -j oe -o ${b}.job.out ${b}.job
   ```

(sec:essentials.parallel.keywords)=
## Keywords

:::{tabularcolumns} \Y{0.30}\Y{0.70}
:::
(tab:essentials.parallel.keywords.simple)=
:::{flat-table} Simple input keywords related to parallel and multi-process execution.
:header-rows: 1
:class: footnotesize

* - Keyword
  - Description

* - `PAL<n>`
  - Request n parallel processes. $n \geq 2$.

* - `PAL<n>(<i>x<j>)`
  - Run $i$ groups of $j$ workers. $n \geq 2$, $i,j \geq 1$, $n = i \times j$
:::

:::{tabularcolumns} \Y{0.28}\Y{0.22}\Y{0.50}
:::
(tab:essentials.parallel.keywords.block)=
:::{flat-table} `%pal` block input keywords related to parallel and multi-process execution.
:header-rows: 1
:class: footnotesize

* - Keyword
  - Option
  - Description

* - `NProcs`
  - `<int>`
  - Total number of parallel processes

* - `NProcs_World`
  - `<int>`
  - Alias for the total number of parallel processes

* - `NProcs_Group`
  - `<int>`
  - Number of parallel processes per sub-task in NumCalc-style group execution

:::