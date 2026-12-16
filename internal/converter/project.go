package converter

import (
	"fmt"
	"os"
	"path/filepath"
)

// ProjectRoot locates the benchmark's scripts, fixtures and results independently
// of the directory containing the compiled executables.
func ProjectRoot() (string, error) {
	if root := os.Getenv("BENCHMARK_PROJECT_DIR"); root != "" {
		root, err := filepath.Abs(root)
		if err != nil {
			return "", err
		}
		if !isProjectRoot(root) {
			return "", fmt.Errorf("BENCHMARK_PROJECT_DIR is not the benchmark project directory: %s", root)
		}
		return root, nil
	}

	if cwd, err := os.Getwd(); err == nil {
		if root := findProjectRoot(cwd); root != "" {
			return root, nil
		}
	}
	// Retain support for executables built in the repository's bin directory.
	if exe, err := os.Executable(); err == nil {
		if root := findProjectRoot(filepath.Dir(exe)); root != "" {
			return root, nil
		}
	}
	return "", fmt.Errorf("cannot locate benchmark project; run from the project directory or set BENCHMARK_PROJECT_DIR")
}

func findProjectRoot(dir string) string {
	for {
		if isProjectRoot(dir) {
			return dir
		}
		parent := filepath.Dir(dir)
		if parent == dir {
			return ""
		}
		dir = parent
	}
}

func isProjectRoot(dir string) bool {
	for _, name := range []string{"go.mod", filepath.Join("docs", "benchmark-results.yaml")} {
		if info, err := os.Stat(filepath.Join(dir, name)); err != nil || !info.Mode().IsRegular() {
			return false
		}
	}
	return true
}
