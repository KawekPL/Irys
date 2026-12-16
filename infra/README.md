# Obsługa wdrożenia

Komendy wykonuje operator w PowerShell z katalogu głównego repozytorium. Potrzebne są Terraform, Azure CLI, Docker z kontenerami Linux oraz GitHub CLI. W projekcie użyto Terraform 1.16.5. Dostawca AzureRM 4.81.0 jest przypięty w konfiguracji i pliku blokady.

## Sprawdzenie istniejącej instalacji

```powershell
az account show --query name
$env:ARM_SUBSCRIPTION_ID = az account show --query id -o tsv
terraform -chdir=infra state list
terraform -chdir=infra plan
terraform -chdir=infra output -raw url
```

Stan znajduje się na komputerze operatora w `infra/terraform.tfstate`. Ten plik i kopie zapasowe mogą zawierać dane wrażliwe. Pozostają poza Git i obrazem. Świeży klon bez stanu nie zarządza już istniejącym wdrożeniem. Przed przeniesieniem zarządzania na inny komputer trzeba przenieść stan bezpiecznym kanałem lub zaimportować zasoby.

Terraform kontroluje infrastrukturę, w tym dostęp do rejestru, port i liczbę replik. Po pierwszym wdrożeniu pole obrazu jest zarządzane przez GitHub Actions. W tym środowisku odczyt Azure pomija podział ruchu w trybie pojedynczej rewizji, dwa domyślne czasy skalowania i domyślny protokół sondy HTTP. Te pola oraz obraz są w `ignore_changes` w [app.tf](app.tf). Przed zmianą któregokolwiek z tych ustawień sprawdź tę listę. Po każdym wydaniu workflow wymaga poprawnego skrótu obrazu na zdrowej, aktywnej rewizji z 100% ruchu i sprawdza adres sondy.

## Pierwsze utworzenie w pustym środowisku

Ten etap jest jednorazowy. Konfiguracja wskazuje repozytorium KawekPL/Irys i konkretny rejestr. W osobnej instalacji zmień nazwę rejestru w Terraform i workflow oraz podmiot OIDC w [identity.tf](identity.tf) zgodnie z ustawieniami nowego repozytorium. Sprawdź aktywną subskrypcję, rejestrację dostawców Microsoft.App, Microsoft.ContainerRegistry, Microsoft.ManagedIdentity oraz uprawnienia do tworzenia zasobów i przypisywania ról.

Najpierw potrzebny jest rejestr, żeby można było wysłać do niego pierwszy obraz. Jednorazowe ograniczenie zakresu Terraform do rejestru tworzy również jego grupę zasobów. Po wysłaniu obrazu należy wykonać pełny plan i zastosować go po weryfikacji.

```powershell
$env:ARM_SUBSCRIPTION_ID = az account show --query id -o tsv
terraform -chdir=infra init
terraform -chdir=infra apply "-target=azurerm_container_registry.images"
az acr login --name acrirys14055600
$image = "acrirys14055600.azurecr.io/irys:bootstrap"
docker build --platform linux/amd64 --provenance=false -t $image .
docker run --rm --mount "type=bind,source=$PWD/test_app.py,target=/app/test_app.py,readonly" $image python -m unittest -v
docker push $image
terraform -chdir=infra plan
terraform -chdir=infra apply
```

Tożsamość aplikacji pobiera obrazy z prywatnego rejestru przez rolę AcrPull. Tożsamość GitHub Actions ma AcrPush na rejestrze i uprawnienie do wdrożenia w jednej aplikacji. Azure weryfikuje tożsamość repozytorium i gałąź `main` przez [OIDC](https://learn.microsoft.com/en-us/azure/developer/github/connect-from-azure-openid-connect). W repozytorium konfiguruje się trzy identyfikatory.

```powershell
gh variable set AZURE_CLIENT_ID --body (terraform -chdir=infra output -raw github_client_id)
gh variable set AZURE_TENANT_ID --body (az account show --query tenantId -o tsv)
gh variable set AZURE_SUBSCRIPTION_ID --body $env:ARM_SUBSCRIPTION_ID
```

Przy kolejnych zmianach kodu wystarczy udany workflow na `main`. Zmiany definicji infrastruktury stosuje operator po przejrzeniu planu. [Rejestr Basic](https://azure.microsoft.com/en-us/pricing/details/container-registry/) ma koszt dzienny także w czasie bezczynności aplikacji. [Container Apps w planie Consumption](https://learn.microsoft.com/en-us/azure/container-apps/billing) skaluje tę aplikację do zera. Warto kontrolować zużycie w Azure Cost Management.
