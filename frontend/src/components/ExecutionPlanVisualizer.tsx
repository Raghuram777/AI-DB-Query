/**
 * Execution Plan Visualizer using D3.js
 */

import React, { useEffect, useRef } from 'react';
import * as d3 from 'd3';
import type { PlanNode } from '@/types';
import { formatCost, formatTime, formatRows, getNodeTypeStyle } from '@/lib/utils';

interface ExecutionPlanVisualizerProps {
  plan: PlanNode;
  width?: number;
  height?: number;
}

interface TreeNode extends d3.HierarchyPointNode<PlanNode> {
  x: number;
  y: number;
}

export default function ExecutionPlanVisualizer({
  plan,
  width = 1000,
  height = 600,
}: ExecutionPlanVisualizerProps) {
  const svgRef = useRef<SVGSVGElement>(null);

  useEffect(() => {
    if (!svgRef.current || !plan) return;

    // Clear previous content
    d3.select(svgRef.current).selectAll('*').remove();

    const svg = d3.select(svgRef.current);
    const g = svg.append('g');

    // Create tree layout
    const treeLayout = d3.tree<PlanNode>().size([width - 100, height - 100]);

    // Convert plan to hierarchy
    const root = d3.hierarchy(plan, (d) => d.children);
    const treeData = treeLayout(root) as TreeNode;

    // Add zoom behavior
    const zoom = d3.zoom<SVGSVGElement, unknown>()
      .scaleExtent([0.3, 3])
      .on('zoom', (event) => {
        g.attr('transform', event.transform.toString());
      });

    svg.call(zoom);

    // Center the tree
    g.attr('transform', `translate(50, 50)`);

    // Add links (edges)
    g.selectAll('.link')
      .data(treeData.links())
      .enter()
      .append('path')
      .attr('class', 'link')
      .attr('d', d3.linkVertical()
        .x((d: any) => d.x)
        .y((d: any) => d.y)
      )
      .attr('fill', 'none')
      .attr('stroke', '#cbd5e1')
      .attr('stroke-width', 2);

    // Add nodes
    const nodes = g.selectAll('.node')
      .data(treeData.descendants())
      .enter()
      .append('g')
      .attr('class', 'node')
      .attr('transform', (d: any) => `translate(${d.x},${d.y})`);

    // Add node circles
    nodes.append('circle')
      .attr('r', (d) => {
        const rows = d.data.actual_rows || d.data.plan_rows;
        return Math.min(Math.max(Math.sqrt(rows) * 2, 15), 40);
      })
      .attr('fill', (d) => {
        const style = getNodeTypeStyle(d.data.node_type);
        return style.color;
      })
      .attr('stroke', '#fff')
      .attr('stroke-width', 2)
      .style('cursor', 'pointer')
      .on('mouseover', function(event, d: any) {
        // Show tooltip
        d3.select(this).attr('stroke-width', 4);
        
        // Create tooltip
        const tooltip = g.append('g')
          .attr('class', 'tooltip')
          .attr('transform', `translate(${d.x + 50},${d.y - 50})`);

        tooltip.append('rect')
          .attr('fill', 'white')
          .attr('stroke', '#cbd5e1')
          .attr('stroke-width', 1)
          .attr('rx', 4)
          .attr('width', 250)
          .attr('height', 120)
          .attr('filter', 'drop-shadow(0 2px 4px rgba(0,0,0,0.1))');

        const text = tooltip.append('text')
          .attr('x', 10)
          .attr('y', 20)
          .attr('font-size', 12)
          .attr('font-family', 'monospace');

        text.append('tspan')
          .attr('x', 10)
          .attr('dy', 0)
          .attr('font-weight', 'bold')
          .text(d.data.node_type);

        if (d.data.relation_name) {
          text.append('tspan')
            .attr('x', 10)
            .attr('dy', 20)
            .text(`Table: ${d.data.relation_name}`);
        }

        text.append('tspan')
          .attr('x', 10)
          .attr('dy', 20)
          .text(`Cost: ${formatCost(d.data.total_cost)}`);

        text.append('tspan')
          .attr('x', 10)
          .attr('dy', 20)
          .text(`Rows: ${formatRows(d.data.actual_rows || d.data.plan_rows)}`);

        if (d.data.actual_time_last) {
          text.append('tspan')
            .attr('x', 10)
            .attr('dy', 20)
            .text(`Time: ${formatTime(d.data.actual_time_last)}`);
        }
      })
      .on('mouseout', function() {
        d3.select(this).attr('stroke-width', 2);
        g.selectAll('.tooltip').remove();
      });

    // Add node icons
    nodes.append('text')
      .attr('text-anchor', 'middle')
      .attr('dy', 5)
      .attr('font-size', 16)
      .text((d) => getNodeTypeStyle(d.data.node_type).icon);

    // Add node labels
    nodes.append('text')
      .attr('dy', 50)
      .attr('text-anchor', 'middle')
      .attr('font-size', 11)
      .attr('font-family', 'system-ui, sans-serif')
      .attr('fill', '#374151')
      .text((d) => {
        const parts = d.data.node_type.split(' ');
        return parts.length > 2 ? parts.slice(0, 2).join(' ') : d.data.node_type;
      });

    // Add relation name if available
    nodes.append('text')
      .attr('dy', 65)
      .attr('text-anchor', 'middle')
      .attr('font-size', 10)
      .attr('font-family', 'system-ui, sans-serif')
      .attr('fill', '#6b7280')
      .text((d) => d.data.relation_name || '');

  }, [plan, width, height]);

  return (
    <div className="card">
      <div className="mb-4">
        <h3 className="text-lg font-semibold text-gray-900">Execution Plan Tree</h3>
        <p className="text-sm text-gray-600">
          Hover over nodes for details • Scroll to zoom • Drag to pan
        </p>
      </div>
      <div className="bg-gray-50 rounded-lg overflow-hidden border border-gray-200">
        <svg
          ref={svgRef}
          width={width}
          height={height}
          className="w-full"
          style={{ maxHeight: '600px' }}
        />
      </div>
      <div className="mt-4 flex items-center space-x-6 text-sm">
        <div className="flex items-center space-x-2">
          <div className="w-4 h-4 rounded-full bg-red-500"></div>
          <span>Sequential Scan</span>
        </div>
        <div className="flex items-center space-x-2">
          <div className="w-4 h-4 rounded-full bg-green-500"></div>
          <span>Index Scan</span>
        </div>
        <div className="flex items-center space-x-2">
          <div className="w-4 h-4 rounded-full bg-blue-500"></div>
          <span>Hash Join</span>
        </div>
        <div className="flex items-center space-x-2">
          <div className="w-4 h-4 rounded-full bg-amber-500"></div>
          <span>Nested Loop</span>
        </div>
      </div>
    </div>
  );
}
