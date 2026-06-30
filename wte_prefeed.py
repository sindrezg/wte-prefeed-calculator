"""
Waste-to-Energy Pre-FEED Calculator — first-principles screening tool
Covers: thermal mass balance, power/heat output, CAPEX, gate fee break-even
For full feasibility: aidevo.ai (Aidevo Waste-to-Energy Engine)
"""

import argparse
import math

TECHNOLOGIES = {
    "mass_burn": {
        "label": "Mass Burn (Moving Grate)",
        "boiler_eff": 0.82,
        "power_eff": 0.25,
        "bottom_ash_frac": 0.22,
        "fly_ash_frac": 0.04,
        "apc_residue_frac": 0.035,
        "capex_per_t_yr": (350, 550),   # €/(annual tonne capacity)
        "opex_fixed_frac": 0.045,       # fraction of CAPEX/yr
        "min_scale_kt": 30,
        "max_scale_kt": 800,
    },
    "rdf_fluidised": {
        "label": "RDF/SRF Fluidised Bed",
        "boiler_eff": 0.84,
        "power_eff": 0.27,
        "bottom_ash_frac": 0.12,
        "fly_ash_frac": 0.06,
        "apc_residue_frac": 0.04,
        "capex_per_t_yr": (280, 480),
        "opex_fixed_frac": 0.04,
        "min_scale_kt": 15,
        "max_scale_kt": 200,
    },
    "gasification": {
        "label": "Gasification (syngas → power)",
        "boiler_eff": 0.75,
        "power_eff": 0.30,
        "bottom_ash_frac": 0.08,
        "fly_ash_frac": 0.05,
        "apc_residue_frac": 0.03,
        "capex_per_t_yr": (450, 750),
        "opex_fixed_frac": 0.055,
        "min_scale_kt": 5,
        "max_scale_kt": 100,
    },
    "anaerobic": {
        "label": "Anaerobic Digestion (biogas → CHP)",
        "boiler_eff": 0.65,
        "power_eff": 0.38,   # CHP electrical efficiency from biogas
        "bottom_ash_frac": 0.0,
        "fly_ash_frac": 0.0,
        "apc_residue_frac": 0.0,
        "capex_per_t_yr": (150, 280),
        "opex_fixed_frac": 0.05,
        "min_scale_kt": 5,
        "max_scale_kt": 200,
    },
}

