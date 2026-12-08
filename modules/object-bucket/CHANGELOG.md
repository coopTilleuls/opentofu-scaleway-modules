# Changelog

## [1.3.0](https://github.com/coopTilleuls/opentofu-scaleway-modules/compare/object-bucket-v1.2.0...object-bucket-v1.3.0) (2026-12-08)


### Features

* **cockpit-alerting-custom-rules:** clean service levels ([b4bb473](https://github.com/coopTilleuls/opentofu-scaleway-modules/commit/b4bb473163d1da04e660009e2f346c9f2c3fc382))
* **cockpit-alerting:** clean routes ([8258a2b](https://github.com/coopTilleuls/opentofu-scaleway-modules/commit/8258a2bbcbc6e71544f64d552ae71771c5bf0e13))
* **object-bucket:** add cors_rules input ([1551bd0](https://github.com/coopTilleuls/opentofu-scaleway-modules/commit/1551bd0cc5078de1ebc7f2ecf0a53ec5cc853b3f))
* **object-bucket:** add cors_rules input ([59b9134](https://github.com/coopTilleuls/opentofu-scaleway-modules/commit/59b91345108471c20f83dde3b7faceabcb30c2db))


### Bug Fixes

* **cockpit-alerting-logs-rules:** alert delay ([16f9927](https://github.com/coopTilleuls/opentofu-scaleway-modules/commit/16f9927885a372191f27429184d3878ae7c2ed3a))

## [1.2.0](https://github.com/coopTilleuls/opentofu-scaleway-modules/compare/object-bucket-v1.1.0...object-bucket-v1.2.0) (2026-09-15)


### Features

* **kubernetes-cluster:** autoscaler config ([23fa44e](https://github.com/coopTilleuls/opentofu-scaleway-modules/commit/23fa44e2009964fef8aa5cfa4532cf75e9174ed0))
* **kubernetes-cluster:** empty commit ([b9de0ae](https://github.com/coopTilleuls/opentofu-scaleway-modules/commit/b9de0aefa29669e7c517e5f3fe40bcbe8a32cae5))
* **object-bucket:** rewrite readwrite/readonly/app inputs ([384c424](https://github.com/coopTilleuls/opentofu-scaleway-modules/commit/384c4247c728850c392386e6d92f9ed2a9db0c27))

## [1.1.0](https://github.com/coopTilleuls/opentofu-scaleway-modules/compare/object-bucket-v1.0.3...object-bucket-v1.1.0) (2026-07-28)


### Features

* **object-bucket:** add prevent_destroy toggle ([6335ec0](https://github.com/coopTilleuls/opentofu-scaleway-modules/commit/6335ec065aea92a46afabe97bc09ac0ad083c4fc))

## [1.0.3](https://github.com/coopTilleuls/opentofu-scaleway-modules/compare/object-bucket-v1.0.2...object-bucket-v1.0.3) (2026-07-22)


### Bug Fixes

* **object-bucket:** tolist() on both Principal.SCW to avoid mismatched tuple arities ([a4c306c](https://github.com/coopTilleuls/opentofu-scaleway-modules/commit/a4c306ca6e090b815017dbb7b5158c15b3f84d91))

## [1.0.2](https://github.com/coopTilleuls/opentofu-scaleway-modules/compare/object-bucket-v1.0.1...object-bucket-v1.0.2) (2026-07-22)


### Bug Fixes

* **object-bucket:** make app_statement.Principal.SCW a list, matching sre_statement's shape ([b80fd71](https://github.com/coopTilleuls/opentofu-scaleway-modules/commit/b80fd713526c53818ebdcc3bfa101095bdce0f5a))

## [1.0.1](https://github.com/coopTilleuls/opentofu-scaleway-modules/compare/object-bucket-v1.0.0...object-bucket-v1.0.1) (2026-07-22)


### Bug Fixes

* **object-bucket:** let callers force statement presence to avoid Invalid count argument ([c321fda](https://github.com/coopTilleuls/opentofu-scaleway-modules/commit/c321fda3e829a66c5a6bedb4c2398abe4b7a657c))

## 1.0.0 (2026-07-21)


### Bug Fixes

* **object-bucket:** set project_id on bucket policy, fix SRE group principal format ([112123e](https://github.com/coopTilleuls/opentofu-scaleway-modules/commit/112123e0be99a263f1111c227174f9acff43125e))
