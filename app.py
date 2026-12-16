"""Interaktywny pokaz klasyfikacji trzech gatunków irysa."""

import altair as alt
import pandas as pd
import streamlit as st

from model import classify, train

st.set_page_config(page_title="Irys · Klasyfikator gatunków", page_icon="🪻", layout="wide")


@st.cache_resource
def load_model():
    return train()


def scatter(x_train, y_train, length, width):
    data = pd.DataFrame(x_train, columns=["Długość", "Szerokość"])
    data["Gatunek"] = y_train
    points = alt.Chart(data).mark_circle(size=85, opacity=0.75).encode(
        x=alt.X("Długość:Q", title="Długość płatka (cm)", scale=alt.Scale(domain=[0, 7.2])),
        y=alt.Y("Szerokość:Q", title="Szerokość płatka (cm)", scale=alt.Scale(domain=[0, 2.7])),
        color=alt.Color(
            "Gatunek:N",
            scale=alt.Scale(range=["#087F76", "#694FC4", "#C56323"]),
            legend=alt.Legend(orient="top", title=None, labelFontSize=13),
        ),
        tooltip=["Gatunek", "Długość", "Szerokość"],
    )
    sample = pd.DataFrame({"x": [length], "y": [width]})
    marker = alt.Chart(sample).mark_point(
        shape="diamond", size=360, filled=True, opacity=1, color="#19142E", stroke="white", strokeWidth=2
    ).encode(x="x:Q", y="y:Q")
    return (points + marker).properties(height=325).configure_axis(titlePadding=12)


model, x_train, y_train, x_test, y_test = load_model()
st.title("Jaki to irys?")
st.write("Zmień wymiary płatka i sprawdź, jak drzewo decyzyjne rozpoznaje gatunek.")

controls, chart = st.columns([2, 3], gap="large")
with controls:
    with st.container(border=True):
        st.subheader("Wymiary płatka")
        length = st.slider("Długość (cm)", 1.0, 6.9, 4.5, 0.1, format="%.1f")
        width = st.slider("Szerokość (cm)", 0.1, 2.5, 1.4, 0.1, format="%.1f")
        species, rules = classify(model, length, width)
        st.caption("PRZEWIDYWANY GATUNEK")
        colors = {"setosa": "green", "versicolor": "violet", "virginica": "orange"}
        st.subheader(f":{colors[species]}[*Iris {species}*]")
        for i, rule in enumerate(rules, start=1):
            st.write(f"**{i}.** {rule}")

with chart:
    st.subheader("Twój pomiar na tle danych")
    st.altair_chart(scatter(x_train, y_train, length, width), width="stretch", theme=None)
    st.caption("◆ Twój pomiar  ·  Kolorowe punkty to 120 kwiatów ze zbioru treningowego. Część się pokrywa.")

predictions = model.predict(x_test)
correct = int((predictions == y_test).sum())
with st.expander(f"Jak sprawdził się model?  ·  {correct} z {len(y_test)} trafień w teście"):
    st.write(
        "Drzewo uczy się na 120 przykładach. Pozostałe 30 kwiatów służy wyłącznie do testu. "
        "Oto pomyłki modelu przy tym podziale danych."
    )
    for (x, y), actual, predicted in zip(x_test, y_test, predictions):
        if actual != predicted:
            values = f"{x:.1f} × {y:.1f}".replace(".", ",")
            st.write(f"**{values} cm** · W danych *Iris {actual}*, model wskazał *Iris {predicted}*.")
    st.write("Model zawsze wybiera jeden z trzech gatunków, nawet dla nietypowej pary wymiarów.")
    st.caption("Dane [Iris, R. A. Fisher, UCI](https://doi.org/10.24432/C56C76) w wersji scikit-learn.")