def run_calc(
    waste_kt_yr, lhv_mj_kg, tech, hours_yr,
    elec_price_eur_mwh, heat_price_eur_mwh,
    residue_cost_eur_t, wacc, lifetime
):
    t = TECHNOLOGIES[tech]
    waste_t_yr = waste_kt_yr * 1000
    waste_kg_yr = waste_t_yr * 1000

    # --- Thermal energy in ---
    energy_in_mj = waste_kg_yr * lhv_mj_kg
    energy_in_mwh = energy_in_mj / 3600

    # --- Power output ---
    power_mwhe_yr = energy_in_mwh * t["boiler_eff"] * t["power_eff"]
    heat_mwht_yr  = energy_in_mwh * t["boiler_eff"] * (1 - t["power_eff"]) * 0.6  # 60% heat recovery

    # --- Average electrical capacity ---
    avg_power_mw = power_mwhe_yr / hours_yr

    # --- Mass outputs ---
    bottom_ash_t = waste_t_yr * t["bottom_ash_frac"]
    fly_ash_t    = waste_t_yr * t["fly_ash_frac"]
    apc_t        = waste_t_yr * t["apc_residue_frac"]
    total_residue_t = bottom_ash_t + fly_ash_t + apc_t

    # --- CAPEX ---
    capex_lo = waste_t_yr * t["capex_per_t_yr"][0]
    capex_hi = waste_t_yr * t["capex_per_t_yr"][1]
    capex_mid = (capex_lo + capex_hi) / 2

    # --- Annuity ---
    annuity = capex_mid * wacc / (1 - (1 + wacc) ** -lifetime)
    opex_fixed = capex_mid * t["opex_fixed_frac"]

    # --- Revenue ---
    elec_rev  = power_mwhe_yr * elec_price_eur_mwh
    heat_rev  = heat_mwht_yr  * heat_price_eur_mwh
    residue_cost = total_residue_t * residue_cost_eur_t

    # --- Break-even gate fee ---
    net_cost_yr = annuity + opex_fixed + residue_cost - elec_rev - heat_rev
    gate_fee_break_even = net_cost_yr / waste_t_yr

    # --- Specific energy output ---
    spec_power_kwh_per_t = (power_mwhe_yr * 1000) / waste_t_yr

    print(f"\n{'='*58}")
    print(f"  WtE Pre-FEED Screening — {t['label']}")
    print(f"{'='*58}")
    print(f"  Waste input:          {waste_kt_yr:,.0f} kt/yr  ({lhv_mj_kg} MJ/kg LHV)")
    print(f"  Operating hours:      {hours_yr:,} h/yr")
    print(f"\n  --- Energy outputs ---")
    print(f"  Electricity:          {power_mwhe_yr/1000:,.0f} GWh/yr  ({avg_power_mw:.1f} MW avg)")
    print(f"  Specific power out:   {spec_power_kwh_per_t:.0f} kWh/t waste")
    print(f"  District heat:        {heat_mwht_yr/1000:,.0f} GWh_th/yr  (if connected)")
    print(f"\n  --- Residues ---")
    print(f"  Bottom ash:           {bottom_ash_t/1000:,.0f} kt/yr  ({t['bottom_ash_frac']*100:.0f}%)")
    print(f"  Fly ash + APC:        {(fly_ash_t+apc_t)/1000:,.1f} kt/yr  ({(t['fly_ash_frac']+t['apc_residue_frac'])*100:.1f}%)")
    print(f"\n  --- Economics ---")
    print(f"  Total CAPEX range:    €{capex_lo/1e6:.0f}M – €{capex_hi/1e6:.0f}M  (±30%, Class 5)")
    print(f"  CAPEX annuity:        €{annuity/1e6:.1f}M/yr  (WACC {wacc*100:.0f}%, {lifetime}yr)")
    print(f"  Fixed OPEX:           €{opex_fixed/1e6:.1f}M/yr")
    print(f"  Electricity revenue:  €{elec_rev/1e6:.1f}M/yr  (@€{elec_price_eur_mwh}/MWh)")
    print(f"  Heat revenue:         €{heat_rev/1e6:.1f}M/yr  (@€{heat_price_eur_mwh}/MWh)")
    print(f"  Residue disposal:     €{residue_cost/1e6:.1f}M/yr  (@€{residue_cost_eur_t}/t)")
    print(f"\n  Break-even gate fee:  €{gate_fee_break_even:.1f}/t")
    if gate_fee_break_even < 80:
        verdict = "Strong — below typical EU landfill gate fee (€80–120/t)"
    elif gate_fee_break_even < 130:
        verdict = "Viable — within typical EU WtE gate fee range"
    elif gate_fee_break_even < 200:
        verdict = "Marginal — above landfill in most regions, review assumptions"
    else:
        verdict = "Not viable at these parameters — review scale, technology, or costs"
    print(f"  Verdict:              {verdict}")
    print(f"\n  ⚠  Class 5 estimate (±30%). For bankable feasibility:")
    print(f"     → aidevo.ai (Aidevo Waste-to-Energy Engine)")
    print(f"{'='*58}\n")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Waste-to-Energy pre-FEED screening calculator")
    parser.add_argument("--waste_kt_yr",  type=float, default=100,       help="Waste input (kt/yr)")
    parser.add_argument("--lhv",          type=float, default=10.0,      help="Lower Heating Value (MJ/kg)")
    parser.add_argument("--tech",         choices=list(TECHNOLOGIES.keys()), default="mass_burn")
    parser.add_argument("--hours",        type=float, default=8000,      help="Operating hours/yr")
    parser.add_argument("--elec_price",   type=float, default=80.0,      help="Electricity price (€/MWh)")
    parser.add_argument("--heat_price",   type=float, default=40.0,      help="District heat price (€/MWh_th)")
    parser.add_argument("--residue_cost", type=float, default=120.0,     help="Residue disposal cost (€/t)")
    parser.add_argument("--wacc",         type=float, default=0.07,      help="WACC (decimal)")
    parser.add_argument("--lifetime",     type=int,   default=25,        help="Project lifetime (yr)")
    args = parser.parse_args()
    run_calc(args.waste_kt_yr, args.lhv, args.tech, args.hours,
             args.elec_price, args.heat_price, args.residue_cost,
             args.wacc, args.lifetime)
