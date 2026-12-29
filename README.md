# The Memes by 6529 (Distribution)

This repository records how editions of The Memes by 6529 were distributed in Epoch 0 and Epoch 1.

## Reuse of distribution records

6529 dedicates its original distribution data and the selection and arrangement of those records to the public domain under [CC0 1.0 Universal](LICENSE), to the extent it holds the relevant rights.

In a report that combines data and code, CC0 covers only the original distribution records and their selection and arrangement. For example, you can reuse the distribution results in [the Card 100 report](card100/README.md) under CC0. The embedded R code falls outside this dedication.

The dedication excludes software, artwork, card images and third-party material. Check the terms for each item before reuse. Where no terms appear, this repository grants no permission to reuse the excluded material. The dedication grants no trademark or privacy rights.

## Find a card

[The Memes](https://6529.io/the-memes) is a collection of NFT artworks called cards. Each distribution records which wallets could mint a card or receive an airdrop. Eligibility alone does not show whether a wallet minted.

Cards 1, 2 and 3 share [one folder](card1-3). For later cards, look for the card number in the folder name. For example, open [Card 383](card383) and start with its [distribution report](card383/20250721_Distribution_of_Meme_Card_383_v1.pdf). Use the report to identify the snapshot, airdrops and rules for each minting phase.

## Terms

| Term | Meaning |
| --- | --- |
| Address | An Ethereum address begins with `0x`. |
| Airdrop | A card sent to a wallet for free, or to a subscriber who paid in advance. |
| Allowlist | The wallets that can mint in a phase, before the public mint. |
| Phase | A minting window. The distribution report gives the order and eligibility rules. |
| Snapshot | A copy of who held which NFTs at one Ethereum block. |
| Subscription | A standing order to mint future cards from a prepaid balance. |
| SZN | A season, which is a group of cards. |
| TDH | Total Days Held. A measure of holding time across eligible tokens. See the [definitions](https://6529.io/network/definitions). |
| Consolidation | Several wallets that belong to one person, counted together. |

## Read the lists

[Card 591](card591) illustrates the naming scheme used for many later cards. A phase may have no separate airdrop file.

| File | What it records |
| --- | --- |
| `airdrop_final.csv` | Direct allocations such as artist and museum copies |
| `phase_0_allowlists.csv` | Wallets eligible to mint in Phase 0 |
| `phase_0_airdrops.csv` | Subscription allocations for Phase 0 |
| `phase_1_*.csv`, `phase_2_*.csv` | The corresponding lists for later phases |

Read the first row before importing a list. For example, [Card 383’s Phase 0 allowlist](card383/phase_0_allowlists.csv) begins with `address,value`, while [Card 591’s](card591/phase_0_allowlists.csv) starts with a wallet address and quantity.

Older folders use a variety of names. In [Card 101](card101), `allow_*.csv` and `AL-*.csv` identify groups, `allowfinal101_phase1.csv` contains the combined Phase 1 list and `snapshot.csv` holds the underlying snapshot. [Card 29’s airdrop list](card29/airdrop_final) has no extension and separates addresses and quantities with a tab. Both [the Card 209 folder](card209/20240308_Distribution_of_Meme_Card_209_v1.pdf) and [the repository root](20240308_Distribution_of_Meme_Card_209_v1.pdf) contain the same report.

## Check a random selection

Some distributions used an Ethereum block hash to seed a random selection. Check the card’s report for the block and the selection rules. Where available, `README.Rmd` contains the R script and `README.md` shows its recorded output. Repeating a selection also requires the input snapshot. Some folders contain only the report and lists.

For example, to check [Card 101’s Phase 2 selection](card101/README.md) in a local checkout, use a disposable copy. Rendering writes CSV files and a new README in the temporary folder. The original files stay intact.

1. Read the original report’s Versioning section and review [the script](card101/README.Rmd). Use the recorded R and package versions where possible. Rendering requires R, the `tidyverse`, `magrittr` and `rmarkdown` packages, and Pandoc.
2. Start R at the repository root and run the following commands. They copy the script and its input into a temporary folder, then compare the generated list with the archived one.

```r
source_dir <- normalizePath("card101")
work <- tempfile("card101-")
stopifnot(dir.create(work))
inputs <- file.path(source_dir, c("README.Rmd", "snapshot.csv"))
stopifnot(all(file.copy(inputs, work)))
rmarkdown::render(file.path(work, "README.Rmd"), knit_root_dir = work,
                  output_dir = work, envir = new.env())
generated <- readLines(file.path(work, "allow_random1999memes_phase2.csv"))
recorded <- readLines(file.path(source_dir, "allow_random1000memes_phase2.csv"))
identical(generated, recorded)
```

The script selects 1,000 addresses and writes `1999` in the filename. The [archived list](card101/allow_random1000memes_phase2.csv) uses `1000`. A result of `TRUE` means every line matches in order. If you get `FALSE`, check the snapshot, seed, package versions and row order before drawing conclusions. The comparison covers this selection alone.

## Report a mistake

Include the card number, filename, expected result and observed difference in the [6529 Tech Feedback wave](https://6529.io/waves/e933d8d6-0c78-4e8f-aa12-f67d8c11b4dc).
