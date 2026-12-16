// ofd2svg-benchmark measures native OFD -> SVG converters. Each page is kept as
// a separate vector SVG and later rasterized at 200 DPI for quality comparison.
package main

import (
	"encoding/xml"
	"fmt"
	"image/png"
	"log"
	"os"
	"path/filepath"
	"strconv"
	"strings"

	"github.com/zc310/ofd-benchmark/internal/benchmarkdata"
	"github.com/zc310/ofd-benchmark/internal/converter"
)

type svgConverter struct {
	name    string
	command []string
}

func main() {
	if err := run(os.Args[1:]); err != nil {
		log.Fatal(err)
	}
}

func run(args []string) error {
	if len(args) == 0 {
		return fmt.Errorf("Usage: ofd2svg-benchmark <input.ofd> [converter ...] (native SVG; see docs/ofd-to-svg.md)")
	}
	input, err := filepath.Abs(args[0])
	if err != nil {
		return err
	}
	if _, err := os.Stat(input); err != nil {
		return err
	}
	name := strings.TrimSuffix(filepath.Base(input), filepath.Ext(input))
	if name != "999" && name != "intro" && name != "zsbk" {
		return fmt.Errorf("no SVG benchmark configured for %q (use 999, intro, zsbk)", name)
	}
	exe, err := os.Executable()
	if err != nil {
		return err
	}
	bin := filepath.Dir(exe)
	base, err := converter.ProjectRoot()
	if err != nil {
		return err
	}
	refPages, _, err := inspectReferencePages(filepath.Join(base, "testdata", "suwell", name), name)
	if err != nil {
		return fmt.Errorf("reference PNGs: %w", err)
	}
	timeout, err := converter.Timeout()
	if err != nil {
		return err
	}
	converters := svgConverters(bin, base)
	selected := args[1:]
	if len(selected) == 0 {
		selected = []string{"zc310", "ofdgo", "ofdrw-rs", "vofdreader", "sdhzth-ofdrwnet"}
	}
	for _, key := range selected {
		if _, ok := converters[key]; !ok {
			return fmt.Errorf("unknown SVG converter %q", key)
		}
	}
	outputRoot := filepath.Join(converter.OutputRoot(), "output_svg")
	if err := os.MkdirAll(outputRoot, 0o755); err != nil {
		return err
	}
	var updates []benchmarkdata.CellUpdate
	for _, key := range selected {
		c := converters[key]
		values := map[string]string{}
		// Reset quality as well as speed/size; never reuse a previous run's score.
		for _, metric := range []string{"speed", "cpu", "memory", "ms-per-page", "size",
			"pixel-similarity", "content-similarity", "foreground-f1", "ssim"} {
			values["svg-"+metric] = "FAILED"
		}
		destination := filepath.Join(outputRoot, name+"_"+c.name)
		if err := os.RemoveAll(destination); err != nil {
			return err
		}
		scratch, err := os.MkdirTemp(outputRoot, ".svg-run-")
		if err != nil {
			return err
		}
		output := filepath.Join(scratch, "pages")
		command := append(append([]string{}, c.command...), input, output)
		duration, cpu, memory, runErr := converter.RunDirectory(c.name, command, output, timeout)
		if runErr == nil {
			pages, size, err := inspectSVGPages(output, "page")
			runErr = err
			if runErr == nil && pages != refPages {
				runErr = fmt.Errorf("page count mismatch: reference=%d, output=%d", refPages, pages)
			}
			if runErr == nil {
				runErr = os.Rename(output, destination)
			}
			if runErr == nil {
				values["svg-speed"] = benchmarkdata.FormatDuration(duration)
				values["svg-cpu"] = benchmarkdata.FormatDuration(cpu)
				values["svg-memory"] = converter.FormatPeakRSS(memory)
				values["svg-ms-per-page"] = fmt.Sprintf("%.2fms", float64(duration.Microseconds())/1000/float64(pages))
				values["svg-size"] = benchmarkdata.FormatPDFSize(size)
				fmt.Printf("Path: %s, time: %v, CPU: %v, peak RSS: %s, pages: %d, SVG total: %s\nSaved: %s\n",
					"svg", duration, cpu, converter.FormatPeakRSS(memory), pages, values["svg-size"], destination)
			}
		}
		if err := os.RemoveAll(scratch); err != nil {
			return err
		}
		if runErr != nil {
			fmt.Printf("FAILED: %v\n", runErr)
		}
		for table, value := range values {
			updates = append(updates, benchmarkdata.CellUpdate{
				Report: "ofd-to-svg", Table: table, Input: name + ".ofd", Converter: svgRowName(c.name), Value: value,
			})
		}
	}
	return benchmarkdata.Update(filepath.Join(base, "docs", "benchmark-results.yaml"), updates, false)
}

