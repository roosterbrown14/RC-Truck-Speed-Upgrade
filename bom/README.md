# Upgrade bills of materials

Canadian retail **estimates** (late 2026), not quotes. Product links are given only where a manufacturer / retailer page was actually read for the spec (not for price). **Compatibility with the DEERC 1611 is NOT verified for any part**: complete the [measurement checklist](../docs/measurement-checklist.md) first.

## Budget configuration (about $170 CAD)

| Part ID | Component | Description | Dimensions (mm) | Material | Qty | Unit cost (CAD) | Total cost (CAD) | Supplier | Product link | Manufacturing / purchasing notes |
|---|---|---|---|---|---|---|---|---|---|---|
| U01 | 3S LiPo pack | 11.1 V 2200 mAh 50C hard-case LiPo (fits the measured tray), XT60 or matching connector | - | - | 2 | 32.00 | 64.00 | Amazon.ca / hobby shop |  | Verify the stock ESC accepts 3S on its label before use |
| U02 | LiPo charger | Balance charger 2-4S, 50 W (e.g. ISDT/ToolkitRC class) | - | - | 1 | 45.00 | 45.00 | Amazon.ca |  | Never charge unattended; LiPo bag |
| U03 | Pinion gear | One or two teeth larger than stock, same module and bore (MEASURE) | - | - | 1 | 8.00 | 8.00 | Amazon.ca / DEERC parts |  | Check mesh with paper |
| U04 | Streamlined shell | Printed (2 halves + joiner) or vacuum-formed polycarbonate from the printed buck | - | - | 1 | 3.00 | 3.00 | printed |  | PLA ~150 g: heavy; PETG or Lexan preferred |
| U05 | Telemetry kit | ESP32 DevKit + MPU-6050 + 2 x DS18B20 + voltage divider | - | - | 1 | 25.00 | 25.00 | Amazon.ca |  | Optional; logging only |
| U06 | GPS module | u-blox NEO-M8N (10 Hz) with antenna | - | - | 1 | 25.00 | 25.00 | Amazon.ca |  | Speed measurement |

Printed parts for this build: see the subsystem folders (`stl/`, `step/`); print settings in each subsystem README.

## Intermediate configuration (about $333 CAD)

| Part ID | Component | Description | Dimensions (mm) | Material | Qty | Unit cost (CAD) | Total cost (CAD) | Supplier | Product link | Manufacturing / purchasing notes |
|---|---|---|---|---|---|---|---|---|---|---|
| U01 | Motor | Surpass Hobby KK2845 3800KV sensorless (3.175 mm shaft; M3 at 16/19 mm per listings: MEASURE stock mount) | - | - | 1 | 35.00 | 35.00 | Amazon.ca / HobbyKing | https://hobbyking.com/rocket-surpass-kk2845-5900kv-1-12-14th-scale-waterproof-car-truck-sensorless-brushless-motor.html |  |
| U02 | ESC | Hobbywing QuicRun WP 10BL60 G2 (60 A, 2-3S, waterproof) | - | - | 1 | 70.00 | 70.00 | Hobbywing dealers | https://www.hobbywing.com/en/products/quicrunwp10bl60g2 |  |
| U03 | 3S LiPo pack | 11.1 V 2200 mAh 50C hard case | - | - | 2 | 32.00 | 64.00 | Amazon.ca |  |  |
| U04 | On-road tyres | Belted on-road / speed-run tyres, ~80 mm, on wheels with the stock hex (MEASURE hex size) | - | - | 4 | 9.00 | 36.00 | hobby shop |  | Belted tyres resist ballooning |
| U05 | Pinion + spur | Gearing for ~5.4:1 total in the stock module (MEASURE) | - | - | 1 | 15.00 | 15.00 | DEERC parts / generic |  |  |
| U06 | Motor fan | 30 x 30 x 10 mm 5 V fan + printed clamp | - | - | 1 | 6.00 | 6.00 | Amazon.ca |  |  |
| U07 | Charger + telemetry + GPS | as budget | - | - | 1 | 95.00 | 95.00 |  |  |  |
| U08 | Low-drag shell | printed buck -> vacuum-formed 0.75 mm polycarbonate, or printed PETG | - | - | 1 | 12.00 | 12.00 | printed / Lexan sheet |  |  |

