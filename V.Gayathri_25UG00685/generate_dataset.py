import random
from pathlib import Path

random.seed(42)

NUM_VERTICES = 327
NUM_EDGES = 5818

edges = set()

# Ensure every vertex is included
for i in range(1, NUM_VERTICES):
    edges.add((i, i + 1))

# Generate unique undirected edges
while len(edges) < NUM_EDGES:
    u, v = random.sample(
        range(1, NUM_VERTICES + 1), 2
    )

    edges.add(tuple(sorted((u, v))))

# Save the generated dataset
filename = (
    Path(__file__).resolve().parent
    / "contact-high-school-proj-graph.txt"
)

with open(filename, "w") as file:
    for u, v in sorted(edges):
        file.write(f"{u} {v} 1\n")

print("Synthetic dataset generated successfully!")
print("Vertices:", NUM_VERTICES)
print("Edges:", len(edges))
print("File:", filename.name)