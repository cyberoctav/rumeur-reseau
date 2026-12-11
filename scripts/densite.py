from rumeur_reseau.dynamique import simuler
from sknetwork.data import erdos_renyi
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter

n = 100
s = 100
p_trans = 0.1
p_sat = 0.2
seuil = 0.7
pas_max = 100

q = np.linspace(0,0.2,50)
p = n*q

transmissions = [0.05,0.1,0.2]


def experience(q,p_trans):
    T = np.zeros((len(q),s))

    for i in range(len(q)):
        for j in range(s):
            G = erdos_renyi(n,q[i])
            resultat = simuler(G,p_trans,p_sat,0.0,None,pas_max,trace=False)
            T[i,j] = resultat[0]/n

        print(p_trans,i+1,len(q))

    return T


def seuil_theorique(p_trans):
    tau = p_trans/(p_trans+p_sat-p_trans*p_sat)
    return 1/tau


# Graphe 1 : influence de la densité

T = experience(q,p_trans)

proba = np.mean(T >= seuil,axis=1)
moyenne = np.mean(T,axis=1)

pc = seuil_theorique(p_trans)

plt.figure(figsize=(7,4.5))

plt.plot(p,proba,color="blue",label="Probabilité de toucher au moins 70 %")
plt.plot(p,moyenne,color="red",label="Proportion moyenne touchée")
plt.axvline(pc,color="black",linestyle="--",label="Seuil théorique")

plt.xlabel("Paramètre de densité p = nq")
plt.ylabel("Probabilité / proportion")
plt.xlim(p[0],p[-1])
plt.ylim(-0.02,1.02)
plt.gca().yaxis.set_major_formatter(PercentFormatter(1))
plt.legend(loc="lower right")
plt.tight_layout()


# Graphe 2 : distribution des tailles finales

bornes = np.linspace(0,1,21)
D = np.zeros((len(q),20))

for i in range(len(q)):
    hist = np.histogram(T[i,:],bins=bornes)[0]
    D[i,:] = hist/s

bords = np.linspace(p[0]-(p[1]-p[0])/2,
                    p[-1]+(p[1]-p[0])/2,len(p)+1)

plt.figure(figsize=(7,4.5))

plt.pcolormesh(bords,bornes,D.T,cmap="Blues",vmin=0,vmax=1)
c = plt.colorbar(format=PercentFormatter(1))
c.set_label("Fréquence des simulations")

plt.axhline(seuil,color="red",linestyle="--",label="Seuil de diffusion large")
plt.axvline(pc,color="black",linestyle=":",label="Seuil théorique")

plt.xlabel("Paramètre de densité p = nq")
plt.ylabel("Proportion finale touchée")
plt.xlim(p[0],p[-1])
plt.ylim(0,1)
plt.gca().yaxis.set_major_formatter(PercentFormatter(1))
plt.legend(loc="center right")
plt.tight_layout()


# Graphes 3 et 4 : influence de la probabilité de transmission

indices = np.unique(np.r_[np.arange(0,len(q),2),len(q)-1])

q2 = q[indices]
p2 = p[indices]

couleurs = ["red","blue","green"]

fig, ax = plt.subplots(1,2,figsize=(11,4.5),sharey=True)

for i in range(len(transmissions)):
    a = transmissions[i]

    if a == p_trans:
        T2 = T[indices,:]
    else:
        T2 = experience(q2,a)

    proba = np.mean(T2 >= seuil,axis=1)
    moyenne = np.mean(T2,axis=1)

    pc = seuil_theorique(a)

    ax[0].plot(p2,proba,color=couleurs[i],label="p_trans = "+str(a))
    ax[1].plot(p2,moyenne,color=couleurs[i],label="p_trans = "+str(a))

    ax[0].axvline(pc,color=couleurs[i],linestyle=":")
    ax[1].axvline(pc,color=couleurs[i],linestyle=":")

    print("Transmission :",a)
    print("Seuil théorique :",round(pc,2))

    I = np.where(proba >= 0.5)[0]

    if len(I) > 0:
        print("Densité pour 50 % de diffusions larges :",p2[I[0]])
    else:
        print("50 % de diffusions larges non atteints")


ax[0].set_title("Probabilité de diffusion large")
ax[0].set_ylabel("Probabilité de toucher au moins 70 %")

ax[1].set_title("Taille moyenne de diffusion")
ax[1].set_ylabel("Proportion moyenne touchée")

for i in range(2):
    ax[i].set_xlabel("Paramètre de densité p = nq")
    ax[i].set_xlim(p2[0],p2[-1])
    ax[i].set_ylim(-0.02,1.02)
    ax[i].yaxis.set_major_formatter(PercentFormatter(1))
    ax[i].legend(loc="lower right")

plt.tight_layout()
plt.show()