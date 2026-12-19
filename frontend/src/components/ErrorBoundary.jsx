import React from "react";

export default class ErrorBoundary extends React.Component {
  constructor(props) {
    super(props);
    this.state = { hasError: false, error: null };
  }

  static getDerivedStateFromError(error) {
    return { hasError: true, error };
  }

  componentDidCatch(error, errorInfo) {
    console.error("UI ErrorBoundary caught:", error, errorInfo);
  }

  handleReload = () => {
    this.setState({ hasError: false, error: null });
    window.location.reload();
  };

  render() {
    if (this.state.hasError) {
      return (
        <div className="flex min-h-screen w-full items-center justify-center bg-slate-50 dark:bg-black px-6 text-slate-900 dark:text-zinc-100">
          <div className="max-w-md w-full rounded-2xl border border-slate-200 dark:border-white/15 bg-white dark:bg-zinc-950 p-6 shadow-xl text-center space-y-4">
            <h1 className="text-lg font-bold tracking-tight">Something went wrong</h1>
            <p className="text-xs text-slate-500 dark:text-zinc-400 leading-relaxed">
              {this.state.error?.message || "An unexpected error occurred in the interface."}
            </p>
            <button
              type="button"
              onClick={this.handleReload}
              className="px-5 py-2 rounded-full bg-black text-white dark:bg-white dark:text-black text-xs font-bold hover:opacity-90 transition cursor-pointer"
            >
              Reload App
            </button>
          </div>
        </div>
      );
    }

    return this.props.children;
  }
}
