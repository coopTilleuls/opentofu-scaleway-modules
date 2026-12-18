# cockpit-alerting

Crée les sources Cockpit Scaleway (`scaleway_cockpit_source` metrics/logs/traces)
et configure l'alerting Mimir associé : reprend chaque alerte préconfigurée
Scaleway (`data.scaleway_cockpit_preconfigured_alert`), la filtre/patch via une
table interne (`predefined_alerts_usage` — seuils warning/critical, expression,
etc.), la fusionne avec des règles custom propres à l'appelant, et route le
tout vers des webhooks Alertmanager fournis par l'appelant
(`webhook_url_info`/`webhook_url_warning`/`webhook_url_critical`) via
`mimir_alertmanager_config`. Ces webhooks peuvent pointer vers n'importe quel
système d'alerte exposant un endpoint Alertmanager (Grafana OnCall, PagerDuty,
Opsgenie, etc.) — le module ne dépend d'aucun système en particulier.
Motif dupliqué à l'identique entre plusieurs repos clients avant extraction
ici.

## Exemple

```hcl
# Ressources de bootstrap Cockpit qui restent dans le repo appelant (voir Remarques) : le
# provider mimir doit être configuré à partir de leurs attributs, donc elles ne peuvent pas
# être dans ce module.
resource "scaleway_cockpit_token" "terraform" {
  project_id = var.project_id
  name       = "terraform_${terraform.workspace}"
  scopes {
    setup_alerts        = true
    setup_metrics_rules = true
    write_metrics       = false
    write_logs          = false
  }
}

resource "scaleway_cockpit_alert_manager" "alert_manager" {
  project_id = var.project_id
}

module "cockpit_alerting" {
  source = "git::https://<repo-url>//modules/cockpit-alerting?ref=cockpit-alerting-vX.Y.Z"

  project_id    = var.project_id
  region        = var.scw_region
  is_production = terraform.workspace == "prod"

  # sensible : à passer via TF_VAR_webhook_url_* ou un backend de secrets, jamais en dur
  webhook_url_critical = var.webhook_url_critical
  webhook_url_warning  = var.webhook_url_warning
  webhook_url_info     = var.webhook_url_info

  # optionnel, valeurs par défaut ci-dessous
  metrics_retention_days = 6
  logs_retention_days    = 30
  traces_retention_days  = 15

  # optionnel, valeurs par défaut ci-dessous ; à surcharger uniquement pour importer une source
  # préexistante sans recréation (rappel : `name` est ForceNew côté provider Scaleway)
  metrics_name = "metrics-source"
  logs_name    = "logs-source"
  traces_name  = "traces-source"

  # optionnel, vide par défaut : groupes d'alertes préconfigurées Scaleway à ne pas créer, par
  # product_name (ou nom complet "<product_family> - <product_name>"), insensible à la casse
  exclude_predefined_rules = ["PostgreSQL", "Kubernetes"]

  # optionnel : règles vraiment spécifiques au projet. Pour les règles standard par type de
  # ressource (PostgreSQL, public gateway, ETCD...), utiliser cockpit-alerting-custom-rules.
  custom_rules_groups = [
    {
      name = "Custom - MyApp"
      rules = [
        {
          name        = "Queue backlog"
          threshold   = { warning = 1000, critical = 5000 }
          duration    = { warning = "10m", critical = "10m" }
          expression  = "sum(myapp_queue_messages)"
          comparaison = ">"
          annotations = { summary = "MyApp queue backlog is high." }
          description = "MyApp queue backlog is superior to THRESHOLD since DURATION"
          runbook_url = "https://wiki-sre.les-tilleuls.solutions/..."
        },
      ]
    }
  ]
}

# Une instance par ressource à surveiller, cf. modules/cockpit-alerting-custom-rules
module "alerting_rules_db_app" {
  source = "git::https://<repo-url>//modules/cockpit-alerting-custom-rules?ref=cockpit-alerting-custom-rules-vX.Y.Z"

  type          = "postgresql"
  service_level = "7/5"
  resource_name = "app-db"
}

# Le provider mimir référence une sortie de ce module (metrics_source_url) : voir Remarques
# pour pourquoi ça ne crée pas de cycle malgré le fait que ce module utilise lui-même mimir.
provider "mimir" {
  ruler_uri        = "${module.cockpit_alerting.metrics_source_url}/prometheus"
  alertmanager_uri = scaleway_cockpit_alert_manager.alert_manager.alert_manager_url
  org_id           = scaleway_cockpit_token.terraform.secret_key

  overwrite_alertmanager_config = true
  overwrite_rule_group_config   = true
}
```

## Dashboards

Le module fournit des dashboards Grafana en JSON (`dashboards/`), exposés via l'output
`dashboards`. Ils ne sont pas provisionnés par le module (pas de provider `grafana` imposé aux
appelants) : les importer dans le Grafana Cockpit (Dashboards > New > Import, coller le JSON), ou
les provisionner côté appelant. Les sources de données sont des variables du dashboard, à
sélectionner après import.

### `bastion` — SSH et auditd

Pour un bastion (module `bastion`) dont Grafana Alloy pousse les logs vers la source Cockpit
`logs` avec les labels :

