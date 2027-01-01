# Card 209 distribution report comparison

Compared at [`40914894333db3fda37cc4a81178be0b137517bd`](https://github.com/6529-Collections/6529-TheMemes-Distribution/tree/40914894333db3fda37cc4a81178be0b137517bd), following the [contributor exercise in #4](https://github.com/6529-Collections/6529-TheMemes-Distribution/pull/4).

The two Card 209 PDF reports are byte-for-byte identical. They are duplicate copies of the same file, not different versions.

| Copy | Path | Bytes | SHA-256 |
| --- | --- | ---: | --- |
| A | [card209/20240308_Distribution_of_Meme_Card_209_v1.pdf](20240308_Distribution_of_Meme_Card_209_v1.pdf) | 865,635 | `82581e934c8a8422a955ff253e99b8031611c3a54d01f0bbb910d9319bb4875f` |
| B | [20240308_Distribution_of_Meme_Card_209_v1.pdf](../20240308_Distribution_of_Meme_Card_209_v1.pdf) | 865,635 | `82581e934c8a8422a955ff253e99b8031611c3a54d01f0bbb910d9319bb4875f` |

Both paths point to Git blob `4478ba9458f7b260b2febbe905977bab6b552e32`. The root copy was added on 8 March 2024 in `934f74c`, and the card folder copy was added 73 seconds later in `cb68c01`. Neither file has changed since. Both copies are kept here, preserving the historical paths retained in [the archive cleanup](https://github.com/6529-Collections/6529-TheMemes-Distribution/commit/e8535a6).

The report has six pages, starting with the snapshot on page 1 and ending with the public mint on page 6. For example, page 2 lists automatic airdrops of 5, 15, 23, 32 and 4, totalling 79 out of 320. Because the files are identical, all six pages and the PDF metadata are the same in both copies.

## Reproduce

Run this from the repository root:

```sh
(
  rev=4091489
  a=card209/20240308_Distribution_of_Meme_Card_209_v1.pdf
  b=20240308_Distribution_of_Meme_Card_209_v1.pdf

  git cat-file -e "$rev:$a" 2>/dev/null || { echo "Missing file: $a at $rev" >&2; exit 1; }
  git cat-file -e "$rev:$b" 2>/dev/null || { echo "Missing file: $b at $rev" >&2; exit 1; }

  id_a=$(git rev-parse "$rev:$a") || exit 1
  id_b=$(git rev-parse "$rev:$b") || exit 1
  echo "$id_a  $a"
  echo "$id_b  $b"

  if [ "$id_a" = "$id_b" ]; then
    echo "The two files are identical."
  else
    echo "The two files differ. Compare the printed pages of both PDFs." >&2
    exit 1
  fi
)
```

The check exits with a non-zero status if either path is missing or the blob IDs differ. If the bytes differ, compare the printed pages of both PDFs, including any version information, headings and totals. Different bytes do not necessarily mean a different distribution.

To reproduce the SHA-256 values in the table:

```sh
git cat-file blob 4091489:card209/20240308_Distribution_of_Meme_Card_209_v1.pdf | sha256sum
git cat-file blob 4091489:20240308_Distribution_of_Meme_Card_209_v1.pdf | sha256sum
```

## Other cards

At the same revision, the repository has 6,229 tracked files. Of these, 163 groups contain files stored as the same Git blob:

| File type | Within one folder | Across folders |
| --- | ---: | ---: |
| CSV | 73 | 88 |
| PDF | 0 | 1 |
| R Markdown | 0 | 1 |

To count these groups with Git and `awk`:

```sh
git ls-tree -r 4091489 | awk '{count[$3]++} END {groups=0; for (id in count) if (count[id] > 1) groups++; print groups}'
```

Card 209 is the only case of identical PDF reports. An identical CSV does not necessarily mean a stray copy. For example, [`card185/allowfinal185_phase2.csv`](../card185/allowfinal185_phase2.csv) and [`card185/phase-2-all-memes-collectors.csv`](../card185/phase-2-all-memes-collectors.csv) are identical, which is consistent with a final phase list made up of a single group. The archive-wide count covers exact duplicates only; it does not compare the contents of files with different blob IDs.

## Limits

This comparison establishes that the two PDF copies agree with each other. It does not verify the distribution against Ethereum or against the separate CSV lists in `card209/`.

Prepared with an AI coding tool.
