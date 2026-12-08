//! 200 DPI PNG renderer for feuvan/ofdmanager.
//!
//! Unlike the upstream `ofd-cli render` command (one process per page), this
//! adapter opens the document once and renders every page in-process, so the
//! repeated parsing/font loading of the CLI adapter is not part of the cost.

use std::collections::HashSet;
use std::env;
use std::fs;
use std::path::{Path, PathBuf};
use std::process::ExitCode;
use std::sync::Arc;

use ofdmanager_core::render::{render_page_with, RenderOptions};
use ofdmanager_core::{open, Document};

const MAX_FONT_FAMILY_QUERIES: usize = 4096;
const MAX_FALLBACK_FONT_FACES: usize = 256;
const MAX_FALLBACK_FONT_BYTES: u64 = 256 * 1024 * 1024;

// intro 的 mask 累积约 4.3e9 像素（1 字节/像素），默认 4 GiB 会超限；提到 8 GiB。
const DEFAULT_MAX_MASK_PIXELS: u64 = 8 * 1024 * 1024 * 1024;

fn main() -> ExitCode {
    let args: Vec<String> = env::args().collect();
    let mut max_mask_pixels = DEFAULT_MAX_MASK_PIXELS;
    let mut positional: Vec<String> = Vec::new();
    let mut index = 1;
    while index < args.len() {
        match args[index].as_str() {
            "--max-mask-pixels" => {
                index += 1;
                let Some(value) = args.get(index) else {
                    eprintln!("--max-mask-pixels requires a value");
                    return ExitCode::from(2);
                };
                match value.parse::<u64>() {
                    Ok(parsed) if parsed > 0 => max_mask_pixels = parsed,
                    _ => {
                        eprintln!("--max-mask-pixels must be a positive integer");
                        return ExitCode::from(2);
                    }
                }
            }
            other => positional.push(other.to_owned()),
        }
        index += 1;
    }
    if positional.len() != 2 {
        eprintln!("Usage: feuvan-ofdmanager-cli <input.ofd> <output-directory> [--max-mask-pixels N] (200 DPI)");
        return ExitCode::from(2);
    }
    match convert(Path::new(&positional[0]), Path::new(&positional[1]), max_mask_pixels) {
        Ok(()) => ExitCode::SUCCESS,
        Err(error) => {
            eprintln!("feuvan-ofdmanager-cli: {error}");
            ExitCode::FAILURE
        }
    }
}

fn convert(input: &Path, output: &Path, max_mask_pixels: u64) -> Result<(), Box<dyn std::error::Error>> {
    let bytes = fs::read(input)?;
    let package = open(bytes)?;
    if package.documents.len() != 1 {
        return Err(format!("expected exactly one document, found {}", package.documents.len()).into());
    }
    let document = &package.documents[0];
    let mut limits = ofdmanager_core::render::RenderLimits::default();
    limits.max_mask_pixels = max_mask_pixels;
    let options = RenderOptions {
        fallback_fonts: load_fallback_fonts(document),
        limits,
        ..Default::default()
    };
    fs::create_dir_all(output)?;
    for index in 0..document.pages.len() {
        let bitmap = render_page_with(document, index, 200.0, &options)?;
        image::save_buffer(
            output.join(format!("page_{}.png", index + 1)),
            &bitmap.rgba,
            bitmap.width,
            bitmap.height,
            image::ColorType::Rgba8,
        )?;
    }
    Ok(())
}

/// Mirror the upstream CLI fallback-font discovery: fonts declared by the
/// document first, then common CJK families, all resolved through fontconfig.
fn load_fallback_fonts(document: &Document) -> Vec<Arc<Vec<u8>>> {
    let mut fonts: Vec<Arc<Vec<u8>>> = Vec::new();
    let mut font_bytes = 0u64;
    let mut database = fontdb::Database::new();
    database.load_system_fonts();

    let mut queried = HashSet::new();
    let mut seen_faces = HashSet::new();
    let mut seen_files = HashSet::new();

    let mut families: Vec<String> = document
        .resources
        .fonts
        .iter()
        .flat_map(|font| {
            font.family_name
                .clone()
                .into_iter()
                .chain(std::iter::once(font.font_name.clone()))
        })
        .collect();
    families.extend([
        "Noto Sans CJK SC".to_owned(),
        "Noto Serif CJK SC".to_owned(),
        "WenQuanYi Zen Hei".to_owned(),
        "SimSun".to_owned(),
        "Microsoft YaHei".to_owned(),
    ]);

    for family in families {
        let key = family.trim().to_lowercase();
        if key.is_empty() || !queried.insert(key) || queried.len() > MAX_FONT_FAMILY_QUERIES {
            continue;
        }
        for weight in [fontdb::Weight::NORMAL, fontdb::Weight::BOLD] {
            if let Some(id) = database.query(&fontdb::Query {
                families: &[fontdb::Family::Name(&family)],
                weight,
                ..Default::default()
            }) {
                load_system_face(
                    &database,
                    id,
                    &mut seen_faces,
                    &mut seen_files,
                    &mut fonts,
                    &mut font_bytes,
                );
            }
        }
    }
    fonts
}

fn load_system_face(
    database: &fontdb::Database,
    id: fontdb::ID,
    seen_faces: &mut HashSet<fontdb::ID>,
    seen_files: &mut HashSet<PathBuf>,
    fonts: &mut Vec<Arc<Vec<u8>>>,
    font_bytes: &mut u64,
) {
    if !seen_faces.insert(id) {
        return;
    }
    // `.ttc` collections contain several families/weights in one file; read it
    // once so every face inside is registered without exceeding the budget.
    if let Some(path) = face_source_path(database, id) {
        if !seen_files.insert(path) {
            return;
        }
    }
    let data = database
        .with_face_data(id, |data, _| {
            fallback_font_fits(fonts.len(), *font_bytes, data.len()).then(|| data.to_vec())
        })
        .flatten();
    if let Some(data) = data {
        push_fallback_font(fonts, font_bytes, data);
    }
}

fn face_source_path(database: &fontdb::Database, id: fontdb::ID) -> Option<PathBuf> {
    match &database.face(id)?.source {
        fontdb::Source::File(path) | fontdb::Source::SharedFile(path, _) => Some(path.clone()),
        fontdb::Source::Binary(_) => None,
    }
}

fn fallback_font_fits(font_count: usize, total: u64, data_len: usize) -> bool {
    let Ok(bytes) = u64::try_from(data_len) else {
        return false;
    };
    font_count < MAX_FALLBACK_FONT_FACES
        && total.checked_add(bytes).is_some_and(|next| next <= MAX_FALLBACK_FONT_BYTES)
}

fn push_fallback_font(fonts: &mut Vec<Arc<Vec<u8>>>, total: &mut u64, data: Vec<u8>) {
    if !fallback_font_fits(fonts.len(), *total, data.len()) {
        return;
    }
    let Ok(bytes) = u64::try_from(data.len()) else {
        return;
    };
    *total += bytes;
    fonts.push(Arc::new(data));
}
