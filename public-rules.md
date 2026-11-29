# Public law and measurement standards

> **Version scope:** This public copy preserves the guide’s release and development labels. Features marked unreleased are not available in an older installed binary. Private-source links require repository access.

This offline example uses one U.S. statute and two editions of a measurement
standard. The source passages, publishers and references are real. The
accession log, laboratory, bench readings and laboratory comparison rule are
fictional. Download the [example register](public-rules.json).

## What the records establish

**Federal holidays.** Section 2 of Public Law 117-17 inserted June 19 for
Juneteenth National Independence Day in 5 U.S.C. 6103(a). The law took effect
on June 17, 2021. The example register admits it on June 21. For the effective
date June 17, a knowledge cutoff of June 20 yields an empty selection. Moving
the cutoff to June 21 returns the cited statutory text. Whether a particular
employee receives paid leave would require other evidence.
[Public Law 117-17, §2](https://www.govinfo.gov/content/pkg/PLAW-117publ17/pdf/PLAW-117publ17.pdf) ·
[Federal Register explanation of effective date](https://www.govinfo.gov/content/pkg/FR-2021-08-12/html/2021-17050.htm)

**Metrology.** The minute-to-second conversion appears in table 6 of the
2008 NIST Special Publication 330 and table 8 of its 2019 successor. Both
editions give the same value. The example lab adopted the 2008 edition on
January 1, 2010 and the 2019 edition on September 1, 2019. These two dates
describe this lab's use of the editions. Its register learned about the new
adoption on September 15. On September 22 it also corrected the September 1
bench reading from 60 to 61 seconds. The lab's own rule asks whether that
reading equals one minute using the citation from the 2019 edition.
The rule pins NIST as the issuer and `official_guidance` as the source kind.
A change to either leaves the comparison unresolved even if the passage is
byte-for-byte identical.
[NIST's edition history](https://www.nist.gov/pml/special-publication-330/sp-330-version-history) ·
[2019 table 8](https://www.nist.gov/pml/special-publication-330/sp-330-section-4)

| Effective date | Knowledge cutoff | Eligible NIST citation | Bench reading | Exact comparison |
| --- | --- | --- | --- | --- |
| 2019-09-01 | 2019-09-14 | 2008, table 6 | 60 s | Unresolved. The rule requires the 2019 citation. |
| 2019-09-01 | 2019-09-15 | 2019, table 8 | 60 s | True |
| 2019-09-01 | 2019-09-22 | 2019, table 8 | 61 s | False |

The mathematical result concerns equality in whole seconds. Instrument
accuracy, tolerances and fitness for use require their own rules and evidence.

## Run it

Build a new database. Copy the `database_sha256` from its build receipt into
`DB_SHA` and retain it with the approved manifest.

```sh
spine matter build public-rules.json sources.db
DB_SHA=PASTE_DATABASE_SHA256_HERE
spine matter view sources.db federal-holidays US 2021-06-17 2021-06-21 --expect-sha256 "$DB_SHA" > holiday.json
spine matter verify sources.db "$DB_SHA" federal-holidays US 2021-06-17 2021-06-21 holiday.json
spine matter check-rule sources.db "$DB_SHA" metrology US 2019-09-01 2019-09-15 minute-check > comparison.json
spine matter check-rule sources.db "$DB_SHA" metrology US 2019-09-01 2019-09-15 minute-check --verify comparison.json
```

The replay receipt's `receipt_sha256` identifies the canonical CLI output,
including its final newline. Compare it with `shasum -a 256 comparison.json`
when the file contains the original command output.

## Check the original publications

The manifest's `passage_sha256` hashes the UTF-8 bytes of the selected text.
The separate hashes below identify the complete PDFs checked from the U.S.
Government Publishing Office on November 28, 2026. PDF page numbers count the
cover as page one. Open that page to compare the wording and locator. Only
the short statutory insertion and the numerical unit relation are reproduced
in the example.

| Publication and original PDF | Locator | SHA-256 of complete GPO PDF |
| --- | --- | --- |
| [Public Law 117-17, 135 Stat. 287](https://www.govinfo.gov/content/pkg/PLAW-117publ17/pdf/PLAW-117publ17.pdf) | PDF page 1, §2 | `e62b23b6a3327d65981ac4b0c9052f6090a9040ed139ad6abe7eb52ce41ceca9` |
| [NIST SP 330, 2008 edition](https://www.govinfo.gov/content/pkg/GOVPUB-C13-5e748f779cf05fbb0eca1195be501df2/pdf/GOVPUB-C13-5e748f779cf05fbb0eca1195be501df2.pdf) | PDF page 38, table 6, time, minute | `a6a4bf61805717e213a09c714eac589b7a4f97e122567e6370105c9249590683` |
| [NIST SP 330, 2019 edition](https://www.govinfo.gov/content/pkg/GOVPUB-C13-60b8e508300eac3d65850cd9d112b253/pdf/GOVPUB-C13-60b8e508300eac3d65850cd9d112b253.pdf) | PDF page 41, table 8, time, minute | `57fadf9d4d086bd167634afc02ed9cb71278d16a676f36bc89f7148cbe64bf78` |

The NIST editions of *The International System of Units (SI)* were edited by
Barry N. Taylor and Ambler Thompson (2008) and David B. Newell and Eite
Tiesinga (2019), from the BIPM SI Brochure. Unit relation republished courtesy
of the National Institute of Standards and Technology. [2008 edition](https://doi.org/10.6028/NIST.SP.330e2008) ·
[2019 edition](https://doi.org/10.6028/NIST.SP.330-2019) ·
[NIST and BIPM attribution](https://www.nist.gov/pml/special-publication-330/sp-330-foreword)
