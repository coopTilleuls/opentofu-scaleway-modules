"""Arrêt / redémarrage programmé des pools d'un cluster Kapsule.

Appelée par deux triggers cron Scaleway (UTC), avec {"action": "stop"} ou {"action": "start"} :
la planification est entièrement portée par les triggers, la fonction agit à chaque appel.

Arrêt : chaque pool passe à autoscaling=false, size=0, min_size=0 ; les pools de veille passent à
size=1 (Kapsule refuse un cluster sans aucun node). Les valeurs d'origine (size, min_size,
max_size, autoscaling) sont sauvegardées dans un tag du pool, relu au redémarrage : la fonction
n'a aucun état propre. Kapsule vide ensuite les nodes par éviction, qui respecte les
PodDisruptionBudgets : faute de place pour les pods, ce drain resterait bloqué. La fonction supprime
donc elle-même les pods des nodes en cours de vidage (cf. drain_stopped_nodes).

Aucune dépendance hors bibliothèque standard (pas de packaging à gérer).
"""

import base64
import json
import os
import re
import ssl
import time
import urllib.error
import urllib.parse
import urllib.request

API_URL = "https://api.scaleway.com/k8s/v1/regions/{region}"
SAVED_TAG_PREFIX = "pool-scheduler-saved="
# Marge avant le timeout de la fonction (900 s, cf. main.tf) pour la boucle de vidage des nodes.
DEADLINE_SECONDS = 840
DRAIN_POLL_SECONDS = 30


def api(method, url, body=None):
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(url, data=data, method=method)
    req.add_header("X-Auth-Token", os.environ["SCW_SECRET_KEY"])
    req.add_header("Content-Type", "application/json")
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read() or b"{}")


def list_all(base, cluster_id, kind):
    items, page = [], 1
    while True:
        res = api("GET", f"{base}/clusters/{cluster_id}/{kind}?page={page}&page_size=100")
        items += res.get(kind, [])
        if len(items) >= res.get("total_count", 0) or not res.get(kind):
            return items
        page += 1


def list_pools(base, cluster_id):
    return list_all(base, cluster_id, "pools")


def kube_client(base, cluster_id):
    """Client minimal de l'API Kubernetes du cluster.

    Avec l'IAM Kapsule, la clé API de la fonction sert de jeton bearer : `KubernetesFullAccess`
    la place dans le groupe `scaleway:cluster-write`, qui peut supprimer des pods. Le kubeconfig
    ne sert qu'à lire l'URL de l'API et son CA.
    """
    kubeconfig = base64.b64decode(api("GET", f"{base}/clusters/{cluster_id}/kubeconfig")["content"]).decode()

    def field(name):
        return re.search(rf"^\s*{name}:\s*\"?([^\s\"]+)", kubeconfig, re.M).group(1)

    server = field("server")
    context = ssl.create_default_context(cadata=base64.b64decode(field("certificate-authority-data")).decode())

    def kube(method, path):
        req = urllib.request.Request(server + path, method=method)
        req.add_header("Authorization", f"Bearer {os.environ['SCW_SECRET_KEY']}")
        with urllib.request.urlopen(req, timeout=30, context=context) as resp:
            return json.loads(resp.read() or b"{}")

    return kube


def delete_pods(kube, node_name, dry_run):
    """Supprime les pods d'un node en cours de vidage, hors DaemonSets et pods statiques.

    Une suppression directe, contrairement à l'éviction du drain Kapsule, ignore les
    PodDisruptionBudgets. Un node pas encore cordonné est laissé de côté : ses pods pourraient y
    être replanifiés. Renvoie le nombre de pods supprimés.
    """
    try:
        node = kube("GET", f"/api/v1/nodes/{node_name}")
    except urllib.error.HTTPError as e:
        if e.code == 404:
            return 0
        raise
    if not dry_run and not node.get("spec", {}).get("unschedulable"):
        return 0

    selector = urllib.parse.quote(f"spec.nodeName={node_name}")
    deleted = 0
    for pod in kube("GET", f"/api/v1/pods?fieldSelector={selector}").get("items", []):
        meta = pod["metadata"]
        if meta.get("deletionTimestamp"):
            continue
        if any(o.get("kind") == "DaemonSet" for o in meta.get("ownerReferences", [])):
            continue
        if "kubernetes.io/config.mirror" in meta.get("annotations", {}):
            continue
        print(f"{'[dry-run] ' if dry_run else ''}node {node_name}: suppression du pod {meta['namespace']}/{meta['name']}")
        deleted += 1
        if dry_run:
            continue
        try:
            kube("DELETE", f"/api/v1/namespaces/{meta['namespace']}/pods/{meta['name']}")
        except urllib.error.HTTPError as e:
            if e.code != 404:
                raise
    return deleted


def drain_stopped_nodes(base, cluster_id, standby_ids, deadline, dry_run):
    """Débloque le drain Kapsule des nodes des pools arrêtés.

    Kapsule vide un node par éviction, et l'éviction respecte les PodDisruptionBudgets. Pendant
    l'arrêt, les pods n'ont nulle part où aller (node de veille plein ou tainté) : tout PDB tombe
    à 0 interruption autorisée, et un PDB `minAvailable: 1` sur une seule réplique bloque de toute
    façon. Le node resterait alors indéfiniment en `deleting`. La fonction supprime donc les pods
    elle-même, jusqu'à ce qu'il ne reste que les nodes de veille ou que le délai soit écoulé.
    """
    kube = kube_client(base, cluster_id)
    while True:
        nodes = [n for n in list_all(base, cluster_id, "nodes") if n["pool_id"] not in standby_ids]
        if not nodes:
            print("plus aucun node hors pools de veille")
            return
        for node in nodes:
            delete_pods(kube, node["name"], dry_run)
        if dry_run:
            return
        if time.time() + DRAIN_POLL_SECONDS > deadline:
            names = ", ".join(f"{n['name']} ({n['status']})" for n in nodes)
            print(f"délai écoulé, nodes encore présents : {names}")
            return
        time.sleep(DRAIN_POLL_SECONDS)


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


def run(action, cluster_id, region, standby_ids, dry_run, deadline):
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
        # Aussi pour un pool déjà arrêté : relancer `stop` débloque un drain resté coincé.
        try:
            drain_stopped_nodes(base, cluster_id, standby_ids, deadline, dry_run)
        except Exception as e:  # noqa: BLE001
            errors.append(f"vidage des nodes : {e}")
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
    deadline = time.time() + DEADLINE_SECONDS
    body = event.get("body") or "{}"
    args = json.loads(body) if isinstance(body, str) else body

    action = args.get("action")
    if action not in ("stop", "start"):
        return {"statusCode": 400, "body": f"action inconnue : {action}"}

    cluster_id = os.environ["CLUSTER_ID"]
    region = os.environ["REGION"]
    standby_ids = [i for i in os.environ.get("STANDBY_POOL_IDS", "").split(",") if i]
    dry_run = os.environ.get("DRY_RUN", "false") == "true"

    print(f"{action} du cluster {cluster_id}, dry_run={dry_run}")
    try:
        run(action, cluster_id, region, standby_ids, dry_run, deadline)
    except Exception as e:  # noqa: BLE001
        print(f"ERREUR : {e}")
        return {"statusCode": 500, "body": str(e)}
    return {"statusCode": 200, "body": f"{action} terminé"}
