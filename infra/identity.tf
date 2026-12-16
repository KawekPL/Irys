# Działająca aplikacja może jedynie pobierać obrazy.
resource "azurerm_user_assigned_identity" "runtime" {
  name                = "id-irys-runtime"
  resource_group_name = azurerm_resource_group.irys.name
  location            = azurerm_resource_group.irys.location
}

resource "azurerm_role_assignment" "pull" {
  scope                = azurerm_container_registry.images.id
  role_definition_name = "AcrPull"
  principal_id         = azurerm_user_assigned_identity.runtime.principal_id
  principal_type       = "ServicePrincipal"
}

# GitHub Actions publikuje obrazy. Logowanie jest dozwolone tylko z main.
resource "azurerm_user_assigned_identity" "github" {
  name                = "id-irys-github"
  resource_group_name = azurerm_resource_group.irys.name
  location            = azurerm_resource_group.irys.location
}

resource "azurerm_federated_identity_credential" "main" {
  name                      = "irys-main"
  user_assigned_identity_id = azurerm_user_assigned_identity.github.id
  audience                  = ["api://AzureADTokenExchange"]
  issuer                    = "https://token.actions.githubusercontent.com"
  subject                   = "repo:KawekPL@317614566/Irys@1499580323:ref:refs/heads/main"
}

resource "azurerm_role_assignment" "push" {
  scope                = azurerm_container_registry.images.id
  role_definition_name = "AcrPush"
  principal_id         = azurerm_user_assigned_identity.github.principal_id
  principal_type       = "ServicePrincipal"
}

output "github_client_id" {
  value = azurerm_user_assigned_identity.github.client_id
}
