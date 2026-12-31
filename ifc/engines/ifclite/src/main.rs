// IFClite by LTplus: meshes of one element come in several blocks, each with its own origin
use serde_json::{json, Map, Value};
use std::io::{BufRead, Write};
fn read(q: &Value) -> Result<Value, String> {
    let b = std::fs::read(q["path"].as_str().unwrap()).map_err(|e| e.to_string())?;
    let r = std::panic::catch_unwind(|| ifc_lite_processing::process_geometry(&b)).map_err(|_| "panic".to_string())?;
    let mut els: Map<String, Value> = Map::new(); let shift = r.metadata.coordinate_info.origin_shift;
    for g in q["guids"].as_array().unwrap() {
        let (mut v, mut f) = (vec![], vec![]);
        for m in r.meshes.iter().filter(|m| m.global_id.as_deref() == g.as_str()) {
            let base = (v.len() / 3) as u32;
            for (i, x) in m.positions.iter().enumerate() { v.push(*x as f64 + m.origin[i % 3] + shift[i % 3]); }
            f.extend(m.indices.iter().map(|i| i + base));
        }
        if !f.is_empty() { els.insert(g.as_str().unwrap().into(), json!([v, f])); }
    }
    Ok(json!({ "els": els }))
}
fn main() {
    let o = std::io::stdout();
    for l in std::io::stdin().lock().lines() { let q: Value = serde_json::from_str(&l.unwrap()).unwrap(); let a = read(&q).unwrap_or_else(|e| json!({ "fail": e })); writeln!(o.lock(), "{a}").unwrap(); o.lock().flush().unwrap(); }
}
