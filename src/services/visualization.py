"""
Visualization Service - Creates interactive visualizations of execution plans
"""

import plotly.graph_objects as go
from plotly.subplots import make_subplots
from typing import Dict, Any, List, Tuple
from src.models.plan_model import ExecutionPlan, PlanNode
from src.utils.formatters import Formatter
from src.utils.logger import get_logger

logger = get_logger(__name__)


class VisualizationService:
    """
    Service for creating visualizations of query execution plans.
    """
    
    def __init__(self):
        """Initialize visualization service"""
        logger.info("Visualization service initialized")
    
    def visualize_plan(self, execution_plan: ExecutionPlan, theme: str = "plotly_white") -> go.Figure:
        """
        Create interactive tree visualization of execution plan.
        
        Args:
            execution_plan: Execution plan to visualize
            theme: Plotly theme
            
        Returns:
            Plotly figure
        """
        logger.info("Creating execution plan visualization")
        
        if not execution_plan.root_node:
            return self._create_empty_figure()
        
        # Build tree data
        nodes_data = self._build_tree_data(execution_plan.root_node)
        
        # Create tree layout
        fig = self._create_tree_figure(nodes_data, execution_plan, theme)
        
        return fig
    
    def visualize_cost_breakdown(self, execution_plan: ExecutionPlan) -> go.Figure:
        """
        Create cost breakdown visualization.
        
        Args:
            execution_plan: Execution plan
            
        Returns:
            Plotly figure with cost breakdown
        """
        logger.info("Creating cost breakdown visualization")
        
        all_nodes = execution_plan.get_all_nodes()
        
        # Group costs by operation type
        cost_by_type = {}
        for node in all_nodes:
            node_type = node.node_type
            if node_type not in cost_by_type:
                cost_by_type[node_type] = 0
            cost_by_type[node_type] += node.total_cost
        
        # Sort by cost
        sorted_costs = sorted(cost_by_type.items(), key=lambda x: x[1], reverse=True)
        
        types = [item[0] for item in sorted_costs]
        costs = [item[1] for item in sorted_costs]
        
        # Create bar chart
        fig = go.Figure(data=[
            go.Bar(
                x=types,
                y=costs,
                marker_color='lightblue',
                text=[Formatter.format_cost(c) for c in costs],
                textposition='auto',
                hovertemplate='<b>%{x}</b><br>Cost: %{y:.2f}<extra></extra>'
            )
        ])
        
        fig.update_layout(
            title="Cost Breakdown by Operation Type",
            xaxis_title="Operation Type",
            yaxis_title="Cost",
            template="plotly_white",
            height=400
        )
        
        return fig
    
    def visualize_metrics(self, execution_plan: ExecutionPlan) -> go.Figure:
        """
        Create metrics dashboard.
        
        Args:
            execution_plan: Execution plan
            
        Returns:
            Plotly figure with metrics
        """
        logger.info("Creating metrics visualization")
        
        all_nodes = execution_plan.get_all_nodes()
        
        # Calculate metrics
        total_rows = sum(node.plan_rows for node in all_nodes)
        seq_scans = len(execution_plan.get_sequential_scans())
        expensive_ops = len(execution_plan.get_expensive_nodes())
        
        # Create indicator figures
        fig = make_subplots(
            rows=1, cols=4,
            specs=[[{"type": "indicator"}, {"type": "indicator"}, 
                    {"type": "indicator"}, {"type": "indicator"}]],
            subplot_titles=("Total Cost", "Operations", "Est. Rows", "Seq Scans")
        )
        
        # Total Cost
        fig.add_trace(go.Indicator(
            mode="number",
            value=execution_plan.total_cost,
            title={"text": "Total Cost"},
            number={"valueformat": ".2f"}
        ), row=1, col=1)
        
        # Operations
        fig.add_trace(go.Indicator(
            mode="number",
            value=len(all_nodes),
            title={"text": "Operations"}
        ), row=1, col=2)
        
        # Total Rows
        fig.add_trace(go.Indicator(
            mode="number",
            value=total_rows,
            title={"text": "Est. Rows"},
            number={"valueformat": ","}
        ), row=1, col=3)
        
        # Sequential Scans
        fig.add_trace(go.Indicator(
            mode="number+delta",
            value=seq_scans,
            title={"text": "Seq Scans"},
            delta={"reference": 0, "position": "top"}
        ), row=1, col=4)
        
        fig.update_layout(
            height=250,
            template="plotly_white"
        )
        
        return fig
    
    def _build_tree_data(self, root_node: PlanNode) -> Dict[str, Any]:
        """
        Build tree data structure for visualization.
        
        Args:
            root_node: Root node of execution plan
            
        Returns:
            Dictionary with tree data
        """
        nodes = []
        edges = []
        
        def traverse(node: PlanNode, parent_id: Optional[str] = None):
            node_id = node.node_id
            
            # Add node
            nodes.append({
                'id': node_id,
                'label': node.node_type,
                'relation': node.relation_name,
                'cost': node.total_cost,
                'rows': node.plan_rows,
                'filter': node.filter,
                'index': node.index_name
            })
            
            # Add edge to parent
            if parent_id:
                edges.append({
                    'from': parent_id,
                    'to': node_id
                })
            
            # Process children
            for child in node.children:
                traverse(child, node_id)
        
        traverse(root_node)
        
        return {'nodes': nodes, 'edges': edges}
    
    def _create_tree_figure(self, nodes_data: Dict[str, Any], execution_plan: ExecutionPlan, theme: str) -> go.Figure:
        """
        Create tree visualization figure.
        
        Args:
            nodes_data: Tree data
            execution_plan: Execution plan
            theme: Plotly theme
            
        Returns:
            Plotly figure
        """
        nodes = nodes_data['nodes']
        edges = nodes_data['edges']
        
        # Calculate node positions (simple hierarchical layout)
        positions = self._calculate_positions(nodes, edges)
        
        # Create edge traces
        edge_x = []
        edge_y = []
        
        for edge in edges:
            from_pos = positions[edge['from']]
            to_pos = positions[edge['to']]
            edge_x.extend([from_pos[0], to_pos[0], None])
            edge_y.extend([from_pos[1], to_pos[1], None])
        
        edge_trace = go.Scatter(
            x=edge_x, y=edge_y,
            line=dict(width=2, color='#888'),
            hoverinfo='none',
            mode='lines'
        )
        
        # Create node traces
        node_x = []
        node_y = []
        node_text = []
        node_color = []
        node_size = []
        hover_text = []
        
        max_cost = max(node['cost'] for node in nodes) if nodes else 1
        
        for node in nodes:
            pos = positions[node['id']]
            node_x.append(pos[0])
            node_y.append(pos[1])
            
            # Node label
            label = node['label']
            if node['relation']:
                label += f"<br>{node['relation']}"
            node_text.append(label)
            
            # Node color based on cost
            relative_cost = node['cost'] / max_cost if max_cost > 0 else 0
            if relative_cost > 0.7:
                node_color.append('red')
            elif relative_cost > 0.4:
                node_color.append('orange')
            else:
                node_color.append('lightblue')
            
            # Node size based on rows
            size = min(50, 20 + (node['rows'] / 1000))
            node_size.append(size)
            
            # Hover text
            hover = f"<b>{node['label']}</b><br>"
            if node['relation']:
                hover += f"Table: {node['relation']}<br>"
            if node['index']:
                hover += f"Index: {node['index']}<br>"
            hover += f"Cost: {Formatter.format_cost(node['cost'])}<br>"
            hover += f"Rows: {Formatter.format_rows(node['rows'])}"
            if node['filter']:
                hover += f"<br>Filter: {node['filter'][:50]}"
            hover_text.append(hover)
        
        node_trace = go.Scatter(
            x=node_x, y=node_y,
            mode='markers+text',
            hoverinfo='text',
            hovertext=hover_text,
            text=node_text,
            textposition="top center",
            marker=dict(
                color=node_color,
                size=node_size,
                line=dict(width=2, color='white')
            )
        )
        
        # Create figure
        fig = go.Figure(data=[edge_trace, node_trace])
        
        title = f"Execution Plan - Cost: {Formatter.format_cost(execution_plan.total_cost)}"
        if execution_plan.execution_time:
            title += f", Time: {Formatter.format_time(execution_plan.execution_time)}"
        
        fig.update_layout(
            title=title,
            showlegend=False,
            hovermode='closest',
            template=theme,
            xaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
            yaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
            height=600
        )
        
        return fig
    
    def _calculate_positions(self, nodes: List[Dict], edges: List[Dict]) -> Dict[str, Tuple[float, float]]:
        """
        Calculate node positions for tree layout.
        
        Args:
            nodes: List of nodes
            edges: List of edges
            
        Returns:
            Dictionary mapping node ID to (x, y) position
        """
        positions = {}
        
        # Build adjacency list
        children_map = {}
        for edge in edges:
            parent = edge['from']
            child = edge['to']
            if parent not in children_map:
                children_map[parent] = []
            children_map[parent].append(child)
        
        # Find root (node with no incoming edges)
        all_children = set()
        for children in children_map.values():
            all_children.update(children)
        
        root = None
        for node in nodes:
            if node['id'] not in all_children:
                root = node['id']
                break
        
        if not root:
            root = nodes[0]['id'] if nodes else None
        
        # Calculate positions using BFS
        level_nodes = {0: [root]}
        visited = {root}
        queue = [(root, 0)]
        
        while queue:
            node_id, level = queue.pop(0)
            
            if node_id in children_map:
                children = children_map[node_id]
                next_level = level + 1
                
                if next_level not in level_nodes:
                    level_nodes[next_level] = []
                
                for child in children:
                    if child not in visited:
                        visited.add(child)
                        level_nodes[next_level].append(child)
                        queue.append((child, next_level))
        
        # Assign positions
        max_level = max(level_nodes.keys()) if level_nodes else 0
        
        for level, nodes_at_level in level_nodes.items():
            y = max_level - level  # Top-down layout
            num_nodes = len(nodes_at_level)
            
            for i, node_id in enumerate(nodes_at_level):
                x = (i + 1) / (num_nodes + 1) * 10  # Spread across width
                positions[node_id] = (x, y)
        
        return positions
    
    def _create_empty_figure(self) -> go.Figure:
        """Create empty figure for error cases"""
        fig = go.Figure()
        fig.update_layout(
            title="No execution plan available",
            template="plotly_white",
            height=400
        )
        return fig
