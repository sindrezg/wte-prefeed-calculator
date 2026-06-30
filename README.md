# Waste-to-Energy Pre-FEED Calculator

A first-principles Python tool for rapid waste-to-energy plant pre-FEED screening.
Covers thermal mass balance, power/heat output, residue quantities, CAPEX, and break-even gate fee.

No dependencies. No sign-up. Pure physics.

## What it covers

Given: waste input (kt/yr), LHV (MJ/kg), technology, operating hours, energy prices  
Outputs: electricity/heat production, residue streams, CAPEX range, and the break-even gate fee

## Supported technologies

| Technology | Scale | TRL |
|---|---|---|
| `mass_burn` — Moving grate mass burn | 30–800 kt/yr | 9 (mature) |
| `rdf_fluidised` — RDF/SRF fluidised bed | 15–200 kt/yr | 9 |
| `gasification` — Gasification → power | 5–100 kt/yr | 7–8 |
| `anaerobic` — Anaerobic digestion → CHP | 5–200 kt/yr | 9 |

## Usage

```bash
python wte_prefeed.py --waste_kt_yr 100 --lhv 10.0 --tech mass_burn
```

All parameters with defaults:

```bash
python wte_prefeed.py \
  --waste_kt_yr 100      \  # Waste input (kt/yr)
  --lhv 10.0             \  # Lower Heating Value (MJ/kg). Typical MSW: 8–12 MJ/kg
  --tech mass_burn       \  # Technology (see table above)
  --hours 8000           \  # Operating hours/yr
  --elec_price 80.0      \  # Electricity price (€/MWh)
  --heat_price 40.0      \  # District heat price (€/MWh_th). Set to 0 if no heat off-take
  --residue_cost 120.0   \  # Residue disposal (€/t). Landfill or treatment
  --wacc 0.07            \  # WACC (decimal)
  --lifetime 25             # Project lifetime (yr)
```

## Example output

```
==========================================================
  WtE Pre-FEED Screening — Mass Burn (Moving Grate)
==========================================================
  Waste input:          100 kt/yr  (10.0 MJ/kg LHV)
  Operating hours:      8,000 h/yr

  --- Energy outputs ---
  Electricity:          57 GWh/yr  (7.1 MW avg)
  Specific power out:   569 kWh/t waste
  District heat:        102 GWh_th/yr  (if connected)

  --- Residues ---
  Bottom ash:           22 kt/yr  (22%)
  Fly ash + APC:        7.5 kt/yr  (7.5%)

  --- Economics ---
  Total CAPEX range:    €35M – €55M  (±30%, Class 5)
  CAPEX annuity:        €3.9M/yr  (WACC 7%, 25yr)
  Fixed OPEX:           €2.0M/yr
  Electricity revenue:  €4.6M/yr  (@€80/MWh)
  Heat revenue:         €4.1M/yr  (@€40/MWh)
  Residue disposal:     €3.5M/yr  (@€120/t)

  Break-even gate fee:  €7.7/t
  Verdict:              Strong — below typical EU landfill gate fee (€80–120/t)
==========================================================
```

**Key insight from this example:** with district heat off-take, the break-even gate fee
drops to €7.7/t — far below the landfill ceiling (€80–120/t in most EU markets).
Without district heat (`--heat_price 0`), the gate fee rises to ~€49/t — still viable.
This is why district heat contracts are often the critical bankability factor.

## Physics basis

- Thermal balance: LHV-based combustion, boiler efficiency 80–85% (technology-dependent)
- Power output: Rankine cycle efficiency 22–30% (net electrical, technology-dependent)
- Heat recovery: 60% of available thermal after power generation
- Residues: technology-specific bottom ash, fly ash, APC fractions (calibrated to IED BAT conclusions)
- CAPEX: €/annual tonne ranges from 2023–2025 European EPC tender data
- Break-even gate fee: (Annuity + Fixed OPEX + Residue cost − Energy revenues) / Annual waste input

## Limitations

- ±30% CAPEX accuracy (AACE Class 5)
- Does not cover: Gaussian plume dispersion, air quality permitting, HAZOP, P&ID
- Variable OPEX (labour, maintenance contracts, consumables) is approximated as fixed % of CAPEX
- No seasonal LHV variation modelling — use P10/P50/P90 LHV scenarios manually

## For full feasibility studies

For bankable pre-FEED with regulatory assessment, air quality modelling, multi-scenario DCF,
and technology selection across 78 reactor architectures:

→ **[aidevo.ai](https://aidevo.ai)** — Aidevo Waste-to-Energy Feasibility Engine

## License

MIT — use freely, cite if useful.
