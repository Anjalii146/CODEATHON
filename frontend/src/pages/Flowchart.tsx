import { useState, useEffect } from "react";
import { Link, useSearchParams } from "react-router-dom";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import Logo from "@/components/Logo";
import {
  ArrowLeft,
  Plus,
  FileText,
  Sparkles,
  ChevronRight,
  Download,
} from "lucide-react";
import { ThemeToggleButton } from "@/components/ThemeToggleButton";

import api from "@/lib/api";

const Flowchart = () => {
  const [searchParams] = useSearchParams();
  const [topic, setTopic] = useState(searchParams.get("topic") || "");
  const [isLoading, setIsLoading] = useState(false);

  // Dynamic State
  const [nodes, setNodes] = useState([]); // Empty initially
  const [notes, setNotes] = useState([]);
  const [summary, setSummary] = useState("Enter a topic to generate a flowchart.");

  const handleGenerate = async (queryText?: string) => {
    const textToSearch = queryText || topic;
    if (!textToSearch) return;

    setIsLoading(true);
    try {
      const res = await api.post("/learn/flowchart", { topic: textToSearch });
      setNodes(res.data.nodes);
      setNotes(res.data.notes);
      setSummary(res.data.summary);
    } catch (e) {
      console.error("Failed to generate flowchart", e);
      // Don't alert on auto-load to avoid popup spam
      if (!queryText) alert("Failed. Please try again.");
    } finally {
      setIsLoading(false);
    }
  };

  // Auto-generate if topic is in URL
  useEffect(() => {
    const topicParam = searchParams.get("topic");
    if (topicParam && topicParam !== topic) {
      setTopic(topicParam);
      handleGenerate(topicParam);
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [searchParams]);

  // Helper to render dynamic nodes (replacing hardcoded structure)
  // For simplicity, we might just render levels or a list if visualisation library isn't fully set up,
  // but let's try to map the data to the existing DOM structure roughly or list it.


  return (
    <div className="min-h-screen bg-background flex flex-col">
      {/* Header */}
      <header className="bg-card border-b border-border p-4">
        <div className="container mx-auto flex items-center justify-between">
          <div className="flex items-center gap-4">
            <Link
              to="/learn"
              className="p-2 rounded-lg hover:bg-accent transition-colors"
            >
              <ArrowLeft className="w-5 h-5" />
            </Link>
            <Logo />
            <span className="text-muted-foreground">/ Open Notebook</span>
            <ThemeToggleButton />
          </div>
          <div className="flex items-center gap-2">
            <Button variant="outline">
              <Download className="w-4 h-4 mr-2" />
              Export
            </Button>
            <Button variant="hero">
              <Sparkles className="w-4 h-4 mr-2" />
              Generate
            </Button>
          </div>
        </div>
      </header>

      {/* Main Content */}
      <main className="flex-1 flex">
        {/* Left Sidebar - Notes */}
        <aside className="w-72 bg-card border-r border-border p-4">
          <div className="flex items-center justify-between mb-4">
            <h3 className="font-semibold text-foreground">Notes</h3>
            <Button variant="ghost" size="icon">
              <Plus className="w-4 h-4" />
            </Button>
          </div>
          <div className="space-y-2">
            {notes.map((note) => (
              <button
                key={note.id}
                className="w-full text-left p-3 rounded-lg bg-background hover:bg-accent border border-border transition-colors"
              >
                <div className="flex items-start gap-3">
                  <FileText className="w-4 h-4 text-primary mt-0.5" />
                  <div>
                    <p className="font-medium text-foreground text-sm">
                      {note.title}
                    </p>
                    <p className="text-xs text-muted-foreground truncate">
                      {note.content}
                    </p>
                  </div>
                </div>
              </button>
            ))}
          </div>
        </aside>

        {/* Flowchart Canvas */}
        <div className="flex-1 p-8 overflow-auto">
          <div className="mb-6">
            <div className="flex gap-2 max-w-xl">
              <Input
                placeholder="Enter a topic to generate flowchart..."
                value={topic}
                onChange={(e) => setTopic(e.target.value)}
                className="h-12"
              />
              <Button variant="default" size="lg" onClick={handleGenerate} disabled={isLoading}>
                {isLoading ? "Generating..." : "Generate"}
              </Button>
            </div>
          </div>

          {/* Flowchart Visualization */}
          <div className="bg-card rounded-2xl border border-border p-8 min-h-[500px] flex justify-center">
            {nodes.length > 0 ? (
              <div className="space-y-8 w-full max-w-3xl">
                {/* Render Root */}
                {nodes.filter((n: any) => n.type === 'root').map((root: any) => (
                  <div key={root.id} className="flex flex-col items-center">
                    <div className="bg-primary text-primary-foreground px-8 py-4 rounded-xl font-bold text-xl shadow-lg border-4 border-primary/20">
                      {root.label}
                    </div>
                    {/* Render Children of Root */}
                    <div className="w-1 h-8 bg-border my-2" />
                    <div className="flex flex-wrap gap-8 justify-center">
                      {nodes.filter((n: any) => n.parent === root.id).map((child: any) => (
                        <div key={child.id} className="flex flex-col items-center">
                          <div className="bg-card border-2 border-primary/50 px-6 py-3 rounded-xl font-semibold text-foreground shadow-sm">
                            {child.label}
                          </div>
                          {/* Render Leafs */}
                          {nodes.filter((n: any) => n.parent === child.id).length > 0 && (
                            <>
                              <div className="w-0.5 h-6 bg-border my-1" />
                              <div className="flex flex-wrap gap-2 justify-center">
                                {nodes.filter((n: any) => n.parent === child.id).map((leaf: any) => (
                                  <div key={leaf.id} className="bg-accent text-accent-foreground px-3 py-1.5 rounded-lg text-sm border border-border/50">
                                    {leaf.label}
                                  </div>
                                ))}
                              </div>
                            </>
                          )}
                        </div>
                      ))}
                    </div>
                  </div>
                ))}
              </div>
            ) : (
              <div className="flex flex-col items-center justify-center h-full text-muted-foreground opacity-50">
                <Sparkles className="w-12 h-12 mb-4" />
                <p>Enter a topic above to generate a visual map</p>
              </div>
            )}
          </div>
        </div>

        {/* Right Sidebar - AI Summary */}
        <aside className="w-80 bg-card border-l border-border p-4">
          <h3 className="font-semibold text-foreground mb-4 flex items-center gap-2">
            <Sparkles className="w-4 h-4 text-primary" />
            AI Summary
          </h3>
          <div className="bg-background rounded-xl p-4 border border-border">
            <p className="text-sm text-muted-foreground leading-relaxed">
              {summary}
            </p>
          </div>

          <div className="mt-6">
            <h4 className="font-medium text-foreground mb-3">Quick Actions</h4>
            <div className="space-y-2">
              <Button variant="outline" className="w-full justify-between">
                Add more details
                <ChevronRight className="w-4 h-4" />
              </Button>
              <Button variant="outline" className="w-full justify-between">
                Simplify content
                <ChevronRight className="w-4 h-4" />
              </Button>
              <Button variant="outline" className="w-full justify-between">
                Generate quiz
                <ChevronRight className="w-4 h-4" />
              </Button>
            </div>
          </div>
        </aside>
      </main>
    </div>
  );
};

export default Flowchart;
