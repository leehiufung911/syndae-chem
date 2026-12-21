# SYNDAE

**SYN**thesis **D**ata, **A**gent-**E**xtracted

[![The decision model (GPT-6 Luna) checks whether the title suggests a synthesis. If unsure, it reads the abstract and decides again. Yes puts the paper on the shortlist, no sets it aside and unresolved cases stay on hold. The extraction agent (Muse Ember 1.1) uses seven tools to read the article or SI, inspect schemes and resolve structures. The example shows compound 33 on SI page 14.](assets/ember-extraction.png)](assets/ember-extraction.png)

Ever wanted your agent to read hundreds of chemistry papers to help you with synthesis problems?  
The first problem is: (Unless you pay a lot of money) agents cannot use SciFinder! (And yes, browser automation is against [ToS](https://www.cas.org/legal/academic-user-terms-of-use))

I scraped 501,277 openly accessible papers from Europe PMC, Nature, Springer, HAL and university repositories and 1,231,018 SIs (mostly from ACS). So far, I've passed ~158k papers through a decision model to shortlist ones that are likely to contain synthesis. I then used an extraction agent to pull reactions and substances from ~67k of them.

That got me **2,028,245 reactions, 90% of which are not previously documented in other open reaction databases (ORD, ChORISO, Chemistry by Design).**

I also extracted substance strings (SMILES/IUPAC names) from an additional 71k papers, resulting in **9,506,947 total substance entries** in the database.

**USAGE: JUST [DOWNLOAD THE THREE v0.1 ZIPs](https://github.com/leehiufung911/syndae-chem/releases), UNZIP THEM INTO THE SAME FOLDER AND TELL YOUR AGENT TO GO HAM.**

[Setup, example prompt and search guide](GUIDE.md) · [Suggested agent workflow](AGENTS.md) · [Data and methods](DATA.md)

## Current breakdown of origin of papers

[![Origins of 65,799 indexed papers. The 17 named sources account for 54,651 papers. Others account for 11,148 papers (16.9%).](assets/journals.png)](assets/journals.png)\
[Full breakdown by journal (CSV)](assets/journals.csv)

[![From 1,294,744 paper IDs I selected 157,108, leaving 1,137,636 papers remaining for future screening. I added 1,035 separate imports. The decision model (GPT-6 Luna) classified titles as yes, no or unsure. It accepted 89,636 from titles and another 2,676 after reading 3,770 abstracts for unsure cases. Of 92,312 shortlisted papers, the extraction agent (Muse Ember 1.1) indexed 65,799 and extracted 2,028,245 reactions and 3,779,792 substance mentions.](assets/sankey.png)](assets/sankey.png)

**BONUS: Preliminary benchmark for reaction data extraction**

[![Share of 969 reviewed reactions recovered by seven agents on the same 100 papers](assets/benchmark.png)](assets/benchmark-100.csv)

## FAQ

**Q1: Don't agents hallucinate or make mistakes?**  
A1: Yes. I estimate 80% of substances/reactions are extracted from a given paper, with 6% having some mistake in connectivity, and 20-30% with some mistake in stereochemistry (when it exists). That being said--**The intention is not, initially, a 100% authoritatively correct reaction database. I am building a database that is good enough for agents to know what papers to retrieve and read.**

**Q2: This isn't going to leak all my data, is it?**  
A2: This is simply a database you can download (it's currently 3.6 GB) and use completely offline. There is no AI agent included. You can use any AI agent (cloud, or local) you trust.

**Q3: Aren't there other databases like Open Reaction Database?**  
A3: 90% of reactions in this database are not covered in Open Reaction Database, ChORISO, or Chemistry by Design. Prior databases often are heavy on patent literature; this effort mainly covers academic papers.

This is an ongoing effort!!!!! Expect updates/paper soon.

**MAJOR THANK YOU TO META FOR THE FREE WEEK OF MUSE EMBER 1.1!!!** Parsed 65,799 papers through over 11 billion tokens in a week.

![Meta usage, Dec 8–15, 2026. CA$0.00 spent.](assets/meta-usage.png)

## License

- **Database and documentation** — [CC BY 4.0](LICENSE-CC-BY-4.0)
- **Python scripts** — [MIT](LICENSE-MIT)

These licenses cover Kevin Lee’s contributions to SYNDAE, including the [v0.1 downloads](https://github.com/leehiufung911/syndae-chem/releases/tag/v0.1). Third-party material remains subject to its original terms.

---

*“One day, after dinner, while my younger sister and I were reading the supporting information, we discovered 2,028,245 chemical reactions…”*

— Sunday, probably
