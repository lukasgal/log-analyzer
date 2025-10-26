import networkx as nx
import gravis as gv

class ThreadDependencyViewer:
    def __init__(self, thread_map, filter_catalina = False, title = "__TITLE__"):
        self.title = title
        self.thread_map = thread_map
        self.filter_catalina = filter_catalina
        self.normalized_map = self._normalize_latest_waits()
       
    def _normalize_latest_waits(self):
        normalized = {}
        for thread, logs in self.thread_map.items():
            if not logs:
                normalized[thread] = {"waiting_for": [], "logType": "UNKNOWN", "details" : None, "watched" : 0}
                continue
            latest_log = max(logs, key=lambda entry: entry.get("datetime", 0))
            waiting_for = latest_log.get("waiting_for")
            logLevel = latest_log.get("logType", "UNKNOWN")
            normalized[thread] = {
                "waiting_for": [waiting_for] if waiting_for else [],
                "logType": logLevel,
                "details" : latest_log.get("details"),
                "watched" : latest_log.get("watched"),
            }
        return normalized

    def filter_threads(self):
        threads = {}
        for thName, th in self.normalized_map.items():
            if not self.filter_catalina or thName.startswith("catalina"):
                threads[thName] = th
        return threads
        
    def generate_graph(self):
        G = nx.DiGraph()
        threads = self.filter_threads()
        G.add_node(self.title, label=self.title, color='black', size=30, shape='rectangle', opacity=0.7,
               label_color='red', label_size=30, border_color='black', border_size=3)
        for thread in threads:
            G.add_node(thread)
        for thread, info in threads.items():
            color = self.get_node_color(info['logType'])
            for target in info["waiting_for"]:
                G.add_edge(thread, target, color=color, status=info['logType'])
        print (G)
        return G

    def highlight_deadlock(self, G):
        cycles = list(nx.simple_cycles(G))
        print(f'cycles={cycles}')
        deadlocked_threads = set()
        for cycle in cycles:
            deadlocked_threads.update(cycle)
        return deadlocked_threads

    def get_node_color(self, logLevel):
        if logLevel == "BLOCKED":
            return 'orange'
        elif logLevel == "RUNNABLE":
            return 'green'
        elif logLevel == "WATCHED":
            return 'brown'
        elif logLevel == "TIMED_WAITING" or logLevel == "WAITING":
            return 'blue'
        else:
            return 'skyblue'


    def update_graph(self, event=None):
        
        G = self.generate_graph()
        
        # Identify deadlocked threads
        deadlocked_threads = self.highlight_deadlock(G)
        
        for node in G.nodes():
            if node in self.normalized_map:
                #print(f'node={node}')
                logLevel = self.normalized_map[node]["logType"]
                if node in deadlocked_threads:
                     G.nodes[node]["color"] = 'red'
                else:
                     G.nodes[node]["color"] = self.get_node_color(logLevel)
                G.nodes[node]["click"] = self.normalized_map[node]["details"]

                if self.normalized_map[node]["watched"] > 10000 and not node in deadlocked_threads:
                 G.nodes[node]["color"] = 'maroon'
            else:
                 G.nodes[node]["color"] = 'gray'
                 
            
            
        fig = gv.d3(G, show_edge_label=True, edge_label_data_source='status', use_links_force=True, node_label_font='Courier', graph_height=850, details_height=300)
        fig.display()

    

    def run(self):
        self.update_graph()

# Example Usage
if __name__ == "__main__":
    thread_map = {
        "catalina-Thread-A": [
            {"datetime": 1, "threadName": "Thread-A", "waiting_for": "catalina-Thread-C", "logType": "BLOCKED", "details": "Details to Thread - A", "watched" : 10},
            {"datetime": 2, "threadName": "Thread-A", "waiting_for": "catalina-Thread-C", "logType": "BLOCKED", "details": "Details to Thread - A2", "watched" : 10}
        ],
        "catalina-Thread-B": [
            {"datetime": 1, "threadName": "Thread-B", "waiting_for": "catalina-Thread-D", "logType": "RUNNING","details": "Details to Thread - B", "watched" : 10}
        ],
        "catalina-Thread-C": [
            {"datetime": 1, "threadName": "Thread-C", "waiting_for": "catalina-Thread-D", "logType": "TIMED_WAITING","details": "Details to Thread - C", "watched" : 10}
        ],
        "catalina-Thread-D": [
            {"datetime": 1, "threadName": "Thread-D", "waiting_for": "catalina-Thread-A", "logType": "BLOCKED", "watched" : 14100}
        ],
    }

    viewer = ThreadDependencyViewer(thread_map, title="My graph")
    viewer.run()
