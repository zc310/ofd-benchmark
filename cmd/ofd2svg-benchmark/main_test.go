package main

import (
	"fmt"
	"image"
	"image/png"
	"os"
	"path/filepath"
	"strings"
	"testing"

	"go.yaml.in/yaml/v4"
)

const testSVG = `<svg xmlns="http://www.w3.org/2000/svg" width="210mm" height="140mm" viewBox="0 0 210 140"><rect x="0" y="0" width="210" height="140" fill="#FFFFFF"/></svg>`

func writePNG(t *testing.T, path string) {
	t.Helper()
	file, err := os.Create(path)
	if err != nil {
		t.Fatal(err)
	}
	defer file.Close()
	if err := png.Encode(file, image.NewRGBA(image.Rect(0, 0, 10, 10))); err != nil {
		t.Fatal(err)
	}
}

func writeSVG(t *testing.T, path string) {
	t.Helper()
	if err := os.WriteFile(path, []byte(testSVG), 0o644); err != nil {
		t.Fatal(err)
	}
}

func TestRegistryMatchesReportGroups(t *testing.T) {
	raw, err := os.ReadFile("../../docs/benchmark-results.yaml")
	if err != nil {
		t.Fatal(err)
	}
	var source struct {
		Reports []struct {
			ID     string
			Tables []struct {
				ID   string
				Rows []struct{ Label string }
			}
		}
	}
	if err := yaml.Unmarshal(raw, &source); err != nil {
		t.Fatal(err)
	}
	registry := svgConverters("/bin", "/project")
	if len(registry) != 5 {
		t.Fatalf("converters=%d", len(registry))
	}
	for _, c := range registry {
		if !strings.HasPrefix(c.command[0], "/bin/") {
			t.Fatalf("converter %s does not use the bin directory: %v", c.name, c.command)
		}
	}
	rows := 0
	for _, report := range source.Reports {
		if report.ID != "ofd-to-svg" {
			continue
		}
		for _, table := range report.Tables {
			if !strings.HasPrefix(table.ID, "svg-") {
				t.Fatalf("SVG report has non-SVG table %s", table.ID)
			}
			for _, row := range table.Rows {
				matched := false
				for _, c := range registry {
					if strings.HasPrefix(row.Label, "["+svgRowName(c.name)+"](") {
						matched = true
					}
				}
				if !matched {
					t.Fatalf("unregistered SVG report row %s", row.Label)
				}
				rows++
			}
		}
	}
	if rows != len(registry)*9 {
		t.Fatalf("report rows=%d, want %d", rows, len(registry)*9)
	}
}

func TestInspectReferencePages(t *testing.T) {
	dir := t.TempDir()
	if _, _, err := inspectReferencePages(dir, "999"); err == nil {
		t.Fatal("empty reference accepted")
	}
	for i := 1; i <= 12; i++ {
		writePNG(t, filepath.Join(dir, fmt.Sprintf("999_%d.png", i)))
	}
	pages, size, err := inspectReferencePages(dir, "999")
	if err != nil || pages != 12 || size <= 0 {
		t.Fatalf("pages=%d size=%d err=%v", pages, size, err)
	}
	if err := os.Remove(filepath.Join(dir, "999_2.png")); err != nil {
		t.Fatal(err)
	}
	if _, _, err := inspectReferencePages(dir, "999"); err == nil {
		t.Fatal("missing reference page accepted")
	}
}

func TestInspectSVGPages(t *testing.T) {
	dir := t.TempDir()
	if _, _, err := inspectSVGPages(dir, "page"); err == nil {
		t.Fatal("empty output accepted")
	}
	for i := 1; i <= 12; i++ {
		writeSVG(t, filepath.Join(dir, fmt.Sprintf("page_%d.svg", i)))
	}
	pages, size, err := inspectSVGPages(dir, "page")
	if err != nil || pages != 12 || size <= 0 {
		t.Fatalf("pages=%d size=%d err=%v", pages, size, err)
	}
	if err := os.Remove(filepath.Join(dir, "page_2.svg")); err != nil {
		t.Fatal(err)
	}
	if _, _, err := inspectSVGPages(dir, "page"); err == nil {
		t.Fatal("missing page accepted")
	}
}

func TestInspectSVGPagesRejectsCorruptionAndUnexpectedFiles(t *testing.T) {
	for _, name := range []string{"page_1.svg", "other.svg", "page_0.svg", "page_01.svg"} {
		t.Run(name, func(t *testing.T) {
			dir := t.TempDir()
			if err := os.WriteFile(filepath.Join(dir, name), []byte("not SVG"), 0o644); err != nil {
				t.Fatal(err)
			}
			if _, _, err := inspectSVGPages(dir, "page"); err == nil {
				t.Fatal("invalid output accepted")
			}
		})
	}
}

func TestCheckSVGRejectsNonSVGRoot(t *testing.T) {
	dir := t.TempDir()
	path := filepath.Join(dir, "page_1.svg")
	if err := os.WriteFile(path, []byte("<html><body/></html>"), 0o644); err != nil {
		t.Fatal(err)
	}
	if err := checkSVG(path); err == nil {
		t.Fatal("non-SVG root accepted")
	}
}
