variable "name" {
  description = "Nom commun du namespace de fonctions, de la fonction et de l'application IAM."
  type        = string
  default     = "pool-scheduler"
}

variable "project_id" {
  description = "ID du projet Scaleway du cluster (namespace de fonctions et policy IAM)."
  type        = string
}

variable "cluster_id" {
  description = <<-EOT
    ID du cluster Kapsule, au format régional "<region>/<id>" (output `cluster_id` du module
    `kubernetes-cluster`). La région en est extraite pour la fonction et pour l'API Kapsule.
  EOT
  type        = string

  validation {
    condition     = can(regex("^[a-z]{2}-[a-z]{3}/[0-9a-f-]{36}$", var.cluster_id))
    error_message = "cluster_id doit être au format \"<region>/<uuid>\" (ex: \"fr-par/1234...\")."
  }
}

variable "standby_pool_ids" {
  description = <<-EOT
    IDs des pools gardés à 1 node pendant l'arrêt (Kapsule refuse un cluster sans aucun node).
    Format "<zone ou region>/<id>" (output `pool_ids` du module `kubernetes-cluster`) ou id seul.
    Choisir un pool sans taint, avec un petit type de node, dans une seule zone.
  EOT
  type        = list(string)

  validation {
    condition     = length(var.standby_pool_ids) > 0
    error_message = "Au moins un pool de veille est nécessaire : Kapsule refuse un cluster sans node."
  }
}

variable "stop" {
  description = <<-EOT
    Expression cron (UTC) du trigger d'arrêt des pools. Par défaut 20:00 UTC du lundi au
    vendredi : l'arrêt du vendredi soir dure tout le week-end si `start` exclut le samedi et le
    dimanche.
  EOT
  type        = string
  default     = "0 20 * * 1-5"

  validation {
    condition     = length(regexall("\\S+", var.stop)) == 5
    error_message = "stop doit être une expression cron à 5 champs (ex: \"0 20 * * 1-5\")."
  }
}

variable "start" {
  description = "Expression cron (UTC) du trigger de redémarrage des pools. Par défaut 07:00 UTC du lundi au vendredi."
  type        = string
  default     = "0 7 * * 1-5"

  validation {
    condition     = length(regexall("\\S+", var.start)) == 5
    error_message = "start doit être une expression cron à 5 champs (ex: \"0 7 * * 1-5\")."
  }
}

variable "dry_run" {
  description = "Si `true`, la fonction se contente de journaliser les modifications qu'elle ferait sur les pools (Cockpit, logs de la fonction)."
  type        = bool
  default     = false
}

variable "runtime" {
  description = "Runtime Python de la fonction Scaleway."
  type        = string
  default     = "python312"
}

variable "tags" {
  description = "Tags appliqués au namespace, à la fonction, à l'application et à la policy IAM."
  type        = list(string)
  default     = []
}
