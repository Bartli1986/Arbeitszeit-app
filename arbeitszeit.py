import streamlit as st
import datetime
import csv
import os

# ---------- Einstellungen ----------
SOLLSTUNDEN_PRO_WOCHE = 12 + 36/60  # 12:36 Stunden als Dezimal
DATEI = "arbeitszeiten.csv"
STARTDATUM = datetime.date(2025, 8, 1)  # fester Startpunkt

# ---------- Hilfsfunktionen ----------
def lade_daten():
    if not os.path.exists(DATEI):
        return []
    with open(DATEI, newline="") as f:
        reader = csv.reader(f)
        return [(datetime.date.fromisoformat(d), float(s)) for d, s in reader]

def speichere_daten(datum, stunden):
    daten = lade_daten()
    daten.append((datum, stunden))
    with open(DATEI, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerows(daten)

def berechne_ueberstunden(daten, nur_arbeitstage=False):
    letzter_tag = datetime.date.today()  # immer heute
    if nur_arbeitstage:
        tage = len(daten)  # nur Tage mit Einträgen
    else:
        tage = (letzter_tag - STARTDATUM).days + 1  # alle Tage ab STARTDATUM
    sollstunden = (tage / 7) * SOLLSTUNDEN_PRO_WOCHE
    iststunden = sum(s for _, s in daten)
    return iststunden - sollstunden

# ---------- UI ----------
st.title("📊 Überstunden-Rechner ab 1.8.2025")

# Eingabe
datum = st.date_input("Datum", datetime.date.today())

# Eingabe im hh:mm-Format
zeit_str = st.text_input("Gearbeitete Zeit (hh:mm)", "00:00")

stunden = 0.0
try:
    hh, mm = map(int, zeit_str.split(":"))
    stunden = hh + mm/60
except ValueError:
    st.error("Bitte im Format hh:mm eingeben (z. B. 07:30)")

if st.button("Speichern"):
    speichere_daten(datum, stunden)
    st.success("Eingabe gespeichert!")

# Checkbox für nur Arbeitstage
nur_arbeitstage = st.checkbox("Nur Tage mit Einträgen zählen", value=False)

# Anzeige der Überstunden
daten = lade_daten()
ueberstunden = berechne_ueberstunden(daten, nur_arbeitstage=nur_arbeitstage)
st.metric("Über-/Minusstunden", f"{ueberstunden:+.2f} Stunden")

# Tabelle anzeigen
if daten:
    st.subheader("Bisherige Einträge")
    st.table([{"Datum": d, "Stunden (dezimal)": s} for d, s in daten])
else:
    st.info("Noch keine Daten gespeichert.")

# Zurücksetzen-Button
if st.button("Alle Daten löschen"):
    if os.path.exists(DATEI):
        os.remove(DATEI)
        st.success("Alle Einträge wurden gelöscht.")
    else:
        st.info("Es gibt keine gespeicherten Daten.")
