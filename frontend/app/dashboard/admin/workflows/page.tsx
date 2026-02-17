'use client';

import { useData } from '@/lib/contexts/DataContext';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Badge } from '@/components/ui/badge';
import { GitBranch, Layers } from 'lucide-react';

export default function WorkflowsPage() {
  const data = useData();
  const workflows = data?.workflows || [];
  const events = data?.events || [];

  return (
    <div className="flex-1 overflow-auto bg-background">
      <div className="p-8 space-y-8 max-w-7xl mx-auto">
        {/* Header */}
        <div>
          <h1 className="text-3xl font-bold text-foreground">Workflow Templates</h1>
          <p className="text-foreground/60 mt-2">DAG-based workflow definitions for event orchestration</p>
        </div>

        {/* Stats */}
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          <Card>
            <CardHeader className="pb-2">
              <CardTitle className="text-sm font-medium text-foreground/70">Total Templates</CardTitle>
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold text-foreground">{workflows.filter((w) => w.is_template).length}</div>
              <p className="text-xs text-foreground/60 mt-1">Reusable workflow definitions</p>
            </CardContent>
          </Card>

          <Card>
            <CardHeader className="pb-2">
              <CardTitle className="text-sm font-medium text-foreground/70">Active Workflows</CardTitle>
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold text-foreground">{workflows.filter((w) => !w.is_template).length}</div>
              <p className="text-xs text-foreground/60 mt-1">Currently deployed</p>
            </CardContent>
          </Card>
        </div>

        {/* Workflow Templates */}
        <Card>
          <CardHeader>
            <CardTitle>Workflow Templates</CardTitle>
            <CardDescription>Reusable DAG-based workflow definitions</CardDescription>
          </CardHeader>
          <CardContent className="space-y-4">
            {workflows.filter((w) => w.is_template).length === 0 ? (
              <p className="text-foreground/60 text-sm">No workflow templates found</p>
            ) : (
              workflows
                .filter((w) => w.is_template)
                .map((workflow) => (
                  <div key={workflow.id} className="p-4 border border-border rounded-lg">
                    <div className="flex items-start justify-between mb-4">
                      <div>
                        <h3 className="font-semibold text-foreground flex items-center gap-2">
                          <GitBranch className="w-4 h-4" />
                          {workflow.name}
                        </h3>
                        <p className="text-xs text-foreground/60 mt-1">{workflow.id}</p>
                      </div>
                      <Badge className="bg-primary/20 text-primary">Template</Badge>
                    </div>

                    {/* DAG Visualization */}
                    <div className="bg-muted/50 p-4 rounded-lg space-y-3">
                      <p className="text-xs font-semibold text-foreground/70">DAG Structure:</p>

                      {/* Nodes */}
                      <div className="space-y-2">
                        <p className="text-xs text-foreground/60">Nodes:</p>
                        <div className="flex flex-wrap gap-2">
                          {workflow.dag_definition.nodes.map((node) => (
                            <div key={node.id} className="px-3 py-1 bg-primary/10 text-primary rounded text-xs font-semibold">
                              {node.task_name}
                            </div>
                          ))}
                        </div>
                      </div>

                      {/* Edges/Dependencies */}
                      <div className="space-y-2">
                        <p className="text-xs text-foreground/60">Dependencies:</p>
                        <div className="flex flex-wrap gap-2">
                          {workflow.dag_definition.edges.length === 0 ? (
                            <p className="text-xs text-foreground/50">No dependencies</p>
                          ) : (
                            workflow.dag_definition.edges.map((edge, idx) => (
                              <div key={idx} className="px-2 py-1 bg-secondary/10 text-secondary-foreground rounded text-xs">
                                {edge.from} → {edge.to}
                              </div>
                            ))
                          )}
                        </div>
                      </div>
                    </div>

                    {/* Info */}
                    <div className="grid grid-cols-2 gap-4 mt-4 pt-4 border-t border-border text-sm">
                      <div>
                        <p className="text-foreground/60 text-xs">Created By</p>
                        <p className="font-semibold text-foreground">{workflow.created_by}</p>
                      </div>
                      <div>
                        <p className="text-foreground/60 text-xs">Created</p>
                        <p className="font-semibold text-foreground">{new Date(workflow.created_at).toLocaleDateString()}</p>
                      </div>
                    </div>
                  </div>
                ))
            )}
          </CardContent>
        </Card>

        {/* Active Workflows */}
        <Card>
          <CardHeader>
            <CardTitle>Active Workflows</CardTitle>
            <CardDescription>Workflows currently deployed in events</CardDescription>
          </CardHeader>
          <CardContent className="space-y-4">
            {workflows.filter((w) => !w.is_template).length === 0 ? (
              <p className="text-foreground/60 text-sm">No active workflows</p>
            ) : (
              workflows
                .filter((w) => !w.is_template)
                .map((workflow) => {
                  const relatedEvent = events.find((e) => e.workflow_id === workflow.id);
                  return (
                    <div key={workflow.id} className="p-4 border border-border rounded-lg">
                      <div className="flex items-start justify-between mb-3">
                        <div>
                          <h3 className="font-semibold text-foreground flex items-center gap-2">
                            <Layers className="w-4 h-4" />
                            {workflow.name}
                          </h3>
                          <p className="text-xs text-foreground/60 mt-1">{workflow.id}</p>
                        </div>
                        <Badge className="bg-green-500/20 text-green-700 dark:text-green-400">Active</Badge>
                      </div>

                      <div className="space-y-2">
                        <div>
                          <p className="text-xs text-foreground/60">Associated Event</p>
                          <p className="font-semibold text-foreground">{relatedEvent?.name || 'Unknown'}</p>
                        </div>
                        <div>
                          <p className="text-xs text-foreground/60">Template</p>
                          <p className="font-semibold text-foreground">{workflow.template_id}</p>
                        </div>
                      </div>
                    </div>
                  );
                })
            )}
          </CardContent>
        </Card>
      </div>
    </div>
  );
}
