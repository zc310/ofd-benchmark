package main

import (
	"context"
	"log"
	"os"

	"github.com/xiaoqidun/ofdgo"
)

func main() {
	if len(os.Args) < 2 {
		log.Fatal("Usage: ofdgo-convert <file.ofd> [output.pdf]")
	}

	inputFile := os.Args[1]
	outputFile := "output_ofdgo.pdf"
	if len(os.Args) > 2 {
		outputFile = os.Args[2]
	}

	ctx := context.Background()
	input, err := ofdgo.OpenFile(ctx, inputFile, ofdgo.InputOptions{})
	if err != nil {
		log.Fatal(err)
	}
	defer input.Close()

	compatibility := ofdgo.CompatibilityOptions{StampBlend: ofdgo.StampBlendMultiply}
	reader, err := ofdgo.NewReader(input, ofdgo.WithCompatibility(compatibility))
	if err != nil {
		log.Fatal(err)
	}
	defer reader.Close()

	pdfFile, err := os.Create(outputFile)
	if err != nil {
		log.Fatal(err)
	}
	defer pdfFile.Close()

	renderer := ofdgo.NewRenderer(reader, ofdgo.WithAnnotations(true), ofdgo.WithDPI(150))

	if err := renderer.RenderToMultiPagePDF(pdfFile); err != nil {
		log.Fatal(err)
	}
}
