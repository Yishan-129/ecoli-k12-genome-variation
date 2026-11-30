#!/usr/bin/env python3
"""Translate one SNV in a single-segment CDS using reference FASTA coordinates.

Coordinates are 1-based, inclusive. The CDS interval and strand must be checked
against the matching reference annotation before interpreting the output.
"""
from __future__ import annotations
import argparse
from pathlib import Path

CODON_TABLE = {
    "TTT":"F","TTC":"F","TTA":"L","TTG":"L",
    "TCT":"S","TCC":"S","TCA":"S","TCG":"S",
    "TAT":"Y","TAC":"Y","TAA":"*","TAG":"*",
    "TGT":"C","TGC":"C","TGA":"*","TGG":"W",
    "CTT":"L","CTC":"L","CTA":"L","CTG":"L",
    "CCT":"P","CCC":"P","CCA":"P","CCG":"P",
    "CAT":"H","CAC":"H","CAA":"Q","CAG":"Q",
    "CGT":"R","CGC":"R","CGA":"R","CGG":"R",
    "ATT":"I","ATC":"I","ATA":"I","ATG":"M",
    "ACT":"T","ACC":"T","ACA":"T","ACG":"T",
    "AAT":"N","AAC":"N","AAA":"K","AAG":"K",
    "AGT":"S","AGC":"S","AGA":"R","AGG":"R",
    "GTT":"V","GTC":"V","GTA":"V","GTG":"V",
    "GCT":"A","GCC":"A","GCA":"A","GCG":"A",
    "GAT":"D","GAC":"D","GAA":"E","GAG":"E",
    "GGT":"G","GGC":"G","GGA":"G","GGG":"G",
}
COMP = str.maketrans("ACGTNacgtn", "TGCAN tgcan".replace(" ", ""))

def read_fasta(path: Path, contig: str) -> str:
    chunks, active, found = [], False, False
    with path.open(encoding="ascii") as handle:
        for line in handle:
            line = line.strip()
            if not line:
                continue
            if line.startswith(">"):
                active = line[1:].split()[0] == contig
                found = found or active
            elif active:
                chunks.append(line.upper())
    if not found:
        raise ValueError(f"Contig {contig!r} not found in {path}")
    return "".join(chunks)

def reverse_complement(seq: str) -> str:
    return seq.translate(COMP)[::-1]

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--fasta", required=True, type=Path)
    p.add_argument("--chrom", default="NC_000913.3")
    p.add_argument("--pos", type=int, default=378700)
    p.add_argument("--ref", default="A")
    p.add_argument("--alt", default="C")
    p.add_argument("--gene", default="frmA")
    p.add_argument("--cds-start", type=int, default=378462)
    p.add_argument("--cds-end", type=int, default=379571)
    p.add_argument("--strand", choices=["+", "-"], default="-")
    args = p.parse_args()

    if not (args.cds_start <= args.pos <= args.cds_end):
        raise ValueError("Variant position is outside the supplied CDS interval.")
    genome = read_fasta(args.fasta, args.chrom)
    if args.pos > len(genome):
        raise ValueError("Variant position exceeds contig length.")
    observed_ref = genome[args.pos - 1]
    if observed_ref != args.ref.upper():
        raise ValueError(
            f"Reference mismatch at {args.chrom}:{args.pos}: "
            f"FASTA has {observed_ref}, supplied REF is {args.ref.upper()}"
        )

    genomic_cds = genome[args.cds_start - 1:args.cds_end]
    coding_seq = genomic_cds if args.strand == "+" else reverse_complement(genomic_cds)
    cds_index0 = (
        args.pos - args.cds_start if args.strand == "+"
        else args.cds_end - args.pos
    )
    codon_index0 = (cds_index0 // 3) * 3
    codon_number = codon_index0 // 3 + 1
    ref_codon = coding_seq[codon_index0:codon_index0 + 3]
    if len(ref_codon) != 3 or "N" in ref_codon:
        raise ValueError("Could not obtain a complete reference codon.")
    coding_alt = args.alt.upper() if args.strand == "+" else args.alt.upper().translate(COMP)
    alt_codon_list = list(ref_codon)
    alt_codon_list[cds_index0 % 3] = coding_alt
    alt_codon = "".join(alt_codon_list)
    ref_aa, alt_aa = CODON_TABLE[ref_codon], CODON_TABLE[alt_codon]

    print(f"Gene: {args.gene}")
    print(f"Variant: {args.chrom}:{args.pos} {args.ref.upper()}>{args.alt.upper()}")
    print(f"CDS: {args.cds_start}-{args.cds_end} ({args.strand} strand)")
    print(f"CDS nucleotide index: {cds_index0 + 1}")
    print(f"Codon number: {codon_number}")
    print(f"Reference codon: {ref_codon} ({ref_aa})")
    print(f"Alternate codon: {alt_codon} ({alt_aa})")
    if ref_aa == alt_aa:
        effect = "synonymous"
    elif alt_aa == "*":
        effect = "stop_gained"
    else:
        effect = "missense"
    print(f"Predicted coding effect: {effect}")
    print("Note: this is a sequence-level prediction, not a functional assay.")

if __name__ == "__main__":
    main()
