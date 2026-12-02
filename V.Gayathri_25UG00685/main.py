
from collections import defaultdict
from itertools import combinations
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DATA_FILE = BASE_DIR / "contact-high-school-proj-graph.txt"

BETA = 0.1
MAX_LENGTH = 6


# 1. Read graph using adjacency lists
def load_graph(filename):
    graph = defaultdict(set)

    with open(filename, "r") as file:
        for line in file:
            line = line.strip()

            if not line or line.startswith("#"):
                continue

            u, v, w = map(int, line.split())

            # Ignore self-loops and edge weights
            if u != v:
                graph[u].add(v)
                graph[v].add(u)

    return graph


# 2. Find all nonexistent edges
def find_non_edges(graph):
    non_edges = []

    for u, v in combinations(sorted(graph), 2):
        if v not in graph[u]:
            non_edges.append((u, v))

    return non_edges


# 3. Calculate Jaccard coefficient
def jaccard_score(graph, u, v):
    common = graph[u] & graph[v]
    union = graph[u] | graph[v]

    if len(union) == 0:
        return 0.0

    return len(common) / len(union)


# 4. Calculate Jaccard rankings
def calculate_jaccard(graph, non_edges):
    results = []

    for u, v in non_edges:
        score = jaccard_score(graph, u, v)
        results.append((u, v, score))

    results.sort(key=lambda x: (-x[2], x[0], x[1]))

    return results


# 5. Count walks of different lengths
# using adjacency lists and dynamic programming
def katz_from_source(graph, source):
    counts = {source: 1}
    scores = defaultdict(float)

    for length in range(1, MAX_LENGTH + 1):
        next_counts = defaultdict(int)

        for node, count in counts.items():
            for neighbour in graph[node]:
                next_counts[neighbour] += count

        counts = next_counts

        if length >= 2:
            for node, count in counts.items():
                scores[node] += (BETA ** length) * count

    return scores


# 6. Calculate Katz rankings
def calculate_katz(graph, non_edges):
    candidates = defaultdict(list)

    for u, v in non_edges:
        candidates[u].append(v)

    results = []

    for u in candidates:
        scores = katz_from_source(graph, u)

        for v in candidates[u]:
            results.append((u, v, scores.get(v, 0.0)))

    results.sort(key=lambda x: (-x[2], x[0], x[1]))

    return results


# 7. Save and display top K results
def display_results(results, k, filename, title):
    print("\n" + "=" * 55)
    print(title)
    print("=" * 55)

    header = f"{'Rank':<8}{'Node 1':<10}{'Node 2':<10}{'Score':>15}"

    print(header)
    print("-" * 55)

    with open(BASE_DIR / filename, "w") as file:
        file.write(title + "\n")
        file.write(header + "\n")
        file.write("-" * 55 + "\n")

        for rank, (u, v, score) in enumerate(results[:k], 1):
            row = f"{rank:<8}{u:<10}{v:<10}{score:>15.6f}"

            print(row)
            file.write(row + "\n")

    print(f"\nResults saved to {filename}")


# 8. Main program
def main():
    print("=" * 55)
    print("         LINK PREDICTION IN SOCIAL NETWORKS")
    print("=" * 55)

    try:
        graph = load_graph(DATA_FILE)

    except FileNotFoundError:
        print("\nERROR: Dataset file not found!")
        print("Place contact-high-school-proj-graph.txt")
        print("in the same folder as main.py.")
        return

    vertices = len(graph)
    edges = sum(len(neighbours)
                for neighbours in graph.values()) // 2

    total_possible = vertices * (vertices - 1) // 2

    non_edges = find_non_edges(graph)

    print("\nGRAPH INFORMATION")
    print("Number of vertices:", vertices)
    print("Number of existing edges:", edges)
    print("Total possible edges:", total_possible)
    print("Number of nonexistent edges:", len(non_edges))

    if not non_edges:
        print("No nonexistent edges to predict.")
        return

    while True:
        try:
            k = int(input("\nEnter K (number of predictions): "))

            if 1 <= k <= len(non_edges):
                break

            print("Enter K between 1 and", len(non_edges))

        except ValueError:
            print("Please enter a valid integer.")

    print("\nCalculating Jaccard scores...")

    jaccard_results = calculate_jaccard(graph, non_edges)

    display_results(
        jaccard_results,
        k,
        "Jaccard.txt",
        "TOP K JACCARD PREDICTIONS"
    )

    print("\nCalculating Katz scores... Please wait.")

    katz_results = calculate_katz(graph, non_edges)

    display_results(
        katz_results,
        k,
        "Katz.txt",
        "TOP K KATZ PREDICTIONS"
    )

    print("\n" + "=" * 55)
    print("LINK PREDICTION COMPLETED SUCCESSFULLY")
    print("=" * 55)


if __name__ == "__main__":
    main()
