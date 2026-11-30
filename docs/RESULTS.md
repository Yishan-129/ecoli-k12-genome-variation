# Documented results and candidate variants

The values in this document are transcribed from the supplied workflow records. They have not been regenerated from raw FASTQ using the cleaned scripts in this repository.

## Mapping and coverage observations

| Metric | Recorded observation | Qualification |
|---|---:|---|
| Mapping rate | Approximately 71% | Reported in the workflow interpretation notes |
| Mapping-rate change after trimming | Approximately 0.25% | Exact input reports and calculation are not included |
| Coverage over most plotted regions | Approximately 45–65× | Descriptive observation from the recorded coverage plot; not a whole-genome breadth metric |
| Paired reads | 0 paired in sequencing | Notes interpret the dataset as single-end |

The notes suggest that single-end sequencing, repetitive/low-complexity regions, and possible non-reference sequence content may contribute to unmapped reads. These are plausible explanations, not individually established causes.

## Reported filtered SNP set

The project notes report **236 SNPs** after filtering on:

- `QUAL >= 30`
- `INFO/DP >= 10`
- `INFO/MQ >= 40`

This count must be rechecked after rerunning the corrected pipeline because the historical command record contains inconsistent paths and at least one malformed command line.

## Case study 1: `frmA` candidate

| Field | Recorded value |
|---|---|
| Chromosome | `NC_000913.3` |
| Position | `378700` |
| REF → ALT | `A → C` |
| QUAL | `1481.06` |
| FILTER | `PASS` |
| Historical GT | `1/1` (do not treat as a definitive haploid call) |
| AD | `0,43` |
| DP | `43` |
| ALT fraction from AD | `1.000` |
| `samtools mpileup` | 53 reads reported to support ALT after `-Q 20 -q 20` |
| Gene | `frmA` (`b0356`) |
| CDS coordinates | `378462–379571`, negative strand |
| Product annotation | S-(hydroxymethyl)glutathione dehydrogenase |
| Reported coding change | `GTT → GGT` |
| Reported protein change | `p.V291G` (missense) |

The workflow records describe the candidate as lying within the `frmA` CDS and report consistent ALT support in the VCF allele depths and filtered mpileup output. The proposed impact on protein flexibility, stability, or enzyme activity remains a hypothesis. No functional assay was performed.

## Case study 2: `stfR` candidate

| Field | Recorded value |
|---|---|
| Chromosome | `NC_000913.3` |
| Position | `1429732` |
| REF → ALT | `G → A` |
| QUAL | `1146.64` |
| FILTER | `PASS` |
| Historical GT | `0|1` (not definitive for haploid bacteria) |
| AD | `35,30` |
| DP | `65` |
| ALT fraction from AD | `0.461538` |
| `samtools mpileup` depth | 67 |
| Gene | `stfR` (`b1372`) |
| CDS coordinates | `1429049–1432411`, positive strand |
| Product annotation | Putative prophage side tail fiber protein StfR |

The mixed REF/ALT read support means this site should be treated as a candidate requiring further investigation. The supplied records do not establish a fixed mutation or a confirmed protein-level effect. Potential explanations such as within-sample mixture, mapping ambiguity, or technical artefact require additional evidence and should not be presented as conclusions.

## Interpretation boundary

The project demonstrates a workflow for prioritizing and inspecting candidate variants. It does not experimentally establish that either candidate changes bacterial phenotype, fitness, virulence, resistance, or enzyme activity.
