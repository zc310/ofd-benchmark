use std::{
    env, fs,
    path::{Path, PathBuf},
};

use ofd_core::OfdDocument;

fn convert(input: &Path, output: &Path) -> ofd_core::Result<usize> {
    let document = OfdDocument::open(input)?;
    let page_count = document.page_count();
    if page_count == 0 {
        return Err(ofd_core::OfdError::Render(
            "document has no pages".to_string(),
        ));
    }

    fs::create_dir_all(output).map_err(|error| ofd_core::OfdError::Render(error.to_string()))?;
    for page in 0..page_count {
        let rendered = document.render_page_png(page, 200.0)?;
        let page_path = output.join(format!("page_{}.png", page + 1));
        fs::write(page_path, rendered.png)
            .map_err(|error| ofd_core::OfdError::Render(error.to_string()))?;
    }
    Ok(page_count)
}

fn main() {
    let args: Vec<PathBuf> = env::args_os().skip(1).map(PathBuf::from).collect();
    if args.len() != 2 {
        eprintln!("Usage: btstream-vofdreader-png <input.ofd> <output-directory>");
        std::process::exit(2);
    }

    match convert(&args[0], &args[1]) {
        Ok(page_count) => eprintln!("vofdreader: converted {page_count} pages"),
        Err(error) => {
            eprintln!("vofdreader: {error}");
            std::process::exit(1);
        }
    }
}
