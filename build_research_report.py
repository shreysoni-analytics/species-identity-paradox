"""Build the publication manuscript from archived audit results and figures."""

import argparse
import json
from pathlib import Path

from reportlab.graphics.shapes import Drawing, Line, Polygon, Rect, String
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import Image, PageBreak, Paragraph, Preformatted, SimpleDocTemplate, Spacer, Table, TableStyle

ROOT = Path(__file__).resolve().parent
TITLE = ("The Species Identity Paradox: Metadata-Driven Specimen Selection and Geographic "
         "Generalization in Ancient Mammoth Mitochondrial Genomics")
AUTHOR = "Shrey Kalpen Soni"
INK = colors.HexColor("#182A3A")
MUTED = colors.HexColor("#3D566A")
TEAL = colors.HexColor("#14655D")
LINE = colors.HexColor("#D2DDE4")
PALE = colors.HexColor("#EEF5F4")
WIDTH = 492

REFERENCES = [
    ("Díez-del-Molino D, et al. 2023. Genomics of adaptive evolution in the woolly mammoth. Current Biology 33:1753-1764.e4.", "https://doi.org/10.1016/j.cub.2023.03.084"),
    ("van der Valk T, et al. 2022. Evolutionary consequences of genomic deletions and insertions in the woolly mammoth genome. iScience 25:104826.", "https://doi.org/10.1016/j.isci.2022.104826"),
    ("Dehasque M, et al. 2024. Temporal dynamics of woolly mammoth genome erosion prior to extinction. Cell 187:3531-3540.e13.", "https://doi.org/10.1016/j.cell.2024.05.033"),
    ("van der Valk T, et al. 2021. Million-year-old DNA sheds light on the genomic history of mammoths. Nature 591:265-269.", "https://doi.org/10.1038/s41586-021-03224-9"),
    ("Centre for Palaeogenetics. Data and scripts. Host of the 2021 mitochondrial alignment and the 2023 mammoth-derived genotype export.", "https://palaeogenetics.com/data-and-scripts/"),
    ("Chacón-Duque JC, Thomas Thorpe JA, et al. 2025. A million years of mammoth mitogenome evolution. Molecular Biology and Evolution 42:msaf065. Supplementary tables S1-S3.", "https://doi.org/10.1093/molbev/msaf065"),
    ("Chang D, et al. 2017. The evolutionary and phylogeographic history of woolly mammoths: a comprehensive mitogenomic analysis. Scientific Reports 7:44585.", "https://doi.org/10.1038/srep44585"),
    ("Enk J, et al. 2016. Mammuthus population dynamics in Late Pleistocene North America: divergence, phylogeography, and introgression. Frontiers in Ecology and Evolution 4:42.", "https://doi.org/10.3389/fevo.2016.00042"),
    ("Pečnerová P, et al. 2017. Mitogenome evolution in the last surviving woolly mammoth population reveals neutral and functional consequences of small population size. Evolution Letters 1:292-303.", "https://doi.org/10.1002/evl3.33"),
    ("National Center for Biotechnology Information. Mammuthus primigenius mitochondrial reference sequence NC_007596.2. Reference annotation for the control-region mask.", "https://www.ncbi.nlm.nih.gov/nuccore/NC_007596.2"),
    ("Bergsten J, et al. 2012. The effect of geographical scale of sampling on DNA barcoding. Systematic Biology 61:851-869.", "https://doi.org/10.1093/sysbio/sys037"),
    ("Städler T, et al. 2009. The impact of sampling schemes on the site frequency spectrum in nonequilibrium subdivided populations. Genetics 182:205-216.", "https://doi.org/10.1534/genetics.108.094904"),
    ("Gonzalez TF. 1985. Clustering to minimize the maximum intercluster distance. Theoretical Computer Science 38:293-306.", "https://doi.org/10.1016/0304-3975(85)90224-5"),
    ("Mourier T, et al. 2012. Statistical guidelines for detecting past population shifts using ancient DNA. Molecular Biology and Evolution 29:2241-2251.", "https://doi.org/10.1093/molbev/mss094"),
]


def font_setup(font_dir):
    for name, filename in (("Text", "DejaVuSerif.ttf"), ("TextBold", "DejaVuSerif-Bold.ttf"),
                           ("TextItalic", "DejaVuSerif-Italic.ttf"), ("Sans", "DejaVuSans.ttf"),
                           ("SansBold", "DejaVuSans-Bold.ttf"), ("Mono", "DejaVuSansMono.ttf")):
        pdfmetrics.registerFont(TTFont(name, str(font_dir / filename)))
    pdfmetrics.registerFontFamily("Text", normal="Text", bold="TextBold", italic="TextItalic", boldItalic="TextBold")
    pdfmetrics.registerFontFamily("Sans", normal="Sans", bold="SansBold", italic="Sans", boldItalic="SansBold")


