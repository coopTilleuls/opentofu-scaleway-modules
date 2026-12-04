# Changelog

## [1.3.0](https://github.com/coopTilleuls/opentofu-scaleway-modules/compare/vpc-v1.2.0...vpc-v1.3.0) (2026-12-04)


### Features

* **cockpit-alerting-custom-rules:** clean service levels ([b4bb473](https://github.com/coopTilleuls/opentofu-scaleway-modules/commit/b4bb473163d1da04e660009e2f346c9f2c3fc382))
* **cockpit-alerting:** clean routes ([8258a2b](https://github.com/coopTilleuls/opentofu-scaleway-modules/commit/8258a2bbcbc6e71544f64d552ae71771c5bf0e13))


### Bug Fixes

* **cockpit-alerting-logs-rules:** alert delay ([16f9927](https://github.com/coopTilleuls/opentofu-scaleway-modules/commit/16f9927885a372191f27429184d3878ae7c2ed3a))

## [1.2.0](https://github.com/coopTilleuls/opentofu-scaleway-modules/compare/vpc-v1.1.0...vpc-v1.2.0) (2026-09-29)


### Features

* **kubernetes-cluster:** autoscaler config ([23fa44e](https://github.com/coopTilleuls/opentofu-scaleway-modules/commit/23fa44e2009964fef8aa5cfa4532cf75e9174ed0))
* **kubernetes-cluster:** empty commit ([b9de0ae](https://github.com/coopTilleuls/opentofu-scaleway-modules/commit/b9de0aefa29669e7c517e5f3fe40bcbe8a32cae5))
* **vpc:** expose public gateway names as output ([8ca5d44](https://github.com/coopTilleuls/opentofu-scaleway-modules/commit/8ca5d4427638681589e02b9e84ec31322c4111c0))
* **vpc:** expose public gateway names as output ([c7a6e2c](https://github.com/coopTilleuls/opentofu-scaleway-modules/commit/c7a6e2cb2439163a7476d127f47383ce6193246c))

## [1.1.0](https://github.com/coopTilleuls/opentofu-scaleway-modules/compare/vpc-v1.0.0...vpc-v1.1.0) (2026-08-05)


### Features

* **vpc:** support enable_smtp on public gateways ([afe6238](https://github.com/coopTilleuls/opentofu-scaleway-modules/commit/afe62384f7caa4c72dde254733dfe2c782deb9d4))

## 1.0.0 (2026-07-21)


### Bug Fixes

* **vpc:** set explicit zone on scaleway_vpc_gateway_network ([74c262c](https://github.com/coopTilleuls/opentofu-scaleway-modules/commit/74c262ce8b98caa61640eb69ff094f1f1eb44fa1))
* **vpc:** use ip_address instead of address on scaleway_flexible_ip ([bcc2fd2](https://github.com/coopTilleuls/opentofu-scaleway-modules/commit/bcc2fd25dadc509e4263b41736d679f1a7438553))
* **vpc:** use scaleway_vpc_public_gateway_ip instead of scaleway_flexible_ip ([e453253](https://github.com/coopTilleuls/opentofu-scaleway-modules/commit/e453253ad9ffc888fb3335a06f6e88766fac954b))
* **vpc:** wait after flexible IP creation before attaching it to the gateway ([57c86dc](https://github.com/coopTilleuls/opentofu-scaleway-modules/commit/57c86dc6a3e3d26f3bcaa3e47f0501212b067788))
* **vpc:** wait after public gateway creation before attaching it to a private network ([516c5bb](https://github.com/coopTilleuls/opentofu-scaleway-modules/commit/516c5bbbe848198ababceffe1bf120442043b956))
