#!/usr/bin/env python3
"""Electricity use of the wired e-paper label system, for N labels per month.

Usage:  python3 docs/generate/epaper_power.py            (prints the markdown tables used in docs/EPAPER-SYSTEM.md)
        python3 docs/generate/epaper_power.py --labels 30000 --updates 6 --tariff 12

Every input is listed in ASSUMPTIONS with where it comes from; change them here, not in the docs.
"""
import argparse

# ------------------------------------------------------------------ inputs (sources in the comments)
ASSUMPTIONS = dict(
    bus_v=12.0,             # V on the shelf rail (main box supply)
    # --- one label, idle (all day): currents at 3.3 V pass straight through the linear regulator, so they are
    #     the same current at 12 V
    ldo_iq_ua=2.5,          # µA, HT7533-1 3.3 V regulator quiet current (Holtek datasheet, typ.)
    mcu_sleep_ua=9.0,       # µA, CH32V003 standby, LSI off, 3.3 V (WCH datasheet table 3-8, typ.); wakes on DATA
    epd_sleep_ua=1.0,       # µA, panel in deep sleep (Good Display GDEY0213B74 / GDEY029T94: 1 µA typ, 5 max)
    leak_ua=1.5,            # µA, 2 surge clamps, level-shifter MOSFET, capacitors (estimate)
    # --- one label, one full price update
    refresh_s=3.0,          # s, full refresh (Good Display 2.13"-2.9" datasheets: 3 s; fast 1.5 s, partial 0.3-0.4 s)
    refresh_ma=3.5,         # mA at 3.3 V during refresh (datasheets: 2.13" 3.5 mA, 2.66"/2.7"/2.9" 3.0 mA)
    mcu_active_ma=3.0,      # mA, MCU awake while receiving and drawing (CH32V003 at 24 MHz)
    awake_s=1.5,            # s the MCU is awake per update (it sleeps while the panel refreshes)
    updates_per_day=4.0,    # full refreshes per label per day (price changes + one nightly clean refresh)
    # --- main box (controller), one per rack
    labels_per_box=100,     # labels served by one main box
    box_w=0.6,              # W from the wall per box: ESP32-C3 Wi-Fi connected (~0.33 W at 3.3 V via a buck)
                            # + 12 V adapter no-load loss and efficiency; estimate, measure on the first box
    psu_eff=0.85,           # 12 V adapter efficiency at light load (label share)
    tariff_inr=10.0,        # ₹ per kWh (Indian commercial tariffs are roughly ₹8-12)
    inr_per_usd=88.0,
)

# LED Rev A label for comparison: TM1637 at brightness step 3/8, 6 digits, about 1/3 of segments lit on
# average, 78M05 linear from 12 V. Estimate, not measured: 25-60 mA at 12 V.
LED_MA_RANGE = (25.0, 60.0)


def compute(a, labels):
    h = 24.0
    idle_ua = a['ldo_iq_ua'] + a['mcu_sleep_ua'] + a['epd_sleep_ua'] + a['leak_ua']
    idle_w = idle_ua * 1e-6 * a['bus_v']
    upd_j = a['bus_v'] * (a['refresh_ma'] * a['refresh_s'] + a['mcu_active_ma'] * a['awake_s']) * 1e-3
    upd_wh_day = upd_j * a['updates_per_day'] / 3600.0
    label_wh_day = idle_w * h + upd_wh_day
    label_wall_wh_day = label_wh_day / a['psu_eff']
    boxes = -(-labels // a['labels_per_box'])
    box_wh_day = boxes * a['box_w'] * h
    labels_kwh_month = labels * label_wall_wh_day * 30 / 1000.0
    boxes_kwh_month = box_wh_day * 30 / 1000.0
    total = labels_kwh_month + boxes_kwh_month
    return dict(idle_ua=idle_ua, idle_mw=idle_w * 1000, upd_j=upd_j, label_wh_day=label_wh_day, boxes=boxes,
                labels_kwh_month=labels_kwh_month, boxes_kwh_month=boxes_kwh_month, total_kwh_month=total,
                avg_w=total * 1000 / (30 * h), inr=total * a['tariff_inr'], usd=total * a['tariff_inr'] / a['inr_per_usd'])


def led(a, labels):
    out = []
    for ma in LED_MA_RANGE:
        kwh = labels * a['bus_v'] * ma * 1e-3 * 24 * 30 / 1000.0 / a['psu_eff']
        out.append(kwh)
    return out


def tables(a, labels):
    r = compute(a, labels)
    L = []
    L.append('| Per label | Value |')
    L.append('|---|---|')
    L.append('| Idle current (all day) | %.0f µA at 12 V = %.2f mW |' % (r['idle_ua'], r['idle_mw']))
    L.append('| Energy per full update | %.2f J (%g s refresh at %g mA + MCU %g mA for %g s, at 12 V) |' % (
        r['upd_j'], a['refresh_s'], a['refresh_ma'], a['mcu_active_ma'], a['awake_s']))
    L.append('| Energy per day | %.1f mWh (idle all day + %g updates) |' % (r['label_wh_day'] * 1000, a['updates_per_day']))
    L.append('')
    L.append('| %s labels, one month | kWh | ₹ at ₹%.0f/kWh | $ |' % ('{:,}'.format(labels), a['tariff_inr']))
    L.append('|---|---|---|---|')
    L.append('| Labels (incl. adapter loss) | %.1f | %.0f | %.2f |' % (r['labels_kwh_month'], r['labels_kwh_month'] * a['tariff_inr'],
                                                                   r['labels_kwh_month'] * a['tariff_inr'] / a['inr_per_usd']))
    L.append('| %d main boxes (Wi-Fi on all the time) | %.1f | %.0f | %.2f |' % (r['boxes'], r['boxes_kwh_month'], r['boxes_kwh_month'] * a['tariff_inr'],
                                                                           r['boxes_kwh_month'] * a['tariff_inr'] / a['inr_per_usd']))
    L.append('| **Total** | **%.0f** | **%.0f** | **%.0f** |' % (r['total_kwh_month'], r['inr'], r['usd']))
    L.append('')
    lo, hi = led(a, labels)
    L.append('Average power for the whole system: about **%.0f W**, about as much as %s LED tube lights (20 W each). The main boxes use about %d%% of it; the labels themselves almost nothing.' % (
        r['avg_w'], max(1, round(r['avg_w'] / 20.0)), round(100 * r['boxes_kwh_month'] / r['total_kwh_month'])))
    L.append('')
    L.append('Same method for the LED Rev A label (estimate, %.0f-%.0f mA each at 12 V): %s-%s kWh a month, ₹%s-%s (about $%s-%s) for %s labels.' % (
        LED_MA_RANGE[0], LED_MA_RANGE[1], '{:,.0f}'.format(lo), '{:,.0f}'.format(hi),
        '{:,.0f}'.format(lo * a['tariff_inr']), '{:,.0f}'.format(hi * a['tariff_inr']),
        '{:,.0f}'.format(lo * a['tariff_inr'] / a['inr_per_usd']), '{:,.0f}'.format(hi * a['tariff_inr'] / a['inr_per_usd']), '{:,}'.format(labels)))
    return '\n'.join(L), r


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--labels', type=int, default=10000)
    ap.add_argument('--updates', type=float, default=None)
    ap.add_argument('--tariff', type=float, default=None)
    o = ap.parse_args()
    a = dict(ASSUMPTIONS)
    if o.updates is not None: a['updates_per_day'] = o.updates
    if o.tariff is not None: a['tariff_inr'] = o.tariff
    t, _ = tables(a, o.labels)
    print(t)
