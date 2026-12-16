# Irys

[Otwórz aplikację](https://irys.yellowmushroom-43842e1d.polandcentral.azurecontainerapps.io/) · [Testy i wdrożenia](https://github.com/KawekPL/Irys/actions)

Podaj długość i szerokość płatka. Irys wskazuje jeden z trzech gatunków, pokazuje kolejne decyzje drzewa i zaznacza pomiar na wykresie. Spróbuj przy długości **4,5 cm** przesunąć szerokość z **1,6 na 1,7 cm**. Przekroczysz próg drugiego rozgałęzienia.

## Uruchomienie

Z katalogu repozytorium z działającym Dockerem w trybie kontenerów Linux wykonaj

```powershell
docker build -t irys .
docker run --rm -p 127.0.0.1:8501:8501 irys
```

Otwórz [localhost na porcie 8501](http://127.0.0.1:8501). Zakończ przez Ctrl+C. Budowanie obrazu wymaga połączenia z internetem. Aplikacja nie pobiera danych podczas predykcji.

Do pracy z kodem w PowerShell można użyć lokalnego Pythona 3.12

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m unittest -v
.\.venv\Scripts\python.exe -m streamlit run app.py --server.address=127.0.0.1
```

## Jak działa model

[model.py](model.py) pobiera zbiór [Iris z biblioteki scikit-learn](https://scikit-learn.org/stable/modules/generated/sklearn.datasets.load_iris.html). Spośród czterech cech wybiera dwie związane z płatkiem. Dzięki temu wszystkie wejścia widać na płaskim wykresie. Źródło zbioru to [R. A. Fisher, Iris, UCI](https://doi.org/10.24432/C56C76), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Biblioteka dostarcza wersję z poprawkami dwóch rekordów względem pierwotnego pliku UCI.

Podział z zachowaniem proporcji klas i `random_state=42` daje 120 obserwacji treningowych i 30 testowych. Drzewo ma głębokość najwyżej 2. Progi wybiera algorytm. [app.py](app.py) pokazuje reguły odczytane z tego samego drzewa, które wykonuje predykcję. Model uczy się przy pierwszym użyciu w procesie i jest przechowywany w pamięci przez `st.cache_resource`. Tak mały zbiór pozwala uniknąć osobnego serwera modelu i przechowywania pliku z wagami.

Wynik dla tego podziału to **28/30 poprawnych odpowiedzi**. Pozostałe dwie mylą *versicolor* z *virginica*. Wynik dotyczy jednej małej próby. Model nie wykrywa innych gatunków ani nietypowych kombinacji wymiarów. Aplikacja ma cel edukacyjny.

## Jak zmiana trafia do chmury

```text
GitHub → GitHub Actions → Azure Container Registry → Azure Container Apps
          testy i budowa     prywatne obrazy          Streamlit na porcie 8501
                                                              ↑
                                                    przeglądarka przez HTTPS
```

- [Dockerfile](Dockerfile) tworzy obraz z przypiętą wersją Pythona, zależnościami i kodem. Proces działa jako użytkownik bez uprawnień administratora.
- [Terraform](infra/) opisuje infrastrukturę i uprawnienia. Stan pozostaje na komputerze operatora. [Instrukcja wdrożenia](infra/README.md) opisuje pierwsze uruchomienie.
- [GitHub Actions](.github/workflows/release.yml) sprawdza format i poprawność Terraform, buduje obraz i wykonuje [testy](test_app.py) wewnątrz kontenera. Zmiany w pull requeście kończą się na weryfikacji.
- Po zmianie na `main` poza samą dokumentacją workflow loguje się przez OIDC, publikuje przetestowany obraz z tagiem commitu i wdraża go według skrótu SHA-256. Sprawdza obraz gotowej rewizji i adres `/_stcore/health`. Poprzedni obraz można wdrożyć ponownie po jego skrócie.
- Skala 0–1 ogranicza liczbę replik. Po przerwie pierwszy start może potrwać dłużej. Sonda sprawdza działanie Streamlit. Jakość modelu sprawdzają testy na stałej próbce. Brak etykiet od użytkowników uniemożliwia obliczenie trafności dla bieżącego ruchu.
