import networkx as nx
import matplotlib.pyplot as plt

# Create a directed graph
G = nx.DiGraph()

# Add nodes for the threads and resources
threads = ['HTTP-118', 'HTTP-139', 'HTTP-137']
resources = ['FlushService@453102e9', 'ValueListCache@ca3b4b2', 'Database']

# Add the threads and resources as nodes
G.add_nodes_from(threads + resources)

# Add edges for the waiting/holding relationships
# Define the waiting relations (thread -> resource they are waiting for)
G.add_edge('HTTP-118', 'FlushService@453102e9', color='red', label='waiting for')
G.add_edge('HTTP-139', 'ValueListCache@ca3b4b2', color='red', label='waiting for')
G.add_edge('HTTP-137', 'Database', color='red', label='waiting for')

# Define the holding relations (thread -> resource they hold)
G.add_edge('HTTP-139', 'FlushService@453102e9', color='green', label='holds')
G.add_edge('HTTP-137', 'ValueListCache@ca3b4b2', color='green', label='holds')

# Generate layout for the graph
pos = nx.spring_layout(G)

# Get edge colors and labels from the graph
edge_colors = [G[u][v]['color'] for u, v in G.edges()]
edge_labels = nx.get_edge_attributes(G, 'label')

# Draw the graph
plt.figure(figsize=(10, 8))
nx.draw(G, pos, with_labels=True, node_size=3000, node_color='skyblue', font_size=10, font_weight='bold', arrows=True)

# Draw edge labels (waiting/holding)
nx.draw_networkx_edge_labels(G, pos, edge_labels=edge_labels, font_size=10)

# Display the graph
plt.title("Thread Resource Blockage Visualization")
plt.show()
