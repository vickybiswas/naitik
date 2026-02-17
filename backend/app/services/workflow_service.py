"""
Workflow service with DAG validation and circular dependency detection.
"""
from typing import List, Dict, Set, Optional, Tuple
from uuid import UUID
from collections import defaultdict
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import HTTPException, status

from app.crud import workflow as workflow_crud
from app.models import Workflow


class WorkflowService:
    """Service for workflow operations and DAG validation."""
    
    @staticmethod
    def detect_circular_dependencies(dag_definition: dict) -> Tuple[bool, Optional[List[str]]]:
        """
        Detect circular dependencies in DAG definition.
        Returns (has_cycle, cycle_path) - cycle_path is None if no cycle found.
        Uses DFS with color marking.
        """
        nodes = {node.get("id"): node for node in dag_definition.get("nodes", [])}
        edges = dag_definition.get("edges", [])
        
        # Build adjacency list
        graph: Dict[str, List[str]] = defaultdict(list)
        for edge in edges:
            from_node = edge.get("from", "")
            to_node = edge.get("to", "")
            graph[from_node].append(to_node)
        
        # Colors: 0 = white (unvisited), 1 = gray (in stack), 2 = black (done)
        color = {node_id: 0 for node_id in nodes.keys()}
        parent = {}
        
        def dfs(node: str) -> Optional[List[str]]:
            color[node] = 1  # Mark as being processed
            
            for neighbor in graph[node]:
                if neighbor not in color:
                    continue
                    
                if color[neighbor] == 1:
                    # Found cycle - reconstruct path
                    cycle = [neighbor, node]
                    current = node
                    while parent.get(current) and parent[current] != neighbor:
                        current = parent[current]
                        cycle.append(current)
                    cycle.append(neighbor)
                    return cycle[::-1]
                elif color[neighbor] == 0:
                    parent[neighbor] = node
                    result = dfs(neighbor)
                    if result:
                        return result
            
            color[node] = 2  # Mark as done
            return None
        
        for node_id in nodes.keys():
            if color[node_id] == 0:
                cycle = dfs(node_id)
                if cycle:
                    return True, cycle
        
        return False, None
    
    @staticmethod
    def validate_dag(dag_definition: dict) -> List[str]:
        """
        Validate DAG definition structure.
        Returns list of validation errors.
        """
        errors = []
        
        nodes = dag_definition.get("nodes", [])
        edges = dag_definition.get("edges", [])
        
        if not nodes:
            errors.append("DAG must have at least one node")
            return errors
        
        # Check for duplicate node IDs
        node_ids = [node.get("id") for node in nodes]
        if len(node_ids) != len(set(node_ids)):
            errors.append("Duplicate node IDs found")
        
        # Check edges reference valid nodes
        node_id_set = set(node_ids)
        for i, edge in enumerate(edges):
            from_node = edge.get("from", "")
            to_node = edge.get("to", "")
            
            if from_node not in node_id_set:
                errors.append(f"Edge {i}: 'from' node '{from_node}' not found")
            if to_node not in node_id_set:
                errors.append(f"Edge {i}: 'to' node '{to_node}' not found")
            if from_node == to_node:
                errors.append(f"Edge {i}: Self-loop detected on node '{from_node}'")
        
        # Check for circular dependencies
        if not errors:
            has_cycle, cycle_path = WorkflowService.detect_circular_dependencies(dag_definition)
            if has_cycle:
                errors.append(f"Circular dependency detected: {' -> '.join(cycle_path)}")
        
        return errors
    
    @staticmethod
    def get_topological_order(dag_definition: dict) -> List[str]:
        """
        Get topological order of nodes (tasks without dependencies first).
        """
        nodes = {node.get("id"): node for node in dag_definition.get("nodes", [])}
        edges = dag_definition.get("edges", [])
        
        # Build adjacency list and in-degree count
        graph: Dict[str, List[str]] = defaultdict(list)
        in_degree: Dict[str, int] = {node_id: 0 for node_id in nodes.keys()}
        
        for edge in edges:
            from_node = edge.get("from", "")
            to_node = edge.get("to", "")
            graph[from_node].append(to_node)
            in_degree[to_node] = in_degree.get(to_node, 0) + 1
        
        # Kahn's algorithm
        queue = [node_id for node_id, degree in in_degree.items() if degree == 0]
        order = []
        
        while queue:
            node = queue.pop(0)
            order.append(node)
            
            for neighbor in graph[node]:
                in_degree[neighbor] -= 1
                if in_degree[neighbor] == 0:
                    queue.append(neighbor)
        
        return order
    
    @staticmethod
    def get_root_nodes(dag_definition: dict) -> List[str]:
        """
        Get root nodes (nodes with no incoming edges).
        These are tasks that can start immediately.
        """
        nodes = {node.get("id") for node in dag_definition.get("nodes", [])}
        edges = dag_definition.get("edges", [])
        
        nodes_with_incoming = {edge.get("to") for edge in edges}
        root_nodes = nodes - nodes_with_incoming
        
        return list(root_nodes)
    
    @staticmethod
    async def create_workflow(
        db: AsyncSession,
        name: str,
        dag_definition: dict,
        created_by: UUID,
        is_template: bool = False,
        template_id: UUID = None
    ) -> Workflow:
        """
        Create a workflow with validation.
        """
        # Validate DAG
        errors = WorkflowService.validate_dag(dag_definition)
        if errors:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail={"message": "Invalid DAG definition", "errors": errors}
            )
        
        return await workflow_crud.create_workflow(
            db=db,
            name=name,
            dag_definition=dag_definition,
            created_by=created_by,
            is_template=is_template,
            template_id=template_id
        )
    
    @staticmethod
    def get_node_dependencies(dag_definition: dict, node_id: str) -> List[str]:
        """
        Get direct dependencies (predecessor nodes) for a node.
        """
        edges = dag_definition.get("edges", [])
        return [edge.get("from") for edge in edges if edge.get("to") == node_id]
    
    @staticmethod
    def get_node_dependents(dag_definition: dict, node_id: str) -> List[str]:
        """
        Get direct dependents (successor nodes) for a node.
        """
        edges = dag_definition.get("edges", [])
        return [edge.get("to") for edge in edges if edge.get("from") == node_id]


workflow_service = WorkflowService()
