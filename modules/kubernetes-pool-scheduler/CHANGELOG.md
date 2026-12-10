# Changelog

## [2.0.1](https://github.com/coopTilleuls/opentofu-scaleway-modules/compare/kubernetes-pool-scheduler-v2.0.0...kubernetes-pool-scheduler-v2.0.1) (2026-12-10)


### Bug Fixes

* **kubernetes-pool-scheduler:** vide les nodes arrêtés sans tenir compte des PDB ([0dbf959](https://github.com/coopTilleuls/opentofu-scaleway-modules/commit/0dbf959848a11c5b9de2f03c7f50f229ac812eb8))

## [2.0.0](https://github.com/coopTilleuls/opentofu-scaleway-modules/compare/kubernetes-pool-scheduler-v1.0.0...kubernetes-pool-scheduler-v2.0.0) (2026-12-10)


### ⚠ BREAKING CHANGES

* **kubernetes-pool-scheduler:** `stop` et `start` sont maintenant des expressions cron UTC (défauts "0 20 * * 1-5" et "0 7 * * 1-5") au lieu d'objets { time, days } en heure de Paris. L'argument `force` de la fonction est supprimé : un appel avec `{"action": "start"}` agit immédiatement.

### Features

* **kubernetes-pool-scheduler:** planification cron UTC, args réduits à l'action ([55c8bea](https://github.com/coopTilleuls/opentofu-scaleway-modules/commit/55c8bea11ad8c2cec9c83e10c291bb34cc4df61c))

## 1.0.0 (2026-12-04)


### Features

* **cockpit-alerting-custom-rules:** clean service levels ([b4bb473](https://github.com/coopTilleuls/opentofu-scaleway-modules/commit/b4bb473163d1da04e660009e2f346c9f2c3fc382))
* **cockpit-alerting:** clean routes ([8258a2b](https://github.com/coopTilleuls/opentofu-scaleway-modules/commit/8258a2bbcbc6e71544f64d552ae71771c5bf0e13))
* **kubernetes-cluster:** autoscaler config ([23fa44e](https://github.com/coopTilleuls/opentofu-scaleway-modules/commit/23fa44e2009964fef8aa5cfa4532cf75e9174ed0))
* **kubernetes-cluster:** empty commit ([b9de0ae](https://github.com/coopTilleuls/opentofu-scaleway-modules/commit/b9de0aefa29669e7c517e5f3fe40bcbe8a32cae5))
* **kubernetes-pool-scheduler:** arrêt des pools Kapsule la nuit et le week-end ([634738a](https://github.com/coopTilleuls/opentofu-scaleway-modules/commit/634738aade0f5b2fb52dba50c14ee749949e5f10))
* **kubernetes-pool-scheduler:** arrêt des pools Kapsule la nuit et le week-end ([27eb4bf](https://github.com/coopTilleuls/opentofu-scaleway-modules/commit/27eb4bf29a3c68212ddb5d499c9e660e6e00f36f))


### Bug Fixes

* **cockpit-alerting-logs-rules:** alert delay ([16f9927](https://github.com/coopTilleuls/opentofu-scaleway-modules/commit/16f9927885a372191f27429184d3878ae7c2ed3a))