- `host` (ex. `bastion-prod`) sur tous les flux ;
- `source="journald"` + `unit` (sshd = `unit="ssh.service"`) ;
- `source="auditd"` : `/var/log/audit/audit.log` au format `ENRICHED` (défaut Debian), qui ajoute
  le nom de l'utilisateur d'origine `AUID="..."` ;
- `source="export_pg"` (optionnel) : log du cron d'export pg_dump.

Contenu :

- SSH : connexions acceptées par utilisateur / IP / méthode, échecs d'authentification et IP
  sources, journal sshd ;
- auditd : événements par clé, commandes par utilisateur (`user_cmd`), accès données / cluster
  (`pg_extract`, `pg_access`, `pg_creds`, `k8s`, `kubeconfig`) et modifications de configuration
  sensible (`sudoers`, `sshd`, `identity`, `audit_config`) par utilisateur, avec les logs bruts ;
- variable `user` : regex sur `AUID` pour filtrer les panneaux de logs auditd sur un utilisateur.

Les clés correspondent aux règles auditd du bastion (rôle ansible `audit` du repo appelant) :
adapter les regex des panneaux si les clés changent.

### `warpgate` — accès Kubernetes, PostgreSQL et SSH

Pour un bastion [Warpgate](https://warpgate.null.page/) (v0.32+) dont Grafana Alloy pousse le
journal systemd vers la source Cockpit `logs` avec les labels `host` et `unit="warpgate.service"`
(logs texte par défaut de Warpgate, pas le format JSON).

Contenu :

- vue d'ensemble (événements d'audit Warpgate) : authentifications réussies / échouées, sessions
  ouvertes par utilisateur et par cible ;
- Kubernetes : requêtes en écriture (`PATCH`/`POST`/`PUT`/`DELETE`, hors
  `selfsubjectaccessreviews` et API d'admin `/@warpgate`) par utilisateur, cible, namespace et
  ressource, et événements d'audit exec / attach / port-forward / conteneur de debug ;
- PostgreSQL : requêtes (simples et préparées) qui ne commencent pas par `SELECT`, par utilisateur
  et par type (premier mot). journald découpe une requête simple sur plusieurs lignes : seule la
  première est visible, le texte complet reste dans l'enregistrement de session Warpgate ;
- SSH : commandes shell détectées, `exec` (scp, rsync...), tunnels et sous-systèmes (sftp) ;
- variable `user` : regex sur le nom d'utilisateur Warpgate pour filtrer les panneaux de logs.

## Remarques

- **`scaleway_cockpit_token` et `scaleway_cockpit_alert_manager` (+
  `data.scaleway_cockpit_grafana`) restent volontairement dans le repo
  appelant, pas dans ce module.** Le provider `mimir` doit être configuré
  (`alertmanager_uri`, `org_id`) à partir de leurs attributs ; comme ce
  module utilise lui-même le provider `mimir` (pour `mimir_alertmanager_config`
  et `mimir_rule_group_alerting`), le bloc `provider "mimir" {}` de l'appelant
  ne peut dépendre que de ressources qui n'utilisent **pas** ce même provider
  — sans quoi Terraform/OpenTofu refuserait la configuration (cycle de
  provider). `scaleway_cockpit_source` (utilisé par `ruler_uri`), lui, est
  bien dans ce module malgré tout : il ne dépend que du provider `scaleway`,
  donc aucun cycle ne se forme quand `provider "mimir" {}` référence sa
  sortie `metrics_source_url` — seule une ressource qui dépend elle-même de
  `mimir` poserait problème. `scaleway_cockpit_token`/`alert_manager` restent
  donc dans l'appelant uniquement parce qu'ils alimentent `alertmanager_uri`/
  `org_id`, pas par nécessité générale.
- **`predefined_alerts_usage`** (seuils, expressions patchées, activation
  par alerte préconfigurée Scaleway) est figé dans ce module, pas exposé en
  variable : c'est la logique qu'on veut identique sur tous les projets.
  Seuls `custom_rules_groups` et `exclude_predefined_rules` (qui retire des
  groupes entiers, ex. `["PostgreSQL"]` pour ne pas créer `Managed Databases -
  PostgreSQL`) varient par projet.
- **`webhook_url_critical`/`_warning`/`_info`** sont des variables
  obligatoires et sensibles (`sensitive = true`) : ce module ne fixe plus
  aucune URL de webhook en interne. À passer via `TF_VAR_...` ou un backend
  de secrets — jamais en dur dans un fichier `.tfvars` versionné.
- `custom_rules_groups` est typé en `list(any)` (pas de `object({...})`
  strict) vu la forme imbriquée et partiellement optionnelle de `rules` (cf.
  `variables.tf`).

## Migration 2.x → 3.0.0

- Les règles custom codées en dur (`additionnal_rules_groups` : ETCD, S2S VPN,
  Public Gateway, PostgreSQL, OpenSearch) ne sont plus créées par ce module :
  elles sont déplacées dans
  [`cockpit-alerting-custom-rules`](../cockpit-alerting-custom-rules), une
  instance par ressource. Ajouter les instances voulues dans le même apply que
  la montée de version, sinon ces alertes disparaissent. Les groupes Mimir
  sont supprimés puis recréés sous un nouveau nom
  (`Custom Rules - <Type> - <resource_name|all>`), sans collision avec les
  anciens.
- La variable `public_gateway_size` est supprimée (à passer désormais à
  l'instance `cockpit-alerting-custom-rules` de `type = "public_gateway"`).
