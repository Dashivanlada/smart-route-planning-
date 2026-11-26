import networkx as nx # type: ignore
import matplotlib.pyplot as plt # type: ignore
import heapq
import time
import math

# ---------------------------------------------------------
# 1. KHỞI TẠO BẢN ĐỒ VÀ DỮ LIỆU ĐỒ THỊ
# ---------------------------------------------------------
def create_map():
    """Tạo một đồ thị không gian trạng thái mẫu với tọa độ các điểm."""
    G = nx.Graph()
    
    # Định nghĩa các điểm (nodes) và tọa độ (x, y)
    nodes = {
        'A': (0, 0), 'B': (1, 3), 'C': (3, 1), 'D': (4, 4),
        'E': (2, -2), 'F': (5, -1), 'G': (7, 2), 'H': (6, 5),
        'I': (8, -2), 'J': (10, 1), 'Goal': (9, 4)
    }
    
    for node, pos in nodes.items():
        G.add_node(node, pos=pos)
        
    # Định nghĩa các cạnh (edges) và chi phí thực tế (khoảng cách)
    edges = [
        ('A', 'B', 3.16), ('A', 'C', 3.16), ('A', 'E', 2.82),
        ('B', 'D', 3.16), ('C', 'D', 3.16), ('C', 'F', 2.82),
        ('E', 'F', 3.16), ('D', 'H', 2.23), ('D', 'G', 3.6),
        ('F', 'I', 3.16), ('F', 'G', 3.6), ('G', 'Goal', 2.82),
        ('H', 'Goal', 3.16), ('I', 'J', 3.6), ('J', 'Goal', 3.16)
    ]
    
    for u, v, weight in edges:
        G.add_edge(u, v, weight=weight)
        
    return G, nodes

# ---------------------------------------------------------
# 2. HÀM PHỎNG ĐOÁN (HEURISTIC)
# ---------------------------------------------------------
def euclidean_distance(pos1, pos2):
    """Tính khoảng cách đường chim bay giữa 2 điểm[cite: 1, 2]."""
    return math.sqrt((pos1[0] - pos2[0])**2 + (pos1[1] - pos2[1])**2)

def calculate_heuristics(nodes, goal_node, graph=None):
    """Tính toán trước giá trị heuristic h(n) cho tất cả các điểm."""
    scale = 1.0
    if graph is not None:
        edge_scales = []
        for u, v, data in graph.edges(data=True):
            edge_distance = euclidean_distance(nodes[u], nodes[v])
            if edge_distance > 0:
                edge_scales.append(data['weight'] / edge_distance)
        if edge_scales:
            scale = min(scale, min(edge_scales))

    heuristics = {}
    goal_pos = nodes[goal_node]
    for node, pos in nodes.items():
        heuristics[node] = scale * euclidean_distance(pos, goal_pos)
    return heuristics


def reconstruct_path(came_from, start, goal):
    """Truy vết đường đi; trả về danh sách rỗng nếu không tới được đích."""
    path = []
    current = goal
    while current != start:
        if current not in came_from:
            return []
        path.append(current)
        current = came_from[current]
    path.append(start)
    path.reverse()
    return path

# ---------------------------------------------------------
# 3. THUẬT TOÁN GREEDY BEST-FIRST SEARCH (GBFS)
# ---------------------------------------------------------
def greedy_best_first_search(graph, start, goal, heuristics):
    """
    Thuật toán GBFS: Ưu tiên chọn nút có h(n) nhỏ nhất[cite: 1, 2].
    Chỉ quan tâm đến tương lai (khoảng cách đến đích), bỏ qua chi phí đã đi[cite: 5].
    """
    start_time = time.time()
    open_set = []
    heapq.heappush(open_set, (heuristics[start], start))
    
    came_from = {}
    visited = set()
    nodes_expanded = 0
    
    while open_set:
        _, current = heapq.heappop(open_set)
        nodes_expanded += 1
        
        if current == goal:
            break
            
        visited.add(current)
        
        for neighbor in graph.neighbors(current):
            if neighbor not in visited:
                if neighbor not in [i[1] for i in open_set]:
                    came_from[neighbor] = current
                    heapq.heappush(open_set, (heuristics[neighbor], neighbor))
                    
    path = reconstruct_path(came_from, start, goal)
    path_cost = (
        sum(graph[path[i]][path[i+1]]['weight'] for i in range(len(path)-1))
        if path else float('inf')
    )
    
    execution_time = time.time() - start_time
    return path, path_cost, nodes_expanded, execution_time