def paragraph_styles():
    body = ParagraphStyle("body", fontName="Text", fontSize=10, leading=15, textColor=INK, spaceAfter=9)
    return {
        "body": body,
        "title": ParagraphStyle("title", parent=body, fontName="SansBold", fontSize=27, leading=33, spaceAfter=12),
        "byline": ParagraphStyle("byline", parent=body, fontName="Sans", fontSize=11, leading=15, spaceAfter=10),
        "head": ParagraphStyle("head", parent=body, fontName="SansBold", fontSize=15, leading=20,
                               spaceBefore=9, spaceAfter=8, keepWithNext=True),
        "eyebrow": ParagraphStyle("eyebrow", parent=body, fontName="SansBold", fontSize=8, leading=11,
                                  textColor=TEAL, spaceAfter=13),
        "caption": ParagraphStyle("caption", parent=body, fontName="Sans", fontSize=8.2, leading=11,
                                   textColor=MUTED, spaceBefore=4, spaceAfter=10),
        "cell": ParagraphStyle("cell", fontName="Sans", fontSize=8.1, leading=11, textColor=INK),
        "header_cell": ParagraphStyle("header_cell", fontName="SansBold", fontSize=8.1, leading=11, textColor=colors.white),
        "equation": ParagraphStyle("equation", parent=body, fontName="Sans", fontSize=9.2, leading=15,
                                    textColor=TEAL, alignment=TA_CENTER, spaceAfter=9, spaceBefore=3),
        "code": ParagraphStyle("code", fontName="Mono", fontSize=8.1, leading=12, textColor=INK, spaceAfter=10),
        "ref": ParagraphStyle("ref", parent=body, fontSize=9.2, leading=12.7, spaceAfter=8),
    }


def pipeline():
    drawing = Drawing(WIDTH, 88)
    captions = [("Archival alignment", "187 sequence records"), ("Identity and QC", "185 units after deduplication"),
                ("Frozen panels", "38 discovery / 11 withheld"), ("Discovery-only core", "13,299 callable columns")]
    for i, (title, subtitle) in enumerate(captions):
        x = i * 124
        drawing.add(Rect(x, 25, 115, 49, rx=5, ry=5, fillColor=PALE, strokeColor=LINE))
        drawing.add(String(x + 57.5, 54, title, fontName="SansBold", fontSize=8.2, fillColor=INK, textAnchor="middle"))
        drawing.add(String(x + 57.5, 39, subtitle, fontName="Sans", fontSize=6.8, fillColor=MUTED, textAnchor="middle"))
        if i < 3:
            drawing.add(Line(x + 115, 49, x + 123, 49, strokeColor=TEAL))
            drawing.add(Polygon([x+119, 46, x+124, 49, x+119, 52], fillColor=TEAL, strokeColor=None))
    drawing.add(String(0, 8, "Holdout sequences enter only scoring after eligibility, masks and selection rules are frozen.",
                       fontName="Sans", fontSize=8, fillColor=MUTED))
    return drawing


