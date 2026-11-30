# Variant annotation utilities

`annotate_snp_effect.py` translates a single SNV within a user-specified, single-segment CDS. It validates the REF allele against the supplied FASTA and handles positive- and negative-strand coordinates.

Example for the documented `frmA` candidate:

```bash
python scripts/05_annotation/annotate_snp_effect.py \
  --fasta data/reference/GCF_000005845.2_ASM584v2_genomic.fna \
  --chrom NC_000913.3 \
  --pos 378700 --ref A --alt C \
  --gene frmA --cds-start 378462 --cds-end 379571 --strand -
```

The CDS interval, strand, and variant coordinates must be checked against the exact reference annotation used in the analysis. This helper does not parse GFF3 automatically, does not handle split CDS features, and does not establish functional consequences.
