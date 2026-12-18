# Changelog

## [3.4.0](https://github.com/coopTilleuls/opentofu-scaleway-modules/compare/cockpit-alerting-v3.3.0...cockpit-alerting-v3.4.0) (2026-12-18)


### Features

* **cockpit-alerting:** dashboard Warpgate (écritures Kubernetes, PostgreSQL hors SELECT, SSH) ([9d0d92d](https://github.com/coopTilleuls/opentofu-scaleway-modules/commit/9d0d92d20717a50df218f97f2f7ebd2da63e36ff))


### Bug Fixes

* **cockpit-alerting-logs-rules:** alert delay ([16f9927](https://github.com/coopTilleuls/opentofu-scaleway-modules/commit/16f9927885a372191f27429184d3878ae7c2ed3a))

## [3.3.0](https://github.com/coopTilleuls/opentofu-scaleway-modules/compare/cockpit-alerting-v3.2.0...cockpit-alerting-v3.3.0) (2026-11-16)


### Features

* bastion dashboard (cockpit-alerting) + module cockpit-alerting-logs-rules ([ee6914e](https://github.com/coopTilleuls/opentofu-scaleway-modules/commit/ee6914e147aaceb609930890990cd91318816bd1))
* **cockpit-alerting:** add bastion SSH/auditd dashboard ([66028d0](https://github.com/coopTilleuls/opentofu-scaleway-modules/commit/66028d00701d74f5a1f4af674756d324220800e9))

## [3.2.0](https://github.com/coopTilleuls/opentofu-scaleway-modules/compare/cockpit-alerting-v3.1.0...cockpit-alerting-v3.2.0) (2026-10-07)


### Features

* **cockpit-alerting-custom-rules:** clean service levels ([b4bb473](https://github.com/coopTilleuls/opentofu-scaleway-modules/commit/b4bb473163d1da04e660009e2f346c9f2c3fc382))
* **cockpit-alerting:** clean routes ([8258a2b](https://github.com/coopTilleuls/opentofu-scaleway-modules/commit/8258a2bbcbc6e71544f64d552ae71771c5bf0e13))

## [3.1.0](https://github.com/coopTilleuls/opentofu-scaleway-modules/compare/cockpit-alerting-v3.0.0...cockpit-alerting-v3.1.0) (2026-09-30)


### Features

* **cockpit-alerting:** add exclude_predefined_rules variable ([bdf776c](https://github.com/coopTilleuls/opentofu-scaleway-modules/commit/bdf776c30919f1e9bef7b9975134e57ffa8ef945))
* **cockpit-alerting:** add exclude_predefined_rules variable ([efcfab2](https://github.com/coopTilleuls/opentofu-scaleway-modules/commit/efcfab23a59fe47a26cbf10d75527c20a393de51))

## [3.0.0](https://github.com/coopTilleuls/opentofu-scaleway-modules/compare/cockpit-alerting-v2.2.2...cockpit-alerting-v3.0.0) (2026-09-29)


### ⚠ BREAKING CHANGES

* **cockpit-alerting:** hardcoded additionnal_rules_groups and the public_gateway_size variable are removed. Instantiate cockpit-alerting-custom-rules for each resource to keep these alerts. See the migration section in the module README.

### Features

* **cockpit-alerting:** move additional rules to cockpit-alerting-custom-rules, add 7/5 routing ([98fdf17](https://github.com/coopTilleuls/opentofu-scaleway-modules/commit/98fdf17cd99aa9221488e179fafe8d208501d766))

## [2.2.2](https://github.com/coopTilleuls/opentofu-scaleway-modules/compare/cockpit-alerting-v2.2.1...cockpit-alerting-v2.2.2) (2026-09-09)


### Bug Fixes

* **cockpit-alerting:** opensearch memory threshold update ([1909a33](https://github.com/coopTilleuls/opentofu-scaleway-modules/commit/1909a3374c94e9c604021951ec2dcd77d134d191))

## [2.2.1](https://github.com/coopTilleuls/opentofu-scaleway-modules/compare/cockpit-alerting-v2.2.0...cockpit-alerting-v2.2.1) (2026-08-31)


### Bug Fixes

* **cockpit-alerting:** opensearch load threshold ([3d534ec](https://github.com/coopTilleuls/opentofu-scaleway-modules/commit/3d534ec75afb7d9827b0b39dd72f6650b6b07f5d))

## [2.2.0](https://github.com/coopTilleuls/opentofu-scaleway-modules/compare/cockpit-alerting-v2.1.0...cockpit-alerting-v2.2.0) (2026-08-27)


### Features

* **cockpit-module:** add default additionnal monitors ([bdb5c05](https://github.com/coopTilleuls/opentofu-scaleway-modules/commit/bdb5c058f4ff8a75631699ed514601c896253ed3))

## [2.1.0](https://github.com/coopTilleuls/opentofu-scaleway-modules/compare/cockpit-alerting-v2.0.0...cockpit-alerting-v2.1.0) (2026-08-27)


### Features

* **kubernetes-cluster:** autoscaler config ([23fa44e](https://github.com/coopTilleuls/opentofu-scaleway-modules/commit/23fa44e2009964fef8aa5cfa4532cf75e9174ed0))
* **kubernetes-cluster:** empty commit ([b9de0ae](https://github.com/coopTilleuls/opentofu-scaleway-modules/commit/b9de0aefa29669e7c517e5f3fe40bcbe8a32cae5))


### Bug Fixes

* **cockpit-alerting:** new serverless jobs alerts support ([9817c12](https://github.com/coopTilleuls/opentofu-scaleway-modules/commit/9817c1214c86ceaa49a3c62f5568402b48c42a57))

## [2.0.0](https://github.com/coopTilleuls/opentofu-scaleway-modules/compare/cockpit-alerting-v1.1.0...cockpit-alerting-v2.0.0) (2026-08-11)


### ⚠ BREAKING CHANGES

* **cockpit-alerting:** callers must now pass webhook_url_critical, webhook_url_warning and webhook_url_info explicitly.

### Bug Fixes

* **cockpit-alerting:** remove hardcoded OnCall webhook URLs ([bcdd2ca](https://github.com/coopTilleuls/opentofu-scaleway-modules/commit/bcdd2ca1cbd5f44b707329fec57f5c30305b4e5f))

## [1.1.0](https://github.com/coopTilleuls/opentofu-scaleway-modules/compare/cockpit-alerting-v1.0.1...cockpit-alerting-v1.1.0) (2026-08-05)


### Features

* **cockpit-alerting:** rendre les noms des sources Cockpit configurables ([e10b138](https://github.com/coopTilleuls/opentofu-scaleway-modules/commit/e10b13838dfad306cee8b8ce05a6645f8b095bb9))
* **cockpit-alerting:** rendre les noms des sources Cockpit configurables ([d3a8c2a](https://github.com/coopTilleuls/opentofu-scaleway-modules/commit/d3a8c2a5f5ccca6a717981861b12c4d61979a04b))

## [1.0.1](https://github.com/coopTilleuls/opentofu-scaleway-modules/compare/cockpit-alerting-v1.0.0...cockpit-alerting-v1.0.1) (2026-07-31)


### Bug Fixes

* **cockpit-alerting:** update runbook URL to wiki-sre.les-tilleuls.solutions ([55e017a](https://github.com/coopTilleuls/opentofu-scaleway-modules/commit/55e017a8e0dbba265d2aabe9935cf4bbf15069c1))

## 1.0.0 (2026-07-29)


### Features

* **cockpit-alerting:** add module for Scaleway Cockpit alerting via Mimir ([e54f59f](https://github.com/coopTilleuls/opentofu-scaleway-modules/commit/e54f59f9a1cdbab81e98928fd49238a73ffee295))