func svgRowName(name string) string {
	if label, ok := map[string]string{
		"go-zc310": "go-zc310-ofd",
		"go-ofdgo": "go-xiaoqidun-ofdgo",
	}[name]; ok {
		return label
	}
	return name
}

func svgConverters(bin, base string) map[string]svgConverter {
	return map[string]svgConverter{
		"zc310":           {"go-zc310", []string{filepath.Join(bin, "zc310-svg")}},
		"ofdgo":           {"go-ofdgo", []string{filepath.Join(bin, "ofdgo-svg")}},
		"ofdrw-rs":        {"go-ofdrw-rs", []string{filepath.Join(bin, "ofdrw-rs-svg")}},
		"vofdreader":      {"rust-btstream-vofdreader", []string{filepath.Join(bin, "btstream-vofdreader-svg")}},
		"sdhzth-ofdrwnet": {"dotnet-sdhzth-ofdrwnet", []string{filepath.Join(bin, "sdhzth-ofdrwnet-svg", "OfdrwNetSvg")}},
	}
}

// inspectReferencePages checks PNG headers and a complete 1-based page set in the
// Suwell reference directory.
func inspectReferencePages(dir, prefix string) (int, int64, error) {
	entries, err := os.ReadDir(dir)
	if err != nil {
		return 0, 0, err
	}
	if len(entries) == 0 {
		return 0, 0, fmt.Errorf("no reference PNG pages in %s", dir)
	}
	var size int64
	for _, entry := range entries {
		number := strings.TrimSuffix(strings.TrimPrefix(entry.Name(), prefix+"_"), ".png")
		page, err := strconv.Atoi(number)
		if err != nil || page < 1 || page > len(entries) || entry.Name() != fmt.Sprintf("%s_%d.png", prefix, page) || !entry.Type().IsRegular() {
			return 0, 0, fmt.Errorf("unexpected or nonconsecutive page: %s", entry.Name())
		}
		file, err := os.Open(filepath.Join(dir, entry.Name()))
		if err != nil {
			return 0, 0, err
		}
		_, decodeErr := png.DecodeConfig(file)
		closeErr := file.Close()
		if decodeErr != nil {
			return 0, 0, fmt.Errorf("%s: %w", entry.Name(), decodeErr)
		}
		if closeErr != nil {
			return 0, 0, closeErr
		}
		info, err := entry.Info()
		if err != nil {
			return 0, 0, err
		}
		size += info.Size()
	}
	return len(entries), size, nil
}

// inspectSVGPages checks that every page is a well-formed SVG document with a
// complete 1-based page set, not lexical filename order.
func inspectSVGPages(dir, prefix string) (int, int64, error) {
	entries, err := os.ReadDir(dir)
	if err != nil {
		return 0, 0, err
	}
	if len(entries) == 0 {
		return 0, 0, fmt.Errorf("no SVG pages in %s", dir)
	}
	var size int64
	for _, entry := range entries {
		number := strings.TrimSuffix(strings.TrimPrefix(entry.Name(), prefix+"_"), ".svg")
		page, err := strconv.Atoi(number)
		if err != nil || page < 1 || page > len(entries) || entry.Name() != fmt.Sprintf("%s_%d.svg", prefix, page) || !entry.Type().IsRegular() {
			return 0, 0, fmt.Errorf("unexpected or nonconsecutive page: %s", entry.Name())
		}
		if err := checkSVG(filepath.Join(dir, entry.Name())); err != nil {
			return 0, 0, fmt.Errorf("%s: %w", entry.Name(), err)
		}
		info, err := entry.Info()
		if err != nil {
			return 0, 0, err
		}
		size += info.Size()
	}
	return len(entries), size, nil
}

func checkSVG(path string) error {
	file, err := os.Open(path)
	if err != nil {
		return err
	}
	defer file.Close()
	decoder := xml.NewDecoder(file)
	for {
		token, err := decoder.Token()
		if err != nil {
			return fmt.Errorf("invalid XML: %w", err)
		}
		if start, ok := token.(xml.StartElement); ok {
			if start.Name.Local != "svg" {
				return fmt.Errorf("root element is %q, not svg", start.Name.Local)
			}
			return nil
		}
	}
}
