using NetOfd.Converter;

if (args.Length != 2)
{
    Console.Error.WriteLine("Usage: OfdrwNetPng <input.ofd> <output-directory>");
    return 1;
}

try
{
    Directory.CreateDirectory(args[1]);
    using var maker = new OfdImageMaker(args[0]);
    var options = new ConverterOptions { PPM = 200.0 / 25.4 };
    for (int page = 0; page < maker.PageCount; page++)
    {
        using var bitmap = maker.MakePage(page, options)
            ?? throw new InvalidOperationException($"Page {page + 1} could not be rendered");
        // v1.11.9 起上游移除 SkiaSharp，改为纯托管 RGBA 位图 + 纯托管 PNG 编码。
        byte[] png = ManagedPngEncoder.Encode(bitmap);
        File.WriteAllBytes(Path.Combine(args[1], $"page_{page + 1}.png"), png);
    }
    return 0;
}
catch (Exception error)
{
    Console.Error.WriteLine(error);
    return 1;
}