def draw_report(output, font_dir):
    font_setup(font_dir)
    styles = paragraph_styles()
    audit = json.loads((ROOT / "INDEPENDENT_AUDIT.json").read_text(encoding="utf-8"))
    m5 = audit["per_size"]["5"]["metadata_maximin"]
    paired = audit["paired_maximin_random"]["5"]
    cross = audit["two_maximin_versus_five_random"]
    story = []

    def p(text, style="body"):
        story.append(Paragraph(text, styles[style]))

    def section(number, title):
        p(f"{number:02d}  {title}", "head")

    def page(label):
        story.append(PageBreak())
        p(label.upper(), "eyebrow")

    def chart(name, alt, width=WIDTH):
        chart_file = ROOT / "figures" / name
        pixel_width, pixel_height = ImageReader(str(chart_file)).getSize()
        image = Image(str(chart_file), width=width, height=width * pixel_height / pixel_width)
        image.hAlign = "CENTER"
        story.append(image)
        p(alt, "caption")

    def table(headers, rows, widths):
        data = [[Paragraph(str(cell), styles["header_cell"]) for cell in headers]]
        data += [[Paragraph(str(cell), styles["cell"]) for cell in row] for row in rows]
        result = Table(data, colWidths=widths, repeatRows=1, hAlign="LEFT")
        result.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), INK), ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, PALE]),
            ("VALIGN", (0, 0), (-1, -1), "TOP"), ("TOPPADDING", (0, 0), (-1, -1), 5),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 5), ("LINEBELOW", (0, -1), (-1, -1), .5, LINE),
        ]))
        story.extend([result, Spacer(1, 8)])

    p("INDEPENDENT COMPUTATIONAL RESEARCH  /  DECEMBER 2026", "eyebrow")
    p(TITLE, "title")
    p(AUTHOR, "byline")
    section(1, "Abstract")
    p(f"Archival ancient DNA is unevenly distributed across geography, time and preservation conditions. We tested whether a metadata-only space-time maximin rule improved mitochondrial representation at an equal specimen count. Four frozen strategies selected from 38 Eurasian woolly mammoths and were tested on 11 geographically withheld North American specimens over a 13,299-position discovery-defined callable core. At the primary size of five, metadata maximin averaged <b>{m5['mean']:.3f}</b> nearest mismatches per 1,000 callable positions versus <b>{audit['per_size']['5']['random']['mean']:.3f}</b> for uniform random sampling, a <b>{-m5['percent_vs_comparator']:.2f}%</b> reduction. Maximin was closer for {paired['wins']} of 11 targets. <b>SEP66, one Yukon specimen, accounted for {audit['n5_sep66_share_percent']:.1f}% of the net paired advantage.</b> Omitting Yukon left a reduction of {-paired['omission']['Yukon']:.3f} per 1,000. The two discovery-only locality pilots favored random at n = 5. Exact matches were absent among six fully callable targets even with the full discovery pool. The results support a panel-specific mitochondrial comparison; independent population replication remains unresolved.")
    section(2, "Executive summary")
    p(f"Maximin had the lowest mean mismatch at sizes 2, 3 and 5. The two-specimen maximin mean was {cross['maximin']:.3f} compared with {cross['random_expected']:.3f} for the five-specimen random expectation. Of 999 five-specimen random draws, 237 scored lower than that two-specimen set. This is a retrospective representation comparison with a fixed holdout and provides no empirical sequencing cost estimate.")
    p("The nuclear false-fixation experiment remains <b>NO-GO</b>. The released mammoth-derived VCF was outcome-selected. The mitochondrial study measures transfer of sequence resemblance across one archived maternal panel. It does not estimate nuclear fixation or genome reconstruction accuracy.")

    page("Scientific context")
    section(3, "Real-world scientific motivation")
    p("A practical specimen roster is limited by collection access, destructive sampling constraints and DNA preservation. For an extinct animal, successful archival sequencing also depends on depositional context, locality and age. A lineage that is absent from a convenient sample can look rare or absent even when it survives elsewhere. Mammoth genome and mitogenome studies demonstrate substantial geographic and temporal structure, as well as nuclear-mitochondrial discordance in admixed lineages [1,3,4,6,7]. A panel therefore needs an explicit target and a reproducible description of what it represents.")
    p("We isolate a tractable decision: given an already usable set of Eurasian mitogenomes, compare equal-size specimen selection rules using only metadata available at selection and then score empirical sequence resemblance in a geographically disjoint North American panel. Archive eligibility is an observed filter. Laboratory failure rates and causal effects of choosing a specimen before sequencing are outside the design.")
    section(4, "Relationship to data science and artificial intelligence")
    p("The experiment is an instance of subset selection and out-of-distribution evaluation. Space-time distance is an available feature proxy; the loss is held-out genetic mismatch. A deterministic maximin traversal spreads the selected points in feature space, analogous to coverage-based acquisition rules in data science. No model is fitted to the holdout, and the procedure does not infer new sequences or molecular function. Evaluation separates feature availability, candidate selection, biological scoring, and uncertainty from repeated random draws.")
    section(5, "Literature review and differentiated contribution")
    p("Bergsten et al. [11] provide an empirical mitochondrial precedent for geographical versus random sampling, using COI in European beetles. In one widely sampled species their geography-maximizing rule reached 95% recovery of sampled variation with 70 individuals, compared with 250 at the random median. Städler et al. [12] compared local, scattered and pooled designs under simulated population structure. Mourier et al. [14] studied sampling and bottleneck-detection power in ancient DNA. Gonzalez [13] provides the algorithmic precedent for farthest-first traversal. Van der Valk et al. [2] enumerated all nonempty subsets of five mammoths and extrapolated fixed-indel discovery counts. That study did not compare the four frozen rules against one common external panel.")
    p("The contribution here is the combination of observed mammoth mitochondrial sequence outcomes, multiple equal-size space-time sampling rules, and one common geographically disjoint holdout. The scope is narrower than a new estimator or universally superior selection rule. [11-14]")

    page("Data provenance and decision gates")
    section(6, "Original nuclear research proposal and documented NO-GO")
    p("The original question asked whether alternative mammoth specimen rosters produce different false-fixation rates for nuclear variants at equal sample sizes. It requires an outcome-independent callable universe with segregating and invariant loci, a defined outgroup panel, harmonized genotype uncertainty, and independent validation. The 2023 article reports 58,913,457 reference-relative variants, of which 21,249,732 were mammoth-derived and 1,176,471 met the publication’s fixed-derived screen [1]. The public CPG file is already restricted to candidate mammoth-derived sites [5]. This removes the denominator needed to assess the original discovery question.")
    table(["Nuclear count", "Records", "Meaning"], [
        ("CPG VCF rows", "1,270,884", "Released candidate panel after archive-level filtering"),
        ("Published result [1]", "1,176,471", "Fixed-derived variants under publication filtering"),
        ("Literal screen on released GT fields", "1,054,439", "Published cohort and call thresholds applied to the delivered records"),
        ("Published minus literal", "122,032", "Unresolved difference in counts; no proven record-level crosswalk"),
    ], [164, 75, 253])
    p("The discrepancy audit found 216,445 candidate rows excluded by the literal screen. A simple coordinate deduplication or a reread of the PL likelihood fields did not account for the difference. A different filtering stage, read-depth-based recoding, or coordinate/export provenance could contribute. This remains an unresolved reproducibility issue; it does not establish an error in the publication. Obtaining the final site list, coordinate mapping, correction procedure and pre-fixation calls is necessary before revisiting this question.")
    section(7, "Dataset provenance and ascertainment limitations")
    p("No inspected public nuclear dataset supplied a multi-region, pre-fixation matrix with recoverable callable invariant sites. The 2024 study describes a complete-case nuclear SNP set but the checked release provides sequencing reads and separately archived simulation scripts [3]. The 2023 and 2024 ENA inventories together list approximately 4.72 TB of compressed FASTQ for those archive projects alone. These are inventory bytes and omit some historical inputs, not observed transfer or analysis costs. See DATA_AUDIT.md and SOURCE_MANIFEST.md for endpoints, access checks and hashes.")
    p("For the final experiment we used the 2021 CPG mitochondrial alignment [4,5] and reconciled accessions and dates using 2025 Table S2 and earlier sources [6-10]. This archival alignment contains mixed taxa, incomplete calls and uneven spatiotemporal sampling. Its callable mask includes invariant as well as variable positions, unlike a variant-only panel. The proposed inference still conditions on successful sequencing, taxonomic eligibility and available dating metadata.")

    page("Specimen preparation and holdout isolation")
    section(8, "Mitochondrial dataset preparation")
    p("The archive has 187 FASTA entries of 17,151 aligned positions. There were 65 distinct versionless accessions in accession-bearing FASTA headers, but two specimen units appeared under different representations. The specimen crosswalk resolved duplicate records for 10643 and Oimyakon. Removing those duplicates left 185 provisional units. The source table and GenBank taxonomy were reconciled without assigning a taxon from mitochondrial clustering alone [4-9].")
    story.append(pipeline())
    p("The final frame required an unqualified woolly assignment, at least 90% A/C/G/T in the full alignment, and a finite IntCal20 date in [12,000, 50,000) calibrated years before present. Metadata and accession aliases were checked against the source table. Space-time selection requires an observed locality coordinate and calendar age. Missing dates, proxy genetic dates and ambiguous taxonomy were excluded rather than imputed. The coordinate system and approved mask were stored in FROZEN_PANEL.json.")
    table(["Frame", "Specimens", "12-20 / 20-35 / 35-50 ka"], [
        ("Eurasian discovery", "38", "7 / 19 / 12"), ("North American holdout", "11", "4 / 4 / 3"),
        ("Known distinct North American locality blocks", "5", "Alaska, Big Bone Lick, Illinois, New York, Yukon"),
    ], [193, 71, 228])
    p("The D-loop exclusion is anchored to RefSeq NC_007596.2 [10]. The 15,421-site reference mask includes eligible unambiguous reference-coordinate positions outside the control region. The discovery core requires A/C/G/T in every Eurasian discovery sequence and contains 13,299 positions. Data in the North American validation records did not influence mask building, candidate ranking, or thresholds. Within pilot folds, training data alone defined each fold’s mask and scaling.")
    p("A sample can be geographically held out even when its lineage is related to discovery lineages. The term ‘independent holdout’ here means disjoint specimens and a distinct geographic target in the frozen partition. It does not imply independent evolutionary histories or a random sample of a panmictic population.")

    page("Mathematical methods")
    section(9, "Mathematical formulation of the selection algorithms")
    p("Let D be the discovery set with N = 38, and let S ⊂ D contain n specimens. Write t<sub>i</sub> for calibrated age, φ<sub>i</sub> for latitude and λ<sub>i</sub> for longitude in radians. The mean Earth radius is R = 6,371.0088 km. The shortest signed longitude difference is wrapped to [−π, π].")
    p("h(i,j) = sin²((φ<sub>j</sub> − φ<sub>i</sub>)/2) + cos(φ<sub>i</sub>) cos(φ<sub>j</sub>) sin²(Δλ/2)", "equation")
    p("g(i,j) = 2R arcsin(√clamp(h(i,j), 0, 1))", "equation")
    p("Define G as the maximum pairwise g over D, and T as max(t) − min(t) in D. The metadata metric is d(i,j) = 0.5 g(i,j)/G + 0.5 |t<sub>i</sub> − t<sub>j</sub>|/T. A zero-spread dimension contributes zero. Distances are learned from discovery metadata only.")
    table(["Rule", "Selection law or objective"], [
        ("Uniform random", "P(S) = 1 / C(N,n) for every size-n subset. Draw without replacement within S."),
        ("Geographic concentration", "Choose one of the three Russian longitude strata with probability 1/3, then draw uniformly among its size-n subsets. Stratum boundaries are 120° and 150° E."),
        ("Chronological concentration", "Choose one of the three age strata with probability 1/3, then draw uniformly among its size-n subsets. Boundaries are 12, 20, 35 and 50 ka cal BP."),
        ("Metadata-only maximin", "Start with the discovery medoid, minimizing Σj d(i,j). At each step add the candidate maximizing its minimum d to the current S [11,13]."),
    ], [152, 340])
    p("Within a concentrated arm, for subset S in stratum j, its unconditional weight is (1/3) / C(N<sub>j</sub>, n) under enumeration. Under Monte Carlo its weight is (1/3) × multiplicity / draw count in that stratum. Uniform random uses the same accounting with one stratum and mass 1. The code exhaustively enumerates any subset space that fits the allocation. The full-discovery reference uses S = D once.")
    story.append(Preformatted("MAXIMIN(D, n)\n  S = { argmin i in D: sum(d(i,j) for j in D) }\n  while size(S) < n:\n      add argmax i in D minus S: min(d(i,j) for j in S)\n  return S", styles["code"]))
    p("All ties use the lexicographically smallest specimen ID after rounding comparisons to 12 decimal places. Maximin is deterministic at the frozen medoid. The design verifies feasibility in all concentration strata, so sizes 2, 3 and 5 pass; sizes 8, 10 and 15 would exclude at least one stratum.")

    page("Frozen estimands and scoring")
    section(10, "Frozen experimental protocol")
    p("The primary size was five, with supporting results at two and three. Every strategy used the same final holdout and core mask. The final draw budget was 999 per stochastic strategy and size, split as 333 per concentration stratum. Seed 20261204 was transformed with SHA-256-derived stage, size, strategy and stratum labels. Repeated sampled subsets were scored once with their multiplicities. Enumeration, deterministic sets and genuinely different alternate starts were kept separate.")
    p("For holdout sequence h, let C<sub>h</sub> be the positions where h is A/C/G/T within the discovery core. Each selected candidate is evaluated at the same C<sub>h</sub>, so candidate-specific missingness cannot change the denominator. In the observed design, |C<sub>h</sub>| must be at least 12,000 for the primary score.")
    p("L(h,S) = 1000 × min<sub>i∈S</sub> Σ<sub>p∈Cₕ</sub> 1[x<sub>hp</sub> ≠ x<sub>ip</sub>] / |C<sub>h</sub>|", "equation")
    p("For one selected subset, its primary response is the arithmetic mean of L across eligible holdout specimens. The strategy response is the expected value of that mean under the weighted subset distribution, or the sole value for deterministic maximin. Relative changes versus random use the unrounded random mean at the same n as the denominator.")
    table(["Endpoint", "Operational definition"], [
        ("Median and worst nearest", "Within each draw, take the median and maximum of holdout L. Then average each statistic over draws using the strategy weights."),
        ("Exact identity and valid coverage", "An exact-eligible record has a complete core. Compare its entire core string with the selected records. Report exact matches among eligible records and distinct complete haplotypes, alongside target eligibility."),
        ("Within-discovery coverage", "Mean nearest distance over the complete discovery pool; selected specimens contribute zero as their own nearest neighbors."),
        ("Sensitivity", "Repeat scoring using a 12,635-site overlap floor or treat unknown target bases as mismatches on the full core. Report predefined alternate maximin starts and weights separately."),
    ], [156, 336])
    p("Monte Carlo spread is variation over legitimate selections. Monte Carlo standard error describes numeric error in the estimated mean over a simulated subset distribution. Neither supplies a biological standard error. Paired contrasts are calculated for the same validation specimen and regrouped by prespecified Alaska, Big Bone Lick, Illinois, New York and Yukon blocks. Block omission is a descriptive sensitivity analysis. Nucleotide positions and repeated draws do not supply independent biological replicates.")

    page("Discovery-only validation")
    section(11, "Internal validation results")
    p("Two disjoint sets of Eurasian specimens were withheld while the North American sequence outcomes remained sealed. The Bykovsky fold used 29 training and nine validation specimens. The Pineyveem-Lyakhovsky fold used 32 and six. Their training rosters overlapped. At n = 5, maximin had better within-discovery coverage and worse holdout mean mismatch than all three comparators in both folds.")
    table(["Pilot fold, n = 5", "Random", "Geo.", "Chrono.", "Maximin", "Maximin minus random"], [
        (name, *(f"{audit['internal_pilot'][key]['5'][a]:.3f}" for a in
                 ("random", "geographic", "chronological", "metadata_maximin", "maximin_minus_random")))
        for name, key in (("Bykovsky", "bykovsky"), ("Pineyveem-Lyakhovsky", "pineyveem_lyakhovsky"))
    ], [132, 62, 62, 62, 63, 111])
    chart("06_pilot_vs_final_holdout.png", "Figure 6. Uniform-random differences per 1,000 callable sites. Both pilot contrasts are positive at the primary size of five; the final North American contrast is negative. The pilot evaluated locality transfer within Eurasia. The final target and training roster differ.")
    p("At n = 2 both pilot maximin contrasts against random were favorable, by 0.651 and 0.093 per 1,000. At n = 3 the same contrasts were +0.004 and +0.377. This size-dependent pilot pattern was preserved and did not alter the frozen design. Pilot performance is included as observed evidence of differing rankings across transferred specimen panels.")

    page("North American validation")
    section(12, "Geographically independent holdout results")
    rows = [(n, *(f"{audit['per_size'][str(n)][a]['mean']:.3f}" for a in
                  ("random", "geographic", "chronological", "metadata_maximin")),
             f"{audit['per_size'][str(n)]['metadata_maximin']['percent_vs_comparator']:.2f}%") for n in (2, 3, 5)]
    table(["n", "Random", "Geographic", "Chronological", "Metadata maximin", "Maximin Δ vs random"],
          rows, [36, 78, 86, 92, 99, 101])
    p("Mean nearest mismatches per 1,000 callable positions. Relative differences use the unrounded uniform-random mean at the same n.", "caption")
    chart("01_strategy_by_size.png", "Figure 1. Frozen strategy means at all three sample sizes. The horizontal line is the full-discovery benchmark; it has a larger selection budget.")
    p(f"At n = 5, the unrounded means were {m5['mean']:.15f} and {audit['per_size']['5']['random']['mean']:.15f} for maximin and random. The relative change was {m5['percent_vs_comparator']:.12f}%. Maximin also beat geographic and chronological concentration by 0.626 and 0.425 mismatches per 1,000, respectively. Its median and worst distances were 4.229 and 6.241, compared with 4.321 and 9.830 for random.")
    p(f"Two maximin-selected specimens scored {cross['maximin']:.3f}, compared with the five-specimen random expectation of {cross['random_expected']:.3f} (−0.239, or −5.27%). Of 999 five-specimen random draws, 237 scored lower, one tied and 761 scored higher than the two-specimen maximin set. The unequal-size comparison is descriptive and is distinct from the frozen primary contrast.")

    page("Outcome distributions")
    p("Variation across legitimate selections", "head")
    chart("02_sampling_distributions.png", "Figure 2. Weighted empirical cumulative distributions by sample size. Both exact enumeration and duplicate Monte Carlo draws contribute their recorded mass. The maximin step is one deterministic subset.")
    p("At n = 5, 7.61% of uniform-random draw weight and 9.51% of chronological draw weight beat maximin. No geographically concentrated selection with positive weight beat the primary maximin choice. At n = 2 the random and concentrated arms were enumerated in full. At n = 5 the Monte Carlo standard error of the random mean was 0.0075 per 1,000, while its draw-level SD was 0.238. These quantify computational and subset variability respectively.")
    p("The sampled random distribution has an estimated mean of 4.528 at size five. Its empirical 5th, 50th and 95th percentiles are 4.138, 4.603 and 4.860 per 1,000. The deterministic maximin result is 4.160. A low random draw can outperform that choice even though the random expectation is higher. Neither the empirical quantiles nor Monte Carlo standard errors describe uncertainty across mammoths or regions.")

    page("Reference benchmark and secondary endpoints")
    p("Comparison with the full discovery pool", "head")
    chart("05_full_pool_benchmark.png", "Figure 5. Mean and worst nearest-sequence distances at n = 5 against the full-discovery benchmark. Means for stochastic arms integrate over the frozen selection distribution.")
    labels = (("Random", "random"), ("Geographic", "geographic"),
              ("Chronological", "chronological"), ("Metadata maximin", "metadata_maximin"))
    summaries = [(label, audit["per_size"]["5"][key]) for label, key in labels]
    summaries.append(("Full pool (n = 38)", audit["benchmark"]))
    table(["Rule", "Mean", "Median", "Worst", "Within discovery", "Exact"],
          [(label, *(f"{values[key]:.3f}" for key in ("mean", "median", "worst", "within")),
            f"{values['exact_matches']:.0f}/6") for label, values in summaries], [138, 63, 63, 63, 100, 65])
    p("Mismatch measures use counts per 1,000 comparable sites. Exact identity is reported among fully callable holdout specimens. Every strategy and the benchmark scored all 11 holdout specimens for the mismatch measures.", "caption")
    p(f"Using all 38 discovery specimens gives a mean of {audit['benchmark']['mean']:.3f}, median of {audit['benchmark']['median']:.3f} and worst of {audit['benchmark']['worst']:.3f}. Size-five maximin reached the full pool’s worst-case value, while its mean remained 0.173 per 1,000 higher.")

    page("Influence, missingness and robustness")
    section(13, "Specimen-level influence and sensitivity analysis")
    p(f"At n = 5, maximin improved over random for <b>{paired['wins']} of 11</b> specimens and was worse for {paired['losses']}. SEP66’s paired difference was {paired['per_specimen']['SEP66']:.3f} per 1,000, or <b>{audit['n5_sep66_share_percent']:.1f}%</b> of the net sum. Removing SEP66 alone gave {audit['n5_without_sep66']:.3f}. Equal-block weighting gave {paired['equal_block']:.3f}; omitting Yukon gave {paired['omission']['Yukon']:.3f}. Across the five single-block omissions the range was −0.501 to −0.035. The full 11-target result is primary.")
    chart("03_specimen_paired_differences.png", "Figure 3. Paired differences versus expected uniform-random outcomes for the same target. A negative value favors the displayed arm. Regional banding identifies the prespecified locality blocks.")
    p("All 11 targets passed both callability floors. Five had some uncalled positions. The observed range was 12,642-13,299 comparable sites. Six targets, EID27, SEP53, SEP63, SEP66, SEP68 and SEP69, qualified for exact identity. Their strings represent six distinct haplotypes, and zero match even the full discovery set. Treating missing target positions as mismatches retained the primary ranking. At n = 5 maximin scored 15.613 and random 15.981 on this penalized scale.")
    p("Omission analyses test leverage in this roster. They neither create an independent replicate population nor repair a geographically clustered fossil record. SEP66’s influence remains material under that interpretation.")

    page("Exploratory data science analysis")
    section(14, "Proxy mismatch and distribution-shift interpretation")
    p("The first proxy is mean pairwise space-time metadata distance within a selected subset. The second is mean nearest mismatch to the selected subset over all discovery specimens. The response is holdout mean nearest mismatch. Each of the four primary strategies receives equal weight within sample size, preserving its own subset weights. The exploratory predictors and weighting rules were recorded before the final run. Weighted Pearson correlations describe the scored design distribution and are not population estimates.")
    table(["n", "Metadata r", "Holdout Δ per +0.1 metadata", "Discovery mismatch r", "Holdout Δ per +1 within"], [
        (n, f"{v['metadata']['r']:+.3f}", f"{v['metadata']['slope_per_increment']:+.3f}",
         f"{v['within']['r']:+.3f}", f"{v['within']['slope_per_increment']:+.3f}")
        for n, v in audit["proxy_correlations"].items()
    ], [33, 77, 131, 119, 132])
    chart("04_proxy_associations.png", "Figure 4. Exploratory associations at n = 5. Points are scored subsets within strata. Reported correlations respect the weighting scheme. Lower genetic mismatch and higher metadata spread have opposite preferred directions.")
    p("In this final panel, both more dispersed metadata and lower within-discovery mismatch tracked lower holdout mismatch. The strong final associations do not demonstrate good transfer in every geographic regime. The pilot shows the opposite size-five ranking despite improved within-discovery coverage. Changing the composition of the target region, age distribution and training roster changes the estimand. The study did not isolate which of these features caused the reversal.")

    page("Implications and limits")
    section(15, "Practical implications")
    p("A predeclared metadata-only acquisition rule is a feasible candidate to test against random and concentrated sampling when sequences are unavailable at selection. A useful workflow records specimen provenance, defines an external evaluation panel, and presents both continuous resemblance and exact coverage. The two-versus-five comparison motivates evaluating budget trade-offs in other archives. It provides no measured savings in sequencing, collection, or sample destruction.")
    section(16, "Limitations and threats to validity")
    p(f"<b>SEP66 contributed {audit['n5_sep66_share_percent']:.1f}% of the primary net advantage.</b> One geographically clustered 11-specimen holdout serves as the only external region. Equal block weighting attenuated the estimate, and removing Yukon brought it close to zero. Block omissions are sensitivity checks with overlapping data. Discovery-only pilots shared training records and showed contradictory transfer. Neither source supplies independent population replication.")
    p("The mitochondrial genome is maternally inherited and functionally a linked lineage marker for this analysis. Sites are not independent replicates, and maternal histories can diverge from nuclear histories in mammoths [4,6-8]. Taxonomy can be uncertain, fossil localities can be approximate, and dated successful archives are a selected subset. Age structure and geographic strata are partially confounded. Within-discovery coverage includes selected specimens at zero distance. Exact identity is highly sensitive to masked positions, and the six callable target haplotypes all fall outside the discovery identities on this core.")
    p("The nuclear ascertainment problem is separate. No sequencing protocol, phenotype, adaptive variant, viability, complete genomic representativeness or de-extinction outcome was tested. The comparison cannot be used to infer any of those outcomes.")
    section(17, "Future research")
    p("Preregister a replication with independent holdouts spanning multiple localities, matched time windows, and alternative discovery regions. Add prospectively collected capture and preservation data to estimate costs and selection failure rates. Test the stability of proxy weighting without exposing the new holdouts. Reopen the nuclear study only after obtaining a documented pre-fixation matrix, harmonized callable masks and appropriate independent validation cohorts.")
    section(18, "Conclusion")
    p("Frozen metadata maximin improved mean mismatch in this geographically withheld North American maternal panel, including at the primary size of five. The unfavorable pilots, absence of exact matches, and SEP66 leverage materially limit transfer of the result. The study demonstrates the importance of evaluating specimen-selection rules against explicitly defined external panels and preserving divergent results.")

    page("Sources")
    section(19, "References")
    for idx, (citation, url) in enumerate(REFERENCES, 1):
        visible = url.removeprefix("https://doi.org/").removeprefix("https://")
        p(f"<b>[{idx}]</b> {citation} <link href=\"{url}\" color=\"#14655D\">{visible}</link>", "ref")

    page("Computational record")
    section(20, "Reproducibility appendix")
    p("The frozen config, eligibility crosswalk, coordinate mask, alignment hash and audit documents were checked before scoring. The original 14 tests passed. Both execution runs yielded identical scientific data artifacts, and the 12 figure files reproduced. The manuscript audit recomputed observed distances from saved integer mismatch counts and callable site counts, reconstructed exact subset weights from multiplicities, checked paired and leave-one-block differences, and reproduced the original pilot contrasts from its specimen-level expectations.")
    table(["Audit result", "Verified evidence"], [
        ("Independent numerical audit", f"{audit['audited_primary_and_benchmark_subsets']:,} primary or benchmark subset records; {audit['audited_specimen_scores']:,} selection-by-target scores."),
        ("Primary reduction", f"100 × ({m5['mean']:.15f} / {audit['per_size']['5']['random']['mean']:.15f} − 1) = {m5['percent_vs_comparator']:.12f}%."),
        ("Exact identity", "Six eligible targets and zero exact matches independently verified from saved scores. Distinct haplotypes also confirmed using the checksummed archive."),
        ("Retained artifacts", "Earlier audits, pilot outputs, frozen engine, raw result metadata, selection manifest, specimen assessments, six figures in two formats."),
    ], [159, 333])
    story.append(Preformatted("python -B -m unittest discover -s tests -v\npython -B audit_publication.py --output INDEPENDENT_AUDIT.json\npython -B audit_publication.py --verify-alignment", styles["code"]))
    p("The second command works from saved result files, with no genomic archive. The third adds a direct haplotype identity check using the locally acquired archive. See REPRODUCIBILITY.md for rebuilding final outputs, the figures, and this manuscript. Obtain the public mitochondrial input separately and verify the listed checksum. Source data and prior research are credited in the references. This is independent computational research and has not undergone peer review.")
    p("<b>Scientific source of record.</b> FINAL_RESULTS.json, FINAL_RESULTS.csv, SPECIMEN_LEVEL_RESULTS.csv, SELECTION_MANIFEST.csv, INDEPENDENT_AUDIT.json and PILOT_RESULTS.json.")

    output.parent.mkdir(parents=True, exist_ok=True)
    doc = SimpleDocTemplate(str(output), pagesize=letter, leftMargin=60, rightMargin=60, topMargin=54,
                            bottomMargin=48, title=TITLE, author=AUTHOR, subject="Independent computational research", invariant=1)

    def furniture(canvas, _):
        canvas.setStrokeColor(LINE)
        canvas.line(60, 751, 552, 751)
        canvas.line(60, 35, 552, 35)
        canvas.setFont("Sans", 7.5)
        canvas.setFillColor(MUTED)
        canvas.drawString(60, 760, "THE SPECIES IDENTITY PARADOX")
        canvas.drawRightString(552, 760, "INDEPENDENT RESEARCH")
        canvas.drawString(60, 23, "Mammoth mitochondrial genomics  /  Research report")
        canvas.drawRightString(552, 23, str(canvas.getPageNumber()))

    doc.build(story, onFirstPage=furniture, onLaterPages=furniture)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT / "output/pdf/SPECIES_IDENTITY_PARADOX_REPORT.pdf")
    parser.add_argument("--font-dir", type=Path)
    args = parser.parse_args()
    if args.font_dir is None:
        import matplotlib
        args.font_dir = Path(matplotlib.get_data_path()) / "fonts/ttf"
    draw_report(args.output, args.font_dir)
