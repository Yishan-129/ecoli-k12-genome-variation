#!/usr/bin/env bash
set -euo pipefail

CONFIG="${1:-config/project.env.example}"
if [[ ! -f "$CONFIG" ]]; then
  echo "Config file not found: $CONFIG" >&2
  exit 1
fi

# shellcheck disable=SC1090
source "$CONFIG"

: "${THREADS:=4}"
: "${SAMPLE:=SRR1770413}"
: "${READS:=data/reads/SRR1770413.fastq.gz}"
: "${REFERENCE:=data/reference/GCF_000005845.2_ASM584v2_genomic.fna}"
: "${OUTDIR:=results}"
: "${SAMPLE_PLOIDY:=1}"
: "${MIN_QUAL:=30}"
: "${MIN_INFO_DP:=10}"
: "${MIN_MQ:=40}"

for cmd in fastqc bwa samtools gatk bcftools bgzip tabix; do
  command -v "$cmd" >/dev/null 2>&1 || {
    echo "Required command not found: $cmd" >&2
    exit 1
  }
done

[[ -s "$READS" ]] || { echo "Reads file missing or empty: $READS" >&2; exit 1; }
[[ -s "$REFERENCE" ]] || { echo "Reference FASTA missing or empty: $REFERENCE" >&2; exit 1; }

mkdir -p "$OUTDIR"/{qc,bam,variants,stats,logs}

echo "[1/8] FastQC"
fastqc --threads "$THREADS" --outdir "$OUTDIR/qc" "$READS"

echo "[2/8] Reference indexes"
if [[ ! -s "${REFERENCE}.bwt" ]]; then
  bwa index "$REFERENCE"
fi
if [[ ! -s "${REFERENCE}.fai" ]]; then
  samtools faidx "$REFERENCE"
fi
REF_DICT="${REFERENCE%.*}.dict"
if [[ ! -s "$REF_DICT" ]]; then
  gatk CreateSequenceDictionary -R "$REFERENCE" -O "$REF_DICT"
fi

echo "[3/8] BWA-MEM alignment and coordinate sorting (single-end)"
RG="@RG\\tID:${SAMPLE}\\tPL:ILLUMINA\\tSM:${SAMPLE}"
bwa mem -t "$THREADS" -R "$RG" "$REFERENCE" "$READS" \
  2> "$OUTDIR/logs/${SAMPLE}.bwa.log" \
  | samtools sort -@ "$THREADS" -o "$OUTDIR/bam/${SAMPLE}.sorted.bam" -

echo "[4/8] Mark duplicates and index BAM"
gatk MarkDuplicates \
  -I "$OUTDIR/bam/${SAMPLE}.sorted.bam" \
  -O "$OUTDIR/bam/${SAMPLE}.markdup.bam" \
  -M "$OUTDIR/stats/${SAMPLE}.markdup_metrics.txt"
samtools index -@ "$THREADS" "$OUTDIR/bam/${SAMPLE}.markdup.bam"

echo "[5/8] Mapping and depth QC"
samtools flagstat "$OUTDIR/bam/${SAMPLE}.markdup.bam" \
  > "$OUTDIR/stats/${SAMPLE}.flagstat.txt"
# -aa includes zero-depth positions; this is preferable for genome-wide breadth summaries.
samtools depth -aa "$OUTDIR/bam/${SAMPLE}.markdup.bam" \
  > "$OUTDIR/stats/${SAMPLE}.depth.tsv"

echo "[6/8] GATK variant calling (haploid ploidy)"
gatk HaplotypeCaller \
  -R "$REFERENCE" \
  -I "$OUTDIR/bam/${SAMPLE}.markdup.bam" \
  --sample-ploidy "$SAMPLE_PLOIDY" \
  --emit-ref-confidence GVCF \
  -O "$OUTDIR/variants/${SAMPLE}.g.vcf"

gatk GenotypeGVCFs \
  -R "$REFERENCE" \
  -V "$OUTDIR/variants/${SAMPLE}.g.vcf" \
  --sample-ploidy "$SAMPLE_PLOIDY" \
  -O "$OUTDIR/variants/${SAMPLE}.vcf"

echo "[7/8] Compress and index VCF"
bgzip -f "$OUTDIR/variants/${SAMPLE}.vcf"
tabix -p vcf "$OUTDIR/variants/${SAMPLE}.vcf.gz"

echo "[8/8] Filter and split SNPs / INDELs"
FILTERED="$OUTDIR/variants/${SAMPLE}.filtered.vcf.gz"
PASS="$OUTDIR/variants/${SAMPLE}.pass.vcf.gz"

# BCFtools filter expressions use INFO tag names (e.g. QUAL), not query-format tokens such as %QUAL.
bcftools filter -O z \
  -s LowQual \
  -e "QUAL<${MIN_QUAL} || INFO/DP<${MIN_INFO_DP} || INFO/MQ<${MIN_MQ}" \
  -o "$FILTERED" "$OUTDIR/variants/${SAMPLE}.vcf.gz"
tabix -f -p vcf "$FILTERED"

bcftools view -O z -f PASS \
  -o "$PASS" "$FILTERED"
tabix -f -p vcf "$PASS"

bcftools view -v snps -O z \
  -o "$OUTDIR/variants/${SAMPLE}.snps.vcf.gz" "$PASS"
bcftools view -v indels -O z \
  -o "$OUTDIR/variants/${SAMPLE}.indels.vcf.gz" "$PASS"
tabix -f -p vcf "$OUTDIR/variants/${SAMPLE}.snps.vcf.gz"
tabix -f -p vcf "$OUTDIR/variants/${SAMPLE}.indels.vcf.gz"

bcftools stats "$OUTDIR/variants/${SAMPLE}.vcf.gz" \
  > "$OUTDIR/stats/${SAMPLE}.raw_vcf.stats"
bcftools stats "$PASS" \
  > "$OUTDIR/stats/${SAMPLE}.pass_vcf.stats"

echo "Pipeline completed. Outputs are under: $OUTDIR"
echo "Review logs and statistics before interpreting candidate variants."
