import { useEffect, useRef, useState } from "react";
import { useNavigate } from "react-router-dom";
import cytoscape from "cytoscape";
import fcose from "cytoscape-fcose";
import { listUsers } from "../../api/users";
import { useGraph } from "../../hooks/useGraph";
import type { User } from "../../types";

cytoscape.use(fcose);

export default function GraphView() {
  const { graph, loading, error, ownerFilter, setOwnerFilter } = useGraph();
  const [users, setUsers] = useState<User[]>([]);
  const containerRef = useRef<HTMLDivElement>(null);
  const cyRef = useRef<cytoscape.Core | null>(null);
  const navigate = useNavigate();

  useEffect(() => {
    listUsers().then(setUsers).catch(() => {});
  }, []);

  useEffect(() => {
    if (!containerRef.current || !graph) return;

    if (cyRef.current) {
      cyRef.current.destroy();
    }

    const elements = [
      ...graph.nodes.map((n) => ({
        data: { id: n.id, label: n.title, owner: n.owner_display_name },
      })),
      ...graph.edges.map((e) => ({
        data: { id: e.id, source: e.source, target: e.target },
      })),
    ];

    const cy = cytoscape({
      container: containerRef.current,
      elements,
      style: [
        {
          selector: "node",
          style: {
            label: "data(label)",
            "text-valign": "center",
            "text-halign": "center",
            "background-color": "#3b82f6",
            color: "#ffffff",
            "font-size": "11px",
            width: 60,
            height: 60,
            "text-wrap": "wrap",
            "text-max-width": "55px",
          },
        },
        {
          selector: "node:selected",
          style: { "background-color": "#1d4ed8" },
        },
        {
          selector: "edge",
          style: {
            width: 2,
            "line-color": "#94a3b8",
            "curve-style": "bezier",
          },
        },
      ],
      layout: {
        name: elements.length > 0 ? "fcose" : "null",
        animate: false,
      } as cytoscape.LayoutOptions,
    });

    cy.on("tap", "node", (evt) => {
      const nodeId = evt.target.id();
      navigate(`/cards/${nodeId}`);
    });

    cyRef.current = cy;

    return () => {
      cy.destroy();
      cyRef.current = null;
    };
  }, [graph, navigate]);

  function handleFit() {
    cyRef.current?.fit(undefined, 30);
  }

  function handleZoomIn() {
    cyRef.current?.zoom(cyRef.current.zoom() * 1.2);
  }

  function handleZoomOut() {
    cyRef.current?.zoom(cyRef.current.zoom() * 0.8);
  }

  return (
    <div className="flex flex-col h-full">
      <div className="flex items-center gap-3 mb-3">
        <h1 className="text-xl font-bold text-gray-800">Graph</h1>
        <select
          value={ownerFilter}
          onChange={(e) => setOwnerFilter(e.target.value)}
          className="px-3 py-1.5 border border-gray-200 rounded-lg text-sm bg-white focus:outline-none focus:border-blue-400"
        >
          <option value="">All users</option>
          {users.map((u) => (
            <option key={u.id} value={u.id}>
              {u.display_name}
            </option>
          ))}
        </select>
        <div className="ml-auto flex gap-1">
          {[
            { label: "+", fn: handleZoomIn },
            { label: "−", fn: handleZoomOut },
            { label: "⊡", fn: handleFit },
          ].map(({ label, fn }) => (
            <button
              key={label}
              onClick={fn}
              className="w-8 h-8 flex items-center justify-center border border-gray-200 rounded-lg bg-white hover:bg-gray-50 text-gray-600 font-medium text-sm"
            >
              {label}
            </button>
          ))}
        </div>
      </div>

      {error && <p className="text-red-500 text-sm mb-2">{error}</p>}

      <div className="relative flex-1 bg-white border border-gray-200 rounded-xl overflow-hidden">
        {loading && (
          <div className="absolute inset-0 flex items-center justify-center bg-white/80 z-10">
            <p className="text-gray-400">Loading graph…</p>
          </div>
        )}
        {!loading && graph && graph.nodes.length === 0 && (
          <div className="absolute inset-0 flex flex-col items-center justify-center text-gray-400">
            <p className="text-4xl mb-3">🕸️</p>
            <p className="font-medium text-gray-600 mb-1">No cards to display</p>
            <p className="text-sm">Create some cards to see the graph.</p>
          </div>
        )}
        <div ref={containerRef} className="w-full h-full" />
      </div>
    </div>
  );
}
