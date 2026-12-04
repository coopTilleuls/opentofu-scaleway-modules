output "function_id" {
  description = "ID de la fonction Scaleway."
  value       = scaleway_function.this.id
}

output "namespace_id" {
  description = "ID du namespace de fonctions."
  value       = scaleway_function_namespace.this.id
}

output "application_id" {
  description = "ID de l'application IAM utilisée par la fonction."
  value       = scaleway_iam_application.this.id
}

output "cron_ids" {
  description = "Map action (stop/start) => ID du trigger cron."
  value       = { for k, c in scaleway_function_cron.this : k => c.id }
}