# ---------------------------------------------------------
# 4. THUẬT TOÁN A* SEARCH (Đã sửa lỗi)
# ---------------------------------------------------------
def a_star_search(graph, start, goal, heuristics):
    """
    Thuật toán A*: Hàm ưu tiên f(n) = g(n) + h(n).
    Kết hợp chi phí đã đi g(n) và ước lượng còn lại h(n) để tìm đường tối ưu.
    """
    start_time = time.time()
    open_set = []
    # heapq.heappush(open_set, (f_score, node))
    # Tuple chỉ cần 2 phần tử: (f_score, node)
    heapq.heappush(open_set, (heuristics[start], start)) 
    
    came_from = {}
    g_score = {node: float('inf') for node in graph.nodes()}
    g_score[start] = 0
    
    nodes_expanded = 0
    
    while open_set:
        # Chỉ pop ra f_score và current node. Bỏ qua f_score vì không cần dùng lại
        _, current = heapq.heappop(open_set) 
        nodes_expanded += 1
        
        if current == goal:
            break
            
        for neighbor in graph.neighbors(current):
            tentative_g_score = g_score[current] + graph[current][neighbor]['weight']
            
            if tentative_g_score < g_score[neighbor]:
                came_from[neighbor] = current
                g_score[neighbor] = tentative_g_score
                f_score = tentative_g_score + heuristics[neighbor]
                
                # Để tối ưu, chỉ add vào queue nếu neighbor chưa có trong queue 
                # (hoặc có cách viết chuẩn hơn là cứ add vào, Hàng đợi ưu tiên sẽ tự xử lý)
                # Dưới đây là cách viết chuẩn và an toàn nhất cho A*
                heapq.heappush(open_set, (f_score, neighbor))
                    
    path = reconstruct_path(came_from, start, goal)
    
    # Tính tổng chi phí
    path_cost = g_score[goal] if path else float('inf')
    execution_time = time.time() - start_time
    
    return path, path_cost, nodes_expanded, execution_time

# ---------------------------------------------------------
# 5. TRỰC QUAN HÓA (VISUALIZATION) DÀNH CHO BÁO CÁO
# ---------------------------------------------------------
def plot_graph_with_path(graph, nodes, path, title, color):
    """Vẽ đồ thị và làm nổi bật đường đi tìm được."""
    pos = nx.get_node_attributes(graph, 'pos')
    
    plt.figure(figsize=(10, 6))
    plt.title(title)
    
    # Vẽ toàn bộ bản đồ
    nx.draw(graph, pos, with_labels=True, node_color='lightgray', 
            node_size=600, font_weight='bold', font_color='black')
    
    # Vẽ trọng số các cạnh
    labels = nx.get_edge_attributes(graph, 'weight')
    nx.draw_networkx_edge_labels(graph, pos, edge_labels=labels)
    
    # Làm nổi bật đường đi
    path_edges = list(zip(path, path[1:]))
    nx.draw_networkx_nodes(graph, pos, nodelist=path, node_color=color, node_size=700)
    nx.draw_networkx_edges(graph, pos, edgelist=path_edges, edge_color=color, width=3)
    
    plt.show()

# ---------------------------------------------------------
# 6. THỰC THI CHÍNH (MAIN ENTRY)
# ---------------------------------------------------------
if __name__ == "__main__":
    # 1. Khởi tạo dữ liệu
    G, nodes = create_map()
    start_node = 'A'
    goal_node = 'Goal'
    heuristics = calculate_heuristics(nodes, goal_node, G)
    
    print(f"--- ĐÁNH GIÁ HIỆU NĂNG TÌM ĐƯỜNG TỪ {start_node} ĐẾN {goal_node} ---\n")
    
    # 2. Chạy Greedy Best-First Search
    gbfs_path, gbfs_cost, gbfs_nodes, gbfs_time = greedy_best_first_search(G, start_node, goal_node, heuristics)
    print("1. GREEDY BEST-FIRST SEARCH (GBFS)")
    print(f"- Đường đi: {' -> '.join(gbfs_path)}")
    print(f"- Tổng chi phí (Path Cost): {gbfs_cost:.2f}")
    print(f"- Số nút mở rộng (Nodes Expanded): {gbfs_nodes}")
    print(f"- Thời gian chạy: {gbfs_time:.6f} giây\n")
    
    # 3. Chạy A* Search
    astar_path, astar_cost, astar_nodes, astar_time = a_star_search(G, start_node, goal_node, heuristics)
    print("2. A* SEARCH")
    print(f"- Đường đi: {' -> '.join(astar_path)}")
    print(f"- Tổng chi phí (Path Cost): {astar_cost:.2f}")
    print(f"- Số nút mở rộng (Nodes Expanded): {astar_nodes}")
    print(f"- Thời gian chạy: {astar_time:.6f} giây\n")
    
    # 4. In trực quan
    print("Đang hiển thị bản đồ trực quan (Hãy đóng cửa sổ hình ảnh thứ nhất để xem hình thứ hai)...")
    plot_graph_with_path(G, nodes, gbfs_path, "Greedy Best-First Search Path", "orange")
    plot_graph_with_path(G, nodes, astar_path, "A* Search Path", "lightgreen")