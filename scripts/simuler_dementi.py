import numpy as np
import matplotlib.pyplot as plt
from sknetwork.data import erdos_renyi
from rumeur_reseau.dynamique import simuler_dementi


def experience_dementi(nb_simu, nb_proba, nb_individus,
                       densite, p_transmission,
                       p_saturation, p_oubli, pas_max):

    probabilites = np.linspace(0, 0.6, nb_proba)

    moyennes_rumeur = []
    moyennes_dementi = []

    for p_dementi in probabilites:

        simulations_rumeur = []
        simulations_dementi = []

        for j in range(nb_simu):

            A = erdos_renyi(
                nb_individus,
                densite / nb_individus
            )

            resultat = simuler_dementi(
                A,
                p_transmission,
                p_saturation,
                p_oubli,
                p_dementi,
                source=None,
                source_dementi=None,
                pas_max=pas_max,
                trace=False
            )

            simulations_rumeur.append(
                resultat[0] / nb_individus
            )

            simulations_dementi.append(
                resultat[1] / nb_individus
            )

        moyennes_rumeur.append(
            np.mean(simulations_rumeur)
        )

        moyennes_dementi.append(
            np.mean(simulations_dementi)
        )

        print(f"Transmission du démenti : {p_dementi:.2f}")

    return probabilites, moyennes_rumeur, moyennes_dementi

if __name__ == "__main__":

    p_transmission = 0.3

    x, y_rumeur, y_dementi = experience_dementi(
        nb_simu=300,
        nb_proba=13,
        nb_individus=100,
        densite=4,
        p_transmission=p_transmission,
        p_saturation=0.2,
        p_oubli=0,
        pas_max=100
    )

    plt.figure(figsize=(7, 4.5))

    plt.plot(
        x, y_rumeur,
        color="red",
        label="Rumeur"
    )

    plt.plot(
        x, y_dementi,
        color="tab:blue",
        label="Démenti"
    )

    plt.axvline(
        p_transmission,
        color="black",
        linestyle="--",
        linewidth=1,
        label="Probabilités de transmission égales"
    )

    plt.xlabel("Probabilité de transmission du démenti")
    plt.ylabel("Proportion moyenne d'individus touchés")

    plt.ylim(0, 1)
    plt.xlim(0, 0.6)

    plt.legend()
    plt.tight_layout()
    plt.show()