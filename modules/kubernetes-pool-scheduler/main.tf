locals {
  region     = split("/", var.cluster_id)[0]
  cluster_id = split("/", var.cluster_id)[1]
  # L'API Kapsule attend l'id nu, l'output `pool_ids` de kubernetes-cluster est préfixé.
  standby_pool_ids = [for id in var.standby_pool_ids : element(split("/", id), length(split("/", id)) - 1)]

  # Les triggers cron Scaleway sont en UTC, sans fuseau configurable : on les déclenche toutes
  # les heures à la minute demandée, et la fonction ne fait rien tant que l'heure de Paris ne
  # correspond pas (heure d'été / d'hiver gérée dans la fonction).
  schedules = {
    stop  = var.stop
    start = var.start
  }
}

# Identité IAM de la fonction : droits Kapsule limités au projet du cluster.
resource "scaleway_iam_application" "this" {
  name        = var.name
  description = "Arrêt/redémarrage programmé des pools du cluster ${local.cluster_id}"
  tags        = var.tags
}

resource "scaleway_iam_policy" "this" {
  name           = "${var.name}-policy"
  description    = "Gestion des pools Kapsule par ${var.name}"
  application_id = scaleway_iam_application.this.id
  tags           = var.tags

  rule {
    permission_set_names = ["KubernetesFullAccess"]
    project_ids          = [var.project_id]
  }
}

resource "scaleway_iam_api_key" "this" {
  application_id = scaleway_iam_application.this.id
  description    = "Clé API de la fonction ${var.name}"
}

data "archive_file" "function" {
  type        = "zip"
  source_dir  = "${path.module}/function"
  output_path = "${path.module}/.build/${var.name}.zip"
  excludes    = ["__pycache__"]
}

resource "scaleway_function_namespace" "this" {
  name       = var.name
  project_id = var.project_id
  region     = local.region
  tags       = var.tags
}

resource "scaleway_function" "this" {
  name         = var.name
  namespace_id = scaleway_function_namespace.this.id
  region       = local.region
  tags         = var.tags

  runtime  = var.runtime
  handler  = "handler.handle"
  privacy  = "private"
  zip_file = data.archive_file.function.output_path
  zip_hash = data.archive_file.function.output_sha256
  deploy   = true

  min_scale    = 0
  max_scale    = 1
  memory_limit = 128
  # Jusqu'à 3 essais espacés de 20s par pool, sur plusieurs dizaines de pools.
  timeout = 900

  environment_variables = {
    CLUSTER_ID       = local.cluster_id
    REGION           = local.region
    STANDBY_POOL_IDS = join(",", local.standby_pool_ids)
    DRY_RUN          = tostring(var.dry_run)
  }

  secret_environment_variables = {
    SCW_SECRET_KEY = scaleway_iam_api_key.this.secret_key
  }
}

resource "scaleway_function_cron" "this" {
  for_each = local.schedules

  name        = "${var.name}-${each.key}"
  function_id = scaleway_function.this.id
  region      = local.region
  schedule    = "${tonumber(split(":", each.value.time)[1])} * * * *"
  args = jsonencode({
    action = each.key
    time   = each.value.time
    days   = each.value.days
  })
}
