# E. coli K-12 Genome Variation Analysis

A Linux-based bioinformatics workflow for short-read quality assessment, reference-genome alignment, variant calling, SNP/INDEL filtering, and read-level interpretation in *Escherichia coli* K-12.

This repository organizes the analysis workflow documented for sample **SRR1770413** against the *E. coli* K-12 MG1655 reference genome (**NCBI accession GCF_000005845.2; chromosome accession NC_000913.3**). It includes a reproducible workflow template, focused analysis utilities, documented candidate variants, and notes about validation requirements.

> **Reproducibility status:** This repository is a cleaned and corrected organization of the supplied project materials. The complete workflow has **not** yet been independently rerun from raw reads in a clean environment. Some historical commands and paths were inconsistent; corrected commands are provided where possible and are identified in the workflow notes. Do not interpret the historical results below as a fresh run of the scripts in this repository.

## Project highlights

- Quality control of single-end Illumina reads with FastQC.
- Alignment to the MG1655 reference with BWA-MEM.
- BAM sorting, duplicate marking, indexing, and mapping/coverage summaries with SAMtools and GATK.
- GVCF-based variant calling with GATK HaplotypeCaller and GenotypeGVCFs.
- Quality filtering and SNP/INDEL separation with BCFtools.
- Read-level review of selected variants using allele depths, SAMtools mpileup, and IGV.
- Codon-level interpretation of a candidate variant in **frmA**.

## Workflow

```text
NCBI SRA reads (SRR1770413; single-end)
              |
              v
       FastQC quality check
              |
              v
   BWA-MEM alignment to MG1655
              |
              v
 SAMtools sort/index + GATK duplicate marking
              |
              v
       Mapping / depth QC
              |
              v
 GATK HaplotypeCaller (GVCF mode)
              |
              v
       GenotypeGVCFs
              |
              v
      BCFtools filtering
              |
       +------+------+
       |             |
       v             v
      SNPs          INDELs
       |
       v
Allele-depth review / mpileup / GFF / IGV
       |
       v
Candidate coding-effect interpretation
```

## Data sources

The large input datasets are intentionally **not** stored in this repository.

