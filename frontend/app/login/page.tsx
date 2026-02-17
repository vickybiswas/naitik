'use client';

import { useEffect, useState } from 'react';
import { useRouter } from 'next/navigation';
import { Button } from '@/components/ui/button';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Input } from '@/components/ui/input';
import { useAuth } from '@/lib/auth/authContext';
import { getDataService } from '@/lib/services/dataService';
import type { User, Role } from '@/lib/types/generated';
import { Calendar, Loader2, LogIn } from 'lucide-react';

export default function LoginPage() {
  const router = useRouter();
  const { user, isLoading: authLoading, login } = useAuth();
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [users, setUsers] = useState<User[]>([]);
  const [roles, setRoles] = useState<Role[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [error, setError] = useState('');
  const [showDemoUsers, setShowDemoUsers] = useState(false);

  // Initialize data on mount
  useEffect(() => {
    const loadData = async () => {
      try {
        const dataService = getDataService();
        const usersData = await dataService.getUsers();
        const rolesData = await dataService.getRoles();
        setUsers(usersData);
        setRoles(rolesData);
      } catch (err) {
        console.error('Failed to load data:', err);
      } finally {
        setIsLoading(false);
      }
    };
    loadData();
  }, []);

  // Redirect if already logged in
  useEffect(() => {
    if (user && !authLoading) {
      router.push('/dashboard');
    }
  }, [user, authLoading, router]);

  if (isLoading || authLoading) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-background">
        <Loader2 className="w-8 h-8 text-primary animate-spin" />
      </div>
    );
  }

  const handlePasswordLogin = async (e: React.FormEvent) => {
    e.preventDefault();
    setError('');
    
    if (!email || !password) {
      setError('Please enter both email and password');
      return;
    }

    setIsSubmitting(true);
    try {
      // Find user by email and verify password (in demo, password = "demo")
      const userData = users.find((u) => u.email === email && password === 'demo');
      if (userData) {
        login(userData.id, userData);
      } else {
        setError('Invalid email or password. Password for all demo users is "demo"');
      }
    } catch (err) {
      setError('Login failed. Please try again.');
    } finally {
      setIsSubmitting(false);
    }
  };

  const handleDemoLogin = (userId: string) => {
    const userData = users.find((u) => u.id === userId);
    if (userData) {
      login(userId, userData);
    }
  };

  return (
    <div className="min-h-screen bg-gradient-to-b from-background to-background/50 flex flex-col items-center justify-center px-4 py-12">
      <div className="w-full max-w-md space-y-6">
        {/* Header */}
        <div className="text-center space-y-3">
          <div className="flex justify-center">
            <div className="p-3 bg-primary/20 rounded-lg">
              <Calendar className="w-6 h-6 text-primary" />
            </div>
          </div>
          <h1 className="text-3xl font-bold text-foreground">Naitik Event Management</h1>
          <p className="text-foreground/60">Sign in to your account</p>
        </div>

        {/* Login Card - Password Form */}
        <Card className="border border-border">
          <CardHeader>
            <CardTitle>Login with Email</CardTitle>
            <CardDescription>Enter your credentials to access the dashboard.</CardDescription>
          </CardHeader>
          <CardContent>
            <form onSubmit={handlePasswordLogin} className="space-y-4">
              <div className="space-y-2">
                <label className="text-sm font-medium text-foreground">Email</label>
                <Input
                  type="email"
                  placeholder="alice@naitik.com"
                  value={email}
                  onChange={(e) => setEmail(e.target.value)}
                  disabled={isSubmitting}
                  className="w-full"
                />
              </div>
              <div className="space-y-2">
                <label className="text-sm font-medium text-foreground">Password</label>
                <Input
                  type="password"
                  placeholder="Enter password"
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                  disabled={isSubmitting}
                  className="w-full"
                />
                <p className="text-xs text-foreground/50">Demo password: <strong>demo</strong></p>
              </div>
              {error && (
                <div className="p-3 bg-destructive/10 border border-destructive/30 rounded text-sm text-destructive">
                  {error}
                </div>
              )}
              <Button
                type="submit"
                disabled={isSubmitting}
                className="w-full"
              >
                {isSubmitting ? (
                  <>
                    <Loader2 className="w-4 h-4 mr-2 animate-spin" />
                    Signing in...
                  </>
                ) : (
                  <>
                    <LogIn className="w-4 h-4 mr-2" />
                    Sign in
                  </>
                )}
              </Button>
            </form>
          </CardContent>
        </Card>

        {/* Or Divider */}
        <div className="flex items-center gap-3">
          <div className="flex-1 h-px bg-border" />
          <p className="text-xs text-foreground/50">Or continue as</p>
          <div className="flex-1 h-px bg-border" />
        </div>

        {/* Demo Users Quick Select */}
        <Card className="border border-border">
          <CardHeader>
            <CardTitle className="text-base">Demo Users</CardTitle>
            <CardDescription>Select a demo account to explore different roles.</CardDescription>
          </CardHeader>
          <CardContent>
            <div className="space-y-2">
              {users.map((u) => {
                const userRole = roles.find((r) => r.id === u.role_id);
                return (
                  <button
                    key={u.id}
                    onClick={() => handleDemoLogin(u.id)}
                    disabled={isSubmitting}
                    className="w-full p-3 text-left border border-border rounded-lg hover:bg-card/50 hover:border-primary/50 transition disabled:opacity-50 disabled:cursor-not-allowed text-sm"
                  >
                    <p className="font-medium text-foreground">{u.name}</p>
                    <p className="text-xs text-foreground/60">{userRole?.name || 'User'}</p>
                  </button>
                );
              })}
            </div>
          </CardContent>
        </Card>

        {/* Info */}
        <div className="bg-primary/5 border border-primary/20 rounded-lg p-4 space-y-2 text-sm">
          <p className="font-semibold text-foreground">Demo Accounts Available:</p>
          <ul className="text-foreground/70 space-y-1">
            <li>• <strong>Alice</strong> (Event Manager)</li>
            <li>• <strong>Bob</strong> (Coordinator)</li>
            <li>• <strong>Charlie</strong> (Executor)</li>
            <li>• <strong>Diana</strong> (Admin)</li>
            <li>• <strong>Evan</strong> (Viewer)</li>
          </ul>
        </div>
      </div>
    </div>
  );
}
