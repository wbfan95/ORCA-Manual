```{only} html
<span data-index="remove-from-meili" hidden></span>
```

(sec:preface.foreword)=
```{index} Foreword by F. Neese
```
# Foreword

(sec:preface.foreword.700)=
## Version 7.0.0

On June 17th, 2025, a little less than 18 months ago, we released ORCA 6.1. When ORCA 6 was released on July 1st, 2024, following the monumental rewrite of the program, we promised that the new and much more streamlined infrastructure would allow us to develop the program at a pace that had not been possible before. ORCA 6.1 gave a first indication of what this would mean in practice. With ORCA 7, I think we can safely say that the enormous effort that went into ORCA 6 has paid off. ORCA 7 is a much larger and more comprehensive release, and we are incredibly proud to present to you what is, in our view, by far the most efficient and most powerful version of the program that we have ever created.

ORCA has grown enormously in popularity since the release of ORCA 6. The number of registered academic users has been growing roughly quadratically with time for several years and, at the time of writing, has surpassed 150000. Likewise, [FACCTs](https://www.faccts.de) has been remarkably successful in the commercial market, with more than 80 companies having licensed ORCA, among them some of the largest players in the pharmaceutical, chemical, materials, and software industries. These are numbers that I could not remotely have imagined when I started writing ORCA some 30 years ago.
The enthusiasm of the user community is a tremendous source of motivation for us to continue pushing the boundaries of what is possible with quantum chemistry and, more generally, with theoretical chemistry. Our aim is to provide our users with tools that are easy to use, make accurate predictions and offer state-of-the-art performance. We want ORCA to act as a bridge between the world of practising chemists, biochemists, materials scientists and spectroscopists (to name just a few of our user groups) and the quantum world governed by the first principles of physics. It is particularly rewarding when the results of a calculation not only help to understand the outcome of an experiment but give rise to new ideas and, ultimately, inspire new experiments.
In ORCA 7, we have continued to invest heavily in the computational infrastructure. This has led to significant speedups for many of the “bread and butter” tasks of computational chemistry, such as the calculation of structures, energies, vibrational frequencies, spectra and reaction paths with density functional theory or correlated wavefunction methods. Many calculations now run 20-30% faster, some even 50-60% faster than before. We consider this substantial progress for a program that already enjoys a reputation for being highly efficient. Among the many developments in ORCA 7 are faster integrals, a greatly enhanced RI-JK infrastructure, analytic RI-JK Hessians, a highly efficient implementation of [RPAC](sec:modelchemistries.rpa) (and the sigma functional) and a new linear-scaling approximation to the Coulomb term ([COS-BUPO/J](sec:essentials.integralhandling.bubblepole)). The full list of new features can be found in the changelog.

A major highlight of ORCA 7 is the [SURFF](sec:modelchemistries.surff) force field developed by Bernardo de Souza at FACCTs. SURFF integrates smoothly with ORCA, combines high accuracy with excellent computational efficiency and allows us to deal with systems of millions of atoms. Perhaps even more exciting are the possibilities that arise from using SURFF in conjunction with other parts of ORCA, such as [QM/MM](sec:multiscalesimulations.qmmm.orca), [molecular dynamics](sec:moldyn), [GOAT](sec:structurereactivity.goat), [DOCKER](sec:structurereactivity.docker) and [SOLVATOR](sec:structurereactivity.solvator).

We have also spent considerable effort on improving the interoperability of ORCA. The [JSON](sec:orca_2json) interface, the compound functionality and the property files have all been further enhanced. In addition, we have connected ORCA to a number of exciting external developments, including Microsoft's [Skala](sec:modelchemistries.dft.skala) functional and [NVIDIA's cuEST library](sec:essentials.gpu). With the latter, ORCA can already perform spectacularly efficient Hartree-Fock and DFT energy and gradient calculations on NVIDIA GPUs. This is, of course, only the prelude to more extensive GPU support in future versions of ORCA.

Creating ORCA 7 was a tour de force. Much of the work that goes into an ORCA release is not immediately apparent to the users of the program. What gives me enormous pleasure is to see how much joy there is in the teams despite the humungous amount of work involved. I consider it a great privilege to work with so many highly talented people who are so passionate for this project. My heartfelt thanks go to all members of the development teams at the Max-Planck-Institut für Kohlenforschung and at FACCTs, as well as to our many collaborators around the world, for their skill, their creativity, their dedication and, not least, their patience in making ORCA 7 a reality.

To you, the ORCA community, thank you very much for your loyalty to the project and for your continuing enthusiasm! We hope that something of the joy that went into creating ORCA 7 will come across when you work with it. Above all, we hope that it will help you do great science. Now it is your turn - enjoy ORCA 7!


Frank Neese

On behalf of the ORCA development teams

December 4th, 2026