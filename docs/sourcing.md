# Sourcing

This file records where to buy the hard-to-source parts, what else could take their place, and how sure each fact is. Every figure comes from a public web page read on **2026-12-24**. Nothing was ordered. Stock and price change daily, so check again before you buy.

For the full BOM with LCSC numbers, read `pmw3610/production/bom.csv` (v0.3) and `pmw3610-s/production/bom.csv` (the small board). The former variant BOMs are in git history. For ordering and assembly, read `assembly.md`.

## How the numbers were read

- LCSC: the product page (`https://www.lcsc.com/product-detail/<C-number>.html`), stock and price ladder in the page data.
- JLCPCB parts library: the public parts search of the JLCPCB site. Its stock can differ from LCSC on the same day, because the two shops keep separate counts.
- Other shops: the product page text. A page that shows no number is marked "not shown".
- All pages are third-party data and were treated as untrusted text. No file from them was run.

## U1: PMW3610DM-SUDU

U1 is the single-source risk of the board. I found no authorised distributor with stock. Octopart shows "No stock available" for it, and Findchips shows no distributor result (2026-12-24). LCSC and JLCPCB show 0 in stock.

### Sellers

| Seller | Price | Stock | Date code policy | Checked | Notes |
|---|---|---|---|---|---|
| Lectronz, shop Randware (<https://lectronz.com/products/pixart-pmw3610-optical-mouse-sensor-ic>) | 8.50 USD each | 105 ("Stock available: 105") | Not stated | 2026-12-24 | Sold as "genuine", "brand new, raw" and as surplus from a bulk buy for a breakout run. Ships from the US, according to the listing. The page has no shipping policy. |
| ICStop (<https://www.icstop.com/product-detail/pmw3610dm-sudu>) | Price on request (RFQ). The page shows none. | Listed "in stock". The page shows no quantity. | Not stated | 2026-12-24 | Hong Kong trader. Claims "100% original". Orders go through an RFQ form. |
| AliExpress, search "PMW3610DM-SUDU" (12 listings on the first page) | About 2.5 to 7.7 USD per set. The listings sell the sensor with the LM18-LSI lens. Prices came as ILS and are converted at 0.297 USD per ILS, the rate that the page implies. | Not shown on the search page | Not stated | 2026-12-24 | Item numbers include 1005007514510410 (about 4.3 to 5.0 USD), 1005009719962929 (about 4.3 USD) and 1005012465989641 (about 2.5 USD). The sellers are unknown, and so is the authenticity. |
| icboy (<https://www.icboy.com/detail-picwem8-pixart-pmw3610dm-sudu.html>) | 0.89 to 2.34 USD was reported earlier | Not verified | Not stated | 2026-12-24 | The host name did not resolve from here (DNS failure), so this seller was not checked. Treat the earlier figure as unconfirmed. |
| LCSC, C42442560 (<https://www.lcsc.com/product-detail/C42442560.html>) | 1.6627 USD at 1 piece, then 1.4146 USD at 10 | **0** | n/a | 2026-12-24 | The part is in the JLCPCB library with 0 stock too (1.6476 USD at 1). Packed per tube of 500 at LCSC. |

Result: **one seller, Lectronz, shows both a price and a stock number.** ICStop shows a stock claim but no number and no price. AliExpress shows a price but no number. Ask ICStop for a quote (price, quantity and date code) before you rely on it. The date code of every gray-market lot is unknown until the parts arrive.

### How to spot a counterfeit or remarked part

- **Marking.** The datasheet (page 2, `lib/pmw3610/PMW3610DM-SUDU_datasheet.pdf`) gives the top mark as `PMW3610DM-SUDU` and the lot code as `AYWWXXXXX`: A is the assembly house, Y the year, WW the week and XXXXX a PixArt reference. A part with a different mark layout, with a missing lot code, or with an unreadable laser mark is suspect. Remarked parts often show the mark etched deeper than the mould, or sanding marks.
- **Lot and date.** Decode Y and WW. A lot from a week after the date on the listing, or from before the part existed, is not genuine.
- **Datasheet match.** Compare the package with Fig. 2 and the lead pitch and row spacing with Fig. 5 (page 4): 16 leads, two rows, 1.78 mm pitch, 0.5 x 0.2 mm leads. A different body, or a part that does not fit the 16-hole pattern, is wrong.
- **Function check on arrival.** Read register 0x00 (PROD_ID, default 0x3e) and 0x3f (NOT_PROD_ID, default 0xc1), and register 0x01 (REV_ID, default 0x01) (page 8). A part that does not return these values is not a PMW3610. This needs a host and the final board, so do it first on a bench board.
- **Handling.** The part is sensitive to electrostatic discharge (page 3). Store it in its tube or in anti-static foam.
- **Buy in two lots** from two sellers when you build more than one board, so that one bad lot does not stop the project.

## Substitute sensors

This is a report only. No board for a substitute exists, and none is planned. A substitute changes the lens, the slot, the footprint and the driver, so it is a new design rather than a part swap.

The reference line is the PMW3610DM-SUDU: DIP-16, VDD 1.7 to 2.1 V, VDDIO 1.7 to 3.3 V, 3-wire SPI at 2 MHz with a MOTION pin, LM18-LSI lens, run current 0.60 mA (datasheet pages 1, 6 and 7).

| Part | Package | Supply | Interface | Optics | Current | Stock and price (2026-12-24) | Fit in this slot |
|---|---|---|---|---|---|---|---|
| PAW3222 (sold as a 14 x 8 mm module by sekigon-gonnoc; chip listings PAW3222LU-TJDU and PAW3222, 8-pin CSP or BGA) | Module with a 6-pin, 0.5 mm FPC. The bare chip is a small 8-pin package, not a DIP. | Module takes 3.3 V (pin 1) | 3-wire SPI, or 2-wire with CS held low. Has MOTION. | Own module optics, built for a 12 mm ball. It does not use the LM18-LSI lens. | 0.27 mA, against 0.60 mA for the PMW3610 (module README, quoting the datasheets) | The JLCPCB listings of the chip show 0 stock. The module is sold on BOOTH (<https://nogikes.booth.pm/items/6520217>). The price was not read. | **No.** Different package, lens and slot. It could replace the whole board (module plus a new connector), not the sensor on this board. Its lower current is the main reason to look at it. Source: <https://github.com/sekigon-gonnoc/small-mouse-sensor-module>. |
| PMW3360DM-T2QU | 16-pin PDIP | VDD 1.8 to 2.1 V | 4-wire SPI | Infrared LED, LM19-LSI lens | 23.4 mA run, about 39 times the PMW3610 | LCSC C20612443: 0 in stock, 2.491 USD listed | **No.** The current rules it out for a battery pod, and the lens differs from the LM18-LSI. The pin map and the cutout drawing differ too. Source: PixArt product page, <https://www.pixart.com/products-detail/10/PMW3360DM-T2QU>. |
| PAW3395DM-T6QU | 16-pin PDIP (listing) | Not verified | Not verified | Not verified. PixArt lists it as a high-end gaming sensor. | Not verified | LCSC C41346211: 0 in stock, 0.4982 USD listed | **Not usable until the datasheet is read.** A keyboard builder reports that the PMW3610 driver has more power-saving parameters at low resolution, and that a PAW3395 breakout of similar size exists (<https://github.com/badjeff/leylabella/issues/1>, 2025-10-27). I could not load the PixArt page (the site returned a challenge page), so supply, current, pins and lens are open. |
| PAW3212DB-TJDT | 8-pin DIP (listing) | Not verified | Not verified | Not verified | Not verified | JLCPCB listing C9900157201: 0 in stock | **No.** Eight pins and a different footprint. Not studied further. |

Searches for PAW3204, PAW3205 and PAN3101 returned no listing at JLCPCB (2026-12-24).

Conclusion: no substitute fits the PMW3610 slot and the LM18-LSI lens. The only lead worth a datasheet read is the PAW3395, and the only lower-power option is the PAW3222 module.

## U2: TLV74318PDBVR (1.8 V regulator, SOT-23-5)

| Role | Part | Maker | LCSC / JLCPCB number | Stock | Price | Checked | Fit |
|---|---|---|---|---|---|---|---|
| On the board | TLV74318PDBVR | Texas Instruments | C485152 | 13210 (LCSC, read again live), 14869 (JLCPCB parts search). `pmw3610/production/bom.csv` had 21923 on 2026-12-23, so stock fell by about 40 % in one day. | 0.0877 USD at 5 (LCSC), 0.087 USD at 1 (JLCPCB) | 2026-12-24 | - |
| Same family, same pins | TLV75518PDBVR | Texas Instruments | C2877863 | 3 | 0.2016 USD at 1 | 2026-12-24 | Pin-compatible: the DBV pin table of the TLV755P datasheet gives IN 1, GND 2, EN 3, NC 4, OUT 5, the same as the TLV743P. It needs 1 uF or more on IN and OUT (1 to 200 uF output). Start-up is 550 us typical, so it does not fix the rise-time rule either. Stock is 3, so it is not a real alternative today. |
| **Second source, other maker, same pins** | AP2112K-1.8TRG1 | Diodes Incorporated | C176944 | 10365 | 0.1764 USD at 1, 0.1362 at 50 | 2026-12-24 | Pin-compatible in SOT-25: VIN 1, GND 2, EN 3, NC 4, VOUT 5 (datasheet DS39724 Rev. 2-2, pin table). 600 mA, 1.8 V, accuracy +/-1.5 %, VIN 2.5 to 6.0 V, so it covers VIN 3.0 to 3.3 V. It asks for 1 uF X5R or X7R at the input and output. Its start-up time is 20 us typical with no load (datasheet electrical tables), much faster than the TLV74318 (about 440 us to 1.8 V). The 1 ms supply rise rule of the sensor would fail by a wider margin with a stepped VIN, so the rise time must be measured on the host before you use it. |
| Clone of the TI part | TLV74318PDBVR-MS (MSKSEMI), TLV74318PDBVR-TP (TECH PUBLIC) | third-party | C30197477, C49451992 | 1470, 2613 | 0.0933 and 0.0411 USD at 1 | 2026-12-24 | Same name and footprint. Parameters not compared with the TI datasheet. Use only after testing. |
| Clone of the Diodes part | AP2112K-1.8TRG1(MS) (MSKSEMI), TPAP2112K-1.8TRG1 (TECH PUBLIC) | third-party | C22365428, C3021123 | 417, 916 | 0.1086 and 0.1064 USD at 1 | 2026-12-24 | Same note as above. |

Source status for U2: **two sources** (TI, and Diodes as the pin-compatible alternate). The footprint does not change.

## J2: FH34SRJ-8S-0.5SH(50) (8-way, 0.5 mm FFC connector)

| Role | Part | Maker | LCSC number | Stock | Price | Checked | Fit |
|---|---|---|---|---|---|---|---|
| On the board | FH34SRJ-8S-0.5SH(50) | Hirose | C88372 | 30230 (LCSC, live recheck; first reading 30300), 30404 (JLCPCB parts search). `pmw3610/production/bom.csv` had 31381 on 2026-12-23. | 0.1254 USD at 5 (LCSC), 0.1236 USD at 1 (JLCPCB) | 2026-12-24 | - |
| Same part, trial reel | FH34SRJ-8S-0.5SH(99) | Hirose | C5741854 | 0 | 2.8524 USD at 1 | 2026-12-24 | Same connector and the same footprint drawing (CL0580-1231-8). In the Hirose ordering code, `(99)` means a trial reel of 500 pieces and `(50)` the standard reel of 5000 (datasheet, ordering section). It is only a second package of the same part, not a second maker. Stock 0 at LCSC. |
| **Other maker, needs a new footprint** | AFC01-S08FCA-00 | Jushuo | C262657 | 52200 | 0.1349 USD at 1 | 2026-12-24 | It is the connector of the SideraKB reference board. 8 ways at 0.5 mm. The pads differ from the Hirose land pattern, so the footprint, the keep-out and the fit check must be redone. The actuator type and the contact side are not checked. |
| Other maker, needs a new footprint | FPC-05F-8PH20 | Xunpu | C2856797 | 21198 | 0.1158 USD at 1 | 2026-12-24 | Same note. |
| Other maker, needs a new footprint | FH12-8S-0.5SH(55) | Hirose | C597995 | 2893 | 0.4043 USD at 1 | 2026-12-24 | A flip-lock connector of a different family. The land pattern and height differ. |

Source status for J2: **single source for a drop-in part.** The Hirose trial reel is the same part. Every other maker needs a new footprint and a new fit check. Pin numbers 1 to 8 are the same on all 8-way parts, but the cable orientation (contact side) must be re-checked for each, see `interface.md`.

## Passives and ESD arrays

Stock and price were read from the JLCPCB parts search and the LCSC product pages on **2026-12-24**. LCSC and JLCPCB keep separate counts: C15195 (10 nF) shows 0 at LCSC and millions at JLCPCB. C15849 (1 uF, 0603) showed 0 at LCSC on the first read but 28700 when I read the page again (see "Live recheck"); JLCPCB shows millions. JLCPCB assembly draws on its own count, so the JLCPCB figure is the one that matters for assembled boards. The `reduced` and `ref-values` BOMs hold every line with both counts. Git history keeps them.

| Part (used on) | On the board | Second source (other maker) | Status |
|---|---|---|---|
| 3.3 uF X7R 0805 (C1) | TDK C2012X7R1C335KT000N, C342839, 9837 | CCTC TCC0805X7R335K250FT, C7393948, 73367 (25 V) | Two makers. The alternate has no saved bias curve. |
| 100 nF X7R 0402 (C2, C3, C4) | Samsung CL05B104KB5NNNC, C960916, 562158 | Yageo CC0402KRX7R9BB104, C131394, 6373677. Murata GRM155R71H104KE14D, C77020, 1778412 (LCSC 0). | Two makers. |
| 10 nF X7R 0402 (C5, C7) | Samsung CL05B103KB5NNNC, C15195, 4140860 (LCSC 0) | Murata GRM155R71H103KA88D, C77019, 1098570 | Two makers. |
| 10 uF X7R 0805 (C6) | Samsung CL21B106KOQNNNE, C95841, 555223 | Murata GRM21BZ71C106KE15L, C162430, 20292 | Two makers, **alternate not verified**: C6 has no capacitance margin, so a substitute needs its own bias curve. |
| 1 uF X5R 0402 (C8 in `reduced`, C9 in `ref-values`) | Samsung CL05A105KA5NNNC, C16193167, 31696 | Murata GRM155R61E105KA12D, C77009, 581426 | Two makers. |
| 1 uF X5R 0603 (C8 in `ref-values`) | Samsung CL10A105KB8NNNC, C15849, 12245684 | Murata GRM188R61H105KAALD, C77386, 35084 | Two makers. |
| 10k 1 % 0402 (R1) | Uni-Royal 0402WGF1002TCE, C25744, 37267909 | Yageo RC0402FR-0710KL, C60490, 12037113 | Two makers. |
| TPD4E02B04DQAR (D1, D2) | Texas Instruments, C106794, 103682 | Clones with the same footprint: ElecSuper TPD4E02B04DQAR-ES, C19725116, 8581. TECH PUBLIC TPD4E02B04DQAR-TP, C2841426, 35909. Not compared with the TI datasheet. TI TPD4E05U06DQAR, C138714, 40790: same footprint, other electrical values (5.5 V stand-off, 14 V clamp). | One maker for the specified part. Clones and a TI alternate exist. |

**Single-source parts** (no drop-in part from another maker): U1 (gray market only), J2 (other makers need a new footprint), and D1 and D2 if you insist on the TI part. U2 has the Diodes alternate, which needs a rise-time check on the host.

## Live recheck

On 2026-12-24 I fetched the LCSC product pages again (`https://www.lcsc.com/product-detail/<C-number>.html`, first `stockNumber` and the price ladder in the page data) for eight parts. The JLCPCB counts were not read again and keep their first reading.

| Part | LCSC number | LCSC stock now | LCSC price now | Earlier figure | Result |
|---|---|---|---|---|---|
| TLV74318PDBVR (U2) | C485152 | 13210 | 0.0877 USD at 5 | 13390 in this file, 13210 in the BOMs | Moved by 1.3 % (13390 to 13210). The BOMs match the live read. |
| FH34SRJ-8S-0.5SH(50) (J2) | C88372 | 30230 | 0.1254 USD at 5 | 30300 | Stock moved by 70. The BOMs now carry 30230. |
| CL05B103KB5NNNC (C5, C7) | C15195 | 0 | 0.0029 USD at 100 | 0 | Confirmed. |
| CL10A105KB8NNNC (C8 in `ref-values`) | C15849 | 28700 | 0.0087 USD at 50 | 0 | **Changed.** LCSC has stock now. The `ref-values` BOM in git history records it. |
| AP2112K-1.8TRG1 (U2 alternate) | C176944 | 9095 | 0.1786 USD at 5 | 10365 (JLCPCB count), 0.1764 USD at 1 | Not a recheck of the same quantity: 9095 is an LCSC count and 10365 a JLCPCB count (12 % apart). Not a conflict. |
| TPD4E02B04DQAR (D1, D2) | C106794 | 99535 | 0.2894 USD at 5 | 99535 | Confirmed. |
| PMW3610DM-SUDU (U1) | C42442560 | 0 | 1.6627 USD at 1 | 0 | Confirmed. |
| C2012X7R1C335KT000N (C1) | C342839 | 9730 | 0.1134 USD at 5 | 9730 | Confirmed. |

Of the eight LCSC stock figures, five matched exactly, two moved by under 1.5 % (U2 by 1.3 %, J2 by 0.2 %), and the AP2112K row compares an LCSC count with a JLCPCB count, so it is no like-for-like check. Stock of C15849 changed from 0 to 28700. LCSC and JLCPCB prices in the BOM are the JLCPCB 1-piece prices, so the LCSC ladder steps above are not directly comparable.

## Open items

- Get a written quote from ICStop for U1 with quantity and date code. Only one seller (Lectronz) gives a price and a quantity.
- Read the PAW3395 datasheet if a substitute is ever wanted. PixArt's site did not load on 2026-12-24.
- Measure the +1V8 rise time with the Diodes regulator before you rely on it as a second source. Its 20 us start-up is faster than the TI part.
- Check the saved bias curves for any capacitor alternate before you use it. Only Samsung curves are in `lib/bias-curves/`; there is no TDK file. The board C1 (TDK C2012X7R1C335KT000N) was checked only against the Samsung 10 V stand-in curve (see `design.md`, Capacitors).
