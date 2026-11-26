// ============================================================
// graph.js — Smart Route Planning System
// Greedy Best-First Search & A* on a Weighted Road Network
// ============================================================
// Mạng lưới giao thông giả lập gồm 10 nút, 17 cạnh vô hướng.
// Tọa độ dùng hệ trục trừu tượng (x ∈ [1,11], y ∈ [1,9]).
// Để hiển thị trên canvas/SVG, nhân tọa độ với DISPLAY_SCALE
// và cộng thêm DISPLAY_OFFSET.
// ============================================================

const graphData = {
  // ================== NODES ==================
  nodes: [
    { id: 'A', name: 'City Hall',       x: 1,  y: 5 },
    { id: 'B', name: 'Central Market',  x: 3,  y: 2 },
    { id: 'C', name: 'University',      x: 2,  y: 8 },
    { id: 'D', name: 'Hospital',        x: 5,  y: 1 },
    { id: 'E', name: 'Town Square',     x: 5,  y: 5 },
    { id: 'F', name: 'Museum',          x: 4,  y: 9 },
    { id: 'G', name: 'Train Station',   x: 8,  y: 2 },
    { id: 'H', name: 'Library',         x: 8,  y: 7 },
    { id: 'I', name: 'Airport',         x: 11, y: 1 },
    { id: 'J', name: 'Stadium',         x: 11, y: 6 },
  ],

  // ================== EDGES (Undirected) ==================
  edges: [
    { from: 'A', to: 'B', weight: 4  },
    { from: 'A', to: 'C', weight: 4  },
    { from: 'A', to: 'E', weight: 5  },
    { from: 'B', to: 'D', weight: 3  },
    { from: 'B', to: 'E', weight: 4  },
    { from: 'C', to: 'E', weight: 5  },
    { from: 'C', to: 'F', weight: 3  },
    { from: 'D', to: 'E', weight: 7  },
    { from: 'D', to: 'G', weight: 4  },
    { from: 'E', to: 'G', weight: 5  },
    { from: 'E', to: 'H', weight: 9  },
    { from: 'F', to: 'H', weight: 5  },
    { from: 'G', to: 'H', weight: 6  },
    { from: 'G', to: 'I', weight: 4  },
    { from: 'G', to: 'J', weight: 8  },
    { from: 'H', to: 'J', weight: 4  },
    { from: 'I', to: 'J', weight: 6  },
  ],

  // ================== ADJACENCY LIST ==================
  // Mỗi nút ánh xạ tới danh sách { node, weight } của các nút kề.
  // Vì đồ thị vô hướng nên mỗi cạnh xuất hiện ở cả hai phía.
  adjacencyList: {
    A: [
      { node: 'B', weight: 4 },
      { node: 'C', weight: 4 },
      { node: 'E', weight: 5 },
    ],
    B: [
      { node: 'A', weight: 4 },
      { node: 'D', weight: 3 },
      { node: 'E', weight: 4 },
    ],
    C: [
      { node: 'A', weight: 4 },
      { node: 'E', weight: 5 },
      { node: 'F', weight: 3 },
    ],
    D: [
      { node: 'B', weight: 3 },
      { node: 'E', weight: 7 },
      { node: 'G', weight: 4 },
    ],
    E: [
      { node: 'A', weight: 5 },
      { node: 'B', weight: 4 },
      { node: 'C', weight: 5 },
      { node: 'D', weight: 7 },
      { node: 'G', weight: 5 },
      { node: 'H', weight: 9 },
    ],
    F: [
      { node: 'C', weight: 3 },
      { node: 'H', weight: 5 },
    ],
    G: [
      { node: 'D', weight: 4 },
      { node: 'E', weight: 5 },
      { node: 'H', weight: 6 },
      { node: 'I', weight: 4 },
      { node: 'J', weight: 8 },
    ],
    H: [
      { node: 'E', weight: 9 },
      { node: 'F', weight: 5 },
      { node: 'G', weight: 6 },
      { node: 'J', weight: 4 },
    ],
    I: [
      { node: 'G', weight: 4 },
      { node: 'J', weight: 6 },
    ],
    J: [
      { node: 'G', weight: 8 },
      { node: 'H', weight: 4 },
      { node: 'I', weight: 6 },
    ],
  },
};

// ================== NODE LOOKUP MAP ==================
const nodeMap = {};
graphData.nodes.forEach((n) => {
  nodeMap[n.id] = n;
});

// ================== HEURISTIC FUNCTION ==================
/**
 * Tính khoảng cách Euclidean giữa hai nút dựa trên tọa độ.
 * Đây là heuristic admissible và consistent cho A*.
 *
 * @param {string} nodeId  - ID nút hiện tại
 * @param {string} goalId  - ID nút đích
 * @returns {number}       - Khoảng cách Euclidean ước lượng
 */
function heuristic(nodeId, goalId) {
  const n = nodeMap[nodeId];
  const g = nodeMap[goalId];
  return Math.sqrt((n.x - g.x) ** 2 + (n.y - g.y) ** 2);
}

// ================== DISPLAY HELPERS ==================
const DISPLAY_SCALE    = 65;
const DISPLAY_OFFSET_X = 30;
const DISPLAY_OFFSET_Y = 20;

/**
 * Chuyển đổi tọa độ trừu tượng sang tọa độ pixel để vẽ trên canvas.
 * Canvas đề xuất: 800 × 650 px.
 *
 * @param {string} nodeId
 * @returns {{ x: number, y: number }}
 */
function getDisplayCoords(nodeId) {
  const node = nodeMap[nodeId];
  return {
    x: node.x * DISPLAY_SCALE + DISPLAY_OFFSET_X,
    y: node.y * DISPLAY_SCALE + DISPLAY_OFFSET_Y,
  };
}
