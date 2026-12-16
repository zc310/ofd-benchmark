package converter

import (
	"os"
	"path/filepath"
	"testing"
)

func makeProject(t *testing.T, root string) {
	t.Helper()
	if err := os.MkdirAll(filepath.Join(root, "docs"), 0o755); err != nil {
		t.Fatal(err)
	}
	for _, name := range []string{"go.mod", "docs/benchmark-results.yaml"} {
		if err := os.WriteFile(filepath.Join(root, name), nil, 0o644); err != nil {
			t.Fatal(err)
		}
	}
}

func TestProjectRootFromWorkingDirectory(t *testing.T) {
	root := t.TempDir()
	makeProject(t, root)
	subdir := filepath.Join(root, "cmd", "nested")
	if err := os.MkdirAll(subdir, 0o755); err != nil {
		t.Fatal(err)
	}
	t.Chdir(subdir)
	t.Setenv("BENCHMARK_PROJECT_DIR", "")
	if got, err := ProjectRoot(); err != nil || got != root {
		t.Fatalf("ProjectRoot() = %q, %v; want %q", got, err, root)
	}
}

func TestProjectRootOverride(t *testing.T) {
	root := t.TempDir()
	makeProject(t, root)
	t.Chdir(t.TempDir())
	t.Setenv("BENCHMARK_PROJECT_DIR", root)
	if got, err := ProjectRoot(); err != nil || got != root {
		t.Fatalf("ProjectRoot() = %q, %v; want %q", got, err, root)
	}
	t.Setenv("BENCHMARK_PROJECT_DIR", filepath.Join(root, "missing"))
	if _, err := ProjectRoot(); err == nil {
		t.Fatal("invalid BENCHMARK_PROJECT_DIR accepted")
	}
}
