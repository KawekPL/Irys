# Jaki to irys?

[Uruchom aplikację w Azure](https://irys.yellowmushroom-43842e1d.polandcentral.azurecontainerapps.io/)

To mój projekt zaliczeniowy z SUML. Aplikacja rozpoznaje trzy gatunki irysa na podstawie długości i szerokości płatka. Zależało mi na tym, żeby dało się łatwo wyjaśnić każdy wynik, dlatego wybrałem drzewo decyzyjne o maksymalnej głębokości 2.

Przy długości **4,5 cm** i szerokości **1,6 cm** model wskazuje *Iris versicolor*. Wystarczy zwiększyć szerokość do **1,7 cm**, żeby wynik zmienił się na *Iris virginica*. Pod wynikiem widać próg 1,65 cm, który drzewo wyznaczyło podczas treningu.

## Jak działa aplikacja?

Z czterech cech w zbiorze Iris wybrałem dwie, żeby dało się pokazać wszystko na jednym wykresie. Kolorowe punkty to kwiaty ze zbioru treningowego, a czarny romb to pomiar ustawiony suwakami.

- [model.py](model.py) odpowiada za podział danych, trening drzewa i odczytanie reguł, które doprowadziły do wyniku.
- W [app.py](app.py) jest interfejs w Streamlit. Po przesunięciu suwaka Streamlit wykonuje skrypt od początku. Dzięki `st.cache_resource` model zostaje w pamięci, więc nie trzeba go za każdym razem trenować.

Ze 150 przykładów 120 posłużyło do treningu, a 30 do testu. Przy tym podziale model poprawnie rozpoznał **28 z 30 kwiatów**. Raz zaklasyfikował *versicolor* jako *virginica*, a raz odwrotnie. Pod wykresem można rozwinąć wyniki testu i sprawdzić wymiary obu kwiatów.

## Jak uruchomić projekt u siebie?

Po pobraniu repozytorium otwórz terminal w katalogu projektu. Jeśli masz uruchomionego Dockera, wystarczą dwie komendy.

```powershell
docker build -t irys .
docker run --rm -p 127.0.0.1:8501:8501 irys
```

Aplikacja będzie dostępna pod adresem [http://127.0.0.1:8501](http://127.0.0.1:8501). Żeby ją zatrzymać, naciśnij Ctrl+C.

Bez Dockera można użyć Pythona 3.12. Poniższe polecenia w PowerShellu tworzą środowisko, instalują biblioteki, uruchamiają testy i na końcu samą aplikację.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m unittest -v
.\.venv\Scripts\python.exe -m streamlit run app.py --server.address=127.0.0.1
```

## Wdrożenie w Azure

Do utworzenia zasobów w Azure użyłem [Terraforma](infra/). Azure Container Registry przechowuje obrazy Dockera, a Azure Container Apps uruchamia z nich aplikację. Po przerwie pierwsze wejście na stronę może chwilę potrwać, bo Azure uruchamia wtedy kontener od nowa.

Za CI/CD odpowiada [GitHub Actions](.github/workflows/release.yml). Po wysłaniu zmian w kodzie na gałąź `main` GitHub sprawdza konfigurację Terraforma, buduje obraz na podstawie [Dockerfile](Dockerfile) i uruchamia [testy](test_app.py) w kontenerze. Jeśli wszystko przejdzie, wysyła obraz do rejestru, wdraża nową wersję i sprawdza, czy aplikacja odpowiada.

[Historia wdrożeń](https://github.com/KawekPL/Irys/actions) · [Konfiguracja Azure krok po kroku](infra/README.md)

## Dane

[R. A. Fisher, Iris, UCI](https://doi.org/10.24432/C56C76) w wersji dostępnej w [scikit-learn](https://scikit-learn.org/stable/modules/generated/sklearn.datasets.load_iris.html). Licencja [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