| Data | Identifier | Purpose |
|---|---|---|
| Sequencing reads | [NCBI SRA SRR1770413](https://www.ncbi.nlm.nih.gov/sra/?term=SRR1770413) | Sample reads used in the documented analysis |
| Reference genome | [NCBI Assembly GCF_000005845.2](https://www.ncbi.nlm.nih.gov/datasets/genome/GCF_000005845.2/) | *E. coli* K-12 MG1655 reference |
| Reference chromosome | `NC_000913.3` | Coordinate system used for reported variants |
| Annotation | NCBI RefSeq GFF3 for `GCF_000005845.2` | Gene/CDS coordinates and annotations |

See [`data/README.md`](data/README.md) for download and placement instructions.

The project notes identify the read set as **single-end** (`0 paired in sequencing` in the recorded `samtools flagstat` interpretation). The documented workflow also refers to a trimmed file named `SRR1770413_clean_v6_trimmed.fastq.gz`, but the supplied materials do not fully specify the trimming tool, version, parameters, or exact command. Therefore, the default pipeline accepts one single-end FASTQ file and does not silently insert an undocumented trimming step.

## Software

The workflow uses:

- FastQC
- BWA
- SAMtools
- GATK 4
- BCFtools / HTSlib (`bgzip`, `tabix`)
- Python 3 (standard library for the included utilities)

An example Conda environment is provided in [`environment.yml`](environment.yml). Exact software versions used in the original server run were not completely recorded, so the environment file is a practical starting point rather than a claim of bit-for-bit environment reproduction.

## Quick start

### 1. Create the environment

```bash
conda env create -f environment.yml
conda activate ecoli-variation
```

### 2. Download inputs

Follow [`data/README.md`](data/README.md). Place the files as follows:

```text
data/
├── reads/
│   └── SRR1770413.fastq.gz
└── reference/
    ├── GCF_000005845.2_ASM584v2_genomic.fna
    └── GCF_000005845.2_ASM584v2_genomic.gff
```

### 3. Configure the run

```bash
cp config/project.env.example config/project.env
```

Edit `config/project.env` if your input filenames or resource allocation differ. The example is configured for a single-end FASTQ.

### 4. Run the workflow

From the repository root:

```bash
bash scripts/run_pipeline.sh config/project.env
```

The workflow writes intermediate and final files under `results/` (ignored by Git by default).

### 5. Review selected variants

Export a compact SNP table from the PASS SNP VCF:

```bash
bcftools query \
  -f '%CHROM\t%POS\t%REF\t%ALT\t%QUAL\t%FILTER\t%INFO/DP\t%INFO/MQ\t[%GT]\t[%AD]\t[%DP]\n' \
  results/variants/sample.snps.vcf.gz \
  > results/tables/snps_for_summary.tsv
```

Then summarize allele depths:

```bash
python scripts/summarize_variant_table.py \
  results/tables/snps_for_summary.tsv \
  --output results/tables/snp_summary
```

For the documented `frmA` candidate, use the coordinate and annotation details in [`docs/RESULTS.md`](docs/RESULTS.md). The codon utility requires the matching reference FASTA.

## Documented findings

The supplied project records report the following observations:

1. Mapping rate was approximately **71%**. The notes state that trimming improved mapping rate by only about **0.25%**; the exact comparison files and calculation are not included in the materials.
2. Most genome regions in the recorded coverage plot were described as having approximately **45–65×** depth. The exact genome-wide breadth-at-depth metrics are not provided.
3. The analysis notes report **236 SNPs** after the documented `QUAL`, `DP`, and `MQ` filtering workflow. This count should be rechecked by rerunning the workflow because the original command history contains path and expression inconsistencies.
4. A candidate variant at `NC_000913.3:378700 A>C` was reported in the `frmA` coding region. The VCF record had `QUAL=1481.06`, `FILTER=PASS`, `AD=0,43`, and `DP=43`; the notes report 53 supporting reads in a filtered `samtools mpileup` review.
5. A second candidate at `NC_000913.3:1429732 G>A` in `stfR` was reported with `AD=35,30`, `DP=65`, and an ALT fraction of approximately `0.462`. Its biological effect was not established in the supplied records.

Detailed evidence and limitations are in [`docs/RESULTS.md`](docs/RESULTS.md).

## Important interpretation notes

- *E. coli* is haploid. The supplied notes explicitly caution that the historical GATK run was not repeated with `--sample-ploidy 1`; therefore, historical genotype (`GT`) fields should not be treated as definitive haploid genotype calls. Allele-depth evidence (`AD`) and read-level review are reported separately.
- A `PASS` filter indicates that a variant passed the chosen technical thresholds; it does not prove that the variant has a phenotypic effect.
- The `frmA` change was interpreted in the notes as a missense substitution, **p.V291G**. The suggested effect on protein flexibility, stability, or enzyme activity is a hypothesis and was not experimentally tested in this project.
- The `stfR` candidate has mixed REF/ALT read support. It should not be described as a fixed mutation or as a confirmed functional change.
- This is a single-sample comparison against a reference genome, not a population-genomics study and not a multi-sample joint-calling analysis.

## Repository structure

```text
.
├── config/
│   └── project.env.example
├── data/
│   └── README.md
├── docs/
│   ├── RESULTS.md
│   ├── WORKFLOW_NOTES.md
│   └── SECURITY.md
├── results/
│   └── tables/
│       └── documented_candidate_variants.tsv
├── scripts/
│   ├── 01_qc/
│   ├── 02_alignment/
│   ├── 03_variant_calling/
│   ├── 04_variant_filtering/
│   ├── 05_annotation/
│   ├── run_pipeline.sh
│   └── summarize_variant_table.py
├── .gitignore
├── environment.yml
└── README.md
```

## Citation and acknowledgement

Please cite the NCBI SRA record and the NCBI assembly used for any reuse of the analysis. The workflow is based on a collaborative project in which the analysis stages were carried out and discussed collectively. This repository focuses on the scientific workflow and its documented outputs rather than individual task allocation.

## License

No open-source license has been assigned yet. Unless a license is added, the repository is publicly viewable but reuse and redistribution of its code are not automatically granted. Confirm that all contributors agree before adding a license.
