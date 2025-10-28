import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt

st.title("Helmet-kirjastojen lainatuimmat ja vähiten lainatut kirjat")
df = pd.read_csv("data.csv", sep=";")

# --- NIMIMUUTOKSET ---
df = df.rename(columns={
    "Nimeke": "Kirjan nimi"
})


#TILASTOLLISET TUNNUSLUVUT
st.subheader("Tilastolliset tunnusluvut kaikista lainauksista")

# Kaikki lainauskerrat
kaikki_lainaukset = df["Lainauskerrat"].dropna()
if not kaikki_lainaukset.empty:
    # Minimi ja maksimi indeksien avulla
    min_idx = kaikki_lainaukset.idxmin()
    max_idx = kaikki_lainaukset.idxmax()

    kaikki_stats = {
        "Yhteensä": f"{kaikki_lainaukset.sum():.2f}",
        "Minimi": f"{kaikki_lainaukset[min_idx]:.2f} ({df.loc[min_idx, 'Kirjan nimi']})",
        "Maksimi": f"{kaikki_lainaukset[max_idx]:.2f} ({df.loc[max_idx, 'Kirjan nimi']})",
        "Keskiarvo": f"{kaikki_lainaukset.mean():.2f}",
        "Mediaani": f"{kaikki_lainaukset.median():.2f}",
        "Moodi": f"{kaikki_lainaukset.mode().iloc[0]:.2f}" if not kaikki_lainaukset.mode().empty else "-",
    }

    st.table(pd.DataFrame(kaikki_stats, index=["Lainauskerrat"]).T)


# --- VUOSISUODATIN ---
st.subheader("Valitse tarkasteltava Vuosi")
Vuosi_vaihtoehdot = ["Kaikki"] + sorted(df["Vuosi"].dropna().unique().tolist())
valittu_Vuosi = st.selectbox("Vuosi", Vuosi_vaihtoehdot)

# Suodatus valinnan mukaan
if valittu_Vuosi != "Kaikki":
    df = df[df["Vuosi"] == valittu_Vuosi]


# --- SELECTBOX LAJIN VALINTAAN (Aikuisten/Lastenkirjat) ---
st.subheader("Valitse kirjatyyppi")
lajit = df["Kirja"].dropna().unique()
valittu_laji = st.selectbox("Aikuistenkirjat / Lastenkirjat", sorted(lajit))

df_laji = df[df["Kirja"] == valittu_laji]


# --- TOP 10 lainatut ---
st.subheader(f"🔝 10 lainatuinta kirjaa ({valittu_laji})")
top10 = df_laji.sort_values(by="Lainauskerrat", ascending=False).drop_duplicates(subset=["Kirjan nimi"]).head(10)
st.dataframe(top10[["Kirjan nimi", "Tekijä", "Lainauskerrat"]])

fig1, ax1 = plt.subplots(figsize=(8,5))
ax1.barh(top10["Kirjan nimi"], top10["Lainauskerrat"], color="skyblue")
ax1.invert_yaxis()
ax1.set_xlabel("Lainauskerrat")
ax1.set_ylabel("Kirja")
ax1.set_title(f"Top 10 lainatuinta kirjaa ({valittu_laji})")
st.pyplot(fig1)

# --- BOTTOM 10 vähiten lainatut ---
st.subheader(f"🔻 10 vähiten lainattua kirjaa ({valittu_laji})")
bottom10 = df_laji.sort_values(by="Lainauskerrat", ascending=True).drop_duplicates(subset=["Kirjan nimi"]).head(10)
st.dataframe(bottom10[["Kirjan nimi", "Tekijä", "Lainauskerrat"]])

fig2, ax2 = plt.subplots(figsize=(8,5))
ax2.barh(bottom10["Kirjan nimi"], bottom10["Lainauskerrat"], color="lightcoral")
ax2.invert_yaxis()
ax2.set_xlabel("Lainauskerrat")
ax2.set_ylabel("Kirja")
ax2.set_title(f"Bottom 10 vähiten lainattua kirjaa ({valittu_laji})")
st.pyplot(fig2)


# --- TEKIJÄSUODATIN ---
st.subheader("Valitse kirjailija")

# Tiedostossa samoja kirjailijoita eri nimimuodoissa, karsitaan niitä normalisoimalla nimet
def siisti_nimi(nimi):
    if pd.isna(nimi):
        return ""
    nimi = nimi.replace("&", "").replace(",", "").replace(".", "")
    nimi = nimi.replace("kirjoittaja", "")  # poistetaan sana kirjoittaja joka usein nimen lopussa
    nimi = " ".join(nimi.split())  # poistetaan tuplavälit
    return nimi

