# Changelog

## [1.5.0](https://github.com/coopTilleuls/opentofu-scaleway-modules/compare/bastion-v1.4.1...bastion-v1.5.0) (2026-12-17)


### Features

* **bastion:** règles d'entrée supplémentaires du security group (inbound_rules) ([c88b5e1](https://github.com/coopTilleuls/opentofu-scaleway-modules/commit/c88b5e1f7fb7994e39d7bec78894562f1d8a4843))

## [1.4.1](https://github.com/coopTilleuls/opentofu-scaleway-modules/compare/bastion-v1.4.0...bastion-v1.4.1) (2026-12-17)


### Bug Fixes

* **bastion:** affiche la sortie d'ansible-playbook malgré ansible_environment sensible ([7eef888](https://github.com/coopTilleuls/opentofu-scaleway-modules/commit/7eef8884f3f76ce73449a15752a77cd7dbbd9033))
* **cockpit-alerting-logs-rules:** alert delay ([16f9927](https://github.com/coopTilleuls/opentofu-scaleway-modules/commit/16f9927885a372191f27429184d3878ae7c2ed3a))

## [1.4.0](https://github.com/coopTilleuls/opentofu-scaleway-modules/compare/bastion-v1.3.0...bastion-v1.4.0) (2026-11-20)


### Features

* **bastion:** variable ansible_ssh_jump_host pour joindre le bastion via un rebond SSH ([0018dd7](https://github.com/coopTilleuls/opentofu-scaleway-modules/commit/0018dd7b0ea62d4acdbba047c79cae46ebf40874))
* **bastion:** variable ansible_ssh_jump_host pour joindre le bastion via un rebond SSH ([d916188](https://github.com/coopTilleuls/opentofu-scaleway-modules/commit/d916188504ba037beaf08845b9be65dfc49ab9d0))

## [1.3.0](https://github.com/coopTilleuls/opentofu-scaleway-modules/compare/bastion-v1.2.0...bastion-v1.3.0) (2026-11-19)


### Features

* **bastion:** variable ansible_environment ([0441933](https://github.com/coopTilleuls/opentofu-scaleway-modules/commit/0441933f182109af201837dd979b6529a5558c7a))
* **bastion:** variable ansible_environment pour passer des variables d'environnement à ansible-playbook ([2c2e1fe](https://github.com/coopTilleuls/opentofu-scaleway-modules/commit/2c2e1fe739e8b1ea66afc159c8f944aaf763157c))
* **cockpit-alerting-custom-rules:** clean service levels ([b4bb473](https://github.com/coopTilleuls/opentofu-scaleway-modules/commit/b4bb473163d1da04e660009e2f346c9f2c3fc382))
* **cockpit-alerting:** clean routes ([8258a2b](https://github.com/coopTilleuls/opentofu-scaleway-modules/commit/8258a2bbcbc6e71544f64d552ae71771c5bf0e13))

## [1.2.0](https://github.com/coopTilleuls/opentofu-scaleway-modules/compare/bastion-v1.1.0...bastion-v1.2.0) (2026-09-22)


### Features

* **bastion:** add security group ([7bbda5a](https://github.com/coopTilleuls/opentofu-scaleway-modules/commit/7bbda5ad20c05f3032677d2fb5d6f6b433561b2d))
* **kubernetes-cluster:** autoscaler config ([23fa44e](https://github.com/coopTilleuls/opentofu-scaleway-modules/commit/23fa44e2009964fef8aa5cfa4532cf75e9174ed0))
* **kubernetes-cluster:** empty commit ([b9de0ae](https://github.com/coopTilleuls/opentofu-scaleway-modules/commit/b9de0aefa29669e7c517e5f3fe40bcbe8a32cae5))

## [1.1.0](https://github.com/coopTilleuls/opentofu-scaleway-modules/compare/bastion-v1.0.0...bastion-v1.1.0) (2026-08-04)


### Features

* **bastion:** add optional root_volume_size_gb ([0836d57](https://github.com/coopTilleuls/opentofu-scaleway-modules/commit/0836d5717ecdd93894e3800665a814396c97c7b6))

## 1.0.0 (2026-07-21)


### Features

* **bastion:** optional Ansible provisioning ([d08e20b](https://github.com/coopTilleuls/opentofu-scaleway-modules/commit/d08e20ba69e18ed3e13bdc2fd043a229ac608a4d))
