using NetOfd.Converter;

if (args.Length != 2)
{
    Console.Error.WriteLine("Usage: OfdrwNetPdf <input.ofd> <output.pdf>");
    return 1;
}

try
{
    ConvertHelper.ToPdf(args[0], args[1]);
    return 0;
}
catch (Exception error)
{
    Console.Error.WriteLine(error);
    return 1;
}
