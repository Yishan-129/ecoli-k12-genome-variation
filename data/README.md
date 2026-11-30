# Input data

Large sequencing and reference files are deliberately excluded from Git.

## 1. Sequencing reads: SRR1770413

The workflow records identify the sample as `SRR1770413` and interpret its alignment statistics as single-end (`0 paired in sequencing`).

Install the NCBI SRA Toolkit, then download and convert the run:

```bash
prefetch SRR1770413
fasterq-dump SRR1770413 --threads 4 --outdir data/reads
gzip data/reads/SRR1770413.fastq
```

Expected file:

```text
data/reads/SRR1770413.fastq.gz
```

The original analysis notes also refer to a trimmed file named `SRR1770413_clean_v6_trimmed.fastq.gz`. However, the supplied records do not fully identify the trimming software, version, parameters, or exact command. If you use a trimmed file, document its provenance and update `READS` in `config/project.env`.

## 2. Reference genome and annotation

Reference assembly: `GCF_000005845.2` (*E. coli* K-12 MG1655).

Download the genome FASTA and GFF3 from the NCBI assembly FTP directory:

```bash
mkdir -p data/reference
cd data/reference

BASE="https://ftp.ncbi.nlm.nih.gov/genomes/all/GCF/000/005/845/GCF_000005845.2_ASM584v2"

wget "${BASE}/GCF_000005845.2_ASM584v2_genomic.fna.gz"
wget "${BASE}/GCF_000005845.2_ASM584v2_genomic.gff.gz"

gunzip GCF_000005845.2_ASM584v2_genomic.fna.gz
gunzip GCF_000005845.2_ASM584v2_genomic.gff.gz
cd ../..
```

Expected files:

```text
data/reference/GCF_000005845.2_ASM584v2_genomic.fna
data/reference/GCF_000005845.2_ASM584v2_genomic.gff
```

The main chromosome used in the documented variant coordinates is `NC_000913.3`.

## Data handling

Do not commit FASTQ, FASTA, GFF, BAM, VCF, or their indexes to the public repository. The root `.gitignore` excludes these file types and the contents of the input folders.
