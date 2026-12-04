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
    Heure (Europe/Paris, "HH:MM") et jours ("mon".."sun") d'arrêt des pools. Par défaut, 20:00 du
    lundi au vendredi : l'arrêt du vendredi soir dure tout le week-end si `start.days` exclut le
    samedi et le dimanche.
  EOT
  type = object({
    time = optional(string, "20:00")
    days = optional(list(string), ["mon", "tue", "wed", "thu", "fri"])
  })
  default = {}

  validation {
    condition     = can(regex("^([01][0-9]|2[0-3]):[0-5][0-9]$", var.stop.time))
    error_message = "stop.time doit être au format HH:MM."
  }
  validation {
    condition     = length(var.stop.days) > 0 && alltrue([for d in var.stop.days : contains(["mon", "tue", "wed", "thu", "fri", "sat", "sun"], d)])
    error_message = "stop.days doit contenir des jours parmi mon, tue, wed, thu, fri, sat, sun."
  }
}

variable "start" {
  description = "Heure (Europe/Paris, \"HH:MM\") et jours (\"mon\"..\"sun\") de redémarrage des pools. Par défaut, 07:00 du lundi au vendredi."
  type = object({
    time = optional(string, "07:00")
    days = optional(list(string), ["mon", "tue", "wed", "thu", "fri"])
  })
  default = {}

  validation {
    condition     = can(regex("^([01][0-9]|2[0-3]):[0-5][0-9]$", var.start.time))
    error_message = "start.time doit être au format HH:MM."
  }
  validation {
    condition     = length(var.start.days) > 0 && alltrue([for d in var.start.days : contains(["mon", "tue", "wed", "thu", "fri", "sat", "sun"], d)])
    error_message = "start.days doit contenir des jours parmi mon, tue, wed, thu, fri, sat, sun."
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
