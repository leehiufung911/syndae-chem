# What's in the download?

**Reactions.** You can search ~1.8 million starting material → product pairs. One experiment can give you several pairs.

**Substances.** I also pulled structures from SMILES, InChI, names and drawings. I counted distinct SMILES across both searches. One molecule can have several.

**Text.** You can search the reaction papers and their supporting information (SI). For about half, I only had the SI. You get the DOIs and a search index. Word positions can reveal much of the text even without the PDFs. Check the original terms before reuse.

## Where did the numbers come from?

**Coverage.** I compared the pairs against ORD, ChORISO and Chemistry by Design, including direction and stereochemistry. I found no exact match for 91% of distinct pairs, or 88% counting repeats.

**Accuracy.** Ember found 83% of the reference reactions across 293 papers. In a separate check, three AI reviewers found 16 connectivity errors in 288 cases. Where connectivity was right, they could check stereochemistry in 118 cases. They found 35 errors or omissions.

**[Model comparison](assets/benchmark-100.csv).** All seven agents got the same 100 papers, picked because Luna had missed structures. Each of 969 reactions was worth one point for the right pair, paper and direction. I scored stereochemistry separately. Extra guesses didn't cost points.

[Paper sources](assets/journals.csv) · [Initial filtering](assets/intake.csv) · [Screening and extraction](assets/sankey.csv)
