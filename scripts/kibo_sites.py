#!/usr/bin/env python3
"""
The Kibo site each brand's shipments live under, and the lookup that uses it.

A wrong x-vol-site scopes a filtered query to a site holding none of the order's
shipments, and Kibo answers 200 with an empty page — which reads exactly like
"this order has no shipments". So the site matters as much as the tenant.

This used to live in scripts/reconcile_cancellations.py, next to the only two
callers. That worker moved to the **shipments_resolver** repository and took a
copy of this map with it, so the map now exists twice:

    this file                                 read by scripts/build_ko_monitoring.py
    shipments_resolver, reconcile_cancellations.py   BRAND_KIBO_SITES

A brand added to one has to be added to the other, and to BRAND_KIBO_CONFIG in
shipments_resolver if that is still in use. The tenant half of the pair is
BRAND_TENANTS in scripts/process_warehouse_cancellations.py, which is still
shared by import.
"""
from __future__ import annotations

import sys
from pathlib import Path
from typing import Dict, Tuple

sys.path.insert(0, str(Path(__file__).resolve().parent))
from process_warehouse_cancellations import brand_prefix  # noqa: E402

BRAND_KIBO_SITES: Dict[str, str] = {
    "DG": "49791", "LN": "49801", "MO": "53100", "SC": "53620", "CO": "53190",
    "RC": "53192", "WL": "53613", "SW": "52246", "CA": "53602", "HB": "60955",
    "BA": "53088", "CV": "60958", "OW": "53145", "RL": "53145", "VW": "53605",
    "FA": "53605", "DJ": "53592", "AT": "53155", "LA": "53157", "CL": "53139",
    "PL": "53139", "HE": "53148", "FE": "53097", "CR": "53095", "EF": "53166",
    "FO": "53163", "PJ": "53179", "TM": "53493", "FU": "53493", "VE": "53636",
    "ZH": "53636", "WF": "53636", "BO": "54979", "MA": "55105", "FL": "55105",
    "PA": "55105", "AL": "55105", "BB": "54981",
}


def tenant_and_site(shipment_order_number: str, tenant_map: Dict[str, str],
                    default_tenant: str, default_site: str) -> Tuple[str, str, str]:
    """(tenantId, siteId, error) for a shipmentOrderNumber's brand prefix."""
    prefix = brand_prefix(shipment_order_number)
    tenant = tenant_map.get(prefix, "") or default_tenant
    site = BRAND_KIBO_SITES.get(prefix, "") or default_site
    if not tenant:
        return "", "", (f"no Kibo tenant for brand prefix '{prefix or '?'}': add it to "
                        "KIBO_TENANT_MAP or set --default-tenant-id")
    return tenant, site, ""
