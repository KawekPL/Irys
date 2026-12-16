resource "azurerm_container_app" "irys" {
  name                         = "irys"
  resource_group_name          = azurerm_resource_group.irys.name
  container_app_environment_id = azurerm_container_app_environment.env.id
  revision_mode                = "Single"
  workload_profile_name        = "Consumption"
  depends_on                   = [azurerm_role_assignment.pull]

  identity {
    type         = "UserAssigned"
    identity_ids = [azurerm_user_assigned_identity.runtime.id]
  }
  registry {
    server   = azurerm_container_registry.images.login_server
    identity = azurerm_user_assigned_identity.runtime.id
  }

  template {
    min_replicas = 0
    max_replicas = 1
    http_scale_rule {
      name                = "http-scaler"
      concurrent_requests = "10"
    }

    container {
      name   = "irys"
      image  = "${azurerm_container_registry.images.login_server}/irys:bootstrap"
      cpu    = 0.5
      memory = "1Gi"
      readiness_probe {
        transport = "HTTP"
        path      = "/_stcore/health"
        port      = 8501
      }
    }
  }

  ingress {
    external_enabled = true
    target_port      = 8501
    transport        = "http"
    traffic_weight {
      latest_revision = true
      percentage      = 100
    }
  }

  lifecycle {
    ignore_changes = [
      # Wydanie i 100% ruchu na aktywnej rewizji sprawdza GitHub Actions.
      template[0].container[0].image,
      ingress[0].traffic_weight,
      # API tego środowiska pomija te trzy ustawienia domyślne przy odczycie.
      template[0].cooldown_period_in_seconds,
      template[0].polling_interval_in_seconds,
      template[0].container[0].readiness_probe[0].transport,
    ]
  }
}

resource "azurerm_role_assignment" "deploy" {
  scope                = azurerm_container_app.irys.id
  role_definition_name = "Container Apps Contributor"
  principal_id         = azurerm_user_assigned_identity.github.principal_id
  principal_type       = "ServicePrincipal"
}

output "url" {
  value = "https://${azurerm_container_app.irys.ingress[0].fqdn}"
}
