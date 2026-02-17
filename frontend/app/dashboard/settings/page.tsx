'use client';

import { useState, useEffect } from 'react';
import { useData } from '@/lib/contexts/DataContext';
import { useAuth } from '@/lib/auth/authContext';
import { Button } from '@/components/ui/button';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { ArrowLeft, Save, AlertCircle } from 'lucide-react';
import Link from 'next/link';

export default function SettingsPage() {
  const { isLiveMode, setLiveMode } = useData();
  const { user, logout } = useAuth();
  const [apiEndpoint, setApiEndpoint] = useState('http://localhost:3000/api');
  const [saved, setSaved] = useState(false);

  useEffect(() => {
    const saved = localStorage.getItem('naitik_api_endpoint');
    if (saved) setApiEndpoint(saved);
  }, []);

  const handleSaveEndpoint = () => {
    localStorage.setItem('naitik_api_endpoint', apiEndpoint);
    setSaved(true);
    setTimeout(() => setSaved(false), 2000);
  };

  const handleToggleMode = (live: boolean) => {
    setLiveMode(live);
    localStorage.setItem('naitik_mode', live ? 'live' : 'mock');
  };

  return (
    <div className="space-y-8">
      <div className="flex items-center justify-between">
        <div className="flex items-center gap-4">
          <Link href="/dashboard">
            <Button variant="ghost" size="icon">
              <ArrowLeft className="h-4 w-4" />
            </Button>
          </Link>
          <h1 className="text-3xl font-bold">Settings</h1>
        </div>
      </div>

      {/* Data Source Mode */}
      <Card>
        <CardHeader>
          <CardTitle>Data Source</CardTitle>
          <CardDescription>Choose between mock data and live API</CardDescription>
        </CardHeader>
        <CardContent className="space-y-6">
          <div className="flex items-center gap-4 p-4 bg-muted rounded-lg">
            <div className="flex-1">
              <h3 className="font-semibold">Current Mode</h3>
              <p className="text-sm text-muted-foreground">
                {isLiveMode ? 'Live API Mode' : 'Mock Data Mode'}
              </p>
            </div>
            <div className="flex gap-2">
              <Button
                variant={!isLiveMode ? 'default' : 'outline'}
                onClick={() => handleToggleMode(false)}
              >
                Mock Data
              </Button>
              <Button
                variant={isLiveMode ? 'default' : 'outline'}
                onClick={() => handleToggleMode(true)}
              >
                Live API
              </Button>
            </div>
          </div>

          {isLiveMode && (
            <div className="space-y-4 p-4 border rounded-lg">
              <div className="flex items-start gap-2 text-amber-600">
                <AlertCircle className="h-4 w-4 mt-0.5 flex-shrink-0" />
                <p className="text-sm">
                  Live API mode requires a backend server. Mock mode is recommended for development.
                </p>
              </div>

              <div className="space-y-2">
                <label className="text-sm font-medium">API Endpoint</label>
                <div className="flex gap-2">
                  <input
                    type="text"
                    value={apiEndpoint}
                    onChange={(e) => setApiEndpoint(e.target.value)}
                    placeholder="http://localhost:3000/api"
                    className="flex-1 px-3 py-2 border rounded-md text-sm"
                  />
                  <Button onClick={handleSaveEndpoint} size="sm" className="gap-2">
                    <Save className="h-4 w-4" />
                    Save
                  </Button>
                </div>
                {saved && (
                  <p className="text-sm text-green-600">Endpoint saved successfully</p>
                )}
              </div>
            </div>
          )}

          {!isLiveMode && (
            <div className="space-y-2 p-4 bg-blue-50 dark:bg-blue-950 border border-blue-200 dark:border-blue-800 rounded-lg">
              <h4 className="font-semibold text-sm text-blue-900 dark:text-blue-100">Demo Users</h4>
              <p className="text-sm text-blue-700 dark:text-blue-300 mb-2">
                Try logging in with these demo accounts:
              </p>
              <ul className="space-y-1 text-sm text-blue-700 dark:text-blue-300">
                <li>• Alice (alice@naitik.com) - Admin</li>
                <li>• Bob (bob@naitik.com) - Event Manager</li>
                <li>• Charlie (charlie@naitik.com) - Coordinator</li>
                <li>• Diana (diana@naitik.com) - Executor</li>
                <li>• Evan (evan@naitik.com) - Viewer</li>
              </ul>
            </div>
          )}
        </CardContent>
      </Card>

      {/* User Account */}
      <Card>
        <CardHeader>
          <CardTitle>Account</CardTitle>
          <CardDescription>Manage your account</CardDescription>
        </CardHeader>
        <CardContent className="space-y-4">
          {user && (
            <div className="p-4 bg-muted rounded-lg">
              <p className="font-medium">{user.name}</p>
              <p className="text-sm text-muted-foreground">{user.email}</p>
            </div>
          )}
          <Button
            variant="destructive"
            onClick={() => {
              logout();
              window.location.href = '/';
            }}
          >
            Logout
          </Button>
        </CardContent>
      </Card>

      {/* Information */}
      <Card>
        <CardHeader>
          <CardTitle>API Specification</CardTitle>
          <CardDescription>Learn about the system architecture</CardDescription>
        </CardHeader>
        <CardContent className="space-y-2">
          <p className="text-sm text-muted-foreground">
            The complete OpenAPI specification is available at{' '}
            <code className="bg-muted px-2 py-1 rounded text-xs">/data/openapi.json</code>
          </p>
          <p className="text-sm text-muted-foreground">
            This application uses a modular architecture with a strict separation between data layer (mock/API) and UI components.
          </p>
        </CardContent>
      </Card>
    </div>
  );
}