Printed parts for this build: see the subsystem folders (`stl/`, `step/`); print settings in each subsystem README.

## Performance configuration (about $563 CAD)

| Part ID | Component | Description | Dimensions (mm) | Material | Qty | Unit cost (CAD) | Total cost (CAD) | Supplier | Product link | Manufacturing / purchasing notes |
|---|---|---|---|---|---|---|---|---|---|---|
| U01 | Motor | Hobbywing QuicRun 3660SL G2 3700KV (2-3S, 5 mm shaft, ~250 g) | - | - | 1 | 75.00 | 75.00 | Hobbywing dealers | https://www.cmldistribution.co.uk/product/HW30404501/hobbywing-quicrun-3660sl-3700kv-g2-motor-black |  |
| U02 | ESC | Hobbywing EzRun MAX10 G2 80 A (2-3S, 120 g, fan) | - | - | 1 | 110.00 | 110.00 | Hobbywing dealers | https://www.hobbywing.com/en/products/ezrun-max10-g2260 |  |
| U03 | 3S HV LiPo | 11.4 V 3300 mAh 60C HV hard case | - | - | 2 | 55.00 | 110.00 | Amazon.ca |  | Larger tray printed |
| U04 | Motor adapter | Printed PETG/ASA prototype, then aluminium plate (MEASURE both patterns) | - | - | 1 | 15.00 | 15.00 | local machine shop |  |  |
| U05 | Pinion | 5 mm bore pinion in the stock module (MEASURE module) | - | - | 1 | 10.00 | 10.00 |  |  |  |
| U06 | Metal diff gears + CVD/heavy dogbones | Upgrade if available for this chassis; otherwise a purpose-built platform | - | - | 1 | 60.00 | 60.00 | DEERC parts / aftermarket |  | Unverified availability |
| U07 | Balanced belted on-road tyres | ~80 mm, pre-glued, balanced with putty | - | - | 4 | 12.00 | 48.00 | hobby shop |  |  |
| U08 | Shocks / springs | Stiffer springs + thicker oil, lowered ride height 8 mm | - | - | 1 | 25.00 | 25.00 |  |  |  |
| U09 | Charger + telemetry + GPS + teardrop shell + wing |  | - | - | 1 | 110.00 | 110.00 |  |  |  |

Printed parts for this build: see the subsystem folders (`stl/`, `step/`); print settings in each subsystem README.

## Manufactured parts

Printed parts are listed separately in [printed_parts.md](printed_parts.md) / `bom_printed.csv`.

## Compatibility requirements

* ESC: rated for the pack's cell count (2-3S here); LVC and thermal cut-off programmable.
* Motor: shaft diameter matches an available pinion of the stock gear module; mount pattern matches (or adapter).
* Pinion / spur: same module (MEASURE); the motor slot must allow the new centre distance.
* Battery: fits the measured tray with 1 mm clearance; connector matches the ESC; C rating x capacity >= 1.5x ESC limit.
* Tyres / wheels: stock hex size (MEASURE); outside diameter changes the effective ratio.

## Alternatives

* Motor: other 2845 KVs (3100-4400) trade speed for heat; Hobbywing 3652SL (shorter 1/10 can) instead of 3660SL.
* ESC: any 60-80 A 2-3S sensorless car ESC with a programmable LVC and a temperature cut-off.
* Batteries: keep 3S. The verified ESCs / motors here are rated 2-3S; 4S needs a 2-4S ESC (e.g. Hobbywing MAX10 G2S 140A, 2-4S per its listing) **and** a 4S-rated motor, and pushes the drivetrain far beyond its design.
* Shell: vacuum-form 0.75 mm polycarbonate over the printed buck (lighter, safer in a crash than printed PLA).
