//! Reads root files (one path a line on stdin) with the openusd crate and prints one JSON line for each.
use anyhow::Result;
use openusd::{sdf, usd, vt::Value};
use serde_json::{Map, Value as J, json};
use std::io::BufRead;
const TIMES: [f64; 10] = [-8., -1., 0., 1., 2.5, 4., 7., 12., 30., 100.];
fn num(x: f64) -> J { json!((x * 1e7).round() / 1e7 + 0.0) }
fn val(v: Option<Value>) -> J {
    match v {
        None | Some(Value::None) => J::Null,
        Some(Value::Bool(x)) => json!(x),
        Some(Value::Int(x)) => json!(x),
        Some(Value::Float(x)) => num(x as f64),
        Some(Value::Double(x)) => num(x),
        Some(Value::String(x)) => json!(x),
        Some(Value::Token(x)) => json!(x.as_str()),
        Some(Value::AssetPath(x)) => json!(x.to_string()),
        Some(Value::Dictionary(d)) => J::Object(d.iter().map(|(k, v)| (k.to_string(), val(Some(v.clone())))).collect()),
        Some(Value::DoubleVec(a)) => J::Array(a.iter().map(|x| num(*x)).collect()),
        Some(Value::IntVec(a)) => J::Array(a.iter().map(|x| json!(x)).collect()),
        Some(Value::Vec3fVec(a)) => J::Array(a.iter().map(|v| json!([num(v.x as f64), num(v.y as f64), num(v.z as f64)])).collect()),
        Some(Value::TokenVec(a)) => J::Array(a.iter().map(|x| json!(x.as_str())).collect()),
        Some(Value::ValueBlock) => json!("blocked"),
        Some(o) => json!(format!("{o:?}")),
    }
}
fn read(path: &str, load: bool, stacks: bool) -> Result<J> {
    let st = usd::Stage::builder().load(if load { usd::InitialLoadSet::LoadAll } else { usd::InitialLoadSet::LoadNone }).open(path)?;
    let mut paths = vec![];
    st.traverse(usd::PrimPredicate::ALL, |p: &sdf::Path| paths.push(p.clone()))?;
    let mut out = Map::new();
    let root = st.prim("/")?;
    out.insert("/".into(), json!({"kids": root.children()?.iter().map(|c| c.path().name().unwrap_or("").to_string()).collect::<Vec<_>>()}));
    for path in paths {
        if path.to_string() == "/" { continue; }
        let p = st.prim(path.clone())?;
        let mut d = Map::new();
        let spec = match p.specifier()? { Some(sdf::Specifier::Def) => "def", Some(sdf::Specifier::Class) => "class", _ => "over" };
        d.insert("spec".into(), json!(spec));
        d.insert("type".into(), json!(p.type_name()?.map(|t| t.as_str().to_string()).unwrap_or_default()));
        let on = p.is_active()?;
        d.insert("active".into(), json!(on));
        let kids: Vec<String> = if on { p.children()?.iter().map(|c| c.path().name().unwrap_or("").to_string()).collect() } else { vec![] };
        d.insert("kids".into(), json!(kids));
        for (k, n) in [("customData", "data"), ("kind", "kind"), ("documentation", "doc")] {
            let v = val(p.metadata::<Value>(k)?);
            if !v.is_null() && v != json!({}) && v != json!("") { d.insert(n.into(), v); }
        }
        let vs = p.variant_sets();
        let mut s = Map::new();
        for n in vs.names()? { s.insert(n.clone(), json!(vs.get(n).selection()?.unwrap_or_default())); }
        if !s.is_empty() { d.insert("sel".into(), J::Object(s)); }
        let mut a = Map::new();
        for x in p.authored_attributes()? {
            let mut e = Map::new();
            e.insert("type".into(), json!(x.type_name()?.map(|t| t.to_string()).unwrap_or_default()));
            e.insert("default".into(), val(x.get::<Value>()?));
            e.insert("times".into(), json!(x.time_sample_times()?.iter().map(|t| num(*t)).collect::<Vec<_>>()));
            let mut at = vec![];
            for t in TIMES { at.push(val(x.get_at::<Value>(usd::TimeCode::from(t))?)); }
            e.insert("at".into(), J::Array(at));
            if x.has_authored_connections()? { e.insert("to".into(), json!(x.connections()?.iter().map(|c| c.to_string()).collect::<Vec<_>>())); }
            a.insert(x.name().into(), J::Object(e));
        }
        if !a.is_empty() { d.insert("attr".into(), J::Object(a)); }
        let mut r = Map::new();
        for x in p.authored_relationships()? { r.insert(x.name().into(), json!(x.targets()?.iter().map(|c| c.to_string()).collect::<Vec<_>>())); }
        if !r.is_empty() { d.insert("rel".into(), J::Object(r)); }
        if stacks {
            let s: Vec<String> = p.prim_stack()?.iter().map(|s| format!("{}{}", s.layer.identifier().rsplit('/').next().unwrap_or(""), s.path)).collect();
            d.insert("stack".into(), json!(s));
        }
        out.insert(path.to_string(), J::Object(d));
    }
    let n = st.composition_errors().len();
    Ok(json!({"prims": out, "errors": n}))
}
fn main() {
    let has = |f: &str| std::env::args().any(|a| a == f);
    let (load, stacks) = (!has("--no-payloads"), has("--stacks"));
    std::panic::set_hook(Box::new(|_| {}));
    for l in std::io::stdin().lock().lines() {
        let l = l.unwrap();
        let t0 = std::time::Instant::now();
        let r = std::panic::catch_unwind(|| read(l.trim(), load, stacks));
        let mut j = match r { Ok(Ok(j)) => j, Ok(Err(e)) => json!({"fail": e.to_string()}), Err(e) => json!({"fail": format!("panic: {:?}", e.downcast_ref::<String>())}) };
        j["ms"] = json!(t0.elapsed().as_millis() as u64);
        println!("{j}");
    }
}