# Lisätään normalisoitu sarake
df["Tekijä_normalisoitu"] = df["Tekijä"].apply(siisti_nimi)

Tekijät_normalisoidut = sorted(df["Tekijä_normalisoitu"].dropna().unique())


# Selectbox
valittu_Tekijä_norm = st.selectbox("Kirjailijan teosten lainaukset", Tekijät_normalisoidut)

df_Tekijä = df[df["Tekijä_normalisoitu"] == valittu_Tekijä_norm]
df_Tekijä_unique = df_Tekijä.drop_duplicates(subset=["Kirjan nimi"])

# Näytä kaikki nimet joilla kirjailija tiedostossa
alkuperäiset_nimet = sorted(df_Tekijä["Tekijä"].dropna().unique().tolist())
if len(alkuperäiset_nimet) > 1:
    st.info(f"Sama kirjailija esiintyy tiedostossa {len(alkuperäiset_nimet)} eri muodossa:")
    for n in alkuperäiset_nimet:
        st.write("•", n)
else:
    st.info("Tämä kirjailija esiintyy tiedostossa vain tässä muodossa.")


st.dataframe(df_Tekijä_unique[["Kirjan nimi", "Lainauskerrat"]])



# --- TEKIJÄN LAINAUKSET (PIIRAKKAKAAVIO) ---
st.subheader(f"Lainaukset kirjailijalta: {valittu_Tekijä_norm}")

if not df_Tekijä_unique.empty:
    lainaukset = df_Tekijä_unique["Lainauskerrat"].tolist()
    labels = df_Tekijä_unique["Kirjan nimi"].tolist()

    fig, ax = plt.subplots()

    if len(lainaukset) == 1:
        # Jos vain yksi kirja → piirretään täysi ympyrä; ilman tätä ei tule ympyrää jos vain yksi tuloksena
        ax.pie([1], colors=["skyblue"], startangle=90)
        ax.text(0, 0, "100%", ha="center", va="center", fontsize=12, fontweight="bold")
        ax.legend(labels, loc="center left", bbox_to_anchor=(1, 0.5))
    else:
        # Useampi kirja → piirretään normaalisti
        ax.pie(lainaukset, labels=labels, autopct='%1.1f%%', startangle=40)

    st.pyplot(fig)
else:
    st.write("Ei lainattuja teoksia valitulta kirjailijalta.")



# TILASTOLLISET TUNNUSLUVUT
st.subheader("Tilastolliset tunnusluvut valitun kirjailijan teosten lainauksista")
if not df_Tekijä_unique.empty:
        tekija_lainaukset = df_Tekijä_unique["Lainauskerrat"].dropna()
        muut_lainaukset = df[~df["Tekijä_normalisoitu"].isin([valittu_Tekijä_norm])]["Lainauskerrat"].dropna()

        def tunnusluvut(sarja):
            return {
                "Minimi": sarja.min(),
                "Maksimi": sarja.max(),
                "Keskiarvo": sarja.mean(),
                "Mediaani": sarja.median(),
                "Moodi": sarja.mode().iloc[0] if not sarja.mode().empty else "-",
                "Alakvartiili (Q1)": sarja.quantile(0.25),
                "Yläkvartiili (Q3)": sarja.quantile(0.75),
                "Varianssi": sarja.var()
            }

        tekija_stats = tunnusluvut(tekija_lainaukset)
        muut_stats = tunnusluvut(muut_lainaukset)

        df_stats = pd.DataFrame({
            f"{valittu_Tekijä_norm}": tekija_stats,
            "Muut": muut_stats
        })

        st.markdown(f"** _{valittu_Tekijä_norm}_ vs. muut tekijät**")
        st.table(df_stats)

vertaus = tekija_lainaukset.mean() - muut_lainaukset.mean()
fig = plt.figure()
ax = fig.add_subplot(111)
ax.bar([valittu_Tekijä_norm, "Muut"], [tekija_lainaukset.mean(), muut_lainaukset.mean()])
ax.set_title(f"Lainausten keskiarvot")

ax.set_xticks([valittu_Tekijä_norm, "Muut"])
ax.set_xticklabels([valittu_Tekijä_norm, "Muut"])
ax.text(0, tekija_lainaukset.mean(), f"{tekija_lainaukset.mean():.1f}", ha="center", va="center", fontsize=12, fontweight="bold")
ax.text(1, muut_lainaukset.mean(), f"{muut_lainaukset.mean():.1f}", ha="center", va="center", fontsize=12, fontweight="bold")

st.pyplot(fig)    

plt.show()