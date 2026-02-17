'use client';

import Link from 'next/link';
import { Button } from '@/components/ui/button';
import { Calendar, ArrowRight } from 'lucide-react';

export default function LandingPage() {
  return (
    <main className="min-h-screen bg-gradient-to-b from-background to-background/50">
      {/* Navigation */}
      <nav className="sticky top-0 z-40 bg-background/80 backdrop-blur-md border-b border-border">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-4 flex items-center justify-between">
          <div className="flex items-center gap-2">
            <Calendar className="w-6 h-6 text-primary" />
            <span className="text-xl font-bold text-foreground">Naitik</span>
          </div>
          <Link href="/login">
            <Button className="bg-primary text-primary-foreground hover:bg-primary/90">Get Started</Button>
          </Link>
        </div>
      </nav>

      {/* Hero Section */}
      <section className="pt-20 pb-32 px-4 sm:px-6 lg:px-8">
        <div className="max-w-4xl mx-auto text-center space-y-8">
          <h1 className="text-5xl lg:text-6xl font-bold text-foreground text-balance leading-tight">
            Orchestrate Complex Events with <span className="text-primary">Precision</span>
          </h1>
          <p className="text-lg text-foreground/70 text-balance max-w-2xl mx-auto">
            Naitik is the complete event management platform built for teams that handle intricate workflows, task dependencies, and role-based responsibilities.
          </p>
          <div className="flex flex-col sm:flex-row gap-4 justify-center pt-4">
            <Link href="/login">
              <Button size="lg" className="bg-primary text-primary-foreground hover:bg-primary/90">
                Launch Dashboard <ArrowRight className="w-4 h-4 ml-2" />
              </Button>
            </Link>
            <Button size="lg" variant="outline">
              View Features
            </Button>
          </div>
        </div>
      </section>

      {/* Features */}
      <section className="py-24 px-4 sm:px-6 lg:px-8 bg-card/50 border-y border-border">
        <div className="max-w-4xl mx-auto">
          <h2 className="text-4xl font-bold text-foreground mb-12 text-center">Powerful Features</h2>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-8">
            <div className="p-6 bg-background rounded-lg border border-border">
              <h3 className="text-lg font-semibold text-foreground mb-2">DAG-Based Workflows</h3>
              <p className="text-foreground/70">Define task dependencies as Directed Acyclic Graphs with automatic sequencing.</p>
            </div>
            <div className="p-6 bg-background rounded-lg border border-border">
              <h3 className="text-lg font-semibold text-foreground mb-2">Role-Based Access Control</h3>
              <p className="text-foreground/70">Granular permissions system with event-level and global scopes.</p>
            </div>
            <div className="p-6 bg-background rounded-lg border border-border">
              <h3 className="text-lg font-semibold text-foreground mb-2">Kanban Board</h3>
              <p className="text-foreground/70">Drag-and-drop task management with visual status tracking.</p>
            </div>
          </div>
        </div>
      </section>

      {/* CTA */}
      <section className="py-24 px-4 sm:px-6 lg:px-8">
        <div className="max-w-2xl mx-auto text-center">
          <h2 className="text-4xl font-bold text-foreground mb-6">Ready to Get Started?</h2>
          <p className="text-lg text-foreground/70 mb-8">
            Join teams delivering complex events with confidence.
          </p>
          <Link href="/login">
            <Button size="lg" className="bg-primary text-primary-foreground hover:bg-primary/90">
              Launch Dashboard <ArrowRight className="w-4 h-4 ml-2" />
            </Button>
          </Link>
        </div>
      </section>

      {/* Footer */}
      <footer className="border-t border-border py-12 px-4 sm:px-6 lg:px-8 bg-card/30">
        <div className="max-w-7xl mx-auto text-center text-foreground/60 text-sm">
          <p>&copy; 2024 Naitik Event Management. All rights reserved.</p>
        </div>
      </footer>
    </main>
  );
}
