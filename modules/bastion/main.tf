resource "scaleway_instance_security_group" "this" {
  inbound_default_policy  = "drop"
  outbound_default_policy = "accept"

  dynamic "inbound_rule" {
    for_each = var.allowed_cidrs

    content {
      action   = "accept"
      port     = 22
      ip_range = inbound_rule.value
    }
  }

  # Règles supplémentaires (ex: HTTPS public, port SSH d'un service hébergé sur le bastion), en plus
  # du port 22 ouvert aux allowed_cidrs ci-dessus.
  dynamic "inbound_rule" {
    for_each = var.inbound_rules

    content {
      action   = "accept"
      protocol = inbound_rule.value.protocol
      port     = inbound_rule.value.port
      ip_range = inbound_rule.value.ip_range
    }
  }
}

resource "scaleway_instance_ip" "this" {
  # L'IP publique du bastion est un point d'entrée connu (whitelisté côté firewall, référencé en
  # DNS...) : elle ne doit pas pouvoir être supprimée par un `tofu apply`/`destroy` accidentel.
  lifecycle {
    prevent_destroy = true
  }

  type       = "routed_ipv4"
  project_id = var.project_id
  zone       = var.zone
  tags       = var.tags
}

resource "scaleway_block_volume" "this" {
  count = var.additional_volume_size_gb > 0 ? 1 : 0

  name       = "${var.name}-data"
  size_in_gb = var.additional_volume_size_gb
  iops       = var.additional_volume_iops
  project_id = var.project_id
  zone       = var.zone
  tags       = var.tags
}

resource "scaleway_instance_server" "this" {
  name              = var.name
  type              = var.instance_type
  image             = var.image
  ip_id             = scaleway_instance_ip.this.id
  project_id        = var.project_id
  zone              = var.zone
  tags              = var.tags
  security_group_id = scaleway_instance_security_group.this.id

  dynamic "root_volume" {
    for_each = var.root_volume_size_gb != null ? [var.root_volume_size_gb] : []
    content {
      size_in_gb = root_volume.value
    }
  }

  additional_volume_ids = var.additional_volume_size_gb > 0 ? [scaleway_block_volume.this[0].id] : []

  user_data = var.user_data

  private_network {
    pn_id = var.private_network_id
  }
}

locals {
  # Même rebond que le remote-exec (bloc connection ci-dessous), côté ansible-playbook (ssh système).
  ansible_jump_env = var.ansible_ssh_jump_host == null ? {} : {
    ANSIBLE_SSH_COMMON_ARGS = "-o ProxyJump=${var.ansible_ssh_jump_host.user}@${var.ansible_ssh_jump_host.host}:${var.ansible_ssh_jump_host.port}"
  }
}

resource "null_resource" "ansible" {
  # Optionnel : exécute un playbook Ansible du repo consommateur contre le bastion, pour la
  # configuration ré-appliquable (comptes utilisateurs, etc.) que cloud-init ne sait gérer qu'une
  # fois, au premier boot.
  count = var.ansible_playbook_path != null ? 1 : 0

  depends_on = [scaleway_instance_server.this]

  triggers = merge(var.ansible_triggers, {
    playbook_hash = filemd5(var.ansible_playbook_path)
    bastion_ip    = scaleway_instance_ip.this.address
  })

  connection {
    type  = "ssh"
    user  = var.ansible_ssh_user
    host  = scaleway_instance_ip.this.address
    agent = true

    # Rebond SSH optionnel (ex: bastion wireguard de la coop) : le remote-exec ci-dessous passe
    # alors par ce jump host au lieu d'atteindre directement l'IP publique du bastion.
    bastion_host = try(var.ansible_ssh_jump_host.host, null)
    bastion_user = try(var.ansible_ssh_jump_host.user, null)
    bastion_port = try(var.ansible_ssh_jump_host.port, null)
  }

  # S'assure que cloud-init (paquets, montage du volume additionnel...) a terminé avant qu'Ansible
  # ne prenne le relais.
  provisioner "remote-exec" {
    inline = ["cloud-init status --wait"]
  }

  provisioner "local-exec" {
    command = join(" ", compact([
      "ansible-playbook",
      "-i '${scaleway_instance_ip.this.address},'",
      "-u ${var.ansible_ssh_user}",
      var.ansible_extra_vars_file != null ? "-e @${var.ansible_extra_vars_file}" : "",
      var.ansible_playbook_path,
    ]))
    # nonsensitive() : sans lui, OpenTofu masque toute la sortie du provisioner
    # ("output suppressed due to sensitive value in config") dès qu'une valeur de sa config est
    # sensible, ce qui rend un playbook bloqué impossible à diagnostiquer. Les secrets restent
    # hors de la ligne de commande (env) ; côté playbook, protéger leurs tâches par `no_log: true`.
    environment = merge(nonsensitive(var.ansible_environment), local.ansible_jump_env, {
      ANSIBLE_HOST_KEY_CHECKING = "False"
    })
  }
}
