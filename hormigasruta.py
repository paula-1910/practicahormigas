import random
import math

points = [(0,0), (1,5), (4,2), (6,6), (8,3), (3,7), (7,1)]
n = len(points)

# Matriz de distancias (grafo completo, ponderado)
dist = [[0.0]*n for _ in range(n)]
for i in range(n):
    for j in range(n):
        if i == j:
            dist[i][j] = 0.0
        else:
            dist[i][j] = math.dist(points[i], points[j])

# Parámetros del ACO
num_ants = 20          
alpha = 1.0            
beta = 5.0             
rho = 0.5              
Q = 100.0              
iterations = 100       

random.seed(42)        

# Feromonas: matriz simétrica asociada a aristas (i,j)
pheromone = [[1.0 for _ in range(n)] for _ in range(n)]

# Heurística: preferencia por aristas cortas
eta = [[0.0]*n for _ in range(n)]
for i in range(n):
    for j in range(n):
        if i == j:
            eta[i][j] = 0.0
        else:
            eta[i][j] = 1.0 / dist[i][j]

# Construir una solución (ruta) para una hormiga usando probabilidades sobre aristas
def build_route(start=0):
    route = [start]
    unvisited = set(range(n))
    unvisited.remove(start)
    current = start

    while unvisited:
        # calcular probabilidades de transición desde 'current' a cada nodo no visitado
        probs = []
        total = 0.0
        for j in unvisited:
            tau = pheromone[current][j] ** alpha
            heur = eta[current][j] ** beta
            val = tau * heur
            probs.append((j, val))
            total += val

        # normalizar y seleccionar por ruleta (probabilístico)
        if total == 0:
            # caso degenerado: escoger aleatoriamente
            next_city = random.choice(list(unvisited))
        else:
            r = random.random() * total
            acum = 0.0
            next_city = None
            for j, val in probs:
                acum += val
                if acum >= r:
                    next_city = j
                    break
            if next_city is None:
                # por seguridad, elegir el último
                next_city = probs[-1][0]

        route.append(next_city)
        unvisited.remove(next_city)
        current = next_city

    route.append(start)  # volver al origen para completar el ciclo
    return route

# Evaluar longitud total de una ruta (suma de pesos de aristas)
def route_length(route):
    L = 0.0
    for i in range(len(route)-1):
        a, b = route[i], route[i+1]
        L += dist[a][b]
    return L

# Actualización de feromonas: evaporación + depósito proporcional a la calidad
best_route = None
best_length = float('inf')

for it in range(1, iterations+1):
    all_routes = []

    # Cada hormiga construye su ruta
    for ant in range(num_ants):
        r = build_route(start=0)  # todas empiezan en el nodo 0 (origen)
        L = route_length(r)
        all_routes.append((r, L))

        # registrar mejor global
        if L < best_length:
            best_length = L
            best_route = r

    # Evaporación (se aplica a todas las aristas)
    for i in range(n):
        for j in range(n):
            pheromone[i][j] *= (1.0 - rho)

    # Depósito: cada hormiga deposita feromona inversamente proporcional a su longitud
    for r, L in all_routes:
        deposit = Q / L
        for i in range(len(r)-1):
            a, b = r[i], r[i+1]
            pheromone[a][b] += deposit
            pheromone[b][a] += deposit  # simétrico


# Resultado final
print('Mejor ruta encontrada (indices):', best_route)
print('Mejor ruta encontrada (coordenadas):', [points[i] for i in best_route])
print('Longitud mínima:', best_length)

# Mapeo explicativo:
for i in range(n):
    print(f'Nodo {i} -> {points[i]}')


# Visualización de la mejor ruta
import matplotlib.pyplot as plt

xs = [points[i][0] for i in best_route]
ys = [points[i][1] for i in best_route]

plt.figure(figsize=(6,6))
plt.plot(xs, ys, marker='o')

for i, (x, y) in enumerate(points):
    plt.text(x + 0.1, y + 0.1, str(i), fontsize=12)

plt.title('Mejor ruta encontrada (ACO)')
plt.xlabel('X')
plt.ylabel('Y')
plt.grid(True)
plt.show()


