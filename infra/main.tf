terraform {
  required_version = ">= 1.6, < 2.0"
  required_providers {
    azurerm = {
      source  = "hashicorp/azurerm"
      version = "4.81.0"
    }
  }
}

provider "azurerm" {
  features {}
  resource_provider_registrations = "none"
}

resource "azurerm_resource_group" "irys" {
  name     = "rg-irys"
  location = "polandcentral"
  tags     = { project = "Irys" }
}

resource "azurerm_container_registry" "images" {
  name                = "acrirys14055600"
  resource_group_name = azurerm_resource_group.irys.name
  location            = azurerm_resource_group.irys.location
  sku                 = "Basic"
  admin_enabled       = false
}

resource "azurerm_container_app_environment" "env" {
  name                = "env-irys"
  resource_group_name = azurerm_resource_group.irys.name
  location            = azurerm_resource_group.irys.location

  workload_profile {
    name                  = "Consumption"
    workload_profile_type = "Consumption"
  }
}
