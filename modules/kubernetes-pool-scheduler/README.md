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

  # Valeurs par défaut : arrêt à 20:00 et redémarrage à 07:00, du lundi au vendredi (heure de
  # Paris). L'arrêt du vendredi soir dure donc tout le week-end.
  stop  = { time = "20:00" }
  start = { time = "07:00" }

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

**Redémarrage** : chaque pool retrouve ses `size`, `min_size`, `max_size` et `autoscaling`
d'avant l'arrêt ; l'autoscaler recrée ensuite les nodes nécessaires aux pods en `Pending`.

**Pas d'état côté fonction** : à l'arrêt, les valeurs d'origine d'un pool sont sauvegardées dans
un tag `pool-scheduler-saved=size:<n>/min:<n>/max:<n>/autoscaling:<bool>`, relu puis retiré au
redémarrage. Un pool qui porte déjà ce tag est ignoré à l'arrêt (idempotent), un pool qui ne le
porte pas est ignoré au redémarrage.

**Heure de Paris** : les triggers cron Scaleway sont en UTC sans fuseau configurable. Ils sont
donc déclenchés toutes les heures à la minute demandée, et la fonction ne fait rien tant que
l'heure de Paris (heure d'été / d'hiver calculée par la fonction) et le jour ne correspondent pas
à `time` et `days`. Cela représente 48 appels par jour, dont 2 utiles.

**Un démarrage manuel est possible** : comme la fonction n'agit qu'à l'heure dite, on peut
remettre les pools en route à la main (console, `scw`) en cas de besoin ponctuel la nuit ; ils
seront arrêtés à nouveau au `stop` suivant. Appeler la fonction avec `{"action": "start",
"force": true}` fait la même chose en restaurant les valeurs sauvegardées.

## Remarques

- **`tofu apply` pendant l'arrêt** : le module `kubernetes-cluster` remet alors les valeurs de
  `size`/`min_size`/`max_size`/`autoscaling` et retire le tag de sauvegarde, ce qui rallume les
  pools jusqu'au `stop` suivant. Choix assumé : ajouter un `ignore_changes` à
  `kubernetes-cluster` empêcherait d'y faire évoluer les tailles de pool, et `ignore_changes` ne
  peut pas être conditionnel.
- **Échecs** : un pool qui refuse la mise à jour (scaling ou upgrade en cours) est réessayé 3 fois
  à 20s d'intervalle ; les autres pools sont traités quand même, et la fonction renvoie une erreur
  500 visible dans ses logs Cockpit. Il n'y a pas de nouvel essai à l'heure suivante.
- **Production** : ne pas instancier ce module sur un cluster de production (voir le `count` de
  l'exemple, utile quand prod et hors-prod partagent le même code via les workspaces).
