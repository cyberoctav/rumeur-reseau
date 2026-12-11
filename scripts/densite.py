from rumeur_reseau.dynamique import simuler
from sknetwork.data import erdos_renyi
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter


# Paramètres des expériences

NB_INDIVIDUS = 100
NB_SIMU = 100
NB_DENSITES = 50
P_TRANSMISSION = 0.1
P_SATURATION = 0.2
SEUIL = 0.7
PAS_MAX = 100

TRANSMISSIONS = [0.05, 0.1, 0.2]


# Style des graphiques

plt.rcParams.update({
    "figure.facecolor": "white",
    "axes.facecolor": "white",
    "axes.edgecolor": "black",
    "axes.labelsize": 11,
    "axes.titlesize": 12,
    "axes.grid": False,
    "xtick.labelsize": 10,
    "ytick.labelsize": 10,
    "legend.fontsize": 10,
    "lines.linewidth": 1.5,
    "font.family": "sans-serif"
})


# Simulation de la propagation selon la densité

def experience_densite(nb_simu, densites, nb_individus,
                       p_transmission, p_saturation,
                       source=None, pas_max=100):

    tailles = np.zeros((len(densites), nb_simu))

    for i, q in enumerate(densites):

        for j in range(nb_simu):

            A = erdos_renyi(nb_individus, q)

            resultat = simuler(
                A,
                p_transmission,
                p_saturation,
                source,
                pas_max,
                trace=False
            )

            tailles[i, j] = resultat[0] / A.shape[0]

        print(
            f"Transmission = {p_transmission} | "
            f"Densité {i+1}/{len(densites)}"
        )

    return tailles


# Calcul du seuil théorique

def seuil_theorique(transmission, saturation):

    tau = transmission / (
        transmission + saturation
        - transmission * saturation
    )

    return 1 / tau


# Mise en forme commune des axes

def preparer_axe(ax):

    ax.set_xlabel(r"Paramètre de densité $p=nq$")
    ax.set_ylim(-0.02, 1.02)
    ax.yaxis.set_major_formatter(PercentFormatter(1))
    ax.grid(False)


# ==========================================================
# EXPERIENCE 1 : INFLUENCE DE LA DENSITE
# ==========================================================


# Graphique 1 : probabilité de diffusion large
# et proportion moyenne touchée

def graphique_bilan(p, tailles):

    proba = np.mean(tailles >= SEUIL, axis=1)
    moyenne = np.mean(tailles, axis=1)

    pc = seuil_theorique(P_TRANSMISSION, P_SATURATION)

    fig, ax = plt.subplots(figsize=(7, 4.5))

    ax.plot(
        p,
        proba,
        color="tab:blue",
        label=f"Probabilité de toucher au moins {SEUIL:.0%}"
    )

    ax.plot(
        p,
        moyenne,
        color="red",
        label="Proportion moyenne touchée"
    )

    ax.axvline(
        pc,
        linestyle="--",
        color="black",
        linewidth=1.2,
        label=fr"Seuil théorique $p_c={pc:.2f}$"
    )

    ax.set_ylabel("Probabilité / proportion")

    preparer_axe(ax)

    ax.set_xlim(p[0], p[-1])
    ax.legend(loc="lower right")

    fig.tight_layout()


# Graphique 2 : distribution des tailles finales

def graphique_distribution(p, tailles):

    # Classes de largeur 5 %
    bornes = np.linspace(0, 1, 21)

    distribution = []

    for ligne in tailles:

        hist, _ = np.histogram(ligne, bins=bornes)

        distribution.append(hist / len(ligne))

    distribution = np.array(distribution)

    # Délimitation des colonnes de la carte de chaleur

    milieux = (p[1:] + p[:-1]) / 2

    bords_p = np.r_[
        p[0] - (p[1] - p[0]) / 2,
        milieux,
        p[-1] + (p[-1] - p[-2]) / 2
    ]

    fig, ax = plt.subplots(figsize=(7, 4.5))

    carte = ax.pcolormesh(
        bords_p,
        bornes,
        distribution.T,
        cmap="Blues",
        vmin=0,
        vmax=1,
        shading="flat"
    )

    cbar = fig.colorbar(
        carte,
        ax=ax,
        format=PercentFormatter(1)
    )

    cbar.set_label("Fréquence des simulations")

    ax.axhline(
        SEUIL,
        color="red",
        linestyle="--",
        linewidth=1.2,
        label=f"Seuil de diffusion large ({SEUIL:.0%})"
    )

    ax.axvline(
        seuil_theorique(P_TRANSMISSION, P_SATURATION),
        color="black",
        linestyle=":",
        linewidth=1.2,
        label="Seuil théorique"
    )

    ax.set_xlabel(r"Paramètre de densité $p=nq$")
    ax.set_ylabel("Proportion finale touchée")

    ax.set_xlim(p[0], p[-1])
    ax.set_ylim(0, 1)

    ax.yaxis.set_major_formatter(PercentFormatter(1))

    ax.legend(loc="center right")

    fig.tight_layout()


