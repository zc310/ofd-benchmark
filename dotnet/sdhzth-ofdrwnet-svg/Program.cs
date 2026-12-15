using NetOfd.Converter;

if (args.Length != 2)
{
    Console.Error.WriteLine("Usage: OfdrwNetSvg <input.ofd> <output-directory>");
    return 1;
}

try
{
    Directory.CreateDirectory(args[1]);
    string staging = Path.Combine(args[1], ".staging");
    Directory.CreateDirectory(staging);
    // 200 DPI in pixels per millimetre; SvgExporter names files 0.svg, 1.svg...
    var generated = ConvertHelper.ToSvg(args[0], staging, 200.0 / 25.4, Array.Empty<int>());
    for (int index = 0; index < generated.Count; index++)
    {
        File.Move(
            Path.GetFullPath(generated[index]),
            Path.Combine(args[1], $"page_{index + 1}.svg"));
    }
    Directory.Delete(staging, recursive: true);
    return 0;
}
catch (Exception error)
{
    Console.Error.WriteLine(error);
    return 1;
}
