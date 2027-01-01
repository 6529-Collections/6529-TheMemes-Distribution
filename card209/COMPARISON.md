# Card 209 distribution report comparison

Compared at [`40914894333db3fda37cc4a81178be0b137517bd`](https://github.com/6529-Collections/6529-TheMemes-Distribution/tree/40914894333db3fda37cc4a81178be0b137517bd), following the [contributor exercise in #4](https://github.com/6529-Collections/6529-TheMemes-Distribution/pull/4).

The two Card 209 PDF reports are byte-for-byte identical. They are duplicate copies of the same file, not different versions.

| Copy | Path | Bytes | SHA-256 |
| --- | --- | ---: | --- |
| A | [card209/20240308_Distribution_of_Meme_Card_209_v1.pdf](20240308_Distribution_of_Meme_Card_209_v1.pdf) | 865,635 | `82581e934c8a8422a955ff253e99b8031611c3a54d01f0bbb910d9319bb4875f` |
| B | [20240308_Distribution_of_Meme_Card_209_v1.pdf](../20240308_Distribution_of_Meme_Card_209_v1.pdf) | 865,635 | `82581e934c8a8422a955ff253e99b8031611c3a54d01f0bbb910d9319bb4875f` |

Both paths point to Git blob `4478ba9458f7b260b2febbe905977bab6b552e32`. The root copy was added on 8 March 2024 in `934f74c`, and the card folder copy was added 73 seconds later in `cb68c01`. Neither file has changed since. Both copies are kept here, preserving the historical paths retained in [the archive cleanup](https://github.com/6529-Collections/6529-TheMemes-Distribution/commit/e8535a6).

## Comparison

A direct comparison of the bytes found zero differing positions. The two files are PDFs with compressed streams, so rewriting their raw line endings or decoding the whole files as text would not be a safe way to normalise them.

The script also decompresses the streams and extracts the text of each page using the PDF font encodings. Text normalisation applies Unicode NFC and collapses whitespace, including line endings. Metadata entries are compared independently of their order. PDF dictionary entries are similarly compared independently of order.

| Page | Content | Result |
| --- | --- | --- |
| 1 | Step 1: Snapshot | Identical |
| 2 | Step 2: Automatic Airdrops (79 out of 320) | Identical |
| 3 | Step 3: Partial Airdrops | Identical |
| 4 | Step 4: Allowlist Phase 0 (240 allowlisted for 241 mints) | Identical |
| 5 | Step 5: Allowlist Phase 1 (8,959 allowlisted) | Identical |
| 6 | Step 6: Public Mint | Identical |

The text on the six pages does not give a version number. Both filenames and both PDF metadata titles identify the report as `20240308_Distribution_of_Meme_Card_209_v1`. Both were created with Keynote and have the same metadata. For example, page 2 in each copy lists automatic airdrops of 5, 15, 23, 32 and 4, totalling 79 out of 320.

| Difference type | Differences found |
| --- | ---: |
| Formatting only (compression, line endings, whitespace, encoding or key order) | 0 |
| Metadata only | 0 |
| Page text or other PDF content | 0 |

No on-chain comparison was needed to choose between the copies, because their data do not differ. The extracted characters on each page were also checked independently against Poppler's `pdftotext -layout`, and the character counts agree for every page.

## Reproduce

From the repository root, with Python 3.9 or later:

```sh
python3 -B card209/compare_copies.py --duplicates
python3 -B card209/compare_copies.py --self-test
```

The comparison uses only the Python standard library. The optional archive count uses `git ls-files`. Two other PDF paths can be given to compare a different pair.

The self-test rebuilds temporary copies in memory and leaves the archived files unchanged. It checks that the original is identical, that recompression and CRLF line endings are classified as formatting only, that a changed metadata field is classified as metadata only, and that changing one value on page 1 is reported as different page text. The script prints page and word positions rather than the differing text itself.

## Other cards

Excluding the two files added for this report, the same revision has 6,229 tracked files. Of these, 163 groups contain files with identical SHA-256 hashes:

| File type | Within one folder | Across folders |
| --- | ---: | ---: |
| CSV | 73 | 88 |
| PDF | 0 | 1 |
| R Markdown | 0 | 1 |

Card 209 is the only case of identical PDF reports. An identical CSV does not necessarily mean a stray copy. For example, [`card185/allowfinal185_phase2.csv`](../card185/allowfinal185_phase2.csv) and [`card185/phase-2-all-memes-collectors.csv`](../card185/phase-2-all-memes-collectors.csv) are identical, which is consistent with a final phase list made up of a single group. The archive-wide count covers exact duplicates only; it does not compare the contents of files with different hashes.

## Limits

This comparison establishes that the two PDF copies agree with each other. It does not verify the distribution against Ethereum or against the separate CSV lists in `card209/`. The built-in PDF reader supports the format used by these two files. For a differently encoded PDF, use the raw hash comparison and extract text separately with `pdftotext -layout`.

Prepared with an AI coding tool.