# ==========================================================
# EXPERIENCE 2 : INFLUENCE DE LA DENSITE ET DE LA TRANSMISSION
# ==========================================================


# Graphiques 3 et 4 : comparaison des probabilités
# de diffusion large et des proportions moyennes touchées

def graphique_comparaison(p, resultats):

    fig, axes = plt.subplots(
        1, 2,
        figsize=(11, 4.5),
        sharey=True
    )

    couleurs = ["red", "tab:blue", "tab:green"]

    for i, (transmission, tailles) in enumerate(
        sorted(resultats.items())
    ):

        couleur = couleurs[i % len(couleurs)]

        proba = np.mean(tailles >= SEUIL, axis=1)
        moyenne = np.mean(tailles, axis=1)

        pc = seuil_theorique(
            transmission,
            P_SATURATION
        )

        label = fr"$p_{{trans}}={transmission:g}$"

        # Probabilité de diffusion large

        axes[0].plot(
            p,
            proba,
            color=couleur,
            label=label
        )

        # Proportion moyenne touchée

        axes[1].plot(
            p,
            moyenne,
            color=couleur,
            label=label
        )

        # Seuils théoriques

        for ax in axes:

            ax.axvline(
                pc,
                linestyle=":",
                color=couleur,
                linewidth=1
            )

        # Résultats numériques dans le terminal

        print(f"\nTransmission : {transmission}")
        print(f"Seuil théorique : {pc:.2f}")

        indices = np.flatnonzero(proba >= 0.5)

        if len(indices) > 0:

            print(
                "Première densité avec au moins 50 % "
                f"de diffusions larges : {p[indices[0]]:.2f}"
            )

        else:

            print("50 % de diffusions larges non atteints")


    axes[0].set_title("Probabilité de diffusion large")

    axes[0].set_ylabel(
        f"Probabilité de toucher au moins {SEUIL:.0%}"
    )

    axes[1].set_title("Taille moyenne de diffusion")

    axes[1].set_ylabel("Proportion moyenne touchée")

    for ax in axes:

        preparer_axe(ax)

        ax.set_xlim(p[0], p[-1])

        ax.legend(loc="lower right")

    fig.tight_layout()


# ==========================================================
# PROGRAMME PRINCIPAL
# ==========================================================

if __name__ == "__main__":

    # Probabilités de connexion du graphe d'Erdős-Rényi

    q = np.linspace(0, 0.2, NB_DENSITES)

    # Paramètre de densité utilisé dans le rapport

    p = NB_INDIVIDUS * q


    # EXPERIENCE 1

    tailles = experience_densite(
        nb_simu=NB_SIMU,
        densites=q,
        nb_individus=NB_INDIVIDUS,
        p_transmission=P_TRANSMISSION,
        p_saturation=P_SATURATION,
        source=None,
        pas_max=PAS_MAX
    )

    graphique_bilan(p, tailles)

    graphique_distribution(p, tailles)


    # EXPERIENCE 2

    # On conserve une densité sur deux pour limiter
    # le nombre de simulations supplémentaires.

    indices = np.unique(
        np.r_[np.arange(0, len(q), 2), len(q)-1]
    )

    q_comparaison = q[indices]

    p_comparaison = p[indices]

    # Réutilisation des simulations de la première expérience

    resultats = {
        P_TRANSMISSION: tailles[indices]
    }

    for transmission in TRANSMISSIONS:

        if transmission != P_TRANSMISSION:

            resultats[transmission] = experience_densite(
                nb_simu=NB_SIMU,
                densites=q_comparaison,
                nb_individus=NB_INDIVIDUS,
                p_transmission=transmission,
                p_saturation=P_SATURATION,
                source=None,
                pas_max=PAS_MAX
            )

    graphique_comparaison(p_comparaison, resultats)

    plt.show()