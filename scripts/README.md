# Scripts

- `run_pipeline.sh`: cleaned single-end workflow template from FastQC through GATK variant calling and BCFtools filtering.
- `summarize_variant_table.py`: summarizes allele-depth and quality columns exported from a VCF using `bcftools query`.
- `05_annotation/annotate_snp_effect.py`: translates a single SNV in a supplied single-segment CDS and validates the reference allele.

The pipeline has not yet been run end-to-end in a clean environment. See `docs/WORKFLOW_NOTES.md` before use.
