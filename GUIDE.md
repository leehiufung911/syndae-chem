# Search guide

Unzip **core**, **positions** and **substances** from Releases → v0.1 into the same folder. Run the commands below from `reaction-index` or point your agent there. You'll need ~8 GB after unzipping and Python 3.10+ with SQLite FTS5.

## What I'd ask my agent

> Can I convert a nitrile to an amide without touching a methyl ester? Use this index to find papers, read the supporting information (SI) and tell me what you'd try first and why.

[How I'd go about it](AGENTS.md)

## Want to search it yourself?

**Who's made ethyl 3-hydroxybenzoate?**

```sh
python search.py --product "CCOC(=O)c1cccc(O)c1"
```

One hit is compound **33** in [this paper](https://doi.org/10.1021/acs.orglett.0c02157). Where exactly is it?

```sh
python substances.py --paper 10.1021/acs.orglett.0c02157 --smiles "CCOC(=O)c1cccc(O)c1"
```

Both the name and the drawing show up on [page 14 of the SI](https://doi.org/10.1021/acs.orglett.0c02157.s001). Drop `--paper` and the DOI to look across all papers in the substance index.

Both scripts match SMILES exactly. With RDKit, you can normalize SMILES with `--canonical` or search for substructures with `search.py --smarts`.

**How do I search the text?** In Bash, try the exact phrase first, then either word order with up to five words in between.

```sh
python search.py --text '"nitrile hydrolysis"' --limit 5
python search.py --text "NEAR(nitrile hydrolysis, 5)" --pages --limit 5
```

Run either script with `--help` for more options.

## Other resources I'd use

- Reactions — [Open Reaction Database](https://docs.open-reaction-database.org/en/latest/data.html), [ChORISO](https://github.com/schwallergroup/choriso), [Chemistry by Design](https://github.com/chemistry-by-design/cbyd)
- Structures — [PubChem](https://pubchem.ncbi.nlm.nih.gov/docs/structure-search), [NMRexp](https://zenodo.org/records/17296666), [PatCID](https://github.com/DS4SD/PatCID), [SureChEMBL](https://www.surechembl.org/)
- Papers and citations — [Europe PMC](https://europepmc.org/), [OpenAlex](https://openalex.org/), [Google Scholar](https://scholar.google.com/)
