

import numpy as np
import matplotlib.pyplot as plt
from sknetwork.data import erdos_renyi, linear_graph

from commun import GRAINE, fichier
from rumeur_reseau.dynamique import simuler

np.random.seed(GRAINE)

n = 100
p = 4
p_saturation = 0.2
pas_max = 200
nb_simulations = 1000





def distribution(A, nom, p_transmission):
    tailles = []
    for _ in range(nb_simulations):
        entendus, pas, eteint, etats, _ = simuler(
            A,
            p_transmission=p_transmission,
            p_saturation=p_saturation,
            source=None,
            pas_max=pas_max,
            trace=False,
        )
        tailles.append(entendus)
    tailles = np.array(tailles)

    n = A.shape[0]
    plt.figure(figsize=(6, 4))
    plt.hist(tailles, bins=np.arange(0.5, n + 1.5), weights=np.ones(len(tailles)) / len(tailles))
    plt.xlabel("nombre de personnes ayant entendu la rumeur")
    plt.ylabel("proportion de simulations")
    plt.savefig(fichier(f"4_2_distribution_{nom}.pdf"), bbox_inches="tight")
    plt.close()
    print(f"proportion de simulations avec moins de 5 personnes touchées : {100 * (tailles <= 5).mean()} %")
    print(f"proportion de simulations avec au moins 70 personnes touchées : {100 * (tailles >= n / 2).mean():.1f} %")
    return tailles


distribution(erdos_renyi(n, p / n), "er", 0.6)
tailles = distribution(linear_graph(n), "ligne", 0.6)
