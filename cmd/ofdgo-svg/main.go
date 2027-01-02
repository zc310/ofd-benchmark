package main

import (
	"context"
	"fmt"
	"io"
	"log"
	"os"
	"path/filepath"

	"github.com/xiaoqidun/ofdgo"
)

func main() {
	if len(os.Args) != 3 {
		log.Fatal("Usage: ofdgo-svg <input.ofd> <output-directory>")
	}
	if err := convert(os.Args[1], os.Args[2]); err != nil {
		log.Fatal(err)
	}
}

func convert(inputFile, outputDir string) error {
	ctx := context.Background()
	input, err := ofdgo.OpenFile(ctx, inputFile, ofdgo.InputOptions{})
	if err != nil {
		return err
	}
	defer input.Close()
	if err := os.MkdirAll(outputDir, 0o755); err != nil {
		return err
	}
	_, err = ofdgo.Convert(ctx, input, nil, ofdgo.ConvertOptions{
		InputFormat:   ofdgo.FormatOFD,
		OutputFormat:  ofdgo.FormatSVG,
		Compatibility: ofdgo.CompatibilityOptions{StampBlend: ofdgo.StampBlendMultiply},
		PageOutput: func(index int, export func(io.Writer) error) error {
			file, err := os.Create(filepath.Join(outputDir, fmt.Sprintf("page_%d.svg", index+1)))
			if err != nil {
				return err
			}
			exportErr := export(file)
			closeErr := file.Close()
			if exportErr != nil {
				return exportErr
			}
			return closeErr
		},
	})
	return err
}
