# Workflow notes and validation audit

This document distinguishes the historical analysis record from the cleaned workflow template in this repository.

## What is represented

The supplied materials document a Linux-based, single-sample analysis of `SRR1770413` against *E. coli* K-12 MG1655 (`GCF_000005845.2`, chromosome `NC_000913.3`). The stages include FastQC, BWA-MEM, SAMtools, GATK, BCFtools, GFF-based gene lookup, `samtools mpileup`, Python codon interpretation, and IGV review.

## Corrections made in the repository template

1. **Paths:** The original code mixes paths such as `input/E.coli_K12_MG1655.fa`, `input/E.coli/fasta/E.coli_K12_MG1655.fa`, and project-root-prefixed paths. The cleaned pipeline uses paths defined in `config/project.env`.
2. **Single-end input:** The workflow notes report `0 paired in sequencing`. The provided pipeline therefore accepts one FASTQ input and uses a single-end `bwa mem` invocation. Do not pass two FASTQ files unless the sample metadata is independently checked and the workflow is deliberately changed.
3. **BCFtools filter expression:** Some historical commands use `%QUAL` inside the `bcftools filter -i` expression. `%QUAL` is a query-format placeholder, not the usual filter expression field. The cleaned pipeline uses `QUAL` and `INFO/DP` / `INFO/MQ` expressions.
4. **Ploidy:** *E. coli* is haploid. The supplied notes say the historical GATK run was not rerun with `--sample-ploidy 1`, and they caution against relying on its `GT` field. The cleaned template sets `SAMPLE_PLOIDY=1` for HaplotypeCaller and GenotypeGVCFs. A rerun with haploid ploidy may produce different genotype fields and possibly different calls; it is not a byte-for-byte recreation of the historical VCF.
5. **Trimming provenance:** The records mention a trimmed FASTQ filename and compare mapping rates before/after trimming, but do not provide a complete trimming command, software version, or parameter set. The pipeline does not invent a trimming step.
6. **Coverage:** The historical notes describe most regions as approximately 45–65×. The original `samtools depth` command shown in the code does not use `-aa`, so zero-depth positions may not be represented in the output. Do not infer whole-genome breadth from the plotted covered positions alone.
7. **SNP count:** The notes report 236 SNPs after quality filtering. The original command history has path inconsistencies and a malformed trailing punctuation character in one redirection line. Recompute this count from the corrected pipeline before presenting it as a newly reproduced result.
8. **Case-study interpretation:** `PASS` is a technical filter label. It is not evidence of phenotype, causality, or altered enzyme activity.

## Items requiring local validation before claiming full reproducibility

- Install the Conda environment and confirm exact tool versions.
- Confirm that the downloaded SRA run produces one FASTQ file and that the reference FASTA header contains `NC_000913.3`.
- Decide whether the analysis should use raw or trimmed reads; record the trimming procedure if applicable.
- Run the complete pipeline on the selected input.
- Check the output VCF header and INFO tags to confirm `DP` and `MQ` are available for filtering.
- Recompute SNP/INDEL counts and mapping/coverage metrics.
- Confirm the `frmA` reference base and CDS coordinates against the downloaded FASTA/GFF.
- Review the `stfR` candidate in IGV and interpret the mixed REF/ALT support conservatively.

## Scope

This is a single-sample variant analysis relative to a reference genome. It does not establish whether a candidate variant causes a phenotype, and it does not constitute multi-sample joint genotyping.
