# kubernetes-pool-scheduler

Arrête les pools de nodes d'un cluster Kapsule le soir et le week-end, et les redémarre le matin,
pour réduire le coût de compute d'un cluster hors production (préprod, recette...). Scaleway ne
propose pas cette fonctionnalité nativement.

Le module crée :

- une fonction Scaleway (Python, sans dépendance hors bibliothèque standard) qui pilote les pools
  via l'API Kapsule ;
- deux triggers cron (`stop` et `start`) ;
- une application IAM dédiée, avec `KubernetesFullAccess` limité au projet du cluster.

## Exemple

```hcl
module "pool_scheduler" {
  count  = terraform.workspace == "nonprod" ? 1 : 0
  source = "git::https://<repo-url>//modules/kubernetes-pool-scheduler?ref=kubernetes-pool-scheduler-vX.Y.Z"

  project_id       = var.project_id
  cluster_id       = module.kubernetes.cluster_id
  standby_pool_ids = [module.kubernetes.pool_ids["default_basic3x4c8g_1"]]

  # Expressions cron en UTC. Valeurs par défaut : arrêt à 20:00 et redémarrage à 07:00 UTC, du
  # lundi au vendredi. L'arrêt du vendredi soir dure donc tout le week-end.
  stop  = "0 20 * * 1-5"
  start = "0 7 * * 1-5"

  # Premier déploiement : vérifier dans les logs de la fonction ce qu'elle ferait.
  dry_run = true
}
```

## Fonctionnement

**Arrêt** : tous les pools du cluster passent à `autoscaling = false`, `size = 0`,
`min_size = 0`. Les pools de `standby_pool_ids` passent à `size = 1` : Kapsule refuse un cluster
sans aucun node. Rien n'est conservé pour la nuit : les pods qui ne tiennent pas sur le node de
veille (ou qui ne tolèrent pas ses taints) restent en `Pending` jusqu'au redémarrage. Les jobs,
synchros et sauvegardes (Velero...) de la nuit doivent donc être replanifiés en journée.

**Vidage des nodes sans tenir compte des PodDisruptionBudgets** : Kapsule vide les nodes des pools
arrêtés par éviction, et l'éviction respecte les PDB. Comme les pods n'ont nulle part où aller,
aucun PDB n'autorise d'interruption, et un PDB `minAvailable: 1` sur une seule réplique bloque dans
tous les cas : le node resterait indéfiniment en `deleting`. Après la mise à jour des pools, la
fonction supprime donc elle-même (`DELETE`, pas d'éviction) les pods des nodes cordonnés par
Kapsule, hors DaemonSets et pods statiques. Elle répète l'opération toutes les 30 s, jusqu'à ce
qu'il ne reste que les nodes de veille ou jusqu'à 840 s après son lancement. Elle passe par l'API
Kubernetes du cluster avec sa propre clé IAM (`KubernetesFullAccess`, soit le groupe
`scaleway:cluster-write`). Un nouvel appel `{"action": "stop"}` relance ce vidage si un node est
resté bloqué.

**Redémarrage** : chaque pool retrouve ses `size`, `min_size`, `max_size` et `autoscaling`
d'avant l'arrêt ; l'autoscaler recrée ensuite les nodes nécessaires aux pods en `Pending`.

**Pas d'état côté fonction** : à l'arrêt, les valeurs d'origine d'un pool sont sauvegardées dans
un tag `pool-scheduler-saved=size:<n>/min:<n>/max:<n>/autoscaling:<bool>`, relu puis retiré au
redémarrage. Un pool qui porte déjà ce tag est ignoré à l'arrêt (idempotent), un pool qui ne le
porte pas est ignoré au redémarrage.

**Planification en UTC** : les triggers cron Scaleway sont en UTC, sans fuseau configurable.
`stop` et `start` sont donc des expressions cron UTC : 07:00 UTC correspond à 08:00 à Paris en
hiver et 09:00 en été. Chaque trigger appelle la fonction avec `{"action": "stop"}` ou
`{"action": "start"}`, et la fonction agit à chaque appel.

**Un démarrage manuel est possible** : appeler la fonction avec `{"action": "start"}` restaure
les valeurs sauvegardées (de même `{"action": "stop"}` pour un arrêt anticipé). On peut aussi
remettre les pools en route à la main (console, `scw`) ; ils seront arrêtés à nouveau au `stop`
suivant.

## Remarques

- **`tofu apply` pendant l'arrêt** : le module `kubernetes-cluster` remet alors les valeurs de
  `size`/`min_size`/`max_size`/`autoscaling` et retire le tag de sauvegarde, ce qui rallume les
  pools jusqu'au `stop` suivant. Choix assumé : ajouter un `ignore_changes` à
  `kubernetes-cluster` empêcherait d'y faire évoluer les tailles de pool, et `ignore_changes` ne
  peut pas être conditionnel.
- **Échecs** : un pool qui refuse la mise à jour (scaling ou upgrade en cours) est réessayé 3 fois
  à 20s d'intervalle ; les autres pools sont traités quand même, et la fonction renvoie une erreur
  500 visible dans ses logs Cockpit. Il n'y a pas de nouvel essai avant le trigger suivant. Si
  des nodes restent présents à la fin du délai de vidage, la fonction les liste dans ses logs
  sans renvoyer d'erreur : Kapsule peut encore être en train de les supprimer.
- **Production** : ne pas instancier ce module sur un cluster de production (voir le `count` de
  l'exemple, utile quand prod et hors-prod partagent le même code via les workspaces).
