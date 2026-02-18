'use client';

import { useState } from 'react';
import { useAuth } from '@/lib/auth/authContext';
import { useData } from '@/lib/contexts/DataContext';
import {
  Shield,
  Settings,
  CheckSquare,
  BarChart3,
  AlertCircle,
  Plus,
  Edit2,
  Trash2,
  Check,
  X,
  ChevronRight
} from 'lucide-react';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Badge } from '@/components/ui/badge';
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogFooter,
  DialogHeader,
  DialogTitle,
  DialogTrigger
} from '@/components/ui/dialog';
import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';
import { Checkbox } from '@/components/ui/checkbox';
import { ScrollArea } from '@/components/ui/scroll-area';
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue
} from '@/components/ui/select';

export default function AdminPage() {
  const { user } = useAuth();
  const {
    roles = [],
    permissions = [],
    tasks,
    users,
    audit,
    updateRole,
    deleteRole,
    createRole,
    refetchData
  } = useData();

  const [isEditDialogOpen, setIsEditDialogOpen] = useState(false);
  const [isCreateDialogOpen, setIsCreateDialogOpen] = useState(false);
  const [selectedRole, setSelectedRole] = useState<any>(null);
  const [roleFormData, setRoleFormData] = useState({
    name: '',
    access_level: '',
    permissions: [] as string[],
  });

  const userRole = user ? roles.find((r) => r.id === user.role_id) : null;
  const isAdmin = userRole?.access_level === 'global';

  if (!isAdmin) {
    return (
      <div className="flex-1 overflow-auto bg-background p-8">
        <div className="flex items-center gap-4 p-6 bg-destructive/10 border border-destructive/30 rounded-lg">
          <AlertCircle className="w-6 h-6 text-destructive" />
          <div>
            <h2 className="font-semibold text-foreground">Access Denied</h2>
            <p className="text-sm text-foreground/70">You do not have permission to access this page.</p>
          </div>
        </div>
      </div>
    );
  }

  const openEditRole = (role: any) => {
    setSelectedRole(role);
    setRoleFormData({
      name: role.name,
      access_level: role.access_level,
      permissions: role.permissions || [],
    });
    setIsEditDialogOpen(true);
  };

  const handleUpdateRole = async () => {
    if (!selectedRole) return;
    const success = await updateRole(selectedRole.id, roleFormData);
    if (success) {
      setIsEditDialogOpen(false);
      refetchData();
    }
  };

  const handleCreateRole = async () => {
    const success = await createRole(roleFormData);
    if (success) {
      setIsCreateDialogOpen(false);
      setRoleFormData({
        name: '',
        access_level: 'view-only',
        permissions: [],
      });
      refetchData();
    }
  };

  const openCreateRole = () => {
    setRoleFormData({
      name: '',
      access_level: 'view-only',
      permissions: [],
    });
    setIsCreateDialogOpen(true);
  };

  const togglePermission = (permId: string) => {
    setRoleFormData(prev => ({
      ...prev,
      permissions: prev.permissions.includes(permId)
        ? prev.permissions.filter(p => p !== permId)
        : [...prev.permissions, permId]
    }));
  };

  // Group permissions by resource for better UI
  const groupedPermissions = permissions.reduce((acc: any, perm) => {
    if (!acc[perm.resource]) acc[perm.resource] = [];
    acc[perm.resource].push(perm);
    return acc;
  }, {});

  return (
    <div className="flex-1 overflow-auto bg-background">
      <div className="p-8 space-y-8 max-w-7xl mx-auto">
        <div className="flex items-center justify-between">
          <div>
            <h1 className="text-3xl font-bold tracking-tight bg-gradient-to-r from-primary to-blue-600 bg-clip-text text-transparent">Admin Dashboard</h1>
            <p className="text-muted-foreground mt-2">Configure system roles, permissions, and global settings.</p>
          </div>
          <Button variant="outline" className="gap-2" onClick={openCreateRole}>
            <Plus className="w-4 h-4" />
            Create Role
          </Button>
        </div>

        {/* Stats Grid */}
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
          {[
            { label: 'Users', value: users.length, icon: Shield, color: 'text-primary' },
            { label: 'Roles', value: roles.length, icon: Settings, color: 'text-blue-500' },
            { label: 'Tasks', value: tasks.length, icon: CheckSquare, color: 'text-green-500' },
            { label: 'Audit Logs', value: audit.length, icon: BarChart3, color: 'text-yellow-500' },
          ].map((stat) => (
            <Card key={stat.label} className="bg-card/50 backdrop-blur-sm border-primary/10">
              <CardHeader className="flex flex-row items-center justify-between pb-2">
                <CardTitle className="text-sm font-medium">{stat.label}</CardTitle>
                <stat.icon className={`h-4 w-4 ${stat.color}`} />
              </CardHeader>
              <CardContent>
                <div className="text-2xl font-bold">{stat.value}</div>
              </CardContent>
            </Card>
          ))}
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
          {/* Roles List */}
          <div className="lg:col-span-2 space-y-4">
            <h2 className="text-xl font-semibold flex items-center gap-2">
              <Shield className="w-5 h-5 text-primary" />
              Role Definitions
            </h2>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              {roles.map((role) => (
                <Card key={role.id} className="group relative border-primary/10 bg-card/50 hover:border-primary/30 transition-all overflow-hidden">
                  <div className="absolute top-0 left-0 w-1 h-full bg-primary opacity-0 group-hover:opacity-100 transition-opacity" />
                  <CardHeader className="pb-3">
                    <div className="flex items-center justify-between">
                      <div>
                        <CardTitle className="text-lg font-bold">{role.name}</CardTitle>
                        <Badge variant="secondary" className="mt-1 capitalize bg-primary/10 text-primary border-none">
                          {role.access_level} Scope
                        </Badge>
                      </div>
                      <div className="flex gap-2 opacity-0 group-hover:opacity-100 transition-opacity">
                        <Button variant="ghost" size="icon" onClick={() => openEditRole(role)}>
                          <Edit2 className="w-4 h-4" />
                        </Button>
                        <Button variant="ghost" size="icon" className="text-destructive" onClick={() => deleteRole(role.id)}>
                          <Trash2 className="w-4 h-4" />
                        </Button>
                      </div>
                    </div>
                  </CardHeader>
                  <CardContent>
                    <div className="space-y-3">
                      <p className="text-xs text-muted-foreground uppercase tracking-wider font-semibold">Active Permissions</p>
                      <div className="flex flex-wrap gap-1.5">
                        {role.permissions.length > 0 ? (
                          role.permissions.map((permId: string) => {
                            const p = permissions.find(p => p.id === permId);
                            return (
                              <Badge key={permId} variant="outline" className="text-[10px] bg-background/50 border-primary/5">
                                {p ? `${p.resource}:${p.action}` : permId}
                              </Badge>
                            );
                          })
                        ) : (
                          <span className="text-xs text-muted-foreground italic">No permissions assigned</span>
                        )}
                      </div>
                    </div>
                  </CardContent>
                </Card>
              ))}
            </div>
          </div>

          {/* Recent Audit Mini-View */}
          <Card className="border-primary/10 bg-card/50 backdrop-blur-sm h-fit">
            <CardHeader>
              <CardTitle className="text-lg font-bold flex items-center gap-2">
                <BarChart3 className="w-5 h-5 text-yellow-500" />
                Recent Activity
              </CardTitle>
              <CardDescription>Latest changes across the system</CardDescription>
            </CardHeader>
            <CardContent className="space-y-4">
              {audit.slice(0, 5).map((log) => (
                <div key={log.id} className="flex gap-3 text-sm pb-3 border-b border-primary/5 last:border-0">
                  <div className="h-2 w-2 mt-1.5 rounded-full bg-primary/40 shrink-0" />
                  <div>
                    <p className="text-foreground/90 font-medium">
                      User <span className="text-primary">{users.find(u => u.id === log.user_id)?.name || 'Someone'}</span> {log.action.replace('_', ' ')}
                    </p>
                    <p className="text-xs text-muted-foreground mt-0.5">
                      {new Date(log.timestamp).toLocaleTimeString()}
                    </p>
                  </div>
                </div>
              ))}
              <Button variant="ghost" className="w-full text-primary hover:bg-primary/5 group">
                View All Logs <ChevronRight className="w-4 h-4 ml-1 group-hover:translate-x-1 transition-transform" />
              </Button>
            </CardContent>
          </Card>
        </div>
      </div>

      {/* Edit Role & Permission Mapping Dialog */}
      <Dialog open={isEditDialogOpen} onOpenChange={setIsEditDialogOpen}>
        <DialogContent className="max-w-2xl sm:max-w-3xl lg:max-w-4xl max-h-[90vh]">
          <DialogHeader>
            <DialogTitle>Role Permissions: {selectedRole?.name}</DialogTitle>
            <DialogDescription>
              Assign or remove CRUD permissions for each system function.
            </DialogDescription>
          </DialogHeader>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-8 py-4">
            <div className="space-y-6">
              <div className="space-y-2">
                <Label htmlFor="role-name">Role Name</Label>
                <Input
                  id="role-name"
                  value={roleFormData.name}
                  onChange={(e) => setRoleFormData(prev => ({ ...prev, name: e.target.value }))}
                />
              </div>
              <div className="space-y-2">
                <Label htmlFor="access-level">Access Level Scope</Label>
                <Select
                  value={roleFormData.access_level}
                  onValueChange={(val) => setRoleFormData(prev => ({ ...prev, access_level: val }))}
                >
                  <SelectTrigger>
                    <SelectValue placeholder="Select scope" />
                  </SelectTrigger>
                  <SelectContent>
                    <SelectItem value="global">Global (Full System)</SelectItem>
                    <SelectItem value="event">Event (Scoped to assigned events)</SelectItem>
                    <SelectItem value="view-only">View Only</SelectItem>
                  </SelectContent>
                </Select>
              </div>
            </div>

            <div className="space-y-4">
              <Label>Feature Permissions Mapping</Label>
              <ScrollArea className="h-[400px] rounded-md border border-primary/10 p-4 bg-muted/20">
                <div className="space-y-6">
                  {Object.entries(groupedPermissions).map(([resource, perms]: [string, any]) => (
                    <div key={resource} className="space-y-3">
                      <h4 className="text-xs font-bold uppercase tracking-wider text-primary flex items-center gap-2">
                        <Settings className="w-3 h-3" />
                        {resource} Management
                      </h4>
                      <div className="grid grid-cols-2 gap-3">
                        {perms.map((perm: any) => (
                          <div key={perm.id} className="flex items-center space-x-2">
                            <Checkbox
                              id={perm.id}
                              checked={roleFormData.permissions.includes(perm.id)}
                              onCheckedChange={() => togglePermission(perm.id)}
                            />
                            <label
                              htmlFor={perm.id}
                              className="text-sm font-medium leading-none peer-disabled:cursor-not-allowed peer-disabled:opacity-70 capitalize"
                            >
                              {perm.action}
                            </label>
                          </div>
                        ))}
                      </div>
                    </div>
                  ))}
                </div>
              </ScrollArea>
            </div>
          </div>

          <DialogFooter>
            <Button variant="outline" onClick={() => setIsEditDialogOpen(false)}>Cancel</Button>
            <Button onClick={handleUpdateRole} className="bg-primary px-8">Save Role Mapping</Button>
          </DialogFooter>
        </DialogContent>
      </Dialog>

      {/* Create Role Dialog */}
      <Dialog open={isCreateDialogOpen} onOpenChange={setIsCreateDialogOpen}>
        <DialogContent className="max-w-2xl sm:max-w-3xl lg:max-w-4xl max-h-[90vh]">
          <DialogHeader>
            <DialogTitle>Create New Role</DialogTitle>
            <DialogDescription>
              Define a new system role and assign initial permissions.
            </DialogDescription>
          </DialogHeader>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-8 py-4">
            <div className="space-y-6">
              <div className="space-y-2">
                <Label htmlFor="create-role-name">Role Name</Label>
                <Input
                  id="create-role-name"
                  placeholder="e.g. Lead Coordinator"
                  value={roleFormData.name}
                  onChange={(e) => setRoleFormData(prev => ({ ...prev, name: e.target.value }))}
                />
              </div>
              <div className="space-y-2">
                <Label htmlFor="create-access-level">Access Level Scope</Label>
                <Select
                  value={roleFormData.access_level}
                  onValueChange={(val) => setRoleFormData(prev => ({ ...prev, access_level: val }))}
                >
                  <SelectTrigger>
                    <SelectValue placeholder="Select scope" />
                  </SelectTrigger>
                  <SelectContent>
                    <SelectItem value="global">Global (Full System)</SelectItem>
                    <SelectItem value="event">Event (Scoped to assigned events)</SelectItem>
                    <SelectItem value="view-only">View Only</SelectItem>
                  </SelectContent>
                </Select>
              </div>
            </div>

            <div className="space-y-4">
              <Label>Initial Permissions Mapping</Label>
              <ScrollArea className="h-[400px] rounded-md border border-primary/10 p-4 bg-muted/20">
                <div className="space-y-6">
                  {Object.entries(groupedPermissions).map(([resource, perms]: [string, any]) => (
                    <div key={resource} className="space-y-3">
                      <h4 className="text-xs font-bold uppercase tracking-wider text-primary flex items-center gap-2">
                        <Settings className="w-3 h-3" />
                        {resource} Management
                      </h4>
                      <div className="grid grid-cols-2 gap-3">
                        {perms.map((perm: any) => (
                          <div key={perm.id} className="flex items-center space-x-2">
                            <Checkbox
                              id={`create-${perm.id}`}
                              checked={roleFormData.permissions.includes(perm.id)}
                              onCheckedChange={() => togglePermission(perm.id)}
                            />
                            <label
                              htmlFor={`create-${perm.id}`}
                              className="text-sm font-medium leading-none peer-disabled:cursor-not-allowed peer-disabled:opacity-70 capitalize"
                            >
                              {perm.action}
                            </label>
                          </div>
                        ))}
                      </div>
                    </div>
                  ))}
                </div>
              </ScrollArea>
            </div>
          </div>

          <DialogFooter>
            <Button variant="outline" onClick={() => setIsCreateDialogOpen(false)}>Cancel</Button>
            <Button onClick={handleCreateRole} className="bg-primary px-8">Create Role</Button>
          </DialogFooter>
        </DialogContent>
      </Dialog>
    </div>
  );
}
