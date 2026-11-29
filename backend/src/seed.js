import { hashPassword } from './password.js'

/**
 * Seed data for the TRL 4 lab environment.
 * Project figures are ILLUSTRATIVE ballpark values (BRS RULE-5) — not investment advice.
 */
export function seedState() {
  const users = [
    {
      id: 'usr-demo01',
      email: 'demo@shasta.ir',
      displayName: 'Demo Investor',
      role: 'investor',
      passwordHash: hashPassword('Demo1234!'),
      createdAt: '2026-01-15T08:00:00.000Z'
    },
    {
      id: 'usr-analyst1',
      email: 'analyst@shasta.ir',
      displayName: 'Desk Analyst',
      role: 'analyst',
      passwordHash: hashPassword('Analyst1234!'),
      createdAt: '2026-01-15T08:00:00.000Z'
    },
    {
      id: 'usr-admin01',
      email: 'admin@shasta.ir',
      displayName: 'Platform Admin',
      role: 'admin',
      passwordHash: hashPassword('Admin1234!'),
      createdAt: '2026-01-15T08:00:00.000Z'
    }
  ]

  const projects = [
    {
      id: 'prj-meh-01',
      code: 'MEH-1650-ASL',
      name: 'Assaluyeh Methanol Expansion',
      product: 'methanol',
      region: 'Assaluyeh',
      feedstock: 'Natural gas (South Pars)',
      capacityKtpa: 1650,
      capexMusd: 850,
      opexPctRevenue: 52,
      basePriceUsdT: 330,
      lifetimeYears: 20,
      trl: 9,
      status: 'feasibility',
      emissionsKgCo2PerTon: 320,
      rampup: { 1: 0.6, 2: 0.85, steady: 0.95 },
      description:
        'World-scale methanol train in the South Pars special zone. Gas feed secured via mainline trunk; product targeted at export swaps into China and India. Proven Lurgi-type technology (TRL 9).'
    },
    {
      id: 'prj-eth-01',
      code: 'ETH-1000-MHS',
      name: 'Mahshahr Ethylene Cracker',
      product: 'ethylene',
      region: 'Mahshahr',
      feedstock: 'Naphtha / LPG mixed feed',
      capacityKtpa: 1000,
      capexMusd: 1200,
      opexPctRevenue: 58,
      basePriceUsdT: 950,
      lifetimeYears: 20,
      trl: 9,
      status: 'engineering',
      emissionsKgCo2PerTon: 850,
      rampup: { 1: 0.6, 2: 0.85, steady: 0.95 },
      description:
        'Mixed-feed steam cracker feeding downstream PE/PP chains in the Mahshahr petzone. Flexible naphtha/LPG slate hedges feedstock seasonality. Mature licensed technology (TRL 9).'
    },
    {
      id: 'prj-pet-01',
      code: 'PET-600-TBZ',
      name: 'Tabriz PET Chain',
      product: 'pet',
      region: 'Tabriz',
      feedstock: 'PTA + MEG',
      capacityKtpa: 600,
      capexMusd: 420,
      opexPctRevenue: 62,
      basePriceUsdT: 1050,
      lifetimeYears: 20,
      trl: 9,
      status: 'concept',
      emissionsKgCo2PerTon: 640,
      rampup: { 1: 0.6, 2: 0.85, steady: 0.95 },
      description:
        'Bottle-grade PET line serving regional packaging converters. Downstream integration with existing polyester assets in the northwest cluster.'
    },
    {
      id: 'prj-ure-01',
      code: 'URE-500-SHZ',
      name: 'Shiraz Urea & Ammonia Complex',
      product: 'urea',
      region: 'Shiraz',
      feedstock: 'Natural gas',
      capacityKtpa: 500,
      capexMusd: 520,
      opexPctRevenue: 60,
      basePriceUsdT: 420,
      lifetimeYears: 20,
      trl: 9,
      status: 'feasibility',
      emissionsKgCo2PerTon: 590,
      rampup: { 1: 0.6, 2: 0.85, steady: 0.95 },
      description:
        'Ammonia-urea complex for domestic fertilizer security and export surplus. Established Kellogg-type synthesis loop (TRL 9).'
    },
    {
      id: 'prj-pcm-01',
      code: 'PCM-080-THR',
      name: 'Tehran Polymer Compounding Plant',
      product: 'polymer-compound',
      region: 'Tehran',
      feedstock: 'PE / PP resins',
      capacityKtpa: 80,
      capexMusd: 65,
      opexPctRevenue: 55,
      basePriceUsdT: 1800,
      lifetimeYears: 15,
      trl: 8,
      status: 'engineering',
      emissionsKgCo2PerTon: 210,
      rampup: { 1: 0.65, 2: 0.9, steady: 0.95 },
      description:
        'Compounding line for automotive and cable-grade masterbatch near the customer cluster. Low CAPEX, fast build, high margin niche (TRL 8).'
    },
    {
      id: 'prj-mtb-01',
      code: 'MTB-300-BIM',
      name: 'Bandar Imam MTBE Upgrade',
      product: 'mtbe',
      region: 'Bandar Imam',
      feedstock: 'Isobutylene + Methanol',
      capacityKtpa: 300,
      capexMusd: 310,
      opexPctRevenue: 57,
      basePriceUsdT: 780,
      lifetimeYears: 20,
      trl: 9,
      status: 'concept',
      emissionsKgCo2PerTon: 430,
      rampup: { 1: 0.6, 2: 0.85, steady: 0.95 },
      description:
        'MTBE unit revamp leveraging existing C4 streams at the coastal complex; octane blendstock for regional gasoline pools.'
    },
    {
      id: 'prj-btx-01',
      code: 'BTX-450-MHS',
      name: 'Mahshahr BTX Aromatics Unit',
      product: 'btx',
      region: 'Mahshahr',
      feedstock: 'Naphtha',
      capacityKtpa: 450,
      capexMusd: 540,
      opexPctRevenue: 61,
      basePriceUsdT: 890,
      lifetimeYears: 20,
      trl: 8,
      status: 'concept',
      emissionsKgCo2PerTon: 520,
      rampup: { 1: 0.6, 2: 0.85, steady: 0.95 },
      description:
        'Aromatics complex (benzene/toluene/xylene split) completing the Mahshahr chain and feeding PTA upstream demand (TRL 8).'
    },
    {
      id: 'prj-gme-01',
      code: 'GME-020-ASL',
      name: 'Assaluyeh Green Methanol Pilot',
      product: 'green-methanol',
      region: 'Assaluyeh',
      feedstock: 'Captured CO2 + renewable H2',
      capacityKtpa: 20,
      capexMusd: 95,
      opexPctRevenue: 68,
      basePriceUsdT: 650,
      lifetimeYears: 15,
      trl: 5,
      status: 'concept',
      emissionsKgCo2PerTon: 60,
      rampup: { 1: 0.5, 2: 0.8, steady: 0.9 },
      description:
        'CCU-based e-methanol pilot validating CO2-to-methanol synthesis with electrolytic hydrogen at flare-recovery scale. Early route — technology risk explicitly tracked at TRL 5.'
    }
  ]

  return { users, projects, watchlists: {} }
}
