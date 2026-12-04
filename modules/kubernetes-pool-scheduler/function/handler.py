"""Arrêt / redémarrage programmé des pools d'un cluster Kapsule.

Appelée toutes les heures par deux triggers cron Scaleway (UTC, sans notion de fuseau) : la
fonction ne fait quelque chose que si l'heure de Paris courante correspond à celle demandée dans
les arguments du trigger (gestion heure d'été / heure d'hiver comprise).

Arrêt : chaque pool passe à autoscaling=false, size=0, min_size=0 ; les pools de veille passent à
size=1 (Kapsule refuse un cluster sans aucun node). Les valeurs d'origine (size, min_size,
max_size, autoscaling) sont sauvegardées dans un tag du pool, relu au redémarrage : la fonction
n'a aucun état propre.

Aucune dépendance hors bibliothèque standard (pas de packaging à gérer).
"""

import json
import os
import time
import urllib.error
import urllib.request
from datetime import datetime, timedelta, timezone

API_URL = "https://api.scaleway.com/k8s/v1/regions/{region}"
SAVED_TAG_PREFIX = "pool-scheduler-saved="
DAYS = {"mon": 1, "tue": 2, "wed": 3, "thu": 4, "fri": 5, "sat": 6, "sun": 7}


def paris_now(utc=None):
    """Heure de Paris sans tzdata (absente ou non garantie dans le runtime) : règle UE, heure
    d'été du dernier dimanche de mars 01:00 UTC au dernier dimanche d'octobre 01:00 UTC."""
    utc = utc or datetime.now(timezone.utc)

    def last_sunday_1h_utc(month):
        d = datetime(utc.year, month, 31, 1, 0, tzinfo=timezone.utc)
        return d - timedelta(days=(d.weekday() + 1) % 7)

    summer = last_sunday_1h_utc(3) <= utc < last_sunday_1h_utc(10)
    return utc + timedelta(hours=2 if summer else 1)


def api(method, url, body=None):
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(url, data=data, method=method)
    req.add_header("X-Auth-Token", os.environ["SCW_SECRET_KEY"])
    req.add_header("Content-Type", "application/json")
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read() or b"{}")


def list_pools(base, cluster_id):
    pools, page = [], 1
    while True:
        res = api("GET", f"{base}/clusters/{cluster_id}/pools?page={page}&page_size=100")
        pools += res.get("pools", [])
        if len(pools) >= res.get("total_count", 0) or not res.get("pools"):
            return pools
        page += 1


def saved_state(pool):
    for tag in pool.get("tags", []):
        if tag.startswith(SAVED_TAG_PREFIX):
            values = dict(kv.split(":", 1) for kv in tag[len(SAVED_TAG_PREFIX):].split("/"))
            return {
                "size": int(values["size"]),
                "min_size": int(values["min"]),
                "max_size": int(values["max"]),
                "autoscaling": values["autoscaling"] == "true",
            }
    return None


def stop_body(pool, standby):
    saved = (
        f"{SAVED_TAG_PREFIX}size:{pool['size']}/min:{pool['min_size']}"
        f"/max:{pool['max_size']}/autoscaling:{str(pool['autoscaling']).lower()}"
    )
    return {
        "autoscaling": False,
        "size": 1 if standby else 0,
        "min_size": 0,
        "max_size": max(pool["max_size"], 1),
        "tags": pool.get("tags", []) + [saved],
    }


def start_body(pool, saved):
    return {
        "autoscaling": saved["autoscaling"],
        "size": saved["size"],
        "min_size": saved["min_size"],
        "max_size": saved["max_size"],
        "tags": [t for t in pool.get("tags", []) if not t.startswith(SAVED_TAG_PREFIX)],
    }


def update_pool(base, pool, body, dry_run):
    print(f"{'[dry-run] ' if dry_run else ''}pool {pool['name']} ({pool['id']}): {json.dumps(body)}")
    if dry_run:
        return
    # Un pool en cours de scaling/upgrade peut refuser la mise à jour : quelques essais espacés.
    for attempt in range(1, 4):
        try:
            api("PATCH", f"{base}/pools/{pool['id']}", body)
            return
        except urllib.error.HTTPError as e:
            detail = e.read().decode(errors="replace")
            if attempt == 3:
                raise RuntimeError(f"pool {pool['name']}: HTTP {e.code} {detail}") from e
            print(f"pool {pool['name']}: HTTP {e.code} {detail}, nouvel essai dans 20s")
            time.sleep(20)


def run(action, cluster_id, region, standby_ids, dry_run):
    base = API_URL.format(region=region)
    pools = list_pools(base, cluster_id)
    unknown = set(standby_ids) - {p["id"] for p in pools}
    if unknown:
        raise RuntimeError(f"pools de veille introuvables dans le cluster : {sorted(unknown)}")

    errors = []
    if action == "stop":
        # Les pools de veille d'abord, pour qu'il reste toujours au moins un node demandé.
        ordered = sorted(pools, key=lambda p: p["id"] not in standby_ids)
        for pool in ordered:
            if saved_state(pool):
                print(f"pool {pool['name']}: déjà arrêté, ignoré")
                continue
            try:
                update_pool(base, pool, stop_body(pool, pool["id"] in standby_ids), dry_run)
            except Exception as e:  # noqa: BLE001 - on traite les autres pools quand même
                errors.append(str(e))
    else:
        # Les pools de veille en dernier (symétrique de l'arrêt).
        ordered = sorted(pools, key=lambda p: p["id"] in standby_ids)
        for pool in ordered:
            saved = saved_state(pool)
            if not saved:
                print(f"pool {pool['name']}: pas d'état sauvegardé, ignoré")
                continue
            try:
                update_pool(base, pool, start_body(pool, saved), dry_run)
            except Exception as e:  # noqa: BLE001
                errors.append(str(e))

    if errors:
        raise RuntimeError("; ".join(errors))


def handle(event, context):
    body = event.get("body") or "{}"
    args = json.loads(body) if isinstance(body, str) else body

    action = args["action"]
    if action not in ("stop", "start"):
        return {"statusCode": 400, "body": f"action inconnue : {action}"}

    now = paris_now()
    if not args.get("force"):
        hour = int(args["time"].split(":")[0])
        days = [DAYS[d] for d in args["days"]]
        if now.hour != hour or now.isoweekday() not in days:
            return {"statusCode": 200, "body": f"{action}: rien à faire à {now:%a %H:%M} (Paris)"}

    cluster_id = os.environ["CLUSTER_ID"]
    region = os.environ["REGION"]
    standby_ids = [i for i in os.environ.get("STANDBY_POOL_IDS", "").split(",") if i]
    dry_run = os.environ.get("DRY_RUN", "false") == "true"

    print(f"{action} du cluster {cluster_id} à {now:%a %H:%M} (Paris), dry_run={dry_run}")
    try:
        run(action, cluster_id, region, standby_ids, dry_run)
    except Exception as e:  # noqa: BLE001
        print(f"ERREUR : {e}")
        return {"statusCode": 500, "body": str(e)}
    return {"statusCode": 200, "body": f"{action} terminé"}
